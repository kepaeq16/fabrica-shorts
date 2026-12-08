# El muñeco de la casa: un soldadito de juguete de plástico, cabezón, casco grande y ojos redondos.
# Original del canal (sin insignias ni nación). Mira a +X, arriba +Z. Se usa desde las escenas:
#   import personaje; personaje.soldadito("nombre", pose="sentado", mats=personaje.plastico(...), alto=1.75)
# Poses: firmes, senala, prismaticos, sentado, volante (conductor), cargando (con un proyectil en brazos)
import bpy, bmesh, math
from mathutils import Vector, Matrix

def _lin(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c) + (1.0,)

def _mat(nombre, color, rug=0.38, metal=0.0, ss=0.12, capa=0.0):
    m = bpy.data.materials.get(nombre)
    if m: return m
    m = bpy.data.materials.new(nombre); m.use_nodes = True
    b = m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value = _lin(color); b.inputs['Roughness'].default_value = rug
    b.inputs['Metallic'].default_value = metal
    if capa: b.inputs['Coat Weight'].default_value = capa; b.inputs['Coat Roughness'].default_value = 0.12   # brillo de juguete
    if ss:
        b.inputs['Subsurface Weight'].default_value = ss; b.inputs['Subsurface Radius'].default_value = (0.05, 0.05, 0.03)
        b.inputs['Subsurface Scale'].default_value = 0.05
    return m

def plastico(principal='#6aa62e', oscuro='#4f8024', nombre='verde'):
    """Juego de materiales de plástico: cuerpo, piezas oscuras, ojos, pupilas, latón."""
    return {'cuerpo': _mat(f'pl_{nombre}', principal, 0.3, capa=0.45), 'oscuro': _mat(f'pl_{nombre}_osc', oscuro, 0.34, capa=0.35),
            'blanco': _mat('pl_ojo', '#f4f1e6', 0.25, ss=0), 'negro': _mat('pl_pupila', '#1b1d1a', 0.2, ss=0),
            'laton': _mat('pl_laton', '#c39a45', 0.3, 1.0, 0), 'acero': _mat('pl_acero', '#3a3d40', 0.4, 0.8, 0)}

def esmerilado():
    """Versión de cristal esmerilado (para los planos de rayos X): todas las piezas del mismo cristal, pupilas oscuras."""
    m = bpy.data.materials.get('cristal_muneco')
    if not m:
        m = bpy.data.materials.new('cristal_muneco'); m.use_nodes = True
        b = m.node_tree.nodes.get('Principled BSDF')
        b.inputs['Base Color'].default_value = (0.92, 0.96, 1.0, 1); b.inputs['Roughness'].default_value = 0.4
        b.inputs['Transmission Weight'].default_value = 0.85; b.inputs['IOR'].default_value = 1.4
        b.inputs['Emission Color'].default_value = (0.75, 0.88, 1.0, 1); b.inputs['Emission Strength'].default_value = 0.3
    osc = _mat('cristal_pupila', '#2a3440', 0.3, ss=0)
    return {'cuerpo': m, 'oscuro': m, 'blanco': m, 'negro': osc, 'laton': m, 'acero': m}

# ---------------------------------------------------------------- piezas
def _esfera(bm, c, r, esc=(1, 1, 1), media=False):
    M = Matrix.Translation(c) @ Matrix.Diagonal(Vector((r * esc[0], r * esc[1], r * esc[2], 1)))
    g = bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=18, radius=1, matrix=M)
    if media:
        quita = [v for v in g['verts'] if (v.co.z - c.z) < -1e-4]
        bmesh.ops.delete(bm, geom=quita, context='VERTS')

def _tubo(bm, a, b, r1, r2=None, seg=24):
    a, b = Vector(a), Vector(b); d = b - a; L = d.length
    q = d.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
    M = Matrix.Translation((a + b) / 2) @ q
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r1, radius2=r2 if r2 is not None else r1, depth=L, matrix=M)

def _caja(bm, c, s, bisel=0.02):
    g = bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Translation(c) @ Matrix.Diagonal(Vector((s[0], s[1], s[2], 1))))
    if bisel:
        bmesh.ops.bevel(bm, geom=[e for e in bm.edges if all(v in g['verts'] for v in e.verts)], offset=bisel, segments=2, affect='EDGES')

