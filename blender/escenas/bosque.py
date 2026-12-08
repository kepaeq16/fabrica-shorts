# Plano de prueba en Blender: el Maus avanza por un campo de pruebas, las cadenas ruedan, las ruedas giran y la torreta
# se vuelve hacia la cámara. blender -b -P escena2.py -- <fotos|video> <salida>
import bpy, bmesh, math, os, sys, random, time
sys.stdout.reconfigure(line_buffering=True)
_T0 = time.time()
def paso(t): print(f'PASO {time.time()-_T0:6.1f}s {t}', flush=True)
from mathutils import Vector, Matrix

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
MODO = args[0] if args else "fotos"
SAL = args[1] if len(args) > 1 else "/trabajo/salida"
GLB, HDR = "/trabajo/modelo.glb", "/trabajo/cielo.hdr"
FPS, T = 30, 5.0
PLANO = os.environ.get('PLANO', 'avance')      # avance | oruga
NF = int(T * FPS)
V = 2.6                      # m/s
random.seed(11)

def lin(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c) + (1.0,)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'
prefs = bpy.context.preferences.addons['cycles'].preferences
for tipo in ('OPTIX', 'CUDA'):
    try:
        prefs.compute_device_type = tipo; prefs.get_devices()
        if any(d.type == tipo for d in prefs.devices): break
    except Exception: pass
for d in prefs.devices: d.use = d.type != 'CPU'
sc.cycles.device = 'GPU'
print("DISPOSITIVOS", prefs.compute_device_type, [(d.name, d.type, d.use) for d in prefs.devices])
sc.cycles.samples = 96 if MODO == "video" else 128
sc.cycles.use_denoising = True
sc.cycles.denoiser = 'OPTIX' if prefs.compute_device_type == 'OPTIX' else 'OPENIMAGEDENOISE'
sc.cycles.max_bounces = 6
sc.cycles.volume_step_rate = 4.0
sc.render.use_persistent_data = True
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
sc.render.fps = FPS
sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 0.35
sc.view_settings.view_transform = 'AgX'
sc.view_settings.look = 'AgX - Medium High Contrast'
sc.render.image_settings.file_format = 'PNG'

# ---------------------------------------------------------------- el tanque, en metros, morro a +X, apoyado en z=0
paso('importar')
bpy.ops.import_scene.gltf(filepath=GLB)
mallas = [o for o in sc.objects if o.type == 'MESH']
for o in mallas:
    if o.data.users > 1: o.data = o.data.copy()
    mw = o.matrix_world.copy(); o.parent = None; o.data.transform(mw); o.matrix_world = Matrix.Identity(4)
for o in list(sc.objects):
    if o.type != 'MESH': bpy.data.objects.remove(o, do_unlink=True)
R = Matrix.Rotation(math.radians(90), 4, 'Z')          # el morro (−Y tras importar) a +X
for o in mallas: o.data.transform(R)
def caja(objs):
    lo = Vector((1e9,) * 3); hi = Vector((-1e9,) * 3)
    for o in objs:
        for v in o.data.vertices:
            for i in range(3): lo[i] = min(lo[i], v.co[i]); hi[i] = max(hi[i], v.co[i])
    return lo, hi
lo, hi = caja(mallas)
for o in mallas: o.data.transform(Matrix.Translation(Vector((-(lo.x + hi.x) / 2, -(lo.y + hi.y) / 2, -lo.z))))
lo, hi = caja(mallas)
def que(o):
    n = o.name
    return ('torreta' if 'Turret' in n else 'canon' if 'Gun' in n else 'casco' if 'Hull' in n else
            'cadena' if 'Material.004' in n else 'ruedas' if 'Material.001' in n else 'tren')
partes = {o: que(o) for o in mallas}
print("TANQUE", tuple(round(x, 2) for x in lo), tuple(round(x, 2) for x in hi), sorted(set(partes.values())))

paso('raiz')
raiz = bpy.data.objects.new("maus", None); sc.collection.objects.link(raiz)
tor = [o for o in mallas if partes[o] == 'torreta'][0]
can = [o for o in mallas if partes[o] == 'canon'][0]
tl, th = caja([tor]); cl, ch = caja([can])
piv_t = bpy.data.objects.new("piv_torreta", None); sc.collection.objects.link(piv_t)
piv_t.location = ((tl.x + th.x) / 2, 0, tl.z); piv_t.parent = raiz
piv_c = bpy.data.objects.new("piv_canon", None); sc.collection.objects.link(piv_c)
piv_c.location = (cl.x + 0.35, 0, (cl.z + ch.z) / 2)
for o in mallas:
    o.parent = raiz
    for p in o.data.polygons: p.use_smooth = True
def cuelga(hijo, padre):
    mw = hijo.matrix_world.copy(); hijo.parent = padre; hijo.matrix_parent_inverse = padre.matrix_world.inverted(); hijo.matrix_world = mw
bpy.context.view_layer.update()
cuelga(piv_c, piv_t); cuelga(tor, piv_t); cuelga(can, piv_c)
bpy.context.view_layer.update()

paso('ruedas')
# las ruedas, sueltas, para que giren cada una sobre su eje
ruedas = []
for o in [o for o in mallas if partes[o] == 'ruedas']:
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.separate(type='LOOSE')
    bpy.ops.object.mode_set(mode='OBJECT')
    for p in bpy.context.selected_objects:
        l, h = caja([p]); d = h - l
        if d.z > 0.45 and abs(d.x - d.z) < 0.12 * max(d.x, d.z) and d.y < 0.6 * d.x:
            ruedas.append((p, (l + h) / 2, d.z / 2))
print("RUEDAS", len(ruedas))
for p, c, r in ruedas:
    piv = bpy.data.objects.new("piv_rueda", None); sc.collection.objects.link(piv); piv.location = c; piv.parent = raiz
    bpy.context.view_layer.update(); cuelga(p, piv); p["radio"] = r; p["piv"] = piv.name
bpy.context.view_layer.update()

paso('materiales')
# ---------------------------------------------------------------- materiales: la textura del juego + camuflaje, desgaste y barro
def nuevo(nombre):
    m = bpy.data.materials.new(nombre); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); return m, nt.nodes, nt.links
