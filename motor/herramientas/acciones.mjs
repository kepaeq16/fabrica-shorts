#!/usr/bin/env node
// Lo que pasa en la escena y cuándo, para ponerle sonido: lee los actos, resuelve sus tiempos con palabras.json y deja
// `acciones.json` en la escena: [{ t, plano, que, suena?, palabra, dice }], por orden.
//   node motor/herramientas/acciones.mjs videos/<nombre>/escena
import { readFileSync, writeFileSync, readdirSync, existsSync } from 'node:fs';
import { join, resolve } from 'node:path';
import { pathToFileURL } from 'node:url';

const escena = resolve(process.argv[2] || '.');
const W = JSON.parse(readFileSync(join(escena, 'palabras.json'), 'utf8'));
const tiempo = (x, t0 = 0) => {
  if (typeof x === 'number') return x;
  const s = String(x).trim(); let m = /^p(\d+)(f)?\s*([+-]\s*\d*\.?\d+)?$/i.exec(s);
  if (m) { const w = W[+m[1]]; if (!w) throw new Error(`no hay palabra ${m[1]}`); return (m[2] ? w.fin : w.ini) + (m[3] ? parseFloat(m[3].replace(/\s/g, '')) : 0); }
  m = /^([+-]\s*\d*\.?\d+)$/.exec(s); if (m) return t0 + parseFloat(m[1].replace(/\s/g, ''));
  return parseFloat(s);
};
const cerca = (t) => { let i = 0; for (let k = 0; k < W.length; k++) if (W[k].ini <= t + 0.05) i = k; return i; };
let planos = [];
const dir = join(escena, 'actos');
for (const f of existsSync(dir) ? readdirSync(dir).filter((x) => /^acto.*\.js$/.test(x)).sort() : []) {
  const m = await import(pathToFileURL(join(dir, f)).href);
  if (Array.isArray(m.default)) planos.push(...m.default);
}
if (!planos.length) { console.error('no encuentro actos/acto*.js con sus planos'); process.exit(1); }
planos = planos.map((p) => ({ p, de: tiempo(p.de ?? 0) })).sort((a, b) => a.de - b.de);
const sale = [];
planos.forEach(({ p, de }, i) => {
  const pon = (t, que, suena) => sale.push({ t: +t.toFixed(3), plano: i + 1, que, ...(suena ? { suena } : {}) });
  if (i) pon(de, `cambio de plano (${(p.transicion && (p.transicion.tipo || p.transicion)) || 'corte'}) a ${p.plato}`);
  const T = (x) => tiempo(x, de);
  for (const a of p.acciones || []) pon(T(a.t), `${a.pieza}: ${a.con || 'golpe'}${a.deja ? ' (deja ' + Object.keys(a.deja).filter((k) => k !== 'en').join(', ') + ')' : ''}${a.hasta !== undefined ? ' hasta ' + T(a.hasta).toFixed(2) : ''}`, a.suena);
  for (const s of p.sacudidas || []) pon(T(typeof s === 'object' ? s.t : s), 'golpe que sacude la cámara', s.suena);
  for (const e of p.particulas || []) pon(T(e.t ?? e.desde ?? de), `${e.tipo}${e.hasta !== undefined ? ' hasta ' + T(e.hasta).toFixed(2) : ''}`, e.suena);
  for (const c of (Array.isArray(p.camara) ? p.camara : []).slice(1)) pon(T(c.t ?? de), `la cámara se mueve (${c.mov || 'rafaga'})`);
  for (const h of p.hud || []) pon(T(h.desde ?? h.t ?? de), `aparece ${h.tipo}${h.texto || h.titulo ? ' «' + (h.texto || h.titulo) + '»' : ''}`, h.suena);
  for (const s of p.sonidos || []) pon(T(s.t), s.que || 'sonido', s.suena);        // lo que se mueve en alFotograma y no se ve desde aquí
});
sale.sort((a, b) => a.t - b.t);
for (const x of sale) { x.palabra = cerca(x.t); x.dice = W[x.palabra] ? W[x.palabra].texto : ''; }
writeFileSync(join(escena, 'acciones.json'), JSON.stringify(sale, null, 1) + '\n');
for (const x of sale) console.log(`${x.t.toFixed(2).padStart(6)} s  plano ${String(x.plano).padStart(2)}  p${x.palabra} «${x.dice}»  ${x.que}${x.suena ? '  → ' + x.suena : ''}`);
let hueco = 0, desde = 0, prev = 0; for (const x of sale) { if (x.t - prev > hueco) { hueco = x.t - prev; desde = prev; } prev = x.t; }
console.log(`${sale.length} cosas; el rato más largo sin que pase nada: ${hueco.toFixed(2)} s (desde ${desde.toFixed(2)})`);
process.exit(0);
