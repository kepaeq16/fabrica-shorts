// Kit · mundo «detalle»: lo que llena un plató en el detalle alto (`crearCorto({ estilo: 'realista', detalle: true })`):
// árboles con ramas de verdad, matas que mueve el viento, piedras, un campamento (tienda, cajas, bidones, fogata, camión,
// cabaña, postes) y soldaditos de fondo que trabajan solos. Formas de dibujo, colores vivos; nada de fotos ni escaneos.
import * as THREE from '../src/tres.js';
import { Pieza } from '../src/ayudas.js';
import { tex } from '../src/pintura.js';
import { registrar } from '../src/registro.js';
import { azar, tono, mezclaColor, ruido1 } from '../src/util.js';
import { DETALLE, ajustaDetalle } from '../src/detalle.js';
import { CAPA } from '../src/materiales.js';

const M = 'detalle';
let _vaho = null;
/** Una nubecilla blanda (varias manchas juntas), para el aliento y el vapor de cerca. */
function texVaho() {
  if (_vaho) return _vaho;
  const c = document.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d');
  for (let i = 0; i < 11; i++) { const x = 64 + (ruido1(i, 1) - 0.5) * 48, y = 64 + (ruido1(i, 2) - 0.5) * 44, r = 18 + ruido1(i, 3) * 22, gr = g.createRadialGradient(x, y, 0, x, y, r); gr.addColorStop(0, 'rgba(255,255,255,0.4)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); }
  _vaho = new THREE.CanvasTexture(c); _vaho.colorSpace = THREE.SRGBColorSpace; return _vaho;
}
const listo = (g, o) => (DETALLE.activo ? ajustaDetalle(g, o) : g);

// ---- vegetación ----
/** Falda de ramas: un cono de borde dentado que cae, con las puntas más claras que lo de dentro. */
function falda(p, { y, radio, alto, puntas, r, color, cae = 0.34 }) {
  const v = [], n = puntas * 2;
  const borde = Array.from({ length: n }, (_, i) => { const a = (i / n) * Math.PI * 2, k = i % 2 ? r.entre(0.62, 0.74) : r.entre(0.9, 1.14); return [Math.cos(a) * radio * k, y - (i % 2 ? 0 : radio * cae * r.entre(0.75, 1.2)), Math.sin(a) * radio * k]; });
  const med = Array.from({ length: n }, (_, i) => { const a = (i / n) * Math.PI * 2, k = 0.46 * r.entre(0.92, 1.1); return [Math.cos(a) * radio * k, y + alto * 0.42 + (i % 2 ? -0.03 : 0.05) * alto, Math.sin(a) * radio * k]; });
  const cima = [0, y + alto, 0], hueco = [0, y + alto * 0.12, 0];
  const tri = (a, b, c) => v.push(...a, ...b, ...c);
  for (let i = 0; i < n; i++) { const j = (i + 1) % n; tri(cima, med[j], med[i]); tri(med[i], med[j], borde[i]); tri(med[j], borde[j], borde[i]); tri(borde[i], borde[j], hueco); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(v), 3)); g.computeVertexNormals();
  p._mete(g, { color, plana: true }, true);
}

registrar('abeto', { mundo: M, desc: 'Abeto frondoso (7 m): siete faldas de ramas dentadas que caen, tronco y ramas secas abajo. Con `manto: "nieve"` se nieva solo. `semilla` lo cambia; `calvo` 0..1 le quita ramas de abajo.', op: { alto: 7, color: '#2f6b45', semilla: 1, calvo: 0.2 } }, (o) => {
  const p = new Pieza('abeto'), r = azar(o.semilla * 13 + 5), H = o.alto, y0 = H * (0.08 + 0.16 * o.calvo), pisos = 7;
  p.torno({ perfil: [[H * 0.04, 0], [H * 0.026, H * 0.06], [H * 0.018, H * 0.6], [H * 0.004, H * 0.95]], lados: 7, plana: true, color: '#5d4433' });
  for (let i = 0; i < 5; i++) { const a = r() * 360, y = y0 * r.entre(0.45, 0.95); p.cilindro({ radio: H * 0.004, radio2: 0.002, alto: H * r.entre(0.05, 0.09), lados: 4, en: [0, y, 0], gira: [0, a, -r.entre(70, 105)], color: '#6b5140' }); }
  for (let i = 0; i < pisos; i++) {
    const k = i / (pisos - 1), rad = H * (0.235 * Math.pow(1 - k, 0.85) + 0.035);
    falda(p, { y: y0 + (H * 0.9 - y0) * (k * 0.86 + 0.05), radio: rad * r.entre(0.94, 1.07), alto: H * (0.2 - 0.05 * k), puntas: 11 - Math.round(k * 4), r, color: mezclaColor(tono(o.color, 0.78 + k * 0.3 + r.entre(-0.05, 0.05)), '#8fbf5a', k * 0.1) });
  }
  return listo(p.fin(), { desgaste: 0.25, grano: 0.3 });
});

/** Una bola de hojas: icosaedro con bultos, más clara arriba. */
function bola(p, { en, radio, r, color }) {
  const g = new THREE.IcosahedronGeometry(radio, 2), q = g.attributes.position, s = r() * 100;
  for (let i = 0; i < q.count; i++) {
    const x = q.getX(i), y = q.getY(i), z = q.getZ(i), k = 0.86 + 0.3 * ruido1(Math.round(x / radio * 90) + s * 7, Math.round(y / radio * 90) * 31 + Math.round(z / radio * 90));
    q.setXYZ(i, x * k, y * k * 0.88, z * k);
  }
  p._mete(g, { en, color, plana: true }, true);
}

registrar('arbol_frondoso', { mundo: M, desc: 'Árbol de hoja (6 m): tronco que se abre en ramas y copa de muchas bolas de hojas facetadas, claras arriba y oscuras abajo. `color`, `semilla`; `pelado: true` lo deja sin hojas (invierno o guerra).', op: { alto: 6, color: '#5b9a35', tronco: '#6b4f3a', semilla: 1, pelado: false } }, (o) => {
  const p = new Pieza('arbol_frondoso'), r = azar(o.semilla * 17 + 3), H = o.alto, ht = H * r.entre(0.34, 0.42);
  p.torno({ perfil: [[H * 0.075, 0], [H * 0.042, H * 0.05], [H * 0.034, ht * 0.7], [H * 0.03, ht]], lados: 8, plana: true, color: o.tronco });
  for (let i = 0; i < 4; i++) { const a = i * 90 + r.entre(-20, 20); p.cilindro({ radio: H * 0.018, radio2: 0.01, alto: H * 0.12, lados: 5, en: [Math.cos(a * 0.01745) * H * 0.03, H * 0.02, -Math.sin(a * 0.01745) * H * 0.03], gira: [0, a, -100], color: o.tronco }); }
  const puntas = [];
  for (let i = 0; i < 7; i++) {
    const a = (i / 7) * 6.283 + r.entre(-0.3, 0.3), L = H * r.entre(0.24, 0.36), inc = r.entre(0.35, 0.95), b = [0, ht * r.entre(0.86, 1), 0];
    const t = [Math.cos(a) * Math.cos(inc) * L, b[1] + Math.sin(inc) * L, Math.sin(a) * Math.cos(inc) * L];
    p.tubo({ puntos: [b, [t[0] * 0.5, b[1] + (t[1] - b[1]) * 0.62, t[2] * 0.5], t], radio: H * 0.012, lados: 5, tramos: 6, color: o.tronco });
    puntas.push(t);
    if (o.pelado) for (let j = 0; j < 4; j++) { const k = r.entre(0.4, 1), q = [t[0] * k, b[1] + (t[1] - b[1]) * k, t[2] * k]; p.tubo({ puntos: [q, [q[0] + r.entre(-0.5, 0.5) * H * 0.14, q[1] + r.entre(0.05, 0.16) * H, q[2] + r.entre(-0.5, 0.5) * H * 0.14]], radio: H * 0.004, lados: 4, tramos: 3, color: o.tronco }); }
  }
  if (!o.pelado) {
    const cy = ht + H * 0.24;
    for (let i = 0; i < 24; i++) {
      const a = r() * 6.283, b = Math.acos(r.entre(-0.55, 1)), d = H * 0.24 * Math.cbrt(r.entre(0.35, 1));
      const e = [Math.sin(b) * Math.cos(a) * d * 1.18, cy + Math.cos(b) * d * 0.95, Math.sin(b) * Math.sin(a) * d * 1.18], k = (e[1] - cy) / (H * 0.24);
      bola(p, { en: e, radio: H * r.entre(0.075, 0.125), r, color: mezclaColor(tono(o.color, 0.8 + 0.26 * k + r.entre(-0.06, 0.06)), '#e3e86a', Math.max(0, k) * 0.22) });
    }
  }
  return listo(p.fin(), { desgaste: 0.15, grano: 0.2, manto: 0.7 });
});

/** Briznas: triángulos finos y curvados, de base oscura y punta clara. */
function briznas(p, { n, ancho, alto, r, color, punta, grueso = 0.018, abre = 0.45 }) {
  for (let i = 0; i < n; i++) {
    const a = r() * 6.283, d = Math.sqrt(r()) * ancho * 0.5, x = Math.cos(a) * d, z = Math.sin(a) * d, h = alto * r.entre(0.55, 1.1), g = r() * 3.14, w = grueso * r.entre(0.7, 1.3);
    const lx = (x / ancho) * abre * h * 2 + r.entre(-0.12, 0.12) * h, lz = (z / ancho) * abre * h * 2 + r.entre(-0.12, 0.12) * h, cx = Math.cos(g) * w, cz = Math.sin(g) * w;
    const A = [x - cx, 0, z - cz], B = [x + cx, 0, z + cz], C = [x + lx * 0.4 - cx * 0.7, h * 0.58, z + lz * 0.4 - cz * 0.7], D = [x + lx * 0.4 + cx * 0.7, h * 0.58, z + lz * 0.4 + cz * 0.7], E = [x + lx, h, z + lz];
    const mete = (tri, col) => { const v = new Float32Array(tri.flat()), ge = new THREE.BufferGeometry(); ge.setAttribute('position', new THREE.BufferAttribute(v, 3)); const nn = new Float32Array(v.length); for (let q = 1; q < nn.length; q += 3) nn[q] = 1; ge.setAttribute('normal', new THREE.BufferAttribute(nn, 3)); p._mete(ge, { color: col, sombra: false, tinta: false }, true); };
    const c1 = tono(color, r.entre(0.7, 0.95)), c2 = mezclaColor(color, punta, r.entre(0.4, 1));
    mete([A, B, C, B, D, C, B, A, C, D, B, C], c1); mete([C, D, E, D, C, E], c2);
  }
}

registrar('mata', { mundo: M, desc: 'Mata de hierba que mueve el viento (0,45 m; con `dispersa` se siembran cientos y se pintan de una vez). `tipo`: "verde", "seca" (paja, para nieve, arena u otoño), "alta" (0,9 m) o "flores".', op: { tipo: 'verde', alto: null, ancho: 0.5, n: 26, semilla: 1 } }, (o) => {
  const p = new Pieza('mata'), r = azar(o.semilla * 7 + 1);
  const T = { verde: ['#4f8f2f', '#b9d957', 0.4], seca: ['#9a7d45', '#e6cf8f', 0.45], alta: ['#5c8f38', '#d9d978', 0.9], flores: ['#4f8f2f', '#a9d04f', 0.35] }[o.tipo] || ['#4f8f2f', '#b9d957', 0.4];
  const H = o.alto ?? T[2];
  briznas(p, { n: o.n, ancho: o.ancho, alto: H, r, color: T[0], punta: T[1], grueso: o.tipo === 'seca' ? 0.011 : 0.018 });
  if (o.tipo === 'flores') for (let i = 0; i < 6; i++) { const x = r.entre(-0.5, 0.5) * o.ancho, z = r.entre(-0.5, 0.5) * o.ancho; p.esfera({ radio: 0.028, lados: 6, en: [x, H * r.entre(0.8, 1.15), z], escala: [1, 0.6, 1], color: ['#ffffff', '#ffd84a', '#e8604c', '#a98be0'][i % 4], sombra: false, tinta: false }); }
  return listo(p.fin(), { viento: true, manto: 0, desgaste: 0, grano: 0 });
});

registrar('helecho', { mundo: M, desc: 'Arbusto bajo de ramas arqueadas (0,8 m) para el pie de los árboles; se mueve con el viento. `seco: true` lo pone marrón.', op: { alto: 0.8, seco: false, semilla: 1 } }, (o) => {
  const p = new Pieza('helecho'), r = azar(o.semilla * 11 + 2), c = o.seco ? '#8a6238' : '#3f7d35', c2 = o.seco ? '#c99a5a' : '#9ccc52';
  for (let i = 0; i < 9; i++) {
    const a = (i / 9) * 6.283 + r.entre(-0.3, 0.3), L = o.alto * r.entre(0.8, 1.2);
    const q = (k) => [Math.cos(a) * L * 0.85 * k, o.alto * (1.5 * k - 0.95 * k * k) * r.entre(0.97, 1.03) + 0.02, Math.sin(a) * L * 0.85 * k];
    for (let j = 1; j < 7; j++) { const k = j / 7, m = q(k), w = 0.17 * o.alto * Math.sin(Math.min(1, k + 0.18) * 3.14159) + 0.02; p.esfera({ radio: 1, lados: 6, plana: true, en: m, escala: [0.075 * o.alto, 0.012, w], gira: [0, -a * 57.3, 20 - 55 * k], color: mezclaColor(c, c2, k), funde: j > 1, tinta: false }); }
  }
  return listo(p.fin(), { viento: true, desgaste: 0.1, grano: 0, manto: 0.6 });
});

registrar('piedras', { mundo: M, desc: 'Grupo de piedras medio enterradas (`ancho` 1,6 m; de 5 a 9, una grande): facetadas y con canto. Con `dispersa` llenan un suelo.', op: { ancho: 1.6, color: '#8d8a86', semilla: 1, n: 7 } }, (o) => {
  const p = new Pieza('piedras'), r = azar(o.semilla * 5 + 9);
  for (let i = 0; i < o.n; i++) {
    const s = i === 0 ? o.ancho * 0.24 : o.ancho * r.entre(0.05, 0.13), a = r() * 6.283, d = i === 0 ? 0 : o.ancho * r.entre(0.2, 0.5);
    const g = new THREE.IcosahedronGeometry(s, 1), q = g.attributes.position, k0 = r() * 99;
    for (let j = 0; j < q.count; j++) { const x = q.getX(j), y = q.getY(j), z = q.getZ(j), k = 0.78 + 0.42 * ruido1(Math.round(x / s * 50) + k0 * 9, Math.round(y / s * 50) * 17 + Math.round(z / s * 50)); q.setXYZ(j, x * k * 1.2, y * k * 0.78, z * k); }
    p._mete(g, { en: [Math.cos(a) * d, s * 0.28, Math.sin(a) * d], gira: [r.entre(-12, 12), r() * 360, r.entre(-12, 12)], color: tono(o.color, r.entre(0.86, 1.12)), plana: true }, true);
  }
  return p.fin();
});

// ---- el campamento ----
registrar('cajas_apiladas', { mundo: M, desc: 'Pila de cajas de munición de madera (1,6 m de ancho) con listones, asas y herrajes, una abierta. `n`: cuántas (hasta 8); `color` de la madera.', op: { n: 6, color: '#8a7348', semilla: 1 } }, (o) => {
  const p = new Pieza('cajas_apiladas'), r = azar(o.semilla * 3 + 4), sitios = [[-0.42, 0, 0], [0.42, 0, 0.05], [-0.4, 0, 0.55], [0.44, 0, 0.6], [-0.3, 0.32, 0.12], [0.45, 0.32, 0.2], [0.02, 0.64, 0.15], [1.2, 0, 0.3]];
  for (const [i, e] of sitios.slice(0, o.n).entries()) {
    const g = r.entre(-9, 9), c = tono(o.color, r.entre(0.86, 1.1)), M4 = new THREE.Matrix4().makeRotationY((g * Math.PI) / 180), q = (x, y, z) => { const v = new THREE.Vector3(x, 0, z).applyMatrix4(M4); return [e[0] + v.x, e[1] + y, e[2] + v.z]; };
    p.caja({ tam: [0.76, 0.28, 0.42], en: q(0, 0.02, 0), gira: g, textura: tex.tablones({ color: c, tablas: 4, metros: 0.8 }) });
    for (const x of [-0.27, 0.27]) p.caja({ tam: [0.06, 0.31, 0.46], en: q(x, 0.005, 0), gira: g, color: tono(c, 0.82) });
    for (const x of [-0.39, 0.39]) p.tubo({ puntos: [q(x, 0.2, -0.08), q(x * 1.08, 0.13, 0), q(x, 0.2, 0.08)], radio: 0.012, lados: 5, tramos: 6, color: '#c9b88e' });
    p.caja({ tam: [0.07, 0.08, 0.02], en: q(0, 0.2, 0.225), gira: g, color: '#4b4b46' });
  }
  return p.fin();
});

registrar('bidones', { mundo: M, desc: 'Grupo de bidones de combustible (0,9 m de alto) con sus aros, uno tumbado y un par de latas con asa. `n` de pie (1 a 5); `color`.', op: { n: 3, color: '#5f6b3c', semilla: 1, tumbado: true } }, (o) => {
  const p = new Pieza('bidones'), r = azar(o.semilla * 3 + 8), sit = [[0, 0], [0.64, 0.1], [0.3, -0.56], [-0.6, -0.2], [0.95, -0.5]];
  const uno = (en, gira, c) => {
    p.torno({ perfil: [[0.001, 0.02], [0.27, 0.02], [0.29, 0], [0.29, 0.29], [0.305, 0.3], [0.29, 0.31], [0.29, 0.59], [0.305, 0.6], [0.29, 0.61], [0.29, 0.9], [0.27, 0.88], [0.001, 0.88]], lados: 20, en, gira, color: c });
  };
  sit.slice(0, o.n).forEach((s) => { const c = tono(o.color, r.entre(0.85, 1.12)); uno([s[0], 0, s[1]], r() * 360, c); p.cilindro({ radio: 0.035, alto: 0.03, lados: 8, en: [s[0] + 0.15, 0.88, s[1]], color: '#8a8a80' }); });
  if (o.tumbado) uno([-0.95, 0.3, 0.55], [90, 35, 0], tono(o.color, 0.95));
  for (const [x, z] of [[1.15, 0.35], [1.38, 0.28]]) { p.caja({ tam: [0.17, 0.42, 0.34], en: [x, 0, z], color: tono(o.color, 0.9) }); p.caja({ tam: [0.04, 0.05, 0.26], en: [x, 0.43, z], color: tono(o.color, 0.75) }); for (const s of [-1, 1]) p.extrusion({ forma: [[-0.12, 0.06], [-0.09, 0.03], [0.12, 0.33], [0.09, 0.36]], fondo: 0.012, en: [x + s * 0.088, 0, z], gira: 90, color: tono(o.color, 0.78) }); }
  return p.fin();
});

registrar('tienda_campana', { mundo: M, desc: 'Tienda de campaña de lona a dos aguas (3 × 3,6 m, 2 de alto) con faldón, vientos, estacas y la entrada abierta hacia +Z. `color` de la lona.', op: { color: '#8b8557', ancho: 3, fondo: 3.6, alto: 2 } }, (o) => {
  const p = new Pieza('tienda_campana'), W = o.ancho / 2, D = o.fondo / 2, H = o.alto, v = [];
  // la lona, con la comba que hace entre los palos
  const N = 8, punto = (s, k, u) => { const z = -D + 2 * D * u, comba = Math.sin(u * Math.PI) * 0.1; return [s * W * k * (1 - 0.05 * Math.sin(k * Math.PI)), H * (1 - k) - comba * (1 - k * 0.4) - Math.sin(k * Math.PI) * 0.1, z]; };
  for (const s of [-1, 1]) for (let i = 0; i < N; i++) for (let j = 0; j < N; j++) { const a = punto(s, i / N, j / N), b = punto(s, (i + 1) / N, j / N), c = punto(s, i / N, (j + 1) / N), d = punto(s, (i + 1) / N, (j + 1) / N); const t = s > 0 ? [a, c, b, b, c, d] : [a, b, c, b, d, c]; v.push(...t.flat(), ...t.slice().reverse().flat()); }
  // el fondo cerrado
  const f = [[-W, 0, -D], [W, 0, -D], [0, H, -D]]; v.push(...f.flat(), ...f.slice().reverse().flat());
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(v), 3)); g.computeVertexNormals(); p._mete(g, { color: o.color }, true);
  // las puertas recogidas
  for (const s of [-1, 1]) p.extrusion({ forma: [[0, 0], [W * 0.42, 0], [0, H * 0.62]], fondo: 0.05, en: [s * W * 0.98, 0, D + 0.02], gira: s > 0 ? 160 : 20, color: tono(o.color, 0.88) });
  for (const z of [-D, D]) { p.cilindro({ radio: 0.035, alto: H + 0.12, lados: 7, en: [0, 0, z], color: '#7a5b38' }); }
  for (const s of [-1, 1]) for (const z of [-D, 0, D]) { p.tubo({ puntos: [[s * W * 0.55, H * 0.46, z], [s * (W + 0.75), 0.06, z * 1.12]], radio: 0.012, lados: 4, tramos: 2, color: '#d8c79a', tinta: false }); p.cilindro({ radio: 0.022, alto: 0.24, lados: 5, en: [s * (W + 0.75), -0.04, z * 1.12], gira: [0, 0, s * -20], color: '#7a5b38' }); }
  p.plano({ suelo: true, tam: [o.ancho * 0.9, o.fondo * 0.95], en: [0, 0.015, 0], color: '#5c5138', sombra: false });
  return p.fin();
});