def textura_de(o):
    for s in o.material_slots:
        if s.material and s.material.use_nodes:
            for n in s.material.node_tree.nodes:
                if n.type == 'TEX_IMAGE' and n.image: return n.image
    return None
pista_v = {}
def material(o, tipo):
    img = textura_de(o)
    m, N, L = nuevo(f"m_{tipo}_{o.name[-6:]}")
    out = N.new('ShaderNodeOutputMaterial'); bs = N.new('ShaderNodeBsdfPrincipled')
    tc = N.new('ShaderNodeTexCoord'); tc.object = piv_t if tipo == 'torreta' else piv_c if tipo == 'canon' else raiz
    uv = N.new('ShaderNodeUVMap')
    ti = N.new('ShaderNodeTexImage'); ti.image = img; ti.interpolation = 'Cubic'
    if tipo == 'cadena':
        mp = N.new('ShaderNodeMapping'); mp.name = 'rueda_uv'
        L.new(uv.outputs['UV'], mp.inputs['Vector']); L.new(mp.outputs['Vector'], ti.inputs['Vector'])
    else:
        L.new(uv.outputs['UV'], ti.inputs['Vector'])
    lum = N.new('ShaderNodeRGBToBW'); L.new(ti.outputs['Color'], lum.inputs['Color'])
    det = N.new('ShaderNodeMath'); det.operation = 'MULTIPLY_ADD'; det.inputs[1].default_value = 0.9; det.inputs[2].default_value = 0.6
    L.new(lum.outputs['Val'], det.inputs[0])
    if tipo in ('casco', 'torreta', 'canon', 'tren'):
        def onda(escala, dist, sem, rot, umbral=0.5):
            mp = N.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = rot; mp.inputs['Location'].default_value = (sem, sem * 0.6, 0)
            L.new(tc.outputs['Object'], mp.inputs['Vector'])
            w = N.new('ShaderNodeTexWave'); w.wave_type = 'BANDS'; w.bands_direction = 'DIAGONAL'
            w.inputs['Scale'].default_value = escala; w.inputs['Distortion'].default_value = dist
            w.inputs['Detail'].default_value = 4; w.inputs['Detail Scale'].default_value = 2.2; w.inputs['Detail Roughness'].default_value = 0.6
            L.new(mp.outputs['Vector'], w.inputs['Vector'])
            r = N.new('ShaderNodeValToRGB'); r.color_ramp.interpolation = 'B_SPLINE'
            e = r.color_ramp.elements; e[0].position = umbral; e[0].color = (0, 0, 0, 1); e[1].position = umbral + 0.04; e[1].color = (1, 1, 1, 1)
            L.new(w.outputs['Fac'], r.inputs['Fac']); return r.outputs['Color']
        c1 = N.new('ShaderNodeMixRGB'); c1.inputs['Color1'].default_value = lin('#ae9a6a'); c1.inputs['Color2'].default_value = lin('#4c5634')
        L.new(onda(0.3, 3.2, 3.1, (0.2, 0.1, 0.5), 0.55), c1.inputs['Fac'])
        base = N.new('ShaderNodeMixRGB'); base.inputs['Color2'].default_value = lin('#68432f')
        L.new(c1.outputs['Color'], base.inputs['Color1']); L.new(onda(0.26, 3.6, 11.7, (0.1, 0.3, -0.6), 0.68), base.inputs['Fac'])
        col = base.outputs['Color']
    elif tipo == 'cadena':
        esl = N.new('ShaderNodeTexWave'); esl.wave_type = 'BANDS'; esl.bands_direction = 'Y'; esl.wave_profile = 'SAW'
        esl.inputs['Scale'].default_value = 1.9; esl.inputs['Distortion'].default_value = 0
        L.new(mp.outputs['Vector'], esl.inputs['Vector'])
        er = N.new('ShaderNodeValToRGB'); e = er.color_ramp.elements; e[0].position = 0.12; e[0].color = lin('#2a2724'); e[1].position = 0.2; e[1].color = lin('#6e675d')
        er.color_ramp.elements.new(0.8).color = lin('#5b554c'); er.color_ramp.elements.new(0.88).color = lin('#24211f')
        L.new(esl.outputs['Fac'], er.inputs['Fac']); col = er.outputs['Color']
        eb = N.new('ShaderNodeBump'); eb.inputs['Strength'].default_value = 0.8; eb.inputs['Distance'].default_value = 0.03
        L.new(er.outputs['Alpha'] if False else esl.outputs['Fac'], eb.inputs['Height'])
    else:
        rgb = N.new('ShaderNodeRGB'); rgb.outputs[0].default_value = lin('#8f845f'); col = rgb.outputs[0]
    pinta = N.new('ShaderNodeMixRGB'); pinta.blend_type = 'MULTIPLY'; pinta.inputs['Fac'].default_value = 1
    L.new(col, pinta.inputs['Color1']); L.new(det.outputs[0], pinta.inputs['Color2'])
    # suciedad en rincones
    ao = N.new('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value = 0.4; ao.samples = 8
    aor = N.new('ShaderNodeMapRange'); aor.inputs['From Min'].default_value = 0.25; aor.inputs['From Max'].default_value = 0.95
    aor.inputs['To Min'].default_value = 0.35; aor.inputs['To Max'].default_value = 0
    L.new(ao.outputs['AO'], aor.inputs['Value'])
    su = N.new('ShaderNodeMixRGB'); su.inputs['Color2'].default_value = lin('#3b3125')
    L.new(pinta.outputs['Color'], su.inputs['Color1']); L.new(aor.outputs['Result'], su.inputs['Fac'])
    # barro abajo
    sep = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], sep.inputs['Vector'])
    rn = N.new('ShaderNodeTexNoise'); rn.inputs['Scale'].default_value = 2.8; rn.inputs['Detail'].default_value = 7
    L.new(tc.outputs['Object'], rn.inputs['Vector'])
    zz = N.new('ShaderNodeMath'); zz.operation = 'MULTIPLY_ADD'; zz.inputs[1].default_value = 0.7
    L.new(rn.outputs['Fac'], zz.inputs[0]); L.new(sep.outputs['Z'], zz.inputs[2])
    bm = N.new('ShaderNodeMapRange'); bm.inputs['From Min'].default_value = 1.5; bm.inputs['From Max'].default_value = 0.95
    bm.inputs['To Max'].default_value = 0.85
    L.new(zz.outputs[0], bm.inputs['Value'])
    ba = N.new('ShaderNodeMixRGB'); ba.inputs['Color2'].default_value = lin('#5d4a33')
    L.new(su.outputs['Color'], ba.inputs['Color1']); L.new(bm.outputs['Result'], ba.inputs['Fac'])
    # desgaste: el acero asoma en las aristas
    geo = N.new('ShaderNodeNewGeometry')
    pr = N.new('ShaderNodeMapRange'); pr.inputs['From Min'].default_value = 0.52; pr.inputs['From Max'].default_value = 0.58
    L.new(geo.outputs['Pointiness'], pr.inputs['Value'])
    gn = N.new('ShaderNodeTexNoise'); gn.inputs['Scale'].default_value = 16; gn.inputs['Detail'].default_value = 8
    L.new(tc.outputs['Object'], gn.inputs['Vector'])
    gm = N.new('ShaderNodeMath'); gm.operation = 'MULTIPLY'; L.new(pr.outputs['Result'], gm.inputs[0]); L.new(gn.outputs['Fac'], gm.inputs[1])
    gr = N.new('ShaderNodeMath'); gr.operation = 'GREATER_THAN'; gr.inputs[1].default_value = 0.4
    L.new(gm.outputs[0], gr.inputs[0])
    ca = N.new('ShaderNodeMixRGB'); ca.inputs['Color2'].default_value = lin('#625c55')
    L.new(ba.outputs['Color'], ca.inputs['Color1']); L.new(gr.outputs[0], ca.inputs['Fac'])
    colf = ca.outputs['Color']
    if tipo in ('casco', 'tren'):
        def mm(op, a, b=None):
            n = N.new('ShaderNodeMath'); n.operation = op
            for i, v in enumerate((a, b)):
                if v is None: continue
                if isinstance(v, (int, float)): n.inputs[i].default_value = v
                else: L.new(v, n.inputs[i])
            return n.outputs[0]
        ax = mm('ABSOLUTE', mm('SUBTRACT', sep.outputs['X'], -0.9)); az = mm('ABSOLUTE', mm('SUBTRACT', sep.outputs['Z'], 1.45))
        def cruz(a, l):
            return mm('MAXIMUM', mm('MULTIPLY', mm('LESS_THAN', ax, a), mm('LESS_THAN', az, l)), mm('MULTIPLY', mm('LESS_THAN', az, a), mm('LESS_THAN', ax, l)))
        g2 = N.new('ShaderNodeNewGeometry'); sn = N.new('ShaderNodeSeparateXYZ'); L.new(g2.outputs['Normal'], sn.inputs['Vector'])
        lado = mm('GREATER_THAN', mm('ABSOLUTE', sn.outputs['Y']), 0.75)
        k1 = N.new('ShaderNodeMixRGB'); k1.inputs['Color2'].default_value = lin('#d9d4c4')
        L.new(mm('MULTIPLY', cruz(0.13, 0.38), lado), k1.inputs['Fac']); L.new(colf, k1.inputs['Color1'])
        k2 = N.new('ShaderNodeMixRGB'); k2.inputs['Color2'].default_value = lin('#1c1b19')
        L.new(mm('MULTIPLY', cruz(0.085, 0.335), lado), k2.inputs['Fac']); L.new(k1.outputs['Color'], k2.inputs['Color1'])
        colf = k2.outputs['Color']
    L.new(colf, bs.inputs['Base Color'])
    me = N.new('ShaderNodeMath'); me.operation = 'MULTIPLY'; me.inputs[1].default_value = 0.85 if tipo != 'cadena' else 1
    L.new(gr.outputs[0], me.inputs[0]); L.new(me.outputs[0], bs.inputs['Metallic'])
    ru = N.new('ShaderNodeMapRange'); ru.inputs['To Min'].default_value = 0.5; ru.inputs['To Max'].default_value = 0.82
    L.new(rn.outputs['Fac'], ru.inputs['Value']); L.new(ru.outputs['Result'], bs.inputs['Roughness'])
    bu = N.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = 0.25; bu.inputs['Distance'].default_value = 0.02
    L.new(lum.outputs['Val'], bu.inputs['Height'])
    if tipo == 'cadena': L.new(eb.outputs['Normal'], bu.inputs['Normal'])
    L.new(bu.outputs['Normal'], bs.inputs['Normal'])
    L.new(bs.outputs[0], out.inputs['Surface'])
    o.data.materials.clear(); o.data.materials.append(m)
    return m