POSES = ('firmes', 'senala', 'prismaticos', 'sentado', 'volante', 'cargando')
_V = Vector
# dónde van las manos (-1: la derecha del muñeco, la que señala; 1: la izquierda), en su sistema: mira a +X, de 1,88 m
MANOS = {'firmes': {1: _V((0.06, 0.34, 0.72)), -1: _V((0.06, -0.34, 0.72))},
         'senala': {-1: _V((0.32, -0.46, 1.68)), 1: _V((0.08, 0.36, 0.72))},
         'prismaticos': {1: _V((0.36, 0.1, 1.36)), -1: _V((0.36, -0.1, 1.36))},
         'sentado': {1: _V((0.3, 0.3, 0.8)), -1: _V((0.3, -0.3, 0.8))},
         'volante': {1: _V((0.46, 0.2, 0.98)), -1: _V((0.46, -0.2, 0.98))},
         'cargando': {1: _V((0.4, 0.17, 0.98)), -1: _V((0.4, -0.17, 0.98))},
         # gestos para el muñeco animable (actuar)
         'saluda': {-1: _V((0.05, -0.62, 1.62)), 1: _V((0.06, 0.34, 0.72))},
         'presenta': {-1: _V((0.38, -0.62, 1.12)), 1: _V((0.06, 0.34, 0.72))},
         'jarras': {-1: _V((0.12, -0.36, 0.78)), 1: _V((0.12, 0.36, 0.78))},
         'arriba': {-1: _V((0.1, -0.42, 1.78)), 1: _V((0.1, 0.42, 1.78))},
         'saludo_militar': {-1: _V((0.2, -0.16, 1.5)), 1: _V((0.06, 0.34, 0.72))},
         'piensa': {-1: _V((0.28, -0.06, 1.3)), 1: _V((0.18, 0.2, 0.86))}}
HOMBRO = {1: _V((0, 0.3, 1.08)), -1: _V((0, -0.3, 1.08))}

