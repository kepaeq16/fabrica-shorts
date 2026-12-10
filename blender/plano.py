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
import bpy, bmesh
from mathutils import Vector, Matrix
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
PREVIA = bool(F.get("previa"))          # la prueba barata: media resolución y pocas muestras (clips.py --previa)
if PREVIA: MUESTRAS = min(MUESTRAS, 20)
print("FICHA", json.dumps(F, ensure_ascii=False))

sc = comun.preparar_render(MUESTRAS, FPS)
if PREVIA: sc.render.resolution_percentage = 50; sc.cycles.adaptive_threshold = 0.05
tq = tanque.Tanque(sc, MOD, GLB)
tq.pintar()

# ---------------------------------------------------------------- el movimiento
V = float(F.get("velocidad", 2.5 if TIPO == "marcha" else 0.0))
from comun import suave
LLEGA = F.get("llega")             # [entra, para]: el tanque entra en el cuadro en «entra» y se para en x = 0 en «para»
if LLEGA:
    Lt_ = tq.hi.x - tq.lo.x
    # el borde izquierdo del cuadro de la presentación, en el camino (con un margen): el morro aparece justo ahí en «entra»
    XB = -float(F.get("borde", 0.95)) * Lt_; t0_, t1_ = float(LLEGA[0]), float(LLEGA[1])
    a_, k_ = 0.55, 1 / (0.55 + 0.45 / 2)            # velocidad fija el 55 % del tramo, luego frena en línea recta
    v_ = -XB * k_ / max(1e-3, t1_ - t0_)            # la velocidad de crucero (m/s)
    def x_de(t):
        if t <= t0_: return XB - v_ * (t0_ - t)     # aún fuera del cuadro, ya rodando
        u = min(1.0, (t - t0_) / max(1e-3, t1_ - t0_))
        p_ = u * k_ if u < a_ else k_ * (a_ + (u - a_) - (u - a_) ** 2 / (2 * (1 - a_)))
        return XB - XB * p_
    X0 = 0.0
else:
    X0 = -V * DUR * 0.45
    x_de = lambda t: X0 + V * max(0.0, min(t, DUR + 1))
camaras.tq_x0[0] = X0
MUNDO = F.get("mundo") or MOD.get("mundo") or "bosque"
FLOTA = float(F.get("flota", MOD.get("flota", 1.25 if MUNDO == "agua" else 0)))
if F.get("sumergido"):   # cruzando el río por el fondo: solo asoma el esnórquel (el Maus; ficha «sumergido»: true)
    MUNDO = "agua"; FLOTA = (tq.hi.z - tq.lo.z) + 0.5
    alto_t = tq.th.z - tq.tl.z; largo_s = FLOTA - alto_t + 1.6
    me = bpy.data.meshes.new("esnorquel"); bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=20, radius1=0.32, radius2=0.32, depth=largo_s,
                          matrix=Matrix.Translation(Vector((0, 0, alto_t + largo_s / 2))))
    bmesh.ops.create_cone(bm, cap_ends=True, segments=20, radius1=0.42, radius2=0.42, depth=0.25,
                          matrix=Matrix.Translation(Vector((0, 0, alto_t + largo_s))))
    bm.to_mesh(me); bm.free(); [setattr(p, "use_smooth", True) for p in me.polygons]
    me.materials.append(comun.mat_simple("esnorquel", '#6b6a4e', 0.5, 0.45))
    esn = bpy.data.objects.new("esnorquel", me); sc.collection.objects.link(esn); esn.parent = tq.piv_t
    ANCLA_ESN = lambda: esn.matrix_world @ Vector((0, 0, alto_t + largo_s + 0.2))
ret = cab = temb = None
if TIPO == "disparo" or F.get("disparo") is not None:
    TD = float(F.get("disparo", DUR * 0.4)); ret, cab, temb = efectos.curvas(TD, float(F.get("fuerza", 1.0)))
