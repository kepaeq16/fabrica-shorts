// Modo realista (`crearCorto({ estilo: 'realista' })`): lo que el motor de dibujos no tenía y hace falta para explicar
// máquinas con aspecto de render técnico.
//   - luz de entorno (PMREM) de estudio o de cielo: el metal refleja algo y las sombras no son negras;
//   - pieza `modelo`: un .glb de verdad (con licencia: ver herramientas/modelos.py), medido, apoyado y con sus partes;
//   - pieza `maniqui`: persona sin cara, para la escala y los puestos de la tripulación;
//   - por plano: `rayosX` (el blindaje se vuelve cristal), `corte` (sección), `resalta` (una parte se ilumina) y
//     `particulas` (gases, fogonazo, humo, polvo, chispas): todo función pura del tiempo.
// La infografía (cotas, etiquetas, conos...) va aparte, en hud.js.
import * as THREE from './tres.js';
import { GLTFLoader } from '../vendor/addons/GLTFLoader.js';
import { clone as clonarConEsqueleto } from '../vendor/addons/SkeletonUtils.js';
import { registrar } from './registro.js';
import { Pieza } from './ayudas.js';
import { limita, escalon, ruido1, rad } from './util.js';
import { DETALLE, conDetalle } from './detalle.js';
import { Explosiones } from './explosion.js';

// ---------------------------------------------------------------------------------------------------------------------
// Luz de entorno
// ---------------------------------------------------------------------------------------------------------------------
function escenaEstudio() {
  const e = new THREE.Scene();
  const basico = (c, k = 1) => new THREE.MeshBasicMaterial({ color: new THREE.Color(c).multiplyScalar(k), side: THREE.BackSide });
  const sala = new THREE.Mesh(new THREE.BoxGeometry(30, 14, 30), basico('#121316'));
  sala.position.y = 6; e.add(sala);
  const panel = (tam, en, gira, k) => {
    const m = new THREE.Mesh(new THREE.PlaneGeometry(...tam), new THREE.MeshBasicMaterial({ color: new THREE.Color(1, 0.98, 0.95).multiplyScalar(k), side: THREE.DoubleSide }));
    m.position.set(...en); m.rotation.set(...gira.map(rad)); e.add(m);
  };
  panel([10, 10], [2, 12.8, 2], [90, 0, 0], 4.2);         // caja de luz grande arriba
  panel([2.2, 10], [-13, 5, -6], [0, 70, 0], 7);          // tira de contraluz izquierda
  panel([2.2, 10], [13, 5, -8], [0, -70, 0], 5.5);        // tira de contraluz derecha
  panel([8, 3], [0, 3, 14.5], [0, 180, 0], 1.2);          // relleno suave de frente
  return e;
}

function escenaCielo() {
  const e = new THREE.Scene();
  const m = new THREE.ShaderMaterial({
    side: THREE.BackSide, depthWrite: false,
    vertexShader: 'varying vec3 vDir; void main() { vDir = normalize( position ); gl_Position = projectionMatrix * modelViewMatrix * vec4( position, 1.0 ); }',
    fragmentShader: `varying vec3 vDir; void main() {
      float y = vDir.y;
      vec3 arriba = vec3( 0.55, 0.68, 0.95 ) * 1.1, horizonte = vec3( 1.25, 1.2, 1.12 ), suelo = vec3( 0.22, 0.2, 0.18 );
      vec3 c = y > 0.0 ? mix( horizonte, arriba, pow( y, 0.6 ) ) : mix( horizonte * 0.6, suelo, pow( -y, 0.4 ) );
      gl_FragColor = vec4( c, 1.0 ); }`,
  });
  e.add(new THREE.Mesh(new THREE.SphereGeometry(50, 32, 16), m));
  return e;
}

/** Texturas de entorno ya filtradas, por tipo: { estudio, cielo }. Una vez por corto. */
export function crearEntornos(renderer) {
  const pm = new THREE.PMREMGenerator(renderer);
  const r = { estudio: pm.fromScene(escenaEstudio(), 0.02).texture, cielo: pm.fromScene(escenaCielo(), 0.02).texture };
  pm.dispose();
  return r;
}

// ---------------------------------------------------------------------------------------------------------------------
// Modelos .glb
// ---------------------------------------------------------------------------------------------------------------------
const MODELOS = new Map();   // archivo → gltf.scene ya cargado

