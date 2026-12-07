"""Modelos 3D de verdad para el modo realista (el formato «como-funciona»): se buscan en Sketchfab, se bajan con licencia
que permite usarlos en un vídeo con anuncios y se apuntan para la descripción.

    python herramientas/modelos.py buscar "sherman m4"                los descargables con licencia válida (CC BY, CC BY-SA, CC0)
    python herramientas/modelos.py buscar "tiger tank" --n 20 --todas   también los de licencia no válida (para ver qué hay)
    python herramientas/modelos.py ver <uid>                          su ficha: autor, licencia, caras, si se puede bajar
    python herramientas/modelos.py bajar <uid> <vídeo> <nombre>       lo baja a <vídeo>/escena/modelos/<nombre>.glb y lo apunta en
                                                                      <vídeo>/creditos.json (de ahí sale la línea de la descripción)
    python herramientas/modelos.py nodos <fichero.glb>                el árbol de nodos con su tamaño: para elegir las partes que se
                                                                      mueven (torreta, cañón, escotilla) en la pieza `modelo`

Licencias: solo **CC BY 4.0, CC BY-SA 4.0 y CC0** (las tres permiten uso comercial y la monetización del canal). Nunca NC
(no comercial) ni ND (sin derivados: un render animado es una obra derivada) ni las de la tienda («Standard», «Editorial»).
Si un modelo no las cumple, `bajar` se niega.

Buscar no necesita clave. Bajar necesita el token de API de una cuenta gratuita de Sketchfab (sketchfab.com → Settings →
Password & API → API Token): SKETCHFAB_API_TOKEN, que se pone en el panel (Ajustes → Claves) o en claves.env. Lo bajado se
guarda también en una caché (~/.cache/fabrica-modelos/) para no bajarlo dos veces.

Antes de usar un modelo, mírale la cara: que sea la máquina que dice (variante y época), sin logotipos de terceros ni
símbolos prohibidos (biblia §7), y que no pese demasiado (avisa por encima de 40 MB y de 600.000 caras).
"""
from __future__ import annotations

import json
import shutil
import struct
import sys
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from io import BytesIO
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from claves import clave  # noqa: E402

API = "https://api.sketchfab.com/v3"
VALIDAS = {"by": "CC BY 4.0", "by-sa": "CC BY-SA 4.0", "cc0": "CC0"}
CACHE = Path.home() / ".cache" / "fabrica-modelos"
UA = {"User-Agent": "fabrica-shorts/0.1"}


def _pide(url: str, token: str | None = None) -> dict:
    cab = dict(UA)
    if token:
        cab["Authorization"] = f"Token {token}"
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=cab), timeout=40) as r:
            return json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        cuerpo = e.read().decode("utf-8", "replace")[:300]
        if e.code in (401, 403) and token:
            sys.exit(f"Sketchfab no acepta el token ({e.code}). Revisa SKETCHFAB_API_TOKEN. {cuerpo}")
        sys.exit(f"Sketchfab contesta {e.code}: {cuerpo}")
    except urllib.error.URLError as e:
        sys.exit(f"no llego a Sketchfab: {e.reason}")


# la búsqueda solo trae el nombre de la licencia («CC Attribution»); la ficha del modelo, también su código («by»)
POR_NOMBRE = {"cc attribution": "by", "cc attribution-sharealike": "by-sa", "cc0 public domain": "cc0", "public domain": "cc0"}


def licencia_de(m: dict) -> tuple[str, str | None]:
    lic = m.get("license") or {}
    if isinstance(lic, dict):
        slug = (lic.get("slug") or "").lower() or POR_NOMBRE.get((lic.get("label") or "").strip().lower(), (lic.get("label") or "").lower())
    else:
        slug = POR_NOMBRE.get(str(lic).strip().lower(), str(lic).lower())
    return slug, VALIDAS.get(slug)