for o in [o for o in sc.objects if o.type == 'MESH' and o.parent is not None]:
    t = partes.get(o) or ('ruedas' if o.parent and o.parent.name.startswith('piv_rueda') else 'ruedas')
    material(o, t)

# la cadena: cuánto se mueve su textura (V) por metro, medido en el tramo de abajo
cadenas = [o for o in mallas if partes[o] == 'cadena']
k_cad = []
for o in cadenas:
    uvl = o.data.uv_layers.active.data
    xs, vs = [], []
    for poly in o.data.polygons:
        for li in poly.loop_indices:
            v = o.data.vertices[o.data.loops[li].vertex_index].co
            if v.z < 0.12: xs.append(v.x); vs.append(uvl[li].uv.y)
    if len(xs) > 4:
        mx, mv = sum(xs) / len(xs), sum(vs) / len(vs)
        sxx = sum((x - mx) ** 2 for x in xs) or 1
        k = sum((x - mx) * (v - mv) for x, v in zip(xs, vs)) / sxx
    else: k = 0.1
    k_cad.append(k); print("CADENA", o.name[-12:], "dv/dx", round(k, 4), "n", len(xs))

paso('eslabones')
# ---------------------------------------------------------------- la oruga: eslabones que dan la vuelta
# El bucle de cada lado sale de la caja de la cadena del modelo: tramo de abajo, arco delantero, tramo de arriba y
# arco trasero. Cada eslabón es un objeto (malla compartida) colgado de la raíz que avanza por el bucle; el tramo de
# abajo queda quieto respecto al suelo. La cadena original del modelo se esconde.
ml, Nl, Ll = nuevo("eslabon")
ol = Nl.new('ShaderNodeOutputMaterial'); bl = Nl.new('ShaderNodeBsdfPrincipled')
bl.inputs['Metallic'].default_value = 0.7; bl.inputs['Roughness'].default_value = 0.5
tcl = Nl.new('ShaderNodeTexCoord'); nzl = Nl.new('ShaderNodeTexNoise'); nzl.inputs['Scale'].default_value = 9
Ll.new(tcl.outputs['Object'], nzl.inputs['Vector'])
crl = Nl.new('ShaderNodeValToRGB'); e = crl.color_ramp.elements
e[0].position = 0.42; e[0].color = lin('#6b655c'); e[1].position = 0.62; e[1].color = lin('#3a2e22')
Ll.new(nzl.outputs['Fac'], crl.inputs['Fac']); Ll.new(crl.outputs['Color'], bl.inputs['Base Color'])
Ll.new(bl.outputs[0], ol.inputs['Surface'])
PASO_ESL = 0.2; GROSOR = 0.09
bucles = []
vs_cad = [v.co.copy() for o in cadenas for v in o.data.vertices]
for o in cadenas: o.hide_render = True
for lado in (-1, 1):
    pts = [v for v in vs_cad if v.y * lado > 0]
    if len(pts) < 10: continue
    x0, x1 = min(v.x for v in pts), max(v.x for v in pts); z0, z1 = min(v.z for v in pts), max(v.z for v in pts)
    y0, y1 = min(v.y for v in pts), max(v.y for v in pts)
    r = (z1 - z0 - GROSOR) / 2; zc = (z0 + z1) / 2
    xf, xr = x1 - r - GROSOR / 2, x0 + r + GROSOR / 2
    a = xf - xr; Lb = 2 * a + 2 * math.pi * r
    n = max(8, round(Lb / PASO_ESL)); paso_ = Lb / n
    bm = bmesh.new(); ancho = (y1 - y0) * 0.96
    def caja_(c, t):
        bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Translation(c) @ Matrix.Diagonal(Vector((t[0], t[1], t[2], 1))))
    caja_(Vector((0, 0, 0)), (paso_ * 0.8, ancho, GROSOR * 0.7))                          # la teja
    caja_(Vector((0, 0, -GROSOR * 0.45)), (paso_ * 0.28, ancho * 0.98, GROSOR * 0.35))    # la garra (hacia fuera)
    caja_(Vector((0, 0, GROSOR * 0.5)), (paso_ * 0.45, ancho * 0.16, GROSOR * 0.6))       # el diente guía (hacia dentro)
    me_ = bpy.data.meshes.new(f"eslabon_{lado}"); bm.to_mesh(me_); bm.free(); me_.materials.append(ml)
    objs = []
    for i in range(n):
        ob = bpy.data.objects.new(f"eslabon_{lado}_{i}", me_); sc.collection.objects.link(ob); ob.parent = raiz
        objs.append(ob)
    bucles.append(dict(x0=xr, xf=xf, zc=zc, r=r, a=a, L=Lb, n=n, paso=paso_, y=(y0 + y1) / 2, objs=objs))
    print("ORUGA", lado, "largo", round(Lb, 2), "eslabones", n, "radio", round(r, 2))