/** Lista los .glb que pide una definición de corto (piezas `modelo` de sus platós y `def.modelos`). */
export function modelosDe(def) {
  const lista = new Set(def.modelos || []);
  const mira = (entrada) => {
    const [que, o] = Array.isArray(entrada) ? entrada : [entrada, {}];
    if (que === 'modelo' && o && o.archivo) lista.add(o.archivo);
  };
  for (const pd of Object.values(def.platos || {})) for (const e of pd.piezas || []) mira(e);
  return [...lista];
}

/** Carga los .glb (rutas relativas al index.html) antes de montar los platós. */
export async function cargarModelos(lista) {
  const cargador = new GLTFLoader();
  await Promise.all(lista.filter((a) => !MODELOS.has(a)).map(async (archivo) => {
    let gltf;
    try { gltf = await cargador.loadAsync(archivo); } catch (e) { throw new Error(`no puedo cargar el modelo «${archivo}»: ${e && e.message ? e.message : e}`); }
    MODELOS.set(archivo, gltf.scene);
  }));
}

/** Los nombres de los nodos de un modelo cargado (para elegir sus partes). */
export function nodosDe(archivo) {
  const s = MODELOS.get(archivo); if (!s) return [];
  const r = []; s.traverse((o) => { if (o !== s) r.push(o.name || '(sin nombre)'); }); return r;
}

function buscaNodo(raiz, nombre) {
  // el cargador de three limpia los nombres (quita . : / [ ] y cambia los espacios por _): se busca igual
  let exacto = null, parecido = null; const n = String(nombre).toLowerCase().replace(/\s/g, '_').replace(/[\[\].:\/]/g, '');
  raiz.traverse((o) => { const on = (o.name || '').toLowerCase(); if (!exacto && on === n) exacto = o; else if (!parecido && on.includes(n)) parecido = o; });
  return exacto || parecido;
}

registrar('modelo', {
  mundo: 'realista',
  desc: 'Un modelo 3D de verdad (.glb). Se mide y se apoya en el suelo con el morro hacia +X. `largo` = metros de largo (la medida horizontal mayor); `giro` = grados para que mire a +X si viene girado; `partes: { torreta: "Turret", canon: { nodo: "Gun", pivote: "base" } }` (pivote: base, centro, trasera u origen); `ocultar: ["Nodo"]`; `pintura: "#4b5320"` tiñe los materiales; `rugosidad`. Con `detalle`: `manto` 0..1 (nieve o polvo que le cae encima; por defecto 0,5), `desgaste` 0..1 y `grano` 0..1.',
  op: { archivo: '', largo: 0, giro: 0, partes: {}, ocultar: [], pintura: null, rugosidad: null, sombra: true, manto: 0.5, desgaste: 0.7, grano: 0.5 },
}, (o) => {
  if (!o.archivo) throw new Error('la pieza «modelo» necesita `archivo` (un .glb dentro de la escena, p. ej. "modelos/sherman.glb")');
  const base = MODELOS.get(o.archivo);
  if (!base) throw new Error(`el modelo «${o.archivo}» no está cargado (¿falta en modelos/ o el nombre está mal?)`);
  const copia = clonarConEsqueleto(base);
  const grupo = new THREE.Group(); grupo.name = 'modelo:' + o.archivo;
  const giro = new THREE.Group(); giro.rotation.y = rad(o.giro || 0); giro.add(copia); grupo.add(giro);
  for (const n of o.ocultar || []) { const x = buscaNodo(copia, n); if (x) x.visible = false; else console.warn(`[motor] modelo ${o.archivo}: no hay nodo «${n}» para ocultar`); }
  // medir con lo visible, escalar y apoyar: centro en x/z, base en y = 0
  grupo.updateMatrixWorld(true);
  const caja = new THREE.Box3();
  copia.traverse((m) => { if (m.isMesh && m.visible) { m.geometry.computeBoundingBox(); const b = m.geometry.boundingBox.clone().applyMatrix4(m.matrixWorld); caja.union(b); } });
  const tam = caja.getSize(new THREE.Vector3());
  const k = o.largo ? o.largo / Math.max(tam.x, tam.z, 1e-6) : 1;
  giro.scale.setScalar(k);
  const c = caja.getCenter(new THREE.Vector3());
  giro.position.set(-c.x * k, -caja.min.y * k, -c.z * k);
  // materiales: propios de esta copia (rayos X y cortes los tocan), sombras
  const tinte = o.pintura ? new THREE.Color(o.pintura) : null;
  copia.traverse((m) => {
    if (!m.isMesh) return;
    m.castShadow = !!o.sombra; m.receiveShadow = true;
    const uno = (mt) => { const x = mt.clone(); if (tinte && x.color) x.color.multiply(tinte); if (o.rugosidad !== null && 'roughness' in x) x.roughness = o.rugosidad; if (DETALLE.activo && x.isMeshStandardMaterial && !x.transparent) conDetalle(x, { manto: o.manto, desgaste: o.desgaste, grano: o.grano }); return x; };
    m.material = Array.isArray(m.material) ? m.material.map(uno) : uno(m.material);
  });
  grupo.updateMatrixWorld(true);
  // partes con su pivote
  const partes = {};
  for (const [nombre, def] of Object.entries(o.partes || {})) {
    const d = typeof def === 'string' ? { nodo: def } : def;
    const nodo = buscaNodo(copia, d.nodo);
    if (!nodo) { console.warn(`[motor] modelo ${o.archivo}: no hay nodo «${d.nodo}» para la parte «${nombre}» (nodos: ${nodosDe(o.archivo).slice(0, 40).join(', ')})`); continue; }
    const piv = new THREE.Group(); piv.name = 'parte:' + nombre;
    const b = new THREE.Box3().setFromObject(nodo);
    const pv = d.pivote || 'base';
    const p = pv === 'origen' ? nodo.getWorldPosition(new THREE.Vector3())
      : pv === 'centro' ? b.getCenter(new THREE.Vector3())
      : pv === 'trasera' ? new THREE.Vector3(b.min.x, (b.min.y + b.max.y) / 2, (b.min.z + b.max.z) / 2)
      : new THREE.Vector3((b.min.x + b.max.x) / 2, b.min.y, (b.min.z + b.max.z) / 2);
    if (Array.isArray(d.en)) p.set(...d.en);
    grupo.worldToLocal(p); piv.position.copy(p);
    nodo.parent.add(piv); grupo.attach(piv);   // el pivote vive en el espacio del grupo
    piv.attach(nodo);
    partes[nombre] = piv;
  }
  grupo.userData.partes = partes;
  grupo.userData.modelo = o.archivo;
  return grupo;
});

