"""El explorador de temas: que el generador de ideas no elija a ciegas (el dueño, 17-12-2026).

Lo medido en los dos canales: los temas que más gustaban al dueño se quedaban en 1.000-2.000 visitas y otros que parecían
flojos (la Maxim con su tapa para la nieve, la hidra cortada por la mitad, la broma que hundía barcos) pasaban de 20.000 y
hasta de 250.000. Lo que decide no es si el tema le parece interesante a quien lo elige, sino si un desconocido que pasa el
dedo se queda. Así que el tema sale de dos sitios con datos, en vez de la intuición:

1. **Demanda probada.** Se buscan en YouTube los vídeos más vistos del nicho (largos también: un documental de 20 millones de
   visitas sobre un tanque dice que ese tanque interesa) y, con esos títulos delante, Claude propone máquinas o animales
   concretos. De cada uno se mide la demanda: las visitas de sus vídeos más vistos. El generador coge los de más demanda que
   aún no se han hecho. Que un tema tenga público no basta: además tiene que tener una rareza que se VEA en el primer segundo
   (la prueba del primer plano, que el generador pide en cada idea).

   **Primero lo imposible, luego la demanda** (el dueño, 20-12-2026). Las dos primeras pruebas por demanda (el Tiger, el B-17)
   salían de máquinas famosas con una rareza solo curiosa, y se quedaron en 1.100-1.300 visitas; la Maxim de 282.000 era una
   rareza que suena imposible dicha en una frase («tiene una trampilla para la nieve»). Así que Claude puntúa cada candidata
   de 1 a 10 según lo imposible que le suena a alguien que no sabe nada del tema; las de menos de 7 se tiran, y la lista va
   de más a menos imposible, y la demanda solo desempata.
2. **Secuelas.** Se leen los shorts del canal del nicho (Ajustes → canales) y los que han hecho al menos 5 veces la mediana
   del canal (y 10.000 visitas) son ganadores. Una de cada tres ideas es una secuela: otra de la misma familia que un
   ganador (la misma clase de rareza, otro protagonista).

Sin dependencias y sin claves: las páginas públicas de YouTube (la búsqueda ordenada por visitas y la pestaña de shorts de
un canal) traen sus datos en `ytInitialData`. Nada se descarga ni se reproduce. Lo explorado se guarda en
`datos/temas/<nicho>.json` y dura una semana; los ganadores, seis horas.

    python panel/temas.py explora militar        # rehace la lista de temas del nicho (unos 2 minutos)
    python panel/temas.py lista militar          # la lista, de más a menos demanda
    python panel/temas.py ganadores militar      # los shorts del canal y cuáles son ganadores
    python panel/temas.py busca "tiger tank"     # una búsqueda suelta, para probar
"""
from __future__ import annotations

import json
import os
import re
import statistics
import sys
import threading
import time
import unicodedata
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from nucleo import AJUSTES, DATOS, MODELOS, escribe_json, lee_json  # noqa: E402

CARPETA = DATOS / "temas"
DURA_TEMAS = 7 * 86400            # la lista de un nicho se rehace a la semana
DURA_GANADORES = 6 * 3600         # los shorts del canal se vuelven a leer cada seis horas
CANDIDATOS = 20                   # los temas que propone Claude en cada exploración
VECES_MEDIANA = 5                 # un ganador: al menos 5 veces la mediana del canal…
MINIMO_GANADOR = 10_000           # …y al menos 10.000 visitas
AGENTE = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36")