registrar('fogata', { mundo: M, desc: 'Hoguera (0,9 m) en un corro de piedras: troncos cruzados, brasas, llamas que se mueven y luz que parpadea. `olla: true` le cuelga una olla.', op: { olla: false, luz: true } }, (o) => {
  const p = new Pieza('fogata'), r = azar(4);
  for (let i = 0; i < 9; i++) { const a = (i / 9) * 6.283; p.esfera({ radio: 0.12, lados: 6, plana: true, en: [Math.cos(a) * 0.46, 0.05, Math.sin(a) * 0.46], escala: [1.2, 0.8, 1], gira: i * 40, color: tono('#7d7a76', r.entre(0.8, 1.1)) }); }
  for (let i = 0; i < 5; i++) p.cilindro({ radio: 0.05, radio2: 0.035, alto: 0.6, lados: 7, en: [Math.cos(i * 1.257) * 0.27, 0.03, Math.sin(i * 1.257) * 0.27], gira: [0, -i * 72, 48], color: i % 2 ? '#3a2a20' : '#5b4230' });
  p.esfera({ radio: 0.25, media: true, achata: 0.35, lados: 10, plana: true, en: [0, 0.01, 0], color: '#ff6a1f', emite: '#ff5a14', fuerza: 2.2, sombra: false });
  const llamas = [];
  for (let i = 0; i < 6; i++) { const h = p.parte('llama' + i, { en: [Math.cos(i * 1.05) * 0.1 * (i ? 1 : 0), 0.08, Math.sin(i * 1.05) * 0.1 * (i ? 1 : 0)] }); h.torno({ perfil: [[0.02, 0], [0.09, 0.1], [0.07, 0.24], [0.001, i ? 0.42 : 0.62]], lados: 6, color: '#ff9a2a', emite: i % 2 ? '#ff8a1f' : '#ffc04a', fuerza: 2.4, sombra: false }); llamas.push('llama' + i); }
  if (o.luz) p.luz({ color: '#ff9a4a', fuerza: 9, alcance: 9, en: [0, 0.7, 0], parpadea: 0.35 });
  if (o.olla) { for (const s of [-1, 1]) p.cilindro({ radio: 0.022, alto: 1.05, lados: 5, en: [s * 0.55, 0, 0], color: '#6b4f3a' }); p.cilindro({ radio: 0.018, alto: 1.2, lados: 5, en: [0.6, 1.02, 0], gira: [0, 0, 90], color: '#6b4f3a' }); p.torno({ perfil: [[0.001, 0], [0.13, 0.02], [0.17, 0.12], [0.16, 0.24]], lados: 12, en: [0, 0.62, 0], color: '#3b3d40' }); }
  p.anima((t, g) => { llamas.forEach((n, i) => { const x = g.userData.partes[n]; const k = 1 + 0.28 * Math.sin(t * (9 + i * 1.7) + i * 2) + 0.14 * Math.sin(t * 17 + i); x.scale.set(1.05 - 0.15 * k, k, 1.05 - 0.15 * k); x.rotation.z = 0.16 * Math.sin(t * 6 + i * 1.3); }); });
  return listo(p.fin(), { manto: 0, desgaste: 0.3 });
});

