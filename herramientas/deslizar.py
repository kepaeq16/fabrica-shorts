"""La prueba del dedo: ¿se quedaría viéndolo alguien que solo ve los dos primeros segundos?

    python deslizar.py puntua <vídeo o arranque> [...]     nota de 0 a 100 de cada arranque, y qué cree que ve
    python deslizar.py ordena <vídeo o arranque> [...]     los compara entre sí (acierta menos que la nota: ver abajo)
    python deslizar.py preve <vídeo o arranque> [...]      qué % se quedaría de verdad, viendo antes los nuestros con su dato real
    python deslizar.py calibra <medidos.json>              ¿acierta? contra lo que midió YouTube («Se quedaron viendo»)

Un vídeo es su carpeta o su .mp4; un arranque, la carpeta de su miniescena (con su index.html, su palabras.json y las fotos
de `fotos.py <carpeta> --at 0,0.5,1,1.8`). `medidos.json`: {"grupo": {"carpeta del vídeo": 77.5, …}, …}; el orden se mira dentro de
cada grupo (un canal), no entre canales.

Lo que decide si un Short sale de sus primeras 1.200 visitas es cuánta gente no lo desliza (medido el 22-12-2026: en el canal
español, los siete con un 76 % o más hicieron de 3.200 a 46.000; los cinco con menos del 73 %, de 1.250 a 1.900). El jurado
mira a ciegas: corre en una carpeta vacía, sin la biblia ni el guion ni el nombre del vídeo, y solo ve una tira de cuatro
fotogramas (0, 0,5, 1 y 1,8 s) y lo que dice la voz hasta ahí. Varios jurados por arranque; vale la media.

**Cuánto acierta** (22-12-2026, con 23 vídeos ya medidos y dos pasadas): de cada diez parejas, la nota acierta cuál retuvo
más en seis o siete, y en siete en el canal inglés; `ordena` acierta menos. Donde es de fiar es arriba: los cinco con 56 o
más en las dos pasadas retuvieron a un 73 % o más. Abajo se equivoca (el espejo de los estorninos: un 30, y retuvo a un
86,8 %). Así que un 55 o más es buena señal; un 35 no demuestra que sea malo. Son pocos vídeos: se repite al tener más.
"""
from __future__ import annotations

import json
import os
import random
import re
import shutil
import statistics
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

MODELO = os.environ.get("CLAUDE_CODE_SUBAGENT_MODEL") or "claude-opus-5-6"
INSTANTES = (0.0, 0.5, 1.0, 1.8)
VOTOS = 3
VUELTAS = 6         # cuántas veces se barajan los grupos al ordenar
GRUPO = 5

QUIEN = """You are scrolling YouTube Shorts on your phone, bored, thumb already moving. You are not a critic and you don't care
how well it is made. Each picture below is one Short: four frames, left to right, from its first two seconds, and the words the
narrator has said by then. You swipe away the moment something looks ordinary, confusing or like a lesson. You stay only if you
instantly get what you are looking at AND something about it makes you need to know what happens next. Most Shorts get swiped."""