def en_bucle(b, s_):
    s_ = s_ % b['L']; a, r = b['a'], b['r']
    if s_ < a: return b['x0'] + s_, b['zc'] - r, 0.0                          # abajo, hacia delante
    s_ -= a
    if s_ < math.pi * r:                                                         # arco delantero, subiendo
        u = s_ / r; return b['xf'] + r * math.sin(u), b['zc'] - r * math.cos(u), -u
    s_ -= math.pi * r
    if s_ < a: return b['xf'] - s_, b['zc'] + r, -math.pi                      # arriba, hacia atrás
    s_ -= a; u = s_ / r                                                          # arco trasero, bajando
    return b['x0'] - r * math.sin(u), b['zc'] + r * math.cos(u), -math.pi - u

paso('mundo')
# ---------------------------------------------------------------- mundo y campo de pruebas
w = bpy.data.worlds.new("cielo"); sc.world = w; w.use_nodes = True
wn, wl = w.node_tree.nodes, w.node_tree.links; wn.clear()
wo = wn.new('ShaderNodeOutputWorld'); bgc = wn.new('ShaderNodeBackground')
if os.path.exists(HDR) and os.path.getsize(HDR) > 100000:
    env = wn.new('ShaderNodeTexEnvironment'); env.image = bpy.data.images.load(HDR)
    mp = wn.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (0, 0, math.radians(150))
    tcw = wn.new('ShaderNodeTexCoord'); wl.new(tcw.outputs['Generated'], mp.inputs['Vector']); wl.new(mp.outputs['Vector'], env.inputs['Vector'])
    wl.new(env.outputs['Color'], bgc.inputs['Color']); bgc.inputs['Strength'].default_value = 1.25; print("CIELO: HDRI")
else:
    sky = wn.new('ShaderNodeTexSky'); sky.sky_type = 'NISHITA'; sky.sun_elevation = math.radians(35); sky.sun_rotation = math.radians(215)
    wl.new(sky.outputs['Color'], bgc.inputs['Color']); bgc.inputs['Strength'].default_value = 0.3; print("CIELO: NISHITA")
wl.new(bgc.outputs[0], wo.inputs['Surface'])
sol = bpy.data.lights.new("sol", 'SUN'); sol.energy = 4.0; sol.angle = math.radians(2.5); sol.color = (1.0, 0.94, 0.84)
so = bpy.data.objects.new("sol", sol); sc.collection.objects.link(so); so.rotation_euler = (math.radians(55), 0, math.radians(35))

PH = "/trabajo/ph"
def tex(nodos, ruta, no_color=False):
    t = nodos.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(ruta)
    if no_color: t.image.colorspace_settings.name = 'Non-Color'
    return t
def ph_tex(nombre):
    d = f"{PH}/{nombre}"; r = {}
    for k in ("diff", "nor", "rough", "disp"):
        for e in ("jpg", "png"):
            if os.path.exists(f"{d}/{k}.{e}"): r[k] = f"{d}/{k}.{e}"
    return r
