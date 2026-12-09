# Lo que el tanque hace además de rodar, girar la torreta y disparar (las fichas de plano.py):
#   grua   una grúa levanta la torreta entera con cadenas, la deja colgando y balanceándose, y la vuelve a bajar
#          {"sube": [t0, t1], "baja": [t2, t3], "alto": 2.4}  (segundos del plano; «baja» puede faltar; «alto» en metros)
import bpy, bmesh, math
from mathutils import Vector, Matrix
from comun import lin, nuevo, paso, suave, mat_simple

def _curva(sc, nombre, a, b, grosor, mat):
    cu = bpy.data.curves.new(nombre, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = grosor; cu.bevel_resolution = 2
    sp = cu.splines.new('POLY'); sp.points.add(1)
    sp.points[0].co = (a.x, a.y, a.z, 1); sp.points[1].co = (b.x, b.y, b.z, 1)
    cu.materials.append(mat); o = bpy.data.objects.new(nombre, cu); sc.collection.objects.link(o); return o

def _pega(o, padre):
    """Cuelga o de padre sin moverlo (con la escena en el fotograma 1)."""
    o.parent = padre; o.matrix_parent_inverse = padre.matrix_world.inverted()

def _cadena_mat():
    m, N, L = nuevo("cadena"); out = N.new('ShaderNodeOutputMaterial'); bs = N.new('ShaderNodeBsdfPrincipled')
    bs.inputs['Base Color'].default_value = lin('#55514b'); bs.inputs['Metallic'].default_value = 0.9; bs.inputs['Roughness'].default_value = 0.45
    # eslabones sugeridos: bandas a lo largo de la cadena
    tc = N.new('ShaderNodeTexCoord'); w = N.new('ShaderNodeTexWave'); w.inputs['Scale'].default_value = 40; w.bands_direction = 'Z'
    L.new(tc.outputs['Object'], w.inputs['Vector'])
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.6; L.new(w.outputs['Fac'], bp.inputs['Height']); L.new(bp.outputs['Normal'], bs.inputs['Normal'])
    L.new(bs.outputs[0], out.inputs['Surface']); return m

def grua(tq, sc, fps, nf, spec):
    paso('grua')
    sube = spec.get("sube", [0.3, 1.4]); baja = spec.get("baja"); alto = float(spec.get("alto", 2.4))
    PT = tq.piv_t; sc.frame_set(1); bpy.context.view_layer.update()
    acero = mat_simple("grua_acero", '#3a3733', 0.6, 0.5); amarillo = mat_simple("grua_pintura", '#b8912e', 0.2, 0.55)
    cad = _cadena_mat(); objs = []
    # la torreta: sube, se balancea colgada y baja (con un pequeño rebote al tocar)
    for f in range(1, nf + 1):
        t = (f - 1) / fps
        k = suave((t - sube[0]) / max(1e-3, sube[1] - sube[0]))
        if baja: k -= suave((t - baja[0]) / max(1e-3, baja[1] - baja[0]))
        k = max(0.0, k)
        bal = k * 0.035 * math.sin(t * 2.6); bal2 = k * 0.025 * math.sin(t * 1.9 + 1.0)
        rebote = 0.0
        if baja and t > baja[1]: rebote = 0.03 * math.exp(-(t - baja[1]) * 9) * math.sin((t - baja[1]) * 40)
        PT.delta_location = (0, 0, alto * k + rebote); PT.keyframe_insert('delta_location', frame=f)
        PT.delta_rotation_euler = (bal, bal2, 0); PT.keyframe_insert('delta_rotation_euler', frame=f)
    # las cadenas, del gancho a las cuatro esquinas del techo de la torreta (van con la torreta)
    tl, th = tq.tl, tq.th; techo = th.z
    cx, cy = (tl.x + th.x) / 2, (tl.y + th.y) / 2; R = tq.raiz.matrix_world
    gancho = R @ Vector((cx, cy, techo + 2.0))
    esq = [R @ Vector((x, y, techo)) for x, y in ((tl.x + 0.35, tl.y + 0.3), (tl.x + 0.35, th.y - 0.3), (th.x - 0.35, tl.y + 0.3), (th.x - 0.35, th.y - 0.3))]
    for i, e in enumerate(esq):
        c = _curva(sc, f"cadena{i}", gancho, e, 0.035, cad); _pega(c, PT); objs.append(c)
    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.28, depth=0.5, location=gancho + Vector((0, 0, 0.25)))
    bloque = bpy.context.active_object; bloque.name = "gancho"; bloque.data.materials.append(amarillo); _pega(bloque, PT); objs.append(bloque)
    # la báscula del gancho: un disco con la esfera blanca hacia la cámara (la cifra la pone el motor encima)
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.32, depth=0.12, location=gancho + Vector((0, -0.3, 0.75)), rotation=(math.pi / 2, 0, 0))
    bas = bpy.context.active_object; bas.name = "bascula"
    bas.data.materials.append(mat_simple("bascula", '#f1ede4', 0.0, 0.4, emi=0.4)); _pega(bas, PT); objs.append(bas)
    # la grúa: un pórtico de taller, dos patas en A a los lados y una viga por encima de la torreta
    punta = gancho + Vector((0, 0, alto + 4.5)); ancho = (tq.hi.y - tq.lo.y) / 2 + 2.6
    def viga(a, b, grueso=0.32):
        d = b - a; bpy.ops.mesh.primitive_cube_add(size=1, location=(a + b) / 2); v = bpy.context.active_object
        v.name = "grua_viga"; v.scale = (grueso, grueso, d.length)
        v.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); v.data.materials.append(amarillo); objs.append(v); return v
    arriba = punta.z + 0.4
    for lado in (-1, 1):
        y = punta.y + lado * ancho
        cima = Vector((punta.x, y, arriba))
        viga(Vector((punta.x - 1.6, y, 0)), cima); viga(Vector((punta.x + 1.6, y, 0)), cima)
        viga(Vector((punta.x - 0.8, y, arriba / 2)), Vector((punta.x + 0.8, y, arriba / 2)), 0.2)
    viga(Vector((punta.x, punta.y - ancho - 0.3, arriba)), Vector((punta.x, punta.y + ancho + 0.3, arriba)), 0.5)
    # el carro del polipasto sobre la viga
    bpy.ops.mesh.primitive_cube_add(size=1, location=(punta.x, punta.y, arriba - 0.45)); ca = bpy.context.active_object
    ca.name = "polipasto"; ca.scale = (0.7, 0.9, 0.5); ca.data.materials.append(acero); objs.append(ca)
    punta = Vector((punta.x, punta.y, arriba - 0.7))
    # el cable: del polipasto al gancho, siguiéndolo
    cab = _curva(sc, "cable", punta, gancho + Vector((0, 0, 0.5)), 0.03, acero); objs.append(cab)
    ag = bpy.data.objects.new("cable_ancla", None); sc.collection.objects.link(ag); ag.location = gancho + Vector((0, 0, 0.5)); _pega(ag, PT)
    pt = cab.data.splines[0].points[1]
    for f in range(1, nf + 1):   # el cable sigue al gancho fotograma a fotograma
        sc.frame_set(f); v = ag.matrix_world.translation
        pt.co = (v.x, v.y, v.z, 1); pt.keyframe_insert('co', frame=f)
    sc.frame_set(1)
    return objs