tor = (lambda t: tramo(t, F["torreta"])) if F.get("torreta") else None
can = (lambda t: tramo(t, F["canon"])) if F.get("canon") else None
tq.animar(NF, FPS, x_de, torreta=tor, canon=can, retroceso=ret, cabeceo=cab)
EXTRA = []                         # objetos de las acciones que también van en silueta
if F.get("grua"):                  # la grúa levanta la torreta: {"sube": [t0, t1], "baja": [t2, t3], "alto": 2.4}
    import acciones
    EXTRA += acciones.grua(tq, sc, FPS, NF, F["grua"])
if F.get("muro"):                  # un muro de ladrillo cruzando la calle, que el tanque atraviesa
    import acciones
    acciones.muro(tq, sc, FPS, NF, F["muro"], X0, x_de)
if FLOTA:   # en el agua: hundido hasta la línea de flotación, subiendo y bajando con las olas
    for f in range(1, NF + 1):
        t = (f - 1) / FPS
        tq.raiz.delta_location = (0, 0, -FLOTA + 0.12 * math.sin(t * 1.7) + 0.05 * math.sin(t * 3.1 + 1))
        tq.raiz.keyframe_insert('delta_location', frame=f)
        tq.raiz.delta_rotation_euler = (0.02 * math.sin(t * 1.3), 0.015 * math.sin(t * 1.9 + 0.5), 0)
        tq.raiz.keyframe_insert('delta_rotation_euler', frame=f)

# ---------------------------------------------------------------- el mundo
anclas = tq.anclas()
if F.get("sumergido"): anclas["esnorquel"] = ANCLA_ESN
if TIPO in ("rayosx", "estudio"):
    import rayosx
    rayosx.estudio(sc, tq.raiz)
    if TIPO == "rayosx":
        r = F.get("rayos") or [0.5, min(DUR * 0.6, 2.4)]
        rayosx.barrido(tq, NF, FPS, r[0], r[1])
        trip = rayosx.interior(tq, F.get("tripulacion") or ["conductor", "radio", "artillero", "jefe", "cargador"], MOD.get("calibre_mm"))
        for rol, s in trip.items():
            anclas[rol] = (lambda s=s: s.matrix_world @ Vector((0, 0, s.get("alto_ancla", 1.4))))
    comun.color_final(sc, neblina=False)
else:
    import mundos
    if F.get("sumergido"): mundos.RIO = FLOTA
    MUNDO = mundos.construir(sc, MUNDO, NF, FPS)
    print("MUNDO", MUNDO)
    if F.get("props"):    # una canasta, un fortín...: [{"tipo": "aro", "x": -0.2, "y": -0.5}]
        import acciones
        acciones.props(tq, sc, F["props"], X0, MUNDO)
    if F.get("niebla"):   # «niebla»: [densidad, t0, t1, densidad_final] (se disipa entre t0 y t1) o solo [densidad]
        import ruinas
        nb = F["niebla"] if isinstance(F["niebla"], list) else [float(F["niebla"])]
        ruinas.niebla(sc, X0, float(nb[0]), nb[1:4] if len(nb) >= 4 else None, FPS)
    movido = abs(x_de(DUR) - x_de(0)) > 0.1
    if MUNDO == "agua":
        if movido and not F.get("sumergido"): efectos.estela(tq, x_de, FPS, NF, FLOTA)
    elif F.get("polvo", movido): efectos.polvo_marcha(tq, x_de, FPS, NF, color=mundos.POLVO[MUNDO])
    if F.get("escape", not F.get("sumergido")): efectos.humo_escape(tq, FPS, NF, x_de)   # bajo el agua, ni humo ni estela
    comun.color_final(sc)
if ret: efectos.disparo(tq, TD, FPS, float(F.get("fuerza", 1.0)))
# el gancho: «silueta»: segundo en que se ve el tanque (true: no se ve en todo el plano)
if F.get("silueta") is not None and F.get("silueta") is not False:
    rev = None if F["silueta"] is True else float(F["silueta"])
    todos = list(tq.mallas) + [ob for b in tq.bucles for ob in b['objs']] + [o for o in EXTRA if o.type in ('MESH', 'CURVE')]
    print("SILUETA", efectos.silueta(todos, rev, FPS), "materiales, se ve en", rev)