registrar('camion', { mundo: M, desc: 'Camión militar de los años 40 (6 m a lo largo de X, morro hacia +X): cabina, morro con aletas, toldo de lona con costillas, caja de tablas y ruedas en `partes` (rueda_di, rueda_dd, rueda_ti, rueda_td). `color`, `lona`.', op: { color: '#6f7a4a', lona: '#a39a6a', toldo: true } }, (o) => {
  const p = new Pieza('camion'), c = o.color, k = tono(c, 0.72);
  p.caja({ tam: [5.7, 0.2, 0.9], en: [0, 0.62, 0], color: '#2f322c' });
  p.caja({ tam: [1.35, 0.62, 1.15], en: [2.05, 0.8, 0], color: c }); p.cilindro({ radio: 0.575, alto: 1.35, lados: 14, arco: 180, en: [2.725, 1.42, 0], gira: [90, 0, 90], escala: [1, 1, 0.42], color: c, funde: true });
  for (let i = 0; i < 7; i++) p.caja({ tam: [0.03, 0.55, 0.06], en: [2.74, 0.84, -0.42 + i * 0.14], color: '#23251f' });
  for (const s of [-1, 1]) {
    p.esfera({ radio: 0.15, lados: 12, en: [2.72, 1.02, s * 0.72], color: '#dfe3d8' }); p.cilindro({ radio: 0.165, alto: 0.16, lados: 14, en: [2.56, 1.02, s * 0.72], gira: [0, 0, -90], color: k });
    p.tubo({ puntos: [[2.75, 0.62, s * 0.85], [2.4, 1.0, s * 0.85], [1.75, 1.0, s * 0.85], [1.15, 0.62, s * 0.88], [0.6, 0.58, s * 0.9]], radio: 0.07, lados: 6, color: k });
    for (let i = 0; i < 6; i++) p.caja({ tam: [0.05, 0.3, 0.02], en: [1.65 + i * 0.13, 0.95, s * 0.585], gira: [0, 0, -14], color: '#30342a' });
    p.caja({ tam: [0.62, 0.34, 0.02], en: [0.92, 1.62, s * 0.86], color: '#9fc0cc' }); p.caja({ tam: [0.06, 0.05, 0.05], en: [0.7, 1.35, s * 0.87], color: '#30342a' });
  }
  p.caja({ tam: [1.0, 1.35, 1.7], en: [0.9, 0.75, 0], color: c }); p.caja({ tam: [1.12, 0.09, 1.78], en: [0.92, 2.08, 0], color: tono(c, 0.9) });
  for (const s of [-1, 1]) p.caja({ tam: [0.02, 0.38, 0.7], en: [1.41, 1.58, s * 0.41], color: '#a9cbd6' });
  p.caja({ tam: [0.12, 0.16, 2.0], en: [2.92, 0.55, 0], color: k });
  p.caja({ tam: [3.1, 0.12, 1.95], en: [-1.35, 0.86, 0], color: '#6d573a' });
  const tb = tex.tablones({ color: tono(c, 0.95), tablas: 3, metros: 1 });
  for (const s of [-1, 1]) p.caja({ tam: [3.1, 0.5, 0.06], en: [-1.35, 0.98, s * 0.97], textura: tb });
  p.caja({ tam: [0.06, 0.5, 1.95], en: [-2.9, 0.98, 0], textura: tb });
  if (o.toldo) {
    const v = [], N = 10, J = 12, q = (i, j) => { const a = (i / N) * Math.PI, u = j / J, h = 0.06 * Math.abs(Math.sin(u * Math.PI * 4)); return [0.2 - 3.1 * u, 1.46 + Math.sin(a) * (0.86 - h), Math.cos(a) * (0.99 - h * 0.6)]; };
    for (let i = 0; i < N; i++) for (let j = 0; j < J; j++) { const a = q(i, j), b = q(i + 1, j), d = q(i, j + 1), e = q(i + 1, j + 1); v.push(...a, ...b, ...d, ...b, ...e, ...d); v.push(...a, ...d, ...b, ...b, ...d, ...e); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(v), 3)); g.computeVertexNormals(); p._mete(g, { color: o.lona }, true);
    p.extrusion({ forma: Array.from({ length: 13 }, (_, i) => [Math.cos((i / 12) * Math.PI) * 0.97, Math.sin((i / 12) * Math.PI) * 0.84]), fondo: 0.03, en: [0.2, 1.46, 0], gira: 90, color: tono(o.lona, 0.9) });
  }
  for (const [n, x, z] of [['rueda_di', 2.05, 0.82], ['rueda_dd', 2.05, -0.82], ['rueda_ti', -1.7, 0.8], ['rueda_td', -1.7, -0.8]]) {
    const h = p.parte(n, { en: [x, 0.46, z] });
    h.torno({ perfil: [[0.3, -0.13], [0.43, -0.13], [0.46, -0.08], [0.46, 0.08], [0.43, 0.13], [0.3, 0.13]], lados: 22, gira: [90, 0, 0], color: '#26272a' });
    for (let i = 0; i < 16; i++) h.caja({ tam: [0.05, 0.03, 0.27], centro: true, en: [Math.cos(i * 0.3927) * 0.465, Math.sin(i * 0.3927) * 0.465, 0], gira: [0, 0, i * 22.5 + 90], color: '#1d1e21', tinta: false });
    h.cilindro({ radio: 0.31, alto: 0.16, lados: 18, centro: true, gira: [90, 0, 0], color: c }); h.cilindro({ radio: 0.1, alto: 0.3, lados: 10, centro: true, gira: [90, 0, 0], color: k });
    for (let i = 0; i < 6; i++) h.cilindro({ radio: 0.022, alto: 0.2, lados: 6, centro: true, en: [Math.cos(i * 1.047) * 0.19, Math.sin(i * 1.047) * 0.19, 0], gira: [90, 0, 0], color: '#b9bba6', tinta: false });
  }
  return p.fin();
});

registrar('cabana', { mundo: M, desc: 'Cabaña de troncos (6 × 5 m) con porche, chimenea que echa humo, ventanas encendidas, leña apilada y tejado de tablas. La puerta da a +Z. `encendida: false` apaga las ventanas; `humo: false`.', op: { color: '#8a6440', tejado: '#6b4a38', encendida: true, humo: true } }, (o) => {
  const p = new Pieza('cabana', { tinta: 'edificio' }), W = 6, D = 5, H = 2.5, R = 0.15, n = Math.round(H / (R * 1.85)), r = azar(3);
  for (let i = 0; i < n; i++) { const y = R + i * R * 1.85; for (const s of [-1, 1]) { p.cilindro({ radio: R, alto: W + 0.5, lados: 9, en: [W / 2 + 0.25, y, s * D / 2], gira: [0, 0, 90], color: tono(o.color, r.entre(0.86, 1.1)) }); p.cilindro({ radio: R, alto: D + 0.5, lados: 9, en: [s * W / 2, y + R * 0.9, -D / 2 - 0.25], gira: [90, 0, 0], color: tono(o.color, r.entre(0.86, 1.1)) }); } }
  for (const s of [-1, 1]) p.extrusion({ forma: [[-W / 2, 0], [W / 2, 0], [0, 2.1]], fondo: 0.14, en: [0, H, s * D / 2], textura: tex.tablones({ color: o.color, tablas: 5, metros: 1.4 }) });
  const L = Math.hypot(W / 2 + 0.5, 2.45), an = (Math.atan2(2.1, W / 2) * 180) / Math.PI;
  for (const s of [-1, 1]) for (let i = 0; i < 8; i++) { const k = (i + 0.5) / 8; p.caja({ tam: [L / 8 + 0.07, 0.07, D + 1], centro: true, en: [s * (W / 2 + 0.5) * k, H + 2.2 - (2.1 / (W / 2)) * (W / 2 + 0.5) * k + 0.03, 0], gira: [0, 0, -s * (an - 5)], color: tono(o.tejado, r.entre(0.85, 1.12)) }); }
  p.caja({ tam: [1.05, 2.05, 0.1], en: [0.2, 0, D / 2 + 0.16], textura: tex.tablones({ color: '#6b4a2e', tablas: 5, metros: 1 }) }); p.caja({ tam: [1.25, 0.12, 0.2], en: [0.2, 2.05, D / 2 + 0.15], color: '#55391f' }); p.esfera({ radio: 0.05, lados: 8, en: [0.6, 1.05, D / 2 + 0.24], color: '#d9b45a' });
  for (const x of [-1.8, 2.05]) { p.caja({ tam: [0.95, 0.95, 0.08], en: [x, 1.0, D / 2 + 0.14], color: '#55391f' }); p.caja({ tam: [0.8, 0.8, 0.04], en: [x, 1.075, D / 2 + 0.18], color: o.encendida ? '#ffcf7a' : '#5d7480', ...(o.encendida ? { emite: '#ffb54a', fuerza: 1.5 } : {}) }); p.caja({ tam: [0.05, 0.8, 0.05], en: [x, 1.075, D / 2 + 0.2], color: '#55391f' }); p.caja({ tam: [0.8, 0.05, 0.05], en: [x, 1.45, D / 2 + 0.2], color: '#55391f' }); }
  p.caja({ tam: [0.8, 3.1, 0.8], en: [-1.7, H - 0.4, -0.9], textura: tex.ladrillo({ color: '#8a6a5c', junta: '#5a4a42' }) }); p.caja({ tam: [0.95, 0.12, 0.95], en: [-1.7, H + 2.7, -0.9], color: '#6d5a50' });
  for (let f = 0; f < 4; f++) for (let i = 0; i < 9 - f; i++) p.cilindro({ radio: 0.1, alto: 0.7, lados: 8, en: [W / 2 + 0.35 + 0.1, 0.1 + f * 0.175, -1.4 + i * 0.21 + f * 0.105], gira: [0, 0, 90], color: tono('#a37a4c', r.entre(0.8, 1.15)) });
  if (o.humo) {
    const hu = [];
    for (let i = 0; i < 12; i++) { const h = p.parte('humo' + i, { en: [-1.7, H + 2.9, -0.9] }), s = new THREE.Sprite(new THREE.SpriteMaterial({ map: texVaho(), color: i % 3 ? '#f2f4f8' : '#d3d9e6', transparent: true, depthWrite: false, opacity: 0 })); s.layers.set(CAPA.SIN_TINTA); s.renderOrder = 29; h.pon(s); hu.push(['humo' + i, s]); }
    p.anima((t, g) => hu.forEach(([n, s], i) => { const k = (((t * 0.16 + i / hu.length) % 1) + 1) % 1, x = g.userData.partes[n]; x.position.set(-1.7 + k * k * 2.4, H + 2.85 + k * 3.4, -0.9 + 0.3 * Math.sin(i * 2.1 + k * 4)); x.scale.setScalar(0.7 + 2.9 * k); s.material.opacity = 0.85 * Math.sin(Math.pow(k, 0.45) * Math.PI); s.material.rotation = i * 1.9 + k * 1.5; }));
  }
  return p.fin();
});

