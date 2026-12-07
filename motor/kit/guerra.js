// Kit · mundo «guerra»: lo que rodea a las máquinas en los dioramas del modo realista: muros y fachadas en ruinas,
// cascotes, sacos terreros, erizos antitanque, cráteres, alambradas y bidones. Medidas reales; texturas del motor.
import { Pieza } from '../src/ayudas.js';
import { tex } from '../src/pintura.js';
import { registrar } from '../src/registro.js';
import { azar, tono, mezclaColor } from '../src/util.js';

const M = 'guerra';

/** Borde superior roto: puntos de izquierda a derecha entre `bajo` y `alto` (fracción del alto). */
function bordeRoto(r, ancho, alto, n, bajo, altoMax) {
  const pts = [];
  for (let i = 0; i <= n; i++) {
    const x = -ancho / 2 + (ancho * i) / n;
    const borde = i === 0 || i === n ? r.entre(bajo, altoMax) : r.entre(bajo, altoMax);
    pts.push([x, alto * borde]);
    if (i < n && r() < 0.45) pts.push([x + (ancho / n) * r.entre(0.3, 0.7), alto * r.entre(bajo * 0.8, altoMax)]);   // dientes
  }
  return pts;
}

registrar('muro_ruina', {
  mundo: M,
  desc: 'Muro de ladrillo roto (6 × 4 m, 0,4 de grueso) con el borde de arriba mellado y huecos de ventana. A lo largo de X. `ventanas`: cuántas; `roto`: 0..1 (cuánto le falta arriba); `color` del ladrillo.',
  op: { ancho: 6, alto: 4, grosor: 0.4, ventanas: 2, roto: 0.5, color: '#9a5a44', semilla: 1 },
}, (o) => {
  const p = new Pieza('muro_ruina', { tinta: 'edificio' });
  const r = azar(o.semilla);
  const top = bordeRoto(r, o.ancho, o.alto, 7, 1 - o.roto, 1);
  const forma = [[-o.ancho / 2, 0], [o.ancho / 2, 0], ...top.reverse()];
  const agujeros = [];
  for (let i = 0; i < o.ventanas; i++) {
    const cx = -o.ancho / 2 + (o.ancho * (i + 0.5)) / o.ventanas, w = Math.min(1.1, o.ancho / o.ventanas * 0.5), y0 = o.alto * 0.3, h = Math.min(1.5, o.alto * 0.35);
    if (y0 + h < o.alto * (1 - o.roto) - 0.2) agujeros.push([[cx - w / 2, y0], [cx - w / 2, y0 + h], [cx + w / 2, y0 + h], [cx + w / 2, y0]]);
  }
  p.extrusion({ forma, agujeros, fondo: o.grosor, textura: tex.ladrillo({ color: o.color }) });
  // ladrillos sueltos al pie
  for (let i = 0; i < 9; i++) p.caja({ tam: [0.24, 0.07, 0.12], en: [r.entre(-o.ancho / 2, o.ancho / 2), 0, r.entre(-0.8, 0.8)], gira: [r.entre(-20, 20), r.entre(0, 180), r.entre(-20, 20)], color: tono(o.color, r.entre(0.8, 1.1)) });
  return p.fin();
});