# los soldaditos de la casa junto al tanque: [{"pose": "senala", "x": 0.3, "y": -0.9, "giro": 120}]
# x, y: en largos del tanque desde su centro al empezar (y < 0: el lado de la cámara); giro en grados (0: mira a +X)
if F.get("soldados"):
    # los soldaditos de la casa, la cara del canal. Cada uno: {"pose": "firmes", "x": 0.3, "y": -0.6, "giro": -90,
    # "alto": 1.8, "acciones": [{"t": 0.2, "hace": "saluda"}, {"t": 2, "hace": "mira", "a": "tanque"},
    # {"t": 3, "hace": "camina", "a": [0.5, -0.6], "dur": 1}, {"t": 4.2, "hace": "senala"}]}
    # x, y (también en «camina» y «mira») en largos del tanque desde donde se para; «a»: "camara", "tanque" o [x, y]
    import personaje
    Lt = tq.hi.x - tq.lo.x; mats = personaje.plastico(); fcam = camaras.presets(tq)[CAM][1]
    for i, s_ in enumerate(F["soldados"]):
        acc = s_.get("acciones") or ([{"t": 0.0, "hace": s_.get("pose", "senala")}] if s_.get("pose", "senala") != "firmes" else [])
        sentado = s_.get("pose") in ("sentado", "volante", "cargando")
        so = personaje.soldadito(f"soldado{i}", pose="firmes" if not sentado else s_["pose"], mats=mats,
                                 alto=float(s_.get("alto", 1.8)), loc=(X0 + s_.get("x", 0.3) * Lt, s_.get("y", -0.6) * Lt, 0),
                                 giro=math.radians(s_.get("giro", -90)), animable=not sentado)
        if not sentado:
            for a in acc:   # puntos en largos del tanque → metros; "tanque": el tanque en ese momento
                if isinstance(a.get("a"), list): a["a"] = [X0 + a["a"][0] * Lt, a["a"][1] * Lt]
                elif a.get("a") == "tanque": a["a"] = [x_de(float(a.get("t", 0))), 0.0]
            personaje.actuar(so, acc, FPS, NF, mira_a=lambda f: tuple(fcam((f - 1) / FPS, (f - 1) / FPS / DUR, x_de((f - 1) / FPS))[0][:2]))
            anclas[f"soldado{i}"] = (lambda so=so: personaje.mano(so, -1))
        else:
            anclas[f"soldado{i}"] = (lambda so=so: so.matrix_world @ Vector((0.3, 0, 1.4)))
        anclas[f"soldado{i}_cabeza"] = (lambda so=so: so.matrix_world @ Vector((0, 0, 2.0)))

# ---------------------------------------------------------------- la cámara
paso('camara')
lente, fn = camaras.presets(tq)[CAM] if CAM in camaras.NOMBRES else camaras.presets(tq)["avance"]
if F.get("cam"):
    # una cámara a medida: {"de": [x, y, z], "a": [x, y, z], "mira": [x, y, z], "mira_a": [x, y, z], "lente": 28,
    # "sigue": false}, en largos del tanque desde donde está al empezar (con «sigue», desde donde está en cada momento)
    Lc = tq.hi.x - tq.lo.x; CF = F["cam"]; V3 = lambda v: Vector((v[0] * Lc, v[1] * Lc, v[2] * Lc))
    c0, c1 = V3(CF["de"]), V3(CF.get("a", CF["de"])); m0 = V3(CF.get("mira", [0, 0, 0.12])); m1 = V3(CF.get("mira_a", CF.get("mira", [0, 0, 0.12])))
    lente = CF.get("lente", 30)
    def fn(t, u, x, c0=c0, c1=c1, m0=m0, m1=m1):
        k = comun.suave(u) if CF.get("suave", True) else u; base = Vector((x if CF.get("sigue") else X0, 0, 0))
        return base + c0.lerp(c1, k), base + m0.lerp(m1, k)
