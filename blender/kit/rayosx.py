# Rayos X: el casco, la torreta y el cañón pasan de pintura a cristal cuando pasa una línea de escaneo; dentro, las
# piezas (recámara, munición, motor) y la tripulación: soldaditos de la casa en cristal esmerilado.
# Y el estudio donde se hace: fondo azul gris, suelo que brilla un poco, luces suaves.
import bpy, bmesh, math
from mathutils import Vector, Matrix
from comun import lin, nuevo, mat_simple, suave, paso
from tanque import caja, cuelga
import personaje

def estudio(sc, foco):
    paso('estudio')
    w = bpy.data.worlds.new("estudio"); sc.world = w; w.use_nodes = True
    wn, wl = w.node_tree.nodes, w.node_tree.links; wn.clear()
    wo = wn.new('ShaderNodeOutputWorld'); bg = wn.new('ShaderNodeBackground')
    bg.inputs['Color'].default_value = lin('#56657a'); bg.inputs['Strength'].default_value = 1.0
    wl.new(bg.outputs[0], wo.inputs['Surface'])
    bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=600)
    me = bpy.data.meshes.new("suelo_e"); bm.to_mesh(me); bm.free()
    fl = bpy.data.objects.new("suelo_e", me); sc.collection.objects.link(fl)
    ms, N, L = nuevo("suelo_estudio")
    o_ = N.new('ShaderNodeOutputMaterial'); b = N.new('ShaderNodeBsdfPrincipled')
    b.inputs['Roughness'].default_value = 0.3; b.inputs['Specular IOR Level'].default_value = 0.3
    tc = N.new('ShaderNodeTexCoord'); gr = N.new('ShaderNodeTexGradient'); gr.gradient_type = 'SPHERICAL'
    mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / 34, 1 / 34, 1)
    L.new(tc.outputs['Object'], mp.inputs['Vector']); L.new(mp.outputs['Vector'], gr.inputs['Vector'])
    cr = N.new('ShaderNodeValToRGB'); e = cr.color_ramp.elements; e[0].color = lin('#8d9bb0'); e[1].position = 0.6; e[1].color = lin('#56657a')
    L.new(gr.outputs['Fac'], cr.inputs['Fac']); L.new(cr.outputs['Color'], b.inputs['Base Color'])
    L.new(b.outputs[0], o_.inputs['Surface']); fl.data.materials.append(ms)
    def luz(nombre, energia, tam, loc, color='#ffffff'):
        l = bpy.data.lights.new(nombre, 'AREA'); l.energy = energia; l.size = tam; l.color = lin(color)[:3]
        ob = bpy.data.objects.new(nombre, l); sc.collection.objects.link(ob); ob.location = loc
        tt = ob.constraints.new('TRACK_TO'); tt.target = foco; tt.track_axis = 'TRACK_NEGATIVE_Z'; tt.up_axis = 'UP_Y'
    luz("clave", 9000, 7, (7, -9, 9), '#fff3e2'); luz("relleno", 2500, 9, (-6, -10, 4), '#dfe9ff')
    luz("contra", 7000, 6, (-6, 9, 7), '#9fd8ff'); luz("cenital", 3000, 8, (0, 0, 12))

