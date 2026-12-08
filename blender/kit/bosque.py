# El mundo del bosque: cielo HDRI con sol, camino embarrado con roderas y charcos, abetos, hierba, piedras y troncos de
# Poly Haven (CC0) como instancias. El camino va a lo largo de X (y = 0).
import bpy, math, os, random
from comun import lin, nuevo, paso

PH = "/trabajo/ph"; HDR = "/trabajo/cielo.hdr" if os.path.exists("/trabajo/cielo.hdr") else "/trabajo/cielo_bosque.hdr"

def cielo(sc, rot_hdri=150, fuerza=1.25, sol_rot=(55, 0, 35), sol_energia=4.0, hdr=None, sol_color=(1.0, 0.94, 0.84)):
    import os as _os
    HDR_ = hdr if hdr and _os.path.exists(hdr) else HDR
    w = bpy.data.worlds.new("mundo"); sc.world = w; w.use_nodes = True
    wn, wl = w.node_tree.nodes, w.node_tree.links; wn.clear()
    wo = wn.new('ShaderNodeOutputWorld'); bg = wn.new('ShaderNodeBackground')
    if os.path.exists(HDR_) and os.path.getsize(HDR_) > 100000:
        env = wn.new('ShaderNodeTexEnvironment'); env.image = bpy.data.images.load(HDR_)
        mp = wn.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (0, 0, math.radians(rot_hdri))
        tc = wn.new('ShaderNodeTexCoord'); wl.new(tc.outputs['Generated'], mp.inputs['Vector']); wl.new(mp.outputs['Vector'], env.inputs['Vector'])
        wl.new(env.outputs['Color'], bg.inputs['Color']); bg.inputs['Strength'].default_value = fuerza
    else:
        sky = wn.new('ShaderNodeTexSky'); sky.sky_type = 'NISHITA'; sky.sun_elevation = math.radians(35); sky.sun_rotation = math.radians(215)
        wl.new(sky.outputs['Color'], bg.inputs['Color']); bg.inputs['Strength'].default_value = 0.3
    wl.new(bg.outputs[0], wo.inputs['Surface'])
    sol = bpy.data.lights.new("sol", 'SUN'); sol.energy = sol_energia; sol.angle = math.radians(2.5); sol.color = sol_color
    so = bpy.data.objects.new("sol", sol); sc.collection.objects.link(so); so.rotation_euler = tuple(math.radians(a) for a in sol_rot)
    return so

def _tex(N, ruta, no_color=False):
    t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(ruta)
    if no_color: t.image.colorspace_settings.name = 'Non-Color'
    return t