# Las búsquedas de arranque de cada nicho: lo más visto de cada una son los títulos que lee Claude para proponer temas.
# En inglés: el interés por un tanque o un animal no entiende de idiomas, y en inglés la muestra es mucho mayor.
SEMILLAS = {
    "militar": ["ww2 tank documentary", "strangest tanks ever built", "ww2 weapons explained", "how a tank works",
                "weird ww2 inventions", "world war 1 weapons", "ww2 aircraft documentary", "battleship documentary"],
    "naturaleza": ["amazing animal facts", "weirdest animals on earth", "animal documentary", "strange creatures",
                   "animals with superpowers", "deep sea creatures documentary", "insect documentary", "how animals survive"],
    "simulacion": ["what if simulation 3d military", "could you survive tank submarine", "escape sinking tank submarine ww2", "tank vs mud ice water test",
                   "how deep can a tank go", "strongest tank test animation"],
    "supervivencia": ["true survival stories", "how to survive animal attack", "sole survivor plane crash", "lost at sea survival story",
                      "trapped underground survival story", "avalanche survival story", "survived against all odds", "what to do if survival"],
    "monstruos": ["would you survive this monster", "could you survive horror movie", "survive the night monster animation", "how to survive a monster attack",
                  "choose or die animation", "scary animated short story"],
    "guerra": ["ww2 deception tactics", "greatest military blunders", "spies of world war 2", "military history documentary"],
    "ciencia": ["science experiment that changed everything", "strange science history", "physics explained documentary"],
    "historia": ["history mysteries documentary", "weird history facts", "strangest events in history"],
    "inventos": ["invention history documentary", "accidental inventions", "how everyday things were invented"],
    "espacio": ["space mission documentary", "strangest space facts", "apollo documentary"],
    "tecnologia": ["how technology works documentary", "engineering marvels", "biggest engineering failures"],
    "crimen": ["greatest heist documentary", "con artist documentary", "famous scams explained"],
    "salud": ["how the human body works", "medical history documentary", "strange medical cases"],
    "deportes": ["sports science explained", "greatest sports moments history", "sports rules explained"],
    "mente": ["psychology experiments documentary", "cognitive biases explained", "famous psychology experiments"],
    "finanzas": ["money history documentary", "biggest financial scams", "how the economy works"],
}

_cerrojo = threading.Lock()
_explorando: set[str] = set()


# ------------------------------------------------------------------------------------------------ YouTube, sin claves

def _pide(url: str, segundos: float = 12) -> str:
    if os.environ.get("FABRICA_SIN_RED") == "1":           # las pruebas: nada sale a internet
        raise OSError("sin red (FABRICA_SIN_RED=1)")
    sep = "&" if "?" in url else "?"
    req = urllib.request.Request(url + sep + "hl=en&gl=US", headers={"User-Agent": AGENTE, "Accept-Language": "en-US,en;q=0.8",
                                                                      "Cookie": "CONSENT=YES+1; SOCS=CAI"})
    with urllib.request.urlopen(req, timeout=segundos) as r:
        return r.read().decode("utf-8", "replace")


def datos_iniciales(html: str) -> dict:
    """El `ytInitialData` de una página de YouTube (lo que pinta la página, en JSON)."""
    m = re.search(r"(?:var\s+ytInitialData|window\[\"ytInitialData\"\])\s*=\s*", html)
    if not m:
        return {}
    try:
        d, _ = json.JSONDecoder().raw_decode(html[m.end():])
        return d if isinstance(d, dict) else {}
    except ValueError:
        return {}


def numero(texto: str) -> int:
    """«35,482,703 views», «249 thousand views», «1.2M views», «12K», «No views» → visitas."""
    t = (texto or "").lower().replace("\u00a0", " ")
    if not t or t.startswith("no "):
        return 0
    m = re.search(r"(\d[\d,.]*)\s*(thousand|million|billion|[kmb])?\b", t)
    if not m:
        return 0
    cifra, escala = m.group(1), m.group(2) or ""
    mult = {"k": 1e3, "thousand": 1e3, "m": 1e6, "million": 1e6, "b": 1e9, "billion": 1e9}.get(escala, 1)
    if mult == 1:
        return int(re.sub(r"[^\d]", "", cifra) or 0)
    return int(float(cifra.replace(",", "")) * mult)


