"""Los planos de Blender de un vídeo: de su lista (blender/planos.json) a clips en la escena, en máquinas alquiladas.

    python blender/clips.py <carpeta del vídeo> [--fotos | --previa] [--maquinas 2] [--solo p03,p07] [--lista planos.json]

- --previa: el clip de verdad pero barato (media resolución, 20 muestras) en <vídeo>/blender/previas/<nombre>.mp4, para
  probar un plano en movimiento sin gastar en el render final; no toca la escena.
- --lista: otra lista de planos de <vídeo>/blender/ (p. ej. pruebas.json, con planos sueltos para probar).

- --fotos: un fotograma de cada plano (el del 60 %) en <vídeo>/blender/fotos/<nombre>.png, para mirarlos antes del vídeo
  (una máquina, unos 5-10 min). Sin --fotos: los clips de verdad, repartidos entre --maquinas máquinas a la vez.
- Deja en la escena: escena/clips/<nombre>.mp4 y <nombre>.json (cámara y anclas por fotograma), escena/clips.json (lo que
  lee el motor) y un <video class="clip"> por clip en escena/index.html (lo que pone HyperFrames debajo de los lienzos).
- Los tiempos se atan a la voz: «de» y «a» de cada plano valen 3.2 (segundos), 'p12' (inicio de la palabra 12), 'p12f' (su
  final) o 'p12+0.2', como en el motor; «disparo» igual (el segundo del vídeo en que dispara).

<vídeo>/blender/planos.json (formato/BLENDER.md § 6):
  { "modelo": "modelo.json",
    "planos": [ { "nombre": "p01", "tipo": "marcha", "camara": "avance", "de": 0, "a": "p9f", "velocidad": 2.5,
                  "torreta": [1.0, 2.2, -20], "hud": [ ... la infografía del motor, con anclas «canon», «oruga»... ] }, ... ] }
<vídeo>/blender/modelo.json: el tanque (blender/kit/tanque.py, arriba); su «glb» se busca en <vídeo>/blender/ y luego en
blender/modelos/.
"""
import argparse, json, math, re, shutil, subprocess, sys, tarfile, time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

RAIZ = Path(__file__).resolve().parent.parent
B = RAIZ / "blender"
sys.path.insert(0, str(RAIZ / "herramientas"))


def _palabras(V: Path) -> list:
    for f in (V / "voz/palabras.json", V / "escena/palabras.json"):
        if f.exists():
            return json.loads(f.read_text(encoding="utf-8"))
    return []


def tiempo(x, P: list, t0: float = 0.0) -> float:
    """El mismo lenguaje de tiempos que el motor (motor.js, tiempo())."""
    if isinstance(x, (int, float)):
        return float(x)
    if isinstance(x, dict):
        w = P[int(x["p"])]; return (w["fin"] if x.get("fin") else w["ini"]) + float(x.get("mas", 0))
    s = str(x).strip()
    m = re.match(r"^p(\d+)(f)?\s*([+-]\s*\d*\.?\d+)?$", s, re.I)
    if m:
        i = int(m[1])
        if i >= len(P):
            raise SystemExit(f"un plano pide la palabra {i} y palabras.json tiene {len(P)}")
        return (P[i]["fin"] if m[2] else P[i]["ini"]) + (float(m[3].replace(" ", "")) if m[3] else 0.0)
    m = re.match(r"^([+-]\s*\d*\.?\d+)$", s)
    if m:
        return t0 + float(m[1].replace(" ", ""))
    return float(s)