registrar('fachada_ruina', {
  mundo: M,
  desc: 'Fachada de edificio de pisos destripado (10 m de ancho, 3 pisos de 3,2 m): ventanas vacías en rejilla, arriba rota, forjados asomando. Mira a +Z. `pisos`, `ancho`, `color` (enlucido) y `ladrillo` (lo que se ve donde falta el enlucido).',
  op: { ancho: 10, pisos: 3, altoPiso: 3.2, grosor: 0.45, color: '#b9ab95', ladrillo: '#8f5a45', semilla: 2 },
}, (o) => {
  const p = new Pieza('fachada_ruina', { tinta: 'edificio' });
  const r = azar(o.semilla), H = o.pisos * o.altoPiso, W = o.ancho;
  const top = bordeRoto(r, W, H, 9, 0.62, 1);
  const forma = [[-W / 2, 0], [W / 2, 0], ...top.reverse()];
  const agujeros = [], nv = Math.max(2, Math.round(W / 2.4));
  for (let f = 0; f < o.pisos; f++) for (let c = 0; c < nv; c++) {
    const cx = -W / 2 + (W * (c + 0.5)) / nv, y0 = f * o.altoPiso + (f === 0 ? 0.9 : 0.8), w = Math.min(1.2, (W / nv) * 0.5), h = 1.6;
    const tope = Math.min(...top.filter(([x]) => Math.abs(x - cx) < w).map(([, y]) => y).concat([H]));
    if (y0 + h < tope - 0.35) agujeros.push([[cx - w / 2, y0], [cx - w / 2, y0 + h], [cx + w / 2, y0 + h], [cx + w / 2, y0]]);
  }
  p.extrusion({ forma, agujeros, fondo: o.grosor, textura: tex.enlucido({ color: o.color }) });
  // por detrás, ladrillo (se ve por las ventanas y los bordes)
  p.extrusion({ forma, agujeros, fondo: 0.05, en: [0, 0, -o.grosor / 2 - 0.03], textura: tex.ladrillo({ color: o.ladrillo }) });
  // forjados rotos asomando por detrás
  for (let f = 1; f < o.pisos; f++) for (let i = 0; i < 2; i++) {
    const w = r.entre(1.5, 3.5);
    p.caja({ tam: [w, 0.22, r.entre(0.8, 2)], en: [r.entre(-W / 2 + w / 2, W / 2 - w / 2), f * o.altoPiso - 0.1, -o.grosor / 2 - 0.6], gira: [r.entre(-12, 6), 0, r.entre(-6, 6)], textura: tex.hormigon({ color: '#8d8a84' }) });
  }
  return p.fin();
});

registrar('cascotes', {
  mundo: M,
  desc: 'Montón de escombros (3 m de diámetro y 1 de alto): tierra, ladrillos, trozos de hormigón y alguna viga. `tam` escala el montón.',
  op: { tam: 3, alto: 1, color: '#8a7a68', ladrillo: '#93594a', semilla: 3 },
}, (o) => {
  const p = new Pieza('cascotes');
  const r = azar(o.semilla), R = o.tam / 2;
  p.esfera({ radio: R, en: [0, 0, 0], media: true, achata: o.alto / R, lados: 14, textura: tex.tierra({ color: o.color }) });
  for (let i = 0; i < 26; i++) {
    const a = r() * 6.283, d = Math.sqrt(r()) * R * 0.95, y = Math.max(0, o.alto * (1 - (d / R) ** 2) - 0.12);
    const hormigon = r() < 0.4, s = hormigon ? r.entre(0.25, 0.6) : 0.24;
    p.caja({ tam: hormigon ? [s, s * 0.45, s * 0.8] : [0.24, 0.07, 0.12], en: [Math.cos(a) * d, y, Math.sin(a) * d], gira: [r.entre(-40, 40), r.entre(0, 180), r.entre(-40, 40)], ...(hormigon ? { textura: tex.hormigon({ color: '#9b978f' }) } : { color: tono(o.ladrillo, r.entre(0.75, 1.15)) }) });
  }
  if (r() < 0.7) p.caja({ tam: [R * 1.4, 0.18, 0.12], en: [0, o.alto * 0.6, 0], gira: [r.entre(-25, 25), r.entre(0, 180), r.entre(10, 30)], textura: tex.chapa({ color: '#5a4b40' }) });
  return p.fin();
});

registrar('sacos', {
  mundo: M,
  desc: 'Parapeto de sacos terreros a lo largo de X (3 m de largo, 3 filas al tresbolillo, 0,75 m de alto). `largo`, `filas`, `curva` (grados de curvatura).',
  op: { largo: 3, filas: 3, color: '#a3916b', curva: 0, semilla: 4 },
}, (o) => {
  const p = new Pieza('sacos');
  const r = azar(o.semilla), L = 0.6, n = Math.max(1, Math.round(o.largo / L));
  for (let f = 0; f < o.filas; f++) for (let i = 0; i < n - (f % 2); i++) {
    const x = -o.largo / 2 + L * (i + 0.5 + (f % 2) * 0.5), ang = (o.curva * x) / o.largo;
    const z = (x * x) * Math.sin((o.curva * Math.PI) / 180) * 0.15;
    p.esfera({ radio: 0.5, en: [x, 0.13 + f * 0.24, z], escala: [0.62, 0.27, 0.38], gira: ang + r.entre(-6, 6), lados: 12, textura: tex.tela({ color: tono(o.color, r.entre(0.88, 1.08)) }) });
  }
  return p.fin();
});

