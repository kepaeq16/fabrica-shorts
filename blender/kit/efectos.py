# Los efectos de la casa, hechos en la propia escena (sin vídeos de stock): el fogonazo del disparo con su luz, el humo,
# el anillo de polvo del suelo, el retroceso y el cabeceo del tanque, el temblor de la cámara y el polvo de la marcha.
import bpy, math, random
from mathutils import Vector
from comun import lin, nuevo

def _bola(nombre, mat, sub=3):
    me = bpy.data.meshes.new(nombre)
    import bmesh
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    me.materials.append(mat); ob = bpy.data.objects.new(nombre, me); bpy.context.scene.collection.objects.link(ob); return ob

def _clave_escala(ob, f, s):
    ob.scale = (s[0], s[1], s[2]) if isinstance(s, (tuple, list)) else (s, s, s); ob.keyframe_insert('scale', frame=f)

def _lineales(ob):
    ad = ob.animation_data
    if ad and ad.action:
        for fc in ad.action.fcurves:
            for k in fc.keyframe_points: k.interpolation = 'LINEAR'

# ---------------------------------------------------------------- humo y polvo: volúmenes que crecen y se desvanecen
def _mat_volumen(nombre, color, densidad):
    m, N, L = nuevo(nombre)
    o = N.new('ShaderNodeOutputMaterial'); v = N.new('ShaderNodeVolumePrincipled')
    v.inputs['Color'].default_value = lin(color); v.inputs['Anisotropy'].default_value = 0.3
    # borde blando y deshilachado: ruido · caída radial
    tc = N.new('ShaderNodeTexCoord'); nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 2.2; nz.inputs['Detail'].default_value = 6
    L.new(tc.outputs['Object'], nz.inputs['Vector'])
    ln = N.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'; L.new(tc.outputs['Object'], ln.inputs[0])
    cae = N.new('ShaderNodeMapRange'); cae.inputs['From Min'].default_value = 1.0; cae.inputs['From Max'].default_value = 0.35
    L.new(ln.outputs['Value'], cae.inputs['Value'])
    mz = N.new('ShaderNodeMath'); mz.operation = 'MULTIPLY'; L.new(nz.outputs['Fac'], mz.inputs[0]); L.new(cae.outputs['Result'], mz.inputs[1])
    dn = N.new('ShaderNodeMath'); dn.operation = 'MULTIPLY'; dn.inputs[1].default_value = densidad; dn.name = "densidad"
    L.new(mz.outputs[0], dn.inputs[0]); L.new(dn.outputs[0], v.inputs['Density'])
    L.new(v.outputs[0], o.inputs['Volume'])
    return m, dn

def bocanada(nombre, t0, fps, desde, hacia, r0, r1, vida, color='#c9c2b4', densidad=3.0, subir=0.6):
    """Una nube que nace en `desde` (radio r0) en t0 y en `vida` segundos va a `hacia` creciendo a r1 y desvaneciéndose."""
    m, dn = _mat_volumen(nombre, color, densidad)
    ob = _bola(nombre, m, 2); f0 = int(t0 * fps) + 1; f1 = f0 + max(2, int(vida * fps))
    if f0 > 1: _clave_escala(ob, f0 - 1, 0.001); dn.inputs[1].default_value = 0; dn.inputs[1].keyframe_insert('default_value', frame=f0 - 1)
    ob.location = desde; ob.keyframe_insert('location', frame=f0); _clave_escala(ob, f0, r0)
    dn.inputs[1].default_value = densidad; dn.inputs[1].keyframe_insert('default_value', frame=f0)
    ob.rotation_euler = (random.random() * 6, random.random() * 6, random.random() * 6); ob.keyframe_insert('rotation_euler', frame=f0)
    ob.location = Vector(hacia) + Vector((0, 0, subir)); ob.keyframe_insert('location', frame=f1); _clave_escala(ob, f1, r1)
    ob.rotation_euler = tuple(a + random.uniform(-0.6, 0.6) for a in ob.rotation_euler); ob.keyframe_insert('rotation_euler', frame=f1)
    dn.inputs[1].default_value = 0.0; dn.inputs[1].keyframe_insert('default_value', frame=f1)
    # la posición frena (sale rápida y se para): curva por defecto (bezier) en posición; escala, lineal al final
    return ob