registrar('postes', { mundo: M, desc: 'Línea de telégrafo: `n` postes de 6 m cada `cada` m a lo largo de X, con crucetas, aisladores y cables que cuelgan. Da profundidad a un fondo.', op: { n: 4, cada: 14, alto: 6 } }, (o) => {
  const p = new Pieza('postes'), r = azar(6), L = (o.n - 1) * o.cada, tops = [];
  for (let i = 0; i < o.n; i++) { const x = -L / 2 + i * o.cada, inc = r.entre(-2.5, 2.5); p.cilindro({ radio: 0.11, radio2: 0.075, alto: o.alto, lados: 8, en: [x, 0, 0], gira: [0, 0, inc], color: '#6b5140' }); const tx = x - Math.sin(inc * 0.01745) * o.alto * 0.92; p.caja({ tam: [0.1, 0.1, 1.5], en: [tx, o.alto * 0.9, 0], color: '#5b4433' }); for (const z of [-0.65, 0.65]) p.cilindro({ radio: 0.045, alto: 0.13, lados: 7, en: [tx, o.alto * 0.9 + 0.1, z], color: '#dfe9e6' }); tops.push(tx); }
  for (let i = 1; i < tops.length; i++) for (const z of [-0.65, 0.65]) p.tubo({ puntos: [0, 0.25, 0.5, 0.75, 1].map((k) => [tops[i - 1] + (tops[i] - tops[i - 1]) * k, o.alto * 0.9 + 0.22 - 0.7 * 4 * k * (1 - k), z]), radio: 0.014, lados: 4, tramos: 12, color: '#2b2b2e', tinta: false });
  return p.fin();
});

registrar('valla_rota', { mundo: M, desc: 'Valla de campo vieja (`largo` 8 m a lo largo de X): postes torcidos, travesaños con alguno caído y alambre.', op: { largo: 8, color: '#7d6248', semilla: 1 } }, (o) => {
  const p = new Pieza('valla_rota'), r = azar(o.semilla * 9 + 1), n = Math.max(2, Math.round(o.largo / 2)), d = o.largo / n;
  for (let i = 0; i <= n; i++) p.cilindro({ radio: 0.075, radio2: 0.06, alto: 1.15 * r.entre(0.85, 1.08), lados: 6, plana: true, en: [-o.largo / 2 + i * d, -0.03, 0], gira: [r.entre(-7, 7), r() * 90, r.entre(-7, 7)], color: tono(o.color, r.entre(0.85, 1.1)) });
  for (let i = 0; i < n; i++) for (const [k, y] of [0.85, 0.45].entries()) { if (r() < 0.12) continue; const cae = r() < 0.18 ? 16 : r.entre(-2, 2); p.caja({ tam: [d * 1.06, 0.1, 0.045], centro: true, en: [-o.largo / 2 + (i + 0.5) * d, y - (cae > 10 ? 0.22 : 0), 0.08 * (k ? 1 : -1) * 0.6], gira: [0, 0, cae], color: tono(o.color, r.entre(0.88, 1.14)) }); }
  return p.fin();
});

// ---- lo que circula ----
registrar('manguera', { mundo: M, desc: 'Manguera corrugada por `puntos` ([[x, y, z], …], de donde sale a donde llega) en la que SE VE circular lo que lleva: bandas que corren hacia el final (`corre`, m/s; 0 las quita) y, desde `alFotograma`, `piezas.roja.userData.fluye({ pulsos: [0.3], frente: 0.6, color2: "#ff6a2a" })`: cada pulso (0..1, dónde va) es un bulto que brilla y viaja como un trago; hasta `frente` la manguera toma `color2` (se calienta, se llena). `color`, `radio` (0,07), `brillo` (color del pulso), `bulto` (0,55), `anillos` por metro (22), `bocas` (acoples en las puntas).', op: { puntos: [[-1.5, 0.1, 0], [0, 0.6, 0.3], [1.5, 0.1, 0]], radio: 0.07, color: '#e8542a', brillo: null, bulto: 0.55, anillos: 22, corre: 0.7, bocas: true } }, (o) => {
  const p = new Pieza('manguera'), cv = new THREE.CatmullRomCurve3(o.puntos.map((q) => new THREE.Vector3(...q)), false, 'catmullrom', 0.4);
  cv.arcLengthDivisions = 400; const L = cv.getLength(), an = Math.max(6, Math.round(L * o.anillos)), N = an * 4, S = 12, fr = cv.computeFrenetFrames(N, false);
  const pos = [], cen = [], ks = [], a = new THREE.Vector3();
  const v = (i, j) => { const k = i / N, q = (j / S) * Math.PI * 2; cv.getPointAt(k, a); const r = o.radio * (1 + 0.13 * [-1, 0.6, 1, 0.6][i % 4]), n = fr.normals[i], b = fr.binormals[i], cs = Math.cos(q) * r, sn = Math.sin(q) * r; return [[a.x + n.x * cs + b.x * sn, a.y + n.y * cs + b.y * sn, a.z + n.z * cs + b.z * sn], [a.x, a.y, a.z], k]; };
  const mete = (x) => { pos.push(...x[0]); cen.push(...x[1]); ks.push(x[2]); };
  for (let i = 0; i < N; i++) { const f0 = [], f1 = []; for (let j = 0; j <= S; j++) { f0.push(v(i, j % S)); f1.push(v(i + 1, j % S)); } for (let j = 0; j < S; j++) for (const x of [f0[j], f1[j], f0[j + 1], f1[j], f1[j + 1], f0[j + 1]]) mete(x); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(pos), 3)); g.computeVertexNormals();
  { // las normales, del centro hacia fuera (con las caras cruzadas saldría facetada)
    const nn = g.attributes.normal; for (let i = 0; i < ks.length; i++) { a.set(pos[i * 3] - cen[i * 3], pos[i * 3 + 1] - cen[i * 3 + 1], pos[i * 3 + 2] - cen[i * 3 + 2]).normalize(); const f = 0.62; a.set(a.x * f + nn.getX(i) * (1 - f), a.y * f + nn.getY(i) * (1 - f), a.z * f + nn.getZ(i) * (1 - f)).normalize(); nn.setXYZ(i, a.x, a.y, a.z); } }
  p.parte('tubo')._mete(g, { color: o.color }, true);
  if (o.bocas) for (const k of [0, 1]) {
    const q = cv.getPointAt(k), d = cv.getTangentAt(k).multiplyScalar(k ? 1 : -1), e = new THREE.Euler().setFromQuaternion(new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), d), 'YXZ'), gi = [e.x, e.y, e.z].map((x) => (x * 180) / Math.PI), R = o.radio;
    const b = p.parte(k ? 'boca_fin' : 'boca_ini', { en: [q.x, q.y, q.z], gira: gi });
    b.cilindro({ radio: R * 1.35, alto: R * 1.5, lados: 16, en: [0, -R * 1.1, 0], color: '#a9afb8' }); b.torno({ perfil: [[R * 1.1, 0], [R * 1.75, 0], [R * 1.85, R * 0.3], [R * 1.75, R * 0.9], [R * 1.1, R * 0.9]], lados: 6, plana: true, en: [0, R * 0.35, 0], color: '#d59a2c' });
    for (const s of [-1, 1]) b.cilindro({ radio: R * 0.2, alto: R * 1.1, lados: 8, en: [s * R * 1.7, R * 0.8, 0], gira: [0, 0, -s * 90], color: '#d59a2c' });
  }
  const c1 = new THREE.Color(o.color), claro = new THREE.Color(o.brillo || mezclaColor(o.color, '#ffffff', 0.45)), c2 = new THREE.Color(), cr = new THREE.Color(), kk = Float32Array.from(ks), cc = Float32Array.from(cen);
  const reposo = { pulsos: [], frente: 0, color2: o.color, corre: o.corre, fuerza: 1 }; let base = null, ahora = 0;
  const pinta = (t, gr, est) => {
    const m = gr.userData.partes.tubo.children[0], P = m.geometry.attributes.position, C = m.geometry.attributes.color, E = m.geometry.attributes.emite;
    base = base || Float32Array.from(P.array); c2.set(est.color2);
    let k0 = -1, bu = 0, br = 0;
    for (let i = 0; i < kk.length; i++) {
      const k = kk[i];
      if (k !== k0) {
        k0 = k; bu = 0; br = 0;
        for (const q of est.pulsos) { const x = ((k - q) * L) / (o.radio * 2.6), e = Math.exp(-x * x); bu = Math.max(bu, e); br = Math.max(br, Math.exp(-x * x * 0.55)); }
        const f = Math.min(1, Math.max(0, (est.frente - k) * L * 3 + 0.5)); cr.copy(c1).lerp(c2, est.frente > 0 ? f : 0);
        if (est.corre) { const w = (((k * L - t * est.corre) / 0.62) % 1 + 1) % 1; cr.lerp(claro, 0.5 * Math.pow(Math.sin(w * Math.PI), 10)); }
        cr.lerp(claro, br * 0.7);
      }
      const j = i * 3, e = 1 + o.bulto * bu;
      P.array[j] = cc[j] + (base[j] - cc[j]) * e; P.array[j + 1] = cc[j + 1] + (base[j + 1] - cc[j + 1]) * e; P.array[j + 2] = cc[j + 2] + (base[j + 2] - cc[j + 2]) * e;
      C.array[j] = cr.r; C.array[j + 1] = cr.g; C.array[j + 2] = cr.b;
      const q = br * 1.25 * est.fuerza; E.array[j] = claro.r * q; E.array[j + 1] = claro.g * q; E.array[j + 2] = claro.b * q;
    }
    P.needsUpdate = C.needsUpdate = E.needsUpdate = true;
  };
  const grupo = p.anima((t, gr) => { ahora = t; pinta(t, gr, reposo); }).fin();
  /** Lo que lleva ahora la manguera (se llama en cada fotograma, desde `alFotograma`). */
  grupo.userData.fluye = (x = {}) => pinta(ahora, grupo, { ...reposo, ...x });
  /** El punto de la manguera en `k` (0..1), para colgarle algo o apuntar la cámara. */
  grupo.userData.punto = (k) => cv.getPointAt(Math.min(1, Math.max(0, k))).toArray();
  return listo(grupo, { manto: 0, desgaste: 0.15, grano: 0.2 });
});