def fichas(V: Path, solo: set | None, lista: str = "planos.json") -> tuple[list, dict, Path]:
    D = json.loads((V / "blender" / lista).read_text(encoding="utf-8"))
    mod_f = V / "blender" / D.get("modelo", "modelo.json")
    modelo = json.loads(mod_f.read_text(encoding="utf-8"))
    # donde lo deja `herramientas/modelos.py bajar` (escena/modelos), en blender/ o blender/modelos del vídeo, o los de la casa
    sitios = (V / "blender", V / "blender/modelos", V / "escena/modelos", B / "modelos")
    glb = next((d / modelo.get("glb", "") for d in sitios if (d / modelo.get("glb", "")).is_file()), None)
    if not glb:
        raise SystemExit(f"no encuentro el modelo «{modelo.get('glb')}» (ni en {', '.join(str(d) for d in sitios)})")
    P = _palabras(V); out = []; previo = 0.0
    for i, p in enumerate(D["planos"]):
        f = dict(p); f.setdefault("nombre", f"p{i + 1:02d}")
        de = tiempo(p.get("de", previo), P, previo); a = tiempo(p["a"], P, de) if "a" in p else de + float(p.get("dur", 4))
        if a <= de:
            raise SystemExit(f"el plano {f['nombre']} acaba antes de empezar ({de:.2f} → {a:.2f})")
        de, a = round(de * 30) / 30, round(a * 30) / 30     # cada corte en un fotograma justo: el motor no captura
        f["de"], f["a"] = round(de, 4), round(a, 4)         # un clip que empieza a medio fotograma (maus, 09-12-2026)
        f["dur"] = round(a - de + 0.1, 3)                  # una décima de más: el corte nunca cae en negro
        if p.get("disparo") is not None:
            td = tiempo(p["disparo"], P, de)
            if td < de and isinstance(p["disparo"], (int, float)) and 0 <= p["disparo"] <= a - de:
                # el disparo va en tiempo del vídeo, como «de»; un número pequeño que cabe en el plano es que se escribió
                # desde el principio del plano: se entiende así y se avisa (maus, 09-12-2026: el cañón disparó antes del plano)
                print(f"aviso: el disparo de {f['nombre']} ({p['disparo']}) cae antes del plano; lo tomo desde su principio")
                td = de + float(p["disparo"])
            if not de <= td <= a:
                raise SystemExit(f"el disparo de {f['nombre']} ({td:.2f} s) no cae dentro del plano ({de:.2f} → {a:.2f})")
            f["disparo"] = round(td - de, 3)
        for k in ("torreta", "canon", "rayos"):           # sus tiempos, igual: relativos al plano si vienen como palabras
            if isinstance(p.get(k), list):
                v = list(p[k]); n = 2 if k != "rayos" else 2
                for j in range(n):
                    if isinstance(v[j], str):
                        v[j] = round(tiempo(v[j], P, de) - de, 3)
                f[k] = v
        previo = a
        if not solo or f["nombre"] in solo:
            out.append(f)
    return out, modelo, glb


def _paquete(fs: list, modelo: dict, glb: Path, destino: Path) -> Path:
    paq = destino / "paquete.tar"
    with tarfile.open(paq, "w") as t:
        for n in ("plano.py", "personaje.py", "lote.sh", "descargar.py"):
            t.add(B / n, arcname=n)
        for k in sorted((B / "kit").glob("*.py")):
            t.add(k, arcname=f"kit/{k.name}")
        t.add(glb, arcname="modelo.glb")
        mundos = sorted({f.get("mundo") or modelo.get("mundo") or "bosque" for f in fs if f.get("tipo") not in ("rayosx", "estudio")} or {"bosque"})
        b = ("\n".join(mundos) + "\n").encode(); ti = tarfile.TarInfo("mundos.txt"); ti.size = len(b); ti.mtime = int(time.time())
        import io
        t.addfile(ti, io.BytesIO(b))
        for nombre, datos in [("modelo.json", modelo)] + [(f"fichas/{f['nombre']}.json", {k: v for k, v in f.items() if k != "hud"}) for f in fs]:
            b = json.dumps(datos, ensure_ascii=False, indent=1).encode("utf-8")
            ti = tarfile.TarInfo(nombre); ti.size = len(b); ti.mtime = int(time.time())
            import io
            t.addfile(ti, io.BytesIO(b))
    return paq