# ---------------------------------------------------------------- un muro de ladrillo que el tanque atraviesa
#   muro   {"x": 0.95, "largo": 7.0, "alto": 2.0, "giro": 0}   x: en largos del tanque desde su centro al empezar, hacia
#          donde avanza; el muro cruza la calle. Animado a mano, no con física (la física de Blender empujaba el muro
#          entero como un bloque, kv2 09-12-2026): cada ladrillo que el tanque toca sale volando hacia delante cuando el
#          morro llega a él, cae, rebota y se queda; los de fuera del paso del tanque siguen en pie (queda su hueco).
def _mat_ladrillo():
    m, N, L = nuevo("ladrillo_suelto"); out = N.new('ShaderNodeOutputMaterial'); bs = N.new('ShaderNodeBsdfPrincipled')
    tc = N.new('ShaderNodeTexCoord'); nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 6; nz.inputs['Detail'].default_value = 6
    L.new(tc.outputs['Object'], nz.inputs['Vector'])
    oi = N.new('ShaderNodeObjectInfo')   # cada ladrillo, de un tono algo distinto
    cr = N.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color = lin('#4e2c23'); cr.color_ramp.elements[1].color = lin('#7a4a3a')
    L.new(oi.outputs['Random'], cr.inputs['Fac'])
    mx = N.new('ShaderNodeMixRGB'); mx.blend_type = 'MULTIPLY'; mx.inputs['Fac'].default_value = 0.35
    L.new(cr.outputs['Color'], mx.inputs['Color1']); L.new(nz.outputs['Color'], mx.inputs['Color2'])
    L.new(mx.outputs['Color'], bs.inputs['Base Color']); bs.inputs['Roughness'].default_value = 0.9
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.4; L.new(nz.outputs['Fac'], bp.inputs['Height']); L.new(bp.outputs['Normal'], bs.inputs['Normal'])
    L.new(bs.outputs[0], out.inputs['Surface']); return m