// ---------------------------------------------------------------------------------------------------------------------
// Maniquí: persona sin cara para dar escala y enseñar puestos
// ---------------------------------------------------------------------------------------------------------------------
registrar('maniqui', {
  mundo: 'realista',
  desc: 'Persona sin cara (1,75 m) para la escala y los puestos: `pose`: de_pie, sentado, agachado, cargando (brazos al frente), senala (brazo derecho al frente). Mira a +Z. `color` del uniforme, `casco: true`.',
  op: { pose: 'de_pie', color: '#5d6650', piel: '#b9a089', casco: true, alto: 1.75 },
}, (o) => {
  const p = new Pieza('maniqui');
  const k = o.alto / 1.75, u = { color: o.color }, s = { color: o.piel };
  const sentado = o.pose === 'sentado', agachado = o.pose === 'agachado';
  const cadera = sentado ? 0.5 : agachado ? 0.62 : 0.92;
  // piernas
  if (sentado) {
    for (const x of [-0.1, 0.1]) { p.caja({ tam: [0.15, 0.15, 0.46], en: [x * k, (cadera - 0.08) * k, 0.2 * k], ...u }); p.caja({ tam: [0.14, 0.44, 0.14], en: [x * k, 0.02 * k, 0.42 * k], ...u }); }
  } else if (agachado) {
    for (const x of [-0.1, 0.1]) { p.caja({ tam: [0.15, 0.42, 0.15], en: [x * k, 0.22 * k, 0.12 * k], gira: [-50, 0, 0], ...u }); p.caja({ tam: [0.14, 0.4, 0.14], en: [x * k, 0, 0.02 * k], ...u }); }
  } else for (const x of [-0.1, 0.1]) p.caja({ tam: [0.15, cadera * k, 0.16], en: [x * k, 0, 0], ...u });
  // tronco, cabeza, casco
  p.caja({ tam: [0.42 * k, 0.58 * k, 0.24 * k], en: [0, cadera * k, 0], ...u });
  p.cilindro({ radio: 0.055 * k, alto: 0.08 * k, en: [0, (cadera + 0.58) * k, 0], ...s });
  p.esfera({ radio: 0.11 * k, en: [0, (cadera + 0.76) * k, 0.01 * k], achata: 1.15, ...s });
  if (o.casco) p.esfera({ radio: 0.135 * k, en: [0, (cadera + 0.79) * k, 0], media: true, achata: 0.75, color: '#4a5240' });
  // brazos
  const hombro = (cadera + 0.53) * k;
  for (const lado of [-1, 1]) {
    const x = lado * 0.27 * k;
    const alFrente = o.pose === 'cargando' || (o.pose === 'senala' && lado > 0) || sentado;
    if (alFrente) p.caja({ tam: [0.11 * k, 0.11 * k, 0.6 * k], en: [x, hombro - 0.12 * k, 0.28 * k], ...u });
    else p.caja({ tam: [0.11 * k, 0.6 * k, 0.11 * k], en: [x, hombro - 0.6 * k, 0], ...u });
  }
  return p.fin();
});

