# El mundo de las ruinas: un pueblo de ladrillo destrozado por la guerra, al atardecer. Casas de dos y tres pisos sin
# tejado, con los huecos de las ventanas, el borde de arriba roto y los forjados caídos; montones de cascotes al pie de
# cada muro, vigas quemadas, postes de telégrafo torcidos y una calle empedrada a lo largo de X (y = 0), como los demás.
# Todo se construye aquí (muros por columnas de celdas, cascotes como instancias) con texturas CC0 de Poly Haven
# (ladrillo, yeso, empedrado; las baja descargar.py) y, si faltan, colores lisos. Del lado de la cámara (y < 0) solo
# quedan muros bajos cerca: la cámara nunca se queda detrás de una pared.
import bpy, bmesh, math, os, random
from mathutils import Vector, Matrix
from comun import lin, nuevo, paso
import bosque, mundos

PH = bosque.PH
CELDA = 0.5          # el ancho de una columna de muro (m)
PISO = 3.0           # el alto de un piso (m)


# ---------------------------------------------------------------- materiales
def _tex(N, L, vec, papel, clave, no_color):
    for e in ("jpg", "png"):
        r = f"{PH}/{papel}/{clave}.{e}"
        if os.path.exists(r):
            t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(r); t.projection = 'BOX'; t.projection_blend = 0.3
            if no_color: t.image.colorspace_settings.name = 'Non-Color'
            L.new(vec, t.inputs['Vector']); return t.outputs['Color']
    return None


def mat_muro():
    """Ladrillo y, a manchas, yeso desconchado; hollín a manchas. Proyección en caja: vale para cualquier muro."""
    m, N, L = nuevo("muro")
    out = N.new('ShaderNodeOutputMaterial'); bs = N.new('ShaderNodeBsdfPrincipled'); tc = N.new('ShaderNodeTexCoord')
    def mapa(metros):
        mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / metros,) * 3
        L.new(tc.outputs['Object'], mp.inputs['Vector']); return mp.outputs['Vector']
    vl, vy = mapa(2.2), mapa(3.0)
    la = _tex(N, L, vl, "ruinas_ladrillo", "diff", False); ya = _tex(N, L, vy, "ruinas_yeso", "diff", False)
    if la is None:
        c = N.new('ShaderNodeRGB'); c.outputs[0].default_value = lin('#8a4b38'); la = c.outputs[0]
    if ya is None:
        c = N.new('ShaderNodeRGB'); c.outputs[0].default_value = lin('#b5a48d'); ya = c.outputs[0]
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 0.35; nz.inputs['Detail'].default_value = 6
    L.new(tc.outputs['Object'], nz.inputs['Vector'])
    yeso = N.new('ShaderNodeMapRange'); yeso.inputs['From Min'].default_value = 0.52; yeso.inputs['From Max'].default_value = 0.56
    L.new(nz.outputs['Fac'], yeso.inputs['Value'])
    mx = N.new('ShaderNodeMixRGB'); L.new(yeso.outputs['Result'], mx.inputs['Fac']); L.new(la, mx.inputs['Color1']); L.new(ya, mx.inputs['Color2'])
    # hollín: manchas grandes y oscuras, más arriba que abajo (el fuego sube)
    nh = N.new('ShaderNodeTexNoise'); nh.inputs['Scale'].default_value = 0.18; nh.inputs['Detail'].default_value = 4
    L.new(tc.outputs['Object'], nh.inputs['Vector'])
    hr = N.new('ShaderNodeMapRange'); hr.inputs['From Min'].default_value = 0.45; hr.inputs['From Max'].default_value = 0.7
    hr.inputs['To Max'].default_value = 0.75; L.new(nh.outputs['Fac'], hr.inputs['Value'])
    ho = N.new('ShaderNodeMixRGB'); ho.blend_type = 'MULTIPLY'; ho.inputs['Color2'].default_value = lin('#2b2622')
    L.new(hr.outputs['Result'], ho.inputs['Fac']); L.new(mx.outputs['Color'], ho.inputs['Color1'])
    hs = N.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value = 0.8; hs.inputs['Value'].default_value = 0.9
    L.new(ho.outputs['Color'], hs.inputs['Color']); L.new(hs.outputs['Color'], bs.inputs['Base Color'])
    bs.inputs['Roughness'].default_value = 0.92
    nl = _tex(N, L, vl, "ruinas_ladrillo", "nor", True)
    if nl is not None:
        nm = N.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = 1.3
        L.new(nl, nm.inputs['Color']); L.new(nm.outputs['Normal'], bs.inputs['Normal'])
    L.new(bs.outputs[0], out.inputs['Surface'])
    return m