co, mira = comun.camara(sc, F.get("lente", lente), F.get("fstop", 5.6 if TIPO in ("marcha", "disparo") else 0))
for f in range(1, NF + 1):
    t = (f - 1) / FPS; p, m = fn(t, t / DUR, x_de(t))
    if temb: p = p + temb(t); m = m + temb(t) * 0.5
    co.location = p; co.keyframe_insert('location', frame=f); mira.location = m; mira.keyframe_insert('location', frame=f)

# lo suelto del mundo que la cámara atravesaría (cascotes, piedras, matas): fuera, si está a menos de 1,6 m de su camino
if TIPO not in ("rayosx", "estudio"):
    camino = [co.matrix_world.translation.copy() for _ in [0]]
    for f in range(1, NF + 1, 3):
        sc.frame_set(f); camino.append(co.matrix_world.translation.copy())
    sc.frame_set(1); quitados = 0
    for o in [o for o in sc.objects if (o.instance_type == 'COLLECTION' or o.name.startswith(('monton', 'murete'))) and o.parent is None]:
        rad = (o.scale.x + 1.0) if o.name.startswith('monton') else (6.0 if o.name.startswith('murete') else 1.6 + 0.5 * o.scale.x)
        if any((o.location - c).length < rad for c in camino):
            bpy.data.objects.remove(o); quitados += 1
    if quitados: print("DESPEJO", quitados, "objetos del camino de la cámara")

# los soldaditos, con su propia luz suave desde la cámara (son la cara del canal: siempre bien iluminados)
if F.get("soldados") and F.get("luz_soldados", True):
    sc.frame_set(1); bpy.context.view_layer.update()
    for i in range(len(F["soldados"])):
        so = bpy.data.objects.get(f"soldado{i}")
        if not so: continue
        cpos = co.matrix_world.translation; sp = so.matrix_world.translation + Vector((0, 0, 1.2 * so.scale.z))
        d = (sp - cpos).length; v = (cpos - sp).normalized(); lado = Vector((v.y, -v.x, 0)).normalized()
        pos = sp + v * min(4.0, d * 0.6) + lado * 2.0 + Vector((0, 0, 1.8))   # de lado y por arriba: que tenga volumen
        l = bpy.data.lights.new(f"luz_soldado{i}", 'AREA'); l.size = 2.5; l.energy = 70 * (pos - sp).length ** 2 / 4
        l.color = (1.0, 0.97, 0.92); l.cycles.cast_shadow = False
        lo = bpy.data.objects.new(f"luz_soldado{i}", l); sc.collection.objects.link(lo); lo.location = pos
        tt = lo.constraints.new('TRACK_TO'); tt.target = so; tt.track_axis = 'TRACK_NEGATIVE_Z'; tt.up_axis = 'UP_Y'
        try:   # que solo ilumine a ese soldadito (enlace de luz de Cycles), no al tanque ni al suelo
            lo.light_linking.receiver_collection = bpy.data.collections.new(f"solo_soldado{i}")
            for ob in [o for o in bpy.data.objects if o.name.startswith(f"soldado{i}_")]:
                lo.light_linking.receiver_collection.objects.link(ob)
        except Exception as e: print("sin enlace de luz:", e)

# ---------------------------------------------------------------- anclas y render
os.makedirs(SAL, exist_ok=True)
comun.exportar_anclas(sc, NF, FPS, anclas, f"{SAL}/{NOMBRE}.json")
FF = F.get("foto")                     # el segundo del fotograma de --fotos (si no, el del 60 %; en un disparo, el fogonazo)
if FF is None and ret: FF = TD + 0.04
comun.renderizar(sc, NF, MODO, SAL, NOMBRE, f_foto=(min(NF, int(FF * FPS) + 1) if FF is not None else None))
print("HECHO", NOMBRE, flush=True)
