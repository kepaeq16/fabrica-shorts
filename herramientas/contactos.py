"""El inspector de contactos: ¿hay algo que se meta dentro de otra cosa? (un cuerpo en una pared, una mano en un objeto)

    python herramientas/contactos.py <vídeo o .mp4> [--de 6 --a 12] [--json salida.json]

Existe porque el dueño lo ha tenido que decir dos veces (la culata dentro del hombro; el tripulante incrustado en el costado del
avión) con la regla ya escrita (`formato/DETALLE.md` § 7 bis): quien monta el plano sabe lo que quería enseñar y no lo ve. Este
mira a ciegas, sin guion ni plan, solo los fotogramas: una pasada busca (dos fotos por segundo) y otra confirma cada fallo de cerca,
en tres instantes. Sale con 0 si está limpio, con 1 si hay fallos y con 2 si no se ha podido mirar.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ganchos  # noqa: E402  (pone la cuenta de la fábrica si se lanza a mano)


def _pregunta(carpeta: Path, texto: str):
    return ganchos._claude(texto, carpeta, lee=True)

POR_SEGUNDO = 2
TANDA = 8
RAIZ = Path(__file__).resolve().parents[1]

QUE = """These are frames of a 3D cartoon. You are looking for ONE kind of mistake only: solid things that pass through each other
(clipping). A body or limb embedded in a wall, floor or vehicle; a panel, bar, cloth or flap cutting across a chest, face or arm as
if the person were pushed through it; a hand sunk inside an object or a surface; an object inside a body; two bodies mixed.
NOT a mistake: things that only touch, or one simply standing in front of the other; a foot or body going through an opening when
you can see free space around it; the flat captions, letters and labels; fire, smoke, liquid, snow; cut-away or X-ray views; motion
blur; a stylised body (big head, tube arms, clothes and straps that sit on it)."""


def _duracion(mp4: Path) -> float:
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(mp4)],
                       capture_output=True, text=True, check=True)
    return float(r.stdout)


def _foto(mp4: Path, t: float, destino: Path, ancho: int) -> None:
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", str(mp4), "-frames:v", "1", "-vf", f"scale={ancho}:-2",
                    "-q:v", "3", str(destino)], check=True)


def _busca(mp4: Path, tiempos: list[float]) -> list[dict] | None:
    with tempfile.TemporaryDirectory() as d:
        for t in tiempos:
            _foto(mp4, t, Path(d) / f"{t:05.2f}.jpg", 640)
        r = _pregunta(Path(d), f"""{QUE}

Open every picture, one by one: {', '.join(f'{t:05.2f}.jpg' for t in tiempos)}. The name is the second of the video. In each one, go
person by person (chest, chin, both arms, both hands, legs) and ask what surface is next to it and which of the two is in front.
Answer only with JSON, one entry per different mistake (empty list if there is none):
{{"faults": [{{"from": 7.0, "to": 9.5, "what": "what goes through what, in 20 words", "where": "where in the picture"}}]}}""")
    if not isinstance(r, dict) or not isinstance(r.get("faults"), list):
        return None
    sale = []
    for f in r["faults"]:
        try:
            de, a = float(f["from"]), float(f.get("to") or f["from"])
        except (KeyError, TypeError, ValueError):
            continue
        sale.append({"de": max(tiempos[0], min(de, a)), "a": min(tiempos[-1], max(de, a)), "que": str(f.get("what") or ""),
                     "donde": str(f.get("where") or "")})
    return sale


def _confirma(mp4: Path, fallo: dict) -> dict:
    """Otro, con las fotos grandes: si no lo ve claro, no es un fallo (si no contesta, se queda como dudoso)."""
    de, a = fallo["de"], fallo["a"]
    with tempfile.TemporaryDirectory() as d:
        tiempos = sorted({round(x, 2) for x in ((de, (de + a) / 2, a) if a > de else (de, de + 0.15))})
        for t in tiempos:
            _foto(mp4, t, Path(d) / f"{t:05.2f}.jpg", 1080)
        r = _pregunta(Path(d), f"""{QUE}

Someone says that in {', '.join(f'{t:05.2f}.jpg' for t in tiempos)} there is this mistake: "{fallo['que']}" ({fallo['donde']}).
Open them and check it yourself; they are often wrong. Would a normal viewer on a phone notice it?
Answer only with JSON: {{"real": true/false, "severity": 1-3, "why": "in 20 words"}} (3: it jumps out; 2: noticeable; 1: only if you look for it)""")
    if not isinstance(r, dict) or "real" not in r:
        return {**fallo, "real": None, "gravedad": 2}
    try:
        g = int(r.get("severity") or 1)
    except (TypeError, ValueError):
        g = 1
    return {**fallo, "real": bool(r["real"]), "gravedad": g, "por": r.get("why")}


def _seguro(f, *a):
    try:
        return f(*a)
    except (subprocess.SubprocessError, OSError):
        return None


def mira(mp4: Path, de: float = 0.0, a: float | None = None) -> dict:
    fin = min(a if a is not None else 1e9, _duracion(mp4) - 0.1)
    tiempos = [round(de + k / POR_SEGUNDO, 2) for k in range(int((fin - de) * POR_SEGUNDO) + 1)]
    tandas = [tiempos[i:i + TANDA] for i in range(0, len(tiempos), TANDA)]
    if not ganchos._ENV:
        ganchos._ENV.update(ganchos._entorno())          # antes de repartir en hilos
    with ThreadPoolExecutor(4) as ex:
        vistas = list(ex.map(lambda t: _seguro(_busca, mp4, t), tandas))
        dichos = [f for v in vistas for f in (v or [])]
        fallos = [x or {**f, "real": None, "gravedad": 2} for f, x in zip(dichos, ex.map(lambda f: _seguro(_confirma, mp4, f), dichos))]
    return {"sin_mirar": [[t[0], t[-1]] for t, v in zip(tandas, vistas) if v is None],
            "fallos": [f for f in fallos if f["real"] is not False and f["gravedad"] >= 2],
            "leves": [f for f in fallos if f["real"] and f["gravedad"] < 2],
            "descartados": [f for f in fallos if f["real"] is False]}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("video")
    p.add_argument("--de", type=float, default=0.0)
    p.add_argument("--a", type=float)
    p.add_argument("--json", type=Path)
    o = p.parse_args()
    v = Path(o.video)
    if not v.is_file():
        c = v if v.is_dir() else RAIZ / "videos" / o.video
        v = next((x for x in (c / "renders" / f"{c.name}.mp4", c / "renders" / "previa.mp4") if x.is_file()), v)
    if not v.is_file():
        sys.exit(f"No encuentro el vídeo {o.video}")
    r = mira(v, o.de, o.a)
    if o.json:
        o.json.write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding="utf-8")
    for f in r["fallos"]:
        print(f"FALLO {f['de']:.1f}-{f['a']:.1f} s (gravedad {f['gravedad']}{', sin confirmar' if f['real'] is None else ''}): {f['que']} [{f['donde']}]")
    print(f"{len(r['fallos'])} fallos, {len(r['leves'])} leves, {len(r['descartados'])} descartados al mirarlos de cerca")
    for d in r["sin_mirar"]:
        print(f"SIN MIRAR {d[0]}-{d[1]} s: Claude no contestó")
    sys.exit(1 if r["fallos"] else 2 if r["sin_mirar"] else 0)