# ---------------------------------------------------------------- una casa en ruinas
def _caja(bm, c, tam, giro=0.0):
    M = Matrix.Translation(c) @ Matrix.Rotation(giro, 4, 'Z') @ Matrix.Diagonal((tam[0], tam[1], tam[2], 1))
    bmesh.ops.create_cube(bm, size=1.0, matrix=M)


def _perfil(n, alto, dano):
    """El borde de arriba de un muro: casi todo a su altura, con uno o dos mordiscos grandes (donde dio el obús) y el
    borde desigual de ladrillo a ladrillo, nunca en escalones de torre."""
    largo = n * CELDA; tops = [alto] * n
    mordiscos = [(random.uniform(0.1, 0.9) * largo, random.uniform(1.5, 4.5), random.uniform(0.35, 0.95) * dano)
                 for _ in range(random.choice((1, 1, 2, 2, 3)))]
    general = alto * dano * random.uniform(0.0, 0.35)          # todo el muro algo más bajo (el piso de arriba se cayó)
    for i in range(n):
        x = (i + 0.5) * CELDA; baja = general
        for c, w, d in mordiscos:
            u = max(0.0, 1 - abs(x - c) / w); baja = max(baja, general + d * alto * u ** 0.8)
        h = alto - baja + random.uniform(-0.18, 0.18)
        tops.append(None); tops[i] = max(0.35, round(h / 0.25) * 0.25)
    return tops[:n]


