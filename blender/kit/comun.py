# Lo común de todos los planos de Blender: el render, los materiales sencillos, el color final y la salida.
import bpy, math, os, sys, time, json
from mathutils import Vector, Matrix

_T0 = time.time()
def paso(t): print(f'PASO {time.time()-_T0:6.1f}s {t}', flush=True)

def lin(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c) + (1.0,)

def nuevo(nombre):
    m = bpy.data.materials.new(nombre); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); return m, nt.nodes, nt.links

def mat_simple(nombre, color, metal=0.0, rug=0.5, emi=0.0):
    m, N, L = nuevo(nombre); o = N.new('ShaderNodeOutputMaterial'); b = N.new('ShaderNodeBsdfPrincipled')
    b.inputs['Base Color'].default_value = lin(color); b.inputs['Metallic'].default_value = metal; b.inputs['Roughness'].default_value = rug
    if emi: b.inputs['Emission Color'].default_value = lin(color); b.inputs['Emission Strength'].default_value = emi
    L.new(b.outputs[0], o.inputs['Surface']); return m

HOJAS = ('grass', 'sapling', 'fir', 'pine', 'shrub', 'bush', 'fern', 'plant', 'weed', 'flower', 'leaf', 'branch', 'reed', 'cactus')

def vegetal(o, nombre):
    """Arregla los materiales de un modelo importado de Poly Haven: nada es metal, y las hojas dejan pasar la luz
    (a contraluz, una hoja fina sin translucidez sale negra)."""
    hoja = any(h in nombre for h in HOJAS)
    for m in [sl.material for sl in getattr(o, "material_slots", []) if sl.material and sl.material.use_nodes]:
        nt = m.node_tree
        for n in [n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED']:
            for lk in list(n.inputs['Metallic'].links): nt.links.remove(lk)
            n.inputs['Metallic'].default_value = 0.0
            if not hoja or m.get('hoja'): continue
            sal = [lk for lk in nt.links if lk.from_node == n and lk.to_node.type == 'OUTPUT_MATERIAL']
            if not sal: continue
            tr = nt.nodes.new('ShaderNodeBsdfTranslucent'); mx = nt.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value = 0.4
            base = n.inputs['Base Color']
            if base.links: nt.links.new(base.links[0].from_socket, tr.inputs['Color'])
            else: tr.inputs['Color'].default_value = base.default_value
            dst = sal[0].to_socket; nt.links.remove(sal[0])
            nt.links.new(n.outputs[0], mx.inputs[1]); nt.links.new(tr.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], dst)
            m['hoja'] = 1

def suave(u): u = max(0.0, min(1.0, u)); return u * u * (3 - 2 * u)

def tramo(t, spec, defecto=0.0):
    """spec = [t0, t1, valor]: 0 antes de t0, valor después de t1, suave entre medias. None: defecto."""
    if not spec: return defecto
    t0, t1, v = spec
    return v * suave((t - t0) / max(1e-3, t1 - t0))

def preparar_render(muestras=64, fps=30):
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
    sc.cycles.samples = muestras; sc.cycles.use_denoising = True
    sc.cycles.denoiser = 'OPTIX' if prefs.compute_device_type == 'OPTIX' else 'OPENIMAGEDENOISE'
    sc.cycles.max_bounces = 6; sc.cycles.volume_step_rate = 4.0; sc.cycles.transparent_max_bounces = 32
    sc.render.use_persistent_data = True
    sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
    sc.render.fps = fps
    sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 0.35
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
    sc.render.image_settings.file_format = 'PNG'
    return sc

def camara(sc, lente=32, fstop=4.0):
    cam = bpy.data.cameras.new("cam"); cam.sensor_fit = 'VERTICAL'; cam.sensor_height = 36; cam.lens = lente
    cam.dof.use_dof = fstop > 0; cam.dof.aperture_fstop = max(fstop, 0.5)
    co = bpy.data.objects.new("cam", cam); sc.collection.objects.link(co); sc.camera = co
    mira = bpy.data.objects.new("mira", None); sc.collection.objects.link(mira)
    tt = co.constraints.new('TRACK_TO'); tt.target = mira; tt.track_axis = 'TRACK_NEGATIVE_Z'; tt.up_axis = 'UP_Y'
    cam.dof.focus_object = mira
    return co, mira

