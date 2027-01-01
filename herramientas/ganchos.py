"""El motor de ganchos: escribe muchas primeras frases, tira las flojas y deja las tres mejores, con lo aprendido de shorts reales.

    python ganchos.py escribe <idea.txt o carpeta del vídeo> [--idioma es] [--formato historia] [-o ganchos.json]
    python ganchos.py nota "primera frase" ["otra" …] [--ve "qué se ve en el primer fotograma"]
    python ganchos.py junta | mira | aprende | prueba          rehacer el estudio (una vez al mes basta; se corre en la VPS)

Cómo trabaja: escribe 24 desde cuatro ángulos, cada uno con su primer fotograma; alguien que no sabe la historia tira los que
no se entienden; otro tira los que no son verdad; los demás compiten de dos en dos, y salen los tres mejores **de ideas
distintas**. Son unas 25 preguntas cortas a Claude y ningún otro gasto.

**Cuánto acierta el jurado** (24-12-2026, 196 parejas de un éxito y un flojo del mismo canal, en 109 canales): 55 % (± 3,5), y 64 %
cuando lo ve claro. Una moneda, 50 %. Así que **menos de 10 puntos es un empate**, y quien decide de verdad es YouTube. Lo que
gana seguro es lo otro: elegir entre 24 y no entre 3, y no abrir con algo que no se entiende. Se probó y no mejoró: enseñarle
60 resultados reales (53 %), enseñarle el fotograma (57 % frente a 60 % en otra tanda de 141) y una fórmula con 26 etiquetas (55 %).

Cómo se estudió: `junta` busca canales de shorts narrados como los nuestros y, **de cada canal**, coge sus éxitos y los flojos
publicados cerca: el mismo canal y la misma época, así que lo que cambia es la idea y cómo se abre. `mira` los etiqueta a ciegas
(sin decir cuántas visitas tienen) y `aprende` cuenta qué separa unos de otros. Lo que salió, en `formato/GANCHOS.md`. Los
títulos ajenos se quedan en `datos/ganchos/`: se estudian, no se copian, y no entran en el repositorio.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import random
import re
import shutil
import statistics
import subprocess
import sys
import tempfile
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
DATOS = Path(os.environ.get("NOCTURNO_DATOS") or RAIZ / "panel" / "datos") / "ganchos"
PESOS = DATOS / "resultado.json"
MODELO = os.environ.get("CLAUDE_CODE_SUBAGENT_MODEL") or "claude-opus-5-6"
HILOS = 5

# Lo que se mira de cada arranque. Los de la frase valen antes de dibujar nada; los de la imagen (i_), cuando hay fotograma.
RASGOS = {
    "persona": "the subject is one specific person or character (a man, a boy, she, a named person), not a thing or a group (0/1)",
    "accion": "somebody or something DOES a concrete physical action, told with an action verb (0/1)",
    "imposible": "how impossible, absurd or like a mistake the claim sounds to someone who knows nothing about it (0-3)",
    "choque": "it joins two things that contradict each other: a stupid act that worked, a danger that saves, a thing used backwards (0/1)",
    "peligro": "somebody could die or be badly hurt (0/1)",
    "cotidiano": "it is about an object, animal, body part or place that everybody has seen or used (0/1)",
    "famoso": "it names a brand, person, country, war or event that almost everybody knows (0/1)",
    "tu": "it talks to the viewer or puts the viewer inside (you, your) (0/1)",
    "pregunta": "it is written as a question (0/1)",
    "porque": "it promises an explanation (why, how, the reason, what happens if) (0/1)",
    "numero": "it has a concrete number or quantity (0/1)",
    "falta": "how much it leaves open: you need one missing thing and you know exactly which (0-3)",
    "destripa": "it already gives the answer or the ending away (0/1)",
    "concreto": "how easily you can picture it with your eyes closed (0-3)",
    "jerga": "it uses a technical word, model name or proper noun that most people do not know (0/1)",
    "extremo": "it claims a record or a superlative (most, biggest, only, never, deadliest) (0/1)",
    "prohibido": "crime, trick, secret, cheating, something forbidden or hidden (0/1)",
    "asco": "it is gross, bodily or creepy (0/1)",
    "animal": "an animal is the protagonist (0/1)",
    "i_claro": "PICTURE: how fast you understand what is happening in it, without the words (0-3)",
    "i_raro": "PICTURE: how strange or wrong the thing it shows looks (0-3)",
    "i_accion": "PICTURE: caught in the middle of an action, not standing still (0/1)",
    "i_cara": "PICTURE: a face with a strong emotion, big enough to read on a phone (0/1)",
    "i_peligro": "PICTURE: visible danger (0/1)",
    "i_cerca": "PICTURE: one thing fills most of it, instead of a wide view (0/1)",
    "i_texto": "PICTURE: big words on it (subtitles count) (0/1)",
    "i_cumple": "PICTURE: it already shows what the words promise (0/1)",
}
MAXIMO = {k: 3 if "(0-3)" in v else 1 for k, v in RASGOS.items()}


# ------------------------------------------------------------------------------------------------ Claude

def _entorno() -> dict:
    """La cuenta de la fábrica; dentro de una sesión suya ya viene puesta."""
    env = {k: v for k, v in os.environ.items() if k != "CLAUDECODE" and not k.startswith(("CLAUDE_CODE_ENTRY", "CLAUDE_CODE_SS", "CLAUDE_CODE_SESSION"))}
    if not env.get("CLAUDE_CONFIG_DIR"):
        try:
            sys.path.insert(0, str(RAIZ / "panel"))
            from cuentas import Cuentas, _entorno_cli
            carpeta = Cuentas().carpeta_claude()
            if carpeta:
                env = _entorno_cli(carpeta)
        except ImportError:
            pass
    return env


def _claude(texto: str, carpeta: Path | None = None, lee: bool = False):
    """Una pregunta a Claude en una carpeta vacía; devuelve el JSON que conteste, o None."""
    with tempfile.TemporaryDirectory() as d:
        orden = [os.environ.get("FABRICA_CLAUDE_BIN") or shutil.which("claude") or "claude", "-p", "--model", MODELO, "--output-format", "json"]
        if lee:
            orden += ["--allowedTools", "Read"]
        for _ in range(2):
            try:
                r = subprocess.run(orden, input=texto, cwd=carpeta or d, env=_ENV, capture_output=True, text=True, encoding="utf-8", timeout=420)
                todo = json.loads(r.stdout)
                dicho = todo.get("result") or ""
                if todo.get("is_error") and ("limit" in str(todo.get("api_error")) or "limit" in dicho[:80]):
                    print(f"Claude no tiene cupo ahora: {dicho[:120]}", file=sys.stderr, flush=True)
                    os._exit(3)                                # con hilos en marcha, sys.exit no saldría hasta que acabasen todos
                return json.loads(re.search(r"[\[{].*[\]}]", dicho, re.S).group())
            except (ValueError, AttributeError, subprocess.SubprocessError, OSError):
                time.sleep(3)
    return None


_ENV: dict = {}


def _limpia(t: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[#@]\S+|[^\w\s.,;:¿?¡!'’\"$%€\-…()]", " ", t or "")).strip(" -|")


# ------------------------------------------------------------------------------------------------ el estudio

BUSCA = {
    "en": ["the real reason why explained", "why this machine does this", "how it works 3d animation", "he did this and saved thousands",
           "what happens if you", "strange history story", "how a man escaped", "survived impossible", "weird animal ability",
           "ww2 weapon explained", "what would you do survival", "why planes have", "why ships have", "scientist experiment on himself",
           "engineer solved it with", "smartest criminal", "stickman animation story", "animated history short", "why this was invented",
           "how spies", "the secret behind everyday objects", "tank facts", "submarine facts", "lost at sea survival story"],
    "es": ["la razón por la que", "por qué los aviones", "cómo funciona animación 3d", "historia real increíble", "sobrevivió",
           "qué pasaría si", "animales con poderes", "inventó por accidente", "el científico que", "cómo escapó", "por qué los barcos",
           "curiosidades del mundo", "el error que", "segunda guerra mundial curiosidades", "el ladrón más listo",
           "secreto de los objetos cotidianos", "animación historia corta", "experimento increíble", "por qué se inventó"]}


def junta(maximo: int = 650) -> None:
    """Los canales y sus shorts con visitas (páginas públicas de YouTube, sin claves y despacio): `datos/ganchos/canales.json`."""
    sys.path.insert(0, str(RAIZ / "panel"))
    import temas as T

    def pide(u: str) -> str:
        time.sleep(random.uniform(0.4, 1.1))
        for _ in range(2):
            try:
                return T._pide(u)
            except OSError:
                time.sleep(4)
        return ""

    def halla(a):
        idioma, q, filtro = a
        h = pide("https://www.youtube.com/results?search_query=" + T.urllib.parse.quote_plus(q) + "&sp=" + filtro)
        return [(idioma, v["id"]) for v in T.videos_de_busqueda(T.datos_iniciales(h)) if v.get("short")][:14]

    def canal(a):
        m = re.search(r'"(?:externalChannelId|channelId)":"(UC[\w-]{22})"', pide("https://www.youtube.com/shorts/" + a[1]))
        return (m.group(1), a[0]) if m else None

    def shorts(a):
        h = pide(f"https://www.youtube.com/channel/{a[0]}/shorts")
        m = re.search(r'"channelMetadataRenderer":\{"title":"((?:[^"\\]|\\.)*)"', h)
        s = [{k: v[k] for k in ("id", "titulo", "vistas")} for v in T.videos_de_busqueda(T.datos_iniciales(h))]
        return {"id": a[0], "idioma": a[1], "nombre": json.loads('"' + m.group(1) + '"') if m else "", "shorts": s}

    with ThreadPoolExecutor(4) as ex:                          # EgQIBRAJ: shorts de este año; EgQIBBAJ: de este mes
        vistos = list({v: (i, v) for r in ex.map(halla, [(i, q, f) for i in BUSCA for q in BUSCA[i] for f in ("EgQIBRAJ", "EgQIBBAJ")]) for i, v in r}.values())
        random.shuffle(vistos)
        canales = list(dict(c for c in ex.map(canal, vistos[:maximo]) if c).items())
        todo = [r for r in ex.map(shorts, canales) if len(r["shorts"]) >= 15]
    DATOS.mkdir(parents=True, exist_ok=True)
    (DATOS / "canales.json").write_text(json.dumps(todo, ensure_ascii=False), encoding="utf-8")
    print(f"{len(canales)} canales, {len(todo)} con 15 shorts o más")


def _elige(c: dict, por_lado: int = 6) -> tuple[list[dict], list[dict]]:
    """Los éxitos (cuatro veces la mediana del canal o más, y 15.000 visitas) y los flojos (por debajo de la mediana)."""
    s = [x for x in c["shorts"][3:] if len(_limpia(x["titulo"])) >= 12]      # los tres últimos aún no han tenido su tiempo
    if len(s) < 10:
        return [], []
    med = max(1.0, statistics.median(x["vistas"] for x in s))
    alto = [i for i, x in enumerate(s) if x["vistas"] >= max(4 * med, 15_000)]
    libres = [i for i, x in enumerate(s) if 0 < x["vistas"] <= med]
    random.Random(c["id"]).shuffle(alto)
    bajo = []
    for i in alto[:por_lado]:                                  # de los flojos, el publicado más cerca: la misma época del canal
        if libres:
            bajo.append(min(libres, key=lambda j: abs(i - j)))
            libres.remove(bajo[-1])
    return [s[i] for i in alto[:por_lado]], [s[i] for i in bajo]


def mira() -> None:
    """Se queda con los canales que se parecen a los nuestros, baja el primer fotograma y etiqueta a ciegas."""
    canales = [c for c in json.loads((DATOS / "canales.json").read_text(encoding="utf-8")) if all(_elige(c))]
    fich = DATOS / "parecidos.json"
    vale = json.loads(fich.read_text(encoding="utf-8")) if fich.is_file() else {}
    faltan = [c for c in canales if c["id"] not in vale]

    def criba(tanda):
        lista = "\n\n".join(f"[{i}] {c['nombre']}\n" + "\n".join("- " + _limpia(x["titulo"])[:90] for x in c["shorts"][3:13]) for i, c in enumerate(tanda))
        r = _claude(f"""Below are YouTube Shorts channels with some of their titles. Which ones make NARRATED shorts that tell or explain
