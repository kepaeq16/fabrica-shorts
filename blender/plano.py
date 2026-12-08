# Un plano de Blender de la fábrica, a partir de su ficha. Lo lanza lote.sh en la máquina alquilada:
#   blender -b -P plano.py -- <ficha.json> <salida> <fotos|video>
# Lee /trabajo/modelo.json y /trabajo/modelo.glb (el tanque del vídeo). Deja en <salida>:
#   fotos: <nombre>.png (el fotograma del 60 %) · video: cuadros_<nombre>/f_####.png · siempre: <nombre>.json (las anclas)
#
# La ficha (formato/BLENDER.md § 6):
#   { "nombre": "p03", "tipo": "marcha|disparo|rayosx|estudio", "camara": "avance|oruga|lateral|frente|trasera|cenital|
#     disparo|giro|rayosx|detalle", "dur": 4.2, "velocidad": 2.5, "torreta": [t0, t1, grados], "canon": [t0, t1, grados],
#     "disparo": 2.0, "fuerza": 1.0, "rayos": [t0, t1], "tripulacion": ["conductor", ...], "muestras": 64, "polvo": true }
import sys, os, json, math
sys.path[:0] = ["/trabajo/kit", "/trabajo", os.path.join(os.path.dirname(os.path.abspath(__file__)), "kit")]
import bpy
from mathutils import Vector
import comun, tanque, efectos, camaras
from comun import paso, tramo

args = sys.argv[sys.argv.index("--") + 1:]
FICHA, SAL, MODO = args[0], args[1], (args[2] if len(args) > 2 else "fotos")
F = json.load(open(FICHA, encoding="utf-8"))
RAIZ = os.path.dirname(os.path.abspath(FICHA)) + "/.."
MOD = json.load(open("/trabajo/modelo.json", encoding="utf-8"))
GLB = "/trabajo/modelo.glb"
FPS = 30; DUR = float(F.get("dur", 5)); NF = max(2, round(DUR * FPS))
TIPO = F.get("tipo", "marcha"); NOMBRE = F.get("nombre", "plano")
CAM = F.get("camara") or {"rayosx": "rayosx", "estudio": "giro", "disparo": "disparo"}.get(TIPO, "avance")
MUESTRAS = int(F.get("muestras", 48 if MODO == "video" else 96))
print("FICHA", json.dumps(F, ensure_ascii=False))

sc = comun.preparar_render(MUESTRAS, FPS)
tq = tanque.Tanque(sc, MOD, GLB)
tq.pintar()

# ---------------------------------------------------------------- el movimiento
V = float(F.get("velocidad", 2.5 if TIPO == "marcha" else 0.0))
from comun import suave
LLEGA = F.get("llega")             # [t0, t1]: el tanque entra en el cuadro y se para en x = 0 (la presentación)
if LLEGA:
    D = float(F.get("distancia", 1.7)) * (tq.hi.x - tq.lo.x); t0_, t1_ = float(LLEGA[0]), float(LLEGA[1])
    def x_de(t):   # avanza a velocidad constante y frena al final (el último tercio), para quedarse quieto en 0
        u = max(0.0, min(1.0, (t - t0_) / max(1e-3, t1_ - t0_)))
        a, k = 0.6, 1 / 0.8          # velocidad fija hasta el 60 %, luego frena en línea recta hasta pararse
        p_ = u * k if u < a else k * (a + (u - a) - (u - a) ** 2 / (2 * (1 - a)))
        return -D + D * p_
    X0 = 0.0
else:
    X0 = -V * DUR * 0.45
    x_de = lambda t: X0 + V * max(0.0, min(t, DUR + 1))
camaras.tq_x0[0] = X0
MUNDO = F.get("mundo") or MOD.get("mundo") or "bosque"
FLOTA = float(F.get("flota", MOD.get("flota", 1.25 if MUNDO == "agua" else 0)))
ret = cab = temb = None
if TIPO == "disparo" or F.get("disparo") is not None:
    TD = float(F.get("disparo", DUR * 0.4)); ret, cab, temb = efectos.curvas(TD, float(F.get("fuerza", 1.0)))
