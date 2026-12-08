# Plano de prueba en Blender: estudio de rayos X del Maus (casco de cristal, tripulación esmerilada).
# blender -b -P escena4.py -- <fotos|video> <salida>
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
sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 0.5
sc.view_settings.view_transform = 'AgX'
sc.view_settings.look = 'AgX - High Contrast'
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
    tc = N.new('ShaderNodeTexCoord'); tc.object = raiz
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
        rgb = N.new('ShaderNodeRGB'); rgb.outputs[0].default_value = lin('#57524b'); col = rgb.outputs[0]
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
    L.new(ca.outputs['Color'], bs.inputs['Base Color'])
    me = N.new('ShaderNodeMath'); me.operation = 'MULTIPLY'; me.inputs[1].default_value = 0.85 if tipo != 'cadena' else 1
    L.new(gr.outputs[0], me.inputs[0]); L.new(me.outputs[0], bs.inputs['Metallic'])
    ru = N.new('ShaderNodeMapRange'); ru.inputs['To Min'].default_value = 0.5; ru.inputs['To Max'].default_value = 0.82
    L.new(rn.outputs['Fac'], ru.inputs['Value']); L.new(ru.outputs['Result'], bs.inputs['Roughness'])
    bu = N.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = 0.25; bu.inputs['Distance'].default_value = 0.02
    L.new(lum.outputs['Val'], bu.inputs['Height']); L.new(bu.outputs['Normal'], bs.inputs['Normal'])
    L.new(bs.outputs[0], out.inputs['Surface'])
    o.data.materials.clear(); o.data.materials.append(m)
    return m
for o in [o for o in sc.objects if o.type == 'MESH' and o.parent is not None]:
    t = partes.get(o) or ('ruedas' if o.parent and o.parent.name.startswith('piv_rueda') else 'ruedas')
    material(o, t)

# ==================================================================== ESTUDIO DE RAYOS X
# el casco, la torreta y el cañón pasan de pintura a cristal cuando pasa la línea de escaneo; dentro, la tripulación
# de cristal esmerilado y las piezas (recámara, munición, motor, generadores)
paso('rayosx')
sc.cycles.transparent_max_bounces = 32
sc.cycles.samples = 80 if MODO == "video" else 128
barr = bpy.data.objects.new("barrido", None); sc.collection.objects.link(barr)
def a_cristal(m, tipo):
    N, L = m.node_tree.nodes, m.node_tree.links
    out = [n for n in N if n.type == 'OUTPUT_MATERIAL'][0]
    pint = out.inputs['Surface'].links[0].from_socket
    tcb = N.new('ShaderNodeTexCoord'); tcb.object = barr
    sp = N.new('ShaderNodeSeparateXYZ'); L.new(tcb.outputs['Object'], sp.inputs['Vector'])
    gt = N.new('ShaderNodeMath'); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = 0.0
    L.new(sp.outputs['X'], gt.inputs[0])
    # cristal: transparente + brillo + borde que se ilumina (fresnel)
    tr = N.new('ShaderNodeBsdfTransparent'); tr.inputs['Color'].default_value = (0.88, 0.94, 1.0, 1)
    gl = N.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = 0.06; gl.inputs['Color'].default_value = (0.55, 0.62, 0.7, 1)
    lw = N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.25
    mx = N.new('ShaderNodeMixShader'); L.new(lw.outputs['Fresnel'], mx.inputs['Fac']); L.new(tr.outputs[0], mx.inputs[1]); L.new(gl.outputs[0], mx.inputs[2])
    em = N.new('ShaderNodeEmission'); em.inputs['Color'].default_value = lin('#7fd4ff')
    pw = N.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 2.2
    L.new(lw.outputs['Facing'], pw.inputs[0])
    ems = N.new('ShaderNodeMath'); ems.operation = 'MULTIPLY'; ems.inputs[1].default_value = 0.7
    L.new(pw.outputs[0], ems.inputs[0]); L.new(ems.outputs[0], em.inputs['Strength'])
    ad = N.new('ShaderNodeAddShader'); L.new(mx.outputs[0], ad.inputs[0]); L.new(em.outputs[0], ad.inputs[1])
    # la línea de escaneo, una franja brillante
    ab = N.new('ShaderNodeMath'); ab.operation = 'ABSOLUTE'; L.new(sp.outputs['X'], ab.inputs[0])
    fr = N.new('ShaderNodeMapRange'); fr.inputs['From Min'].default_value = 0.09; fr.inputs['From Max'].default_value = 0.0
    L.new(ab.outputs[0], fr.inputs['Value'])
    lem = N.new('ShaderNodeEmission'); lem.inputs['Color'].default_value = lin('#a8e6ff'); lem.inputs['Strength'].default_value = 25
    mix1 = N.new('ShaderNodeMixShader'); L.new(gt.outputs[0], mix1.inputs['Fac']); L.new(pint, mix1.inputs[1]); L.new(ad.outputs[0], mix1.inputs[2])
    mix2 = N.new('ShaderNodeMixShader'); L.new(fr.outputs['Result'], mix2.inputs['Fac']); L.new(mix1.outputs[0], mix2.inputs[1]); L.new(lem.outputs[0], mix2.inputs[2])
    L.new(mix2.outputs[0], out.inputs['Surface'])
