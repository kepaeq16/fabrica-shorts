# La máquina: importar el .glb, ponerla en metros con el morro a +X, separar sus partes (torreta, cañón, casco, ruedas,
# cadena), colgar los pivotes, hacer la oruga de eslabones de verdad, pintarla y moverla.
# Lo propio de cada modelo va en modelo.json (formato/BLENDER.md § 3):
#   { "glb": "maus.glb", "giro": 90, "largo": 10.1,      (el largo real en metros, cañón incluido: obligatorio)
#     "partes": { "torreta": ["Turret"], "canon": ["Gun"], "casco": ["Hull"], "cadena": ["Material.004"], "ruedas": ["Material.001"] },
#     "camuflaje": ["#ae9a6a", "#4c5634", "#68432f"], "cruz": { "x": -0.9, "z": 1.45 } }
# (los textos de «partes» se buscan en el nombre del objeto; lo que no casa con nada es «tren»: el resto del chasis)
import bpy, bmesh, math, random
from mathutils import Vector, Matrix
from comun import lin, nuevo, paso

def caja(objs):
    lo = Vector((1e9,) * 3); hi = Vector((-1e9,) * 3)
    for o in objs:
        for v in o.data.vertices:
            for i in range(3): lo[i] = min(lo[i], v.co[i]); hi[i] = max(hi[i], v.co[i])
    return lo, hi

def cuelga(hijo, padre):
    bpy.context.view_layer.update()
    mw = hijo.matrix_world.copy(); hijo.parent = padre; hijo.matrix_parent_inverse = padre.matrix_world.inverted(); hijo.matrix_world = mw