// ---------------------------------------------------------------------------------------------------------------------
// Efectos por plano sobre las piezas: rayos X, corte y resalte
// ---------------------------------------------------------------------------------------------------------------------
const V_FANTASMA = /* glsl */ `
varying vec3 vN; varying vec3 vV;
#include <common>
#include <clipping_planes_pars_vertex>
void main() {
  vec4 mv = modelViewMatrix * vec4( position, 1.0 );
  vec4 mvPosition = mv;                       // lo pide el recorte de three (corte + rayos X a la vez)
  vN = normalize( normalMatrix * normal ); vV = -mv.xyz;
  gl_Position = projectionMatrix * mv;
  #include <clipping_planes_vertex>
}`;
const F_FANTASMA = /* glsl */ `
uniform vec3 uColor; uniform float uK; uniform float uRelleno;
varying vec3 vN; varying vec3 vV;
#include <clipping_planes_pars_fragment>
void main() {
  #include <clipping_planes_fragment>
  float f = pow( 1.0 - abs( dot( normalize( vN ), normalize( vV ) ) ), 2.2 );
  gl_FragColor = vec4( uColor * ( uRelleno + 1.6 * f ), uK * ( uRelleno + 0.9 * f ) );
}`;
function matFantasma(color) {
  return new THREE.ShaderMaterial({
    vertexShader: V_FANTASMA, fragmentShader: F_FANTASMA, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, clipping: true,
    uniforms: { uColor: { value: new THREE.Color(color) }, uK: { value: 0 }, uRelleno: { value: 0.06 } },
  });
}

function mallasDe(g) { const r = []; g.traverse((m) => { if (m.isMesh && !m.userData.fantasma) r.push(m); }); return r; }
function cadaMaterial(m, fn) { if (Array.isArray(m.material)) m.material.forEach(fn); else fn(m.material); }

/** Estado propio de una malla para los efectos: guarda cómo era su material y su fantasma. */
function estadoDe(m) {
  let e = m.userData._real;
  if (e) return e;
  // material propio (las piezas del kit comparten material por caché)
  const copia = (x) => { const c = x.clone(); c.onBeforeCompile = x.onBeforeCompile; if (Object.prototype.hasOwnProperty.call(x, 'customProgramCacheKey')) c.customProgramCacheKey = x.customProgramCacheKey; return c; };
  if (!m.userData.matPropio) { m.material = Array.isArray(m.material) ? m.material.map(copia) : copia(m.material); m.userData.matPropio = true; }
  const orig = [];
  cadaMaterial(m, (x) => {
    orig.push({ transparent: x.transparent, opacity: x.opacity, depthWrite: x.depthWrite, side: x.side });
    // cara de atrás del corte: color de sección
    const previo = x.onBeforeCompile, clavePrevia = x.customProgramCacheKey ? x.customProgramCacheKey.bind(x) : () => '';
    x.userData.uCorte = { value: new THREE.Color('#2b2d31') };
    x.onBeforeCompile = (sh, r) => {
      if (previo) previo.call(x, sh, r);
      sh.uniforms.uColorCorte = x.userData.uCorte;
      sh.fragmentShader = sh.fragmentShader.replace('void main() {', 'uniform vec3 uColorCorte;\nvoid main() {');
      if (sh.fragmentShader.includes('#include <dithering_fragment>')) sh.fragmentShader = sh.fragmentShader.replace('#include <dithering_fragment>', '#include <dithering_fragment>\n#ifdef DOUBLE_SIDED\nif ( !gl_FrontFacing ) gl_FragColor = vec4( uColorCorte, 1.0 );\n#endif');
    };
    x.customProgramCacheKey = () => clavePrevia() + '|corte';
    x.needsUpdate = true;
  });
  const fantasma = new THREE.Mesh(m.geometry, matFantasma('#9fd8ff'));
  fantasma.userData.fantasma = true; fantasma.renderOrder = 20; fantasma.visible = false; fantasma.frustumCulled = m.frustumCulled;
  fantasma.raycast = () => {};
  if (m.isSkinnedMesh) fantasma.visible = false;
  m.add(fantasma);
  e = m.userData._real = { orig, fantasma, sucio: false };
  return e;
}