def muro(tq, sc, fps, nf, spec, x0, x_de):
    paso('muro')
    import random
    random.seed(5)
    Lt = tq.hi.x - tq.lo.x; xm = x0 + float(spec.get("x", 0.95)) * Lt
    largo = float(spec.get("largo", 7.0)); alto = float(spec.get("alto", 2.0)); grosor = 0.36
    bl, bh = 0.42, 0.21
    mat = _mat_ladrillo()
    # una malla con un ladrillo (biselado), compartida por todos
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=0.02, segments=1, affect='EDGES')   # poco: el ladrillo se escala muy desigual
    me = bpy.data.meshes.new("ladrillo"); bm.to_mesh(me); bm.free(); me.materials.append(mat)
    for p in me.polygons: p.use_smooth = True
    medio = (tq.hi.y - tq.lo.y) / 2 + 0.35          # el paso del tanque, de lado a lado
    morro = tq.hi.x                                  # el morro, en ejes del tanque
    filas = int(alto / bh); objs = []
    for j in range(filas):
        off = (bl / 2) if j % 2 else 0.0
        for i in range(int(largo / bl) + 2):
            yy = -largo / 2 + i * bl + off
            if yy + bl / 2 > largo / 2 + 0.01 or yy - bl / 2 < -largo / 2 - 0.01: continue
            if j >= filas - 2 and random.random() < 0.3 * (j - filas + 3): continue    # el borde de arriba, roto
            b = bpy.data.objects.new("ladrillo", me); sc.collection.objects.link(b)
            b.scale = (grosor, bl * 0.97, bh * 0.94); z0 = j * bh + bh / 2
            p0 = Vector((xm, yy, z0)); b.location = p0; objs.append(b)
            dentro = abs(yy) < medio + (0.25 if j > filas * 0.6 else 0) * random.random()
            # los de encima del hueco también caen (sin apoyo), algo más tarde
            if not dentro: continue
            # cuándo llega el morro a este ladrillo
            th = next(((f - 1) / fps for f in range(1, nf + 1) if x_de((f - 1) / fps) + morro >= xm - grosor / 2), None)
            if th is None: continue
            th += random.uniform(0, 0.08) + (0.06 if j > filas * 0.6 else 0)
            vt = (x_de(th + 0.05) - x_de(th)) / 0.05
            v = Vector((vt * random.uniform(1.3, 2.4), yy / max(0.5, medio) * random.uniform(0.6, 2.0), random.uniform(0.6, 2.6) + j * 0.12))
            w = Vector((random.uniform(-9, 9), random.uniform(-9, 9), random.uniform(-6, 6)))
            pos, vel, rot = p0.copy(), v.copy(), Vector((0, 0, 0)); quieto = False
            for f in range(1, nf + 1):
                t = (f - 1) / fps
                if t > th and not quieto:
                    dt = 1 / fps; vel.z -= 9.8 * dt; pos += vel * dt; rot += w * dt
                    if pos.z < bh / 2:                    # toca el suelo: rebota flojo y frena
                        pos.z = bh / 2; vel.z = -vel.z * 0.25; vel.x *= 0.5; vel.y *= 0.5; w *= 0.4
                        if abs(vel.z) < 0.4 and vel.length < 0.6: quieto = True
                    # que no atraviese el tanque: si queda dentro de su caja, va con él por delante
                    xt = x_de(t) + morro
                    if pos.x < xt + 0.1 and pos.z < tq.hi.z * 0.6: pos.x = xt + 0.1
                if t >= th - 1 / fps or f == 1:
                    b.location = pos; b.rotation_euler = rot; b.keyframe_insert('location', frame=f); b.keyframe_insert('rotation_euler', frame=f)
    print("MURO", len(objs), "ladrillos")
    return objs


