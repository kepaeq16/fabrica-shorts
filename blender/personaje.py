# El muñeco de la casa: un soldadito de juguete de plástico, cabezón, casco grande y ojos redondos.
# Original del canal (sin insignias ni nación). Mira a +X, arriba +Z. Se usa desde las escenas:
#   import personaje; personaje.soldadito("nombre", pose="sentado", mats=personaje.plastico(...), alto=1.75)
# Poses: firmes, senala, prismaticos, sentado, volante (conductor), cargando (con un proyectil en brazos)
import bpy, bmesh, math
from mathutils import Vector, Matrix

def _lin(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c) + (1.0,)

def _mat(nombre, color, rug=0.38, metal=0.0, ss=0.12):
    m = bpy.data.materials.get(nombre)
    if m: return m
    m = bpy.data.materials.new(nombre); m.use_nodes = True
    b = m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value = _lin(color); b.inputs['Roughness'].default_value = rug
    b.inputs['Metallic'].default_value = metal
    if ss:
        b.inputs['Subsurface Weight'].default_value = ss; b.inputs['Subsurface Radius'].default_value = (0.05, 0.05, 0.03)
        b.inputs['Subsurface Scale'].default_value = 0.05
    return m

def plastico(principal='#5f8f2c', oscuro='#4a7322', nombre='verde'):
    """Juego de materiales de plástico: cuerpo, piezas oscuras, ojos, pupilas, latón."""
    return {'cuerpo': _mat(f'pl_{nombre}', principal), 'oscuro': _mat(f'pl_{nombre}_osc', oscuro),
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

def soldadito(nombre, pose='firmes', mats=None, alto=1.75, peana=None, loc=(0, 0, 0), giro=0.0, coleccion=None):
    """Devuelve un vacío con el muñeco colgado. Sentado: el origen está en el asiento (bajo los muslos)."""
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
    manos = {'firmes': {1: V(0.06, 0.34, 0.72), -1: V(0.06, -0.34, 0.72)},
             'senala': {-1: V(0.32, -0.46, 1.68), 1: V(0.08, 0.36, 0.72)},
             'prismaticos': {1: V(0.36, 0.1, 1.36), -1: V(0.36, -0.1, 1.36)},
             'sentado': {1: V(0.3, 0.3, 0.8), -1: V(0.3, -0.3, 0.8)},
             'volante': {1: V(0.46, 0.2, 0.98), -1: V(0.46, -0.2, 0.98)},
             'cargando': {1: V(0.4, 0.17, 0.98), -1: V(0.4, -0.17, 0.98)}}[pose]
    for s in (-1, 1):
        codo = (hom[s] + manos[s]) / 2 + V(-0.04, s * 0.05, -0.04)
        _tubo(C, hom[s], codo, 0.078); _esfera(C, codo, 0.078); _tubo(C, codo, manos[s], 0.075)
        _esfera(C, hom[s], 0.085); _esfera(C, manos[s], 0.088)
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
    for k, bm in piezas.items():
        if not bm.verts: bm.free(); continue
        me = bpy.data.meshes.new(f"{nombre}_{k}"); bm.to_mesh(me); bm.free()
        for p in me.polygons: p.use_smooth = True
        me.materials.append(mats[k])
        ob = bpy.data.objects.new(f"{nombre}_{k}", me); col.objects.link(ob); ob.parent = raiz
        if sentado: ob.location = (0, 0, -0.55)
    raiz.scale = (alto / 1.88,) * 3; raiz.location = loc; raiz.rotation_euler = (0, 0, giro)
    return raiz