class Tanque:
    def __init__(self, sc, modelo, ruta_glb):
        self.sc = sc; self.m = modelo
        paso('importar')
        antes = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=ruta_glb)
        nuevos = [o for o in bpy.data.objects if o not in antes]
        mallas = [o for o in nuevos if o.type == 'MESH']
        # el linaje (los nombres de los padres) se apunta antes de soltarlas: hay modelos cuyas mallas se llaman todas igual
        # («defaultMaterial») y la pieza la dice el padre («turret», «hull»: el KV-2 del catálogo)
        linaje = {}
        for o in mallas:
            p, ns = o.parent, []
            while p is not None: ns.append(p.name); p = p.parent
            linaje[o] = " ".join(ns)
        # «quitar»: lo que sobra del modelo (un suelo o una sombra pegados, como el «Plane001» del KV-2), por nombre o linaje
        quitar = [k.replace(" ", "_") for k in modelo.get("quitar", [])]
        if quitar:
            fuera = [o for o in mallas if any(k in (o.name + " " + linaje[o]).replace(" ", "_") for k in quitar)]
            print("QUITO", len(fuera), "mallas:", sorted({o.name for o in fuera})[:6])
            for o in fuera: mallas.remove(o); nuevos.remove(o); bpy.data.objects.remove(o, do_unlink=True)
        for o in mallas:
            if o.data.users > 1: o.data = o.data.copy()
            mw = o.matrix_world.copy(); o.parent = None; o.data.transform(mw); o.matrix_world = Matrix.Identity(4)
        for o in nuevos:
            if o.type != 'MESH': bpy.data.objects.remove(o, do_unlink=True)
        R = Matrix.Rotation(math.radians(modelo.get("giro", 90)), 4, 'Z')
        for o in mallas: o.data.transform(R)
        lo, hi = caja(mallas)
        L0 = hi.x - lo.x
        print("MODELO mide", round(L0, 2), "de largo tal cual viene")
        if not modelo.get("largo") and not 4.0 <= L0 <= 14.0:
            # cada .glb viene a su escala; sin el largo real el tanque sale enano o gigante al lado de los soldaditos (tiger-i,
            # 09-12-2026: el soldadito parecía el doble de grande que el Tiger)
            raise SystemExit(f"el modelo mide {L0:.2f} de largo: pon en modelo.json «largo» (metros, del morro del cañón a la trasera)")
        if modelo.get("largo"):
            k = modelo["largo"] / max(1e-6, hi.x - lo.x)
            for o in mallas: o.data.transform(Matrix.Scale(k, 4))
            lo, hi = caja(mallas)
        for o in mallas: o.data.transform(Matrix.Translation(Vector((-(lo.x + hi.x) / 2, -(lo.y + hi.y) / 2, -lo.z))))
        self.lo, self.hi = caja(mallas); self.mallas = mallas
        claves = modelo.get("partes") or {}
        def que(o):   # primero por el nombre del objeto; si no casa, por el de sus materiales
            # espacios y guiones bajos valen lo mismo: el .glb dice «Tiger H1 Head» y `modelos.py nodos` lo enseña como
            # «Tiger_H1_Head» (tiger-i, 09-12-2026: ninguna parte casaba y el plano se caía)
            for n in (o.name, " ".join(s.material.name for s in o.material_slots if s.material), linaje.get(o, "")):
                n = n.replace(" ", "_")
                for rol in ("torreta", "canon", "casco", "cadena", "ruedas"):
                    if any(k.replace(" ", "_") in n for k in claves.get(rol, [])): return rol
            return "tren"
        self.partes = {o: que(o) for o in mallas}
        roles = sorted(set(self.partes.values()))
        print("TANQUE", tuple(round(x, 2) for x in self.lo), tuple(round(x, 2) for x in self.hi), roles)
        # «canon_en_torreta»: true cuando el modelo trae el cañón pegado a la torreta (el KV-2 del catálogo): gira con ella,
        # sin alza ni retroceso propios, y la boca se busca en la malla de la torreta
        en_torreta = bool(modelo.get("canon_en_torreta")) and "canon" not in roles
        for r in ("torreta",) + (() if en_torreta else ("canon",)):
            if r not in roles:
                raise RuntimeError(f"el modelo no tiene «{r}»: revisa «partes» en modelo.json"
                                   + ("; si el cañón viene pegado a la torreta, pon \"canon_en_torreta\": true" if r == "canon" else ""))
        # raíz y pivotes
        self.raiz = bpy.data.objects.new("tanque", None); sc.collection.objects.link(self.raiz)
        self.tor = [o for o in mallas if self.partes[o] == 'torreta']; self.can = [o for o in mallas if self.partes[o] == 'canon']
        tl, th = caja(self.tor)
        cl, ch = caja(self.can) if self.can else self._canon_de_torreta(tl, th)
        self.tl, self.th, self.cl, self.ch = tl, th, cl, ch
        self.piv_t = bpy.data.objects.new("piv_torreta", None); sc.collection.objects.link(self.piv_t)
        self.piv_t.location = ((tl.x + th.x) / 2, (tl.y + th.y) / 2, tl.z); self.piv_t.parent = self.raiz
        self.piv_c = bpy.data.objects.new("piv_canon", None); sc.collection.objects.link(self.piv_c)
        self.piv_c.location = (cl.x + 0.35, (cl.y + ch.y) / 2, (cl.z + ch.z) / 2)
        for o in mallas:
            o.parent = self.raiz
            for p in o.data.polygons: p.use_smooth = True
        cuelga(self.piv_c, self.piv_t)
        for o in self.tor: cuelga(o, self.piv_t)
        for o in self.can: cuelga(o, self.piv_c)
        self.boca_local = Vector((ch.x, (cl.y + ch.y) / 2, (cl.z + ch.z) / 2))   # la boca del cañón, en coordenadas de malla
        self.can_ref = self.can[0] if self.can else self.tor[0]   # la malla que lleva la boca (la torreta si el cañón va pegado)
        self.casco = [o for o in mallas if self.partes[o] == 'casco']
        self._ruedas(); self._oruga()

    # ------------------------------------------------------------------------------------------------ ruedas
    def _ruedas(self):
        paso('ruedas')
        self.ruedas = []
        for o in [o for o in self.mallas if self.partes[o] == 'ruedas']:
            bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
            bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.separate(type='LOOSE')
            bpy.ops.object.mode_set(mode='OBJECT')
            for p in bpy.context.selected_objects:
                self.partes[p] = 'ruedas'
                l, h = caja([p]); d = h - l
                if d.z > 0.3 and abs(d.x - d.z) < 0.15 * max(d.x, d.z) and d.y < 0.7 * d.x:
                    self.ruedas.append((p, (l + h) / 2, d.z / 2))
        for p, c, r in self.ruedas:
            piv = bpy.data.objects.new("piv_rueda", None); self.sc.collection.objects.link(piv); piv.location = c; piv.parent = self.raiz
            cuelga(p, piv); p["radio"] = r; p["piv"] = piv.name
        print("RUEDAS", len(self.ruedas))

    # ------------------------------------------------------------------------------------------------ oruga de eslabones
    def _oruga(self, paso_esl=0.2, grosor=0.09):
        paso('eslabones')
        cad = [o for o in self.mallas if self.partes[o] == 'cadena']
        pts = [v.co.copy() for o in cad for v in o.data.vertices]
        if len(pts) < 20:   # sin cadena en el modelo: el bucle sale de las ruedas
            pts = []
            for p, c, r in self.ruedas:
                for s in (-1, 1): pts += [Vector((c.x + s * r, c.y, c.z - r)), Vector((c.x + s * r, c.y, c.z + r))]
        for o in cad: o.hide_render = True
        ml, N, L = nuevo("eslabon")
        ol = N.new('ShaderNodeOutputMaterial'); bl = N.new('ShaderNodeBsdfPrincipled')
        bl.inputs['Metallic'].default_value = 0.7; bl.inputs['Roughness'].default_value = 0.5
        tc = N.new('ShaderNodeTexCoord'); nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 9
        L.new(tc.outputs['Object'], nz.inputs['Vector'])
        cr = N.new('ShaderNodeValToRGB'); e = cr.color_ramp.elements
        e[0].position = 0.42; e[0].color = lin('#6b655c'); e[1].position = 0.62; e[1].color = lin('#3a2e22')
        L.new(nz.outputs['Fac'], cr.inputs['Fac']); L.new(cr.outputs['Color'], bl.inputs['Base Color']); L.new(bl.outputs[0], ol.inputs['Surface'])
        self.bucles = []
        for lado in (-1, 1):
            ps = [v for v in pts if v.y * lado > 0]
            if len(ps) < 4: continue
            x0, x1 = min(v.x for v in ps), max(v.x for v in ps); z0, z1 = min(v.z for v in ps), max(v.z for v in ps)
            y0, y1 = min(v.y for v in ps), max(v.y for v in ps)
            if y1 - y0 < 0.3: y0, y1 = (y0 + y1) / 2 - 0.35, (y0 + y1) / 2 + 0.35
            r = max(0.15, (z1 - z0 - grosor) / 2); zc = (z0 + z1) / 2
            xf, xr = x1 - r - grosor / 2, x0 + r + grosor / 2
            a = xf - xr; Lb = 2 * a + 2 * math.pi * r
            n = max(8, round(Lb / paso_esl)); p_ = Lb / n
            bm = bmesh.new(); ancho = (y1 - y0) * 0.96
            def cubo(c, t): bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Translation(c) @ Matrix.Diagonal(Vector((t[0], t[1], t[2], 1))))
            cubo(Vector((0, 0, 0)), (p_ * 0.8, ancho, grosor * 0.7))
            cubo(Vector((0, 0, -grosor * 0.45)), (p_ * 0.28, ancho * 0.98, grosor * 0.35))
            cubo(Vector((0, 0, grosor * 0.5)), (p_ * 0.45, ancho * 0.16, grosor * 0.6))
            me = bpy.data.meshes.new(f"eslabon_{lado}"); bm.to_mesh(me); bm.free(); me.materials.append(ml)
            objs = []
            for i in range(n):
                ob = bpy.data.objects.new(f"eslabon_{lado}_{i}", me); self.sc.collection.objects.link(ob); ob.parent = self.raiz; objs.append(ob)
            self.bucles.append(dict(x0=xr, xf=xf, zc=zc, r=r, a=a, L=Lb, paso=p_, y=(y0 + y1) / 2, objs=objs))
            print("ORUGA", lado, "largo", round(Lb, 2), "eslabones", n)

    @staticmethod
    def en_bucle(b, s):
        s %= b['L']; a, r = b['a'], b['r']
        if s < a: return b['x0'] + s, b['zc'] - r, 0.0
        s -= a
        if s < math.pi * r: u = s / r; return b['xf'] + r * math.sin(u), b['zc'] - r * math.cos(u), -u
        s -= math.pi * r
        if s < a: return b['xf'] - s, b['zc'] + r, -math.pi
        s -= a; u = s / r
        return b['x0'] - r * math.sin(u), b['zc'] + r * math.cos(u), -math.pi - u

    # ------------------------------------------------------------------------------------------------ pintura
    def pintar(self):
        paso('materiales')
        m = self.m; cols = m.get("camuflaje") or ["#ae9a6a", "#4c5634", "#68432f"]
        while len(cols) < 3: cols = cols + cols[-1:]
        cruz = m.get("cruz", {"x": -0.9, "z": 1.45})
        def textura_de(o):
            for s in o.material_slots:
                if s.material and s.material.use_nodes:
                    for n in s.material.node_tree.nodes:
                        if n.type == 'TEX_IMAGE' and n.image: return n.image
            return None
        for o in [o for o in self.sc.objects if o.type == 'MESH' and self.partes.get(o) and self.partes[o] != 'cadena']:
            tipo = self.partes[o]; img = textura_de(o)
            mat, N, L = nuevo(f"m_{tipo}_{o.name[-6:]}")
            out = N.new('ShaderNodeOutputMaterial'); bs = N.new('ShaderNodeBsdfPrincipled')
            tc = N.new('ShaderNodeTexCoord'); tc.object = self.piv_t if tipo == 'torreta' else self.piv_c if tipo == 'canon' else self.raiz
            if img:
                uv = N.new('ShaderNodeUVMap'); ti = N.new('ShaderNodeTexImage'); ti.image = img; ti.interpolation = 'Cubic'
                L.new(uv.outputs['UV'], ti.inputs['Vector'])
                lum = N.new('ShaderNodeRGBToBW'); L.new(ti.outputs['Color'], lum.inputs['Color']); lumo = lum.outputs['Val']
            else:
                v = N.new('ShaderNodeValue'); v.outputs[0].default_value = 0.45; lumo = v.outputs[0]
            det = N.new('ShaderNodeMath'); det.operation = 'MULTIPLY_ADD'; det.inputs[1].default_value = 0.9; det.inputs[2].default_value = 0.6
            L.new(lumo, det.inputs[0])
            if tipo in ('casco', 'torreta', 'canon', 'tren'):
                def onda(escala, dist, sem, rot, umbral=0.5):
                    mp = N.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = rot; mp.inputs['Location'].default_value = (sem, sem * 0.6, 0)
                    L.new(tc.outputs['Object'], mp.inputs['Vector'])
                    w = N.new('ShaderNodeTexWave'); w.wave_type = 'BANDS'; w.bands_direction = 'DIAGONAL'
                    w.inputs['Scale'].default_value = escala; w.inputs['Distortion'].default_value = dist
                    w.inputs['Detail'].default_value = 4; w.inputs['Detail Scale'].default_value = 2.2; w.inputs['Detail Roughness'].default_value = 0.6
                    L.new(mp.outputs['Vector'], w.inputs['Vector'])
                    r = N.new('ShaderNodeValToRGB'); r.color_ramp.interpolation = 'B_SPLINE'
                    e = r.color_ramp.elements; e[0].position = umbral; e[0].color = (0, 0, 0, 1); e[1].position = umbral + 0.04; e[1].color = (1, 1, 1, 1)
                    L.new(w.outputs['Fac'], r.inputs['Fac']); return r.outputs['Color']
                c1 = N.new('ShaderNodeMixRGB'); c1.inputs['Color1'].default_value = lin(cols[0]); c1.inputs['Color2'].default_value = lin(cols[1])
                L.new(onda(0.3, 3.2, 3.1, (0.2, 0.1, 0.5), 0.55), c1.inputs['Fac'])
                base = N.new('ShaderNodeMixRGB'); base.inputs['Color2'].default_value = lin(cols[2])
                L.new(c1.outputs['Color'], base.inputs['Color1']); L.new(onda(0.26, 3.6, 11.7, (0.1, 0.3, -0.6), 0.68), base.inputs['Fac'])
                col = base.outputs['Color']
            else:
                rgb = N.new('ShaderNodeRGB'); rgb.outputs[0].default_value = lin(m.get("color_otros", '#8f845f')); col = rgb.outputs[0]
            pinta = N.new('ShaderNodeMixRGB'); pinta.blend_type = 'MULTIPLY'; pinta.inputs['Fac'].default_value = 1
            L.new(col, pinta.inputs['Color1']); L.new(det.outputs[0], pinta.inputs['Color2'])
            ao = N.new('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value = 0.4; ao.samples = 8
            aor = N.new('ShaderNodeMapRange'); aor.inputs['From Min'].default_value = 0.25; aor.inputs['From Max'].default_value = 0.95
            aor.inputs['To Min'].default_value = 0.35; aor.inputs['To Max'].default_value = 0
            L.new(ao.outputs['AO'], aor.inputs['Value'])
            su = N.new('ShaderNodeMixRGB'); su.inputs['Color2'].default_value = lin('#3b3125')
            L.new(pinta.outputs['Color'], su.inputs['Color1']); L.new(aor.outputs['Result'], su.inputs['Fac'])
            sep = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], sep.inputs['Vector'])
            rn = N.new('ShaderNodeTexNoise'); rn.inputs['Scale'].default_value = 2.8; rn.inputs['Detail'].default_value = 7
            L.new(tc.outputs['Object'], rn.inputs['Vector'])
            zz = N.new('ShaderNodeMath'); zz.operation = 'MULTIPLY_ADD'; zz.inputs[1].default_value = 0.7
            L.new(rn.outputs['Fac'], zz.inputs[0]); L.new(sep.outputs['Z'], zz.inputs[2])
            bm = N.new('ShaderNodeMapRange'); bm.inputs['From Min'].default_value = 1.5; bm.inputs['From Max'].default_value = 0.95; bm.inputs['To Max'].default_value = float(m.get("barro_fuerza", 0.85))
            L.new(zz.outputs[0], bm.inputs['Value'])
            ba = N.new('ShaderNodeMixRGB'); ba.inputs['Color2'].default_value = lin(m.get("barro", '#5d4a33'))   # el barro de abajo
            L.new(su.outputs['Color'], ba.inputs['Color1']); L.new(bm.outputs['Result'], ba.inputs['Fac'])
            geo = N.new('ShaderNodeNewGeometry')
            pr = N.new('ShaderNodeMapRange'); pr.inputs['From Min'].default_value = 0.52; pr.inputs['From Max'].default_value = 0.58
            L.new(geo.outputs['Pointiness'], pr.inputs['Value'])
            gn = N.new('ShaderNodeTexNoise'); gn.inputs['Scale'].default_value = 16; gn.inputs['Detail'].default_value = 8
            L.new(tc.outputs['Object'], gn.inputs['Vector'])
            gm = N.new('ShaderNodeMath'); gm.operation = 'MULTIPLY'; L.new(pr.outputs['Result'], gm.inputs[0]); L.new(gn.outputs['Fac'], gm.inputs[1])
            gr = N.new('ShaderNodeMath'); gr.operation = 'GREATER_THAN'; gr.inputs[1].default_value = 0.4; L.new(gm.outputs[0], gr.inputs[0])
            ca = N.new('ShaderNodeMixRGB'); ca.inputs['Color2'].default_value = lin('#625c55')
            L.new(ba.outputs['Color'], ca.inputs['Color1']); L.new(gr.outputs[0], ca.inputs['Fac'])
            colf = ca.outputs['Color']
            if cruz and tipo in ('casco', 'tren'):
                def mm(op, a, b=None):
                    n = N.new('ShaderNodeMath'); n.operation = op
                    for i, v in enumerate((a, b)):
                        if v is None: continue
                        if isinstance(v, (int, float)): n.inputs[i].default_value = v
                        else: L.new(v, n.inputs[i])
                    return n.outputs[0]
                ax = mm('ABSOLUTE', mm('SUBTRACT', sep.outputs['X'], cruz["x"])); az = mm('ABSOLUTE', mm('SUBTRACT', sep.outputs['Z'], cruz["z"]))
                def cr_(a, l): return mm('MAXIMUM', mm('MULTIPLY', mm('LESS_THAN', ax, a), mm('LESS_THAN', az, l)), mm('MULTIPLY', mm('LESS_THAN', az, a), mm('LESS_THAN', ax, l)))
                g2 = N.new('ShaderNodeNewGeometry'); sn = N.new('ShaderNodeSeparateXYZ'); L.new(g2.outputs['Normal'], sn.inputs['Vector'])
                lado = mm('GREATER_THAN', mm('ABSOLUTE', sn.outputs['Y']), 0.75)
                k1 = N.new('ShaderNodeMixRGB'); k1.inputs['Color2'].default_value = lin('#d9d4c4')
                L.new(mm('MULTIPLY', cr_(0.13, 0.38), lado), k1.inputs['Fac']); L.new(colf, k1.inputs['Color1'])
                k2 = N.new('ShaderNodeMixRGB'); k2.inputs['Color2'].default_value = lin('#1c1b19')
                L.new(mm('MULTIPLY', cr_(0.085, 0.335), lado), k2.inputs['Fac']); L.new(k1.outputs['Color'], k2.inputs['Color1'])
                colf = k2.outputs['Color']
            L.new(colf, bs.inputs['Base Color'])
            me = N.new('ShaderNodeMath'); me.operation = 'MULTIPLY'; me.inputs[1].default_value = 0.85
            L.new(gr.outputs[0], me.inputs[0]); L.new(me.outputs[0], bs.inputs['Metallic'])
            ru = N.new('ShaderNodeMapRange'); ru.inputs['To Min'].default_value = 0.5; ru.inputs['To Max'].default_value = 0.82
            L.new(rn.outputs['Fac'], ru.inputs['Value']); L.new(ru.outputs['Result'], bs.inputs['Roughness'])
            bu = N.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = 0.25; bu.inputs['Distance'].default_value = 0.02
            L.new(lumo, bu.inputs['Height']); L.new(bu.outputs['Normal'], bs.inputs['Normal'])
            L.new(bs.outputs[0], out.inputs['Surface'])
            o.data.materials.clear(); o.data.materials.append(mat)

    # ------------------------------------------------------------------------------------------------ movimiento
    def animar(self, nf, fps, x_de, torreta=None, canon=None, retroceso=None, cabeceo=None):
        """x_de(t): dónde está el tanque (su avance en X). torreta(t), canon(t): grados. retroceso(t): metros que el cañón
        retrocede. cabeceo(t): grados de balanceo hacia atrás (el disparo). Todo por fotograma, con claves lineales."""
        paso('animacion')
        R, PT, PC = self.raiz, self.piv_t, self.piv_c
        for f in range(1, nf + 1):
            t = (f - 1) / fps
            x = x_de(t); mov = abs(x_de(t + 0.05) - x) > 1e-4
            R.location = (x, 0, 0.004 * math.sin(t * 9) if mov else 0); R.keyframe_insert('location', frame=f)
            cb = math.radians(cabeceo(t)) if cabeceo else 0.0
            R.rotation_euler = ((0.0025 * math.sin(t * 5.3)) if mov else 0, (0.003 * math.sin(t * 3.7) if mov else 0) - cb, 0)
            R.keyframe_insert('rotation_euler', frame=f)
            d = x - x_de(0)
            for p, c, r in self.ruedas:
                piv = bpy.data.objects[p["piv"]]; piv.rotation_euler = (0, d / r, 0); piv.keyframe_insert('rotation_euler', frame=f)
            PT.rotation_euler = (0, 0, math.radians(torreta(t) if torreta else 0)); PT.keyframe_insert('rotation_euler', frame=f)
            PC.rotation_euler = (0, -math.radians(canon(t) if canon else 0), 0); PC.keyframe_insert('rotation_euler', frame=f)
            for o in self.can:
                o.delta_location = (-(retroceso(t) if retroceso else 0), 0, 0); o.keyframe_insert('delta_location', frame=f)
        paso('oruga_anim')
        for b in self.bucles:
            for i, ob in enumerate(b['objs']):
                ad = ob.animation_data_create(); ac = bpy.data.actions.new(ob.name); ad.action = ac
                fx = ac.fcurves.new('location', index=0); fy = ac.fcurves.new('location', index=1)
                fz = ac.fcurves.new('location', index=2); fr = ac.fcurves.new('rotation_euler', index=1)
                cx, cy, cz, crr = [], [], [], []; prev = None
                for f in range(1, nf + 1):
                    t = (f - 1) / fps
                    x, z, ang = self.en_bucle(b, i * b['paso'] - (x_de(t) - x_de(0)))
                    if prev is not None:
                        while ang - prev > math.pi: ang -= 2 * math.pi
                        while ang - prev < -math.pi: ang += 2 * math.pi
                    prev = ang
                    cx += [f, x]; cy += [f, b['y']]; cz += [f, z]; crr += [f, ang]
                for fc, co in ((fx, cx), (fy, cy), (fz, cz), (fr, crr)):
                    fc.keyframe_points.add(nf); fc.keyframe_points.foreach_set('co', co)
                    for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
                    fc.update()

    # ------------------------------------------------------------------------------------------------ anclas
    def boca(self):
        return self.can_ref.matrix_world @ self.boca_local
    def _canon_de_torreta(self, tl, th):
        """La caja del cañón cuando viene pegado a la torreta: desde la boca (lo más adelantado) hacia atrás mientras la
        torreta, cortada en rodajas de 10 cm, sea estrecha (menos de 0,7 m de ancho): donde se ensancha empieza la torreta."""
        pts = [v.co for o in self.tor for v in o.data.vertices]
        punta = [p for p in pts if p.x > th.x - 0.15] or pts
        y0 = sum(p.y for p in punta) / len(punta); z0 = sum(p.z for p in punta) / len(punta)
        r = max(0.08, (max(p.z for p in punta) - min(p.z for p in punta)) / 2)
        x = th.x
        while x - 0.1 > tl.x:
            rod = [p.y for p in pts if x - 0.1 < p.x <= x]
            if rod and max(rod) - min(rod) > 0.7: break
            x -= 0.1
        print("CAÑÓN pegado a la torreta: de", round(x, 2), "a", round(th.x, 2), "· boca a", round(z0, 2), "m de alto")
        return Vector((x, y0 - r, z0 - r)), Vector((th.x, y0 + r, z0 + r))
    def anclas(self):
        lo, hi, R = self.lo, self.hi, self.raiz
        cl_, ch_ = caja(self.casco) if self.casco else (lo, hi)
        def en(v): return lambda: R.matrix_world @ Vector(v)
        return {
            "tanque": en(((lo.x + hi.x) / 2, 0, (lo.z + hi.z) / 2)),
            "torreta": lambda: self.piv_t.matrix_world @ Vector((0, 0, (self.th.z - self.tl.z) * 0.6)),
            "canon": self.boca,
            "casco": en(((lo.x + hi.x) / 2, 0, ch_.z)),
            "frontal": en((hi.x - 0.2, 0, (cl_.z + ch_.z) / 2)),
            "oruga": en((hi.x - 1.2, lo.y + 0.25, 0.35)),
            "ruedas": en(((lo.x + hi.x) / 2, lo.y + 0.25, 0.55)),
            "motor": en((lo.x + 1.2, 0, ch_.z)),
            "trasera": en((lo.x + 0.2, 0, (cl_.z + ch_.z) / 2)),
        }