bpy.ops.mesh.primitive_plane_add(size=600); suelo = bpy.context.active_object
ms, N, L = nuevo("suelo")
out = N.new('ShaderNodeOutputMaterial'); bs = N.new('ShaderNodeBsdfPrincipled'); tc = N.new('ShaderNodeTexCoord')
def capa(nombre, metros):
    r = ph_tex(nombre)
    mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / metros, 1 / metros, 1)
    L.new(tc.outputs['Object'], mp.inputs['Vector'])
    res = {}
    for k in ("diff", "nor", "rough"):
        if k in r:
            t = tex(N, r[k], k != "diff"); L.new(mp.outputs['Vector'], t.inputs['Vector']); res[k] = t.outputs['Color']
    return res
camino = capa("muddy_tracks", 3.2); bosque = capa("forest_ground_04", 2.5); hierba = capa("sparse_grass", 2.2)
sep = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], sep.inputs['Vector'])
ab = N.new('ShaderNodeMath'); ab.operation = 'ABSOLUTE'; L.new(sep.outputs['Y'], ab.inputs[0])
pn = N.new('ShaderNodeTexNoise'); pn.inputs['Scale'].default_value = 0.35; pn.inputs['Detail'].default_value = 5
L.new(tc.outputs['Object'], pn.inputs['Vector'])
ad = N.new('ShaderNodeMath'); ad.operation = 'MULTIPLY_ADD'; ad.inputs[1].default_value = 2.5
L.new(pn.outputs['Fac'], ad.inputs[0]); L.new(ab.outputs[0], ad.inputs[2])
borde = N.new('ShaderNodeMapRange'); borde.inputs['From Min'].default_value = 5.6; borde.inputs['From Max'].default_value = 6.8
L.new(ad.outputs[0], borde.inputs['Value'])
gn = N.new('ShaderNodeTexNoise'); gn.inputs['Scale'].default_value = 0.08; gn.inputs['Detail'].default_value = 4
L.new(tc.outputs['Object'], gn.inputs['Vector'])
gm = N.new('ShaderNodeMapRange'); gm.inputs['From Min'].default_value = 0.42; gm.inputs['From Max'].default_value = 0.58
L.new(gn.outputs['Fac'], gm.inputs['Value'])
def mezcla(fac, a, b):
    m = N.new('ShaderNodeMixRGB'); L.new(fac, m.inputs['Fac']); L.new(a, m.inputs['Color1']); L.new(b, m.inputs['Color2']); return m.outputs['Color']
fuera_c = mezcla(gm.outputs['Result'], bosque['diff'], hierba['diff'])
hsv = N.new('ShaderNodeHueSaturation'); hsv.inputs['Hue'].default_value = 0.54; hsv.inputs['Saturation'].default_value = 0.6; hsv.inputs['Value'].default_value = 0.92
L.new(mezcla(borde.outputs['Result'], camino['diff'], fuera_c), hsv.inputs['Color'])
def nm_(op, a, b=None):
    n = N.new('ShaderNodeMath'); n.operation = op
    for i, v in enumerate((a, b)):
        if v is None: continue
        if isinstance(v, (int, float)): n.inputs[i].default_value = v
        else: L.new(v, n.inputs[i])
    return n.outputs[0]
def rango(v, a, b):
    n = N.new('ShaderNodeMapRange'); n.inputs['From Min'].default_value = a; n.inputs['From Max'].default_value = b; L.new(v, n.inputs['Value']); return n.outputs['Result']
rn_ = N.new('ShaderNodeTexNoise'); rn_.inputs['Scale'].default_value = 1.3; rn_.inputs['Detail'].default_value = 6; L.new(tc.outputs['Object'], rn_.inputs['Vector'])
roda = nm_('MULTIPLY', rango(nm_('MINIMUM', nm_('ABSOLUTE', nm_('SUBTRACT', ab.outputs[0], 1.5)), nm_('ABSOLUTE', nm_('SUBTRACT', ab.outputs[0], 3.6))), 0.44, 0.22), rango(rn_.outputs['Fac'], 0.3, 0.5))
camino_m = nm_('SUBTRACT', 1.0, borde.outputs['Result'])
roda = nm_('MULTIPLY', roda, camino_m)
osc = N.new('ShaderNodeMixRGB'); osc.blend_type = 'MULTIPLY'; osc.inputs['Color2'].default_value = (0.42, 0.38, 0.33, 1)
L.new(nm_('MULTIPLY', roda, 0.85), osc.inputs['Fac']); L.new(hsv.outputs['Color'], osc.inputs['Color1'])
osc2 = N.new('ShaderNodeMixRGB'); osc2.blend_type = 'MULTIPLY'; osc2.inputs['Color2'].default_value = (0.70, 0.57, 0.45, 1)
L.new(nm_('MULTIPLY', camino_m, 0.85), osc2.inputs['Fac']); L.new(osc.outputs['Color'], osc2.inputs['Color1']); L.new(osc2.outputs['Color'], bs.inputs['Base Color'])
pz = N.new('ShaderNodeTexNoise'); pz.inputs['Scale'].default_value = 0.22; pz.inputs['Detail'].default_value = 3; L.new(tc.outputs['Object'], pz.inputs['Vector'])
charco = nm_('MAXIMUM', nm_('MULTIPLY', rango(pz.outputs['Fac'], 0.58, 0.62), camino_m), nm_('MULTIPLY', roda, rango(pz.outputs['Fac'], 0.47, 0.51)))
agua = N.new('ShaderNodeBsdfPrincipled'); agua.inputs['Base Color'].default_value = lin('#2e2820'); agua.inputs['Roughness'].default_value = 0.03
agua_mx = N.new('ShaderNodeMixShader'); L.new(charco, agua_mx.inputs['Fac'])
if 'rough' in camino and 'rough' in bosque:
    rg = N.new('ShaderNodeSeparateColor'); L.new(mezcla(borde.outputs['Result'], camino['rough'], bosque['rough']), rg.inputs['Color'])
    L.new(rg.outputs['Red'], bs.inputs['Roughness'])