function restablece(m) {
  const e = m.userData._real; if (!e || !e.sucio) return;
  let i = 0;
  cadaMaterial(m, (x) => { const o = e.orig[i++]; x.transparent = o.transparent; x.opacity = o.opacity; x.depthWrite = o.depthWrite; if (x.side !== o.side) { x.side = o.side; x.needsUpdate = true; } if (x.clippingPlanes && x.clippingPlanes.length) { x.clippingPlanes = null; x.needsUpdate = true; } });
  e.fantasma.visible = false; e.fantasma.material.clippingPlanes = null;
  m.renderOrder = 0; e.sucio = false;
}

/** Entrada y salida suaves de un efecto que va de `t0` a `t1` (con `entra` y `sale` segundos). */
export function envolvente(t, t0, t1, entra = 0.35, sale = 0.3) {
  if (t < t0 || t > t1) return 0;
  return escalon(t0, t0 + entra, t) * (1 - escalon(t1 - sale, t1, t));
}

/**
 * Aplica los efectos de un plano en el instante t. `resolver(nombre)` da el objeto de una pieza o de una parte
 * ('tanque' o 'tanque.torreta'). `T(x)` convierte tiempos del plano. Devuelve si ha hecho falta el recorte.
 */
export class EfectosReales {
  constructor() { this.tocadas = new Set(); this.planosCorte = new Map(); }

  aplicar(pl, t, resolver, T) {
    for (const m of this.tocadas) restablece(m);
    this.tocadas.clear();
    let recorte = false;
    const tiempos = (e) => ({ t0: T(e.desde ?? pl.de), t1: e.hasta !== undefined ? T(e.hasta) : pl.a });
    // corte
    for (const e of pl.corte || []) {
      const { t0, t1 } = tiempos(e);
      const k = envolvente(t, t0, t1 + 0.0001, e.abre === false ? 0.001 : 0.6, 0.001);
      if (k <= 0) continue;
      for (const nombre of [].concat(e.pieza)) {
        const obj = resolver(nombre); if (!obj) continue;
        const caja = new THREE.Box3().setFromObject(obj);
        const eje = new THREE.Vector3(...normalDe(e.quita || '+z'));          // hacia lo que se quita
        const c = caja.getCenter(new THREE.Vector3());
        if (Array.isArray(e.en)) c.set(...e.en);
        if (typeof e.desplaza === 'number') c.addScaledVector(eje, e.desplaza);
        const medio = caja.getSize(new THREE.Vector3()).length() * 0.6;
        // el plano entra desde fuera (no corta nada) hasta su sitio
        const dentro = c.clone().addScaledVector(eje, (1 - k) * medio);
        const plano = new THREE.Plane().setFromNormalAndCoplanarPoint(eje.clone().negate(), dentro);
        recorte = true;
        for (const m of mallasDe(obj)) {
          const st = estadoDe(m); st.sucio = true; this.tocadas.add(m);
          cadaMaterial(m, (x) => {
            if (!x.clippingPlanes || x.clippingPlanes[0] !== plano) { x.clippingPlanes = [plano]; x.clipShadows = true; x.needsUpdate = true; }
            if (x.side !== THREE.DoubleSide) { x.side = THREE.DoubleSide; x.needsUpdate = true; }
            if (x.userData.uCorte) x.userData.uCorte.value.set(e.color || '#2b2d31');
          });
          st.fantasma.material.clippingPlanes = [plano];
        }
      }
    }
    // rayos X
    for (const e of pl.rayosX || []) {
      const { t0, t1 } = tiempos(e);
      const k = envolvente(t, t0, t1) * (e.fuerza ?? 1);
      if (k <= 0) continue;
      const fuera = new Set();
      for (const n of e.excepto || []) { const o = resolver(String(e.pieza) + '.' + n) || resolver(n); if (o) for (const m of mallasDe(o)) fuera.add(m); }
      const obj = resolver(e.pieza); if (!obj) continue;
      for (const m of mallasDe(obj)) {
        if (fuera.has(m)) continue;
        const st = estadoDe(m); st.sucio = true; this.tocadas.add(m);
        const op = 1 - 0.92 * k;
        cadaMaterial(m, (x) => { if (!x.transparent) { x.transparent = true; x.needsUpdate = true; } x.opacity = op; x.depthWrite = k < 0.5; });
        m.renderOrder = 15;
        st.fantasma.visible = true; st.fantasma.material.uniforms.uK.value = k; st.fantasma.material.uniforms.uRelleno.value = 0.05;
        st.fantasma.material.uniforms.uColor.value.set(e.color || '#9fd8ff');
      }
    }
    // resaltar una pieza o una parte
    for (const e of pl.resalta || []) {
      const { t0, t1 } = tiempos(e);
      let k = envolvente(t, t0, t1, 0.25, 0.25);
      if (k <= 0) continue;
      if (e.pulso !== false) k *= 0.75 + 0.25 * Math.sin((t - t0) * 6.0);
      const obj = resolver(e.parte ? e.pieza + '.' + e.parte : e.pieza); if (!obj) continue;
      for (const m of mallasDe(obj)) {
        const st = estadoDe(m); st.sucio = true; this.tocadas.add(m);
        st.fantasma.visible = true; st.fantasma.material.uniforms.uK.value = k; st.fantasma.material.uniforms.uRelleno.value = e.relleno ?? 0.35;
        st.fantasma.material.uniforms.uColor.value.set(e.color || '#3fd8ff');
      }
    }
    return recorte;
  }
}