def soldadito(nombre, pose='firmes', mats=None, alto=1.75, peana=None, loc=(0, 0, 0), giro=0.0, coleccion=None, animable=False):
    """Devuelve un vacío con el muñeco colgado. Sentado: el origen está en el asiento (bajo los muslos).
    animable (de pie): los dos brazos van aparte, colgados de un pivote en cada hombro, para moverlos con actuar()."""
    mats = mats or plastico()
    sentado = pose in ('sentado', 'volante', 'cargando')
    if peana is None: peana = not sentado
    piezas = {k: bmesh.new() for k in ('cuerpo', 'oscuro', 'blanco', 'negro', 'laton', 'acero')}
    C, O, B, N = piezas['cuerpo'], piezas['oscuro'], piezas['blanco'], piezas['negro']
    V = lambda x, y, z: Vector((x, y, z))
    # piernas y botas
    for s in (-1, 1):
        y = s * 0.12
        if sentado:
            _tubo(C, V(0, y, 0.66), V(0.46, y, 0.66), 0.11, 0.1)                                     # muslo
            _esfera(C, V(0.46, y, 0.66), 0.105)                                                      # rodilla
            _tubo(C, V(0.46, y, 0.66), V(0.48, y, 0.2), 0.1, 0.095)                                  # pierna
            _caja(O, V(0.54, y, 0.12), (0.28, 0.17, 0.13))                                           # bota
        else:
            _tubo(C, V(0, y, 0.16), V(0, y, 0.68), 0.1, 0.11)
            _caja(O, V(0.05, y, 0.1), (0.28, 0.17, 0.13))
    if peana: _tubo(O, V(0, 0, -0.0), V(0, 0, 0.04), 0.44, 0.44, seg=9)
    # cuerpo, cinturón, mochila, cuello, cabeza, casco
    _tubo(C, V(0, 0, 0.6), V(0, 0, 1.18), 0.24, 0.27)
    _esfera(C, V(0, 0, 1.17), 0.27, (1, 1, 0.35))                                                    # hombros redondos
    _tubo(O, V(0, 0, 0.63), V(0, 0, 0.7), 0.28)                                                      # cinturón
    _caja(O, V(0.27, 0, 0.665), (0.05, 0.1, 0.08), 0.01)                                             # hebilla
    _caja(O, V(-0.28, 0, 0.92), (0.15, 0.3, 0.3), 0.03)                                              # mochila
    _tubo(C, V(0, 0, 1.15), V(0, 0, 1.27), 0.09)
    _esfera(C, V(0, 0, 1.46), 0.29)
    _esfera(O, V(-0.02, 0, 1.5), 0.36, (1, 1, 0.9), media=True)                                      # casco
    _tubo(O, V(-0.02, 0, 1.49), V(-0.02, 0, 1.525), 0.41)                                            # ala
    for s in (-1, 1):
        _esfera(B, V(0.245, s * 0.11, 1.44), 0.085)
        _esfera(N, V(0.315, s * 0.11, 1.44), 0.045)
    # brazos: hombro → mano
    hom = {1: V(0, 0.3, 1.08), -1: V(0, -0.3, 1.08)}
    manos = MANOS[pose]
    animable = animable and not sentado
    if animable:   # los brazos en reposo (firmes), cada uno en su malla y con el hombro en el origen
        manos = MANOS['firmes']; piezas['brazo-1'] = bmesh.new(); piezas['brazo1'] = bmesh.new()
    for s in (-1, 1):
        D = piezas[f'brazo{s}'] if animable else C
        h0 = V(0, 0, 0) if animable else hom[s]; m0 = manos[s] - hom[s] + h0
        codo = (h0 + m0) / 2 + V(-0.04, s * 0.05, -0.04)
        _tubo(D, h0, codo, 0.078); _esfera(D, codo, 0.078); _tubo(D, codo, m0, 0.075)
        _esfera(D, h0, 0.085); _esfera(D, m0, 0.088)
    if pose == 'prismaticos':
        for s in (-1, 1): _tubo(N, V(0.36, s * 0.07, 1.44), V(0.58, s * 0.07, 1.44), 0.055)
    if pose == 'volante':
        for s in (-1, 1): _tubo(piezas['acero'], V(0.46, s * 0.2, 0.7), V(0.46, s * 0.2, 1.08), 0.03)
    if pose == 'cargando':
        _tubo(piezas['laton'], V(0.22, 0, 1.0), V(0.8, 0, 1.0), 0.075)
        _tubo(piezas['acero'], V(0.8, 0, 1.0), V(1.05, 0, 1.0), 0.075, 0.03)
    # a mallas
    raiz = bpy.data.objects.new(nombre, None)
    col = coleccion or bpy.context.scene.collection
    col.objects.link(raiz)
    pivotes = {}
    if animable:
        for s in (-1, 1):
            pv = bpy.data.objects.new(f"{nombre}_hombro{s}", None); col.objects.link(pv); pv.parent = raiz
            pv.location = hom[s]; pv.rotation_mode = 'QUATERNION'; pivotes[f'brazo{s}'] = pv
            raiz[f'hombro{s}'] = pv.name
    for k, bm in piezas.items():
        if not bm.verts: bm.free(); continue
        me = bpy.data.meshes.new(f"{nombre}_{k}"); bm.to_mesh(me); bm.free()
        for p in me.polygons: p.use_smooth = True
        me.materials.append(mats['cuerpo' if k.startswith('brazo') else k])
        ob = bpy.data.objects.new(f"{nombre}_{k}", me); col.objects.link(ob); ob.parent = pivotes.get(k, raiz)
        if sentado: ob.location = (0, 0, -0.55)
    raiz.scale = (alto / 1.88,) * 3; raiz.location = loc; raiz.rotation_euler = (0, 0, giro)
    return raiz


def _q_brazo(s, pose):
    """El giro del hombro s que lleva el brazo de firmes a la mano de esa pose."""
    a = (MANOS['firmes'][s] - HOMBRO[s]).normalized(); b = (MANOS[pose][s] - HOMBRO[s]).normalized()
    return a.rotation_difference(b)