registrar('erizo', {
  mundo: M,
  desc: 'Erizo checo antitanque: tres perfiles de acero cruzados (1,8 m).',
  op: { tam: 1.8, color: '#4a4540', semilla: 5 },
}, (o) => {
  const p = new Pieza('erizo');
  const L = o.tam * 1.15, mat = { textura: tex.chapa({ color: o.color }) };
  for (const g of [[45, 0, 35], [-45, 0, 35], [0, 90, -54]]) {
    p.caja({ tam: [0.14, L, 0.05], en: [0, o.tam / 2, 0], gira: g, centro: true, ...mat });
    p.caja({ tam: [0.05, L, 0.14], en: [0, o.tam / 2, 0], gira: g, centro: true, ...mat, funde: true });
  }
  return p.fin();
});

registrar('crater', {
  mundo: M,
  desc: 'Cráter de obús: hoyo con el borde levantado (4 m de diámetro). `tam` = diámetro.',
  op: { tam: 4, color: '#6f5f4c', semilla: 6 },
}, (o) => {
  const p = new Pieza('crater', { tinta: 'suelo' });
  const R = o.tam / 2;
  p.torno({ perfil: [[0.01, -0.02], [R * 0.45, -0.05], [R * 0.8, 0.22], [R, 0.3], [R * 1.25, 0.12], [R * 1.5, 0.0]], lados: 28, textura: tex.tierra({ color: o.color }) });
  p.cilindro({ radio: R * 0.5, alto: 0.02, en: [0, 0.0, 0], lados: 24, color: tono(o.color, 0.6) });
  return p.fin();
});

registrar('alambrada', {
  mundo: M,
  desc: 'Alambrada de espino a lo largo de X: postes de madera cada 2,5 m y tres hilos (`largo` 7,5 m).',
  op: { largo: 7.5, alto: 1.3, color: '#6b5a48' },
}, (o) => {
  const p = new Pieza('alambrada');
  const n = Math.max(2, Math.round(o.largo / 2.5) + 1);
  for (let i = 0; i < n; i++) p.caja({ tam: [0.1, o.alto, 0.1], en: [-o.largo / 2 + (o.largo * i) / (n - 1), 0, 0], gira: [0, 0, (i % 2 ? 4 : -3)], textura: tex.madera({ color: o.color }) });
  for (const y of [0.35, 0.75, 1.15].map((k) => k * o.alto / 1.3)) {
    const pts = []; for (let i = 0; i <= 30; i++) pts.push([-o.largo / 2 + (o.largo * i) / 30, y - Math.sin((i / 30) * Math.PI * (n - 1)) ** 2 * 0.06, 0.06]);
    p.tubo({ puntos: pts, radio: 0.008, lados: 4, color: '#5b5650', tapas: false });
  }
  return p.fin();
});

registrar('bidon', {
  mundo: M,
  desc: 'Bidón de combustible de 200 l (0,9 m) con aros. `color`; `tumbado: true`.',
  op: { color: '#4f5a3c', tumbado: false },
}, (o) => {
  const p = new Pieza('bidon');
  const g = o.tumbado ? [90, 0, 0] : 0, en = o.tumbado ? [0, 0.29, -0.44] : [0, 0, 0];
  const pt = p.parte('cuerpo', { en, gira: g });
  pt.cilindro({ radio: 0.29, alto: 0.88, lados: 22, textura: tex.chapa({ color: o.color }) });
  for (const y of [0.29, 0.59]) pt.cilindro({ radio: 0.3, alto: 0.03, en: [0, y, 0], lados: 22, color: tono(o.color, 0.8), funde: true });
  return p.fin();
});
