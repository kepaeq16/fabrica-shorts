// Animación con peso. Curvas y pequeñas físicas, todas función pura del tiempo, para que las cosas no se deslicen: cogen
// impulso, chocan, se pasan, rebotan, tiemblan y arrastran lo que cuelga. Se usan en `alFotograma`, o solas con `acciones`
// (motor/API.md § 17). `t0` es siempre EL MOMENTO DEL GOLPE (la palabra), no cuando empieza a moverse.
import * as THREE from './tres.js';
import { limita, escalon, rad, ruido1 } from './util.js';

const TAU = Math.PI * 2;

/** 0 → 1 que llega de golpe a 1 en `t0`: primero coge impulso hacia atrás (`coge`), acelera, choca y rebota (`rebota`). */
export function golpe(t, t0, { dur = 0.36, coge = 0.14, rebota = 0.07 } = {}) {
  const s = (t - (t0 - dur)) / dur;
  if (s <= 0) return 0;
  if (s < 0.4) return -coge * Math.sin((s / 0.4) * Math.PI / 2);
  if (s < 1) { const k = (s - 0.4) / 0.6; return -coge * (1 - k) + Math.pow(k, 2.4); }
  const x = t - t0; return 1 - rebota * Math.abs(Math.sin(x * 22)) * Math.exp(-x * 11);
}

/** 0 → 1 de muelle: sale en `t0`, se pasa y se asienta. `frec` oscilaciones por segundo, `amort` lo que tarda en morir. */
export function muelle(t, t0, { frec = 2.6, amort = 6 } = {}) {
  const x = t - t0; if (x <= 0) return 0;
  return 1 - Math.exp(-amort * x) * (Math.cos(TAU * frec * x) + (amort / (TAU * frec)) * Math.sin(TAU * frec * x));
}

/** 0 → 1 con peso: arranca despacio, frena tarde y se pasa un pelo. Lo que empuja una persona o una máquina pesada. Llega en `t0`. */
export function pesado(t, t0, { dur = 0.8, pasa = 0.04 } = {}) {
  const s = (t - (t0 - dur)) / dur; if (s <= 0) return 0;
  if (s < 1) return s * s * s * (s * (s * 6 - 15) + 10) * (1 + pasa * s);
  const x = t - t0; return 1 + pasa * Math.exp(-6 * x) * Math.cos(9 * x);
}

/** Altura de algo que cae desde `alto` m y toca el suelo en `t0`, con botes (`bote` 0..0,6). */
export function cae(t, t0, { alto = 1, bote = 0.28, g = 9.8 } = {}) {
  const tf = Math.sqrt((2 * alto) / g);
  if (t <= t0 - tf) return alto;
  if (t < t0) { const x = t - (t0 - tf); return alto - (g / 2) * x * x; }
  let x = t - t0, v = g * tf * bote;
  for (let i = 0; i < 5 && v > 0.12; i++) { const T = (2 * v) / g; if (x < T) return v * x - (g / 2) * x * x; x -= T; v *= bote; }
  return 0;
}

/** Temblor suave (−1..1 por `amp`): un motor en marcha, una mano que hace fuerza. */
export function tiembla(t, { amp = 1, hz = 14, semilla = 0 } = {}) {
  const f = ruido1(semilla, 3) * 9;
  return amp * (0.6 * Math.sin(TAU * hz * t + f) + 0.3 * Math.sin(TAU * hz * 1.73 * t + f * 2.1) + 0.1 * Math.sin(TAU * hz * 0.41 * t + f * 3.7));
}

/** Lo que cuelga o va detrás de algo que se mueve: cuánto se queda atrás. `fn(t)` es la posición de lo que tira. */
export function arrastra(fn, t, { retraso = 0.12, k = 1, vaiven = 0.35 } = {}) {
  return k * ((fn(t - retraso) - fn(t)) + vaiven * (fn(t - retraso * 1.5) - fn(t - retraso * 3)));
}

/** El mismo movimiento, más tarde (una fila de piezas que se mueven en ola: `retrasa(fn, i * 0.05)`). */
export const retrasa = (fn, s) => (t) => fn(t - s);

/** Aplasta (k > 0) o estira (k < 0) una pieza conservando su volumen, desde su base. */
export function aplasta(g, k) { g.scale.y *= 1 - k; const q = 1 / Math.sqrt(Math.max(0.2, 1 - k)); g.scale.x *= q; g.scale.z *= q; return g; }

/**
 * Un motor de verdad: `gira` (cuándo empieza el arranque), `tose` ([t, …] amagos), `coge` (cuándo prende), `para`.
 * Devuelve { rpm, angulo (rad), tiembla (0..1), prende (0..1) }. El arranque va a tirones, al prender se sube de vueltas y luego
 * cae al ralentí. `duro: true` (aceite helado): casi no puede dar la vuelta.
 */