def _texto(x) -> str:
    if isinstance(x, dict):
        if "simpleText" in x:
            return str(x["simpleText"])
        if "runs" in x:
            return "".join(str(r.get("text") or "") for r in x["runs"] if isinstance(r, dict))
        if "content" in x:
            return str(x["content"])
    return str(x or "")


def _recorre(nodo, clave: str):
    """Todos los diccionarios que cuelgan de `clave` en cualquier parte del árbol."""
    pila = [nodo]
    while pila:
        n = pila.pop()
        if isinstance(n, dict):
            for k, v in n.items():
                if k == clave and isinstance(v, dict):
                    yield v
                elif isinstance(v, (dict, list)):
                    pila.append(v)
        elif isinstance(n, list):
            pila.extend(reversed(n))


def _segundos(duracion: str) -> int:
    s = 0
    for parte in (duracion or "").split(":"):
        s = s * 60 + int(parte) if parte.isdigit() else s
    return s


def videos_de_busqueda(d: dict) -> list[dict]:
    salida, vistos = [], set()
    for v in _recorre(d, "videoRenderer"):
        vid = v.get("videoId")
        if not vid or vid in vistos:
            continue
        vistos.add(vid)
        salida.append({"id": vid, "titulo": _texto(v.get("title"))[:160], "vistas": numero(_texto(v.get("viewCountText"))),
                       "canal": _texto(v.get("ownerText") or v.get("longBylineText"))[:80],
                       "segundos": _segundos(_texto(v.get("lengthText")))})
    for v in _recorre(d, "shortsLockupViewModel"):          # los shorts que salen entre los resultados
        vid = re.sub(r"^shorts-shelf-item-", "", str(v.get("entityId") or ""))
        if not vid or vid in vistos:
            continue
        vistos.add(vid)
        meta = v.get("overlayMetadata") or {}
        titulo = _texto(meta.get("primaryText")) or str(v.get("accessibilityText") or "").split(",")[0]
        # en una búsqueda ya no viene el rótulo de las visitas, solo «Título, 1.2 million views, 8 days ago - play Short»
        dicho = re.findall(r"((?:\d[\d.,]*(?: (?:thousand|million|billion)|[KMB])?|No) views?)\b", str(v.get("accessibilityText") or ""))
        vistas = numero(_texto(meta.get("secondaryText"))) or (numero(dicho[-1]) if dicho else 0)
        salida.append({"id": vid, "titulo": titulo[:160], "vistas": vistas, "canal": "", "segundos": 0, "short": True})
    return salida


def busca(consulta: str, por_visitas: bool = True) -> list[dict]:
    """Los resultados de una búsqueda en YouTube, de más a menos visitas."""
    url = "https://www.youtube.com/results?search_query=" + urllib.parse.quote_plus(consulta)
    if por_visitas:
        url += "&sp=CAM%253D"
    vids = videos_de_busqueda(datos_iniciales(_pide(url)))
    return sorted(vids, key=lambda v: -v["vistas"])


def shorts_del_canal(canal: str) -> list[dict]:
    """Los shorts de la pestaña «Shorts» de un canal (su id UC… o su @), con sus visitas (las que enseña YouTube, redondeadas)."""
    canal = canal.strip()
    base = f"https://www.youtube.com/{canal}" if canal.startswith("@") else f"https://www.youtube.com/channel/{canal}"
    d = datos_iniciales(_pide(base + "/shorts"))
    salida = []
    for v in videos_de_busqueda(d):
        salida.append({k: v[k] for k in ("id", "titulo", "vistas")})
    return salida