def actuar(raiz, acciones, fps, nf, mira_a=None):
    """Mueve un soldadito animable. acciones: [{"t": s, "hace": gesto, ...}] en orden; gestos:
      una pose de MANOS (senala, saluda, presenta, jarras, arriba, saludo_militar, piensa, firmes): los brazos van a ella
        en 0,3 s; «saluda» además agita la mano; «arriba» da saltitos (celebrar)
      salta: un salto en el sitio · mira: {"a": [x, y]} o "camara" gira el cuerpo hacia ese punto en 0,4 s
      camina: {"a": [x, y], "dur": s} anda hasta ahí (a saltitos, como un juguete) mirando hacia donde va
    mira_a: función que da el punto (x, y) de «camara» en el fotograma f."""
    from mathutils import Quaternion
    piv = {s: bpy.data.objects[raiz[f'hombro{s}']] for s in (-1, 1)}
    claves = {s: [(1, Quaternion())] for s in (-1, 1)}
    loc = [(1, raiz.location.copy())]; giros = [(1, raiz.rotation_euler.z)]; saltos = []
    F = lambda t: max(1, int(round(t * fps)) + 1)
    pose_actual = 'firmes'
    for a in acciones:
        f = F(float(a.get("t", 0))); h = a.get("hace", "firmes")
        if h in MANOS:
            for s in (-1, 1):
                claves[s].append((f, claves[s][-1][1])); claves[s].append((f + int(0.3 * fps), _q_brazo(s, h)))
            if h == 'saluda':      # agitar la mano: va y viene alrededor de la pose
                q = _q_brazo(-1, h); eje = (MANOS[h][-1] - HOMBRO[-1]).normalized().cross(Vector((1, 0, 0))).normalized()
                for k in range(6):
                    claves[-1].append((f + int(0.3 * fps) + 5 * (k + 1), Quaternion(eje, 0.35 if k % 2 == 0 else -0.35) @ q))
                claves[-1].append((f + int(0.3 * fps) + 35, q))
            if h == 'arriba':
                for k in range(3): saltos.append(f + 4 + k * 12)
            pose_actual = h
        elif h == 'salta':
            saltos.append(f)
        elif h == 'mira':
            x0, y0 = loc[-1][1].x, loc[-1][1].y
            dx, dy = (mira_a(f) if a.get("a") == "camara" and mira_a else a.get("a", [x0 + 1, y0]))[:2]
            ang = math.atan2(dy - y0, dx - x0)
            prev = giros[-1][1]; ang = prev + ((ang - prev + math.pi) % (2 * math.pi) - math.pi)
            giros.append((f, prev)); giros.append((f + int(0.4 * fps), ang))
        elif h == 'camina':
            dest = Vector((a["a"][0], a["a"][1], loc[-1][1].z)); dur = float(a.get("dur", 1.2)); f1 = f + int(dur * fps)
            prev = giros[-1][1]; ang = math.atan2(dest.y - loc[-1][1].y, dest.x - loc[-1][1].x)
            ang = prev + ((ang - prev + math.pi) % (2 * math.pi) - math.pi)
            giros.append((f, prev)); giros.append((f + 6, ang))
            loc.append((f, loc[-1][1].copy())); loc.append((f1, dest))
            for k in range(f, f1, 7): saltos.append(-k)          # pasitos: saltos pequeños
    for s in (-1, 1):
        for f, q in claves[s]:
            if f <= nf + 1: piv[s].rotation_quaternion = q; piv[s].keyframe_insert('rotation_quaternion', frame=f)
    for f, p in loc:
        raiz.location = p; raiz.keyframe_insert('location', frame=f)
    for f, g in giros:
        raiz.rotation_euler.z = g; raiz.keyframe_insert('rotation_euler', index=2, frame=f)
    # saltos en delta_location (no pisan el camino): grandes (salta, arriba) o pasitos (negativos)
    e = raiz.scale.z; raiz.delta_location = (0, 0, 0); raiz.keyframe_insert('delta_location', index=2, frame=1)
    for f in sorted(saltos, key=abs):
        alto, d = (0.07 * e, 3) if f < 0 else (0.35 * e, 5); f = abs(f)
        for ff, z in ((f, 0.0), (f + d, alto), (f + 2 * d, 0.0)):
            raiz.delta_location = (0, 0, z); raiz.keyframe_insert('delta_location', index=2, frame=ff)
    raiz.delta_location = (0, 0, 0)

def mano(raiz, s=-1):
    """Dónde está ahora la mano s (la punta del brazo), en el mundo: para las anclas de la infografía."""
    pv = bpy.data.objects[raiz[f'hombro{s}']]
    return pv.matrix_world @ (MANOS['firmes'][s] - HOMBRO[s])