def color_final(sc, neblina=True, mundo_lejos=(0.62, 0.70, 0.80, 1)):
    """El color de la casa: neblina por profundidad, brillo suave, más saturación y un punto cálido."""
    sc.use_nodes = True; ct = sc.node_tree; ct.nodes.clear()
    rl = ct.nodes.new('CompositorNodeRLayers'); out = ct.nodes.new('CompositorNodeComposite')
    img = rl.outputs['Image']
    if neblina:
        sc.view_layers[0].use_pass_z = True
        mr = ct.nodes.new('CompositorNodeMapRange'); mr.inputs['From Min'].default_value = 25; mr.inputs['From Max'].default_value = 220
        mr.inputs['To Min'].default_value = 0; mr.inputs['To Max'].default_value = 0.3; mr.use_clamp = True
        ct.links.new(rl.outputs['Depth'], mr.inputs['Value'])
        cm = ct.nodes.new('CompositorNodeMath'); cm.operation = 'LESS_THAN'; cm.inputs[1].default_value = 800
        ct.links.new(rl.outputs['Depth'], cm.inputs[0])
        fm = ct.nodes.new('CompositorNodeMath'); fm.operation = 'MULTIPLY'
        ct.links.new(mr.outputs[0], fm.inputs[0]); ct.links.new(cm.outputs[0], fm.inputs[1])
        br = ct.nodes.new('CompositorNodeMixRGB'); br.inputs[2].default_value = mundo_lejos
        ct.links.new(fm.outputs[0], br.inputs[0]); ct.links.new(img, br.inputs[1]); img = br.outputs[0]
    gl = ct.nodes.new('CompositorNodeGlare'); gl.glare_type = 'FOG_GLOW'; gl.quality = 'MEDIUM'; gl.mix = -0.85; gl.threshold = 0.9
    ct.links.new(img, gl.inputs['Image'])
    hs = ct.nodes.new('CompositorNodeHueSat'); hs.inputs['Saturation'].default_value = 1.3; hs.inputs['Value'].default_value = 1.04
    cb = ct.nodes.new('CompositorNodeColorBalance'); cb.correction_method = 'LIFT_GAMMA_GAIN'
    cb.gain = (1.05, 1.0, 0.93); cb.lift = (1.0, 1.0, 1.02)
    ct.links.new(gl.outputs['Image'], hs.inputs['Image']); ct.links.new(hs.outputs['Image'], cb.inputs['Image'])
    ct.links.new(cb.outputs['Image'], out.inputs['Image'])

# ---------------------------------------------------------------- anclas: cámara y puntos por fotograma, en ejes de three
_C = Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, -1, 0, 0), (0, 0, 0, 1)))   # Blender (Z arriba) → three (Y arriba)
def a_three(v): return [round(v.x, 4), round(v.z, 4), round(-v.y, 4)]

def exportar_anclas(sc, nf, fps, puntos, ruta):
    """puntos: {nombre: función() → Vector del mundo de Blender}. Deja {fps, fov, cam, anclas} para el motor."""
    cam = sc.camera; datos = {"fps": fps, "fov": round(math.degrees(2 * math.atan(cam.data.sensor_height / 2 / cam.data.lens)), 4),
                              "cam": [], "anclas": {k: [] for k in puntos}}
    for f in range(1, nf + 1):
        sc.frame_set(f)
        m = _C @ cam.matrix_world
        datos["cam"].append([round(m[r][c], 5) for c in range(4) for r in range(4)])
        for k, fn in puntos.items():
            try: datos["anclas"][k].append(a_three(fn()))
            except Exception as e: datos["anclas"][k].append([0, 0, 0])
    with open(ruta, "w") as fh: json.dump(datos, fh)
    print("ANCLAS", ruta, len(datos["cam"]), "fotogramas,", ", ".join(puntos))

def renderizar(sc, nf, modo, sal, nombre, f_foto=None):
    sc.frame_start, sc.frame_end = 1, nf
    os.makedirs(sal, exist_ok=True)
    if modo == "fotos":
        f = f_foto or max(1, int(nf * 0.6)); sc.frame_set(f)
        sc.render.filepath = f"{sal}/{nombre}.png"; bpy.ops.render.render(write_still=True); paso(f'foto {nombre}')
    else:
        os.makedirs(f"{sal}/cuadros_{nombre}", exist_ok=True)
        sc.render.filepath = f"{sal}/cuadros_{nombre}/f_"
        bpy.ops.render.render(animation=True); paso(f'video {nombre}')