def demanda(consulta: str) -> dict:
    """Cuánto público tiene un tema: las visitas de sus vídeos más vistos. La nota es la mediana de los cinco primeros (un
    solo vídeo viral no hace un tema; cinco vídeos grandes, sí)."""
    # solo los que hablan de eso: sin el filtro, «tiger tank schachtellaufwerk» traía de primero un vídeo de camiones de juguete
    claves = [w for w in _norma(consulta).split() if len(w) >= 4] or _norma(consulta).split()
    vids = [v for v in busca(consulta) if any(w in _norma(v["titulo"]) for w in claves)][:10]
    vistas = [v["vistas"] for v in vids]
    nota = int(statistics.median(vistas[:5])) if vistas else 0
    top = vids[0] if vids else {}
    return {"consulta": consulta, "nota": nota, "maximo": max(vistas, default=0),
            "millonarios": sum(1 for x in vistas if x >= 1_000_000),
            "ejemplo": {"titulo": top.get("titulo", ""), "vistas": top.get("vistas", 0),
                        "url": f"https://www.youtube.com/watch?v={top['id']}" if top.get("id") else ""}}


# ------------------------------------------------------------------------------------------------ la lista de temas

def _ruta(nicho: str) -> Path:
    CARPETA.mkdir(parents=True, exist_ok=True)
    return CARPETA / f"{re.sub(r'[^a-z0-9_-]', '', nicho) or 'x'}.json"


def _norma(t: str) -> str:
    t = unicodedata.normalize("NFKD", t or "").encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", " ", t).strip()


def lee(nicho: str) -> dict:
    d = lee_json(_ruta(nicho), {}) or {}
    return d if isinstance(d, dict) else {}


def caducada(nicho: str) -> bool:
    d = lee(nicho)
    libres = [t for t in d.get("temas") or [] if not t.get("usado")]
    return not libres or time.time() - float(d.get("ts") or 0) > DURA_TEMAS


def titulos_semilla(nicho: str) -> list[dict]:
    """Lo más visto del nicho: cada búsqueda de arranque, ordenada por visitas."""
    consultas = SEMILLAS.get(nicho) or [nicho + " documentary"]
    with ThreadPoolExecutor(4) as ex:
        tandas = list(ex.map(lambda q: _seguro(busca, q, defecto=[]), consultas))
    vistos, salida = set(), []
    for tanda in tandas:
        for v in tanda[:12]:
            if v["id"] not in vistos and v["vistas"] > 0:
                vistos.add(v["id"])
                salida.append(v)
    return sorted(salida, key=lambda v: -v["vistas"])[:60]


def _seguro(f, *a, defecto=None):
    try:
        return f(*a)
    except Exception:
        return defecto


IMPOSIBLE_MINIMO = 7   # lo imposible que suena la rareza (1-10, lo puntúa Claude): por debajo, el tema no entra


def _nota_imposible(texto: str) -> int:
    """La nota de «lo imposible que suena» de una línea de Claude; sin nota (una lista vieja), pasa justo."""
    m = re.search(r"\d+", texto or "")
    return max(1, min(10, int(m.group()))) if m else IMPOSIBLE_MINIMO


def _prompt_candidatos(nicho: str, nombre: str, deque: str, titulos: list[dict], hechas: str) -> str:
    lista = "\n".join(f"- {v['titulo']} ({v['vistas']:,} visitas)" for v in titulos) or "- (no se pudo leer YouTube)"
    return f"""Estos son los vídeos más vistos de YouTube sobre el tema de un canal de shorts de «{nombre}» ({deque}):

{lista}

Propón {CANDIDATOS} temas para shorts sacados de lo que esa gente ya quiere ver: cada uno, UN protagonista concreto (una
máquina con su modelo, un animal o una planta con su especie, un suceso con su nombre), no una categoría. Valen los que salen
en esos títulos y los que son de la misma familia. Cada uno tiene que tener una rareza que se pueda ENSEÑAR en el primer
segundo, sin texto (una pieza o una forma rara, un cuerpo que hace algo imposible), y tiene que ser real y comprobable.

Ya están hechos, no los repitas:
{hechas}

La rareza se tiene que poder decir en inglés en 10 palabras o menos, afirmada, y que quien no sabe nada del tema piense
«¿cómo? ¿por qué?» («This machine gun has a hatch for snow»). Puntúala de 1 a 10: 10 es «parece imposible o un error»,
5 es «curioso» (48 ruedas, un motor muy grande), 1 es «un dato técnico». Sé duro: la mayoría no pasa de 6. Lo famoso que sea
la máquina no cuenta.

Devuelve solo {CANDIDATOS} líneas, sin numerar y sin markdown, cada una así:
protagonista | búsqueda en YouTube, en inglés, de 2 a 4 palabras | la rareza, en inglés, en 10 palabras o menos | la nota de 1 a 10"""