hechos = set()
for o in [o for o in sc.objects if o.type == 'MESH']:
    t = partes.get(o, 'ruedas')
    if t in ('casco', 'torreta', 'canon', 'tren'):
        for s in o.material_slots:
            if s.material and s.material.name not in hechos: a_cristal(s.material, t); hechos.add(s.material.name)
X_INI, X_FIN = hi.x + 0.6, lo.x - 0.6
T_A, T_B = 0.9, 2.6
def suave(u): u = max(0.0, min(1.0, u)); return u * u * (3 - 2 * u)
for f in range(1, NF + 1):
    t = (f - 1) / FPS
    barr.location = (X_INI + (X_FIN - X_INI) * suave((t - T_A) / (T_B - T_A)), 0, 0); barr.keyframe_insert('location', frame=f)

# ---------------------------------------------------------------- piezas de dentro
cas = [o for o in mallas if partes[o] == 'casco'][0]
cl_, ch_ = caja([cas]); tl_, th_ = caja([tor])
SUELO = cl_.z + 0.30; TECHO = ch_.z; TX = (tl_.x + th_.x) / 2
ANCHO = min(ch_.y, -cl_.y) - 0.15
print("CASCO", tuple(round(v, 2) for v in cl_), tuple(round(v, 2) for v in ch_), "TORRETA x", round(TX, 2))
def mat_s(nombre, color, metal=0.0, rug=0.5, emi=0.0):
    m, N, L = nuevo(nombre); o_ = N.new('ShaderNodeOutputMaterial'); b = N.new('ShaderNodeBsdfPrincipled')
    b.inputs['Base Color'].default_value = lin(color); b.inputs['Metallic'].default_value = metal; b.inputs['Roughness'].default_value = rug
    if emi:
        b.inputs['Emission Color'].default_value = lin(color); b.inputs['Emission Strength'].default_value = emi
    L.new(b.outputs[0], o_.inputs['Surface']); return m
M_ACERO = mat_s("acero", '#4a4e55', 0.9, 0.35, 0.05)
M_LATON = mat_s("laton", '#c39a45', 1.0, 0.28, 0.08)
M_PUNTA = mat_s("proyectil", '#5b5f52', 0.6, 0.45, 0.05)
M_MOTOR = mat_s("motor", '#8a4630', 0.3, 0.5, 0.08)
M_GEN = mat_s("generador", '#3f6a7a', 0.5, 0.4, 0.08)
M_ASIENTO = mat_s("asiento", '#5b4632', 0.0, 0.8)
def malla(nombre, construir, mat, padre=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    bm = bmesh.new(); construir(bm)
    me = bpy.data.meshes.new(nombre); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    me.materials.append(mat)
    ob = bpy.data.objects.new(nombre, me); sc.collection.objects.link(ob)
    ob.location = loc; ob.rotation_euler = rot
    if padre: bpy.context.view_layer.update(); cuelga(ob, padre)
    return ob
def cubo(bm, c, s):
    bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Translation(c) @ Matrix.Diagonal(Vector((s[0], s[1], s[2], 1))))
