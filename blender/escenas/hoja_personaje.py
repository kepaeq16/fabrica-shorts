# Hoja de personaje del soldadito: cinco poses y tres acabados. blender -b -P hoja.py -- fotos <salida>
import bpy, math, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.stdout.reconfigure(line_buffering=True)
import personaje as P
args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SAL = args[1] if len(args) > 1 else "/trabajo/salida"
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.render.engine = 'CYCLES'
pr = bpy.context.preferences.addons['cycles'].preferences
for t in ('OPTIX', 'CUDA'):
    try:
        pr.compute_device_type = t; pr.get_devices()
        if any(d.type == t for d in pr.devices): break
    except Exception: pass
for d in pr.devices: d.use = d.type != 'CPU'
sc.cycles.device = 'GPU'; sc.cycles.samples = 160; sc.cycles.use_denoising = True
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080

w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs['Color'].default_value = P._lin('#cfd6de'); w.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.7
bpy.ops.mesh.primitive_plane_add(size=200); suelo = bpy.context.active_object
ms = P._mat('suelo', '#c9cfd6', 0.6, ss=0); suelo.data.materials.append(ms)
def luz(n, e, s, loc, rot):
    l = bpy.data.lights.new(n, 'AREA'); l.energy = e; l.size = s
    o = bpy.data.objects.new(n, l); sc.collection.objects.link(o); o.location = loc; o.rotation_euler = rot
luz("clave", 1800, 4, (6, -5, 6), (math.radians(50), 0, math.radians(50)))
luz("relleno", 700, 6, (6, 6, 3), (math.radians(70), 0, math.radians(130)))
luz("contra", 900, 3, (-5, 0, 5), (math.radians(-45), 0, math.radians(90)))

verde = P.plastico()
gris = P.plastico('#6f7466', '#565a50', 'gris')
cristal = P.esmerilado()
asiento = P._mat('asiento', '#6b5a44', 0.7, ss=0)
fila = [('firmes', verde), ('senala', verde), ('prismaticos', verde), ('volante', gris), ('cargando', gris), ('sentado', cristal)]
for i, (pose, m) in enumerate(fila):
    y = (i - (len(fila) - 1) / 2) * 1.45
    sent = pose in ('sentado', 'volante', 'cargando')
    z = 0.62 if sent else 0
    P.soldadito(f"s{i}", pose, m, alto=1.75, loc=(0, y, z), giro=math.radians(-12))
    if sent:
        bpy.ops.mesh.primitive_cube_add(size=1, location=(-0.05, y, z / 2)); c = bpy.context.active_object
        c.scale = (0.55, 0.6, z); c.data.materials.append(asiento)
cam = bpy.data.cameras.new("c"); cam.lens = 50
co = bpy.data.objects.new("c", cam); sc.collection.objects.link(co); sc.camera = co
co.location = (13.5, -3.2, 2.6); co.rotation_euler = (math.radians(84), 0, math.radians(76.5))
os.makedirs(SAL, exist_ok=True)
sc.render.filepath = f"{SAL}/hoja.png"; bpy.ops.render.render(write_still=True)
# primer plano de la cara
co.location = (3.0, -4.6, 1.5); co.rotation_euler = (math.radians(86), 0, math.radians(72))
cam.lens = 70; sc.render.resolution_x, sc.render.resolution_y = 1080, 1080
sc.render.filepath = f"{SAL}/cara.png"; bpy.ops.render.render(write_still=True)
print("HECHO")