def explora(nicho: str, llama, hechas: str = "- (ninguna)") -> dict:
    """Rehace la lista de temas de un nicho. `llama(prompt) -> texto` es la llamada a Claude (la pone quien llama)."""
    from ideas import NICHOS
    nombre, _, deque, _, _ = NICHOS.get(nicho, (nicho, "", nicho, "", []))
    t0 = time.time()
    titulos = titulos_semilla(nicho)
    texto = llama(_prompt_candidatos(nicho, nombre, deque, titulos, hechas))
    candidatos = []
    for linea in (texto or "").splitlines():
        partes = [p.strip(" -•*\t") for p in linea.split("|")]
        if len(partes) >= 2 and partes[0] and partes[1]:
            imposible = _nota_imposible(partes[3] if len(partes) > 3 else "")
            if imposible < IMPOSIBLE_MINIMO:
                continue
            candidatos.append({"protagonista": partes[0][:120], "consulta": partes[1][:80],
                               "rareza": (partes[2] if len(partes) > 2 else "")[:160], "imposible": imposible})
    candidatos = candidatos[:CANDIDATOS + 5]
    with ThreadPoolExecutor(4) as ex:
        medidas = list(ex.map(lambda c: _seguro(demanda, c["consulta"], defecto={}), candidatos))
    anterior = {_norma(t.get("protagonista", "")): t for t in lee(nicho).get("temas") or []}
    temas = []
    for c, m in zip(candidatos, medidas):
        if not m:
            continue
        viejo = anterior.get(_norma(c["protagonista"])) or {}
        temas.append({**c, **{k: m[k] for k in ("nota", "maximo", "millonarios", "ejemplo")},
                      "usado": bool(viejo.get("usado"))})
    temas.sort(key=lambda t: (-t.get("imposible", IMPOSIBLE_MINIMO), -t["nota"]))
    d = {"ts": time.time(), "nicho": nicho, "segundos": round(time.time() - t0, 1),
         "semilla": [{k: v[k] for k in ("titulo", "vistas")} for v in titulos[:20]], "temas": temas}
    escribe_json(_ruta(nicho), d)
    return d


def explora_en_segundo_plano(nicho: str, llama, hechas: str = "- (ninguna)") -> bool:
    """La exploración tarda (unos dos minutos): se lanza aparte y la idea de ahora sigue sin esperarla."""
    with _cerrojo:
        if nicho in _explorando:
            return False
        _explorando.add(nicho)

    def corre():
        try:
            explora(nicho, llama, hechas)
        except Exception:
            pass
        finally:
            with _cerrojo:
                _explorando.discard(nicho)

    threading.Thread(target=corre, daemon=True).start()
    return True


def siguiente(nicho: str, hechos: list[str] | None = None) -> dict | None:
    """El tema libre con más demanda, y lo marca como usado. Se salta los que ya cuenta un vídeo (por su protagonista)."""
    with _cerrojo:
        d = lee(nicho)
        temas = d.get("temas") or []
        hechos_n = " | ".join(_norma(h) for h in (hechos or []))
        for t in temas:
            if t.get("usado"):
                continue
            nombre = _norma(t.get("protagonista", ""))
            clave = max(nombre.split(), key=len, default="")
            t["usado"] = True
            if len(clave) >= 5 and clave in hechos_n:
                continue                       # ya hay un vídeo de eso: fuera, y al siguiente
            t["cuando"] = time.time()
            escribe_json(_ruta(nicho), d)
            return t
        escribe_json(_ruta(nicho), d) if temas else None
        return None