export function motorEn(t, { gira = 0, tose = [], coge = Infinity, para = Infinity, ralenti = 750, pico = 1900, duro = false } = {}) {
  const rpmEn = (x) => {
    if (x < gira) return 0;
    let r;
    if (x < coge) {
      const p = 0.5 + 0.5 * Math.sin((x - gira) * TAU * (duro ? 1.1 : 3.2) - 1.2);     // cada compresión lo frena
      r = (duro ? 26 : 150) * (duro ? Math.pow(p, 2.5) : 0.55 + 0.6 * p) * escalon(gira, gira + 0.25, x);
      for (const c of tose) if (x > c && x < c + 0.35) r += 420 * Math.sin(((x - c) / 0.35) * Math.PI);
    } else { const d = x - coge; r = ralenti + (pico - ralenti) * escalon(0, 0.18, d) * Math.exp(-Math.max(0, d - 0.18) * 2.2) + 40 * Math.sin(d * 11); }
    return x > para ? r * Math.exp(-(x - para) * 3) : r;
  };
  let a = 0; const paso = 1 / 120;
  for (let x = gira; x < t; x += paso) a += (rpmEn(x) / 60) * TAU * Math.min(paso, t - x);
  const rpm = rpmEn(t), prende = t < coge ? 0 : escalon(coge, coge + 0.1, t);
  return { rpm, angulo: a, prende, tiembla: limita(t < coge ? (duro ? 0.35 * (rpm / 26) : 0.5 * (rpm / 180)) : 0.35 + 0.65 * Math.exp(-(t - coge) * 2.5)) };
}

// ---------------------------------------------------------------------------------------------------------------------
// Acciones declaradas en el plano: un movimiento, lo que deja y cómo suena, atados a la misma palabra
// ---------------------------------------------------------------------------------------------------------------------
const CON = { golpe, muelle, pesado, suave: (t, t0, { dur = 0.6 } = {}) => escalon(t0 - dur, t0, t) };
export const MODOS_ACCION = [...Object.keys(CON), 'cae', 'tiembla'];
const V3 = (x) => (x ? (Array.isArray(x) ? x : [x, x, x]) : [0, 0, 0]);
const _q = new THREE.Quaternion(), _e = new THREE.Euler(), _v = new THREE.Vector3();

/** Prepara las acciones de un plano: tiempos resueltos; añade sus sacudidas y sus partículas a las del plano. */
export function prepararAcciones(p, T, i) {
  const particulas = [], sacudidas = [];
  const lista = (p.acciones || []).map((a) => {
    const con = a.con || 'golpe';
    if (!MODOS_ACCION.includes(con)) throw new Error(`plano ${i}: acción con «${con}» (las que hay: ${MODOS_ACCION.join(', ')})`);
    if (!a.pieza) throw new Error(`plano ${i}: a una acción le falta «pieza»`);
    const t = T(a.t), d = a.deja || {};
    if (d.sacude) sacudidas.push({ t, fuerza: d.sacude === true ? 0.6 : d.sacude });
    for (const tipo of ['polvo', 'chispas', 'humo', 'fogonazo', 'explosion', 'salpicadura']) if (d[tipo]) particulas.push({ tipo, t, en: d.en || a.pieza, ...(typeof d[tipo] === 'object' ? d[tipo] : {}) });
    if (d.nieve) particulas.push({ tipo: 'polvo', color: '#f4f8ff', escala: 0.35, n: 18, t, en: d.en || a.pieza, ...(typeof d.nieve === 'object' ? d.nieve : {}) });
    return { ...a, con, t, hasta: a.hasta !== undefined ? T(a.hasta) : Infinity, vuelve: a.vuelve !== undefined ? T(a.vuelve) : null };
  });
  return { lista, particulas, sacudidas };
}

/** Mueve las piezas de las acciones en el instante t (sobre su reposo). `objeto(nombre)` da la pieza o la parte. */
export function aplicarAcciones(lista, t, objeto) {
  for (const a of lista) {
    const g = objeto(a.pieza); if (!g) continue;
    if (a.con === 'tiembla') {
      if (t < a.t || t > a.hasta) continue;
      const k = escalon(a.t, a.t + 0.15, t) * (a.hasta < Infinity ? 1 - escalon(a.hasta - 0.2, a.hasta, t) : 1), m = a.amp ?? 0.004, o = { hz: a.hz ?? 14 };
      g.position.y += tiembla(t, { ...o, amp: m * k, semilla: 1 }); g.position.x += tiembla(t, { ...o, amp: m * 0.6 * k, semilla: 2 }); g.rotation.z += tiembla(t, { ...o, amp: m * 0.5 * k, semilla: 3 });
      continue;
    }
    const de = a.de || {}, hasta = a.a || {};
    let k;
    if (a.con === 'cae') { const alto = a.alto ?? 1; g.position.y += cae(t, a.t, { alto, bote: a.bote ?? 0.28 }); if (de.gira) { const w = limita(cae(t, a.t, { alto, bote: 0 }) / alto), r = V3(de.gira); g.quaternion.multiply(_q.setFromEuler(_e.set(rad(r[0] * w), rad(r[1] * w), rad(r[2] * w)))); } if (a.aplasta !== false) { const x = t - a.t; if (x > 0 && x < 0.25) aplasta(g, 0.1 * Math.sin((x / 0.25) * Math.PI)); } continue; }
    k = CON[a.con](t, a.t, a);
    if (a.vuelve !== null) k *= 1 - CON.suave(t, a.vuelve + (a.durVuelve ?? 0.4), { dur: a.durVuelve ?? 0.4 });
    const m0 = V3(de.mueve), m1 = V3(hasta.mueve), g0 = V3(de.gira), g1 = V3(hasta.gira), s0 = de.escala ?? 1, s1 = hasta.escala ?? 1, L = (x, y) => x + (y - x) * k;
    g.position.add(_v.set(L(m0[0], m1[0]), L(m0[1], m1[1]), L(m0[2], m1[2])));
    if (de.gira || hasta.gira) g.quaternion.multiply(_q.setFromEuler(_e.set(rad(L(g0[0], g1[0])), rad(L(g0[1], g1[1])), rad(L(g0[2], g1[2])))));
    if (s0 !== 1 || s1 !== 1) g.scale.multiplyScalar(Math.max(0.001, L(s0, s1)));
  }
}
