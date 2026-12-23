"""La portada de un vídeo: una imagen diseñada aparte, no un fotograma (la dueña, 23-12-2026), que se ve el primer medio segundo.

    python portada.py <vídeo o .mp4> --pega imagen.jpg [--segundos 0.5] [-o fichero.mp4]
        Pone la imagen encima del primer medio segundo. El sonido no se toca: la voz arranca debajo, así que ni se alarga ni
        se descuadra. Deja `renders/<vídeo>-portada.mp4` y `renders/portada.jpg` (1080x1920, para subirla además como miniatura).

    python portada.py <vídeo o .mp4> --hoja                      fotogramas con su segundo (portada-hoja.jpg)
    python portada.py <vídeo o .mp4> --at 4.0 --texto "WON'T OPEN" [--zoom 1.35] [--x 0.5] [--y 0.6] [--lugar arriba|abajo]
                      [--resalta OPEN] [--color FFD23F] [-o fichero.jpg]
        El apaño sin imagen diseñada: un fotograma con dos a cuatro palabras. A la dueña no le gustan: solo si lo pide.

Reglas y cómo se pide la imagen: `formato/PORTADA.md`. Solo usa ffmpeg (sin tarjeta y sin gastar nada).
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

LETRA = Path(__file__).resolve().parent.parent / "motor" / "fuentes" / "BarlowCondensed-SemiBold.ttf"


def _ff(*a: str) -> None:
    r = subprocess.run(["ffmpeg", "-v", "error", "-y", *a], capture_output=True, text=True)
    if r.returncode:
        sys.exit("ffmpeg no pudo: " + r.stderr.strip()[-600:])


def _master(ruta: Path) -> tuple[Path, Path]:
    """El vídeo del que sale y la carpeta donde se deja la portada."""
    if ruta.is_file():
        return ruta, ruta.parent
    m = ruta / "renders" / f"{ruta.name}.mp4"
    if not m.is_file():
        sys.exit(f"no hay máster en {m}: la portada se hace al final")
    return m, m.parent


def _medidas(video: Path) -> tuple[int, int, float]:
    d = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height:format=duration",
                                   "-of", "json", str(video)], capture_output=True, text=True, check=True).stdout)
    return d["streams"][0]["width"], d["streams"][0]["height"], float(d["format"]["duration"])


def _escapa(p: Path) -> str:
    return str(p).replace("\\", "/").replace(":", "\\:").replace("'", "\\'")


def lineas(texto: str) -> list[str]:
    """Una o dos líneas: corta por donde quedan más parejas. Un `|` en el texto manda."""
    if "|" in texto:
        return [t.strip() for t in texto.split("|") if t.strip()]
    p = texto.split()
    if len(p) < 2 or len(texto) <= 7:
        return [texto.strip()]
    k = min(range(1, len(p)), key=lambda i: max(len(" ".join(p[:i])), len(" ".join(p[i:]))))
    return [" ".join(p[:k]), " ".join(p[k:])]


def portada(video: Path, destino: Path, at: float, texto: str, zoom: float, x: float, y: float, lugar: str, resalta: str, color: str) -> None:
    w, h, dur = _medidas(video)
    if not 0 <= at < dur:
        sys.exit(f"el segundo {at} no está en el vídeo ({dur:.1f} s)")
    if len(texto.replace("|", " ").split()) > 4:
        sys.exit("la portada lleva cuatro palabras como mucho: se ve del tamaño de un sello")
    W, H = (1080, 1920) if h > w else (1920, 1080)
    cw, ch = int(w / zoom) // 2 * 2, int(h / zoom) // 2 * 2
    cx, cy = (int(min(max(c * t - k / 2, 0), t - k)) for c, t, k in ((x, w, cw), (y, h, ch)))
    ls = lineas(texto.upper())
    cuerpo = int(min(W * 0.9 / (0.47 * max(len(t) for t in ls)), H * 0.155))
    alto = int(cuerpo * 0.98)
    margen = int(H * 0.05)
    y0 = margen if lugar == "arriba" else H - margen - alto * len(ls)
    # la sombra detrás del texto, para que se lea sobre cualquier fondo
    franja = int(H * 0.5)
    caida = f"(1-Y/{franja})" if lugar == "arriba" else f"(Y/{franja})"
    f = [f"[0:v]crop={cw}:{ch}:{cx}:{cy},scale={W}:{H}:flags=lanczos,eq=saturation=1.12:contrast=1.04,unsharp=5:5:0.5[f]",
         f"color=black:s={W}x{franja},format=yuva420p,geq=lum=0:cb=128:cr=128:a='170*pow({caida},1.3)'[s]",
         f"[f][s]overlay=0:{0 if lugar == 'arriba' else H - franja}:shortest=0"]
    with tempfile.TemporaryDirectory() as tmp:
        for i, t in enumerate(ls):
            fich = Path(tmp) / f"{i}.txt"
            fich.write_text(t, encoding="utf-8")
            tinta = color if resalta and resalta.upper() in t else "FFFFFF"
            base = f"fontfile='{_escapa(LETRA)}':textfile='{_escapa(fich)}':fontsize={cuerpo}:x=(w-text_w)/2:y={y0 + i * alto}+({alto}-lh)/2"
            f[-1] += (f",drawtext={base}:fontcolor=black:borderw={max(8, cuerpo // 13)}:bordercolor=black"
                      f",drawtext={base}:fontcolor=0x{tinta}:borderw={max(2, cuerpo // 70)}:bordercolor=0x{tinta}")
        _ff("-ss", f"{at:.3f}", "-i", str(video), "-filter_complex", ";".join(f), "-frames:v", "1", "-q:v", "2", str(destino))
    if destino.stat().st_size > 2_000_000:                       # el tope de YouTube para una miniatura
        _ff("-i", str(destino), "-q:v", "5", str(destino.with_suffix(".tmp.jpg")))
        destino.with_suffix(".tmp.jpg").replace(destino)


def pega(video: Path, imagen: Path, destino: Path, segundos: float) -> None:
    """La imagen encima de los primeros `segundos`. La imagen del vídeo se codifica casi sin pérdida; el sonido se copia tal cual."""
    w, h, _ = _medidas(video)
    if not 0.2 <= segundos <= 1:
        sys.exit("--segundos va de 0.2 a 1: más es un vídeo parado, y ahí se van")
    ajusta = f"scale={w}:{h}:force_original_aspect_ratio=increase:flags=lanczos,crop={w}:{h}"
    _ff("-i", str(video), "-i", str(imagen), "-filter_complex",
        f"[1:v]{ajusta},setsar=1[p];[0:v][p]overlay=0:0:enable='lt(t,{segundos - 0.001:.3f})',format=yuv420p[v]", "-map", "[v]", "-map", "0:a?",
        "-c:v", "libx264", "-preset", "medium", "-crf", "14", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
        "-c:a", "copy", "-movflags", "+faststart", str(destino))


def hoja(video: Path, destino: Path) -> None:
    w, h, dur = _medidas(video)
    paso = max(0.5, dur / 72)
    n = int(dur / paso)
    filas = -(-n // 12)
    _ff("-i", str(video), "-vf",
        f"fps=1/{paso:.4f}:start_time=0:round=down,scale={160 if h > w else 284}:-2,drawtext=fontfile='{_escapa(LETRA)}':text='%{{eif\\:trunc(t)\\:d}}.%{{eif\\:trunc(mod(t*10\\,10))\\:d}}':"
        f"x=4:y=h-26:fontsize=22:fontcolor=yellow:box=1:boxcolor=black,tile=12x{filas}", "-frames:v", "1", "-q:v", "3", str(destino))


def main() -> int:
    a = argparse.ArgumentParser(description="La portada de un vídeo")
    a.add_argument("video")
    a.add_argument("--hoja", action="store_true")
    a.add_argument("--pega", metavar="IMAGEN")
    a.add_argument("--segundos", type=float, default=0.5)
    a.add_argument("--at", type=float)
    a.add_argument("--texto")
    a.add_argument("--zoom", type=float, default=1.35)
    a.add_argument("--x", type=float, default=0.5)
    a.add_argument("--y", type=float, default=0.6)
    a.add_argument("--lugar", choices=("arriba", "abajo"), default="arriba")
    a.add_argument("--resalta", default="")
    a.add_argument("--color", default="FFD23F")
    a.add_argument("-o", dest="salida")
    o = a.parse_args()
    video, carpeta = _master(Path(o.video))
    if o.pega:
        imagen = Path(o.pega)
        if not imagen.is_file():
            a.error(f"no está la imagen {imagen}")
        d = Path(o.salida) if o.salida else carpeta / f"{video.stem}-portada.mp4"
        pega(video, imagen, d, o.segundos)
        w, h, _ = _medidas(video)
        _ff("-i", str(imagen), "-vf", f"scale={w}:{h}:force_original_aspect_ratio=increase:flags=lanczos,crop={w}:{h}", "-frames:v", "1", "-q:v", "3",
            str(d.with_name("portada.jpg") if not o.salida else d.with_suffix(".jpg")))
    elif o.hoja:
        d = Path(o.salida) if o.salida else carpeta / "portada-hoja.jpg"
        hoja(video, d)
    else:
        if o.at is None or not o.texto:
            a.error("hacen falta --at y --texto (o --hoja para elegir)")
        if not 1 <= o.zoom <= 2.2:
            a.error("--zoom va de 1 a 2.2: más cerca se ve borroso")
        d = Path(o.salida) if o.salida else carpeta / "portada.jpg"
        portada(video, d, o.at, o.texto, o.zoom, o.x, o.y, o.lugar, o.resalta, o.color.lstrip("#"))
    print(d)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
