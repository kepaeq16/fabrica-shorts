// Preajustes de luz. Luz cálida y sombras azules o violetas, nunca marrones.
//
// Un preajuste es un objeto de números y colores; `mezclarLuz(a, b, k)` interpola entre dos (para cambiar de luz dentro
// de un plano). En la historia se usa por nombre (`luz: 'atardecer'`), o por nombre con retoques:
// `luz: { base: 'dia', sol: { az: 120 }, niebla: { lejos: 200 } }`.
//
//   sol        az/el en grados: hacia dónde está el sol (o la luna, o la luz principal de un interior).
//              az 0 = detrás de la cámara (+Z, luz de frente), 90 = a la derecha (+X), 180 = al fondo (−Z, contraluz).
//              color = multiplicador LINEAL [r,g,b]; fuerza lo escala. Es la única luz que arroja sombras.
//   ambiente   cielo/suelo = multiplicadores LINEALES de la luz de relleno: ES el color de las sombras.
//   cielo      colores EN PANTALLA (#hex) de arriba, medio y horizonte; disco del sol o la luna; estrellas 0..1.
//   niebla     del color del horizonte; cerca/lejos en metros.
//   tarjeta    cuánto de la luz directa y de la ambiente llega a los personajes (dir, amb).
//   puntuales  cuánto cuentan las luces puntuales de las piezas (antorchas, lámparas, pantallas): de día casi nada.
//   grado      corrección final: exposicion, saturacion, contraste, vineta, resplandor.
import { mezcla, mezcla3, mezclaColor } from './util.js';
import { DETALLE } from './detalle.js';

export const LUCES = {
  dia: {
    sol: { az: 48, el: 46, color: [1.0, 0.93, 0.8], fuerza: 1.05 },
    ambiente: { cielo: [0.4, 0.47, 0.68], suelo: [0.36, 0.31, 0.32] },
    cielo: { arriba: '#2c6fd6', medio: '#5fa2ec', horizonte: '#c6ddf6', disco: '#fff4d2', tamDisco: 2.4, halo: 0.35, estrellas: 0 },
    niebla: { color: '#c6ddf6', cerca: 50, lejos: 460 },
    nubes: { luz: '#ffffff', sombra: '#bcc8ee' },
    tarjeta: { dir: 0.5, amb: 1.5 }, puntuales: 0.22,
    letrero: '#ffffff',
    fondo: { tinte: '#ffffff', bruma: 0.38 },
    grado: { exposicion: 1.0, saturacion: 1.1, contraste: 1.06, vineta: 0.16, resplandor: 0.5 },
  },
  amanecer: {
    sol: { az: 128, el: 13, color: [1.0, 0.7, 0.5], fuerza: 1.0 },
    ambiente: { cielo: [0.42, 0.42, 0.66], suelo: [0.42, 0.3, 0.34] },
    cielo: { arriba: '#5f86d8', medio: '#f0b6c2', horizonte: '#ffe2b4', disco: '#fff0c8', tamDisco: 3.2, halo: 0.8, estrellas: 0 },
    niebla: { color: '#f6d6c4', cerca: 22, lejos: 260 },
    nubes: { luz: '#ffe0cf', sombra: '#b9a6dc' },
    tarjeta: { dir: 0.5, amb: 1.55 }, puntuales: 0.5,
    letrero: '#fff1e6',
    fondo: { tinte: '#f3d2d2', bruma: 0.5 },
    grado: { exposicion: 1.0, saturacion: 1.1, contraste: 1.04, vineta: 0.18, resplandor: 0.7 },
  },
  atardecer: {
    sol: { az: 152, el: 9, color: [1.0, 0.5, 0.22], fuerza: 1.55 },
    ambiente: { cielo: [0.3, 0.27, 0.58], suelo: [0.33, 0.2, 0.34] },
    cielo: { arriba: '#4f4aa6', medio: '#ee7f86', horizonte: '#ffc978', disco: '#fff0b0', tamDisco: 4.2, halo: 1.1, estrellas: 0.1 },
    niebla: { color: '#f2ad8c', cerca: 28, lejos: 300 },
    nubes: { luz: '#ffc49a', sombra: '#8f76c8' },
    tarjeta: { dir: 0.42, amb: 1.9 }, puntuales: 0.75,
    letrero: '#ffe3cf',
    fondo: { tinte: '#c98bb4', bruma: 0.45 },
    grado: { exposicion: 1.0, saturacion: 1.16, contraste: 1.06, vineta: 0.22, resplandor: 0.8 },
  },
  noche: {
    sol: { az: 140, el: 42, color: [0.46, 0.56, 1.0], fuerza: 0.8, luna: true },
    ambiente: { cielo: [0.13, 0.17, 0.44], suelo: [0.11, 0.1, 0.28] },
    cielo: { arriba: '#0b1246', medio: '#1c2a7e', horizonte: '#3d4cae', disco: '#f3f1ff', tamDisco: 3.0, halo: 0.55, estrellas: 1 },
    niebla: { color: '#2b3784', cerca: 26, lejos: 260 },
    nubes: { luz: '#5f6fc4', sombra: '#2c3582' },
    tarjeta: { dir: 0.55, amb: 2.6 }, puntuales: 1,
    letrero: '#8f9ae0',
    fondo: { tinte: '#4a57b8', bruma: 0.4 },
    grado: { exposicion: 1.0, saturacion: 1.18, contraste: 1.05, vineta: 0.26, resplandor: 0.9 },
  },
  interior_calido: {
    sol: { az: 24, el: 60, color: [1.0, 0.84, 0.62], fuerza: 0.78 },
    ambiente: { cielo: [0.46, 0.36, 0.4], suelo: [0.27, 0.2, 0.32] },
    cielo: { arriba: '#2c6fd6', medio: '#5fa2ec', horizonte: '#c6ddf6', disco: '#fff4d2', tamDisco: 2.4, halo: 0.3, estrellas: 0 },
    niebla: { color: '#c6ddf6', cerca: 60, lejos: 500 },
    nubes: { luz: '#ffffff', sombra: '#bcc8ee' },
    tarjeta: { dir: 0.5, amb: 1.55 }, puntuales: 1,
    letrero: '#ffeeda',
    fondo: { tinte: '#ffffff', bruma: 0.38 },
    grado: { exposicion: 1.0, saturacion: 1.12, contraste: 1.06, vineta: 0.24, resplandor: 0.8 },
  },
  interior_frio: {
    sol: { az: 10, el: 64, color: [0.5, 0.66, 1.0], fuerza: 0.42 },
    ambiente: { cielo: [0.15, 0.19, 0.44], suelo: [0.11, 0.1, 0.28] },
    cielo: { arriba: '#0b1246', medio: '#1c2a7e', horizonte: '#3d4cae', disco: '#f3f1ff', tamDisco: 3.0, halo: 0.55, estrellas: 1 },
    niebla: { color: '#2b3784', cerca: 40, lejos: 300 },
    nubes: { luz: '#5f6fc4', sombra: '#2c3582' },
    tarjeta: { dir: 0.55, amb: 2.4 }, puntuales: 1,
    letrero: '#9aa6ea',
    fondo: { tinte: '#4a57b8', bruma: 0.4 },
    grado: { exposicion: 1.0, saturacion: 1.16, contraste: 1.05, vineta: 0.3, resplandor: 1.0 },
  },
};
LUCES.interior_calido.sol.luna = false;
LUCES.interior_frio.sol.luna = true;