def cil(bm, c, r, l, eje='X', seg=20):
    R_ = {'X': Matrix.Rotation(math.radians(90), 4, 'Y'), 'Y': Matrix.Rotation(math.radians(90), 4, 'X'), 'Z': Matrix.Identity(4)}[eje]
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r, depth=l, matrix=Matrix.Translation(c) @ R_)
def bola(bm, c, s):
    bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=12, radius=1, matrix=Matrix.Translation(c) @ Matrix.Diagonal(Vector((s[0], s[1], s[2], 1))))

# la recámara del cañón, que gira con la torreta
gz = (cl.z + ch.z) / 2 if False else piv_c.matrix_world.translation.z
gx = piv_c.matrix_world.translation.x
def recamara(bm):
    cubo(bm, Vector((gx - 0.55, 0, gz)), (0.9, 0.55, 0.55)); cil(bm, Vector((gx - 1.15, 0, gz)), 0.2, 0.5)
    cubo(bm, Vector((gx - 0.9, 0.42, gz - 0.12)), (0.7, 0.12, 0.3)); cubo(bm, Vector((gx - 0.9, -0.42, gz - 0.12)), (0.7, 0.12, 0.3))
malla("recamara", recamara, M_ACERO, padre=piv_t)
# munición de 128 mm: vainas y proyectiles en dos estantes a los lados
def vainas(bm):
    for lado in (-1, 1):
        for fila in range(3):
            for k in range(5):
                cil(bm, Vector((TX - 0.4 + k * 0.0, lado * (ANCHO - 0.12 - fila * 0.16), SUELO + 0.12 + k * 0.15)), 0.07, 0.95, 'X', 16)
def proyectiles(bm):
    for lado in (-1, 1):
        for fila in range(2):
            for k in range(5):
                c = Vector((TX + 0.95, lado * (ANCHO - 0.12 - fila * 0.16), SUELO + 0.12 + k * 0.15))
                cil(bm, c, 0.064, 0.55, 'X', 16)
                bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=0.064, radius2=0.01, depth=0.22,
                                      matrix=Matrix.Translation(c + Vector((0.385, 0, 0))) @ Matrix.Rotation(math.radians(90), 4, 'Y'))
malla("vainas", vainas, M_LATON); malla("proyectiles", proyectiles, M_PUNTA)
# motor de gasolina (V12) y generadores eléctricos atrás
XM = cl_.x + 1.5
def motor(bm):
    cubo(bm, Vector((XM, 0, SUELO + 0.45)), (1.7, 0.75, 0.75))
    for lado in (-1, 1):
        for k in range(6):
            cubo(bm, Vector((XM - 0.7 + k * 0.28, lado * 0.42, SUELO + 0.92)), (0.22, 0.3, 0.2))
    cil(bm, Vector((XM, 0, SUELO + 1.0)), 0.09, 1.7)
malla("motor", motor, M_MOTOR)
def generadores(bm):
    cil(bm, Vector((XM + 1.45, 0.45, SUELO + 0.42)), 0.34, 0.9, 'X'); cil(bm, Vector((XM + 1.45, -0.45, SUELO + 0.42)), 0.34, 0.9, 'X')
    cil(bm, Vector((cl_.x + 0.45, 0.0, SUELO + 0.5)), 0.38, 2 * ANCHO - 0.2, 'Y')
malla("generadores", generadores, M_GEN)

# ---------------------------------------------------------------- tripulación de cristal esmerilado
def mat_esmerilado():
    m, N, L = nuevo("esmerilado"); o_ = N.new('ShaderNodeOutputMaterial'); b = N.new('ShaderNodeBsdfPrincipled')
    b.inputs['Base Color'].default_value = (0.92, 0.96, 1.0, 1); b.inputs['Roughness'].default_value = 0.42
    b.inputs['Transmission Weight'].default_value = 0.85; b.inputs['IOR'].default_value = 1.4
    b.inputs['Emission Color'].default_value = (0.75, 0.88, 1.0, 1); b.inputs['Emission Strength'].default_value = 0.35
    L.new(b.outputs[0], o_.inputs['Surface']); return m