def a_cristal(m, barr):
    N, L = m.node_tree.nodes, m.node_tree.links
    out = [n for n in N if n.type == 'OUTPUT_MATERIAL'][0]
    if not out.inputs['Surface'].links: return
    pint = out.inputs['Surface'].links[0].from_socket
    tcb = N.new('ShaderNodeTexCoord'); tcb.object = barr
    sp = N.new('ShaderNodeSeparateXYZ'); L.new(tcb.outputs['Object'], sp.inputs['Vector'])
    gt = N.new('ShaderNodeMath'); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = 0.0; L.new(sp.outputs['X'], gt.inputs[0])
    tr = N.new('ShaderNodeBsdfTransparent'); tr.inputs['Color'].default_value = (0.88, 0.94, 1.0, 1)
    gl = N.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = 0.06; gl.inputs['Color'].default_value = (0.55, 0.62, 0.7, 1)
    lw = N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.25
    mx = N.new('ShaderNodeMixShader'); L.new(lw.outputs['Fresnel'], mx.inputs['Fac']); L.new(tr.outputs[0], mx.inputs[1]); L.new(gl.outputs[0], mx.inputs[2])
    em = N.new('ShaderNodeEmission'); em.inputs['Color'].default_value = lin('#7fd4ff')
    pw = N.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 2.2; L.new(lw.outputs['Facing'], pw.inputs[0])
    ems = N.new('ShaderNodeMath'); ems.operation = 'MULTIPLY'; ems.inputs[1].default_value = 0.7
    L.new(pw.outputs[0], ems.inputs[0]); L.new(ems.outputs[0], em.inputs['Strength'])
    ad = N.new('ShaderNodeAddShader'); L.new(mx.outputs[0], ad.inputs[0]); L.new(em.outputs[0], ad.inputs[1])
    ab = N.new('ShaderNodeMath'); ab.operation = 'ABSOLUTE'; L.new(sp.outputs['X'], ab.inputs[0])
    fr = N.new('ShaderNodeMapRange'); fr.inputs['From Min'].default_value = 0.09; fr.inputs['From Max'].default_value = 0.0
    L.new(ab.outputs[0], fr.inputs['Value'])
    le = N.new('ShaderNodeEmission'); le.inputs['Color'].default_value = lin('#a8e6ff'); le.inputs['Strength'].default_value = 25
    m1 = N.new('ShaderNodeMixShader'); L.new(gt.outputs[0], m1.inputs['Fac']); L.new(pint, m1.inputs[1]); L.new(ad.outputs[0], m1.inputs[2])
    m2 = N.new('ShaderNodeMixShader'); L.new(fr.outputs['Result'], m2.inputs['Fac']); L.new(m1.outputs[0], m2.inputs[1]); L.new(le.outputs[0], m2.inputs[2])
    L.new(m2.outputs[0], out.inputs['Surface'])

# ---------------------------------------------------------------- piezas de dentro, a la medida del casco
def _malla(nombre, construir, mat, padre=None):
    bm = bmesh.new(); construir(bm)
    me = bpy.data.meshes.new(nombre); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    me.materials.append(mat); ob = bpy.data.objects.new(nombre, me); bpy.context.scene.collection.objects.link(ob)
    if padre: cuelga(ob, padre)
    return ob
def _cubo(bm, c, s): bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Translation(c) @ Matrix.Diagonal(Vector((s[0], s[1], s[2], 1))))
def _cil(bm, c, r, l, eje='X', seg=18):
    R = {'X': Matrix.Rotation(math.radians(90), 4, 'Y'), 'Y': Matrix.Rotation(math.radians(90), 4, 'X'), 'Z': Matrix.Identity(4)}[eje]
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r, depth=l, matrix=Matrix.Translation(c) @ R)

TRIPULACION = {   # rol → (pose, dónde): «delante» en el casco, «torreta» colgado de ella
    "conductor": ("volante", "delante_izq"), "radio": ("sentado", "delante_der"),
    "artillero": ("sentado", "torreta_izq"), "jefe": ("prismaticos", "torreta_atras"), "cargador": ("cargando", "torreta_der"),
    "cargador2": ("cargando", "torreta_der2"),   # los que llevan dos cargadores (el Maus, el Tiger II no): seis en total
}

def _cuelga_local(hijo, padre, raiz):
    """Cuelga de una pieza del tanque (la torreta) algo puesto en coordenadas del tanque: sigue a la pieza aunque el tanque
    ya haya rodado al montarlo (con cuelga, la tripulación de la torreta se quedaba atrás en los planos que ruedan)."""
    bpy.context.view_layer.update()
    hijo.parent = padre; hijo.matrix_parent_inverse = (raiz.matrix_world.inverted() @ padre.matrix_world).inverted()
