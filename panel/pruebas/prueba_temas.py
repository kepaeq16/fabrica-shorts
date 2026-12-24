"""    python panel/pruebas/prueba_temas.py

El explorador de temas sin internet y sin Claude: las páginas de YouTube se cambian por unas de mentira con la misma forma
(`ytInitialData`) y la llamada a Claude por una que devuelve líneas fijas. Se comprueba lo que no depende de ellos: leer las
visitas, ordenar los temas por demanda, no repetir los ya hechos, encontrar los ganadores de un canal y que el generador de
ideas alterne secuelas y temas con demanda."""
import json
import os
import sys
import tempfile
from pathlib import Path

os.environ["NOCTURNO_DATOS"] = tempfile.mkdtemp(prefix="fabrica-temas-")
os.environ["FABRICA_SIN_RED"] = "1"
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.stdout.reconfigure(encoding="utf-8")

import temas  # noqa: E402
import ideas  # noqa: E402
from nucleo import AJUSTES  # noqa: E402

fallos = []


def comprueba(que: str, ok: bool, detalle: object = "") -> None:
    print(("  ✓ " if ok else "  ✗ ") + que + (f"  → {detalle}" if detalle != "" and not ok else ""))
    if not ok:
        fallos.append(que)


def pagina(datos: dict) -> str:
    return f'<html><script>var ytInitialData = {json.dumps(datos)};</script><script>var otra = 1;</script></html>'


def video(vid, titulo, vistas, dur="12:01"):
    return {"videoRenderer": {"videoId": vid, "title": {"runs": [{"text": titulo}]}, "viewCountText": {"simpleText": vistas},
                              "ownerText": {"runs": [{"text": "Canal"}]}, "lengthText": {"simpleText": dur}}}


def short(vid, titulo, vistas):
    return {"shortsLockupViewModel": {"entityId": f"shorts-shelf-item-{vid}",
                                      "accessibilityText": f"{titulo}, {vistas} - play Short",
                                      "overlayMetadata": {"primaryText": {"content": titulo}, "secondaryText": {"content": vistas}}}}


print("Las visitas")
for texto, n in [("35,482,703 views", 35482703), ("249 thousand views", 249000), ("1.2M views", 1200000), ("12K views", 12000),
                 ("No views", 0), ("1 view", 1), ("2.5 million views", 2500000), ("", 0)]:
    comprueba(f"«{texto}» → {n:,}", temas.numero(texto) == n, temas.numero(texto))

buscado = {"x": [{"shortsLockupViewModel": {"entityId": "shorts-shelf-item-N1", "accessibilityText": "He Fell, 1.2 million views, 8 days ago - play Short"}},
                 {"shortsLockupViewModel": {"entityId": "shorts-shelf-item-N2", "accessibilityText": "9 views of a wing, 13 thousand views, 21 hours ago - play Short"}},
                 {"shortsLockupViewModel": {"entityId": "shorts-shelf-item-N3", "accessibilityText": "Nuevo, No views, 3 minutes ago - play Short"}}]}
comprueba("en una búsqueda, las visitas y no los días que lleva", [x["vistas"] for x in temas.videos_de_busqueda(buscado)] == [1200000, 13000, 0], temas.videos_de_busqueda(buscado))

print("Las páginas")
busqueda = {"contents": {"a": [{"itemSectionRenderer": {"contents": [video("A1", "Tiger I documentary", "35,482,703 views"),
                                                                       video("A2", "Panther explained", "1,204 views"),
                                                                       short("S1", "Tank short", "2.1M views"),
                                                                       video("A1", "repetido", "1 view")]}}]}}
d = temas.datos_iniciales(pagina(busqueda))
comprueba("se lee el ytInitialData", bool(d))
v = temas.videos_de_busqueda(d)
comprueba("salen los vídeos y los shorts, sin repetidos", [x["id"] for x in v] == ["A1", "A2", "S1"], v)
comprueba("con sus visitas y su duración", v[0]["vistas"] == 35482703 and v[0]["segundos"] == 721 and v[2]["vistas"] == 2100000, v)
comprueba("una página sin datos no rompe nada", temas.datos_iniciales("<html></html>") == {})

print("La demanda y la lista de temas")
mundo = {
    "tiger tank": [("T1", "Tiger tank", 9_000_000), ("T2", "Tiger 2", 5_000_000), ("T3", "Tiger x", 4_000_000), ("T4", "Tiger y", 3_000_000),
                   ("T5", "Tiger z", 2_000_000)],
    "char b1": [("B1", "Char B1", 300_000), ("B2", "Char B1 x", 20_000)],
    "maxim gun": [("M1", "Maxim gun documentary", 2_000_000), ("M2", "Maxim x", 1_500_000), ("M3", "Maxim y", 1_000_000)],
}


def busca_falsa(consulta, por_visitas=True):
    return [{"id": i, "titulo": t, "vistas": n, "canal": "", "segundos": 600} for i, t, n in mundo.get(consulta, [])]


temas.busca = busca_falsa
dm = temas.demanda("tiger tank")
comprueba("la nota es la mediana de los cinco más vistos", dm["nota"] == 4_000_000 and dm["millonarios"] == 5, dm)
mundo["tiger tank"].insert(0, ("X1", "Monster trucks for kids", 90_000_000))
comprueba("los que no hablan del tema no cuentan", temas.demanda("tiger tank")["ejemplo"]["titulo"] == "Tiger tank")
comprueba("con el vídeo más visto de ejemplo", dm["ejemplo"]["titulo"] == "Tiger tank" and "T1" in dm["ejemplo"]["url"], dm)

