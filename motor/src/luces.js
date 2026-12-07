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
// Además de lo de arriba llevan `entorno`: la luz que llega de todas partes y se refleja en el metal (tipo 'estudio' o
// 'cielo', y su fuerza). Cielo y niebla del mismo color oscuro = el fondo negro de estudio o de diorama.
const OSCURO = (c) => ({ arriba: c, medio: c, horizonte: c, disco: c, tamDisco: 0, halo: 0, estrellas: 0 });
const BASE_REAL = { nubes: { luz: '#ffffff', sombra: '#9aa0aa' }, tarjeta: { dir: 0.5, amb: 1.4 }, puntuales: 0.4, letrero: '#ffffff', fondo: { tinte: '#ffffff', bruma: 0.4 } };
Object.assign(LUCES, {
  /** Estudio negro: luz principal de arriba a un lado, contraluz del entorno, suelo gris oscuro. Pesos, escalas, piezas. */
  estudio: {
    ...BASE_REAL,
    sol: { az: 38, el: 52, color: [1.0, 0.97, 0.92], fuerza: 1.7 },
    ambiente: { cielo: [0.05, 0.05, 0.06], suelo: [0.03, 0.03, 0.03] },
    cielo: OSCURO('#0b0c0e'),
    niebla: { color: '#0b0c0e', cerca: 22, lejos: 75 },
    entorno: { tipo: 'estudio', fuerza: 1.0 }, vacio: true,
    grado: { exposicion: 1.0, saturacion: 0.92, contraste: 1.08, vineta: 0.34, resplandor: 0.35 },
  },
  /** Diorama: un trozo de campo de batalla que flota en la oscuridad, luz de día nublado (se ve todo, sombras suaves). */
  diorama: {
    ...BASE_REAL,
    sol: { az: 42, el: 58, color: [1.0, 0.98, 0.95], fuerza: 1.0 },
    ambiente: { cielo: [0.2, 0.21, 0.23], suelo: [0.12, 0.11, 0.1] },
    cielo: OSCURO('#101113'),
    niebla: { color: '#101113', cerca: 16, lejos: 52 },
    entorno: { tipo: 'cielo', fuerza: 0.85 }, vacio: true,
    grado: { exposicion: 1.05, saturacion: 0.84, contraste: 1.06, vineta: 0.3, resplandor: 0.3 },
  },
  /** Campo de día con sol y bruma: sombras duras, cielo pálido. */
  campo: {
    ...BASE_REAL,
    sol: { az: 55, el: 36, color: [1.0, 0.93, 0.82], fuerza: 2.3 },
    ambiente: { cielo: [0.24, 0.27, 0.34], suelo: [0.17, 0.15, 0.13] },
    cielo: { arriba: '#6c8db3', medio: '#a7bbd0', horizonte: '#d8dbd6', disco: '#fff6e0', tamDisco: 1.4, halo: 0.35, estrellas: 0 },
    niebla: { color: '#cdd2d1', cerca: 30, lejos: 330 },
    entorno: { tipo: 'cielo', fuerza: 0.65 }, vacio: false,
    grado: { exposicion: 1.0, saturacion: 0.88, contraste: 1.07, vineta: 0.2, resplandor: 0.3 },
  },
  /** Nublado gris: luz plana, todo legible. */
  nublado: {
    ...BASE_REAL,
    sol: { az: 30, el: 70, color: [0.95, 0.97, 1.0], fuerza: 0.75 },
    ambiente: { cielo: [0.32, 0.34, 0.37], suelo: [0.18, 0.17, 0.16] },
    cielo: { arriba: '#7f868f', medio: '#9da3aa', horizonte: '#b6babd', disco: '#b6babd', tamDisco: 0, halo: 0, estrellas: 0 },
    niebla: { color: '#aeb2b5', cerca: 22, lejos: 230 },
    entorno: { tipo: 'cielo', fuerza: 1.0 }, vacio: false,
    grado: { exposicion: 1.0, saturacion: 0.8, contraste: 1.05, vineta: 0.22, resplandor: 0.25 },
  },
  /** Ciudad en ruinas: sol bajo y cálido entre humo, bruma parda. */
  ruinas: {
    ...BASE_REAL,
    sol: { az: 125, el: 28, color: [1.0, 0.86, 0.68], fuerza: 2.0 },
    ambiente: { cielo: [0.22, 0.22, 0.25], suelo: [0.16, 0.13, 0.11] },
    cielo: { arriba: '#7a7e85', medio: '#a39d93', horizonte: '#c8b9a2', disco: '#ffe9c4', tamDisco: 2.2, halo: 0.6, estrellas: 0 },
    niebla: { color: '#b8aa96', cerca: 14, lejos: 190 },
    entorno: { tipo: 'cielo', fuerza: 0.6 }, vacio: false,
    grado: { exposicion: 1.0, saturacion: 0.82, contraste: 1.08, vineta: 0.26, resplandor: 0.35 },
  },
});
// las de dibujos no llevan luz de entorno (su material no la usa)
for (const l of Object.values(LUCES)) { if (!l.entorno) l.entorno = { tipo: 'cielo', fuerza: 0 }; if (l.vacio === undefined) l.vacio = false; }
/** Las luces del modo realista. */
export const LUCES_REALISTAS = ['estudio', 'diorama', 'campo', 'nublado', 'ruinas'];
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

/** Resuelve una luz dada por nombre, o `{ base: 'dia', ...retoques }`, a un preajuste completo. */
export function resolverLuz(luz) {
  if (!luz) return funde(LUCES.dia);
  if (typeof luz === 'string') {
    if (!LUCES[luz]) throw new Error(`luz desconocida: «${luz}». Las que hay: ${NOMBRES_LUZ.join(', ')}`);
    return funde(LUCES[luz]);
  }
  const base = LUCES[luz.base || 'dia'];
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