// ---- soldaditos de fondo ----
const ACCIONES = {
  quieto: (t) => ({ tr: 0.02 * Math.sin(t * 1.6), hi: [0.12, 0, 0.1], hd: [0.12, 0, -0.1], ci: 0.25, cd: 0.25, ca: 0.25 * Math.sin(t * 0.6) }),
  vigila: (t) => ({ hi: [-0.75, 0, -0.25], hd: [-0.55, 0, 0.2], ci: 1.35, cd: 1.5, ca: 0.6 * Math.sin(t * 0.7), tr: 0.015 * Math.sin(t * 1.5) }),
  camina: (t) => { const s = Math.sin(t * 5.6), c = Math.cos(t * 5.6); return { pi: 0.55 * s, pd: -0.55 * s, ri: 0.75 * Math.max(0, c), rd: 0.75 * Math.max(0, -c), hi: [-0.45 * s, 0, 0.08], hd: [0.45 * s, 0, -0.08], ci: 0.4, cd: 0.4, sube: 0.035 * Math.abs(c), tr: 0.06, ca: 0.05 * s }; },
  martillea: (t) => { const k = (t * 1.35) % 1, g = k < 0.62 ? Math.sin((k / 0.62) * Math.PI / 2) : 1 - Math.pow((k - 0.62) / 0.14, 2) * (k < 0.76 ? 1 : 0) - (k >= 0.76 ? 1 : 0); return { tr: 0.55 - 0.2 * g, hd: [-0.9 - 1.5 * g, 0, 0], cd: 0.5 + 0.6 * g, hi: [-0.8, 0, -0.1], ci: 0.5, pi: -0.25, pd: 0.2, ri: 0.3, ca: 0.15 }; },
  carga: (t) => { const s = Math.sin(t * 4.6), c = Math.cos(t * 4.6); return { pi: 0.42 * s, pd: -0.42 * s, ri: 0.6 * Math.max(0, c), rd: 0.6 * Math.max(0, -c), hi: [-0.95, 0, -0.05], hd: [-0.95, 0, 0.05], ci: 0.95, cd: 0.95, tr: -0.08, sube: 0.03 * Math.abs(c) }; },
  frota: (t) => { const s = Math.sin(t * 9); return { hi: [-0.7, 0, -0.35], hd: [-0.7, 0, 0.35], ci: 1.25 + 0.12 * s, cd: 1.25 - 0.12 * s, tr: 0.14 + 0.03 * Math.sin(t * 3), ca: 0.1, ri: 0.08 + 0.06 * Math.sin(t * 6), rd: 0.08 - 0.06 * Math.sin(t * 6) }; },
  senala: (t) => ({ hd: [-1.5 + 0.06 * Math.sin(t * 3), 0, -0.1], cd: 0.08, hi: [0.1, 0, 0.35], ci: 1.2, tr: 0.02, ca: -0.1 }),
  agachado: (t) => { const s = Math.sin(t * 3.4); return { baja: 0.4, pi: -1.35, pd: -0.75, ri: 1.75, rd: 2.0, tr: 0.5, hi: [-1.0 + 0.12 * s, 0, 0.05], hd: [-1.0 - 0.12 * s, 0, -0.05], ci: 0.55, cd: 0.55, ca: 0.1 * s }; },
};
Object.assign(ACCIONES, {
  // salta de alegría: se encoge, salta con los brazos arriba y cae doblando las rodillas; los puños no van a la vez
  celebra: (t) => { const k = (((t / 0.62) % 1) + 1) % 1, v = k > 0.3 ? Math.sin(((k - 0.3) / 0.7) * Math.PI) : 0, a = k <= 0.3 ? Math.sin((k / 0.3) * Math.PI) : 0, w = Math.sin(t * 13); return { sube: 0.2 * v, baja: 0.09 * a, pi: -0.5 * a - 0.25 * v, pd: -0.5 * a + 0.15 * v, ri: 0.95 * a + 0.7 * v, rd: 0.95 * a + 0.35 * v, hi: [-2.75 + 0.22 * w, 0, 0.3], hd: [-2.6 - 0.25 * w, 0, -0.38], ci: 0.35 + 0.3 * a, cd: 0.5 - 0.2 * v, tr: 0.1 * a - 0.09 * v, ca: 0.12 * Math.sin(t * 5) }; },
  // empuja algo muy pesado: el cuerpo tumbado hacia delante, a tirones, y los pies que patinan
  empuja: (t) => { const k = (((t * 1.15) % 1) + 1) % 1, g = k < 0.55 ? Math.pow(k / 0.55, 0.5) : 1 - (k - 0.55) / 0.45, s = Math.sin(t * 7.2); return { baja: 0.17 - 0.03 * g, tr: 0.62 + 0.1 * g, hi: [-1.95 - 0.1 * g, 0, 0.08], hd: [-1.95 - 0.1 * g, 0, -0.08], ci: 0.62 - 0.34 * g, cd: 0.62 - 0.34 * g, pi: -0.7 + 0.32 * s, pd: 0.55 + 0.3 * s, ri: 0.95 - 0.3 * s, rd: 0.35 + 0.25 * Math.max(0, -s), ca: 0.04 * Math.sin(t * 17) }; },
  // tirita: encogido, abrazado a sí mismo, con un temblor rápido y golpes de pies
  tirita: (t) => { const s = Math.sin(t * 34) * (0.6 + 0.4 * Math.sin(t * 2.3)), p = Math.max(0, Math.sin(t * 5.2)), q = Math.max(0, -Math.sin(t * 5.2)); return { hi: [-0.62, -0.85, 0.05], hd: [-0.5, 0.85, -0.05], ci: 1.62 + 0.03 * s, cd: 1.72 - 0.03 * s, tr: 0.17 + 0.012 * s, ca: 0.05 * s, pi: -0.34 * p, ri: 0.62 * p, pd: -0.34 * q, rd: 0.62 * q, baja: 0.02 }; },
  saluda: (t) => ({ hd: [-0.25, 0, -2.5 + 0.12 * Math.sin(t * 2)], cd: 0.35 + 0.4 * Math.sin(t * 9), hi: [0.1, 0, 0.12], ci: 0.25, tr: 0.02, ca: 0.08 * Math.sin(t * 2.2) }),
});
// las del formato «que-pasaria»: la gente en apuros. Las de una vez (cae, despega) empiezan en `desde`: `accion('cae', t0)`
const lim = (x) => Math.min(1, Math.max(0, x)), sua = (x) => { const k = lim(x); return k * k * (3 - 2 * k); };
Object.assign(ACCIONES, {
  corre: (t) => { const s = Math.sin(t * 10.5), c = Math.cos(t * 10.5); return { pi: 0.95 * s - 0.15, pd: -0.95 * s - 0.15, ri: 0.35 + 1.25 * Math.max(0, c), rd: 0.35 + 1.25 * Math.max(0, -c), hi: [-0.95 * s, 0, 0.12], hd: [0.95 * s, 0, -0.12], ci: 1.5, cd: 1.5, tr: 0.24, sube: 0.09 * Math.abs(c), cz: 0.04 * s, ca: 0.05 * s }; },
  // cae de espaldas: los brazos buscan aire, da contra el suelo, bota y se queda sentado un instante después tumbado
  cae: (t) => { const k = lim(t / 0.42), q = k * k, b = t > 0.42 ? Math.max(0, Math.sin((t - 0.42) * 13)) * Math.exp(-(t - 0.42) * 7) : 0, w = Math.sin(t * 22) * (1 - k); return { cx: -1.42 * q + 0.16 * b, baja: 0.72 * q - 0.1 * b, hi: [-2.3 * k + 0.6 * w, 0, 0.75 * k], hd: [-2.1 * k - 0.6 * w, 0, -0.75 * k], ci: 0.3, cd: 0.4, pi: -0.75 * k + 0.5 * q, pd: -0.35 * k, ri: 0.5 * k, rd: 0.75 * k, cb: 0.3 * q }; },
  // lo levanta una onda: sale girado hacia atrás, con todo suelto (el viaje lo pone la pieza: muévela en `alFotograma`)
  despega: (t) => { const k = sua(t / 0.3), w = Math.sin(t * 11), v = Math.cos(t * 9); return { cx: -0.55 * k - 0.9 * lim(t / 1.6), cz: 0.25 * k * w, hi: [-1.7 * k + 0.5 * w, 0, 0.8 * k], hd: [-1.5 * k + 0.5 * v, 0, -0.9 * k], ci: 0.3, cd: 0.25, pi: -0.9 * k + 0.4 * w, pd: -0.5 * k + 0.4 * v, ri: 0.7 * k, rd: 0.45 * k }; },
  trepa: (t) => { const s = Math.sin(t * 5), a = 0.5 + 0.5 * s, b = 0.5 - 0.5 * s; return { hi: [-2.75 + 1.0 * a, 0, 0.12], hd: [-2.75 + 1.0 * b, 0, -0.12], ci: 0.25 + 1.0 * a, cd: 0.25 + 1.0 * b, pi: -0.25 - 1.0 * b, pd: -0.25 - 1.0 * a, ri: 0.4 + 1.2 * b, rd: 0.4 + 1.2 * a, tr: 0.07, cb: -0.45, cz: 0.05 * s, sube: 0.04 * Math.abs(Math.cos(t * 5)) }; },
  // a crol, tumbado hacia delante
  nada: (t) => { const q = t * 4.6, p = Math.sin(t * 13); return { cx: 1.38, hi: [-(q % (2 * Math.PI)) - 0.4, 0, 0.12], hd: [-((q + Math.PI) % (2 * Math.PI)) - 0.4, 0, -0.12], ci: 0.35 + 0.5 * Math.max(0, Math.sin(q)), cd: 0.35 + 0.5 * Math.max(0, -Math.sin(q)), pi: 0.28 * p, pd: -0.28 * p, ri: 0.18 + 0.12 * p, rd: 0.18 - 0.12 * p, cz: 0.12 * Math.sin(q), cb: -0.5 }; },
  // de pie en el agua, aguantando el aire: rema con las manos y patalea despacio
  bucea: (t) => { const s = Math.sin(t * 3.1), p = Math.sin(t * 4.4); return { cx: 0.12 * Math.sin(t * 1.3), hi: [-0.55, 0, 0.75 + 0.3 * s], hd: [-0.55, 0, -0.75 - 0.3 * s], ci: 0.7 - 0.25 * s, cd: 0.7 - 0.25 * s, pi: -0.35 + 0.45 * p, pd: -0.35 - 0.45 * p, ri: 0.6 + 0.35 * p, rd: 0.6 - 0.35 * p, sube: 0.05 * Math.sin(t * 2.2), ca: 0.2 * Math.sin(t * 0.9) }; },
  // aporrea lo que tiene encima (una escotilla), un puño y otro
  golpea: (t) => { const k = (((t * 2.6) % 2) + 2) % 2, g = (x) => (x > 0 && x < 1 ? Math.pow(Math.sin(x * Math.PI), 2) : 0), a = g(k), b = g(k - 1); return { hi: [-2.35 - 0.5 * a, 0, 0.1], hd: [-2.35 - 0.5 * b, 0, -0.1], ci: 1.35 - 1.15 * a, cd: 1.35 - 1.15 * b, sube: 0.05 * Math.max(a, b), cb: -0.5, pi: -0.12, ri: 0.24, pd: 0.05, rd: 0.12, tr: -0.05 }; },
  // aguanta un peso con las manos arriba, las rodillas que ceden y todo temblando
  aguanta: (t) => { const s = Math.sin(t * 31) * 0.02, h = 0.5 + 0.5 * Math.sin(t * 1.7); return { hi: [-2.85 + s, 0, 0.22], hd: [-2.85 - s, 0, -0.22], ci: 0.5 + 0.3 * h, cd: 0.5 + 0.3 * h, baja: 0.09 + 0.07 * h, pi: -0.5 - 0.2 * h, pd: -0.4 - 0.2 * h, ri: 0.95 + 0.4 * h, rd: 0.8 + 0.4 * h, cb: 0.12, cz: s }; },
  // encogido, con los brazos sobre la cabeza
  se_cubre: (t) => { const s = Math.sin(t * 27) * 0.015; return { baja: 0.44, pi: -1.45, pd: -1.2, ri: 2.05, rd: 2.15, tr: 0.75 + s, hi: [-2.5, 0, -0.35], hd: [-2.5, 0, 0.35], ci: 1.75, cd: 1.75, cb: 0.45, ca: s }; },
  // el pánico: brazos al aire, de un lado a otro
  agita: (t) => { const s = Math.sin(t * 12), c = Math.cos(t * 10); return { hi: [-2.5 + 0.5 * s, 0, 0.45], hd: [-2.5 - 0.5 * s, 0, -0.45], ci: 0.4 + 0.3 * c, cd: 0.4 - 0.3 * c, pi: 0.25 * s, pd: -0.25 * s, ri: 0.3 + 0.25 * s, rd: 0.3 - 0.25 * s, sube: 0.03 * Math.abs(s), ca: 0.3 * Math.sin(t * 5) }; },
  // tira de una palanca con todo el cuerpo hacia atrás, a tirones
  tira: (t) => { const k = (((t * 1.25) % 1) + 1) % 1, g = k < 0.5 ? Math.pow(k / 0.5, 0.6) : 1 - (k - 0.5) / 0.5; return { tr: 0.12 - 0.55 * g, hi: [-1.35 + 0.3 * g, 0, -0.12], hd: [-1.35 + 0.3 * g, 0, 0.12], ci: 0.15 + 0.6 * g, cd: 0.15 + 0.6 * g, pi: -0.55, pd: 0.15, ri: 0.45 + 0.3 * g, rd: 0.4, baja: 0.08 + 0.06 * g }; },
  piensa: (t) => ({ hd: [-0.95, 0, 0.42], cd: 2.15 + 0.06 * Math.sin(t * 5), hi: [-0.45, 0, -0.55], ci: 1.45, ca: 0.22 * Math.sin(t * 1.1), cb: 0.05, tr: 0.03 }),
});
export const ACCIONES_SOLDADO = Object.keys(ACCIONES);
/** Expresiones: qué boca, cuánto suben (y se inclinan) las cejas, cuánto se cierran los ojos y cuánto se abren. */
const CARAS = {
  neutra: { boca: 'neutra', ceja: 0, incl: 0, cierra: 0, abre: 1 }, feliz: { boca: 'sonrisa', ceja: 0.012, incl: 4, cierra: 0.18, abre: 1 }, sorpresa: { boca: 'sorpresa', ceja: 0.026, incl: 6, cierra: 0, abre: 1.18 },
  esfuerzo: { boca: 'esfuerzo', ceja: -0.012, incl: -20, cierra: 0.42, abre: 1 }, frio: { boca: 'esfuerzo', ceja: 0.004, incl: 16, cierra: 0.34, abre: 1 }, triste: { boca: 'triste', ceja: 0.008, incl: 20, cierra: 0.16, abre: 1 }, enfado: { boca: 'triste', ceja: -0.014, incl: -22, cierra: 0.22, abre: 1 }, susto: { boca: 'esfuerzo', ceja: 0.03, incl: 24, cierra: 0, abre: 1.22 }, sin_aire: { boca: 'soplo', ceja: 0.018, incl: 14, cierra: 0, abre: 1.12 }, dormido: { boca: 'neutra', ceja: -0.004, incl: 8, cierra: 1, abre: 1 },
};
export const CARAS_SOLDADO = Object.keys(CARAS);
const CARA_DE = { celebra: 'feliz', empuja: 'esfuerzo', tirita: 'frio', saluda: 'feliz', martillea: 'esfuerzo', carga: 'esfuerzo', frota: 'frio', agachado: 'neutra', senala: 'feliz', corre: 'esfuerzo', cae: 'sorpresa', despega: 'susto', trepa: 'esfuerzo', nada: 'sin_aire', bucea: 'sin_aire', golpea: 'susto', aguanta: 'esfuerzo', se_cubre: 'susto', agita: 'susto', tira: 'esfuerzo', piensa: 'neutra' };