something to a general audience: true stories, curiosities, how things work, history, science, animals, survival, "what if"?
Leave out: gameplay, memes, clips of streamers or films, music, sport clips, preaching, politics, products, vlogs, kids' cartoons,
fan fiction, and channels whose titles are not in English or Spanish.

{lista}

Answer only with JSON: {{"yes": [the numbers of the ones that qualify]}}""")
        return [(c["id"], i in set((r or {}).get("yes") or [])) for i, c in enumerate(tanda)] if r else []
    with ThreadPoolExecutor(HILOS) as ex:
        for r in ex.map(criba, [faltan[i:i + 12] for i in range(0, len(faltan), 12)]):
            vale.update(r)
    fich.write_text(json.dumps(vale), encoding="utf-8")
    buenos = [c for c in canales if vale.get(c["id"])]
    print(f"{len(canales)} canales con contraste; se parecen {len(buenos)}", flush=True)

    marcos = DATOS / "marcos"
    marcos.mkdir(exist_ok=True)
    casos = []
    for c in buenos:
        alto, bajo = _elige(c)
        casos += [{"id": x["id"], "canal": c["id"], "idioma": c["idioma"], "titulo": _limpia(x["titulo"])[:120], "vistas": x["vistas"], "exito": e}
                  for e, grupo in ((1, alto), (0, bajo)) for x in grupo]

    def baja(x):
        f = marcos / f"{x['id']}.jpg"
        if not f.is_file():
            try:
                with urllib.request.urlopen(f"https://i.ytimg.com/vi/{x['id']}/frame0.jpg", timeout=12) as r:
                    f.write_bytes(r.read())
            except OSError:
                return False
        return f.stat().st_size > 1500
    with ThreadPoolExecutor(6) as ex:
        casos = [x for x, ok in zip(casos, ex.map(baja, casos)) if ok]
    fich = DATOS / "etiquetas.json"
    hechas = json.loads(fich.read_text(encoding="utf-8")) if fich.is_file() else {}
    faltan = [x for x in casos if x["id"] not in hechas]
    random.shuffle(faltan)                                     # mezclados: que no se adivine el canal ni quién ganó
    print(f"{len(casos)} shorts ({sum(x['exito'] for x in casos)} éxitos); por etiquetar, {len(faltan)}", flush=True)
    with ThreadPoolExecutor(HILOS) as ex:
        for n, r in enumerate(ex.map(lambda t: etiqueta([(x["titulo"], marcos / f"{x['id']}.jpg") for x in t]), tandas := [faltan[i:i + 6] for i in range(0, len(faltan), 6)])):
            hechas.update({x["id"]: e for x, e in zip(tandas[n], r) if e})
            if n % 10 == 9:
                fich.write_text(json.dumps(hechas), encoding="utf-8")
                print(f"  {len(hechas)}", flush=True)
    fich.write_text(json.dumps(hechas), encoding="utf-8")
    (DATOS / "casos.json").write_text(json.dumps([x for x in casos if x["id"] in hechas], ensure_ascii=False), encoding="utf-8")
    print("etiquetados", len(hechas))


def etiqueta(casos: list[tuple[str, Path | str | None]]) -> list[dict | None]:
    """Las etiquetas de cada arranque (la frase y su fotograma, o lo que se vería contado con palabras), sin decir nada más."""
    con_foto = [isinstance(f, Path) for _, f in casos]
    with tempfile.TemporaryDirectory() as d:
        if any(con_foto):
            n = len(casos)
            cmd = ["ffmpeg", "-v", "error", "-y"] + [x for _, f in casos for x in ("-i", str(f))]
            f = "".join(f"[{i}:v]trim=end_frame=1,scale=360:640:force_original_aspect_ratio=decrease,pad=372:652:(ow-iw)/2:(oh-ih)/2:white,setsar=1[v{i}];" for i in range(n))
            subprocess.run(cmd + ["-filter_complex", f + "".join(f"[v{i}]" for i in range(n)) + f"hstack={n}", "-frames:v", "1", "-q:v", "3", str(Path(d) / "tira.jpg")])
        lista = "\n".join(f'{i + 1}. words: "{t}"' + ("" if c else f" | picture (described): {f or 'unknown'}") for i, ((t, f), c) in enumerate(zip(casos, con_foto)))
        r = _claude(f"""Label {len(casos)} openings of short vertical videos. {"Look at tira.jpg: from left to right, the first frame of video 1, 2, 3…" if any(con_foto) else ""}
{lista}