def _lote(V: Path, fs: list, modelo: dict, glb: Path, modo: str, parte: str) -> list:
    """Los planos de un grupo, uno detrás de otro y cada uno en su propio trabajo (la máquina se guarda caliente entre
    uno y otro): así cada clip se trae en cuanto está, y si la máquina se cae solo se pierde el plano que estaba haciendo
    (el 08-12-2026 una cuenta sin saldo tiró dos máquinas a la vez y se perdieron 25 minutos de render)."""
    import manos
    manos.PERFIL.update(gpu_ram=23000, dph=1.2)
    _of = manos.ofertas
    manos.ofertas = lambda n=10: [o for o in _of(60) if any(g in str(o.get("gpu_name")) for g in ("4090", "5090"))][:n]
    hechos = []
    for f in fs:
        sal = V / "blender/salidas" / f"{modo}-{parte}" / f["nombre"]
        if sal.exists():
            shutil.rmtree(sal)
        sal.mkdir(parents=True)
        paq = _paquete([f], modelo, glb, sal)
        # preparar unos 6 min la primera vez; cargar la escena, 1-2 min; el vídeo, unos 8 s por fotograma a 48 muestras
        # el cristal de los rayos X cuesta mucho más (tiger-i, 09-12-2026: p05 en 3/4, 5,5 s, cortado a los 37 min), y la nieve
        # o una 4090 lenta pasan de 9 s por fotograma (p07, 2,4 s de nieve, cortado a los 23 min, unos 15 s por fotograma):
        # cortar cuesta más que esperar, porque lo hecho se tira
        spf = 30 if f.get("tipo") == "rayosx" else 15
        if f.get("previa"): spf = spf / 3 + (8 if f.get("niebla") else 0)   # kv2 09-12-2026: la niebla en una 4090 lenta pasó de 23 min   # un cuarto de los píxeles y pocas muestras; la niebla pesa
        max_min = 12 + (f["dur"] * 30 * spf / 60 if modo == "video" else (6 if f.get("tipo") == "rayosx" else 2))
        if f.get("minutos"): max_min = float(f["minutos"])   # la ficha manda (kv2: p07 y p14 se cortaron)
        try:
            fila = manos.correr(paq, f"MODO={modo} bash lote.sh", sal, f"blender-{V.name}"[:50], max_min=min(max_min, 120))
        except Exception as e:               # una máquina que no arranca no tira los demás planos
            fila = {"estado": f"falló: {e}"[:200]}
        paq.unlink(missing_ok=True)
        print(f"{f['nombre']}: {fila.get('estado')} ({fila.get('segundos', '?')} s, {fila.get('coste', '?')} $)", flush=True)
        hechos.append((fila, sal))
    return hechos


def _reparte(fs: list, n: int) -> list:
    """Reparte los planos entre n máquinas para que acaben a la vez (por segundos de vídeo, los largos primero)."""
    cajas = [[] for _ in range(max(1, n))]
    for f in sorted(fs, key=lambda f: -f["dur"] * (2.0 if f.get("tipo") == "rayosx" else 1.0)):
        min(cajas, key=lambda c: sum(x["dur"] for x in c)).append(f)
    return [c for c in cajas if c]


def _index(V: Path, clips: list) -> None:
    """Pone un <video class="clip"> por clip en escena/index.html, dentro de #root y antes de los lienzos del motor."""
    f = V / "escena/index.html"
    h = f.read_text(encoding="utf-8")
    h = re.sub(r"\s*<!-- clips de Blender -->.*?<!-- /clips -->", "", h, flags=re.S)
    tags = "\n".join(
        f'      <video class="clip" id="clip-{c["nombre"]}" src="{c["src"]}" data-start="{c["de"]}" data-duration="{round(c["a"] - c["de"], 3)}" '
        f'data-media-start="0" data-track-index="{i + 1}" muted playsinline '
        f'style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover"></video>' for i, c in enumerate(clips))
    bloque = f"\n      <!-- clips de Blender -->\n{tags}\n      <!-- /clips -->"
    m = re.search(r'(<div id="root"[^>]*>)', h)
    if not m:
        raise SystemExit("escena/index.html no tiene <div id=\"root\">")
    # y lo que dura el vídeo entero: el de los clips o el de la voz y su cola, lo que sea más. La plantilla trae 4 s y, si
    # nadie lo cambia, el motor no captura ni un fotograma de los clips que empiezan después (maus, 09-12-2026)
    fin = max(c["a"] for c in clips)
    vj = V / "voz/voz.json"
    if vj.exists():
        fin = max(fin, float(json.loads(vj.read_text(encoding="utf-8")).get("duracion", 0)) + 0.35)
    fin = math.ceil(fin * 30 - 1e-6) / 30
    raiz = re.sub(r'data-duration="[^"]*"', f'data-duration="{round(fin, 3)}"', m.group(1), count=1)
    h = h[:m.start()] + raiz + bloque + h[m.end():]
    f.write_text(h, encoding="utf-8")


