"""El piloto automático (el dueño, 31-12-2026: «un short al día de manera totalmente automática»): mantiene una reserva de
shorts en español terminados para que cada día haya uno que publicar.

    python piloto.py            una vuelta: si la reserva está corta, piensa una idea, hace el vídeo y lo deja en la salida
    python piloto.py salida     solo rehace la salida (index.json) con lo que ya está terminado

Lo lanza el temporizador `fabrica-piloto` de la VPS dos veces al día. Aquí NO se publica: lo hace la tarea diaria de Claude, que
lee la salida (una carpeta de la web con un nombre que no se adivina, PILOTO_SALIDA y PILOTO_URL), mira la hoja de fotogramas
y programa el short con Zernio. Un vídeo sale de la reserva cuando su título ya está en el canal.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import time
import unicodedata
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(RAIZ / "panel"), str(RAIZ / "herramientas")]
VIDEOS = RAIZ / "videos"
SALIDA = Path(os.environ.get("PILOTO_SALIDA") or RAIZ / "salida")
URL = (os.environ.get("PILOTO_URL") or "").rstrip("/")
CUENTA = os.environ.get("PILOTO_CUENTA") or ""
CANAL = "UCY-RHFamW6FIh1bkj1fakyA"
RESERVA = 3                       # los que tiene que haber hechos y sin publicar
TOPE_CUPO = 80                    # % del cupo semanal: lo que queda es para el dueño
LIBRES_GB = 6
# temas que entiende cualquiera; se turnan
NICHOS = ["historia", "ciencia", "inventos", "guerra", "espacio", "naturaleza", "salud", "crimen"]
ESTADO = Path(os.environ.get("NOCTURNO_DATOS") or RAIZ / "panel" / "datos") / "piloto.json"


def di(*a) -> None:
    print(time.strftime("%d-%m %H:%M"), *a, flush=True)


def llano(t: str) -> str:
    t = unicodedata.normalize("NFD", t.lower()).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")


def lee() -> dict:
    try:
        return json.loads(ESTADO.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {"videos": [], "turno": 0}


def guarda(e: dict) -> None:
    ESTADO.write_text(json.dumps(e, ensure_ascii=False, indent=1), encoding="utf-8")


def hecho(n: str) -> bool:
    return (VIDEOS / n / "renders" / f"{n}.mp4").is_file() and (VIDEOS / n / "INFORME.md").is_file()


def publicados() -> set[str]:
    import temas
    try:
        return {llano(s["titulo"]) for s in temas.shorts_del_canal(CANAL)}
    except Exception as x:
        di("no se pudo leer el canal:", x)
        return set()


def ficha(n: str) -> dict:
    v = VIDEOS / n
    m = v / "renders" / f"{n}.mp4"
    d = (v / "renders" / "descripcion.txt").read_text(encoding="utf-8")
    titulos = [re.sub(r"^\s*(\d+[.)]|[-·])\s*", "", x).strip() for x in re.split(r"\n\s*\n", d.strip())[0].splitlines()]
    titulos = [x.strip("«»\"") for x in titulos if x and not re.match(r"(?i)t[ií]tulos?\b", x)][:3]
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(m)],
                               capture_output=True, text=True).stdout or 0)
    SALIDA.mkdir(parents=True, exist_ok=True)
    if not (SALIDA / f"{n}.mp4").is_file() or (SALIDA / f"{n}.mp4").stat().st_mtime < m.stat().st_mtime:
        shutil.copyfile(m, SALIDA / f"{n}.parte")
        os.replace(SALIDA / f"{n}.parte", SALIDA / f"{n}.mp4")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(m), "-vf", f"fps={27.5 / max(dur, 1):.4f},scale=200:-2,tile=9x3:padding=3",
                        "-frames:v", "1", "-q:v", "5", str(SALIDA / f"{n}.jpg")])
    return {"id": n, "titulos": titulos, "duracion": round(dur, 2), "video": f"{URL}/{n}.mp4", "hoja": f"{URL}/{n}.jpg",
            "guion": (v / "guion.txt").read_text(encoding="utf-8"), "descripcion": d,
            "informe": (v / "INFORME.md").read_text(encoding="utf-8")[:3500]}


def salida(e: dict) -> list[dict]:
    fuera = publicados()
    lista = []
    for x in e["videos"]:
        n = x["id"]
        if not hecho(n) or (VIDEOS / n / "ESPERA").exists():        # ESPERA: se le está cambiando algo, que no salga todavía
            continue
        f = ficha(n)
        if x.get("publicado") or any(llano(t) in fuera for t in f["titulos"]):
            x["publicado"] = x.get("publicado") or time.strftime("%Y-%m-%d")
            for r in (SALIDA / f"{n}.mp4", SALIDA / f"{n}.jpg"):
                r.unlink(missing_ok=True)
            # de los vídeos del piloto ya publicados se queda el máster y lo escrito; lo de trabajar se tira
            for r in ("tmp", "fotos", "renders/manos-previa", "renders/manos-render"):
                shutil.rmtree(VIDEOS / n / r, ignore_errors=True)
            continue
        lista.append(f)
    SALIDA.mkdir(parents=True, exist_ok=True)
    (SALIDA / "index.json").write_text(json.dumps({"actualizado": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "ultimo": e.get("ultimo", ""),
                                                   "listos": lista}, ensure_ascii=False, indent=1), encoding="utf-8")
    guarda(e)
    return lista


def cupo() -> float:
    r = subprocess.run([sys.executable, "herramientas/cupo.py", CUENTA], cwd=RAIZ, capture_output=True, text=True).stdout
    m = re.search(r"semanal\s+([\d.]+)", r)
    return float(m.group(1)) if m else 0.0


def nuevo(e: dict) -> str:
    import cuentas
    import ideas
    nicho = NICHOS[e["turno"] % len(NICHOS)]
    e["turno"] += 1
    guarda(e)
    r = ideas.genera(Path(CUENTA), cuentas._claude_bin(), cuentas._entorno_cli(Path(CUENTA)), nicho, "es-ES", "claude-opus-5-6", ideas.de_videos())
    if r["competencia"]["saturada"]:
        raise RuntimeError("la idea ya está muy vista: se deja para la próxima vuelta")
    n = f"d{time.strftime('%m%d')}-" + (llano(r["ficha"].get("protagonista") or r["idea"][:40])[:34].strip("-") or nicho)
    if (VIDEOS / n).exists():
        n += time.strftime("-%H%M")
    di("idea:", nicho, "·", n, "·", r["idea"][:160].replace("\n", " "))
    subprocess.run([sys.executable, "fabrica.py", "nuevo", n, "--idioma", "es-ES", "--nicho", nicho, "--modelo", "claude-opus-5-6",
                    "--formato", r["formato"], "--duracion", "36", "--detalle", "--idea", r["idea"]], cwd=RAIZ, check=True)
    e["videos"].append({"id": n, "nicho": nicho, "empezado": time.strftime("%Y-%m-%d"), "intentos": 0})
    guarda(e)
    return n


def main() -> None:
    e = lee()
    listos = salida(e)
    if sys.argv[1:] == ["salida"]:
        return di("listos:", [x["id"] for x in listos])
    if len(listos) >= RESERVA:
        e["ultimo"] = "reserva llena"
    elif shutil.disk_usage(VIDEOS).free < LIBRES_GB * 1e9:
        e["ultimo"] = f"PARADO: quedan menos de {LIBRES_GB} GB en el disco"
    elif cupo() >= TOPE_CUPO:
        e["ultimo"] = f"PARADO: el cupo semanal pasa del {TOPE_CUPO} %"
    else:
        try:
            # lo que se quedó a medias se acaba antes de empezar otro
            n = next((x["id"] for x in e["videos"] if not hecho(x["id"]) and x.get("intentos", 0) < 3), None) or nuevo(e)
            x = next(x for x in e["videos"] if x["id"] == n)
            x["intentos"] = x.get("intentos", 0) + 1
            guarda(e)
            with (VIDEOS / n / "orquestador.log").open("a", encoding="utf-8") as f:
                subprocess.run([sys.executable, "fabrica.py", "producir", n, "--cuenta", CUENTA, "--tope-cupo", str(TOPE_CUPO + 5), "--max-min", "300"],
                               cwd=RAIZ, stdout=f, stderr=f)
            e["ultimo"] = f"{n}: " + ("terminado" if hecho(n) else "sin terminar, se retoma en la próxima vuelta")
        except Exception as x:
            e["ultimo"] = f"FALLO: {str(x)[:300]}"
    di(e["ultimo"])
    di("listos:", [x["id"] for x in salida(e)])


if __name__ == "__main__":
    main()