def interior(tq, tripulacion=("conductor", "radio", "artillero", "jefe", "cargador"), calibre_mm=None):
    """Monta el interior y la tripulación (las piezas cuelgan de la torreta cuando giran con ella). Devuelve {rol: vacío}."""
    # lo de dentro viaja con el tanque cuando rueda (tiger-i, 09-12-2026: el motor y las vainas se quedaban atrás)
    # (en coordenadas del tanque, colgado sin más, como la tripulación: con cuelga se iba atrás lo que el tanque ya había rodado)
    def _malla(nombre, construir, mat, padre=None, _m=globals()["_malla"]):
        ob = _m(nombre, construir, mat, None)
        if padre: _cuelga_local(ob, padre, tq.raiz)
        else: ob.parent = tq.raiz
        return ob
    paso('interior')
    cl, ch = caja(tq.casco) if tq.casco else (tq.lo, tq.hi)
    # el techo del casco es donde se apoya la torreta: la caja del casco engorda con la antena (tiger-i, 09-12-2026: la
    # tripulación flotaba un metro por encima de la torreta)
    SUELO = cl.z + 0.30; TECHO = min(ch.z, tq.tl.z + 0.15); TX = (tq.tl.x + tq.th.x) / 2
    ANCHO = max(0.6, min(ch.y, -cl.y) - 0.15); LARGO = ch.x - cl.x
    r_mun = (calibre_mm or 88) / 1000 * 0.55
    acero = mat_simple("acero", '#4a4e55', 0.9, 0.35, 0.05); laton = mat_simple("laton", '#c39a45', 1.0, 0.28, 0.08)
    punta = mat_simple("proyectil", '#5b5f52', 0.6, 0.45, 0.05); motor_m = mat_simple("motor", '#8a4630', 0.3, 0.5, 0.08)
    asiento = mat_simple("asiento", '#5b4632', 0.0, 0.8)
    gz = tq.piv_c.matrix_world.translation.z; gx = tq.piv_c.matrix_world.translation.x
    _malla("recamara", lambda bm: (_cubo(bm, Vector((gx - 0.55, 0, gz)), (0.9, 0.5, 0.5)), _cil(bm, Vector((gx - 1.1, 0, gz)), 0.18, 0.45)),
           acero, padre=tq.piv_t)
    def vainas(bm):
        for lado in (-1, 1):
            for fila in range(2):
                for k in range(5):
                    _cil(bm, Vector((TX - 0.4, lado * (ANCHO - 0.1 - fila * r_mun * 2.4), SUELO + 0.1 + k * r_mun * 2.2)), r_mun, 0.9, 'X', 14)
    def proyectiles(bm):
        for lado in (-1, 1):
            for k in range(5):
                c = Vector((TX + 0.75, lado * (ANCHO - 0.1), SUELO + 0.1 + k * r_mun * 2.2))
                _cil(bm, c, r_mun * 0.9, 0.5, 'X', 14)
                bmesh.ops.create_cone(bm, cap_ends=True, segments=14, radius1=r_mun * 0.9, radius2=0.01, depth=0.22,
                                      matrix=Matrix.Translation(c + Vector((0.36, 0, 0))) @ Matrix.Rotation(math.radians(90), 4, 'Y'))
    _malla("vainas", vainas, laton); _malla("proyectiles", proyectiles, punta)
    XM = cl.x + min(1.5, LARGO * 0.18)
    def motor(bm):
        _cubo(bm, Vector((XM, 0, SUELO + 0.42)), (min(1.7, LARGO * 0.2), min(0.75, ANCHO), 0.7))
        for lado in (-1, 1):
            for k in range(6): _cubo(bm, Vector((XM - 0.65 + k * 0.26, lado * min(0.42, ANCHO * 0.5), SUELO + 0.86)), (0.2, 0.28, 0.18))
    _malla("motor", motor, motor_m)
    # la transmisión eléctrica (Porsche: el motor mueve un generador y unos motores eléctricos mueven las cadenas): solo
    # si el tanque la llevaba («electrica»: true en modelo.json, como el Maus o el Elefant); se nombra solo si el guion lo
    # cuenta (anclas «motor_x», «generador», «electricos»)
    gen_m = mat_simple("generador", '#3f6fb0', 0.4, 0.4, 0.15); ele_m = mat_simple("electricos", '#c7782e', 0.8, 0.3, 0.2)
    XG = XM + min(1.7, LARGO * 0.2) / 2 + 0.45; XE = cl.x + 0.3; YE = min(ANCHO * 0.62, ANCHO - 0.3)
    if tq.m.get("electrica"):
        _malla("generador", lambda bm: _cil(bm, Vector((XG, 0, SUELO + 0.45)), 0.42, 0.7), gen_m)
        _malla("electricos", lambda bm: [_cil(bm, Vector((XE, lado * YE, SUELO + 0.35)), 0.3, 0.5, 'Y') for lado in (-1, 1)], ele_m)
    anclas_dentro = {}
    for nom, pos in (("motor_x", (XM, 0, SUELO + 0.95)), ("generador", (XG, 0, SUELO + 0.9)), ("electricos", (XE, YE, SUELO + 0.7))):
        e = bpy.data.objects.new(f"ancla_{nom}", None); bpy.context.scene.collection.objects.link(e); e.location = pos
        e["alto_ancla"] = 0.0; anclas_dentro[nom] = e; e.parent = tq.raiz
    # la tripulación
    vidrio = personaje.esmerilado(); alto = max(1.1, min(1.6, (TECHO - SUELO) * 1.15)); hecho = {}
    sitios = {"delante_izq": (ch.x - 1.4, ANCHO * 0.55, SUELO + 0.5 * alto / 1.88, 0, None), "delante_der": (ch.x - 1.4, -ANCHO * 0.55, SUELO + 0.5 * alto / 1.88, 0, None),
              "torreta_izq": (TX + 0.35, -ANCHO * 0.5, TECHO - 0.25, 0, tq.piv_t), "torreta_der": (TX - 0.1, ANCHO * 0.5, TECHO - 0.25, -90, tq.piv_t),
              "torreta_atras": (TX - 1.1, -0.2, TECHO - 0.35, 0, tq.piv_t),
              "torreta_der2": (TX - 0.75, ANCHO * 0.5, TECHO - 0.25, -90, tq.piv_t)}
    for rol in tripulacion:
        pose, sitio = TRIPULACION.get(rol, ("sentado", "torreta_atras"))
        x, y, z, giro, padre = sitios[sitio]
        s = personaje.soldadito(f"trip_{rol}", pose=pose, mats=vidrio, alto=alto, peana=False, loc=(x, y, z), giro=math.radians(giro))
        if padre: _cuelga_local(s, padre, tq.raiz)
        else: s.parent = tq.raiz
        hecho[rol] = s
        if pose in ('sentado', 'volante', 'cargando') and not padre:
            _malla(f"asiento_{rol}", lambda bm, x=x, y=y, z=z: _cubo(bm, Vector((x - 0.05, y, z - 0.03 * alto)), (0.45, 0.45, 0.07)), asiento)
    return hecho | anclas_dentro

def barrido(tq, nf, fps, t_a=0.6, t_b=2.2, de_frente=True):
    """La línea de escaneo recorre el tanque de t_a a t_b; antes es pintura, después cristal."""
    paso('rayosx')
    sc = bpy.context.scene; sc.cycles.transparent_max_bounces = 32
    barr = bpy.data.objects.new("barrido", None); sc.collection.objects.link(barr); barr.parent = tq.raiz
    hechos = set()
    for o in tq.mallas:
        if tq.partes[o] in ('casco', 'torreta', 'canon', 'tren'):
            for s in o.material_slots:
                if s.material and s.material.name not in hechos: a_cristal(s.material, barr); hechos.add(s.material.name)
    a, b = (tq.hi.x + 0.6, tq.lo.x - 0.6) if de_frente else (tq.lo.x - 0.6, tq.hi.x + 0.6)
    if not de_frente: barr.scale = (-1, 1, 1)
    for f in range(1, nf + 1):
        t = (f - 1) / fps
        barr.location = (a + (b - a) * suave((t - t_a) / max(1e-3, t_b - t_a)), 0, 0); barr.keyframe_insert('location', frame=f)
    return barr