// ---- Luces del modo realista (`crearCorto({ estilo: 'realista' })`) ----
// Además de lo de arriba llevan `entorno` (la luz que llega de todas partes y se refleja en el metal: tipo 'estudio' o
// 'cielo', y su fuerza), `contra` (un contraluz sin sombra que recorta el borde de las cosas) y, en el cielo,
// `nubosidad` (0 = despejado, 1 = cubierto: nubes de verdad pintadas en el cielo, no tarjetas).
// La regla: luz de día, color vivo y saturado. Nada de grises ni de fondo negro.
const BASE_REAL = { nubes: { luz: '#ffffff', sombra: '#9fb0c8' }, tarjeta: { dir: 0.5, amb: 1.4 }, puntuales: 0.4, letrero: '#ffffff', fondo: { tinte: '#ffffff', bruma: 0.4 } };
const SIN_CONTRA = { az: 0, el: 30, color: [1, 1, 1], fuerza: 0 };
Object.assign(LUCES, {
  /** Estudio de color: fondo degradado azul marino → turquesa, luz principal cálida y contraluz naranja. Piezas sueltas. */
  estudio: {
    ...BASE_REAL,
    sol: { az: 38, el: 50, color: [1.0, 0.95, 0.86], fuerza: 2.1 },
    contra: { az: 215, el: 28, color: [1.0, 0.58, 0.25], fuerza: 1.6 },
    ambiente: { cielo: [0.2, 0.27, 0.38], suelo: [0.1, 0.12, 0.15] },
    cielo: { arriba: '#0c1930', medio: '#173a5a', horizonte: '#24627a', disco: '#24627a', tamDisco: 0, halo: 0, estrellas: 0, nubosidad: 0 },
    niebla: { color: '#24627a', cerca: 20, lejos: 70 },
    entorno: { tipo: 'estudio', fuerza: 1.25 }, vacio: true,
    grado: { exposicion: 1.12, saturacion: 1.18, contraste: 1.08, vineta: 0.2, resplandor: 0.55 },
  },
  /** Diorama: un trozo de mundo que flota en un cielo claro (degradado azul), sol alto, sombras marcadas. */
  diorama: {
    ...BASE_REAL,
    sol: { az: 42, el: 55, color: [1.0, 0.95, 0.86], fuerza: 2.0 },
    contra: { az: 220, el: 30, color: [0.75, 0.88, 1.0], fuerza: 0.8 },
    ambiente: { cielo: [0.34, 0.42, 0.55], suelo: [0.2, 0.17, 0.13] },
    cielo: { arriba: '#3f78b8', medio: '#7fb0dc', horizonte: '#cfe4f3', disco: '#cfe4f3', tamDisco: 0, halo: 0, estrellas: 0, nubosidad: 0 },
    niebla: { color: '#c3dcef', cerca: 24, lejos: 80 },
    entorno: { tipo: 'cielo', fuerza: 1.0 }, vacio: true,
    grado: { exposicion: 1.12, saturacion: 1.16, contraste: 1.08, vineta: 0.16, resplandor: 0.45 },
  },
  /** Campo de día: cielo azul intenso con cúmulos, sol cálido, sombras duras. La luz por defecto de este formato. */
  campo: {
    ...BASE_REAL,
    sol: { az: 55, el: 40, color: [1.0, 0.93, 0.8], fuerza: 2.7 },
    contra: { az: 235, el: 25, color: [0.7, 0.85, 1.0], fuerza: 0.7 },
    ambiente: { cielo: [0.32, 0.42, 0.6], suelo: [0.2, 0.18, 0.13] },
    cielo: { arriba: '#1f63c0', medio: '#4f95e0', horizonte: '#b4d6f2', disco: '#fff4d6', tamDisco: 1.4, halo: 0.45, estrellas: 0, nubosidad: 0.45 },
    niebla: { color: '#b4d2ec', cerca: 40, lejos: 380 },
    entorno: { tipo: 'cielo', fuerza: 0.9 }, vacio: false,
    grado: { exposicion: 1.08, saturacion: 1.18, contraste: 1.1, vineta: 0.16, resplandor: 0.45 },
  },
  /** Mar abierto o costa: azul profundo, horizonte limpio, pocas nubes, mucha luz rebotada. */
  mar: {
    ...BASE_REAL,
    sol: { az: 60, el: 45, color: [1.0, 0.95, 0.85], fuerza: 2.6 },
    contra: { az: 240, el: 22, color: [0.75, 0.9, 1.0], fuerza: 0.8 },
    ambiente: { cielo: [0.3, 0.45, 0.65], suelo: [0.12, 0.22, 0.3] },
    cielo: { arriba: '#1857b0', medio: '#3d8be0', horizonte: '#a9d4f5', disco: '#fff6dc', tamDisco: 1.3, halo: 0.5, estrellas: 0, nubosidad: 0.3 },
    niebla: { color: '#a6cdec', cerca: 50, lejos: 450 },
    entorno: { tipo: 'cielo', fuerza: 1.0 }, vacio: false,
    grado: { exposicion: 1.08, saturacion: 1.2, contraste: 1.1, vineta: 0.14, resplandor: 0.5 },
  },
  /** Atardecer dorado: sol bajo naranja, cielo de azul a melocotón, sombras largas. Para el plano bonito y el final. */
  dorado: {
    ...BASE_REAL,
    nubes: { luz: '#ffd2a0', sombra: '#8a6b8f' },
    sol: { az: 110, el: 12, color: [1.0, 0.7, 0.42], fuerza: 2.6 },
    contra: { az: 290, el: 20, color: [0.55, 0.65, 1.0], fuerza: 0.6 },
    ambiente: { cielo: [0.34, 0.3, 0.42], suelo: [0.22, 0.15, 0.1] },
    cielo: { arriba: '#27478c', medio: '#d9846a', horizonte: '#ffc07a', disco: '#fff0c8', tamDisco: 3, halo: 1.0, estrellas: 0, nubosidad: 0.35 },
    niebla: { color: '#e9ad7c', cerca: 30, lejos: 300 },
    entorno: { tipo: 'cielo', fuerza: 0.8 }, vacio: false,
    grado: { exposicion: 1.1, saturacion: 1.22, contraste: 1.1, vineta: 0.2, resplandor: 0.8 },
  },
  /** Nublado claro: luz suave y legible, pero con color (no gris). */
  nublado: {
    ...BASE_REAL,
    sol: { az: 30, el: 62, color: [1.0, 0.97, 0.92], fuerza: 1.3 },
    contra: SIN_CONTRA,
    ambiente: { cielo: [0.42, 0.47, 0.55], suelo: [0.22, 0.2, 0.17] },
    cielo: { arriba: '#5f86b4', medio: '#9bb6d3', horizonte: '#d3dfe9', disco: '#ffffff', tamDisco: 0, halo: 0.2, estrellas: 0, nubosidad: 0.8 },
    niebla: { color: '#c6d4e1', cerca: 30, lejos: 260 },
    entorno: { tipo: 'cielo', fuerza: 1.1 }, vacio: false,
    grado: { exposicion: 1.1, saturacion: 1.1, contraste: 1.07, vineta: 0.16, resplandor: 0.35 },
  },
  /** Ciudad en ruinas: sol bajo y cálido entre humo, bruma ámbar (cálida, no parda). */
  ruinas: {
    ...BASE_REAL,
    nubes: { luz: '#ffe0b8', sombra: '#8f7a70' },
    sol: { az: 125, el: 26, color: [1.0, 0.8, 0.55], fuerza: 2.5 },
    contra: { az: 300, el: 25, color: [0.6, 0.75, 1.0], fuerza: 0.6 },
    ambiente: { cielo: [0.3, 0.3, 0.36], suelo: [0.2, 0.15, 0.11] },
    cielo: { arriba: '#4a6d9c', medio: '#c79f7a', horizonte: '#f2c48c', disco: '#fff0d0', tamDisco: 2.2, halo: 0.8, estrellas: 0, nubosidad: 0.3 },
    niebla: { color: '#e0b88a', cerca: 18, lejos: 220 },
    entorno: { tipo: 'cielo', fuerza: 0.75 }, vacio: false,
    grado: { exposicion: 1.06, saturacion: 1.14, contraste: 1.1, vineta: 0.22, resplandor: 0.55 },
  },
});
// las de dibujos no llevan luz de entorno (su material no la usa), ni contraluz ni nubes en el cielo
for (const l of Object.values(LUCES)) {
  if (!l.entorno) l.entorno = { tipo: 'cielo', fuerza: 0 }; if (l.vacio === undefined) l.vacio = false;
  if (!l.contra) l.contra = SIN_CONTRA; if (l.cielo.nubosidad === undefined) l.cielo.nubosidad = 0;
}
/** Las luces del modo realista. */
export const LUCES_REALISTAS = ['campo', 'mar', 'dorado', 'diorama', 'estudio', 'nublado', 'ruinas'];
/** Nombres de los preajustes. */
export const NOMBRES_LUZ = Object.keys(LUCES);

