# Los mundos de la casa, uno por el sitio donde sirvió el tanque (lo elige la ficha del plano o modelo.json, «mundo»):
#   bosque   el camino embarrado entre abetos (kit/bosque.py)
#   desierto arena con dunas, camino de grava con roderas, piedras y matas secas, sol alto y cálido
#   nieve    nieve con roderas de barro, abetos, cielo blanco y luz fría
#   ruinas   un pueblo de ladrillo destrozado al atardecer, con cascotes y niebla (kit/ruinas.py)
#   agua     mar abierto con olas de verdad (el modificador Ocean): para los anfibios, que flotan y cabecean
# Todos con el camino a lo largo de X (y = 0) y la cámara del lado y < 0, como el bosque.
import bpy, bmesh, math, os, random
from comun import lin, nuevo, paso, vegetal
import bosque

PH = bosque.PH
NOMBRES = ("bosque", "desierto", "nieve", "agua", "ruinas")

def _capa(N, L, tc, papel, metros, color):
    """Las texturas de un papel (diff, nor, rough) a esa escala; si no se bajaron, un color liso."""
    d = f"{PH}/{papel}"; res = {}
    mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / metros, 1 / metros, 1)
    L.new(tc.outputs['Object'], mp.inputs['Vector'])
    for k in ("diff", "nor", "rough"):
        for e in ("jpg", "png"):
            r = f"{d}/{k}.{e}"
            if os.path.exists(r):
                t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(r)
                if k != "diff": t.image.colorspace_settings.name = 'Non-Color'
                L.new(mp.outputs['Vector'], t.inputs['Vector']); res[k] = t.outputs['Color']; break
    if "diff" not in res:
        c = N.new('ShaderNodeRGB'); c.outputs[0].default_value = lin(color); res["diff"] = c.outputs[0]
    return res

def _suelo(nombre, papel_suelo, papel_camino, color_suelo, color_camino, tinte=None, rodera='#3a2e24', dunas=0.0, camino=5.6):
    """Un suelo grande con el camino en |y| < 6 (con roderas) y, lejos, dunas o lomas suaves."""
    bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=200, y_segments=200, size=300)
    me = bpy.data.meshes.new(nombre); bm.to_mesh(me); bm.free()
    s = bpy.data.objects.new(nombre, me); bpy.context.scene.collection.objects.link(s)
    if dunas:   # relieve que crece lejos del camino (el camino queda plano)
        tx = bpy.data.textures.new(nombre + "_relieve", 'CLOUDS'); tx.noise_scale = 38; tx.noise_depth = 2
        for v in me.vertices:
            y = abs(v.co.y); k = max(0.0, min(1.0, (y - 14) / 40))
            v.co.z = k * dunas * (0.5 + 0.5 * math.sin(v.co.x * 0.045 + math.cos(v.co.y * 0.06) * 2.0)) * (0.7 + 0.3 * math.sin(v.co.y * 0.11))
        for p in me.polygons: p.use_smooth = True
    m, N, L = nuevo(nombre)
    out = N.new('ShaderNodeOutputMaterial'); bs = N.new('ShaderNodeBsdfPrincipled'); tc = N.new('ShaderNodeTexCoord')
    a = _capa(N, L, tc, papel_suelo, 3.0, color_suelo); c = _capa(N, L, tc, papel_camino, 2.5, color_camino)
    sep = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], sep.inputs['Vector'])
    ab = N.new('ShaderNodeMath'); ab.operation = 'ABSOLUTE'; L.new(sep.outputs['Y'], ab.inputs[0])
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 0.35; L.new(tc.outputs['Object'], nz.inputs['Vector'])
    ad = N.new('ShaderNodeMath'); ad.operation = 'MULTIPLY_ADD'; L.new(nz.outputs['Fac'], ad.inputs[0]); ad.inputs[1].default_value = 2.5
    L.new(ab.outputs[0], ad.inputs[2])
    borde = N.new('ShaderNodeMapRange'); borde.inputs['From Min'].default_value = camino; borde.inputs['From Max'].default_value = camino + 1.6
    L.new(ad.outputs[0], borde.inputs['Value'])
    mx = N.new('ShaderNodeMixRGB'); L.new(borde.outputs['Result'], mx.inputs['Fac']); L.new(c['diff'], mx.inputs['Color1']); L.new(a['diff'], mx.inputs['Color2'])
    # roderas: dos franjas oscuras (|y| ≈ 1.5 y 3.6), solo en el camino
    for yc in (1.5, 3.6):
        r1 = N.new('ShaderNodeMath'); r1.operation = 'SUBTRACT'; L.new(ab.outputs[0], r1.inputs[0]); r1.inputs[1].default_value = yc
        r2 = N.new('ShaderNodeMath'); r2.operation = 'ABSOLUTE'; L.new(r1.outputs[0], r2.inputs[0])
        r3 = N.new('ShaderNodeMapRange'); r3.inputs['From Min'].default_value = 0.42; r3.inputs['From Max'].default_value = 0.2
        L.new(r2.outputs[0], r3.inputs['Value'])
        r4 = N.new('ShaderNodeMath'); r4.operation = 'MULTIPLY'; L.new(r3.outputs['Result'], r4.inputs[0])
        inv = N.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0; L.new(borde.outputs['Result'], inv.inputs[1])
        L.new(inv.outputs[0], r4.inputs[1])
        rr = N.new('ShaderNodeMixRGB'); rr.blend_type = 'MULTIPLY'; rr.inputs['Color2'].default_value = lin(rodera)
        f = N.new('ShaderNodeMath'); f.operation = 'MULTIPLY'; f.inputs[1].default_value = 0.6; L.new(r4.outputs[0], f.inputs[0])
        L.new(f.outputs[0], rr.inputs['Fac']); L.new(mx.outputs['Color'], rr.inputs['Color1']); mx = rr
    fin = mx.outputs['Color']
    if tinte:
        h = N.new('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value = tinte[0]; h.inputs['Value'].default_value = tinte[1]
        L.new(fin, h.inputs['Color']); fin = h.outputs['Color']
    L.new(fin, bs.inputs['Base Color'])
    if 'rough' in a:
        sc_ = N.new('ShaderNodeSeparateColor'); L.new(a['rough'], sc_.inputs['Color']); L.new(sc_.outputs['Red'], bs.inputs['Roughness'])
    else: bs.inputs['Roughness'].default_value = 0.85
    if 'nor' in a and 'nor' in c:
        nm = N.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = 1.2
        mn = N.new('ShaderNodeMixRGB'); L.new(borde.outputs['Result'], mn.inputs['Fac']); L.new(c['nor'], mn.inputs['Color1']); L.new(a['nor'], mn.inputs['Color2'])
        L.new(mn.outputs['Color'], nm.inputs['Color']); L.new(nm.outputs['Normal'], bs.inputs['Normal'])
    L.new(bs.outputs[0], out.inputs['Surface']); me.materials.append(m)
    return s

def _carga(nombre):
    ruta = f"{PH}/{nombre}/{nombre}.gltf"
    if not os.path.exists(ruta): return None
    antes = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=ruta)
    col = bpy.data.collections.new("ph_" + nombre)
    for o in [o for o in bpy.data.objects if o not in antes]:
        for c in list(o.users_collection): c.objects.unlink(o)
        col.objects.link(o)
        vegetal(o, nombre)   # sin metal, y hojas translúcidas
    return col

