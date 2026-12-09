# Baja recursos CC0 de Poly Haven a /trabajo/ph (en la máquina alquilada; lote.sh lo enlaza a /root/ph, que dura entre trabajos), solo los de los mundos que piden los planos
# (/trabajo/mundos.txt, una palabra por línea; sin él, el bosque):
#   modelos glTF 1k → /trabajo/ph/<id>/<id>.gltf · texturas 2k → /trabajo/ph/<papel>/{diff,nor,rough}.jpg
#   cielos HDRI 4k → /trabajo/cielo_<mundo>.hdr
# Cada papel (el suelo del desierto, su camino...) lleva varias candidatas: vale la primera que exista. Así un nombre
# que Poly Haven cambie o quite no rompe el render (el mundo usa un color liso en su lugar).
import json, os, sys, urllib.request, concurrent.futures as cf
BASE = "/trabajo/ph"
MUNDOS = {
    "bosque": {
        "modelos": ["fir_tree_01", "fir_sapling", "fir_sapling_medium", "grass_medium_01", "boulder_01", "dead_tree_trunk", "dry_branches_medium_01"],
        "texturas": {"muddy_tracks": ["muddy_tracks"], "forest_ground_04": ["forest_ground_04"], "sparse_grass": ["sparse_grass"]},
        "cielo": ["kloofendal_48d_partly_cloudy_puresky", "kloofendal_43d_clear_puresky"],
    },
    "desierto": {
        "modelos": ["boulder_01", "dead_tree_trunk", "dry_branches_medium_01", "rock_09", "rock_07", "namaqualand_boulder_02", "namaqualand_boulder_05"],
        "texturas": {"desierto_suelo": ["aerial_sand", "sand_01", "red_sand", "dense_sand"],
                     "desierto_camino": ["sandy_gravel", "gravelly_sand", "sandy_gravel_02", "dirt"],
                     "desierto_grieta": ["mud_cracked_dry_03", "cracked_red_ground"]},
        "cielo": ["goegap", "aarfontein_pan", "syferfontein_18d_clear_puresky", "kloofendal_43d_clear_puresky"],
    },
    "nieve": {
        "modelos": ["fir_tree_01", "fir_sapling", "fir_sapling_medium", "boulder_01", "dead_tree_trunk"],
        "texturas": {"nieve_suelo": ["snow_02", "snow_field_aerial", "snow_03", "snow_01"],
                     "nieve_camino": ["snow_04", "muddy_tracks"]},
        "cielo": ["snowy_field", "snowy_park_01", "kloofendal_overcast_puresky", "kloofendal_48d_partly_cloudy_puresky"],
    },
    "ruinas": {
        "modelos": ["boulder_01", "rock_09"],
        "texturas": {"ruinas_suelo": ["aerial_rocks_02", "rocky_trail", "brown_mud_rocks_01", "dirt"],
                     "ruinas_calle": ["patterned_cobblestone", "cobblestone_floor_04", "square_pavers"],
                     "ruinas_ladrillo": ["red_brick_03", "broken_brick_wall", "red_bricks_04"],
                     "ruinas_yeso": ["damaged_plaster", "rough_plaster_brick", "rough_plaster_03"]},
        "cielo": ["kloofendal_48d_partly_cloudy_puresky", "kloofendal_43d_clear_puresky"],
    },
    "agua": {
        "modelos": [],
        "texturas": {},
        "cielo": ["kloofendal_48d_partly_cloudy_puresky", "belfast_sunset_puresky", "qwantani_puresky"],
    },
}
def js(u): return json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "fabrica-shorts"}), timeout=60))
def baja(url, ruta):
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    if os.path.exists(ruta) and os.path.getsize(ruta) > 0: return
    urllib.request.urlretrieve(url, ruta)
def ficheros(aid):
    try: return js(f"https://api.polyhaven.com/files/{aid}")
    except Exception: return None

pedidos = ["bosque"]
if os.path.exists("/trabajo/mundos.txt"):
    pedidos = [l.strip() for l in open("/trabajo/mundos.txt") if l.strip() in MUNDOS] or pedidos
trabajos, vistos, cielos = [], set(), {}
for mundo in pedidos:
    M = MUNDOS[mundo]
    for m in M["modelos"]:
        if m in vistos: continue
        vistos.add(m); d = ficheros(m)
        if not d or "gltf" not in d: print("sin modelo", m); continue
        g = d["gltf"]["1k"]["gltf"]
        trabajos.append((g["url"], f"{BASE}/{m}/{m}.gltf"))
        for rel, inf in g.get("include", {}).items(): trabajos.append((inf["url"], f"{BASE}/{m}/{rel}"))
    for papel, candidatas in M["texturas"].items():
        for t in candidatas:
            d = ficheros(t)
            if not d or "Diffuse" not in d: continue
            for clave, nombre in (("Diffuse", "diff"), ("nor_gl", "nor"), ("Rough", "rough")):
                if clave in d:
                    r = d[clave]["2k"]; f = r.get("jpg") or r.get("png")
                    trabajos.append((f["url"], f"{BASE}/{papel}/{nombre}.{'jpg' if 'jpg' in r else 'png'}"))
            print("TEXTURA", papel, "=", t); break
        else: print("sin textura para", papel)
    for h in M["cielo"]:
        d = ficheros(h)
        if d and "hdri" in d:
            # cada cielo con su nombre, y cielo_<mundo>.hdr apuntándolo: si un mundo cambia de cielo, la máquina que ya
            # tenía el viejo baja el nuevo (antes se quedaba con el viejo porque el fichero ya existía)
            trabajos.append((d["hdri"]["4k"]["hdr"]["url"], f"{BASE}/hdri/{h}.hdr")); cielos[mundo] = h; print("CIELO", mundo, "=", h); break
    else: print("sin cielo para", mundo)
with cf.ThreadPoolExecutor(12) as ex: list(ex.map(lambda a: baja(*a), trabajos))
for mundo, h in cielos.items():
    dst = f"{BASE}/cielo_{mundo}.hdr"
    if os.path.lexists(dst): os.remove(dst)
    os.symlink(f"{BASE}/hdri/{h}.hdr", dst)
if os.path.exists(f"{BASE}/cielo_bosque.hdr"):
    if os.path.lexists(f"{BASE}/cielo.hdr"): os.remove(f"{BASE}/cielo.hdr")
    os.symlink(os.path.realpath(f"{BASE}/cielo_bosque.hdr"), f"{BASE}/cielo.hdr")
print("POLYHAVEN", len(trabajos), "ficheros,", ", ".join(pedidos))