M_CRISTAL = mat_esmerilado()
def muneco(nombre, pos, giro=0.0, padre=None, brazos='delante'):
    def hacer(bm):
        bola(bm, Vector((0, 0, 0.70)), (0.105, 0.095, 0.125))             # cabeza
        bola(bm, Vector((0, 0, 0.36)), (0.15, 0.2, 0.27))                 # torso
        bola(bm, Vector((0.03, 0, 0.03)), (0.14, 0.17, 0.1))              # cadera
        for l in (-1, 1):
            bola(bm, Vector((0.2, l * 0.1, 0.0)), (0.22, 0.07, 0.07))     # muslo
            bola(bm, Vector((0.42, l * 0.1, -0.22)), (0.065, 0.06, 0.22)) # pierna
            bola(bm, Vector((0.0, l * 0.24, 0.42)), (0.06, 0.06, 0.16))   # brazo
            if brazos == 'delante': bola(bm, Vector((0.16, l * 0.22, 0.28)), (0.17, 0.05, 0.05))
            else: bola(bm, Vector((0.05, l * 0.25, 0.14)), (0.05, 0.05, 0.15))
    return malla(nombre, hacer, M_CRISTAL, padre=padre, loc=pos, rot=(0, 0, giro))
muneco("conductor", (ch_.x - 1.55, 0.55, SUELO + 0.32))
muneco("radio", (ch_.x - 1.55, -0.55, SUELO + 0.32), brazos='abajo')
muneco("artillero", (TX + 0.4, -0.62, TECHO - 0.05), padre=piv_t)
muneco("jefe", (TX - 1.25, -0.3, TECHO + 0.15), padre=piv_t, brazos='abajo')
muneco("cargador1", (TX + 0.15, 0.62, TECHO - 0.05), giro=math.radians(-90), padre=piv_t)
muneco("cargador2", (TX - 0.75, 0.62, TECHO - 0.05), giro=math.radians(-90), padre=piv_t, brazos='abajo')
def asientos(bm):
    for x, y, z in ((ch_.x - 1.65, 0.55, SUELO + 0.18), (ch_.x - 1.65, -0.55, SUELO + 0.18)):
        cubo(bm, Vector((x, y, z)), (0.4, 0.4, 0.08))
malla("asientos", asientos, M_ASIENTO)

paso('estudio')
# ---------------------------------------------------------------- estudio: suelo que brilla un poco, fondo azul gris, luces suaves
w = bpy.data.worlds.new("estudio"); sc.world = w; w.use_nodes = True
wn, wl = w.node_tree.nodes, w.node_tree.links; wn.clear()
wo = wn.new('ShaderNodeOutputWorld'); bgc = wn.new('ShaderNodeBackground')
bgc.inputs['Color'].default_value = lin('#56657a'); bgc.inputs['Strength'].default_value = 1.0
wl.new(bgc.outputs[0], wo.inputs['Surface'])
bmf = bmesh.new(); bmesh.ops.create_grid(bmf, x_segments=1, y_segments=1, size=600)
me = bpy.data.meshes.new("suelo_e"); bmf.to_mesh(me); bmf.free()
fl = bpy.data.objects.new("suelo_e", me); sc.collection.objects.link(fl)
ms, N, L = nuevo("suelo_estudio")
o_ = N.new('ShaderNodeOutputMaterial'); b = N.new('ShaderNodeBsdfPrincipled')
b.inputs['Roughness'].default_value = 0.3; b.inputs['Specular IOR Level'].default_value = 0.3
tcf = N.new('ShaderNodeTexCoord'); gr_ = N.new('ShaderNodeTexGradient'); gr_.gradient_type = 'SPHERICAL'
mpf = N.new('ShaderNodeMapping'); mpf.inputs['Scale'].default_value = (1 / 34, 1 / 34, 1)
L.new(tcf.outputs['Object'], mpf.inputs['Vector']); L.new(mpf.outputs['Vector'], gr_.inputs['Vector'])
cr = N.new('ShaderNodeValToRGB'); e = cr.color_ramp.elements; e[0].color = lin('#8d9bb0'); e[1].position = 0.6; e[1].color = lin('#56657a')
L.new(gr_.outputs['Fac'], cr.inputs['Fac']); L.new(cr.outputs['Color'], b.inputs['Base Color'])
L.new(b.outputs[0], o_.inputs['Surface']); fl.data.materials.append(ms)
def luz(nombre, energia, tam, loc, color='#ffffff'):
    l = bpy.data.lights.new(nombre, 'AREA'); l.energy = energia; l.size = tam; l.color = lin(color)[:3]
    ob = bpy.data.objects.new(nombre, l); sc.collection.objects.link(ob); ob.location = loc
    tt = ob.constraints.new('TRACK_TO'); tt.target = raiz; tt.track_axis = 'TRACK_NEGATIVE_Z'; tt.up_axis = 'UP_Y'