def _muro(bm, p0, d, largo, alto, grosor, pisos, dano, ventanas=True, puerta=None):
    """Un muro de p0 en la dirección d (vector unitario en XY), por columnas de CELDA: cada columna es una o varias
    cajas, cortadas por los huecos de las ventanas."""
    n = max(2, round(largo / CELDA)); tops = _perfil(n, alto, dano); giro = math.atan2(d.y, d.x)
    paso_v = random.choice((4, 5, 6))       # una ventana cada tantas columnas
    for i in range(n):
        x = (i + 0.5) * CELDA; c = p0 + d * x
        borde = i < 2 or i >= n - 2
        huecos = []
        if ventanas and not borde and (i % paso_v) in (paso_v // 2, paso_v // 2 + 1):
            for p in range(pisos):
                if p == 0 and puerta is None: huecos.append((p * PISO + 0.9, p * PISO + 2.3))
                elif p > 0: huecos.append((p * PISO + 0.9, p * PISO + 2.4))
        if puerta is not None and not borde and abs(i - puerta) <= 1: huecos.append((0.0, 2.4))
        z = 0.0
        for (a, b) in sorted(huecos) + [(tops[i], tops[i])]:
            b_ = min(a, tops[i])
            if b_ - z > 0.05: _caja(bm, Vector((c.x, c.y, (z + b_) / 2)), (CELDA * 1.001, grosor, b_ - z), giro)
            z = max(z, b)
            if z >= tops[i]: break


def casa(sc, mat, x, y, ancho, fondo, pisos, dano, frente_y, giro=0.0, nombre="casa"):
    """Una casa: cuatro muros, forjados rotos y alguna viga quemada. frente_y: hacia dónde mira la fachada (±1)."""
    bm = bmesh.new(); alto = pisos * PISO + 0.6; g = 0.45
    esq = [Vector((-ancho / 2, -fondo / 2, 0)), Vector((ancho / 2, -fondo / 2, 0)), Vector((ancho / 2, fondo / 2, 0)), Vector((-ancho / 2, fondo / 2, 0))]
    for k in range(4):
        a, b = esq[k], esq[(k + 1) % 4]; d = (b - a).normalized(); largo = (b - a).length
        fachada = (k == 0 and frente_y < 0) or (k == 2 and frente_y > 0)
        puerta = (round(largo / CELDA) // 2 + random.randint(-3, 3)) if fachada and random.random() < 0.7 else None
        # el muro de atrás, más entero; la fachada, más rota (le dio de lleno)
        _muro(bm, a + d * 0.0, d, largo, alto, g, pisos, min(0.95, dano * (1.2 if fachada else 0.8)), puerta=puerta)
    # forjados: losas por trozos, con agujeros grandes; alguno vencido, colgando en diagonal
    for p in range(1, pisos):
        for i in range(int(ancho / 1.5)):
            for j in range(int(fondo / 1.5)):
                if random.random() < 0.45 + dano * 0.3: continue
                cx = -ancho / 2 + (i + 0.5) * 1.5; cy = -fondo / 2 + (j + 0.5) * 1.5
                _caja(bm, Vector((cx, cy, p * PISO)), (1.52, 1.52, 0.22))
    me = bpy.data.meshes.new(nombre); bm.to_mesh(me); bm.free(); me.materials.append(mat)
    o = bpy.data.objects.new(nombre, me); sc.collection.objects.link(o)
    o.location = (x, y, 0); o.rotation_euler = (0, 0, giro)
    # vigas quemadas asomando
    vg = _mat_viga()
    for v in range(random.randint(1, 3)):
        bmv = bmesh.new(); lv = random.uniform(3, 5.5)
        _caja(bmv, Vector((0, 0, lv / 2)), (0.22, 0.22, lv)); mev = bpy.data.meshes.new("viga"); bmv.to_mesh(mev); bmv.free()
        mev.materials.append(vg); ov = bpy.data.objects.new("viga", mev); sc.collection.objects.link(ov)
        ov.parent = o; ov.location = (random.uniform(-ancho / 3, ancho / 3), random.uniform(-fondo / 3, fondo / 3), random.choice((0.0, PISO)))
        ov.rotation_euler = (random.uniform(-0.9, 0.9), random.uniform(-0.9, 0.9), random.uniform(0, 6.28))
    return o


_VIGA = []
def _mat_viga():
    if not _VIGA:
        m, N, L = nuevo("viga_quemada"); out = N.new('ShaderNodeOutputMaterial'); bs = N.new('ShaderNodeBsdfPrincipled')
        nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 9
        cr = N.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color = lin('#0d0b0a'); cr.color_ramp.elements[1].color = lin('#3b2e24')
        L.new(nz.outputs['Fac'], cr.inputs['Fac']); L.new(cr.outputs['Color'], bs.inputs['Base Color'])
        bs.inputs['Roughness'].default_value = 0.95; L.new(bs.outputs[0], out.inputs['Surface']); _VIGA.append(m)
    return _VIGA[0]


# ---------------------------------------------------------------- cascotes
def _trozos(mat):
    """Una docena de trozos de ladrillo y de hormigón (cajas deformadas), en una colección fuera de la escena."""
    col = bpy.data.collections.new("cascotes"); hormigon = _mat_hormigon(); res = []
    for k in range(14):
        bm = bmesh.new(); s = random.uniform(0.12, 0.55)
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Diagonal((s * random.uniform(0.8, 1.8), s * random.uniform(0.6, 1.2), s * random.uniform(0.4, 0.9), 1)))
        for v in bm.verts: v.co += Vector((random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(-1, 1))) * s * 0.18
        me = bpy.data.meshes.new(f"trozo{k}"); bm.to_mesh(me); bm.free(); me.materials.append(mat if k % 3 else hormigon)
        o = bpy.data.objects.new(f"trozo{k}", me); col.objects.link(o)
        c = bpy.data.collections.new(f"trozo{k}"); c.objects.link(o); res.append(c)
    return res


def _mat_hormigon():
    m, N, L = nuevo("hormigon"); out = N.new('ShaderNodeOutputMaterial'); bs = N.new('ShaderNodeBsdfPrincipled')
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 14
    cr = N.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color = lin('#6f6a63'); cr.color_ramp.elements[1].color = lin('#a59d92')
    L.new(nz.outputs['Fac'], cr.inputs['Fac']); L.new(cr.outputs['Color'], bs.inputs['Base Color'])
    bs.inputs['Roughness'].default_value = 0.9; L.new(bs.outputs[0], out.inputs['Surface']); return m


def _monton(sc, trozos, base_mat, c, r, alto, n):
    """Un montón de cascotes: un túmulo de tierra y escombro, y encima muchos trozos sueltos."""
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=1, location=(c.x, c.y, -alto * 0.15))
    t = bpy.context.active_object; t.name = "monton"; t.scale = (r, r * random.uniform(0.7, 1.1), alto)
    for v in t.data.vertices: v.co *= random.uniform(0.85, 1.12)
    for p in t.data.polygons: p.use_smooth = True
    t.data.materials.append(base_mat)
    for i in range(n):
        a = random.uniform(0, 6.283); d = r * math.sqrt(random.random()) * 0.95
        x, y = c.x + d * math.cos(a), c.y + d * math.sin(a) * 0.9
        z = max(0.0, alto * (1 - (d / r) ** 2)) * 0.85
        e = bpy.data.objects.new("cascote", None); e.instance_type = 'COLLECTION'; e.instance_collection = random.choice(trozos)
        sc.collection.objects.link(e); e.location = (x, y, z); e.scale = (random.uniform(0.6, 1.5),) * 3
        e.rotation_euler = (random.uniform(-0.6, 0.6), random.uniform(-0.6, 0.6), random.uniform(0, 6.28))