def suelo(sc):
    paso('suelo')
    bpy.ops.mesh.primitive_plane_add(size=600); s = bpy.context.active_object
    ms, N, L = nuevo("suelo")
    out = N.new('ShaderNodeOutputMaterial'); bs = N.new('ShaderNodeBsdfPrincipled'); tc = N.new('ShaderNodeTexCoord')
    def capa(nombre, metros):
        d = f"{PH}/{nombre}"; r = {}
        for k in ("diff", "nor", "rough"):
            for e in ("jpg", "png"):
                if os.path.exists(f"{d}/{k}.{e}"): r[k] = f"{d}/{k}.{e}"
        mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / metros, 1 / metros, 1)
        L.new(tc.outputs['Object'], mp.inputs['Vector']); res = {}
        for k, ruta in r.items():
            t = _tex(N, ruta, k != "diff"); L.new(mp.outputs['Vector'], t.inputs['Vector']); res[k] = t.outputs['Color']
        if "diff" not in res:
            c = N.new('ShaderNodeRGB'); c.outputs[0].default_value = lin('#6b5a44'); res["diff"] = c.outputs[0]
        return res
    camino = capa("muddy_tracks", 3.2); bosque = capa("forest_ground_04", 2.5); hierba = capa("sparse_grass", 2.2)
    def nm(op, a, b=None):
        n = N.new('ShaderNodeMath'); n.operation = op
        for i, v in enumerate((a, b)):
            if v is None: continue
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: L.new(v, n.inputs[i])
        return n.outputs[0]
    def rango(v, a, b):
        n = N.new('ShaderNodeMapRange'); n.inputs['From Min'].default_value = a; n.inputs['From Max'].default_value = b; L.new(v, n.inputs['Value']); return n.outputs['Result']
    def mezcla(fac, a, b):
        m = N.new('ShaderNodeMixRGB'); L.new(fac, m.inputs['Fac']); L.new(a, m.inputs['Color1']); L.new(b, m.inputs['Color2']); return m.outputs['Color']
    sep = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], sep.inputs['Vector'])
    ab = nm('ABSOLUTE', sep.outputs['Y'])
    pn = N.new('ShaderNodeTexNoise'); pn.inputs['Scale'].default_value = 0.35; pn.inputs['Detail'].default_value = 5; L.new(tc.outputs['Object'], pn.inputs['Vector'])
    borde = rango(nm('MULTIPLY_ADD', pn.outputs['Fac'], 2.5) if False else nm('ADD', nm('MULTIPLY', pn.outputs['Fac'], 2.5), ab), 5.6, 6.8)
    gn = N.new('ShaderNodeTexNoise'); gn.inputs['Scale'].default_value = 0.08; gn.inputs['Detail'].default_value = 4; L.new(tc.outputs['Object'], gn.inputs['Vector'])
    gm = rango(gn.outputs['Fac'], 0.42, 0.58)
    hsv = N.new('ShaderNodeHueSaturation'); hsv.inputs['Hue'].default_value = 0.54; hsv.inputs['Saturation'].default_value = 0.6; hsv.inputs['Value'].default_value = 0.92
    L.new(mezcla(borde, camino['diff'], mezcla(gm, bosque['diff'], hierba['diff'])), hsv.inputs['Color'])
    rn = N.new('ShaderNodeTexNoise'); rn.inputs['Scale'].default_value = 1.3; rn.inputs['Detail'].default_value = 6; L.new(tc.outputs['Object'], rn.inputs['Vector'])
    roda = nm('MULTIPLY', rango(nm('MINIMUM', nm('ABSOLUTE', nm('SUBTRACT', ab, 1.5)), nm('ABSOLUTE', nm('SUBTRACT', ab, 3.6))), 0.44, 0.22), rango(rn.outputs['Fac'], 0.3, 0.5))
    camino_m = nm('SUBTRACT', 1.0, borde); roda = nm('MULTIPLY', roda, camino_m)
    o1 = N.new('ShaderNodeMixRGB'); o1.blend_type = 'MULTIPLY'; o1.inputs['Color2'].default_value = (0.42, 0.38, 0.33, 1)
    L.new(nm('MULTIPLY', roda, 0.85), o1.inputs['Fac']); L.new(hsv.outputs['Color'], o1.inputs['Color1'])
    o2 = N.new('ShaderNodeMixRGB'); o2.blend_type = 'MULTIPLY'; o2.inputs['Color2'].default_value = (0.70, 0.57, 0.45, 1)
    L.new(nm('MULTIPLY', camino_m, 0.85), o2.inputs['Fac']); L.new(o1.outputs['Color'], o2.inputs['Color1']); L.new(o2.outputs['Color'], bs.inputs['Base Color'])
    pz = N.new('ShaderNodeTexNoise'); pz.inputs['Scale'].default_value = 0.22; pz.inputs['Detail'].default_value = 3; L.new(tc.outputs['Object'], pz.inputs['Vector'])
    charco = nm('MAXIMUM', nm('MULTIPLY', rango(pz.outputs['Fac'], 0.58, 0.62), camino_m), nm('MULTIPLY', roda, rango(pz.outputs['Fac'], 0.47, 0.51)))
    agua = N.new('ShaderNodeBsdfPrincipled'); agua.inputs['Base Color'].default_value = lin('#2e2820'); agua.inputs['Roughness'].default_value = 0.03
    amx = N.new('ShaderNodeMixShader'); L.new(charco, amx.inputs['Fac'])
    if 'rough' in camino and 'rough' in bosque:
        rg = N.new('ShaderNodeSeparateColor'); L.new(mezcla(borde, camino['rough'], bosque['rough']), rg.inputs['Color']); L.new(rg.outputs['Red'], bs.inputs['Roughness'])
    if 'nor' in camino and 'nor' in bosque and 'nor' in hierba:
        nmap = N.new('ShaderNodeNormalMap'); nmap.inputs['Strength'].default_value = 1.4
        L.new(mezcla(borde, camino['nor'], mezcla(gm, bosque['nor'], hierba['nor'])), nmap.inputs['Color'])
        hu = N.new('ShaderNodeBump'); hu.inputs['Strength'].default_value = 1.0; hu.inputs['Distance'].default_value = 0.08
        L.new(nm('MULTIPLY', roda, -1.0), hu.inputs['Height']); L.new(nmap.outputs['Normal'], hu.inputs['Normal']); L.new(hu.outputs['Normal'], bs.inputs['Normal'])
    L.new(bs.outputs[0], amx.inputs[1]); L.new(agua.outputs[0], amx.inputs[2]); L.new(amx.outputs[0], out.inputs['Surface'])
    s.data.materials.append(ms)