def _esparce(sc, nombres, n, minimo, maximo=90, esc=(0.5, 1.4), lado_camara=-1, hueco=18, z=0.0, alto=True):
    cols = [c for c in (_carga(x) for x in nombres) if c]
    if not cols: return
    for i in range(n):
        x, y = random.uniform(-90, 120), random.uniform(-maximo, maximo)
        if abs(y) < minimo: continue
        if alto and 0 < y * lado_camara < hueco: continue
        e = bpy.data.objects.new("ph", None); e.instance_type = 'COLLECTION'; e.instance_collection = random.choice(cols)
        sc.collection.objects.link(e); e.location = (x, y, z); e.scale = (random.uniform(*esc),) * 3
        e.rotation_euler = (0, 0, random.random() * 6.283)

# ---------------------------------------------------------------- desierto
def desierto(sc, lado_camara=-1):
    paso('desierto')
    bosque.cielo(sc, rot_hdri=60, fuerza=0.95, sol_rot=(48, 0, 30), sol_energia=3.4, hdr="/trabajo/cielo_desierto.hdr",
                 sol_color=(1.0, 0.9, 0.76))
    _suelo("suelo_desierto", "desierto_suelo", "desierto_camino", '#c9a46a', '#a88a63', tinte=(1.6, 0.72), rodera='#7a6248', dunas=7.0)
    _esparce(sc, ["boulder_01", "rock_09", "rock_07", "namaqualand_boulder_02", "namaqualand_boulder_05"], 70, 9, esc=(0.4, 1.6), lado_camara=lado_camara, hueco=12, z=-0.15)
    _esparce(sc, ["dry_branches_medium_01", "dead_tree_trunk"], 45, 8, esc=(0.6, 1.2), lado_camara=lado_camara)

# ---------------------------------------------------------------- nieve
def nieve(sc, lado_camara=-1):
    paso('nieve')
    bosque.cielo(sc, rot_hdri=150, fuerza=1.1, sol_rot=(60, 0, 35), sol_energia=3.0, hdr="/trabajo/cielo_nieve.hdr",
                 sol_color=(0.95, 0.97, 1.0))
    _suelo("suelo_nieve", "nieve_suelo", "nieve_camino", '#eef2f6', '#8b8078', tinte=(0.9, 1.05), rodera='#4a4038', dunas=3.0)
    cols = [c for c in (_carga(x) for x in ("fir_tree_01",)) if c]
    if cols:   # abetos al fondo, como en el bosque, pero menos y más blancos por la neblina
        for i in range(420):
            a = random.uniform(0, 6.283); r = random.uniform(32, 160); x, y = r * math.cos(a), r * math.sin(a)
            if abs(y) < 18: continue
            e = bpy.data.objects.new("abeto", None); e.instance_type = 'COLLECTION'; e.instance_collection = cols[0]
            sc.collection.objects.link(e); e.location = (x, y, 0); e.scale = (random.uniform(0.8, 1.3),) * 3
    _esparce(sc, ["fir_sapling", "fir_sapling_medium"], 90, 10, lado_camara=lado_camara)
    _esparce(sc, ["boulder_01", "dead_tree_trunk"], 30, 8, lado_camara=lado_camara, z=-0.1)