if 'nor' in camino and 'nor' in bosque:
    nm = N.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = 1.4
    L.new(mezcla(borde.outputs['Result'], camino['nor'], mezcla(gm.outputs['Result'], bosque['nor'], hierba['nor'])), nm.inputs['Color'])
    hu = N.new('ShaderNodeBump'); hu.inputs['Strength'].default_value = 1.0; hu.inputs['Distance'].default_value = 0.08
    L.new(nm_('MULTIPLY', roda, -1.0), hu.inputs['Height']); L.new(nm.outputs['Normal'], hu.inputs['Normal'])
    L.new(hu.outputs['Normal'], bs.inputs['Normal'])
L.new(bs.outputs[0], agua_mx.inputs[1]); L.new(agua.outputs[0], agua_mx.inputs[2])
L.new(agua_mx.outputs[0], out.inputs['Surface']); suelo.data.materials.append(ms)

# ---------- vegetación y rocas de Poly Haven, como instancias de colección (baratas)
def carga_ph(nombre):
    ruta = f"{PH}/{nombre}/{nombre}.gltf"
    if not os.path.exists(ruta): print("FALTA", nombre); return None
    antes = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=ruta)
    nuevos = [o for o in bpy.data.objects if o not in antes]
    col = bpy.data.collections.new("ph_" + nombre)
    for o in nuevos:
        for c in list(o.users_collection): c.objects.unlink(o)
        col.objects.link(o)
    return col
FUENTES = {n: carga_ph(n) for n in ("fir_tree_01", "fir_sapling", "fir_sapling_medium", "grass_medium_01", "boulder_01", "dead_tree_trunk", "dry_branches_medium_01")}
def pon(nombre, x, y, esc, giro=None, z=0.0):
    col = FUENTES.get(nombre)
    if not col: return
    e = bpy.data.objects.new(nombre, None); e.instance_type = 'COLLECTION'; e.instance_collection = col
    sc.collection.objects.link(e); e.location = (x, y, z); e.scale = (esc,) * 3
    e.rotation_euler = (0, 0, random.random() * 6.283 if giro is None else giro)
def fuera_del_camino(minimo):
    while True:
        x, y = random.uniform(-90, 120), random.uniform(-90, 90)
        if abs(y) > minimo: return x, y
for i in range(650):                                      # bosque de abetos
    ang = random.uniform(0, 6.283); rr = random.uniform(30, 160); x, y = rr * math.cos(ang), rr * math.sin(ang)
    if abs(y) < 16: continue
    pon("fir_tree_01", x, y, random.uniform(0.8, 1.3))
for i in range(160):                                      # abetos jóvenes más cerca
    x, y = fuera_del_camino(9)
    if -18 < y < 0: continue                              # lado de la cámara: nada alto cerca
    pon(random.choice(["fir_sapling", "fir_sapling_medium"]), x, y, random.uniform(0.8, 1.6))
for i in range(13000):                                    # matas de hierba, más densas junto al camino
    lado = random.choice((-1, 1)); x = random.uniform(-40, 70); y = lado * min(30, 5.0 + abs(random.gauss(0, 6)))
    pon("grass_medium_01", x, y, random.uniform(0.7, 1.4))
for i in range(40):
    x, y = fuera_del_camino(7); pon("boulder_01", x, y, random.uniform(0.3, 1.2), z=-0.1)
for i in range(14):
    x, y = fuera_del_camino(8)
    if -18 < y < 0: continue
    pon("dead_tree_trunk", x, y, random.uniform(0.8, 1.2))
for i in range(60):
    x, y = fuera_del_camino(6); pon("dry_branches_medium_01", x, y, random.uniform(0.7, 1.3))

def matc(nombre, color, rug=0.85):
    m, N, L = nuevo(nombre); o_ = N.new('ShaderNodeOutputMaterial'); b = N.new('ShaderNodeBsdfPrincipled')
    b.inputs['Base Color'].default_value = lin(color); b.inputs['Roughness'].default_value = rug; L.new(b.outputs[0], o_.inputs['Surface'])
    return m
mmad = matc("madera", '#5a4431')
def tabla(x, y, z, sx, sy, sz):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, z)); c = bpy.context.active_object; c.scale = (sx, sy, sz); c.data.materials.append(mmad)
for px in (-1, 1):
    for py in (-1, 1): tabla(52 + px * 1.5, -24 + py * 1.5, 5, 0.25, 0.25, 10)
tabla(52, -24, 10.2, 3.9, 3.9, 0.2); tabla(52, -24, 11.8, 4.2, 4.2, 0.12)
for px in (-1, 1):
    for py in (-1, 1): tabla(52 + px * 1.85, -24 + py * 1.85, 11, 0.12, 0.12, 1.5)

paso('animacion')
# ---------------------------------------------------------------- animación
X0 = -7.0
def pos(t): return X0 + V * t
for f in range(1, NF + 1):
    t = (f - 1) / FPS
    raiz.location = (pos(t), 0, 0.004 * math.sin(t * 9)); raiz.keyframe_insert('location', frame=f)
    raiz.rotation_euler = (0.0025 * math.sin(t * 5.3), 0.003 * math.sin(t * 3.7), 0); raiz.keyframe_insert('rotation_euler', frame=f)
    d = V * t
    for p, c, r in ruedas:
        piv = bpy.data.objects[p["piv"]]; piv.rotation_euler = (0, d / r, 0); piv.keyframe_insert('rotation_euler', frame=f)
    for o, k in zip(cadenas, k_cad):
        mp = o.data.materials[0].node_tree.nodes['rueda_uv']
        mp.inputs['Location'].default_value = (0, k * d, 0); mp.inputs['Location'].keyframe_insert('default_value', frame=f)
    # torreta: de frente a 32° hacia la cámara entre 1,1 y 3,6 s; el cañón sube 4°
    s = min(max((t - 1.1) / 2.5, 0), 1); s = s * s * (3 - 2 * s)
    piv_t.rotation_euler = (0, 0, math.radians(-32) * s); piv_t.keyframe_insert('rotation_euler', frame=f)
    e_ = min(max((t - 2.6) / 1.4, 0), 1); e_ = e_ * e_ * (3 - 2 * e_)
    piv_c.rotation_euler = (0, -math.radians(4) * e_, 0); piv_c.keyframe_insert('rotation_euler', frame=f)