def vegetacion(sc, lado_camara=-1, hueco_camara=18):
    """lado_camara: el lado del camino (−1: y < 0) donde suele estar la cámara: ahí no se pone nada alto cerca."""
    paso('vegetacion')
    def carga(nombre):
        ruta = f"{PH}/{nombre}/{nombre}.gltf"
        if not os.path.exists(ruta): print("FALTA", nombre); return None
        antes = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=ruta)
        col = bpy.data.collections.new("ph_" + nombre)
        for o in [o for o in bpy.data.objects if o not in antes]:
            for c in list(o.users_collection): c.objects.unlink(o)
            col.objects.link(o)
            for m in [sl.material for sl in getattr(o, "material_slots", []) if sl.material and sl.material.use_nodes]:
                for n in [n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED']:   # la vegetación nunca es metal
                    for lk in list(n.inputs['Metallic'].links): m.node_tree.links.remove(lk)
                    n.inputs['Metallic'].default_value = 0.0
        return col
    F = {n: carga(n) for n in ("fir_tree_01", "fir_sapling", "fir_sapling_medium", "grass_medium_01", "boulder_01", "dead_tree_trunk", "dry_branches_medium_01")}
    def pon(n, x, y, esc, z=0.0):
        if not F.get(n): return
        e = bpy.data.objects.new(n, None); e.instance_type = 'COLLECTION'; e.instance_collection = F[n]
        sc.collection.objects.link(e); e.location = (x, y, z); e.scale = (esc,) * 3; e.rotation_euler = (0, 0, random.random() * 6.283)
    def fuera(minimo):
        while True:
            x, y = random.uniform(-90, 120), random.uniform(-90, 90)
            if abs(y) > minimo: return x, y
    cerca = lambda y: 0 < y * lado_camara < hueco_camara
    for i in range(650):
        a = random.uniform(0, 6.283); r = random.uniform(30, 160); x, y = r * math.cos(a), r * math.sin(a)
        if abs(y) >= 16: pon("fir_tree_01", x, y, random.uniform(0.8, 1.3))
    for i in range(160):
        x, y = fuera(9)
        if not cerca(y): pon(random.choice(["fir_sapling", "fir_sapling_medium"]), x, y, random.uniform(0.8, 1.6))
    for i in range(13000):
        s = random.choice((-1, 1)); y = s * min(30, 5.0 + abs(random.gauss(0, 6)))
        if 0 < y * lado_camara and abs(y) > 8.5 and random.random() < 0.85: continue   # delante de la cámara, poca hierba (no tapa el plano)
        pon("grass_medium_01", random.uniform(-40, 70), y, random.uniform(0.7, 1.4))
    for i in range(40): x, y = fuera(7); pon("boulder_01", x, y, random.uniform(0.3, 1.2), z=-0.1)
    for i in range(14):
        x, y = fuera(8)
        if not cerca(y): pon("dead_tree_trunk", x, y, random.uniform(0.8, 1.2))
    for i in range(60): x, y = fuera(6); pon("dry_branches_medium_01", x, y, random.uniform(0.7, 1.3))

def construir(sc, lado_camara=-1, semilla=3):
    random.seed(semilla); cielo(sc); suelo(sc); vegetacion(sc, lado_camara)