def _mat_escombro():
    m, N, L = nuevo("escombro"); out = N.new('ShaderNodeOutputMaterial'); bs = N.new('ShaderNodeBsdfPrincipled')
    tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / 2.5,) * 3
    L.new(tc.outputs['Object'], mp.inputs['Vector'])
    d = _tex(N, L, mp.outputs['Vector'], "ruinas_suelo", "diff", False)
    if d is None:
        c = N.new('ShaderNodeRGB'); c.outputs[0].default_value = lin('#6d6157'); d = c.outputs[0]
    hs = N.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value = 0.6; hs.inputs['Value'].default_value = 0.85
    L.new(d, hs.inputs['Color']); L.new(hs.outputs['Color'], bs.inputs['Base Color']); bs.inputs['Roughness'].default_value = 0.95
    L.new(bs.outputs[0], out.inputs['Surface']); return m


def _poste(sc, x, y, inclina):
    bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=0.13, depth=8.5, location=(x, y, 4.0))
    p = bpy.context.active_object; p.name = "poste"; p.rotation_euler = (inclina[0], inclina[1], 0)
    p.data.materials.append(_mat_viga())
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 3.7)); tr = bpy.context.active_object; tr.name = "travesano"
    tr.scale = (0.12, 1.6, 0.12); tr.parent = p; tr.data.materials.append(_mat_viga())


# ---------------------------------------------------------------- el pueblo
def construir(sc, lado_camara=-1, semilla=7):
    random.seed(semilla); paso('ruinas')
    # tarde soleada y algo brumosa: el sol bajo y de frente-izquierda, del lado de la cámara (y < 0), para que la cara
    # del tanque que se ve quede iluminada y su sombra caiga detrás de él; el cielo, el mismo del bosque (con sol)
    bosque.cielo(sc, rot_hdri=150, fuerza=1.0, sol_rot=(64, 0, 34), sol_energia=4.2, hdr="/trabajo/cielo_ruinas.hdr",
                 sol_color=(1.0, 0.95, 0.88))
    # la calle es ancha (de fachada a fachada): la cámara nunca queda en el borde donde cambia el suelo
    mundos._suelo("suelo_ruinas", "ruinas_suelo", "ruinas_calle", '#6d6157', '#5b554e', tinte=(0.75, 0.9), rodera='#3a322b', camino=10.5)
    mat = mat_muro(); esc = _mat_escombro(); trozos = _trozos(mat)
    # la acera de enfrente (y > 0): una fila de casas casi seguida; detrás, otra más lejos
    for fila_y, prob in ((9.5, 1.0), (24.0, 0.8)):
        x = -80.0
        while x < 110:
            ancho = random.uniform(7, 12); fondo = random.uniform(7, 10)
            if random.random() < prob and not (-4 < x < 4 and fila_y < 10 and random.random() < 0.3):
                casa(sc, mat, x + ancho / 2, fila_y + fondo / 2, ancho, fondo, random.choice((2, 2, 3)), random.uniform(0.35, 0.8), -1,
                     giro=random.uniform(-0.04, 0.04))
                for _ in range(random.randint(1, 2)):
                    _monton(sc, trozos, esc, Vector((x + random.uniform(0, ancho), fila_y - random.uniform(0.3, 1.8), 0)),
                            random.uniform(1.6, 3.6), random.uniform(0.6, 1.6), 90)
            x += ancho + random.uniform(0.3, 3.5)
    # del lado de la cámara: lejos, casas enteras (se ven en los planos de frente y desde arriba); cerca, solo muros bajos
    x = -80.0
    while x < 110:
        ancho = random.uniform(7, 12); fondo = random.uniform(7, 10)
        casa(sc, mat, x + ancho / 2, lado_camara * (26 + fondo / 2), ancho, fondo, random.choice((2, 3)), random.uniform(0.3, 0.7), 1)
        x += ancho + random.uniform(0.5, 4)
    x = -60.0
    while x < 90:
        if random.random() < 0.55:
            largo = random.uniform(3, 8); bm = bmesh.new()
            _muro(bm, Vector((0, 0, 0)), Vector((1, 0, 0)), largo, random.uniform(0.8, 1.6), 0.4, 1, 0.5, ventanas=False)
            me = bpy.data.meshes.new("murete"); bm.to_mesh(me); bm.free(); me.materials.append(mat)
            o = bpy.data.objects.new("murete", me); sc.collection.objects.link(o)
            o.location = (x, lado_camara * random.uniform(9.5, 16), 0); o.rotation_euler = (0, 0, random.uniform(-0.3, 0.3))
            _monton(sc, trozos, esc, Vector((x + largo / 2, lado_camara * random.uniform(8.5, 12), 0)), random.uniform(1.2, 2.5), random.uniform(0.4, 0.9), 50)
        x += random.uniform(6, 14)
    # cascotes sueltos por los bordes de la calle (nunca en el carril del tanque, |y| < 4)
    for i in range(900):
        y = random.choice((-1, 1)) * random.uniform(4.2, 9.5); xx = random.uniform(-70, 100)
        e = bpy.data.objects.new("cascote", None); e.instance_type = 'COLLECTION'; e.instance_collection = random.choice(trozos)
        sc.collection.objects.link(e); e.location = (xx, y, 0.03); e.scale = (random.uniform(0.4, 1.0),) * 3
        e.rotation_euler = (random.uniform(-0.5, 0.5), random.uniform(-0.5, 0.5), random.uniform(0, 6.28))
    # postes de telégrafo torcidos a lo largo de la acera de enfrente
    for xx in range(-60, 100, 22):
        _poste(sc, xx + random.uniform(-3, 3), 7.4, (random.uniform(-0.12, 0.12), random.uniform(-0.18, 0.18)))
    # piedras grandes de Poly Haven, si están (sin bidones: los de Poly Haven son modernos, con su pegatina de peligro)
    mundos._esparce(sc, ["boulder_01", "rock_09"], 30, 6.0, maximo=12, esc=(0.3, 0.8), lado_camara=lado_camara, hueco=0, alto=False, z=-0.1)