# ------------------------------------------------------------------------------------------------ los ganadores

def canal_de(nicho: str) -> str:
    return str((AJUSTES.get("canales") or {}).get(nicho) or "").strip()


def ganadores(nicho: str, forzar: bool = False) -> dict:
    """Los shorts del canal del nicho, su mediana y los que la superan de largo."""
    canal = canal_de(nicho)
    if not canal:
        return {"canal": "", "shorts": [], "mediana": 0, "ganadores": []}
    ruta = CARPETA / f"ganadores-{re.sub(r'[^A-Za-z0-9_@-]', '', canal)}.json"
    CARPETA.mkdir(parents=True, exist_ok=True)
    d = lee_json(ruta, {}) or {}
    if forzar or time.time() - float(d.get("ts") or 0) > DURA_GANADORES:
        shorts = _seguro(shorts_del_canal, canal, defecto=None)
        if shorts is not None:
            vistas = [s["vistas"] for s in shorts]
            mediana = int(statistics.median(vistas)) if vistas else 0
            umbral = max(MINIMO_GANADOR, VECES_MEDIANA * mediana)
            d = {"ts": time.time(), "canal": canal, "shorts": shorts, "mediana": mediana,
                 "ganadores": [s for s in shorts if s["vistas"] >= umbral]}
            escribe_json(ruta, d)
    return {"canal": canal, "shorts": d.get("shorts") or [], "mediana": d.get("mediana") or 0,
            "ganadores": d.get("ganadores") or []}


# ------------------------------------------------------------------------------------------------ desde la consola

def _llamada_cli():
    """La llamada a Claude para la consola: la misma cuenta, el mismo CLI y el mismo modelo que el panel."""
    from cuentas import Cuentas, _claude_bin, _entorno_cli
    import ideas
    carpeta = Cuentas().carpeta_claude()
    claude = _claude_bin()
    if not carpeta or not claude:
        raise SystemExit("Claude no está conectado en esta instalación")
    modelo = AJUSTES.get("produccion", "modelo") or next(iter(MODELOS))
    return lambda prompt: ideas._llama(claude, modelo, _entorno_cli(carpeta), prompt, 240,
                                       sistema=ideas.SISTEMA_EXPLORADOR)[0]


def _cli(args: list[str]) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    if len(args) < 2 or args[0] not in ("explora", "lista", "ganadores", "busca"):
        print(__doc__)
        return 2
    orden, que = args[0], " ".join(args[1:])
    if orden == "busca":
        for v in busca(que)[:15]:
            print(f"{v['vistas']:>13,}  {v['titulo']}")
        return 0
    if orden == "explora":
        import ideas
        hechas = ideas._hechas(ideas._historia(ideas.de_videos()), que)
        d = explora(que, _llamada_cli(), hechas)
        print(f"{len(d['temas'])} temas en {d['segundos']} s")
    if orden in ("explora", "lista"):
        for t in lee(que).get("temas") or []:
            print(f"{t['nota']:>13,}  {'·' if t.get('usado') else ' '} {t['protagonista']} — {t['rareza']}"
                  f"   [{t['ejemplo']['vistas']:,}: {t['ejemplo']['titulo'][:60]}]")
        return 0
    g = ganadores(que, forzar=True)
    print(f"canal {g['canal'] or '(sin canal en Ajustes → canales)'} · mediana {g['mediana']:,}")
    for s in g["shorts"]:
        print(f"{s['vistas']:>11,}  {'★' if s in g['ganadores'] else ' '} {s['titulo']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(_cli(sys.argv[1:]))