tor = (lambda t: tramo(t, F["torreta"])) if F.get("torreta") else None
can = (lambda t: tramo(t, F["canon"])) if F.get("canon") else None
tq.animar(NF, FPS, x_de, torreta=tor, canon=can, retroceso=ret, cabeceo=cab)
if FLOTA:   # en el agua: hundido hasta la línea de flotación, subiendo y bajando con las olas
    for f in range(1, NF + 1):
        t = (f - 1) / FPS
        tq.raiz.delta_location = (0, 0, -FLOTA + 0.12 * math.sin(t * 1.7) + 0.05 * math.sin(t * 3.1 + 1))
        tq.raiz.keyframe_insert('delta_location', frame=f)
        tq.raiz.delta_rotation_euler = (0.02 * math.sin(t * 1.3), 0.015 * math.sin(t * 1.9 + 0.5), 0)
        tq.raiz.keyframe_insert('delta_rotation_euler', frame=f)

# ---------------------------------------------------------------- el mundo
anclas = tq.anclas()
if TIPO in ("rayosx", "estudio"):
    import rayosx
    rayosx.estudio(sc, tq.raiz)
    if TIPO == "rayosx":
        r = F.get("rayos") or [0.5, min(DUR * 0.6, 2.4)]
        rayosx.barrido(tq, NF, FPS, r[0], r[1])
        trip = rayosx.interior(tq, F.get("tripulacion") or ["conductor", "radio", "artillero", "jefe", "cargador"], MOD.get("calibre_mm"))
        for rol, s in trip.items():
            anclas[rol] = (lambda s=s: s.matrix_world @ Vector((0, 0, 1.4)))
    comun.color_final(sc, neblina=False)
else:
    import mundos
    MUNDO = mundos.construir(sc, MUNDO, NF, FPS)
    print("MUNDO", MUNDO)
    movido = abs(x_de(DUR) - x_de(0)) > 0.1
    if MUNDO == "agua":
        if movido: efectos.estela(tq, x_de, FPS, NF, FLOTA)
    elif F.get("polvo", movido): efectos.polvo_marcha(tq, x_de, FPS, NF, color=mundos.POLVO[MUNDO])
    if F.get("escape", True): efectos.humo_escape(tq, FPS, NF, x_de)
    comun.color_final(sc)
if ret: efectos.disparo(tq, TD, FPS, float(F.get("fuerza", 1.0)))
# el gancho: «silueta»: segundo en que se ve el tanque (true: no se ve en todo el plano)
if F.get("silueta") is not None and F.get("silueta") is not False:
    rev = None if F["silueta"] is True else float(F["silueta"])
    todos = list(tq.mallas) + [ob for b in tq.bucles for ob in b['objs']]
    print("SILUETA", efectos.silueta(todos, rev, FPS), "materiales, se ve en", rev)
# los soldaditos de la casa junto al tanque: [{"pose": "senala", "x": 0.3, "y": -0.9, "giro": 120}]
# x, y: en largos del tanque desde su centro al empezar (y < 0: el lado de la cámara); giro en grados (0: mira a +X)
if F.get("soldados"):
    import personaje
    Lt = tq.hi.x - tq.lo.x; mats = personaje.plastico()
    for i, s_ in enumerate(F["soldados"]):
        so = personaje.soldadito(f"soldado{i}", pose=s_.get("pose", "senala"), mats=mats, alto=float(s_.get("alto", 1.75)),
                                 loc=(X0 + s_.get("x", 0.3) * Lt, s_.get("y", -0.9) * Lt, 0), giro=math.radians(s_.get("giro", 110)))
        anclas[f"soldado{i}"] = (lambda so=so: so.matrix_world @ Vector((0.32, -0.46, 1.72)))

# ---------------------------------------------------------------- la cámara
paso('camara')
lente, fn = camaras.presets(tq)[CAM]
co, mira = comun.camara(sc, F.get("lente", lente), F.get("fstop", 5.6 if TIPO in ("marcha", "disparo") else 0))
for f in range(1, NF + 1):
    t = (f - 1) / FPS; p, m = fn(t, t / DUR, x_de(t))
    if temb: p = p + temb(t); m = m + temb(t) * 0.5
    co.location = p; co.keyframe_insert('location', frame=f); mira.location = m; mira.keyframe_insert('location', frame=f)

# ---------------------------------------------------------------- anclas y render
os.makedirs(SAL, exist_ok=True)
comun.exportar_anclas(sc, NF, FPS, anclas, f"{SAL}/{NOMBRE}.json")
FF = F.get("foto")                     # el segundo del fotograma de --fotos (si no, el del 60 %; en un disparo, el fogonazo)
if FF is None and ret: FF = TD + 0.04
comun.renderizar(sc, NF, MODO, SAL, NOMBRE, f_foto=(min(NF, int(FF * FPS) + 1) if FF is not None else None))
print("HECHO", NOMBRE, flush=True)