paso('oruga_anim')
for b in bucles:
    for i, ob in enumerate(b['objs']):
        ad = ob.animation_data_create(); ac = bpy.data.actions.new(ob.name); ad.action = ac
        fx = ac.fcurves.new('location', index=0); fy = ac.fcurves.new('location', index=1)
        fz = ac.fcurves.new('location', index=2); fr = ac.fcurves.new('rotation_euler', index=1)
        cx, cy, cz, cr = [], [], [], []; prev = None
        for f in range(1, NF + 1):
            t = (f - 1) / FPS
            x, z, ang = en_bucle(b, i * b['paso'] - V * t)
            if prev is not None:
                while ang - prev > math.pi: ang -= 2 * math.pi
                while ang - prev < -math.pi: ang += 2 * math.pi
            prev = ang
            cx += [f, x]; cy += [f, b['y']]; cz += [f, z]; cr += [f, ang]
        for fc, co in ((fx, cx), (fy, cy), (fz, cz), (fr, cr)):
            fc.keyframe_points.add(NF); fc.keyframe_points.foreach_set('co', co)
            for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
            fc.update()

paso('polvo')
# polvo de las cadenas (volumen sin simulación)
mpo, N, L = nuevo("polvo")
out = N.new('ShaderNodeOutputMaterial'); pv = N.new('ShaderNodeVolumePrincipled'); pv.inputs['Color'].default_value = lin('#b39f80')
info = N.new('ShaderNodeObjectInfo'); tc = N.new('ShaderNodeTexCoord')
nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 2.0; nz.inputs['Detail'].default_value = 6
L.new(tc.outputs['Object'], nz.inputs['Vector'])
grd = N.new('ShaderNodeTexGradient'); grd.gradient_type = 'SPHERICAL'; L.new(tc.outputs['Object'], grd.inputs['Vector'])
fo = N.new('ShaderNodeMath'); fo.operation = 'MULTIPLY'; L.new(grd.outputs['Fac'], fo.inputs[0]); L.new(nz.outputs['Fac'], fo.inputs[1])
th_ = N.new('ShaderNodeMapRange'); th_.inputs['From Min'].default_value = 0.12; th_.inputs['From Max'].default_value = 0.42
L.new(fo.outputs[0], th_.inputs['Value'])
al = N.new('ShaderNodeMath'); al.operation = 'MULTIPLY'; L.new(th_.outputs['Result'], al.inputs[0]); L.new(info.outputs['Alpha'], al.inputs[1])
de = N.new('ShaderNodeMath'); de.operation = 'MULTIPLY'; de.inputs[1].default_value = 0.6
L.new(al.outputs[0], de.inputs[0]); L.new(de.outputs[0], pv.inputs['Density']); L.new(pv.outputs[0], out.inputs['Volume'])
bm_ = bmesh.new(); bmesh.ops.create_icosphere(bm_, subdivisions=2, radius=1)
MBOLA = bpy.data.meshes.new('bola'); bm_.to_mesh(MBOLA); bm_.free(); MBOLA.materials.append(mpo)
for i in range(22):
    t0 = -0.6 + i * 0.26
    for ly in (lo.y + 0.55, hi.y - 0.55):
        en = Vector((pos(max(t0, 0)) + lo.x + 0.4 + random.uniform(-0.3, 0.3), ly, 0.3))
        b = bpy.data.objects.new("polvo", MBOLA); sc.collection.objects.link(b); b.location = en
        f0 = max(1, int(t0 * FPS)); f1 = int((t0 + 2.8) * FPS)
        b.scale = (0.5,) * 3; b.color = (0, 0, 0, 0 if t0 > 0 else 0.7); b.keyframe_insert('scale', frame=f0); b.keyframe_insert('color', frame=f0)
        b.keyframe_insert('location', frame=f0)
        b.color = (0, 0, 0, 0.75); b.keyframe_insert('color', frame=f0 + 8)
        b.location = en + Vector((-1.6, (1 if ly > 0 else -1) * 0.9, 0.9)); b.keyframe_insert('location', frame=f1)
        b.scale = (1.9, 1.9, 1.4); b.keyframe_insert('scale', frame=f1)
        b.color = (0, 0, 0, 0); b.keyframe_insert('color', frame=f1)

paso('barro')
mba = bpy.data.materials.new('terron'); mba.use_nodes = True
_b = mba.node_tree.nodes.get('Principled BSDF'); _b.inputs['Base Color'].default_value = lin('#3b2f24'); _b.inputs['Roughness'].default_value = 0.35
bmt = bmesh.new(); bmesh.ops.create_icosphere(bmt, subdivisions=1, radius=1)
for v in bmt.verts: v.co *= random.uniform(0.75, 1.2)
MTER = bpy.data.meshes.new('terron'); bmt.to_mesh(MTER); bmt.free(); MTER.materials.append(mba)
for i in range(110):
    py = random.choice((-1, 1)) * random.uniform(1.15, 1.75)
    t0 = random.uniform(-0.2, T)
    x0 = pos(max(t0, 0)) + lo.x + random.uniform(0.2, 0.9); z0 = random.uniform(0.25, 0.7)
    vx, vy, vz = random.uniform(-2.8, -0.6), (1 if py > 0 else -1) * random.uniform(0.0, 0.6), random.uniform(1.6, 3.8)
    b = bpy.data.objects.new("terron", MTER); sc.collection.objects.link(b)
    tam = random.uniform(0.025, 0.07); b.rotation_euler = (random.random() * 6, random.random() * 6, 0)
    f0 = max(1, int(t0 * FPS))
    b.scale = (0, 0, 0); b.location = (x0, py, z0); b.keyframe_insert('scale', frame=max(1, f0 - 1)); b.keyframe_insert('location', frame=max(1, f0 - 1))
    tt_ = 0.0
    while True:
        z = z0 + vz * tt_ - 4.9 * tt_ * tt_
        f = f0 + int(tt_ * FPS)
        b.location = (x0 + vx * tt_, py + vy * tt_, max(z, 0.02)); b.scale = (tam,) * 3
        b.keyframe_insert('location', frame=f); b.keyframe_insert('scale', frame=f)
        if z <= 0.02 or f > NF + 2: break
        tt_ += 2 / FPS
    b.keyframe_insert('scale', frame=f + 18); b.scale = (0, 0, 0); b.keyframe_insert('scale', frame=f + 19)