function normalDe(q) {
  if (Array.isArray(q)) { const v = new THREE.Vector3(...q).normalize(); return [v.x, v.y, v.z]; }
  const m = /^([+-])([xyz])$/.exec(String(q).trim());
  if (!m) throw new Error(`corte: «quita» tiene que ser '+x', '-x', '+y', '-y', '+z', '-z' o un vector (es «${q}»)`);
  const v = [0, 0, 0]; v['xyz'.indexOf(m[2])] = m[1] === '+' ? 1 : -1; return v;
}

// ---------------------------------------------------------------------------------------------------------------------
// Partículas realistas: gases y fuego que recorren un camino (dentro de un corte), fogonazo, humo, polvo, chispas
// ---------------------------------------------------------------------------------------------------------------------
function texturaSuave(dura = 0.0) {
  const c = document.createElement('canvas'); c.width = c.height = 128;
  const g = c.getContext('2d'), gr = g.createRadialGradient(64, 64, 0, 64, 64, 64);
  gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(limita(0.25 + dura), 'rgba(255,255,255,0.7)'); gr.addColorStop(1, 'rgba(255,255,255,0)');
  g.fillStyle = gr; g.fillRect(0, 0, 128, 128);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}
function texturaHumo() {
  const c = document.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d');
  for (let i = 0; i < 14; i++) {
    const x = 64 + (ruido1(i, 1) - 0.5) * 50, y = 64 + (ruido1(i, 2) - 0.5) * 50, r = 22 + ruido1(i, 3) * 26;
    const gr = g.createRadialGradient(x, y, 0, x, y, r); gr.addColorStop(0, 'rgba(255,255,255,0.35)'); gr.addColorStop(1, 'rgba(255,255,255,0)');
    g.fillStyle = gr; g.beginPath(); g.arc(x, y, r, 0, 7); g.fill();
  }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}

const TIPOS_PARTICULA = ['flujo', 'fogonazo', 'humo', 'polvo', 'chispas', 'explosion', 'salpicadura'];