def tira(origen: Path, destino: Path) -> str:
    """Deja en `destino` la tira de fotogramas y devuelve lo que dice la voz en esos segundos."""
    if origen.suffix.lower() in (".jpg", ".jpeg", ".png"):
        shutil.copyfile(origen, destino)
        texto = origen.with_suffix(".txt")
        return texto.read_text(encoding="utf-8").strip() if texto.is_file() else ""
    carpeta = origen if origen.is_dir() else origen.parent.parent
    mp4 = origen if origen.is_file() else carpeta / "renders" / f"{carpeta.name}.mp4"
    if not mp4.is_file():
        mp4 = carpeta / "renders" / "previa.mp4"
    cmd = ["ffmpeg", "-v", "error", "-y"]
    for t in INSTANTES:
        cmd += ["-ss", str(t), "-i", str(mp4)]
    palabras_de = carpeta / "voz" / "palabras.json"
    if (carpeta / "index.html").is_file():                    # la miniescena de un arranque: sus fotos
        fotos = sorted(carpeta.glob("fotos/*/t*.jpg"))[:len(INSTANTES)]
        if len(fotos) < len(INSTANTES):
            sys.exit(f"{carpeta}: faltan sus fotos (python herramientas/fotos.py {carpeta} --at {','.join(f'{t:g}' for t in INSTANTES)})")
        cmd = ["ffmpeg", "-v", "error", "-y"] + [x for f in fotos for x in ("-i", str(f))]
        palabras_de = carpeta / "palabras.json"
    n = len(INSTANTES)
    filtro = "".join(f"[{i}:v]trim=end_frame=1,scale=320:-2[f{i}];" for i in range(n)) + "".join(f"[f{i}]" for i in range(n)) + f"hstack={n}"
    subprocess.run(cmd + ["-filter_complex", filtro, "-frames:v", "1", "-q:v", "3", str(destino)], check=True)
    try:
        palabras = json.loads(palabras_de.read_text(encoding="utf-8"))
        return " ".join(p["texto"] for p in palabras if p["ini"] < INSTANTES[-1] + 0.2)
    except (OSError, ValueError, KeyError, TypeError):
        return ""


def _pregunta(carpeta: Path, texto: str):
    # sin las marcas de la sesión que lo llama: el jurado es una sesión aparte, no una dentro de otra
    env = {k: v for k, v in os.environ.items() if k != "CLAUDECODE" and not k.startswith(("CLAUDE_CODE_ENTRY", "CLAUDE_CODE_SS", "CLAUDE_CODE_SESSION"))}
    r = subprocess.run([os.environ.get("FABRICA_CLAUDE_BIN") or shutil.which("claude") or "claude", "-p", "--model", MODELO,
                        "--allowedTools", "Read", "--output-format", "json"],
                       input=texto, cwd=carpeta, env=env, capture_output=True, text=True, encoding="utf-8", timeout=400)
    try:
        dicho = json.loads(r.stdout).get("result") or ""
        return json.loads(re.search(r"[\[{].*[\]}]", dicho, re.S).group())
    except (ValueError, AttributeError):
        return None


def _seguro(f, *a):
    try:
        return f(*a)
    except (subprocess.SubprocessError, OSError):
        return None


def _prepara(origenes: list[Path], tmp: Path) -> list[str]:
    return [tira(o, tmp / f"{i:02d}.jpg") for i, o in enumerate(origenes)]


def puntua(origenes: list[Path], votos: int = VOTOS) -> list[dict]:
    with tempfile.TemporaryDirectory() as d:
        tmp = Path(d)
        voces = _prepara(origenes, tmp)

        def uno(i: int):
            c = tmp / f"p{i}-{random.random()}"
            c.mkdir()
            shutil.copyfile(tmp / f"{i:02d}.jpg", c / "short.jpg")
            return _pregunta(c, f"""{QUIEN}

Look at short.jpg. The narrator says: "{voces[i]}"

Out of 100 people like you, how many would NOT swipe away? Answer only with JSON:
{{"sees": "what you think you are looking at, in 12 words", "stay": 0-100, "why": "in 15 words"}}""")
        trabajos = [i for i in range(len(origenes)) for _ in range(votos)]
        with ThreadPoolExecutor(6) as ex:
            dichos = list(ex.map(lambda i: _seguro(uno, i), trabajos))
    sale = []
    for i, o in enumerate(origenes):
        v = [x for k, x in zip(trabajos, dichos) if k == i and isinstance(x, dict) and isinstance(x.get("stay"), (int, float))]
        sale.append({"video": o.name, "nota": round(statistics.mean(x["stay"] for x in v), 1) if v else None, "votos": len(v),
                     "ve": [x.get("sees") for x in v], "por": [x.get("why") for x in v]})
    return sale