registrar('soldado', { mundo: M, desc: 'Soldadito (1,75 m, cabezón, redondeado) que se mueve solo; aguanta un primer plano: parpadea, mira y pone caras. `cara`: neutra, feliz, sorpresa, esfuerzo, frio, triste, enfado, susto, sin_aire (mofletes llenos) o dormido (sin ella, la de su acción); para cambiarla en una palabra, en `alFotograma`: `piezas.ana.userData.cara("sorpresa")` y `piezas.ana.userData.mira(x, y)` (−1..1: hacia dónde miran los ojos). Mira a +Z. `accion`: quieto, vigila, camina, martillea, carga (una caja), frota (se calienta las manos), senala, agachado, celebra (salta con los brazos en alto), empuja (algo muy pesado, los pies patinan), tirita, saluda, corre, trepa (una escala), nada (a crol, tumbado), bucea (de pie en el agua, sin aire), golpea (aporrea lo de encima), aguanta (un peso en las manos), se_cubre, agita (pánico), tira (de una palanca), piensa, y dos de una vez: cae (de espaldas) y despega (lo lanza una onda; `userData.accion("despega", t0)` con el segundo en que empieza, y tú mueves la pieza). **Manos que llegan**: en `alFotograma`, `piezas.ana.userData.agarra({ i: [x, y, z], d: [x, y, z] })` lleva cada mano a ese punto del plató (inclina el cuerpo si no alcanza; `k` 0..1 para ir llegando; `inclina: false`); `userData.accion("celebra")` cambia lo que hace en una palabra. `recorre: [dx, dz]` (con camina o carga) va y vuelve hasta ese punto a `velocidad` m/s. `gorro`: "casco", "gorra", "lana"; `color` del uniforme, `abrigo: true`, `vaho: true` (aliento de frío), `fase` para que no vayan todos a una.', op: { accion: 'quieto', cara: null, recorre: null, velocidad: 1.1, gorro: 'casco', color: '#6d7150', piel: '#e8b48f', abrigo: false, bufanda: null, vaho: false, fase: 0 } }, (o) => {
  let f = ACCIONES[o.accion]; if (!f) throw new Error(`soldado: acción desconocida «${o.accion}» (${ACCIONES_SOLDADO.join(', ')})`);
  const p = new Pieza('soldado'), u = o.color, k = tono(u, 0.8), bota = '#3a2c22', guante = '#4a3a2c';
  const capsula = (q, L, r1, r2, c) => { q.torno({ perfil: [[0.001, -L - r2 * 0.8], [r2 * 0.75, -L - r2 * 0.5], [r2, -L], [(r1 + r2) / 2, -L / 2], [r1, 0], [r1 * 0.7, r1 * 0.6], [0.001, r1 * 0.85]], lados: 10, color: c }); };
  const cu = p.parte('cuerpo', { en: [0, 0.86, 0] });
  const to = cu.parte('torso', { en: [0, 0, 0] });
  to.torno({ perfil: o.abrigo ? [[0.24, -0.34], [0.225, -0.1], [0.19, 0.06], [0.21, 0.26], [0.2, 0.42], [0.11, 0.52], [0.06, 0.55]] : [[0.12, -0.1], [0.18, -0.06], [0.18, 0.06], [0.205, 0.26], [0.195, 0.42], [0.11, 0.52], [0.06, 0.55]], lados: 14, escala: [1, 1, 0.78], color: u });
  to.torno({ perfil: [[0.192, 0.02], [0.2, 0.03], [0.2, 0.075], [0.192, 0.085]], lados: 14, escala: [1, 1, 0.8], color: '#4b3524' }); to.caja({ tam: [0.06, 0.05, 0.02], en: [0, 0.027, 0.157], color: '#c9b06a' });
  for (const s of [-1, 1]) { to.caja({ tam: [0.09, 0.1, 0.05], en: [s * 0.1, 0.05, 0.14], color: '#5c4630' }); to.caja({ tam: [0.1, 0.09, 0.02], en: [s * 0.09, 0.27, 0.145], color: k }); }
  for (let i = 0; i < 4; i++) to.esfera({ radio: 0.012, lados: 6, en: [0, 0.14 + i * 0.09, 0.165 - Math.abs(i - 1.5) * 0.004], color: '#c9b06a', tinta: false });
  to.caja({ tam: [0.3, 0.28, 0.13], en: [0, 0.14, -0.24], color: mezclaColor(u, '#8a7a55', 0.5) }); to.cilindro({ radio: 0.06, alto: 0.34, lados: 9, en: [0.17, 0.47, -0.22], gira: [0, 0, 90], color: '#8a7a5c' });
  if (o.bufanda) to.torno({ perfil: [[0.1, 0.45], [0.145, 0.48], [0.14, 0.54], [0.09, 0.57]], lados: 12, color: o.bufanda });
  const ca = to.parte('cabeza', { en: [0, 0.56, 0.01] });
  ca.esfera({ radio: 0.165, lados: 18, en: [0, 0.14, 0], escala: [1, 1.04, 0.98], color: o.piel });
  ca.esfera({ radio: 0.17, lados: 16, en: [0, 0.15, -0.012], escala: [1.01, 1.03, 0.98], color: '#5b3d28' }); ca.esfera({ radio: 0.163, lados: 16, en: [0, 0.125, 0.014], escala: [1, 1, 0.98], color: o.piel, funde: true });
  // la cara: ojos que parpadean y miran, cejas y una boca por expresión (partes, para que `cara()` las cambie)
  for (const [n, s] of [['i', 1], ['d', -1]]) {
    const oj = ca.parte('ojo_' + n, { en: [s * 0.062, 0.128, 0.147] });
    oj.esfera({ radio: 0.036, lados: 12, en: [0, 0, 0], escala: [1, 1.2, 0.42], color: '#fbfaf6', tinta: false });
    const pu = oj.parte('pupila_' + n, { en: [0, 0, 0.011] }); pu.esfera({ radio: 0.0255, lados: 12, en: [0, 0, 0], escala: [1, 1.2, 0.42], color: '#1d1719', tinta: false }); pu.esfera({ radio: 0.0085, lados: 6, en: [0.008, 0.013, 0.009], color: '#ffffff', emite: '#ffffff', fuerza: 0.6, tinta: false });
    const pa = ca.parte('parpado_' + n, { en: [s * 0.062, 0.128, 0.147] }); pa.esfera({ radio: 0.0385, lados: 12, en: [0, 0, 0], escala: [1.02, 1.22, 0.66], color: tono(o.piel, 0.93), tinta: false }); pa.tubo({ puntos: [[-0.036, -0.02, 0.016], [0, -0.043, 0.02], [0.036, -0.02, 0.016]], radio: 0.0045, lados: 5, tramos: 8, color: '#4a2f1e', tinta: false });
    const ce = ca.parte('ceja_' + n, { en: [s * 0.064, 0.187, 0.149] }); ce.tubo({ puntos: [[-0.034, -0.004, 0], [0, 0.007, 0.004], [0.034, -0.004, 0]], radio: 0.0085, lados: 6, tramos: 6, color: '#4a2f1e', tinta: false });
    ca.esfera({ radio: 0.038, lados: 9, en: [s * 0.163, 0.115, 0], escala: [0.6, 1, 0.9], color: o.piel }); ca.esfera({ radio: 0.036, lados: 12, en: [s * 0.103, 0.066, 0.12], gira: [18, s * 40, 0], escala: [1, 0.7, 0.3], color: mezclaColor(o.piel, '#e8604f', o.vaho ? 0.42 : 0.2), tinta: false });
  }
  ca.esfera({ radio: 0.031, lados: 10, en: [0, 0.088, 0.168], escala: [1, 0.9, 1], color: mezclaColor(o.piel, '#e0604a', o.vaho ? 0.42 : 0.26) });
  const boca = (n, fn) => fn(ca.parte('boca_' + n, { en: [0, 0.03, 0.147] })), osc = '#5a1f1c';
  boca('neutra', (b) => b.tubo({ puntos: [[-0.028, 0.001, -0.004], [0, -0.002, 0.004], [0.028, 0.001, -0.004]], radio: 0.0062, lados: 6, tramos: 6, color: '#8a4238', tinta: false }));
  boca('sonrisa', (b) => { b.esfera({ radio: 0.04, lados: 12, en: [0, 0.006, -0.004], escala: [1, 0.62, 0.4], color: osc, tinta: false }); b.caja({ tam: [0.056, 0.013, 0.012], centro: true, en: [0, 0.015, 0.01], color: '#ffffff', tinta: false }); b.esfera({ radio: 0.02, lados: 8, en: [0, -0.012, 0.006], escala: [1, 0.5, 0.4], color: '#e0695f', tinta: false }); });
  boca('sorpresa', (b) => b.esfera({ radio: 0.027, lados: 12, en: [0, -0.006, 0], escala: [0.85, 1.25, 0.45], color: osc, tinta: false }));
  boca('esfuerzo', (b) => { b.caja({ tam: [0.078, 0.034, 0.014], centro: true, en: [0, 0, 0.001], color: osc, tinta: false }); b.caja({ tam: [0.068, 0.024, 0.014], centro: true, en: [0, 0, 0.005], color: '#ffffff', tinta: false }); for (const x of [-0.017, 0, 0.017]) b.caja({ tam: [0.0025, 0.024, 0.014], centro: true, en: [x, 0, 0.0065], color: '#b9b2a8', tinta: false }); b.caja({ tam: [0.068, 0.0028, 0.014], centro: true, en: [0, 0, 0.0065], color: '#b9b2a8', tinta: false }); });
  boca('triste', (b) => b.tubo({ puntos: [[-0.03, -0.012, -0.006], [0, 0.006, 0.004], [0.03, -0.012, -0.006]], radio: 0.0068, lados: 6, tramos: 8, color: '#8a4238', tinta: false }));
  boca('soplo', (b) => { b.esfera({ radio: 0.0125, lados: 8, en: [0, 0, 0.006], escala: [1.1, 0.8, 0.5], color: '#8a4238', tinta: false }); for (const x of [-1, 1]) b.esfera({ radio: 0.052, lados: 12, en: [x * 0.078, 0.012, -0.022], escala: [1, 0.95, 0.75], color: mezclaColor(o.piel, '#e8604f', 0.24), tinta: false }); });   // los mofletes llenos: aguanta el aire
  if (o.gorro === 'casco') { ca.torno({ perfil: [[0.215, 0.165], [0.2, 0.185], [0.19, 0.235], [0.145, 0.31], [0.07, 0.345], [0.001, 0.352]], lados: 24, en: [0, 0.032, 0], color: tono(u, 0.82) }); ca.torno({ perfil: [[0.17, 0.2], [0.215, 0.165]], lados: 24, en: [0, 0.032, 0], color: tono(u, 0.6) }); }
  else if (o.gorro === 'gorra') { ca.torno({ perfil: [[0.172, 0.19], [0.178, 0.23], [0.19, 0.29], [0.1, 0.32], [0.001, 0.322]], lados: 22, en: [0, 0.026, -0.006], color: tono(u, 0.86) }); ca.cilindro({ radio: 0.12, alto: 0.018, lados: 16, arco: 180, en: [0, 0.222, 0.1], gira: [10, -90, 0], color: tono(u, 0.62) }); }
  else { ca.torno({ perfil: [[0.174, 0.17], [0.186, 0.18], [0.186, 0.225], [0.176, 0.235], [0.155, 0.3], [0.08, 0.34], [0.001, 0.345]], lados: 22, en: [0, 0.03, -0.006], color: o.bufanda || '#7a4a3a' }); ca.esfera({ radio: 0.04, lados: 8, en: [0, 0.39, 0], color: '#e9e2d2' }); }
  for (const [n, s] of [['i', 1], ['d', -1]]) {
    const h = to.parte('hombro_' + n, { en: [s * 0.215, 0.42, 0] }); capsula(h, 0.24, 0.075, 0.06, u);
    const c = h.parte('codo_' + n, { en: [0, -0.25, 0] }); capsula(c, 0.2, 0.06, 0.052, u); c.esfera({ radio: 0.054, lados: 10, en: [0, -0.262, 0.004], escala: [0.82, 1.1, 1], color: guante }); for (let d = 0; d < 3; d++) c.tubo({ puntos: [[0, -0.28, 0.03 - d * 0.028], [s * -0.012, -0.325, 0.034 - d * 0.031], [s * -0.04, -0.345, 0.03 - d * 0.028]], radio: 0.0165, lados: 7, tramos: 5, color: guante }); c.tubo({ puntos: [[s * -0.02, -0.255, 0.04], [s * -0.045, -0.29, 0.062], [s * -0.05, -0.318, 0.058]], radio: 0.0175, lados: 7, tramos: 5, color: guante }); c.torno({ perfil: [[0.03, -0.228], [0.064, -0.226], [0.068, -0.215], [0.066, -0.185], [0.05, -0.176]], lados: 10, color: tono(guante, 0.8) });
    if (n === 'd' && o.accion === 'martillea') { c.cilindro({ radio: 0.016, alto: 0.42, lados: 6, en: [0, -0.28, 0.0], gira: [90, 0, 0], color: '#a07a4a' }); c.caja({ tam: [0.09, 0.18, 0.09], centro: true, en: [0, -0.28, 0.42], color: '#54585c' }); }
    const m = cu.parte('cadera_' + n, { en: [s * 0.095, -0.02, 0] }); capsula(m, 0.36, 0.095, 0.075, k);
    const r = m.parte('rodilla_' + n, { en: [0, -0.38, 0] }); capsula(r, 0.3, 0.075, 0.068, k); r.torno({ perfil: [[0.085, -0.42], [0.08, -0.3], [0.088, -0.18], [0.075, -0.17]], lados: 10, color: bota }); r.caja({ tam: [0.13, 0.085, 0.25], en: [0, -0.46, 0.05], color: bota }); r.caja({ tam: [0.14, 0.025, 0.27], en: [0, -0.465, 0.05], color: '#1f1814' });
  }
  if (o.accion === 'carga') { to.caja({ tam: [0.52, 0.28, 0.34], en: [0, 0.12, 0.36], textura: tex.tablones({ color: '#8a7348', tablas: 3, metros: 0.6 }) }); for (const x of [-0.19, 0.19]) to.caja({ tam: [0.05, 0.3, 0.36], en: [x, 0.11, 0.36], color: '#6d5a36' }); }
  if (o.accion === 'vigila') { to.tubo({ puntos: [[-0.14, 0.06, 0.24], [0.2, 0.52, 0.24]], radio: 0.028, lados: 6, tramos: 2, color: '#6b4a2e' }); to.tubo({ puntos: [[0.16, 0.47, 0.24], [0.4, 0.8, 0.24]], radio: 0.013, lados: 6, tramos: 2, color: '#3a3d40' }); }
  const vahos = []; if (o.vaho) for (let i = 0; i < 4; i++) { const v = ca.parte('vaho' + i, { en: [0, 0.02, 0.22] }), s = new THREE.Sprite(new THREE.SpriteMaterial({ map: texVaho(), transparent: true, depthWrite: false, fog: false, opacity: 0 })); s.layers.set(CAPA.SIN_TINTA); s.renderOrder = 32; v.pon(s); vahos.push(s); }
  let base = null;
  const caraPor = o.cara || CARA_DE[o.accion] || 'neutra'; if (!CARAS[caraPor]) throw new Error(`soldado: cara desconocida «${caraPor}» (${CARAS_SOLDADO.join(', ')})`);
  const ponCara = (g, nombre, parpadeo = 0) => {
    const c = CARAS[nombre]; if (!c) throw new Error(`soldado: cara desconocida «${nombre}» (${CARAS_SOLDADO.join(', ')})`);
    const q = g.userData.partes; g.userData._cara = nombre;
    for (const b of ['neutra', 'sonrisa', 'sorpresa', 'esfuerzo', 'triste', 'soplo']) q['boca_' + b].visible = b === c.boca;
    const ci = Math.max(c.cierra, parpadeo);
    for (const [n, s] of [['i', 1], ['d', -1]]) { q['ceja_' + n].position.y = 0.187 + c.ceja; q['ceja_' + n].rotation.z = (-s * c.incl * Math.PI) / 180; q['ojo_' + n].scale.set(c.abre, c.abre, 1); const pa = q['parpado_' + n]; pa.visible = ci > 0.02; q['pupila_' + n].visible = ci < 0.8; pa.scale.set(c.abre, Math.max(0.02, ci) * c.abre, 1.02); pa.position.y = 0.128 + 0.044 * (1 - ci) * c.abre; }
  };
  let posar = null;
  const pose = (g, e) => {
    const q = g.userData.partes;
    q.cuerpo.position.y = 0.94 - (e.baja || 0) + (e.sube || 0); q.cuerpo.rotation.set(e.cx || 0, 0, e.cz || 0); q.torso.rotation.x = e.tr || 0; q.cabeza.rotation.set(-(e.tr || 0) * 0.6 + (e.cb || 0), e.ca || 0, 0);
    const br = (n, h, c) => { const v = h || [0, 0, 0]; q['hombro_' + n].rotation.set(v[0], v[1], v[2]); q['codo_' + n].rotation.x = -(c || 0); };
    br('i', e.hi, e.ci); br('d', e.hd, e.cd);
    q.cadera_i.rotation.x = e.pi || 0; q.cadera_d.rotation.x = e.pd || 0; q.rodilla_i.rotation.x = e.ri || 0; q.rodilla_d.rotation.x = e.rd || 0;
  };
  // la mano a un punto: dos huesos (0,25 y 0,29 m), con el codo hacia abajo y hacia fuera
  const L1 = 0.25, L2 = 0.29, vT = new THREE.Vector3(), vH = new THREE.Vector3(), vE = new THREE.Vector3(), vP = new THREE.Vector3(), vX = new THREE.Vector3(), mA = new THREE.Matrix4(), mB = new THREE.Matrix4(), qA = new THREE.Quaternion();
  const brazo = (q, n, punto, k, prueba) => {
    const s = n === 'i' ? 1 : -1, h = q['hombro_' + n], c = q['codo_' + n];
    q.torso.updateWorldMatrix(true, false); vT.set(...punto); q.torso.worldToLocal(vT).sub(h.position);
    const d = vT.length(); if (prueba) return d;
    const dd = Math.min(L1 + L2 - 0.004, Math.max(0.09, d)), ang = Math.acos(Math.min(1, Math.max(-1, (dd * dd - L1 * L1 - L2 * L2) / (2 * L1 * L2))));
    vH.set(0, -L1 - L2 * Math.cos(ang), L2 * Math.sin(ang)).normalize(); vE.set(0, -1, 0).addScaledVector(vH, vH.y).normalize(); if (vE.lengthSq() < 0.5) vE.set(0, 0, -1);
    vT.normalize(); vP.set(s * 0.55, -1, -0.35); vP.addScaledVector(vT, -vP.dot(vT)).normalize();
    mA.makeBasis(vH, vE, vX.crossVectors(vH, vE)); const x2 = new THREE.Vector3().crossVectors(vT, vP); mB.makeBasis(vT, vP, x2); mB.multiply(mA.transpose());
    qA.setFromRotationMatrix(mB); h.quaternion.slerp(qA, k); c.rotation.x += (-ang - c.rotation.x) * k; return d;
  };
  p.anima((t0, g) => {
    const t = t0 + o.fase, e = f(t), q = g.userData.partes;
    // parpadeo: uno cada 2-4 s, de 0,14 s; a veces doble
    const cic = 2.9, nb = Math.floor((t + o.fase * 1.7) / cic), fb = (t + o.fase * 1.7) - nb * cic - 0.4 - ruido1(nb, 5) * 1.8, pp = (x) => (x > 0 && x < 0.14 ? Math.sin((x / 0.14) * Math.PI) : 0), parp = Math.min(1, pp(fb) * 1.3 + (ruido1(nb, 8) > 0.7 ? pp(fb - 0.2) * 1.3 : 0));
    pose(g, e); posar = (n, desde) => { const h = ACCIONES[n]; if (!h) throw new Error(`soldado: acción desconocida «${n}» (${ACCIONES_SOLDADO.join(', ')})`); pose(g, h(desde === undefined ? t : t0 - desde)); ponCara(g, o.cara || CARA_DE[n] || 'neutra', parp); };
    g.userData.accion = (n, desde) => posar(n, desde);
    ponCara(g, caraPor, parp); g.userData.cara = (n) => ponCara(g, n, parp);
    const mx = Math.sin(nb * 2.1) * 0.35, mira = (x, y) => { for (const n of ['i', 'd']) q['pupila_' + n].position.set(x * 0.0105, y * 0.0125, 0.011); }; mira(mx, -0.1); g.userData.mira = mira;
    g.userData.agarra = ({ i = null, d = null, k = 1, inclina = true } = {}) => {
      const falta = () => Math.max(i ? brazo(q, 'i', i, 1, true) : 0, d ? brazo(q, 'd', d, 1, true) : 0) - (L1 + L2 - 0.01);
      if (inclina && k > 0) { const r0 = q.torso.rotation.x; let r = r0; for (let n = 0; n < 26 && falta() > 0 && r < r0 + 1.25; n++) { r += 0.05; q.torso.rotation.x = r; } r = r0 + (r - r0) * k; q.torso.rotation.x = r; q.cabeza.rotation.x = -(r - r0) * 0.45 - r0 * 0.6; }
      if (i) brazo(q, 'i', i, k); if (d) brazo(q, 'd', d, k);
      return Math.max(0, falta());
    };
    if (!base) base = { p: g.position.clone(), r: g.rotation.y };
    if (o.recorre) {
      const [dx, dz] = o.recorre, L = Math.hypot(dx, dz), T = L / o.velocidad, u2 = (((t / T) % 2) + 2) % 2, ida = u2 < 1, s = ida ? u2 : 2 - u2, gir = Math.atan2(dx, dz);
      g.position.set(base.p.x + dx * s, base.p.y, base.p.z + dz * s);
      const v = Math.min(1, Math.min(u2 % 1, 1 - (u2 % 1)) * T / 0.35); g.rotation.y = gir + (ida ? 0 : Math.PI) + (1 - v) * (Math.PI / 2) * ((u2 % 1) < 0.5 ? -1 : 1);
    }
    if (o.vaho) for (let i = 0; i < 4; i++) { const kk = (((t * 0.4 + i * 0.045) % 1) + 1) % 1, w = Math.min(1, kk / 0.6), x = q['vaho' + i]; x.position.set(0.02 * (i - 1.5) * w, 0.02 + w * (0.05 + 0.02 * i), 0.18 + w * (0.24 + 0.05 * i)); x.scale.setScalar(0.07 + 0.26 * w); vahos[i].material.opacity = kk < 0.6 ? 0.42 * Math.sin(Math.pow(w, 0.6) * Math.PI) : 0; vahos[i].material.rotation = i * 1.7 + w * 0.6; }
  });
  return listo(p.fin(), { manto: 0.35, desgaste: 0.35, grano: 0.25 });
});