# ---------------------------------------------------------------- agua
RIO = 0.0   # plano.py lo pone a la hondura cuando el tanque cruza un río por el fondo (ficha «sumergido»)

def agua(sc, nf, fps, lado_camara=-1):
    """Mar abierto con olas animadas (Ocean). El tanque flota: plano.py lo hunde y lo hace cabecear."""
    paso('agua')
    bosque.cielo(sc, rot_hdri=150, fuerza=1.3, sol_rot=(50, 0, 35), sol_energia=4.5, hdr="/trabajo/cielo_agua.hdr")
    bpy.ops.mesh.primitive_plane_add(size=2); o = bpy.context.active_object; o.name = "mar"
    oc = o.modifiers.new("olas", 'OCEAN')
    oc.geometry_mode = 'GENERATE'; oc.resolution = 12; oc.spatial_size = 60; oc.repeat_x = oc.repeat_y = 8
    oc.wave_scale = 0.55; oc.choppiness = 0.9; oc.wind_velocity = 7; oc.wave_alignment = 0.3
    if RIO: oc.wave_scale = 0.16; oc.choppiness = 0.4; oc.wind_velocity = 4   # un río: agua quieta
    oc.use_normals = True
    for f, t in ((1, 0.0), (nf + 1, nf / fps)):
        oc.time = t; oc.keyframe_insert('time', frame=f)
    for fc in (o.animation_data.action.fcurves if o.animation_data and o.animation_data.action else []):
        for k in fc.keyframe_points: k.interpolation = 'LINEAR'
    o.location = (-200, -200, 0)
    m, N, L = nuevo("mar")
    out = N.new('ShaderNodeOutputMaterial'); bs = N.new('ShaderNodeBsdfPrincipled')
    bs.inputs['Base Color'].default_value = lin('#1d4f63'); bs.inputs['Roughness'].default_value = 0.04
    bs.inputs['Transmission Weight'].default_value = 0.3; bs.inputs['IOR'].default_value = 1.33
    # espuma en las crestas: donde la normal se inclina mucho
    geo = N.new('ShaderNodeNewGeometry'); sz = N.new('ShaderNodeSeparateXYZ'); L.new(geo.outputs['Normal'], sz.inputs['Vector'])
    es = N.new('ShaderNodeMapRange'); es.inputs['From Min'].default_value = 0.93; es.inputs['From Max'].default_value = 0.8
    L.new(sz.outputs['Z'], es.inputs['Value'])
    mx = N.new('ShaderNodeMixRGB'); mx.inputs['Color1'].default_value = lin('#1d4f63'); mx.inputs['Color2'].default_value = lin('#e8eef0')
    L.new(es.outputs['Result'], mx.inputs['Fac']); L.new(mx.outputs['Color'], bs.inputs['Base Color'])
    L.new(bs.outputs[0], out.inputs['Surface']); o.data.materials.append(m)
    if RIO:   # agua clara de río y su fondo de barro: debajo se adivina el tanque
        bs.inputs['Transmission Weight'].default_value = 0.9; bs.inputs['Roughness'].default_value = 0.06
        mx.inputs['Color1'].default_value = lin('#2f5a4a')
        bpy.ops.mesh.primitive_plane_add(size=600, location=(0, 0, -RIO - 0.05)); fondo = bpy.context.active_object; fondo.name = "lecho"
        mf, Nf, Lf = nuevo("lecho"); of = Nf.new('ShaderNodeOutputMaterial'); bf = Nf.new('ShaderNodeBsdfPrincipled')
        bf.inputs['Base Color'].default_value = lin('#4a3f2e'); bf.inputs['Roughness'].default_value = 0.9
        Lf.new(bf.outputs[0], of.inputs['Surface']); fondo.data.materials.append(mf)
    return o

def construir(sc, mundo, nf, fps, lado_camara=-1, semilla=3):
    random.seed(semilla)
    if mundo == "desierto": desierto(sc, lado_camara)
    elif mundo == "nieve": nieve(sc, lado_camara)
    elif mundo == "agua": agua(sc, nf, fps, lado_camara)
    elif mundo == "ruinas":
        import ruinas; ruinas.construir(sc, lado_camara, semilla + 4)
    else: bosque.construir(sc, lado_camara, semilla)
    return mundo if mundo in NOMBRES else "bosque"

# el color del polvo y del barro de cada mundo
POLVO = {"bosque": '#a38a66', "desierto": '#cdb08a', "nieve": '#e6ebef', "agua": '#e8eef0', "ruinas": '#8f8478'}