luz("clave", 9000, 7, (7, -9, 9), '#fff3e2')
luz("relleno", 2500, 9, (-6, -10, 4), '#dfe9ff')
luz("contra", 7000, 6, (-6, 9, 7), '#9fd8ff')
luz("cenital", 3000, 8, (0, 0, 12))

paso('animacion')
for f in range(1, NF + 1):
    t = (f - 1) / FPS
    piv_t.rotation_euler = (0, 0, math.radians(-18) * suave((t - 3.0) / 1.6)); piv_t.keyframe_insert('rotation_euler', frame=f)
    piv_c.rotation_euler = (0, math.radians(-5) * suave((t - 3.3) / 1.2), 0); piv_c.keyframe_insert('rotation_euler', frame=f)

paso('camara')
cam = bpy.data.cameras.new("cam"); cam.sensor_fit = 'VERTICAL'; cam.sensor_height = 36; cam.lens = 28
co = bpy.data.objects.new("cam", cam); sc.collection.objects.link(co); sc.camera = co
mira = bpy.data.objects.new("mira", None); sc.collection.objects.link(mira)
tt = co.constraints.new('TRACK_TO'); tt.target = mira; tt.track_axis = 'TRACK_NEGATIVE_Z'; tt.up_axis = 'UP_Y'
for f in range(1, NF + 1, 2):
    t = (f - 1) / FPS; u = t / T
    a = math.radians(-30 - 42 * u); r = 10.4 - 1.4 * u
    co.location = (r * math.cos(a), r * math.sin(a), 3.0 + 1.4 * u); co.keyframe_insert('location', frame=f)
    mira.location = (0.0 - 0.6 * u, 0, 2.05); mira.keyframe_insert('location', frame=f)

paso('render')
sc.use_nodes = True
ct = sc.node_tree; ct.nodes.clear()
rl = ct.nodes.new('CompositorNodeRLayers'); co_ = ct.nodes.new('CompositorNodeComposite')
gl = ct.nodes.new('CompositorNodeGlare'); gl.glare_type = 'FOG_GLOW'; gl.quality = 'MEDIUM'; gl.mix = -0.7; gl.threshold = 1.2
ct.links.new(rl.outputs['Image'], gl.inputs['Image']); ct.links.new(gl.outputs['Image'], co_.inputs['Image'])
sc.frame_start, sc.frame_end = 1, NF
os.makedirs(SAL, exist_ok=True)
if MODO == "fotos":
    for f in (12, 70, 140):
        sc.frame_set(f); sc.render.filepath = f"{SAL}/foto_{f:04d}.png"; bpy.ops.render.render(write_still=True); paso(f'foto {f}')
else:
    os.makedirs(f"{SAL}/cuadros", exist_ok=True)
    sc.render.filepath = f"{SAL}/cuadros/f_"; sc.render.image_settings.file_format = 'PNG'
    bpy.ops.render.render(animation=True); paso('animacion hecha')