# ---------------------------------------------------------------- el disparo
def curvas(td, fuerza=1.0):
    """retroceso(t) (metros), cabeceo(t) (grados) y temblor(t) (vector, para la cámara) de un disparo en el segundo td."""
    def retroceso(t):
        u = t - td
        if u < 0: return 0.0
        if u < 0.05: return 0.55 * fuerza * (u / 0.05)
        return 0.55 * fuerza * math.exp(-(u - 0.05) * 4.0)
    def cabeceo(t):
        u = t - td
        return 0.0 if u < 0 else 2.2 * fuerza * math.exp(-u * 3.2) * math.sin(u * 14.0 + 0.2)
    def temblor(t):
        u = t - td
        if u < 0: return Vector((0, 0, 0))
        a = 0.09 * fuerza * math.exp(-u * 6.0)
        return Vector((a * math.sin(u * 61), a * math.sin(u * 47 + 1), a * 0.7 * math.sin(u * 53 + 2)))
    return retroceso, cabeceo, temblor

def disparo(tq, td, fps, fuerza=1.0):
    """Fogonazo, luz, humo de boca y anillo de polvo. Llamar DESPUÉS de tq.animar: se coloca con la pose del momento."""
    sc = bpy.context.scene; sc.frame_set(max(1, int(td * fps)))
    L_ = tq.hi.x - tq.lo.x; cal = max(0.5, (tq.ch.z - tq.cl.z)) * fuerza      # la escala del humo
    cf = (tq.m.get("calibre_mm") or 88) / 1000 * 3.2 * fuerza     # la del fogonazo: el calibre
    # fogonazo: emisión naranja-blanca colgada del cañón, unos pocos fotogramas
    m, N, Lk = nuevo("fogonazo"); o = N.new('ShaderNodeOutputMaterial'); e = N.new('ShaderNodeEmission')
    e.inputs['Color'].default_value = lin('#ffb347'); e.inputs['Strength'].default_value = 14
    lw = N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.45
    tr = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader')
    Lk.new(lw.outputs['Facing'], mx.inputs['Fac']); Lk.new(e.outputs[0], mx.inputs[1]); Lk.new(tr.outputs[0], mx.inputs[2])
    Lk.new(mx.outputs[0], o.inputs['Surface'])
    bpy.context.view_layer.update()
    boca = tq.boca(); eje = (tq.can_ref.matrix_world.to_3x3() @ Vector((1, 0, 0))).normalized()
    fg = _bola("fogonazo", m, 3); fg.location = boca + eje * cf * 1.1
    from tanque import cuelga
    cuelga(fg, tq.can_ref)
    fd = int(td * fps) + 1
    for f, s in ((fd - 1, 0.001), (fd, (cf * 1.9, cf * 0.8, cf * 0.8)), (fd + 1, (cf * 2.6, cf * 1.1, cf * 1.1)),
                 (fd + 3, (cf * 1.6, cf * 0.8, cf * 0.8)), (fd + 5, 0.001)):
        _clave_escala(fg, f, s)
    _lineales(fg)
    # cruz de llamas laterales (el freno de boca): dos bolas aplastadas
    for lado in (-1, 1):
        fl = _bola(f"fogonazo_l{lado}", m, 3); fl.location = boca + Vector((0, lado * cf * 0.7, 0)); cuelga(fl, tq.can_ref)
        for f, s in ((fd - 1, 0.001), (fd, (cf * 0.5, cf * 1.1, cf * 0.35)), (fd + 2, (cf * 0.6, cf * 1.4, cf * 0.4)), (fd + 4, 0.001)):
            _clave_escala(fl, f, s)
        _lineales(fl)
    # luz
    lz = bpy.data.lights.new("luz_disparo", 'POINT'); lz.color = (1.0, 0.72, 0.4); lz.shadow_soft_size = 0.6
    lo_ = bpy.data.objects.new("luz_disparo", lz); sc.collection.objects.link(lo_); lo_.location = boca + eje * cal * 1.5
    for f, en in ((fd - 1, 0), (fd, 60000 * fuerza), (fd + 2, 20000 * fuerza), (fd + 6, 0)):
        lz.energy = en; lz.keyframe_insert('energy', frame=f)
    # humo de boca: un chorro hacia delante y una corona que se queda flotando
    random.seed(7)
    for i in range(6):
        d = 1.0 + i * 1.3
        p = boca + eje * d + Vector((0, random.uniform(-0.3, 0.3), random.uniform(-0.1, 0.3)))
        bocanada(f"humo{i}", td + 0.02 * i, fps, boca + eje * (0.3 + i * 0.4), p + eje * (1.5 + i * 0.8),
                 cal * 0.6, cal * (2.4 + i * 0.45), 2.6 + i * 0.3, '#cfc8bb', 2.4, subir=0.8)
    for lado in (-1, 1):
        bocanada(f"humo_lado{lado}", td + 0.01, fps, boca + Vector((0, lado * 0.4, 0)), boca + Vector((0.8, lado * 3.0, 0.4)),
                 cal * 0.5, cal * 2.2, 2.2, '#d4cdc0', 2.0)
    # anillo de polvo en el suelo, delante del tanque: la onda de choque levanta el barro seco
    suelo = Vector((boca.x + 2.5, boca.y, 0.2))
    for k in range(9):
        a = k / 9 * math.tau
        dirv = Vector((math.cos(a) * 0.8 + 0.6, math.sin(a), 0))
        bocanada(f"polvo{k}", td + 0.04, fps, suelo + dirv * 0.6, suelo + dirv * (3.0 + random.uniform(0, 1.5)),
                 0.6, 2.2 + random.uniform(0, 0.8), 2.4, '#a8916e', 1.6, subir=0.5)