paso('escape')
mhu = mpo.copy(); mhu.name = 'humo'
for n in mhu.node_tree.nodes:
    if n.type == 'PRINCIPLED_VOLUME': n.inputs['Color'].default_value = lin('#55524e')
MHUMO = MBOLA.copy(); MHUMO.materials.clear(); MHUMO.materials.append(mhu)
for py in (0.55, -0.55):
    for i in range(16):
        t0 = -1.2 + i * 0.4
        en = Vector((pos(max(t0, 0)) + lo.x + 1.0, py, 2.35))
        b = bpy.data.objects.new("humo", MHUMO); sc.collection.objects.link(b); b.location = en
        f0 = max(1, int(t0 * FPS)); f1 = int((t0 + 2.4) * FPS)
        b.scale = (0.22,) * 3; b.color = (0, 0, 0, 0 if t0 > 0 else 0.5)
        for k in ('scale', 'color', 'location'): b.keyframe_insert(k, frame=f0)
        b.color = (0, 0, 0, 0.55); b.keyframe_insert('color', frame=f0 + 6)
        b.location = en + Vector((-1.4, 0.3 * py, 1.6)); b.keyframe_insert('location', frame=f1)
        b.scale = (1.3, 1.3, 1.1); b.keyframe_insert('scale', frame=f1)
        b.color = (0, 0, 0, 0); b.keyframe_insert('color', frame=f1)

paso('camara')
# cámara: baja, por delante y a un lado, acompaña al tanque y se abre un poco
cam = bpy.data.cameras.new("cam"); cam.sensor_fit = 'VERTICAL'; cam.sensor_height = 36; cam.lens = 32
cam.dof.use_dof = True; cam.dof.aperture_fstop = 4.0
co = bpy.data.objects.new("cam", cam); sc.collection.objects.link(co); sc.camera = co
mira = bpy.data.objects.new("mira", None); sc.collection.objects.link(mira)
tt = co.constraints.new('TRACK_TO'); tt.target = mira; tt.track_axis = 'TRACK_NEGATIVE_Z'; tt.up_axis = 'UP_Y'
cam.dof.focus_object = mira
if PLANO == 'oruga':
    cam.lens = 26; cam.dof.aperture_fstop = 2.8
    for f in range(1, NF + 1, 2):
        t = (f - 1) / FPS; x = pos(t)
        co.location = (x + 2.4 - 0.9 * t, -3.7, 0.24); co.keyframe_insert('location', frame=f)
        mira.location = (x + 0.4 - 0.55 * t, -1.9, 0.38); mira.keyframe_insert('location', frame=f)
for f in range(1, NF + 1, 2) if PLANO == 'avance' else ():
    t = (f - 1) / FPS; x = pos(t)
    a = math.radians(-36 + 18 * t / T); r = 10.8 - 1.0 * t / T
    co.location = (x + r * math.cos(a), r * math.sin(a), 0.75 + 0.3 * t / T); co.keyframe_insert('location', frame=f)
    mira.location = (x + 0.2, -0.1, 1.95); mira.keyframe_insert('location', frame=f)

paso('render')
sc.use_nodes = True
ct = sc.node_tree; ct.nodes.clear()
rl = ct.nodes.new('CompositorNodeRLayers'); co_ = ct.nodes.new('CompositorNodeComposite')
sc.view_layers[0].use_pass_z = True
mr = ct.nodes.new('CompositorNodeMapRange'); mr.inputs['From Min'].default_value = 25; mr.inputs['From Max'].default_value = 220
mr.inputs['To Min'].default_value = 0; mr.inputs['To Max'].default_value = 0.3; mr.use_clamp = True
ct.links.new(rl.outputs['Depth'], mr.inputs['Value'])
cielo_m = ct.nodes.new('CompositorNodeMath'); cielo_m.operation = 'LESS_THAN'; cielo_m.inputs[1].default_value = 800
ct.links.new(rl.outputs['Depth'], cielo_m.inputs[0])
fm = ct.nodes.new('CompositorNodeMath'); fm.operation = 'MULTIPLY'
ct.links.new(mr.outputs[0], fm.inputs[0]); ct.links.new(cielo_m.outputs[0], fm.inputs[1])
bru = ct.nodes.new('CompositorNodeMixRGB'); bru.inputs[2].default_value = (0.62, 0.70, 0.80, 1)
ct.links.new(fm.outputs[0], bru.inputs[0]); ct.links.new(rl.outputs['Image'], bru.inputs[1])
gl = ct.nodes.new('CompositorNodeGlare'); gl.glare_type = 'FOG_GLOW'; gl.quality = 'MEDIUM'; gl.mix = -0.85; gl.threshold = 0.9
ct.links.new(bru.outputs[0], gl.inputs['Image'])
# más color: saturación y un punto cálido (el dueño lo veía «muy gris»)
hs = ct.nodes.new('CompositorNodeHueSat'); hs.inputs['Saturation'].default_value = 1.3; hs.inputs['Value'].default_value = 1.04
cb = ct.nodes.new('CompositorNodeColorBalance'); cb.correction_method = 'LIFT_GAMMA_GAIN'
cb.gain = (1.05, 1.0, 0.93); cb.lift = (1.0, 1.0, 1.02)
ct.links.new(gl.outputs['Image'], hs.inputs['Image']); ct.links.new(hs.outputs['Image'], cb.inputs['Image'])
ct.links.new(cb.outputs['Image'], co_.inputs['Image'])
sc.frame_start, sc.frame_end = 1, NF
os.makedirs(SAL, exist_ok=True)
if MODO == "fotos":
    for f in (10, 75, 140):
        sc.frame_set(f); sc.render.filepath = f"{SAL}/foto_{f:04d}.png"; bpy.ops.render.render(write_still=True); paso(f'foto {f}')
else:
    for f in (75,):
        sc.frame_set(f); sc.render.filepath = f"{SAL}/foto_{f:04d}.png"; bpy.ops.render.render(write_still=True); paso(f'foto {f}')
    sc.render.filepath = f"{SAL}/cuadros/f_"; bpy.ops.render.render(animation=True)
print("HECHO")