export class Particulas {
  constructor() {
    this.grupo = new THREE.Group(); this.grupo.name = 'particulas'; this.grupo.renderOrder = 30;
    this.tex = { suave: texturaSuave(), humo: texturaHumo() };
    this.pool = []; this.usadas = 0;
  }
  _sprite(aditivo) {
    let s = this.pool[this.usadas];
    if (!s) {
      s = new THREE.Sprite(new THREE.SpriteMaterial({ map: this.tex.suave, transparent: true, depthWrite: false, fog: false }));
      this.pool.push(s); this.grupo.add(s);
    }
    this.usadas++;
    const m = s.material;
    const bl = aditivo ? THREE.AdditiveBlending : THREE.NormalBlending;
    if (m.blending !== bl) { m.blending = bl; m.needsUpdate = true; }
    s.visible = true; s.renderOrder = aditivo ? 31 : 30;
    return s;
  }
  _pon(x, y, z, tam, color, alfa, aditivo, humo = false, giro = 0) {
    const s = this._sprite(aditivo);
    s.position.set(x, y, z); s.scale.set(tam, tam, 1);
    s.material.map = humo ? this.tex.humo : this.tex.suave; s.material.rotation = giro;
    s.material.color.set(color); if (aditivo) s.material.color.multiplyScalar(2.2);
    s.material.opacity = limita(alfa); s.material.depthTest = true;
    return s;
  }
  /** `lista`: las partículas del plano ya resueltas ({ tipo, t0, t1, ... con puntos en el mundo }). */
  actualizar(lista, t) {
    this.usadas = 0;
    const ex = lista.filter((e) => (e.tipo === 'explosion' || e.tipo === 'salpicadura') && t >= e.t0 && t <= e.t1);
    if (ex.length && !this.expl) { this.expl = new Explosiones(); this.grupo.add(this.expl.malla); }
    if (this.expl) { this.expl.empieza(); for (const e of ex) if (e.tipo === 'salpicadura') this.expl.salpica(e, t - e.t0, (x, y, z, tam, color, alfa, giro) => this._pon(x, y, z, tam, color, alfa, false, true, giro)); else this.expl.pinta(e, t - e.t0, (x, y, z, tam, color, alfa) => { this._pon(x, y, z, tam, color, alfa, true).material.depthTest = false; }, (x, y, z, tam, color, alfa, giro) => this._pon(x, y, z, tam, color, alfa, false, true, giro)); this.expl.acaba(); }
    for (const e of lista) {
      if (e.tipo === 'explosion' || e.tipo === 'salpicadura') continue;
      if (t < e.t0 || t > e.t1 + (e.tipo === 'humo' ? 2.5 : 0.6)) continue;
      const s = t - e.t0, n = e.n;
      if (e.tipo === 'flujo') {
        // un chorro que recorre el camino (gases del disparo, aceite, aire): de cabeza a cola, con la cabeza brillante
        const largo = e.largo, vel = e.vel, fin = e.t1 - e.t0, frente = s * vel;
        const apaga = 1 - escalon(fin - 0.25, fin + 0.3, s);
        for (let i = 0; i < n; i++) {
          const fase = i / n;
          const atras = frente - fase * largo;              // la cabeza entra primero; después el chorro es continuo
          if (atras < 0) continue;
          const d = frente < largo ? atras : ((atras % largo) + largo) % largo;
          const k = d / largo, p = e.curva.getPointAt(Math.min(0.9999, k));
          const j = e.ancho * 0.5;
          const tam = e.ancho * (2.2 + ruido1(i, 3)) * (1 - 0.3 * k);
          const cabeza = frente < largo && fase < 0.08;
          this._pon(p.x + (ruido1(i, 7) - 0.5) * j, p.y + (ruido1(i, 8) - 0.5) * j, p.z + (ruido1(i, 9) - 0.5) * j, tam * (cabeza ? 1.5 : 1), cabeza || ruido1(i, 4) < 0.25 ? e.cabeza || '#ffe7b0' : e.color, (0.55 + 0.35 * ruido1(i, 5)) * apaga, true);
        }
      } else if (e.tipo === 'fogonazo') {
        const k = s / 0.18; if (k > 1) continue;
        const a = 1 - k;
        for (let i = 0; i < 6; i++) {
          const d = (i / 5) * e.escala * 1.4 * (0.4 + k);
          this._pon(e.en.x + e.dir.x * d, e.en.y + e.dir.y * d, e.en.z + e.dir.z * d, e.escala * (1.3 - i * 0.15) * (0.6 + k * 0.6), i < 2 ? '#fff4d0' : '#ff9a3a', a, true);
        }
      } else if (e.tipo === 'humo') {
        for (let i = 0; i < n; i++) {
          const nace = (i / n) * Math.max(0.01, e.t1 - e.t0), vida = 2.2;
          const q = (s - nace) / vida; if (q < 0 || q > 1) continue;
          const sube = e.dir.clone().multiplyScalar(q * e.escala * 2.5);
          const x = e.en.x + sube.x + (ruido1(i, 1) - 0.5) * e.escala * q * 2, y = e.en.y + sube.y + q * e.escala * 0.8, z = e.en.z + sube.z + (ruido1(i, 2) - 0.5) * e.escala * q * 2;
          this._pon(x, y, z, e.escala * (0.6 + q * 2.2), e.color, Math.sin(q * Math.PI) * 0.75, false, true, ruido1(i, 4) * 6 + q);
        }
      } else if (e.tipo === 'polvo') {
        const k = s / 1.6; if (k > 1) continue;
        for (let i = 0; i < n; i++) {
          const a = (i / n) * Math.PI * 2 + ruido1(i, 3), r = e.escala * (0.3 + 2.2 * (1 - Math.pow(1 - k, 3))) * (0.7 + ruido1(i, 5) * 0.6);
          this._pon(e.en.x + Math.cos(a) * r, e.en.y + 0.15 + k * e.escala * 0.4 * ruido1(i, 6), e.en.z + Math.sin(a) * r, e.escala * (0.8 + k * 1.6), e.color, (1 - k) * 0.7, false, true, a);
        }
      } else if (e.tipo === 'chispas') {
        const k = s / 0.6; if (k > 1) continue;
        for (let i = 0; i < n; i++) {
          const a = ruido1(i, 1) * Math.PI * 2, b = ruido1(i, 2) * Math.PI * 0.5, v = 3 + ruido1(i, 3) * 5;
          const d = new THREE.Vector3(Math.cos(a) * Math.cos(b), Math.sin(b), Math.sin(a) * Math.cos(b)).add(e.dir).normalize();
          const tt = k * 0.6;
          this._pon(e.en.x + d.x * v * tt, e.en.y + d.y * v * tt - 4.9 * tt * tt, e.en.z + d.z * v * tt, 0.06 * e.escala, '#ffc46b', 1 - k, true);
        }
      }
    }
    for (let i = this.usadas; i < this.pool.length; i++) this.pool[i].visible = false;
  }
}

