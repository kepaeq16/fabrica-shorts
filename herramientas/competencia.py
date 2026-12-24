"""¿Está ya hecho? Busca en YouTube los shorts que cuentan lo mismo que una idea y dice si queda sitio.

    python competencia.py "la idea, en una o dos frases" [--idioma en] [--busca "una búsqueda; otra; otra"]

La regla es del dueño (25-12-2026): si la idea ya la tienen cinco shorts virales, no se hace; si solo la han contado shorts con unos
miles de visitas, adelante. Viral: `VIRAL` visitas o más. La usa el generador de ideas del panel (`panel/ideas.py`), que en ese caso
tira la idea y busca otra, y la puerta 1 de la skill cuando el tema lo elige el agente.

Cómo mira: seis búsquedas en el idioma del vídeo, casi todas sin el nombre (los virales no lo dicen), solo shorts, en las páginas públicas de YouTube (`panel/temas.py`), y Claude dice
cuáles de los virales son **el mismo vídeo** (el mismo caso, el mismo truco o la misma pregunta con la misma respuesta), no solo el mismo
tema: otro ataque de oso no es el mismo caso. Lo que no puede ver: los shorts que YouTube no enseña en esas búsquedas.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.parse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "panel"))
import temas  # noqa: E402

VIRAL = 500_000
SATURADA = 5
FILTROS = ("EgIQCQ%253D%253D", "EgQIBRAJ", "")     # solo shorts, los de este año, y la búsqueda normal: cada una enseña otros
BUSQUEDAS = 6


def _busca(consulta: str) -> list[dict]:
    salida = []
    for filtro in FILTROS:
        url = "https://www.youtube.com/results?search_query=" + urllib.parse.quote_plus(consulta) + (f"&sp={filtro}" if filtro else "")
        salida += [v for v in temas.videos_de_busqueda(temas.datos_iniciales(temas._pide(url))) if v.get("short") or 0 < v["segundos"] <= 180]
    return salida


def _json(texto: str):
    m = re.search(r"\{.*\}", texto or "", re.S)
    try:
        return json.loads(m.group()) if m else {}
    except ValueError:
        return {}


def mira(idea: str, consultas: list[str], pregunta) -> dict | None:
    """{virales, saturada, mirados, mayor, ejemplos} o None si no se ha podido mirar. `pregunta(texto) -> texto` es la llamada a Claude."""
    consultas = [c.strip()[:90] for c in consultas if c and c.strip()][:BUSQUEDAS]
    if not consultas:
        d = _json(pregunta(f"""A short video idea:
{idea[:900]}

Write the {BUSQUEDAS} YouTube searches that would find a viral short telling this same thing, in the language of the idea, 3 to 8 words each. Viral shorts
hide the name: only one search may use a name; the others, how a title would tell it, each with other words (what happens, the place, the number, the
ending). Answer only with JSON: {{"q": ["...", "..."]}}"""))
        consultas = [str(c)[:90] for c in d.get("q") or []][:BUSQUEDAS]
    if not consultas:
        return None

    def una(c):
        try:
            return _busca(c)
        except OSError:
            return None
    with ThreadPoolExecutor(BUSQUEDAS) as ex:
        tandas = list(ex.map(una, consultas))
    if all(not t for t in tandas):
        return None                                # sin red o sin resultados: no se sabe, que no es lo mismo que «libre»
    vistos = {v["id"]: v for t in tandas for v in t or []}
    orden = sorted(vistos.values(), key=lambda v: -v["vistas"])[:60]
    lista = "\n".join(f"{n}. {v['titulo'][:130]} ({v['vistas']:,} views)" for n, v in enumerate(orden, 1))
    d = _json(pregunta(f"""A short video idea:
{idea[:900]}

Shorts already on YouTube:
{lista}

Which of them are THE SAME VIDEO as the idea? The same real case or person, the same trick, or the same question with the same answer: someone who
saw it would say "I've already seen this one". The same general subject is NOT enough (another bear attack, another crash). Titles are short: if it is
likely the same case, count it. Answer only with JSON: {{"same": [numbers]}}"""))
    if "same" not in d:
        return None
    iguales = [orden[int(n) - 1] for n in d["same"] if str(n).isdigit() and 0 < int(n) <= len(orden)]
    virales = [v for v in iguales if v["vistas"] >= VIRAL]
    return {"virales": len(virales), "saturada": len(virales) >= SATURADA, "iguales": len(iguales), "mirados": len(vistos),
            "mayor": max((v["vistas"] for v in iguales), default=0), "consultas": consultas,
            "ejemplos": [{"titulo": v["titulo"][:120], "vistas": v["vistas"], "url": "https://www.youtube.com/shorts/" + v["id"]} for v in iguales[:6]]}


def corto(n: int) -> str:
    return f"{n / 1e6:.1f} M".replace(".", ",").replace(",0 M", " M") if n >= 1_000_000 else f"{round(n / 1000)} K" if n >= 1000 else str(n)


def frase(r: dict | None) -> str:
    """Lo que se le dice al dueño, en una línea."""
    if r is None:
        return "No he podido mirar si ya está hecha"
    if r["saturada"]:
        return f"Ya la cuentan {r['virales']} shorts virales (el mayor, {corto(r['mayor'])} visitas)"
    if r["virales"]:
        return f"Queda sitio: {r['virales']} viral{'es' if r['virales'] > 1 else ''} igual{'es' if r['virales'] > 1 else ''} (el mayor, {corto(r['mayor'])})"
    if r["iguales"]:
        return f"Libre: la han contado, pero nadie pasa de {corto(r['mayor'])} visitas"
    return "Libre: no he encontrado ningún short igual"


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("idea")
    a.add_argument("--idioma", default="")
    a.add_argument("--busca", default="")
    o = a.parse_args()
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import ganchos
    ganchos._ENV.update(ganchos._entorno())
    idea = o.idea + (f"\n(The video is in this language: {o.idioma})" if o.idioma else "")
    r = mira(idea, o.busca.split(";"), lambda t: json.dumps(ganchos._claude(t) or {}))
    print(frase(r))
    for e in (r or {}).get("ejemplos") or []:
        print(f"{e['vistas']:>13,}  {e['titulo']}  {e['url']}")
    return 2 if r is None else 1 if r["saturada"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