def buscar(texto: str, n: int = 12, todas: bool = False) -> None:
    q = urllib.parse.urlencode({"type": "models", "q": texto, "downloadable": "true", "count": 24, "sort_by": "-likeCount"})
    d = _pide(f"{API}/search?{q}")
    filas = 0
    for m in d.get("results") or []:
        slug, valida = licencia_de(m)
        if not valida and not todas:
            continue
        caras = m.get("faceCount") or 0
        autor = (m.get("user") or {}).get("displayName") or (m.get("user") or {}).get("username") or "?"
        print(f"{m['uid']}  {m.get('name', '')[:60]:60}  {autor[:22]:22}  {valida or ('NO VALE: ' + slug):14}  {caras:>9,} caras  ♥{m.get('likeCount', 0)}"
              .replace(",", "."))
        filas += 1
        if filas >= n:
            break
    if not filas:
        print("nada descargable con licencia válida: prueba otras palabras (el nombre de la variante, «ww2», el país)")


def ver(uid: str) -> dict:
    m = _pide(f"{API}/models/{uid}")
    slug, valida = licencia_de(m)
    autor = (m.get("user") or {}).get("displayName") or (m.get("user") or {}).get("username")
    print(f"{m.get('name')}\n  autor: {autor} · {(m.get('user') or {}).get('profileUrl', '')}\n  licencia: {valida or 'NO VALE (' + slug + ')'}"
          f"\n  caras: {m.get('faceCount')} · vértices: {m.get('vertexCount')} · descargable: {m.get('isDownloadable')}"
          f"\n  página: {m.get('viewerUrl')}")
    return m