# ---------------------------------------------------------------- niebla (cualquier mundo)
def niebla(sc, x_c, densidad, clara, fps, color=(0.78, 0.72, 0.66)):
    """Una caja de niebla alrededor del tanque. clara = [t0, t1, densidad_final]: entre t0 y t1 se disipa hasta esa
    densidad (None: no cambia). Con sol de lado, los rayos se ven en el humo."""
    paso('niebla')
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x_c, 0, 12)); o = bpy.context.active_object; o.name = "niebla"
    o.scale = (150, 110, 24)
    m, N, L = nuevo("niebla"); out = N.new('ShaderNodeOutputMaterial'); pv = N.new('ShaderNodeVolumePrincipled')
    pv.inputs['Color'].default_value = color + (1.0,); pv.inputs['Anisotropy'].default_value = 0.35
    # más espesa abajo, a jirones
    tc = N.new('ShaderNodeTexCoord'); nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 2.2; nz.inputs['Detail'].default_value = 3
    L.new(tc.outputs['Generated'], nz.inputs['Vector'])
    sz = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'], sz.inputs['Vector'])
    caida = N.new('ShaderNodeMapRange'); caida.inputs['From Min'].default_value = 0.5; caida.inputs['From Max'].default_value = 0.0
    caida.inputs['To Min'].default_value = 0.2; caida.inputs['To Max'].default_value = 1.0; L.new(sz.outputs['Z'], caida.inputs['Value'])
    jir = N.new('ShaderNodeMapRange'); jir.inputs['From Min'].default_value = 0.3; jir.inputs['From Max'].default_value = 0.7
    jir.inputs['To Min'].default_value = 0.35; jir.inputs['To Max'].default_value = 1.3; L.new(nz.outputs['Fac'], jir.inputs['Value'])
    a = N.new('ShaderNodeMath'); a.operation = 'MULTIPLY'; L.new(caida.outputs['Result'], a.inputs[0]); L.new(jir.outputs['Result'], a.inputs[1])
    dn = N.new('ShaderNodeValue'); dn.outputs[0].default_value = densidad
    b = N.new('ShaderNodeMath'); b.operation = 'MULTIPLY'; L.new(a.outputs[0], b.inputs[0]); L.new(dn.outputs[0], b.inputs[1])
    L.new(b.outputs[0], pv.inputs['Density']); L.new(pv.outputs[0], out.inputs['Volume'])
    o.data.materials.append(m); o.visible_shadow = False
    if clara:
        t0, t1, fin = clara; v = dn.outputs[0]
        v.default_value = densidad; v.keyframe_insert('default_value', frame=int(t0 * fps) + 1)
        v.default_value = fin; v.keyframe_insert('default_value', frame=int(t1 * fps) + 1)
    return o