For each one give every label below. "words" labels are only about the words; PICTURE labels only about the picture. Be strict and
consistent: 3 is rare. Do not guess whether the video did well.
{chr(10).join(f"- {k}: {v}" for k, v in RASGOS.items())}

Answer only with a JSON list of {len(casos)} objects, in order, each with all {len(RASGOS)} keys and numbers as values.""", Path(d), lee=any(con_foto))
    if not isinstance(r, list) or len(r) != len(casos):
        return [None] * len(casos)
    return [{k: max(0.0, min(1.0, float(x.get(k) or 0) / MAXIMO[k])) for k in RASGOS} if isinstance(x, dict) else None for x in r]


# ------------------------------------------------------------------------------------------------ las cuentas

def _parejas(casos: list[dict]) -> list[tuple[dict, dict]]:
    """Un éxito y un flojo del mismo canal."""
    por: dict[str, list[dict]] = {}
    for x in casos:
        por.setdefault(x["canal"], []).append(x)
    return [(a, b) for g in por.values() for a in g if a["exito"] for b in g if not b["exito"]]


def _ajusta(parejas, et: dict, claves: list[str], freno: float = 4.0, pasos: int = 400) -> dict[str, float]:
    """Regresión logística sobre la diferencia entre el éxito y el flojo; cada canal pesa lo mismo."""
    cuenta: dict[str, int] = {}
    for a, _ in parejas:
        cuenta[a["canal"]] = cuenta.get(a["canal"], 0) + 1
    filas = [([et[a["id"]][k] - et[b["id"]][k] for k in claves], 1 / cuenta[a["canal"]]) for a, b in parejas]
    w, total = [0.0] * len(claves), sum(p for _, p in filas)
    for _ in range(pasos):
        g = [freno * x / total for x in w]
        for x, p in filas:
            e = p * (1 / (1 + math.exp(-max(-30, min(30, sum(i * j for i, j in zip(w, x)))))) - 1) / total
            for j, v in enumerate(x):
                g[j] += e * v
        w = [i - 1.5 * j for i, j in zip(w, g)]
    return dict(zip(claves, w))


def puntos(e: dict, w: dict) -> float:
    return sum(w[k] * e.get(k, 0) for k in w)


def _acierto(parejas, et, w) -> float:
    por: dict[str, list[float]] = {}
    for a, b in parejas:
        x, y = puntos(et[a["id"]], w), puntos(et[b["id"]], w)
        por.setdefault(a["canal"], []).append(1.0 if x > y else 0.5 if x == y else 0.0)
    return statistics.mean(statistics.mean(v) for v in por.values())


def reglas(sale: dict | None = None) -> str:
    """Lo aprendido, contado para un jurado o un guionista: solo lo que separa de verdad (z de 1,6 o más, para bien o para mal)."""
    sale = sale or json.loads(PESOS.read_text(encoding="utf-8"))
    t = sorted(sale["tabla"].items(), key=lambda x: -x[1]["z"])
    linea = lambda k, x: f"- {RASGOS[k]} [{x['a_favor']} channels for, {x['en_contra']} against]"
    return ("More common in the hits:\n" + "\n".join(linea(k, x) for k, x in t if x["z"] >= 1.6) +
            "\nMore common in the flops:\n" + ("\n".join(linea(k, x) for k, x in reversed(t) if x["z"] <= -1.6) or "- (nothing clear)"))


QUIEN = """You know how people behave in the YouTube Shorts feed: bored, thumb already moving, deciding in the first second. Most Shorts get
swiped. You are judging only the opening: the first line, and what it promises. Do not reward good writing; reward what makes a
stranger who does not care about the subject stop."""


def compara(parejas: list[tuple[str, str]], ejemplos: list[tuple[str, str]] = (), votos: int = 2) -> list[float | None]:
    """De cada pareja de frases, cuánto cree el jurado que la primera gana (0 a 1). Se pregunta en los dos órdenes, de cinco en cinco."""
    visto = ""
    if ejemplos:
        visto = ("\nReal results, to calibrate you. In each pair, both are from the same channel; HIT got at least four times its usual views, "
                 "FLOP less than usual:\n" + "\n".join(f'HIT "{a}" | FLOP "{b}"' for a, b in ejemplos) + "\n")

    def uno(a):
        tanda, gira = a
        lista = "\n".join(f'{n + 1}. A: "{(y if gira else x)}" | B: "{(x if gira else y)}"' for n, (x, y) in enumerate(tanda))
        r = _claude(f"""{QUIEN}
{visto}
In each pair below, which opening keeps more strangers from swiping?
{lista}