/** Prepara las partículas de un plano: resuelve puntos y caminos. `P(x)` da un punto del mundo (Vector3). */
export function prepararParticulas(lista, T, P, pl) {
  return (lista || []).map((e) => {
    if (!TIPOS_PARTICULA.includes(e.tipo)) throw new Error(`partícula desconocida: «${e.tipo}». Las que hay: ${TIPOS_PARTICULA.join(', ')}`);
    const t0 = T(e.t ?? e.desde ?? pl.de), t1 = e.hasta !== undefined ? T(e.hasta) : t0 + (e.dur ?? { flujo: 0.9, fogonazo: 0.2, humo: 2.0, polvo: 1.6, chispas: 0.6, explosion: 6, salpicadura: 2.2 }[e.tipo]);
    const r = { tipo: e.tipo, t0, t1, n: e.n ?? { flujo: 90, humo: 14, polvo: 16, chispas: 24, fogonazo: 6 }[e.tipo], color: e.color || { flujo: '#ff7a1a', humo: '#55524d', polvo: '#a89a85' }[e.tipo] || '#ffffff', escala: e.escala ?? 1 };
    if (e.tipo === 'salpicadura') Object.assign(r, { agua: e.color || '#8fd0ea', espuma: e.espuma || '#f7fcff', semilla: e.semilla ?? 1 });
    if (e.tipo === 'explosion') Object.assign(r, { humo: e.color || '#5d574f', humo2: e.humo2 || '#7b736a', tierra: e.tierra || '#6e5236', tierra2: e.tierra2 || '#4d3a28', polvo: e.polvo || '#b9a98d', fuego: e.fuego ?? 1, semilla: e.semilla ?? 1 });
    r.dir = new THREE.Vector3(...(e.dir || [0, 1, 0])).normalize();
    if (e.tipo === 'flujo') {
      const pts = (e.camino || []).map((q) => P(q));
      if (pts.length < 2) throw new Error('partícula «flujo»: `camino` necesita al menos dos puntos');
      r.curva = new THREE.CatmullRomCurve3(pts, false, 'catmullrom', 0.2); r.largo = r.curva.getLength();
      r.vel = e.vel ?? r.largo / Math.max(0.2, (t1 - t0) * 0.6); r.ancho = e.ancho ?? 0.12;
    } else r.en = P(e.en);
    return r;
  });
}