# ---------------------------------------------------------------- props sencillos junto al tanque
#   props  [{"tipo": "bunker"|"aro", "x": 3.5, "y": 0.0, "giro": 180}]  x, y en largos del tanque desde donde está al
#          empezar (y < 0: el lado de la cámara); giro en grados. bunker: un fortín de hormigón con su tronera, con
#          nieve encima si el mundo es nieve; aro: una canasta de baloncesto (3,05 m al aro, la medida reglamentaria).
def props(tq, sc, lista, x0, mundo="bosque"):
    paso('props')
    Lt = tq.hi.x - tq.lo.x; hechos = []
    for p in lista:
        loc = Vector((x0 + float(p.get("x", 0)) * Lt, float(p.get("y", 0)) * Lt, 0)); g = math.radians(float(p.get("giro", 0)))
        if p.get("tipo") == "bunker":
            hor = _mat_horm()
            bm = bmesh.new()
            bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Diagonal((5.5, 4.5, 2.4, 1)) @ Matrix.Translation(Vector((0, 0, 0.5))))
            bmesh.ops.bevel(bm, geom=list(bm.edges), offset=0.25, segments=3, affect='EDGES')
            me = bpy.data.meshes.new("bunker"); bm.to_mesh(me); bm.free(); me.materials.append(hor)
            for f in me.polygons: f.use_smooth = True
            o = bpy.data.objects.new("bunker", me); sc.collection.objects.link(o); o.location = loc; o.rotation_euler = (0, 0, g)
            bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0)); ts = bpy.context.active_object; ts.name = "tronera"
            ts.scale = (0.3, 2.2, 0.32); ts.parent = o; ts.location = (-2.62, 0, 1.45)
            ts.data.materials.append(mat_simple("tronera", '#050505', 0.0, 0.9)); hechos += [o, ts]
            if mundo == "nieve":
                bpy.ops.mesh.primitive_cube_add(size=1); nv = bpy.context.active_object; nv.name = "nieve_bunker"
                nv.scale = (5.6, 4.6, 0.25); nv.parent = o; nv.location = (0, 0, 2.45)
                nv.data.materials.append(mat_simple("nieve_b", '#eef2f6', 0.0, 0.7)); hechos.append(nv)
        elif p.get("tipo") == "aro":
            metal = mat_simple("aro_metal", '#3b3f44', 0.8, 0.35); naranja = mat_simple("aro_naranja", '#d2561e', 0.3, 0.4)
            tablero = mat_simple("aro_tablero", '#f2f2ee', 0.0, 0.5)
            bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.07, depth=3.4, location=(0, 0, 1.7)); poste = bpy.context.active_object
            poste.name = "aro_poste"; poste.data.materials.append(metal)
            bpy.ops.mesh.primitive_cube_add(size=1, location=(0.55, 0, 3.3)); brazo = bpy.context.active_object; brazo.scale = (1.1, 0.08, 0.08)
            brazo.data.materials.append(metal); brazo.parent = poste; brazo.location = (0.55, 0, 1.6)
            bpy.ops.mesh.primitive_cube_add(size=1); tb = bpy.context.active_object; tb.scale = (0.05, 1.8, 1.05)
            tb.data.materials.append(tablero); tb.parent = poste; tb.location = (1.1, 0, 1.6)
            bpy.ops.mesh.primitive_torus_add(major_radius=0.23, minor_radius=0.018); ar = bpy.context.active_object
            ar.data.materials.append(naranja); ar.parent = poste; ar.location = (1.38, 0, 1.35)   # 1.7 + 1.35 = 3.05 m
            poste.location = loc; poste.rotation_euler = (0, 0, g); hechos += [poste, brazo, tb, ar]
    return hechos

def _mat_horm():
    m, N, L = nuevo("bunker_hormigon"); out = N.new('ShaderNodeOutputMaterial'); bs = N.new('ShaderNodeBsdfPrincipled')
    tc = N.new('ShaderNodeTexCoord'); nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.6; nz.inputs['Detail'].default_value = 8
    L.new(tc.outputs['Object'], nz.inputs['Vector'])
    cr = N.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color = lin('#5f5c57'); cr.color_ramp.elements[1].color = lin('#9a958c')
    L.new(nz.outputs['Fac'], cr.inputs['Fac']); L.new(cr.outputs['Color'], bs.inputs['Base Color']); bs.inputs['Roughness'].default_value = 0.92
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.35; L.new(nz.outputs['Fac'], bp.inputs['Height']); L.new(bp.outputs['Normal'], bs.inputs['Normal'])
    L.new(bs.outputs[0], out.inputs['Surface']); return m