def bajar(uid: str, video: Path, nombre: str) -> Path:
    m = _pide(f"{API}/models/{uid}")
    slug, valida = licencia_de(m)
    if not valida:
        sys.exit(f"{uid}: su licencia ({slug or 'desconocida'}) no permite usarlo en un vídeo con anuncios. Solo CC BY, CC BY-SA o CC0.")
    if not m.get("isDownloadable"):
        sys.exit(f"{uid}: no es descargable")
    destino = video / "escena" / "modelos" / f"{nombre}.glb"
    destino.parent.mkdir(parents=True, exist_ok=True)
    cache = CACHE / f"{uid}.glb"
    if not cache.is_file():
        token = clave("SKETCHFAB_API_TOKEN")
        enlaces = _pide(f"{API}/models/{uid}/download", token)
        url = (enlaces.get("glb") or {}).get("url")
        if url:
            datos = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=300).read()
        else:   # solo hay glTF en zip: se convierte a .glb empaquetando bin y texturas
            url = (enlaces.get("gltf") or {}).get("url")
            if not url:
                sys.exit(f"{uid}: Sketchfab no da ni .glb ni glTF")
            datos = gltf_zip_a_glb(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=300).read())
        CACHE.mkdir(parents=True, exist_ok=True)
        cache.write_bytes(datos)
    shutil.copyfile(cache, destino)
    mb = destino.stat().st_size / 1e6
    if mb > 40:
        print(f"aviso: pesa {mb:.0f} MB; el render lo carga en cada máquina (busca uno más ligero si hay)")
    if (m.get("faceCount") or 0) > 600_000:
        print(f"aviso: {m['faceCount']:,} caras; puede ir lento".replace(",", "."))
    # crédito para la descripción
    autor = (m.get("user") or {}).get("displayName") or (m.get("user") or {}).get("username") or "?"
    ruta = video / "creditos.json"
    creditos = json.loads(ruta.read_text(encoding="utf-8")) if ruta.exists() else []
    creditos = [x for x in creditos if x.get("archivo") != destino.name]
    creditos.append({"archivo": destino.name, "tipo": "modelo", "clave": uid, "titulo": m.get("name"), "autor": autor,
                     "licencia": valida, "licencia_url": (m.get("license") or {}).get("url"), "pagina": m.get("viewerUrl")})
    ruta.write_text(json.dumps(creditos, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{destino} ({mb:.1f} MB) · {valida} · {autor} (apuntado en creditos.json)")
    print(f"en la historia: ['modelo', {{ id: '{nombre}', archivo: 'modelos/{nombre}.glb', largo: <metros reales> }}]")
    return destino


def gltf_zip_a_glb(zbytes: bytes) -> bytes:
    """Un glTF en zip (scene.gltf + scene.bin + texturas) a un único .glb."""
    z = zipfile.ZipFile(BytesIO(zbytes))
    nombres = z.namelist()
    principal = next((n for n in nombres if n.endswith(".gltf")), None)
    if not principal:
        raise SystemExit("el zip no trae .gltf")
    base = str(Path(principal).parent)
    leer = lambda rel: z.read(str(Path(base) / urllib.parse.unquote(rel)) if base not in ("", ".") else urllib.parse.unquote(rel))  # noqa: E731
    g = json.loads(z.read(principal).decode("utf-8"))
    binario = bytearray()

    def mete(datos: bytes) -> tuple[int, int]:
        while len(binario) % 4:
            binario.append(0)
        ini = len(binario)
        binario.extend(datos)
        return ini, len(datos)
    # los buffers externos se juntan en uno
    desplaza = []
    for b in g.get("buffers", []):
        ini, _ = mete(leer(b["uri"]))
        desplaza.append(ini)
    for v in g.get("bufferViews", []):
        v["byteOffset"] = v.get("byteOffset", 0) + desplaza[v.get("buffer", 0)]
        v["buffer"] = 0
    # las imágenes, dentro
    for im in g.get("images", []):
        if "uri" in im and not im["uri"].startswith("data:"):
            datos = leer(im.pop("uri"))
            ini, largo = mete(datos)
            g.setdefault("bufferViews", []).append({"buffer": 0, "byteOffset": ini, "byteLength": largo})
            im["bufferView"] = len(g["bufferViews"]) - 1
            im["mimeType"] = "image/png" if datos[:4] == b"\x89PNG" else "image/jpeg"
    while len(binario) % 4:
        binario.append(0)
    g["buffers"] = [{"byteLength": len(binario)}]
    js = json.dumps(g, separators=(",", ":")).encode("utf-8")
    js += b" " * ((4 - len(js) % 4) % 4)
    total = 12 + 8 + len(js) + 8 + len(binario)
    return (struct.pack("<III", 0x46546C67, 2, total) + struct.pack("<II", len(js), 0x4E4F534A) + js
            + struct.pack("<II", len(binario), 0x004E4942) + bytes(binario))


def _limpia(n: str) -> str:
    """Como el cargador de three deja los nombres (sin . : / [ ] y los espacios a _)."""
    import re
    return re.sub(r"[\[\].:/]", "", re.sub(r"\s", "_", n or ""))


def nodos(fichero: Path) -> None:
    b = fichero.read_bytes()
    if b[:4] != b"glTF":
        sys.exit(f"{fichero} no es un .glb")
    n = struct.unpack("<I", b[12:16])[0]
    g = json.loads(b[20:20 + n])
    accesos, mallas, ns = g.get("accessors", []), g.get("meshes", []), g.get("nodes", [])

    def tam_malla(mi: int) -> str:
        mn, mx = [1e9] * 3, [-1e9] * 3
        for p in mallas[mi].get("primitives", []):
            a = accesos[p["attributes"]["POSITION"]]
            if "min" in a:
                mn = [min(x, y) for x, y in zip(mn, a["min"])]
                mx = [max(x, y) for x, y in zip(mx, a["max"])]
        return "×".join(f"{max(0, y - x):.2f}" for x, y in zip(mn, mx)) if mx[0] > -1e9 else "?"

    hijos = {c for nd in ns for c in nd.get("children", [])}
    escena = (g.get("scenes") or [{}])[g.get("scene", 0)].get("nodes") or [i for i in range(len(ns)) if i not in hijos]

    def pinta(i: int, nivel: int) -> None:
        nd = ns[i]
        extra = f"  malla {tam_malla(nd['mesh'])} (sin escalar)" if "mesh" in nd else ""
        print(f"{'  ' * nivel}{_limpia(nd.get('name')) or '(sin nombre)'}{extra}")
        for c in nd.get("children", []):
            pinta(c, nivel + 1)
    for i in escena:
        pinta(i, 0)


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    if a[0] == "buscar" and len(a) >= 2:
        n = int(a[a.index("--n") + 1]) if "--n" in a else 12
        buscar(a[1], n, "--todas" in a)
    elif a[0] == "ver" and len(a) >= 2:
        ver(a[1])
    elif a[0] == "bajar" and len(a) >= 4:
        bajar(a[1], Path(a[2]).resolve(), a[3])
    elif a[0] == "nodos" and len(a) >= 2:
        nodos(Path(a[1]))
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