def ordena(origenes: list[Path], vueltas: int = VUELTAS) -> list[dict]:
    """De mejor a peor: se barajan en grupos de cinco, cada jurado ordena el suyo, y la nota es a qué parte de los demás gana."""
    n = len(origenes)
    gana: dict[int, list[float]] = {i: [] for i in range(n)}
    with tempfile.TemporaryDirectory() as d:
        tmp = Path(d)
        voces = _prepara(origenes, tmp)
        grupos = []
        for _ in range(vueltas):
            orden = random.sample(range(n), n)
            k = max(1, round(n / GRUPO))
            grupos += [g for g in (orden[j::k] for j in range(k)) if len(g) > 1]

        def uno(g: list[int]):
            c = tmp / f"o{random.random()}"
            c.mkdir()
            for j, i in enumerate(g):
                shutil.copyfile(tmp / f"{i:02d}.jpg", c / f"{chr(65 + j)}.jpg")
            lista = "\n".join(f'{chr(65 + j)}.jpg: "{voces[i]}"' for j, i in enumerate(g))
            r = _pregunta(c, f"""{QUIEN}

Look at every picture. What the narrator says in each:
{lista}

Order them from the one the fewest people swipe away to the one most people swipe away. Answer only with a JSON list of
letters, all of them, like ["B", "A", "C"].""")
            letras = [str(x).strip()[:1].upper() for x in r] if isinstance(r, list) else []
            return [g[ord(x) - 65] for x in letras] if sorted(letras) == [chr(65 + j) for j in range(len(g))] else None
        with ThreadPoolExecutor(6) as ex:
            for r in ex.map(lambda g: _seguro(uno, g), grupos):
                for puesto, i in enumerate(r or []):
                    gana[i].append(1 - puesto / (len(r) - 1))
    sale = [{"video": o.name, "nota": round(100 * statistics.mean(gana[i]), 1) if gana[i] else None, "votos": len(gana[i])}
            for i, o in enumerate(origenes)]
    return sorted(sale, key=lambda x: -(x["nota"] if x["nota"] is not None else -1))


def _puestos(v: list[float]) -> list[float]:
    return [sum(y < x for y in v) + (sum(y == x for y in v) - 1) / 2 for x in v]


def _datos() -> Path:
    raiz = Path(os.environ.get("FABRICA_VIDEOS") or Path(__file__).resolve().parents[1] / "videos").resolve()
    return raiz.parent / "deslizar"