pedido = {}


def llama_falsa(prompt):
    pedido["prompt"] = prompt
    return ("Char B1 bis | char b1 | aims its gun by turning the whole tank | 8\n"
            "1. Tiger I | tiger tank | 48 overlapping road wheels | 5\n"
            "Maxim M1910 | maxim gun | a hatch on the water jacket for snow | 9\n"
            "Tiger II | tiger 2 | it is very big | 3\n"
            "Tiger tank crank | tiger tank | two men start it by hand | 8\n"
            "línea que no vale\n")


temas.SEMILLAS["militar"] = ["tiger tank"]
lista = temas.explora("militar", llama_falsa, "- KV-2: torreta enorme")
comprueba("Claude ve los títulos más vistos del nicho", "Tiger tank (9,000,000 visitas)" in pedido["prompt"], pedido["prompt"][:300])
comprueba("y lo ya hecho", "KV-2" in pedido["prompt"])
comprueba("lo que solo es curioso (menos de 7) no entra", all(t["imposible"] >= 7 for t in lista["temas"]), lista["temas"])
comprueba("primero lo más imposible; la demanda desempata", [t["consulta"] for t in lista["temas"]] == ["maxim gun", "tiger tank", "char b1"],
          [t["consulta"] for t in lista["temas"]])
comprueba("Claude puntúa lo imposible y se le pide la rareza en 10 palabras", "de 1 a 10" in pedido["prompt"] and "10 palabras" in pedido["prompt"])
comprueba("se guardan en disco", temas.lee("militar").get("temas") and not temas.caducada("militar"))
t = temas.siguiente("militar", ["Ya hice un vídeo de la Maxim M1910 y su trampilla"])
comprueba("el siguiente se salta lo que ya cuenta un vídeo", t and t["consulta"] == "tiger tank", t)
comprueba("y queda marcado", all(x["usado"] for x in temas.lee("militar")["temas"] if x["consulta"] in ("tiger tank", "maxim gun")))
temas.explora("militar", llama_falsa)
comprueba("al rehacer la lista, lo usado sigue usado", temas.siguiente("militar", [])["consulta"] == "char b1")
comprueba("sin libres, la lista está caducada", temas.caducada("militar") and temas.siguiente("militar", []) is None)

print("Los ganadores")
comprueba("sin canal en Ajustes, no hay ganadores", temas.ganadores("militar")["ganadores"] == [])
AJUSTES.cambia({"canales": {"militar": "UCprueba"}})
temas.shorts_del_canal = lambda canal: [{"id": f"x{i}", "titulo": f"Corriente {i}", "vistas": 1500 + i * 100} for i in range(8)] + [
    {"id": "g1", "titulo": "This Machine Gun Has a Hatch for Snow", "vistas": 249_000},
    {"id": "g2", "titulo": "Casi", "vistas": 9_000}]
g = temas.ganadores("militar", forzar=True)
comprueba("ganador: 5 veces la mediana y 10.000 visitas", [s["id"] for s in g["ganadores"]] == ["g1"], g["ganadores"])
temas.shorts_del_canal = lambda canal: (_ for _ in ()).throw(OSError("sin red"))
comprueba("sin red se quedan los de antes", [s["id"] for s in temas.ganadores("militar", forzar=True)["ganadores"]] == ["g1"])

print("El generador de ideas con los datos")
temas.explora("militar", llama_falsa)
libre = temas.lee("militar")
for x in libre["temas"]:
    x["usado"] = False
temas.escribe_json(temas._ruta("militar"), libre)
tipos = [(ideas._pista("militar", [], llama_falsa) or {}).get("tipo") for _ in range(6)]
comprueba("una de cada tres, secuela del ganador", tipos.count("secuela") == 2, tipos)
comprueba("las otras, temas con demanda", tipos.count("demanda") == 3 and None in tipos, tipos)  # el sexto: ya no quedan
p = ideas._pista_texto({"tipo": "secuela", "titulo": "This Machine Gun Has a Hatch for Snow", "vistas": 249000, "mediana": 2000,
                        "veces": 124})
comprueba("el encargo de una secuela nombra al ganador y la media", "Hatch for Snow" in p and "124 veces" in p, p)
p = ideas._prompt("militar", "en", [], "las orugas", "alemana", 1, None,
                  {"tipo": "demanda", "protagonista": "Tiger I", "rareza": "48 ruedas", "ejemplo": {"titulo": "Tiger tank", "vistas": 9e6}})
comprueba("el encargo lleva el tema con demanda y la prueba del primer plano",
          "Tiger I" in p and "9,000,000" in p and "primer plano" in p.lower(), p[:200])
_, ficha, _ = ideas._trocea("IDEA\nUna.\nFICHA\nprotagonista: Maxim M1910\nsuceso: s\nmecanismo: m\nprimer plano: la tapa abierta con nieve")
comprueba("la ficha guarda el primer plano", ficha.get("primer_plano") == "la tapa abierta con nieve", ficha)

print()
print("todo bien" if not fallos else f"{len(fallos)} fallo(s): " + "; ".join(fallos))
sys.exit(1 if fallos else 0)
