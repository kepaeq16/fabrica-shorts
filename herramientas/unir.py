"""Pega los capítulos de un episodio largo en un solo vídeo y comprueba que no se note por dónde (formato/LARGO.md).

    python herramientas/unir.py <salida.mp4> <capítulo> <capítulo> …      cada capítulo: su carpeta (videos/<n>) o un .mp4
    python herramientas/unir.py --mira <vídeo.mp4> 39.4 120.8 …           solo comprueba las juntas de uno ya pegado

La imagen se copia sin volver a codificarla (los capítulos tienen que salir de la misma receta de render) y el sonido se junta en
WAV, muestra a muestra, y se codifica una vez. De cada junta mira el sonido: si justo ahí hay más silencio que en los huecos normales
entre frases del propio vídeo, se oye como una pausa y como un pegado (lo que notó el dueño en el de la Maxim, el 23-12-2026). Entonces lo dice y sale con error: se arregla en la mezcla del capítulo anterior (`"enlaza": true` en su sonido.json)
y en la del siguiente (`"sigue": true`), no aquí.
"""
from __future__ import annotations

import array
import json
import math
import subprocess
import sys
import tempfile
from pathlib import Path

HUNDE = 2.0          # dB por debajo de los huecos normales del vídeo: ya se oye como una pausa
ORILLA = 0.004       # s: solo para que no chasquee el corte


def _corre(*a: object) -> str:
    r = subprocess.run([str(x) for x in a], capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"{a[0]}: {r.stderr.strip()[-600:]}")
    return r.stdout


def _master(x: str) -> Path:
    p = Path(x)
    p = p if p.is_file() else p / "renders" / f"{p.resolve().name}.mp4"
    if not p.is_file():
        sys.exit(f"no hay máster en {p}")
    return p.resolve()


def _ficha(p: Path) -> dict:
    d = json.loads(_corre("ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                          "stream=codec_name,profile,width,height,pix_fmt,r_frame_rate,nb_frames", "-of", "json", p))["streams"][0]
    a, b = d["r_frame_rate"].split("/")
    d["fps"] = int(a) / int(b)
    d["dur"] = int(d.pop("nb_frames")) / d["fps"]
    return d


def _niveles(video: Path, a: float, b: float) -> list[float]:
    """Lo fuerte que suena cada décima de segundo entre a y b, en dB."""
    a = max(0.0, a)
    r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{a:.3f}", "-t", f"{b - a:.3f}", "-i", str(video),
                        "-vn", "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True)
    m = array.array("h", r.stdout[:len(r.stdout) // 2 * 2])
    return [10 * math.log10(sum(x * x for x in m[i:i + 1600]) / 1600 / 32768 ** 2 + 1e-10) for i in range(0, len(m) - 1599, 1600)]


def juntas(video: Path, cortes: list[float]) -> int:
    malas = 0
    for t in cortes:
        # la vara: los huecos entre frases del propio vídeo (el 5 % más callado de los 25 s de antes y los 25 de después)
        lejos = sorted(_niveles(video, t - 25, t - 1) + _niveles(video, t + 1, t + 25))
        hueco = lejos[len(lejos) // 20]
        minimo = min(_niveles(video, t - 0.6, t + 0.4))
        mal = hueco - minimo > HUNDE
        malas += mal
        print(f"  junta en {t:.2f} s: {'SE OYE' if mal else 'bien'} (lo más callado, {minimo:.0f} dB; los huecos normales del vídeo, {hueco:.0f} dB)")
    return malas


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
    a = sys.argv[1:]
    if len(a) >= 3 and a[0] == "--mira":
        sys.exit(1 if juntas(Path(a[1]), [float(x) for x in a[2:]]) else 0)
    if len(a) < 3 or a[0].startswith("-"):
        sys.exit(__doc__)
    salida, caps = Path(a[0]).resolve(), [_master(x) for x in a[1:]]
    fichas = [_ficha(p) for p in caps]
    for p, f in zip(caps, fichas):
        raro = [k for k in ("codec_name", "profile", "width", "height", "pix_fmt", "fps") if f[k] != fichas[0][k]]
        if raro:
            sys.exit(f"{p.name} no es igual que el primero ({', '.join(raro)}): no se puede pegar sin volver a codificar")
    salida.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=salida.parent) as d:
        t = Path(d)
        for i, (p, f) in enumerate(zip(caps, fichas)):
            _corre("ffmpeg", "-nostdin", "-v", "error", "-y", "-i", p, "-map", "0:v:0", "-c", "copy", t / f"v{i}.mp4")
            _corre("ffmpeg", "-nostdin", "-v", "error", "-y", "-i", p, "-vn", "-af",
                   f"aresample=48000,atrim=0:{f['dur']:.4f},apad=whole_dur={f['dur']:.4f},afade=t=in:d={ORILLA},"
                   f"afade=t=out:st={f['dur'] - ORILLA:.4f}:d={ORILLA}", "-c:a", "pcm_s24le", t / f"a{i}.wav")
        (t / "v.txt").write_text("".join(f"file v{i}.mp4\nduration {f['dur']:.6f}\n" for i, f in enumerate(fichas)), encoding="utf-8")
        (t / "a.txt").write_text("".join(f"file a{i}.wav\n" for i in range(len(caps))), encoding="utf-8")
        _corre("ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "concat", "-i", t / "a.txt", "-c", "copy", t / "a.wav")
        _corre("ffmpeg", "-nostdin", "-v", "fatal", "-y", "-f", "concat", "-i", t / "v.txt", "-i", t / "a.wav", "-map", "0:v", "-map", "1:a",
               "-c:v", "copy", "-c:a", "aac", "-b:a", "320k", "-movflags", "+faststart", salida)
    cortes, s = [], 0.0
    print(f"{salida.name}: {sum(f['dur'] for f in fichas):.2f} s\nCapítulos de YouTube:")
    for p, f in zip(caps, fichas):
        print(f"  {int(s) // 60}:{int(s) % 60:02d}  {p.stem}")
        s += f["dur"]
        cortes.append(s)
    malas = juntas(salida, cortes[:-1])
    if malas:
        sys.exit(f"{malas} junta(s) se oyen: arréglalas en la mezcla de los capítulos (formato/LARGO.md) y vuelve a pegar")


if __name__ == "__main__":
    main()