def _ejemplos(grupo: str | None = None) -> dict[str, dict]:
    """Los vídeos ya medidos en YouTube, con su tira (se hace una vez y se guarda junto a `medidos.json`)."""
    d = _datos()
    try:
        medidos = json.loads((d / "medidos.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    sale = {}
    (d / "tiras").mkdir(parents=True, exist_ok=True)
    for g, lista in medidos.items():
        if grupo and g != grupo:
            continue
        for n, real in lista.items():
            j, t = d / "tiras" / f"{n}.jpg", d / "tiras" / f"{n}.txt"
            if not t.is_file():
                try:
                    t.write_text(tira(d.parent / "videos" / n, j), encoding="utf-8")
                except (OSError, subprocess.SubprocessError):
                    continue
            if j.is_file():
                sale[n] = {"tira": j, "dice": t.read_text(encoding="utf-8"), "real": real}
    return sale


def preve(origenes: list[Path], votos: int = VOTOS, grupo: str | None = "ingles", cuantos: int = 9) -> list[dict]:
    """La misma pregunta, pero enseñando antes nuestros vídeos con lo que midió YouTube: cada jurado ve otros ejemplos."""
    ej = _ejemplos(grupo)
    if len(ej) < 6:
        return [{"video": o.name, "previsto": None, "votos": 0} for o in origenes]
    with tempfile.TemporaryDirectory() as dd:
        tmp = Path(dd)
        voces = _prepara(origenes, tmp)

        def uno(i: int):
            c = tmp / f"v{i}-{random.random()}"
            c.mkdir()
            shutil.copyfile(tmp / f"{i:02d}.jpg", c / "new.jpg")
            otros = [k for k in ej if k != origenes[i].name]
            elige = random.sample(otros, min(cuantos, len(otros)))
            lista = []
            for j, k in enumerate(elige):
                shutil.copyfile(ej[k]["tira"], c / f"ex{j + 1}.jpg")
                lista.append(f'ex{j + 1}.jpg — narrator: "{ej[k]["dice"]}" — REAL: {ej[k]["real"]:g}% did not swipe away')
            return _pregunta(c, f"""You predict how many people keep watching a YouTube Short instead of swiping it away in the first two seconds.
Each picture is one Short: four frames, left to right, from its first two seconds.

These are real Shorts of the same channel, with what YouTube measured:
{chr(10).join(lista)}

Look at every example picture, compare the high ones with the low ones, and work out what THIS audience stays for (it may not be
what you would expect). Then look at new.jpg. Its narrator says: "{voces[i]}"

What percentage will YouTube measure for new.jpg? Use the whole range the examples show. Answer only with JSON:
{{"pattern": "what separates high from low here, in 20 words", "stay": 0-100, "why": "in 15 words"}}""")
        trabajos = [i for i in range(len(origenes)) for _ in range(votos)]
        with ThreadPoolExecutor(6) as ex:
            dichos = list(ex.map(lambda i: _seguro(uno, i), trabajos))
    sale = []
    for i, o in enumerate(origenes):
        v = [x for k, x in zip(trabajos, dichos) if k == i and isinstance(x, dict) and isinstance(x.get("stay"), (int, float))]
        sale.append({"video": o.name, "previsto": round(statistics.mean(x["stay"] for x in v), 1) if v else None, "votos": len(v),
                     "patron": [x.get("pattern") for x in v], "por": [x.get("why") for x in v]})
    return sale


def acierto(notas: list[float], reales: list[float]) -> dict:
    """La correlación de orden (1: el mismo orden; 0: al azar) y en qué parte de las parejas acierta cuál va mejor."""
    a, b = _puestos(notas), _puestos(reales)
    parejas = [(i, j) for i in range(len(a)) for j in range(i) if b[i] != b[j]]
    bien = sum(1.0 if (a[i] - a[j]) * (b[i] - b[j]) > 0 else 0.5 if a[i] == a[j] else 0.0 for i, j in parejas)
    orden = statistics.correlation(a, b) if len(set(a)) > 1 and len(set(b)) > 1 else 0.0
    return {"orden": round(orden, 2), "parejas": round(100 * bien / max(1, len(parejas)), 1), "n": len(a)}


def calibra(fichero: Path) -> None:
    raiz = Path(os.environ.get("FABRICA_VIDEOS") or Path(__file__).resolve().parents[1] / "videos")
    for grupo, medidos in json.loads(fichero.read_text(encoding="utf-8")).items():
        rutas = [raiz / k for k in medidos]
        notas = {x["video"]: x for x in puntua(rutas)}
        orden = {x["video"]: x["nota"] for x in ordena(rutas)}
        prev = {x["video"]: x for x in preve(rutas, grupo=grupo)}              # cada uno, sin verse a sí mismo
        print(f"\n== {grupo}\n real  nota  orden  previsto  vídeo")
        for k, real in sorted(medidos.items(), key=lambda x: -x[1]):
            print(f"{real:5}  {notas[k]['nota']!s:>5} {orden[k]!s:>5} {prev[k]['previsto']!s:>5}  {k[:26]} | {(notas[k]['ve'] or [''])[0]}")
        print("lo que ven que separa a unos de otros:", *[f"  - {x}" for v in list(prev.values())[:6] for x in v["patron"][:1]], sep="\n")
        for que, d in (("nota", {k: v["nota"] for k, v in notas.items()}), ("orden", orden),
                       ("previsto", {k: v["previsto"] for k, v in prev.items()})):
            si = [k for k in medidos if d.get(k) is not None]
            print(que, acierto([d[k] for k in si], [medidos[k] for k in si]))


if __name__ == "__main__":
    if len(sys.argv) < 3 or sys.argv[1] not in ("puntua", "ordena", "preve", "calibra"):
        sys.exit(__doc__)
    if sys.argv[1] == "calibra":
        calibra(Path(sys.argv[2]))
    else:
        print(json.dumps({"puntua": puntua, "ordena": ordena, "preve": preve}[sys.argv[1]]([Path(x) for x in sys.argv[2:]]), ensure_ascii=False, indent=1))