def main() -> int:
    a = argparse.ArgumentParser()
    a.add_argument("video"); a.add_argument("--fotos", action="store_true"); a.add_argument("--maquinas", type=int, default=2)
    a.add_argument("--solo", default=""); a.add_argument("--previa", action="store_true"); a.add_argument("--lista", default="planos.json")
    a.add_argument("--montar", action="store_true", help="sin renderizar: rehace clips.json e index.html con los clips que ya hay (para cambiar la infografía)")
    o = a.parse_args()
    V = Path(o.video)
    if not V.is_absolute() and not V.exists():
        V = RAIZ / "videos" / o.video
    V = V.resolve()
    solo = {s.strip() for s in o.solo.split(",") if s.strip()} or None
    fs, modelo, glb = fichas(V, solo, o.lista)
    if o.previa:
        for f in fs: f["previa"] = True
    if not fs:
        raise SystemExit("no hay planos que hacer")
    modo = "fotos" if o.fotos else "video"
    grupos = [] if o.montar else [fs] if o.fotos else _reparte(fs, o.maquinas)
    if grupos:
        print(f"{len(fs)} planos ({sum(f['dur'] for f in fs):.1f} s) en {len(grupos)} máquina(s), modo {modo}", flush=True)
        with ThreadPoolExecutor(len(grupos)) as ex:
            res = [x for lote in ex.map(lambda ig: _lote(V, ig[1], modelo, glb, modo, str(ig[0] + 1)), enumerate(grupos)) for x in lote]
    else:
        res = []
    malos = []
    if o.fotos:
        dest = V / "blender/fotos"; dest.mkdir(parents=True, exist_ok=True)
    elif o.previa:
        dest = V / "blender/previas"; dest.mkdir(parents=True, exist_ok=True)
    else:
        dest = V / "escena/clips"; dest.mkdir(parents=True, exist_ok=True)
    for fila, sal in res:
        print(json.dumps({k: fila.get(k) for k in ("estado", "segundos", "coste", "instancia")}, ensure_ascii=False))
    for f in ([] if o.montar else fs):
        n = f["nombre"]; sal = next((s for _, s in res if (s / f"{n}.json").exists()), None)
        hecho = sal and (sal / (f"{n}.png" if o.fotos else f"{n}.mp4")).exists()
        if not hecho:
            malos.append(n); continue
        if o.fotos:
            shutil.copy2(sal / f"{n}.png", dest / f"{n}.png")
        else:
            shutil.copy2(sal / f"{n}.mp4", dest / f"{n}.mp4"); shutil.copy2(sal / f"{n}.json", dest / f"{n}.json")
    if not o.fotos and not o.previa:
        lista = []
        cj = V / "escena/clips.json"
        todos, _, _ = fichas(V, None, o.lista)
        for f in todos:
            if (dest / f"{f['nombre']}.mp4").exists():
                lista.append({"nombre": f["nombre"], "src": f"clips/{f['nombre']}.mp4", "de": f["de"], "a": f["a"],
                              "anclas": f"clips/{f['nombre']}.json", "hud": f.get("hud", [])})
        cj.write_text(json.dumps(lista, ensure_ascii=False, indent=1), encoding="utf-8")
        _index(V, lista)
        print(f"escena/clips.json: {len(lista)} clips")
    if malos:
        print("SIN HACER:", ", ".join(malos), "(mira blender/salidas/*/<nombre>.log)")
        return 4
    print("HECHO", dest)
    return 0


if __name__ == "__main__":
    sys.exit(main())