function funde(base, extra) {
  const r = {};
  for (const k of Object.keys(base)) {
    const b = base[k], e = extra ? extra[k] : undefined;
    if (b && typeof b === 'object' && !Array.isArray(b)) r[k] = funde(b, e && typeof e === 'object' ? e : null);
    else r[k] = e === undefined ? b : e;
  }
  return r;
}

/** Retoques de un preajuste cuando el cielo lleva cúmulos (detalle alto): el nublado de siempre se quemaba en blanco. */
const CON_CUMULOS = {
  nublado: {
    sol: { fuerza: 1.55, color: [1.0, 0.95, 0.88] }, nubes: { luz: '#dbe3ec', sombra: '#7389a8' },
    cielo: { arriba: '#4a6f9d', medio: '#7d9fc4', horizonte: '#b4c9dd', disco: '#b9c6d3', halo: 0, nubosidad: 0.62 },
    niebla: { color: '#93acc7' }, grado: { exposicion: 1.05, saturacion: 1.18, contraste: 1.12, resplandor: 0.25 },
  },
};
const base_ = (n) => (DETALLE.activo && CON_CUMULOS[n] ? funde(LUCES[n], CON_CUMULOS[n]) : LUCES[n]);

/** Resuelve una luz dada por nombre, o `{ base: 'dia', ...retoques }`, a un preajuste completo. */
export function resolverLuz(luz) {
  if (!luz) return funde(LUCES.dia);
  if (typeof luz === 'string') {
    if (!LUCES[luz]) throw new Error(`luz desconocida: «${luz}». Las que hay: ${NOMBRES_LUZ.join(', ')}`);
    return funde(base_(luz));
  }
  const base = base_(luz.base || 'dia');
  if (!base) throw new Error(`luz base desconocida: «${luz.base}»`);
  return funde(base, luz);
}

function mez(a, b, k) {
  if (typeof a === 'number') return mezcla(a, b, k);
  if (typeof a === 'string') return a[0] === '#' && typeof b === 'string' && b[0] === '#' ? mezclaColor(a, b, k) : (k < 0.5 ? a : b);
  if (typeof a === 'boolean') return k < 0.5 ? a : b;
  if (Array.isArray(a)) return mezcla3(a, b, k);
  const r = {}; for (const c of Object.keys(a)) r[c] = mez(a[c], b[c], k); return r;
}
/** Interpola dos preajustes completos (k = 0 → a, 1 → b). */
export function mezclarLuz(a, b, k) { return k <= 0 ? a : k >= 1 ? b : mez(a, b, k); }
