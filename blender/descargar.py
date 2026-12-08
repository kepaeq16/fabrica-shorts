# Baja recursos CC0 de Poly Haven a /trabajo/ph/<id>/ (modelos glTF 1k con sus texturas; texturas 2k jpg).
import json, os, sys, urllib.request, concurrent.futures as cf
BASE = "/trabajo/ph"
MODELOS = ["fir_tree_01", "fir_sapling", "fir_sapling_medium", "grass_medium_01", "boulder_01", "dead_tree_trunk", "dry_branches_medium_01"]
TEXTURAS = ["muddy_tracks", "forest_ground_04", "sparse_grass"]
def js(u): return json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "fabrica-shorts"}), timeout=60))
def baja(url, ruta):
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    if os.path.exists(ruta) and os.path.getsize(ruta) > 0: return
    urllib.request.urlretrieve(url, ruta)
trabajos = []
for m in MODELOS:
    try:
        g = js(f"https://api.polyhaven.com/files/{m}")["gltf"]["1k"]["gltf"]
        trabajos.append((g["url"], f"{BASE}/{m}/{m}.gltf"))
        for rel, inf in g.get("include", {}).items(): trabajos.append((inf["url"], f"{BASE}/{m}/{rel}"))
    except Exception as e: print("sin modelo", m, e)
for t in TEXTURAS:
    try:
        d = js(f"https://api.polyhaven.com/files/{t}")
        for clave, nombre in (("Diffuse", "diff"), ("nor_gl", "nor"), ("Rough", "rough"), ("Displacement", "disp")):
            if clave in d:
                r = d[clave]["2k"]; f = r.get("jpg") or r.get("png")
                trabajos.append((f["url"], f"{BASE}/{t}/{nombre}.{'jpg' if 'jpg' in r else 'png'}"))
    except Exception as e: print("sin textura", t, e)
with cf.ThreadPoolExecutor(12) as ex: list(ex.map(lambda a: baja(*a), trabajos))
print("POLYHAVEN", len(trabajos), "ficheros")