Answer only with a JSON list of {len(tanda)} numbers, in order: the probability from 0 to 100 that A beats B.""")
        if not isinstance(r, list) or len(r) != len(tanda):
            return [None] * len(tanda)
        return [None if not isinstance(p, (int, float)) else (100 - p if gira else p) / 100 for p in r]
    tandas = [parejas[k:k + 5] for k in range(0, len(parejas), 5)]
    trabajos = [(n, v % 2) for n in range(len(tandas)) for v in range(votos)]
    suma: list[list[float]] = [[] for _ in parejas]
    with ThreadPoolExecutor(HILOS) as ex:
        for (n, _), r in zip(trabajos, ex.map(lambda t: uno((tandas[t[0]], t[1])), trabajos)):
            for k, p in enumerate(r):
                if p is not None:
                    suma[n * 5 + k].append(p)
    return [statistics.mean(x) if x else None for x in suma]


def prueba(por_canal: int = 2) -> None:
    """¿Acierta? Parejas de un mismo canal, un éxito y un flojo. Se aprende en la mitad de los canales y se examina en la otra."""
    casos = json.loads((DATOS / "casos.json").read_text(encoding="utf-8"))
    et = json.loads((DATOS / "etiquetas.json").read_text(encoding="utf-8"))
    por: dict[str, list] = {}
    for a, b in _parejas(casos):
        por.setdefault(a["canal"], []).append((a, b))
    canales = sorted(por, key=lambda c: hashlib.md5(c.encode()).hexdigest())
    azar = random.Random(7)

    def sueltas(cs, n):                                        # cada short, en una sola pareja
        sale = []
        for c in cs:
            usados, g = set(), por[c][:]
            azar.shuffle(g)
            k = 0
            for a, b in g:
                if k < n and a["id"] not in usados and b["id"] not in usados:
                    usados |= {a["id"], b["id"]}
                    sale.append((a, b))
                    k += 1
        return sale
    notas: dict[str, list[float]] = {}
    for vuelta in (0, 1):
        examen, escuela = sueltas(canales[vuelta::2], por_canal), sueltas(canales[1 - vuelta::2], 2)
        azar.shuffle(escuela)
        w = _ajusta([p for c in canales[1 - vuelta::2] for p in por[c]], et, [k for k in RASGOS if not k.startswith("i_")])
        frases = [(a["titulo"], b["titulo"]) for a, b in examen]
        sin = compara(frases)
        con = compara(frases, [(a["titulo"], b["titulo"]) for a, b in escuela[:60]])
        for (a, b), x, y in zip(examen, sin, con):
            if x is None or y is None:
                continue
            f = 1 / (1 + math.exp(-puntos(et[a["id"]], w) + puntos(et[b["id"]], w)))
            for n, p in (("formula", f), ("jurado", x), ("jurado con ejemplos", y), ("los dos jurados", (x + y) / 2), ("todo junto", (x + y + f) / 3)):
                notas.setdefault(n, []).append(p)
        print("vuelta", vuelta + 1, flush=True)
    for n, p in notas.items():
        bien = [1.0 if x > 0.5 else 0.5 if x == 0.5 else 0.0 for x in p]
        claro = [b for x, b in zip(p, bien) if abs(x - 0.5) >= 0.15]
        print(f"{n:20} {100 * statistics.mean(bien):.1f} % de {len(p)} (± {100 * statistics.stdev(bien) / math.sqrt(len(p)):.1f}); "
              f"cuando lo ve claro, {100 * statistics.mean(claro) if claro else 0:.1f} % de {len(claro)}")


def _tabla(casos, et, canales) -> dict:
    """Cada etiqueta por separado: cuánto sale en los éxitos y en los flojos del mismo canal, y en cuántos canales va a favor."""
    tabla = {}
    for k in RASGOS:
        difs = []
        for c in canales:
            g = [x for x in casos if x["canal"] == c]
            difs.append(statistics.mean(et[x["id"]][k] for x in g if x["exito"]) - statistics.mean(et[x["id"]][k] for x in g if not x["exito"]))
        m, s = statistics.mean(difs), statistics.stdev(difs) / math.sqrt(len(difs))
        tabla[k] = {"exitos": round(statistics.mean(et[x["id"]][k] for x in casos if x["exito"]), 3), "flojos": round(statistics.mean(et[x["id"]][k] for x in casos if not x["exito"]), 3),
                    "diferencia": round(m, 3), "z": round(m / s, 2) if s else 0.0, "a_favor": sum(d > 0 for d in difs), "en_contra": sum(d < 0 for d in difs)}
    return tabla


def aprende() -> dict:
    casos = json.loads((DATOS / "casos.json").read_text(encoding="utf-8"))
    et = json.loads((DATOS / "etiquetas.json").read_text(encoding="utf-8"))
    canales = sorted({x["canal"] for x in casos}, key=lambda c: hashlib.md5(c.encode()).hexdigest())
    parejas = _parejas(casos)
    con_par = {a["canal"] for a, _ in parejas}
    canales = [c for c in canales if c in con_par]
    print(f"{len(casos)} shorts, {len(canales)} canales, {len(parejas)} parejas")
    tabla = _tabla(casos, et, canales)
    # todas juntas, probadas en canales que no han visto (cinco vueltas)
    juegos = {"frase": [k for k in RASGOS if not k.startswith("i_")], "imagen": [k for k in RASGOS if k.startswith("i_")], "todo": list(RASGOS)}
    acierto = {}
    for nombre, claves in juegos.items():
        notas = []
        for v in range(5):
            fuera = set(canales[v::5])
            w = _ajusta([p for p in parejas if p[0]["canal"] not in fuera], et, claves)
            notas.append((_acierto([p for p in parejas if p[0]["canal"] in fuera], et, w), len(fuera)))
        acierto[nombre] = round(100 * sum(a * n for a, n in notas) / sum(n for _, n in notas), 1)
    sale = {"cuando": time.strftime("%Y-%m-%d"), "shorts": len(casos), "canales": len(canales), "parejas": len(parejas), "acierto_en_canales_nuevos": acierto,
            "pesos": {n: {k: round(v, 3) for k, v in _ajusta(parejas, et, c).items()} for n, c in juegos.items()}, "tabla": tabla}
    for k, t in sorted(tabla.items(), key=lambda x: -x[1]["z"]):
        print(f"{k:11} éxitos {t['exitos']:.2f}  flojos {t['flojos']:.2f}  z {t['z']:+.1f}  canales {t['a_favor']}/{t['en_contra']}")
    print("acierto en canales no vistos", acierto)
    PESOS.write_text(json.dumps(sale, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return sale


# ------------------------------------------------------------------------------------------------ escribir

ANGULOS = {
    "acto": "somebody (or the machine, or the animal) is doing something that looks stupid, wrong or backwards. State the act, never the reason.",
    "por que": "the question a stranger would ask on seeing it: a why or a how about one concrete, visible thing. Never quiz the viewer (\"did you "
               "know\", \"can you guess\"): the video answers it.",
    "apuro": "it is already happening, or it is about to go wrong, and somebody has to choose now. Seconds, metres, one way out.",
    "record": "the only one, the first, the last, the worst: the one concrete thing that sets this apart from everything like it.",
}
# los dos moldes de los diez shorts del canal en los que más gente se quedó (GANCHOS.md, 1-1-2027): se calcan con otra historia
PROBADOS = {
    "molde y": "COPY THE SKELETON of these openings, which already worked on this channel, with this story's facts: «Cortó un bichito de charca por la mitad, y a "
               "los pocos días tenía dos.» / «Él engañó a unos estorninos con un espejo, y giraron noventa grados de golpe.» / «Pintaron dos ojos en el trasero "
               "de cientos de vacas, y los leones dejaron de comérselas.» / «Copió a un bichito que hunde barcos, y así cavó un túnel bajo un río.» / "
               "«Cuadriculó el mapa de las bombas de Londres y demostró que nadie apuntaba a ninguna calle.» / «Un cocinero les quitó el arroz bueno a unas "
               "gallinas paralíticas, y volvieron a andar.» The skeleton: a PERSON does on purpose, in the past tense and with an everyday verb, something "
               "visible and silly to a concrete thing, AND something happens that cannot be. Keep its rhythm; change verb, thing and result. The subject is "
               "never an animal, an object, a phenomenon or somebody who only watches: if the story is about one, the subject is whoever caused it.",
    "molde para": "COPY THE SKELETON of these openings, which already worked on this channel, with this story's facts: «Prendió fuego a propósito a un bosque de "
                  "secuoyas gigantes, para salvarlas.» / «Se bebió mil millones de bacterias de un trago para demostrar que los médicos se equivocaban.» / «Le "
                  "quitó la palanca a una fuente para frenar la epidemia que mataba a su barrio.» The skeleton: a PERSON does on purpose something that looks "
                  "like an outrage, TO get the opposite of what it looks like. Past tense, everyday verb, a thing you can draw. Keep its rhythm.",
}
PROHIBIDO = re.compile(r"^\W*(did you know|have you ever|can you guess|imagine|in \d{4}|in the year|today|this is the story|sab[ií]as|alguna vez|imagina|en \d{4}|"
                       r"en el año|hoy|esta es la historia|te has preguntado)\b", re.I)
LARGO = {"como-funciona": 12, "que-pasaria": 11}


def _fuente(que: str) -> dict:
    """La historia: la carpeta de un vídeo (su encargo y su investigación), un fichero de texto o la idea escrita ahí mismo."""
    p = Path(que)
    if not p.is_dir() and (RAIZ / "videos" / que).is_dir():
        p = RAIZ / "videos" / que
    if p.is_dir():
        e = json.loads((p / "encargo.json").read_text(encoding="utf-8")) if (p / "encargo.json").is_file() else {}
        inv = (p / "investigacion.md").read_text(encoding="utf-8")[:14000] if (p / "investigacion.md").is_file() else ""
        return {"texto": f"{e.get('idea') or ''}\n\n{inv}".strip(), "idioma": e.get("idioma"), "formato": e.get("formato"), "carpeta": p}
    return {"texto": p.read_text(encoding="utf-8")[:14000] if p.is_file() else que, "idioma": None, "formato": None, "carpeta": None}


def _escribe_angulo(angulo: str, h: dict, cuantos: int) -> list[dict]:
    r = _claude(f"""Write {cuantos} different opening lines for one short vertical video (the narrator's first words) and what is on screen in frame 1.
Language of the lines: {h['idioma']}. Write them straight in that language, as people talk, not translated.

THE STORY (everything you say must be true and be in here):
{h['texto']}

ANGLE for all of them: {({**ANGULOS, **PROBADOS})[angulo]}

What was measured in 839 shorts, hits against flops of the same channel: openings that leave ONE thing unanswered do better;
those that give the answer away, or lean on a famous name, do worse. Frame 1 does better caught in the middle of an action.
Rules:
- 4 to {h['largo']} words, one breath, one idea. Everyday words. No dates, names or technical words that need explaining.
- The viewer must want exactly one missing thing, and the video must give it.
- Do not give the answer away, exaggerate or promise what the story does not have.
- "see" is one drawing that a tired person gets in half a second without sound: who, doing what, to what. Close, mid-action, no text.
- Make the {cuantos} really different: another moment of the story, another subject, another verb. Not the same line reworded.

Answer only with a JSON list: [{{"line": "...", "see": "...", "missing": "what they need to know, in 8 words", "true": "the fact in the story it rests on"}}]""")
    return [{"frase": str(x["line"]).strip(), "ve": str(x.get("see") or ""), "falta": str(x.get("missing") or ""), "dato": str(x.get("true") or ""), "angulo": angulo}
            for x in r or [] if isinstance(x, dict) and x.get("line")]


def _lee_a_ciegas(ganchos: list[dict]) -> None:
    """Alguien que no sabe la historia: qué entiende y qué quiere saber. Lo que no entiende a la primera, fuera."""
    lista = "\n".join(f'{n + 1}. You see: {g["ve"]} You hear: "{g["frase"]}"' for n, g in enumerate(ganchos))
    r = _claude(f"""You know nothing about these videos. You catch each one for one second in a feed, half asleep.
{lista}

For each one, honestly: what is going on (in 10 words), what you would want to know next (in 8 words, or "nothing"), and how clear it was
(0 lost, 1 had to think, 2 got it, 3 got it instantly). Answer only with a JSON list of {len(ganchos)} objects, in order:
[{{"going_on": "...", "want": "...", "clear": 0-3}}]""")
    for g, x in zip(ganchos, r if isinstance(r, list) and len(r) == len(ganchos) else [{}] * len(ganchos)):
        g.update(entiende=str(x.get("going_on") or ""), quiere=str(x.get("want") or ""), claro=x.get("clear", 2) if isinstance(x, dict) else 2)


def _es_verdad(ganchos: list[dict], h: dict) -> None:
    lista = "\n".join(f'{n + 1}. "{g["frase"]}" | on screen: {g["ve"]}' for n, g in enumerate(ganchos))
    r = _claude(f"""Fact check, strict. THE STORY:
{h['texto']}

Opening lines for it:
{lista}

For each one: is the line, as an ordinary person would understand it, supported by the story? A line that is technically true but makes
people believe something false is not. Answer only with a JSON list of {len(ganchos)} objects, in order: [{{"ok": true/false, "why": "in 12 words"}}]""")
    for g, x in zip(ganchos, r if isinstance(r, list) and len(r) == len(ganchos) else [{}] * len(ganchos)):
        g.update(verdad=bool(x.get("ok")), por_que=str(x.get("why") or ""))


def torneo(ganchos: list[dict], rivales: int = 6) -> None:
    """Cada gancho contra varios al azar; su nota es la parte de los duelos que el jurado cree que gana (0 a 100)."""
    n = len(ganchos)
    if n < 2:
        return
    duelos: set[tuple[int, int]] = set()
    for _ in range(max(1, rivales // 2)):
        orden = random.sample(range(n), n)
        duelos |= {(min(a, b), max(a, b)) for a, b in zip(orden, orden[1:] + orden[:1]) if a != b}
    duelos_l = sorted(duelos)
    notas: list[list[float]] = [[] for _ in ganchos]
    for (a, b), p in zip(duelos_l, compara([(ganchos[a]["frase"], ganchos[b]["frase"]) for a, b in duelos_l])):
        if p is not None:
            notas[a].append(p)
            notas[b].append(1 - p)
    for g, x in zip(ganchos, notas):
        g["nota"] = round(100 * statistics.mean(x)) if x else 50


def _ideas(ganchos: list[dict]) -> None:
    """Cuáles son la misma idea dicha de otra forma: si no, los tres primeros salen iguales."""
    lista = "\n".join(f'{n + 1}. "{g["frase"]}" | on screen: {g["ve"]}' for n, g in enumerate(ganchos))
    r = _claude(f"""Group these openings of the same video. Two are in the same group if they show the same moment and leave the same question,
even with other words. A different moment, or a different question, is another group. Expect between 3 and 8 groups.
{lista}

Answer only with a JSON list of {len(ganchos)} group numbers, in order.""")
    for n, g in enumerate(ganchos):
        g["idea"] = r[n] if isinstance(r, list) and len(r) == len(ganchos) else n


def escribe(que: str, idioma: str | None, formato: str | None, salida: str | None, cuantos: int = 24) -> list[dict]:
    h = _fuente(que)
    if len(h["texto"]) < 40:
        sys.exit("hace falta la historia: la carpeta del vídeo con su investigacion.md, un fichero o la idea contada en un párrafo")
    h["idioma"] = idioma or h["idioma"] or "es"
    h["formato"] = formato or h["formato"] or "historia"
    h["largo"] = LARGO.get(h["formato"], 14)
    calca = h["formato"] == "historia" and str(h["idioma"]).lower().startswith("es")
    angulos = [*PROBADOS, "acto"] if calca else list(ANGULOS)
    if calca:
        h["largo"] = 17                                        # los que ganaron tienen de 12 a 17 palabras
    with ThreadPoolExecutor(HILOS) as ex:
        todos = [g for r in ex.map(lambda a: _escribe_angulo(a, h, math.ceil(cuantos / len(angulos))), angulos) for g in r]
    if not todos:
        sys.exit("Claude no ha contestado: vuelve a lanzarlo")
    vistos, vivos = set(), []
    for g in todos:
        clave = re.sub(r"\W+", " ", g["frase"].lower()).strip()
        g["fuera"] = ("repetida" if clave in vistos else "larga" if len(clave.split()) > h["largo"] + 2 else "arranque gastado" if PROHIBIDO.search(g["frase"]) else "")
        vistos.add(clave)
        if not g["fuera"]:
            vivos.append(g)
    with ThreadPoolExecutor(2) as ex:
        list(ex.map(lambda f: f(), (lambda: _lee_a_ciegas(vivos), lambda: _es_verdad(vivos, h))))
    for g in vivos:
        g["fuera"] = "no es verdad del todo: " + g["por_que"] if not g["verdad"] else "no se entiende a la primera" if g["claro"] < 2 else "no deja nada por saber" if g["quiere"].lower().startswith("nothing") else ""
    finales = [g for g in vivos if not g["fuera"]]
    with ThreadPoolExecutor(2) as ex:
        list(ex.map(lambda f: f(finales), (torneo, _ideas)))
    finales.sort(key=lambda g: (calca and g["angulo"] not in PROBADOS, -g.get("nota", 0)))       # en español, delante los calcados
    tres: list[dict] = []
    for g in finales:                                          # los tres primeros, de ideas distintas
        if len(tres) < 3 and g["idea"] not in {x["idea"] for x in tres}:
            tres.append(g)
    tres += [g for g in finales if g not in tres][:3 - len(tres)]
    sale = {"historia": que, "idioma": h["idioma"], "formato": h["formato"], "elegidos": tres, "resto": [g for g in finales if g not in tres], "fuera": [g for g in todos if g["fuera"]]}
    destino = Path(salida) if salida else h["carpeta"] / "ganchos.json" if h["carpeta"] else None
    if destino:
        destino.write_text(json.dumps(sale, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{len(todos)} escritos, {len(finales)} valen, {len(sale['fuera'])} fuera\n")
    for n, g in enumerate(tres, 1):
        print(f"{n}. «{g['frase']}»   ({g['nota']}, {g['angulo']})\n   se ve: {g['ve']}\n   quien lo ve quiere saber: {g['quiere']}\n")
    print("Después: " + " · ".join(f"«{g['frase']}» {g['nota']}" for g in sale["resto"][:6]))
    return tres


def nota(frases: list[str], ve: str) -> None:
    ganchos = [{"frase": f, "ve": ve or "(not decided yet)"} for f in frases]
    _lee_a_ciegas(ganchos)
    torneo(ganchos)
    for g in sorted(ganchos, key=lambda g: -g.get("nota", 0)):
        print(f"{g.get('nota', '—'):>3}  «{g['frase']}»\n     entiende: {g['entiende']} | quiere saber: {g['quiere']} | claro {g['claro']}/3")


def main() -> None:
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("orden", choices=["escribe", "nota", "junta", "mira", "aprende", "prueba"])
    a.add_argument("que", nargs="*")
    a.add_argument("--idioma")
    a.add_argument("--formato")
    a.add_argument("--ve", default="")
    a.add_argument("-o", "--salida")
    o = a.parse_args()
    _ENV.update(_entorno())
    if o.orden in ("escribe", "nota") and not o.que:
        a.error("falta la historia (o las frases)")
    if o.orden == "escribe":
        escribe(" ".join(o.que), o.idioma, o.formato, o.salida)
    elif o.orden == "nota":
        nota(o.que, o.ve)
    else:
        {"junta": junta, "mira": mira, "aprende": aprende, "prueba": prueba}[o.orden]()


if __name__ == "__main__":
    main()