# ---------------------------------------------------------------- el polvo de la marcha: bocanadas detrás de las orugas
def polvo_marcha(tq, x_de, fps, nf, cada=0.35, color='#a38a66'):
    T = nf / fps; t = 0.1; i = 0; random.seed(11)
    while t < T - 0.3:
        x = x_de(t)
        if abs(x_de(t + 0.05) - x) > 1e-4:
            for lado in (-1, 1):
                y = lado * (tq.hi.y - 0.3)
                bocanada(f"marcha{i}_{lado}", t, fps, Vector((x + tq.lo.x + 0.3, y, 0.35)),
                         Vector((x + tq.lo.x - 1.5, y + lado * 0.8, 0.6)), 0.4, 1.6 + random.uniform(0, 0.6), 1.8, color, 0.9, subir=0.5)
        t += cada; i += 1

def humo_escape(tq, fps, nf, x_de, cada=0.5):
    """Humo del motor: bocanadas grises que salen de la trasera, arriba."""
    T = nf / fps; t = 0.0; i = 0
    while t < T - 0.3:
        x = x_de(t) + tq.lo.x + 0.6
        bocanada(f"escape{i}", t, fps, Vector((x, 0.0, tq.hi.z * 0.65)), Vector((x - 1.2, 0.3, tq.hi.z * 0.65 + 1.2)),
                 0.25, 1.1, 1.6, '#6d6a66', 0.8, subir=0.4)
        t += cada; i += 1

# ---------------------------------------------------------------- la silueta del gancho: el tanque negro y luego, de golpe, a color
def silueta(objs, t_rev, fps, fundido=0.25):
    """Todos los materiales de `objs` en negro mate hasta t_rev (None: siempre negro); en `fundido` segundos, su pintura."""
    hechos = set()
    for o in objs:
        for sl in o.material_slots:
            m = sl.material
            if not m or m.name in hechos or not m.use_nodes: continue
            hechos.add(m.name); N, L = m.node_tree.nodes, m.node_tree.links
            out = [n for n in N if n.type == 'OUTPUT_MATERIAL']
            if not out or not out[0].inputs['Surface'].links: continue
            out = out[0]; pint = out.inputs['Surface'].links[0].from_socket
            ng = N.new('ShaderNodeBsdfDiffuse'); ng.inputs['Color'].default_value = (0.004, 0.004, 0.005, 1)
            mx = N.new('ShaderNodeMixShader'); L.new(ng.outputs[0], mx.inputs[1]); L.new(pint, mx.inputs[2]); L.new(mx.outputs[0], out.inputs['Surface'])
            fac = mx.inputs['Fac']; fac.default_value = 0.0; fac.keyframe_insert('default_value', frame=1)
            if t_rev is not None:
                f0 = int(t_rev * fps) + 1
                fac.default_value = 0.0; fac.keyframe_insert('default_value', frame=f0)
                fac.default_value = 1.0; fac.keyframe_insert('default_value', frame=f0 + max(1, int(fundido * fps)))
    return len(hechos)

# ---------------------------------------------------------------- en el agua: espuma en la proa y estela a los lados
def estela(tq, x_de, fps, nf, flota, cada=0.25):
    T = nf / fps; t = 0.05; i = 0; random.seed(13)
    while t < T - 0.2:
        x = x_de(t)
        if abs(x_de(t + 0.05) - x) > 1e-4:
            proa = Vector((x + tq.hi.x - 0.2, random.uniform(-0.8, 0.8), 0.15))
            bocanada(f"espuma{i}", t, fps, proa, proa + Vector((0.6, 0, 0.2)), 0.5, 1.4, 0.9, '#f2f6f7', 2.5, subir=0.1)
            for lado in (-1, 1):
                p = Vector((x + tq.hi.x * 0.4, lado * (tq.hi.y + 0.2), 0.1))
                bocanada(f"estela{i}_{lado}", t, fps, p, p + Vector((-2.5, lado * 1.5, 0)), 0.4, 1.3, 1.6, '#eef3f4', 1.8, subir=0.0)
        t += cada; i += 1