// ---- tus propias manos (la vista en primera persona) ----
registrar('manos_yo', { mundo: M, desc: 'Tus manos en primera persona: dos antebrazos que entran por abajo, pegados a la cámara. En `alFotograma(s, { t, camara, piezas })`: `piezas.yo.userData.pon(camara, t, "empuja")`. Gestos: reposo, empuja (las palmas contra lo de delante), golpea (puñetazos, uno y otro), agarra (dos puños cerrados: un asa, un volante), tiembla, nada (aparta el agua) y arriba (alcanza lo de encima). Opciones: `{ fuerza: 0..1, i: [x, y, z], d: [x, y, z] }` lleva cada mano a un punto del plató, y `puno: 0..1` cierra los dedos. La cámara del plano, a la altura de los ojos y con `fov` 60 a 75. Fuera de ese plano no se ve (se esconde sola si no la llamas).', op: { manga: '#6d7150', guante: '#8f6d47', piel: '#e8b48f', guantes: true } }, (o) => {
  const p = new Pieza('manos_yo'), c = o.guantes ? o.guante : o.piel, c2 = tono(c, 0.86);
  for (const [n, s] of [['i', -1], ['d', 1]]) {
    // el brazo, de la muñeca (0, 0, 0) hacia atrás (+Z); la mano, hacia −Z con la palma abajo
    const b = p.parte('brazo_' + n); b.cilindro({ radio: 0.043, radio2: 0.062, alto: 0.6, lados: 18, en: [0, 0, 0.05], gira: [90, 0, 0], color: o.manga });
    b.torno({ perfil: [[0.036, 0], [0.047, 0.004], [0.05, 0.028], [0.047, 0.05], [0.04, 0.055]], lados: 18, en: [0, 0, 0.03], gira: [90, 0, 0], color: tono(o.manga, 0.8) });
    b.esfera({ radio: 0.04, lados: 16, en: [0, 0, 0.012], color: c2 }); const m = b.parte('mano_' + n); m.torno({ perfil: [[0.034, 0], [0.04, 0.012], [0.04, 0.05]], lados: 16, en: [0, 0, 0.02], gira: [-90, 0, 0], color: c2 });
    m.esfera({ radio: 0.052, lados: 18, en: [0, 0, -0.05], escala: [0.98, 0.5, 1.12], color: c });
    for (let k = 0; k < 4; k++) {
      const x = -0.036 + k * 0.024, L = [0.034, 0.038, 0.036, 0.029][s > 0 ? k : 3 - k], r = 0.0125;
      const f = m.parte(`d${k}_${n}`, { en: [x, 0.004, -0.098] }); f.esfera({ radio: r * 1.12, lados: 10, en: [0, 0, 0], color: c }); f.cilindro({ radio: r, alto: L, lados: 10, en: [0, 0, 0], gira: [-90, 0, 0], color: c });
      const f2 = f.parte(`e${k}_${n}`, { en: [0, 0, -L] }); f2.esfera({ radio: r, lados: 10, en: [0, 0, 0], color: c }); f2.cilindro({ radio: r, radio2: r * 0.88, alto: L * 0.8, lados: 10, en: [0, 0, 0], gira: [-90, 0, 0], color: c }); f2.esfera({ radio: r * 0.92, lados: 10, en: [0, 0, -L * 0.8], color: o.guantes ? c : o.piel });
    }
    const q = m.parte('pulgar_' + n, { en: [-s * 0.045, -0.004, -0.035], gira: [0, s * 42, 0] }); q.esfera({ radio: 0.017, lados: 10, en: [0, 0, 0], color: c }); q.cilindro({ radio: 0.0155, radio2: 0.0135, alto: 0.05, lados: 10, en: [0, 0, 0], gira: [-90, 0, 0], color: c }); q.esfera({ radio: 0.0138, lados: 10, en: [0, 0, -0.05], color: c });
  }
  // gestos en el espacio de la cámara: [x, y, z] de la muñeca (x para la derecha, se refleja), cuánto se levanta la mano y cuánto se cierra
  const G = {
    reposo: (t, s) => ({ m: [0.17, -0.2 + 0.006 * Math.sin(t * 1.8 + s), -0.42], alza: 0.15, puno: 0.35, gira: 0 }),
    empuja: (t, s, f) => ({ m: [0.13, -0.08 + 0.008 * Math.sin(t * 29 + s) * f, -0.47 - 0.03 * f * Math.sin(t * 3.2)], alza: 1.25, puno: 0.05, gira: 0 }),
    golpea: (t, s, f) => { const k = (((t * 2.5 + (s > 0 ? 0 : 0.5)) % 1) + 1) % 1, g = k < 0.35 ? -0.35 * Math.sin((k / 0.35) * Math.PI) : k < 0.5 ? Math.sin(((k - 0.35) / 0.3) * Math.PI) : Math.max(0, 1 - (k - 0.5) / 0.3); return { m: [0.12 - 0.03 * g, -0.15 + 0.1 * g, -0.4 - 0.2 * g * f], alza: 0.35, puno: 1, gira: 0.3 }; },
    agarra: (t, s, f) => ({ m: [0.13, -0.13 + 0.004 * Math.sin(t * 33 + s) * f, -0.48], alza: 0.2, puno: 0.92, gira: -0.2 }),
    tiembla: (t, s, f) => ({ m: [0.12 + 0.006 * Math.sin(t * 41 + s) * f, -0.14 + 0.006 * Math.sin(t * 37 + 2 * s) * f, -0.42], alza: 0.7, puno: 0.25 + 0.05 * Math.sin(t * 23), gira: 0.5 }),
    nada: (t, s) => { const k = (((t * 0.8) % 1) + 1) % 1, a = k < 0.35 ? k / 0.35 : 1 - (k - 0.35) / 0.65, e = a * a * (3 - 2 * a); return { m: [0.34 - 0.27 * e, -0.17 + 0.05 * e, -0.36 - 0.2 * e], alza: 0.1 + 0.3 * (1 - e), puno: 0.08, gira: 0.9 * (1 - e) }; },
    arriba: (t, s, f) => ({ m: [0.12, 0.06 + 0.01 * Math.sin(t * 27 + s) * f, -0.44], alza: 0.7, puno: 0.12, gira: 0 }),
  };
  const v = new THREE.Vector3(), w = new THREE.Vector3(), inv = new THREE.Matrix4();
  p.anima((t, g) => { g.visible = false; });
  const grupo = p.fin();
  grupo.userData.pon = (cam, t, gesto = 'reposo', { fuerza = 1, i = null, d = null, puno = null } = {}) => {
    const fn = G[gesto]; if (!fn) throw new Error(`manos_yo: gesto desconocido «${gesto}» (${Object.keys(G).join(', ')})`);
    cam.updateMatrixWorld(true); grupo.visible = true; grupo.parent.updateWorldMatrix(true, false);
    inv.copy(grupo.parent.matrixWorld).invert().multiply(cam.matrixWorld).decompose(grupo.position, grupo.quaternion, grupo.scale); inv.copy(cam.matrixWorld).invert();
    const q = grupo.userData.partes;
    for (const [n, s, meta] of [['i', -1, i], ['d', 1, d]]) {
      const e = fn(t, s, fuerza); v.set(e.m[0] * s, e.m[1], e.m[2]); if (meta) v.set(...meta).applyMatrix4(inv);
      const b = q['brazo_' + n]; b.position.copy(v); w.set(s * 0.3, -0.55, 0.02).sub(v).normalize();      // el codo, fuera de cuadro
      b.quaternion.setFromUnitVectors(new THREE.Vector3(0, 0, 1), w);
      const cierra = puno ?? e.puno, m = q['mano_' + n]; m.rotation.set(e.alza, 0, -s * e.gira);
      for (let k = 0; k < 4; k++) { const z = cierra * (1.5 + 0.06 * k); q[`d${k}_${n}`].rotation.x = -z; q[`e${k}_${n}`].rotation.x = -z * 1.15; }
      q['pulgar_' + n].rotation.x = -0.7 * cierra; q['pulgar_' + n].rotation.y = s * (0.73 - 1.1 * cierra);
    }
  };
  return listo(grupo, { manto: 0, desgaste: 0.2, grano: 0.25 });
});
