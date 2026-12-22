// Infografía técnica encima de la imagen (un lienzo 2D entre el 3D y los subtítulos): etiquetas con línea guía, cotas,
// anillos, arcos de ángulo, conos de visión, líneas de tiro, flechas, la ficha técnica, avisos, la vista por la mira y
// la gráfica de barras que presenta un soldadito (comparar pesos, calibres, blindajes).
// Los puntos son del mundo 3D y se proyectan con la cámara del fotograma: la infografía va pegada a la máquina.
// Todo es función del tiempo: cada elemento entra (se dibuja) y sale solo, entre `desde` y `hasta`.
import * as THREE from './tres.js';
import { limita, escalon, rad, unidadPx } from './util.js';
import { DETALLE } from './detalle.js';

export const LETRA_HUD = "'Barlow Condensed', 'Arial Narrow', sans-serif";
const COLORES = { blanco: '#ffffff', amarillo: '#ffd23f', rojo: '#ff3b30', cian: '#3fd8ff', verde: '#5cf28a', naranja: '#ff8a1f' };
/** Los instrumentos: se colocan antes que las etiquetas, que se apartan de ellos. */
const FIJOS = ['vivo', 'opciones', 'pasos', 'termometro', 'medidor', 'barra', 'contador'];
export const TIPOS_HUD = ['etiqueta', 'cota', 'anillo', 'arco', 'cono', 'linea', 'flecha', 'ficha', 'aviso', 'dato', 'mira', 'grafica', 'pregunta', 'termometro', 'medidor', 'contador', 'pasos', 'barra', 'vivo', 'opciones'];
const colorDe = (c, porDefecto) => COLORES[c] || c || porDefecto;

export class Hud {
  constructor(lienzo, ancho, alto) {
    this.c = lienzo; this.g = lienzo.getContext('2d'); this.w = ancho; this.h = alto;
    this.u = unidadPx(ancho, alto);   // unidad: px a 1920 de alto
    this.apaisado = ancho > alto; this.m = this.apaisado ? alto * 0.95 : ancho;   // `m`: el ancho que manda en lo que va de lado a lado
    this._v = new THREE.Vector3();
    this.vacio = true;
  }

  limpiar() { if (!this.vacio) { this.g.clearRect(0, 0, this.w, this.h); this.vacio = true; } }

  /** Pantalla de un punto del mundo: [x, y, delante]. */
  _p(v, cam) {
    const q = this._v.copy(v).project(cam);
    return [(q.x * 0.5 + 0.5) * this.w, (1 - (q.y * 0.5 + 0.5)) * this.h, q.z < 1 && q.z > -1];
  }
  _texto(txt, x, y, { tam = 40, color = '#ffffff', alinea = 'left', base = 'alphabetic', fondo = null, peso = 600 } = {}) {
    const g = this.g; tam *= this.u;
    g.font = `${peso} ${tam}px ${LETRA_HUD}`; g.textAlign = alinea; g.textBaseline = base;
    // nunca se sale del cuadro: se empuja hacia dentro (margen del 4 %), en el espacio de la pantalla
    const an = g.measureText(txt).width, mg = this.w * 0.04, T = g.getTransform(), kx = T.a || 1;
    const sx = T.a * x + T.e, izq = alinea === 'center' ? sx - (an * kx) / 2 : alinea === 'right' ? sx - an * kx : sx;
    if (izq < mg) x += (mg - izq) / kx; else if (izq + an * kx > this.w - mg) x -= (izq + an * kx - (this.w - mg)) / kx;
    if (fondo) {
      const pad = tam * 0.22;
      const x0 = alinea === 'center' ? x - an / 2 : alinea === 'right' ? x - an : x;
      const y0 = base === 'middle' ? y - tam * 0.6 : base === 'top' ? y - tam * 0.1 : y - tam * 0.95;
      g.fillStyle = fondo; g.fillRect(x0 - pad, y0 - pad * 0.4, an + pad * 2, tam * 1.2 + pad * 0.8);
    }
    g.shadowColor = 'rgba(0,0,0,0.75)'; g.shadowBlur = 6 * this.u; g.shadowOffsetY = 2 * this.u;
    g.fillStyle = color; g.fillText(txt, x, y);
    g.shadowColor = 'transparent'; g.shadowBlur = 0; g.shadowOffsetY = 0;
  }
  _trazo(color, ancho, alfa = 1, brillo = 0) {
    const g = this.g; g.strokeStyle = color; g.fillStyle = color; g.lineWidth = ancho * this.u; g.globalAlpha = alfa; g.lineCap = 'round'; g.lineJoin = 'round';
    if (brillo) { g.shadowColor = color; g.shadowBlur = brillo * this.u; } else { g.shadowColor = 'rgba(0,0,0,0.6)'; g.shadowBlur = 4 * this.u; }
  }
  _fin() { const g = this.g; g.globalAlpha = 1; g.shadowBlur = 0; g.shadowColor = 'transparent'; g.setLineDash([]); }

  /** Línea de a a b dibujada hasta la fracción k. */
  _linea(a, b, k) { const g = this.g; g.beginPath(); g.moveTo(a[0], a[1]); g.lineTo(a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k); g.stroke(); }

  /**
   * Pinta los elementos del plano. `lista`: elementos ya preparados ({ tipo, t0, t1, ... }), `punto(spec)` → Vector3.
   */
  pintar(lista, t, cam, punto) {
    const g = this.g;
    g.clearRect(0, 0, this.w, this.h); this.vacio = true;
    if (!lista || !lista.length) return;
    this._ocupado = [];                                // las cajas de las etiquetas ya puestas en este fotograma
    // por orden de aparición: la que sale antes se queda en su sitio y la que llega después se aparta (no salta)
    for (const e of lista.slice().sort((p, q) => FIJOS.includes(q.tipo) - FIJOS.includes(p.tipo) || p.t0 - q.t0)) {
      if (t < e.t0 || t > e.t1) continue;
      const s = t - e.t0;
      const entra = e.viene ? 1 : limita(s / (e.entra ?? 0.35)), sale = e.sigue ? 1 : 1 - escalon(e.t1 - 0.22, e.t1, t);
      const a = sale;                                  // opacidad
      const k = 1 - Math.pow(1 - entra, 3);            // trazo (se dibuja)
      if (a <= 0) continue;
      this.vacio = false;
      try { this[e.tipo](e, { s, k, a, cam, punto, dur: e.t1 - e.t0 }); } catch (err) { console.warn('[motor] hud ' + e.tipo + ': ' + (err && err.message)); }
      this._fin();
    }
  }

  // ---- elementos ----
  etiqueta(e, { k, a, cam, punto }) {
    const [x, y, ok] = this._p(punto(e.en), cam); if (!ok) return;
    const c = colorDe(e.color, '#ffffff'), u = this.u;
    const lado = e.lado || (x < this.w / 2 ? 'der' : 'izq');
    let dx = (lado === 'izq' ? -1 : 1) * (e.largo ?? 0.16) * this.m;
    let dy = (e.alto ?? -0.06) * this.h;
    // que no se pise con otra: si su texto cae encima de una etiqueta ya puesta, sube o baja hasta un hueco
    const tam = (e.tam ?? 46) * u, anT = String(e.texto).length * tam * 0.52 + 24 * u, alT = tam * (e.sub ? 2.1 : 1.35);
    const caja = (d) => { const x1 = lado === 'izq' ? x + dx - anT : x + dx * 0.45; return [x1, y + d - alT * 0.85, x1 + anT, y + d + alT * 0.55]; };
    const choca = (b) => (b[1] < 30 * u && y > 30 * u && this._ocupado.length > 0) || this._ocupado.some((o) => b[0] < o[2] && b[2] > o[0] && b[1] < o[3] && b[3] > o[1]);
    const d0 = dy;
    const dx0 = dx, prueba = (n) => { for (let i = 0; i < 10 && choca(caja(dy)); i++) dy = d0 + (i % 2 ? 1 : -1) * alT * 1.05 * Math.ceil((i + 1) / 2); return !choca(caja(dy)) && n; };
    // si arriba y abajo no hay hueco (un instrumento es alto), se busca más lejos; y si tampoco, donde estaba
    if (!prueba(1)) { let ok = false; for (const m of [2, 3, 4]) { dx = dx0 * m; dy = d0; if (Math.abs(x + dx - this.w / 2) < this.w * 0.55 && prueba(m)) { ok = true; break; } } if (!ok) { dx = dx0; dy = d0; } }
    this._ocupado.push(caja(dy));
    const codo = [x + dx * 0.45, y + dy], fin = [x + dx, y + dy];
    this._trazo(c, 3, a);
    g_punto(this.g, x, y, 7 * u * Math.min(1, k * 3));
    this.g.strokeStyle = c; this.g.lineWidth = 2.5 * u; this.g.beginPath(); this.g.arc(x, y, 14 * u * Math.min(1, k * 2), 0, 7); this.g.stroke();
    const k1 = limita(k * 2), k2 = limita(k * 2 - 1);
    this._linea([x, y], codo, k1);
    if (k2 > 0) this._linea(codo, fin, k2);
    if (k2 > 0.6) {
      this.g.globalAlpha = a * escalon(0.6, 1, k2);
      this._texto(e.texto.toUpperCase(), lado === 'izq' ? fin[0] : codo[0] + 4 * u, fin[1] - 12 * u, { tam: e.tam ?? 46, color: c, alinea: lado === 'izq' ? 'right' : 'left', fondo: DETALLE.activo ? 'rgba(8,14,24,0.7)' : null });   // con el mundo lleno, sin fondo no se lee
      if (e.sub) this._texto(String(e.sub).toUpperCase(), lado === 'izq' ? fin[0] : codo[0] + 4 * u, fin[1] + 34 * u, { tam: (e.tam ?? 46) * 0.62, color: 'rgba(255,255,255,0.85)', alinea: lado === 'izq' ? 'right' : 'left' });
    }
  }

  cota(e, { k, a, cam, punto }) {
    const A = this._p(punto(e.de), cam), B = this._p(punto(e.a), cam); if (!A[2] || !B[2]) return;
    const c = colorDe(e.color, COLORES.amarillo), u = this.u;
    let nx = -(B[1] - A[1]), ny = B[0] - A[0]; const L = Math.hypot(nx, ny) || 1; nx /= L; ny /= L;
    const sep = (e.separa ?? 0) * u, A2 = [A[0] + nx * sep, A[1] + ny * sep], B2 = [B[0] + nx * sep, B[1] + ny * sep];
    this._trazo(c, 3.5, a);
    const m = [(A2[0] + B2[0]) / 2, (A2[1] + B2[1]) / 2];
    this._linea(m, A2, k); this._linea(m, B2, k);           // se abre desde el centro
    const tick = 16 * u * k;
    for (const P of [A2, B2]) { const P2 = [m[0] + (P[0] - m[0]) * k, m[1] + (P[1] - m[1]) * k]; this.g.beginPath(); this.g.moveTo(P2[0] - nx * tick, P2[1] - ny * tick); this.g.lineTo(P2[0] + nx * tick, P2[1] + ny * tick); this.g.stroke(); }
    if (k > 0.7 && e.texto) {
      this.g.globalAlpha = a * escalon(0.7, 1, k);
      const off = 34 * u * (e.textoAbajo ? -1 : 1);
      this._texto(String(e.texto).toUpperCase(), m[0] - nx * off, m[1] - ny * off, { tam: e.tam ?? 50, color: c, alinea: 'center', base: 'middle', fondo: 'rgba(0,0,0,0.55)' });
    }
  }

  anillo(e, { s, k, a, cam, punto }) {
    const P = punto(e.en), [x, y, ok] = this._p(P, cam); if (!ok) return;
    const c = colorDe(e.color, COLORES.blanco);
    // radio en metros → px a esa distancia
    const d = cam.position.distanceTo(P), px = (e.radio ?? 0.5) / (d * Math.tan(rad(cam.fov) / 2)) * this.h / 2;
    this._trazo(c, e.grosor ?? 4, a, 10);
    if (e.discontinuo !== false) { this.g.setLineDash([10 * this.u, 9 * this.u]); this.g.lineDashOffset = -s * 40 * this.u; }
    this.g.beginPath(); this.g.arc(x, y, px * (1.4 - 0.4 * k), -Math.PI / 2, -Math.PI / 2 + Math.PI * 2 * k); this.g.stroke();
    if (e.texto && k > 0.8) { this.g.setLineDash([]); this._texto(String(e.texto).toUpperCase(), x, y - px - 22 * this.u, { tam: e.tam ?? 44, color: c, alinea: 'center' }); }
  }

  arco(e, { k, a, cam, punto }) {
    const C = punto(e.en), c = colorDe(e.color, COLORES.amarillo), r = e.radio ?? 2;
    const a0 = rad(e.de ?? 0), a1 = rad(e.a ?? 30), pts = [];
    for (let i = 0; i <= 40; i++) { const an = a0 + (a1 - a0) * (i / 40) * k; pts.push(this._p(new THREE.Vector3(C.x + Math.cos(an) * r, C.y, C.z - Math.sin(an) * r), cam)); }
    const O = this._p(C, cam);
    this._trazo(c, 3.5, a);
    const rayo = (an) => this._p(new THREE.Vector3(C.x + Math.cos(an) * r * 1.25, C.y, C.z - Math.sin(an) * r * 1.25), cam);
    for (const R of [rayo(a0), rayo(a0 + (a1 - a0) * k)]) { this.g.beginPath(); this.g.moveTo(O[0], O[1]); this.g.lineTo(R[0], R[1]); this.g.stroke(); }
    this.g.beginPath(); pts.forEach((p, i) => (i ? this.g.lineTo(p[0], p[1]) : this.g.moveTo(p[0], p[1]))); this.g.stroke();
    if (e.texto && k > 0.7) { const M = this._p(new THREE.Vector3(C.x + Math.cos((a0 + a1) / 2) * r * 1.45, C.y, C.z - Math.sin((a0 + a1) / 2) * r * 1.45), cam); this._texto(String(e.texto), M[0], M[1], { tam: e.tam ?? 56, color: c, alinea: 'center', base: 'middle', fondo: 'rgba(0,0,0,0.5)' }); }
  }

  cono(e, { s, k, a, cam, punto }) {
    const O = punto(e.en), c = colorDe(e.color, COLORES.rojo);
    const dir = rad(e.dir ?? 0), ap = rad((e.apertura ?? 30) / 2), L = (e.largo ?? 20) * k;
    const P = (an, l) => this._p(new THREE.Vector3(O.x + Math.cos(an) * l, O.y + (e.altura ?? 0.05), O.z - Math.sin(an) * l), cam);
    const o = this._p(new THREE.Vector3(O.x, O.y + (e.altura ?? 0.05), O.z), cam), pts = [o];
    for (let i = 0; i <= 16; i++) pts.push(P(dir - ap + (2 * ap * i) / 16, L));
    const g = this.g;
    g.beginPath(); pts.forEach((p, i) => (i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1]))); g.closePath();
    g.globalAlpha = a * 0.28; g.fillStyle = c; g.fill();
    // rayas que avanzan (zona de peligro)
    g.save(); g.clip(); g.globalAlpha = a * 0.22; g.strokeStyle = c; g.lineWidth = 14 * this.u;
    const off = (s * 60 * this.u) % (48 * this.u);
    for (let x = -this.h; x < this.w + this.h; x += 48 * this.u) { g.beginPath(); g.moveTo(x + off, 0); g.lineTo(x + off + this.h, this.h); g.stroke(); }
    g.restore();
    this._trazo(c, 3, a);
    g.beginPath(); g.moveTo(o[0], o[1]); g.lineTo(pts[1][0], pts[1][1]); g.moveTo(o[0], o[1]); g.lineTo(pts[pts.length - 1][0], pts[pts.length - 1][1]); g.stroke();
    if (e.texto && k > 0.8) { const M = P(dir, L * 0.6); this._texto(String(e.texto).toUpperCase(), M[0], M[1], { tam: e.tam ?? 44, color: '#ffffff', alinea: 'center', base: 'middle', fondo: 'rgba(0,0,0,0.5)' }); }
  }

  linea(e, { s, k, a, cam, punto }) {
    const A = this._p(punto(e.de), cam), B = this._p(punto(e.a), cam); if (!A[2] && !B[2]) return;
    const c = colorDe(e.color, COLORES.rojo);
    this._trazo(c, e.grosor ?? 5, a, e.brillo ?? 18);
    if (e.discontinua) { this.g.setLineDash([16 * this.u, 12 * this.u]); this.g.lineDashOffset = -s * 80 * this.u; }
    this._linea(A, B, k);
    if (e.texto && k > 0.9) { this.g.setLineDash([]); this._texto(String(e.texto).toUpperCase(), (A[0] + B[0]) / 2, (A[1] + B[1]) / 2 - 24 * this.u, { tam: e.tam ?? 42, color: c, alinea: 'center' }); }
  }

  flecha(e, { k, a, cam, punto }) {
    const A = this._p(punto(e.de), cam), B = this._p(punto(e.a), cam);
    const c = colorDe(e.color, COLORES.amarillo), u = this.u;
    const F = [A[0] + (B[0] - A[0]) * k, A[1] + (B[1] - A[1]) * k];
    this._trazo(c, e.grosor ?? 7, a, 8);
    this.g.beginPath(); this.g.moveTo(A[0], A[1]); this.g.lineTo(F[0], F[1]); this.g.stroke();
    const an = Math.atan2(B[1] - A[1], B[0] - A[0]), p = 30 * u;
    this.g.beginPath(); this.g.moveTo(F[0], F[1]); this.g.lineTo(F[0] - Math.cos(an - 0.45) * p, F[1] - Math.sin(an - 0.45) * p); this.g.lineTo(F[0] - Math.cos(an + 0.45) * p, F[1] - Math.sin(an + 0.45) * p); this.g.closePath(); this.g.fill();
    if (e.texto && k > 0.8) this._texto(String(e.texto).toUpperCase(), A[0], A[1] - 26 * u, { tam: e.tam ?? 42, color: c, alinea: 'center' });
  }

  /** Ficha técnica con corchetes: `titulo` y `lineas`, arriba (por defecto) o abajo. */
  ficha(e, { k, a }) {
    const g = this.g, u = this.u, c = colorDe(e.color, '#ffffff');
    const an = this.m * 0.84, y0 = (e.y ?? (e.donde === 'abajo' ? 0.8 : 0.1)) * this.h, x0 = this.apaisado ? this.w * 0.05 : this.w * 0.08;
    const lineas = e.lineas || [], alto = (70 + lineas.length * 46) * u;
    g.globalAlpha = a * 0.55 * k; g.fillStyle = '#000000'; g.fillRect(x0, y0, an, alto);
    this._trazo(c, 3, a); const L = 34 * u * k;
    for (const [x, y, sx, sy] of [[x0, y0, 1, 1], [x0 + an, y0, -1, 1], [x0, y0 + alto, 1, -1], [x0 + an, y0 + alto, -1, -1]]) { g.beginPath(); g.moveTo(x + sx * L, y); g.lineTo(x, y); g.lineTo(x, y + sy * L); g.stroke(); }
    g.globalAlpha = a * escalon(0.3, 1, k);
    this._texto(String(e.titulo || '').toUpperCase(), x0 + 30 * u, y0 + 58 * u, { tam: e.tam ?? 58, color: colorDe(e.colorTitulo, COLORES.amarillo), peso: 600 });
    lineas.forEach((l, i) => this._texto(String(l).toUpperCase(), x0 + 30 * u, y0 + (58 + 46 * (i + 1)) * u, { tam: 38, color: 'rgba(255,255,255,0.92)' }));
  }

  /** Aviso grande («WHAT IF», «WRONG»): rojo por defecto, con caja. */
  aviso(e, { k, a }) {
    const u = this.u, c = colorDe(e.color, COLORES.rojo), y = (e.y ?? 0.16) * this.h;
    const esc = 1 + 0.25 * (1 - k);
    this.g.globalAlpha = a * k;
    this.g.save(); this.g.translate(this.w / 2, y); this.g.scale(esc, esc);
    this._texto(String(e.texto).toUpperCase(), 0, 0, { tam: e.tam ?? 96, color: '#ffffff', alinea: 'center', base: 'middle', fondo: c });
    if (e.sub) this._texto(String(e.sub).toUpperCase(), 0, 84 * u, { tam: (e.tam ?? 96) * 0.48, color: c, alinea: 'center', base: 'middle', fondo: 'rgba(0,0,0,0.6)' });
    this.g.restore();
  }

  /** Dato grande en blanco («18 EVER BUILT», «345 KG»). */
  dato(e, ctx) { this.aviso({ ...e, color: e.color || 'rgba(0,0,0,0.55)', tam: e.tam ?? 104, y: e.y ?? 0.2 }, ctx); }

  /** La vista por la mira: todo negro salvo un círculo, retícula con marcas de distancia. */
  mira(e, { a }) {
    const g = this.g, u = this.u, cx = this.w / 2, cy = (e.y ?? 0.42) * this.h, r = (e.radio ?? 0.44) * this.m;
    g.globalAlpha = a;
    g.save(); g.beginPath(); g.rect(0, 0, this.w, this.h); g.arc(cx, cy, r, 0, Math.PI * 2, true); g.fillStyle = '#000000'; g.fill('evenodd'); g.restore();
    const gr = g.createRadialGradient(cx, cy, r * 0.75, cx, cy, r); gr.addColorStop(0, 'rgba(0,0,0,0)'); gr.addColorStop(1, 'rgba(0,0,0,0.85)');
    g.fillStyle = gr; g.beginPath(); g.arc(cx, cy, r, 0, 7); g.fill();
    const c = colorDe(e.color, '#1a1a1a'); g.strokeStyle = c; g.fillStyle = c; g.lineWidth = 3 * u; g.globalAlpha = a * 0.9;
    g.beginPath(); g.moveTo(cx - r, cy); g.lineTo(cx - 30 * u, cy); g.moveTo(cx + 30 * u, cy); g.lineTo(cx + r, cy); g.moveTo(cx, cy + 30 * u); g.lineTo(cx, cy + r); g.stroke();
    g.beginPath(); g.moveTo(cx, cy - 4 * u); g.lineTo(cx - 22 * u, cy + 26 * u); g.moveTo(cx, cy - 4 * u); g.lineTo(cx + 22 * u, cy + 26 * u); g.stroke();   // el chevrón
    for (let i = 1; i <= 6; i++) { const x = i * r * 0.14; for (const sx of [-1, 1]) { g.beginPath(); g.moveTo(cx + sx * x, cy - (i % 2 ? 10 : 18) * u); g.lineTo(cx + sx * x, cy); g.stroke(); } }
    for (let i = 1; i <= 4; i++) { const y = cy + 30 * u + i * r * 0.12; g.beginPath(); g.moveTo(cx - 14 * u, y); g.lineTo(cx + 14 * u, y); g.stroke(); this._texto(String(i * 2), cx + 22 * u, y + 10 * u, { tam: 28, color: c }); }
  }
  /**
   * Gráfica de barras que presenta un soldadito: `titulo`, `barras: [{ texto, valor, destaca }]`, `unidad` ('t', 'mm'),
   * `junto` (el punto de quien la presenta, p. ej. 'soldado0': sin `y`, el panel sale justo encima de su mano, con un
   * hilo hasta ella), `y`/`x`/`ancho` (0..1, para fijarlo), `nota` (una línea debajo). Entra con un salto, las barras
   * crecen una tras otra y sus cifras cuentan hacia arriba; la que `destaca`, en amarillo, grande y latiendo.
   */
  grafica(e, { s, k, a, cam, punto }) {
    const g = this.g, u = this.u, barras = e.barras || [], n = Math.max(1, barras.length);
    const an = (e.ancho ?? 0.8) * this.m, fila = 92 * u, alto = (112 + n * 92 + (e.nota ? 56 : 0) + 24) * u;
    const max = Math.max(...barras.map((b) => +b.valor || 0), 1);
    let x0 = (e.x ?? 0.1) * this.w, y0 = (e.y ?? 0.08) * this.h, hilo = null;
    if (e.junto) {
      const [px, py, ok] = this._p(punto(e.junto), cam);
      if (ok) {
        hilo = [px, py];
        if (e.y == null) y0 = this.h * 0.07;          // arriba, en el cielo: no tapa el tanque; el hilo baja hasta la mano
        if (e.x == null) x0 = Math.min(Math.max(px - an * 0.5, this.w * 0.04), this.w * 0.96 - an);
      }
    }
    // entrada con salto: crece desde la mano con un rebote
    const pop = k >= 1 ? 1 : 1 + 0.12 * Math.sin(Math.PI * k) - 0.12 * (1 - k);
    const cx = hilo ? hilo[0] : x0 + an / 2, cy = hilo ? hilo[1] : y0 + alto;
    g.save(); g.translate(cx, cy); g.scale(pop * Math.min(1, k * 1.6), pop * Math.min(1, k * 1.6)); g.translate(-cx, -cy);
    if (hilo) { this._trazo(COLORES.amarillo, 4, a); g.setLineDash([12 * u, 9 * u]); this._linea(hilo, [Math.min(Math.max(hilo[0], x0 + 40 * u), x0 + an - 40 * u), y0 + alto], 1); g.setLineDash([]); g_punto(g, hilo[0], hilo[1], 10 * u); }
    const r = 28 * u;
    g.globalAlpha = a * 0.78; g.fillStyle = '#0b0f12';
    g.beginPath(); g.roundRect ? g.roundRect(x0, y0, an, alto, r) : g.rect(x0, y0, an, alto); g.fill();
    g.globalAlpha = a; g.lineWidth = 5 * u; g.strokeStyle = COLORES.amarillo;
    g.beginPath(); g.roundRect ? g.roundRect(x0, y0, an, alto, r) : g.rect(x0, y0, an, alto); g.stroke();
    this._texto(String(e.titulo || '').toUpperCase(), x0 + 36 * u, y0 + 76 * u, { tam: e.tam ?? 64, color: colorDe(e.colorTitulo, COLORES.amarillo), peso: 800 });
    // las barras dejan sitio a la cifra más larga («128 MM»): que nunca se salga del panel
    const largoCifra = Math.max(...barras.map((b) => `${b.valor}${e.unidad ? ' ' + e.unidad : ''}`.length), 1);
    const xb = x0 + an * 0.34, anB = Math.max(an * 0.22, Math.min(an * 0.5, an * 0.66 - 52 * u - largoCifra * 56 * u * 0.5));
    barras.forEach((b, i) => {
      const yb = y0 + (108 + i * 92) * u, kk = limita((s - 0.2 - i * 0.22) / 0.6), crece = 1 - Math.pow(1 - kk, 3);
      const c = b.destaca ? COLORES.amarillo : colorDe(b.color, 'rgba(255,255,255,0.82)');
      const late = b.destaca && kk >= 1 ? 1 + 0.06 * Math.sin(s * 9) : 1;
      this._texto(String(b.texto).toUpperCase(), xb - 22 * u, yb + fila * 0.5, { tam: b.destaca ? 50 : 44, color: b.destaca ? c : '#ffffff', alinea: 'right', base: 'middle', peso: 700 });
      const w = anB * (+b.valor / max) * crece, hB = fila * 0.62 * late;
      g.globalAlpha = a; g.fillStyle = c;
      g.beginPath(); g.roundRect ? g.roundRect(xb, yb + (fila - hB) / 2, Math.max(w, 2), hB, hB / 2) : g.rect(xb, yb + (fila - hB) / 2, w, hB); g.fill();
      if (kk > 0.05) {
        const v = +b.valor, cuenta = Number.isInteger(v) ? Math.round(v * crece) : (v * crece).toFixed(1);
        this._texto(`${cuenta}${e.unidad ? ' ' + e.unidad : ''}`.toUpperCase(), xb + w + 16 * u, yb + fila * 0.5, { tam: b.destaca ? 56 : 42, color: c, base: 'middle', peso: 800 });
      }
    });
    if (e.nota) this._texto(String(e.nota), x0 + 36 * u, y0 + alto - 34 * u, { tam: 34, color: 'rgba(255,255,255,0.85)' });
    g.restore();
  }

  /**
   * La pausa para adivinar: un «?» enorme en el centro (amarillo con borde negro), que entra de golpe, se balancea y
   * lleva alrededor un anillo que se vacía mientras dura (la cuenta atrás hasta que aparece el tanque). `y` (0..1), `tam`.
   */
  pregunta(e, { s, k, a, dur }) {
    const g = this.g, u = this.u, y = (e.y ?? 0.24) * this.h, x = this.w / 2, R = (e.tam ?? 0.2) * this.h;
    const esc = Math.min(1, k * 1.4) * (1 + 0.25 * Math.sin(Math.PI * Math.min(1, s / 0.35)) * (s < 0.35 ? 1 : 0));
    const gira = 0.12 * Math.sin(s * 5.5) * Math.min(1, s * 2);
    g.save(); g.translate(x, y); g.scale(esc, esc); g.globalAlpha = a;
    const resto = dur ? Math.max(0, 1 - s / dur) : 1;              // el anillo de la cuenta atrás
    g.lineWidth = 18 * u; g.strokeStyle = 'rgba(0,0,0,0.45)'; g.beginPath(); g.arc(0, 0, R * 0.82, 0, Math.PI * 2); g.stroke();
    g.strokeStyle = COLORES.amarillo; g.lineCap = 'round'; g.beginPath(); g.arc(0, 0, R * 0.82, -Math.PI / 2, -Math.PI / 2 + Math.PI * 2 * resto); g.stroke();
    g.rotate(gira);
    g.font = `900 ${R * 1.25}px ${LETRA_HUD}`; g.textAlign = 'center'; g.textBaseline = 'middle';
    g.lineJoin = 'round'; g.lineWidth = 26 * u; g.strokeStyle = '#111'; g.strokeText('?', 0, R * 0.06);
    g.fillStyle = COLORES.amarillo; g.fillText('?', 0, R * 0.06);
    g.restore();
  }

  // ---- lo que se mide: valores que cambian con el tiempo ----
  /** El valor en t: `valores: [{ t, v }]` (cada tramo se recorre suave) o un número fijo en `valor`. */
  _valor(e, t) {
    const L = e._valores; if (!L || !L.length) return +e.valor || 0;
    if (t <= L[0].t) return L[0].v;
    for (let i = 1; i < L.length; i++) if (t < L[i].t) return L[i - 1].v + (L[i].v - L[i - 1].v) * (e.tipo === 'vivo' ? limita((t - L[i - 1].t) / Math.max(1e-3, L[i].t - L[i - 1].t)) : escalon(L[i - 1].t, L[i].t, t));   // el número vivo corre parejo
    return L[L.length - 1].v;
  }
  /** Dónde va un instrumento: pegado a un punto del mundo (`en`, con `dx`/`dy` en fracción del cuadro) o fijo (`x`, `y`). Nunca se sale. */
  _sitio(e, cam, punto, an, al, dx0, dy0) {
    let x = (e.x ?? dx0) * this.w, y = (e.y ?? dy0) * this.h, ancla = null;
    if (e.en) { const [px, py, ok] = this._p(punto(e.en), cam); if (ok) { ancla = [px, py]; x = px + (e.dx ?? 0.2) * this.w; y = py + (e.dy ?? -0.12) * this.h; } }
    const m = 0.04 * this.w;
    return { x: limita(x, m + an / 2, this.w - m - an / 2), y: limita(y, 0.055 * this.h + al / 2, (this.apaisado ? 0.78 : 0.61) * this.h - al / 2), ancla };
  }
  _panel(x, y, an, al, a, c, ancla) {
    this._ocupado.push([x - an / 2, y - al / 2, x + an / 2, y + al / 2]);       // las etiquetas se apartan de los instrumentos
    const g = this.g, u = this.u;
    if (ancla) { this._trazo(c, 3.5, a); this._linea(ancla, [limita(ancla[0], x - an / 2 + 20 * u, x + an / 2 - 20 * u), ancla[1] > y ? y + al / 2 : y - al / 2], 1); g_punto(g, ancla[0], ancla[1], 9 * u); this._fin(); }
    g.globalAlpha = a * 0.74; g.fillStyle = '#0b0f12'; g.beginPath(); g.roundRect ? g.roundRect(x - an / 2, y - al / 2, an, al, 26 * u) : g.rect(x - an / 2, y - al / 2, an, al); g.fill();
    g.globalAlpha = a; g.lineWidth = 4 * u; g.strokeStyle = c; g.stroke();
  }
  _cifra(v, e) { const d = e.decimales ?? 0; return String(v < 0 && Math.abs(v) >= 0.5 * 10 ** -d ? '−' + Math.abs(v).toFixed(d) : Math.abs(v).toFixed(d)); }

  /** Termómetro: `valores`, `min`, `max`, `unidad` ('°C'), `marca: { v, texto }` (el punto que importa), `titulo`. */
  termometro(e, { s, k, a, cam, punto }) {
    const g = this.g, u = this.u, t = e.t0 + s, v = this._valor(e, t), min = e.min ?? -30, max = e.max ?? 100, f = limita((v - min) / (max - min));
    const an = 330 * u, al = 430 * u, { x, y, ancla } = this._sitio(e, cam, punto, an, al, 0.8, 0.22);
    const c = f < 0.5 ? mezclaRGB([70, 170, 255], [255, 210, 63], f * 2) : mezclaRGB([255, 210, 63], [255, 70, 40], f * 2 - 1);
    g.save(); g.translate(x, y); g.scale(0.7 + 0.3 * k, 0.7 + 0.3 * k); g.translate(-x, -y);
    this._panel(x, y, an, al, a, c, ancla);
    const tx = x - an * 0.27, y0 = y + al * 0.5 - 88 * u, y1 = y - al * 0.5 + 92 * u, r = 17 * u;
    if (e.titulo) this._texto(String(e.titulo).toUpperCase(), x, y - al / 2 + 48 * u, { tam: 40, color: '#ffffff', alinea: 'center' });
    g.globalAlpha = a; g.fillStyle = 'rgba(255,255,255,0.22)'; g.beginPath(); g.roundRect ? g.roundRect(tx - r, y1, 2 * r, y0 - y1, r) : g.rect(tx - r, y1, 2 * r, y0 - y1); g.fill();
    g.fillStyle = c; g.beginPath(); g.arc(tx, y0 + 14 * u, 34 * u, 0, 7); g.fill(); const h = (y0 - y1) * f * k; g.beginPath(); g.roundRect ? g.roundRect(tx - r * 0.72, y0 - h, 1.44 * r, h + 10 * u, r * 0.7) : g.rect(tx - r * 0.72, y0 - h, 1.44 * r, h + 10 * u); g.fill();
    g.strokeStyle = 'rgba(255,255,255,0.7)'; g.lineWidth = 3 * u; for (let i = 0; i <= 8; i++) { const yy = y0 - ((y0 - y1) * i) / 8; g.beginPath(); g.moveTo(tx + r + 6 * u, yy); g.lineTo(tx + r + (i % 2 ? 14 : 24) * u, yy); g.stroke(); }
    if (e.marca) { const ym = y0 - (y0 - y1) * limita((e.marca.v - min) / (max - min)), ya = v >= e.marca.v; this._trazo(ya ? COLORES.verde : COLORES.amarillo, 4, a); this._linea([tx - r - 12 * u, ym], [tx + r + 34 * u, ym], 1); this._texto(String(e.marca.texto || '').toUpperCase(), tx + r + 40 * u, ym, { tam: 34, color: ya ? COLORES.verde : COLORES.amarillo, base: 'middle' }); }
    this._texto(this._cifra(v, e) + (e.unidad ?? '°C'), x + an * 0.14, y0 + 16 * u, { tam: 74, color: c, alinea: 'center', base: 'middle', peso: 800 });
    g.restore();
  }

  /** Reloj de aguja: `valores`, `min`, `max`, `unidad`, `titulo`, `zonas: [[de, a, color]]`. La aguja tiembla un poco, como las de verdad. */
  medidor(e, { s, k, a, cam, punto }) {
    const g = this.g, u = this.u, t = e.t0 + s, min = e.min ?? 0, max = e.max ?? 100, v = this._valor(e, t), R = 120 * u, an = 320 * u, al = 376 * u;
    const { x, y, ancla } = this._sitio(e, cam, punto, an, al, 0.8, 0.2), c = colorDe(e.color, COLORES.cian), A0 = Math.PI * 0.8, A1 = Math.PI * 2.2, ang = (q) => A0 + (A1 - A0) * limita((q - min) / (max - min));
    g.save(); g.translate(x, y); g.scale(0.7 + 0.3 * k, 0.7 + 0.3 * k); g.translate(-x, -y);
    this._panel(x, y, an, al, a, c, ancla); const cy = y + 18 * u;
    g.lineWidth = 18 * u; g.strokeStyle = 'rgba(255,255,255,0.2)'; g.beginPath(); g.arc(x, cy, R, A0, A1); g.stroke();
    for (const [z0, z1, col] of e.zonas || []) { g.strokeStyle = colorDe(col, COLORES.verde); g.beginPath(); g.arc(x, cy, R, ang(z0), ang(z1)); g.stroke(); }
    g.lineWidth = 3 * u; g.strokeStyle = '#ffffff'; for (let i = 0; i <= 10; i++) { const q = A0 + ((A1 - A0) * i) / 10, r1 = R - (i % 5 ? 20 : 30) * u; g.beginPath(); g.moveTo(x + Math.cos(q) * r1, cy + Math.sin(q) * r1); g.lineTo(x + Math.cos(q) * (R - 10 * u), cy + Math.sin(q) * (R - 10 * u)); g.stroke(); }
    const q = ang(v) + 0.02 * Math.sin(t * 37) * (v > min ? 1 : 0) + 0.012 * Math.sin(t * 61);
    g.strokeStyle = COLORES.rojo; g.lineWidth = 8 * u; g.lineCap = 'round'; g.beginPath(); g.moveTo(x - Math.cos(q) * 20 * u, cy - Math.sin(q) * 20 * u); g.lineTo(x + Math.cos(q) * (R - 26 * u) * k, cy + Math.sin(q) * (R - 26 * u) * k); g.stroke(); g.fillStyle = '#ffffff'; g_punto(g, x, cy, 11 * u);
    const pie = e.cifra === false ? String(e.pie || '').toUpperCase() : this._cifra(v, e) + (e.unidad ? ' ' + e.unidad : '');   // sin número (`cifra: false`), una palabra: `pie`
    if (pie) this._texto(pie, x, y + al / 2 - 40 * u, { tam: e.cifra === false ? 44 : 58, color: '#ffffff', alinea: 'center', base: 'middle', peso: 800 });
    if (e.titulo) this._texto(String(e.titulo).toUpperCase(), x, y - al / 2 + 36 * u, { tam: 34, color: c, alinea: 'center', base: 'middle' });
    g.restore();
  }

  /** Cifra que cuenta: `valores`, `antes`, `unidad`, `titulo`. Da un salto cada vez que cambia el entero («LAP 3», «1,200 KG»). */
  contador(e, { s, k, a, cam, punto }) {
    const u = this.u, t = e.t0 + s, v = this._valor(e, t), n = Math.floor(v + 1e-6), txt = (e.antes ? e.antes + ' ' : '') + (e.decimales ? this._cifra(v, e) : n.toLocaleString('en-US')) + (e.unidad ? ' ' + e.unidad : '');
    const tam = e.tam ?? 96, an = (txt.length * tam * 0.5 + 70) * u, al = (tam * 1.25 + (e.titulo ? 52 : 0)) * u, { x, y, ancla } = this._sitio(e, cam, punto, an, al, 0.5, 0.14), c = colorDe(e.color, COLORES.amarillo);
    // el salto: cuánto hace que cambió
    let hace = 9; for (let d = 0; d < 0.24; d += 0.02) if (Math.floor(this._valor(e, t - d) + 1e-6) !== n) { hace = d; break; }
    const z = (0.6 + 0.4 * k) * (1 + (e.decimales || n > 30 ? 0 : 0.22) * Math.max(0, 1 - hace / 0.22));
    const g = this.g; g.save(); g.translate(x, y); g.scale(z, z); g.translate(-x, -y); this._panel(x, y, an, al, a, c, ancla); g.globalAlpha = a;
    this._texto(txt.toUpperCase(), x, y + (e.titulo ? 22 : 4) * u, { tam, color: c, alinea: 'center', base: 'middle', peso: 800 }); if (e.titulo) this._texto(String(e.titulo).toUpperCase(), x, y - al / 2 + 38 * u, { tam: 36, color: '#ffffff', alinea: 'center', base: 'middle' });
    g.restore();
  }

  /** Por dónde vamos: `pasos: [{ texto, t }]` en una fila arriba; el de ahora se enciende y los hechos llevan su marca. */
  pasos(e, { s, k, a }) {
    const g = this.g, u = this.u, t = e.t0 + s, L = e._pasos || [], n = L.length, y = (e.y ?? 0.085) * this.h, W = this.m * 0.92, an = W / n, x0 = (this.w - W) / 2;
    this._ocupado.push([x0, y - 40 * u, x0 + W, y + 40 * u]);
    let act = -1; L.forEach((p, i) => { if (t >= p.t) act = i; });
    L.forEach((p, i) => {
      const x = x0 + an * (i + 0.5), hecho = i < act, ya = i === act, z = ya ? 1 + 0.12 * Math.exp(-(t - p.t) * 7) : 1, al = 74 * u * z, w = (an - 14 * u) * Math.min(1.03, z);
      g.globalAlpha = a * k * (ya ? 0.95 : 0.62); g.fillStyle = ya ? COLORES.amarillo : hecho ? '#1f7a45' : '#0b0f12'; g.beginPath(); g.roundRect ? g.roundRect(x - w / 2, y - al / 2, w, al, al / 2) : g.rect(x - w / 2, y - al / 2, w, al); g.fill();
      const txt = (hecho ? '✓ ' : i + 1 + ' ') + String(p.texto).toUpperCase(); let tam = 40; g.font = `700 ${tam * u}px ${LETRA_HUD}`; const m = g.measureText(txt).width; if (m > w - 26 * u) tam *= (w - 26 * u) / m;
      g.globalAlpha = a * k; g.font = `700 ${tam * u}px ${LETRA_HUD}`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = ya ? '#101316' : '#ffffff'; g.fillText(txt, x, y + 2 * u);
    });
  }

  /**
   * El número vivo (formato «que-pasaria»): una sola cifra grande arriba que cambia todo el vídeo, sin panel. `titulo` («AIR
   * LEFT»), `valores`, `unidad`, `reloj: true` (los segundos, como 2:12), `alerta: 20` (desde ahí hacia el fin late en rojo;
   * `alertaSube: true` si lo peligroso es subir), `pie` («TIME-LAPSE 15×», «10× SLOWER»), `final: { t, texto, color }`.
   */
  vivo(e, { s, k, a }) {
    const g = this.g, u = this.u, t = e.t0 + s, v = this._valor(e, t), al = e.alerta !== undefined && (e.alertaSube ? v >= e.alerta : v <= e.alerta);
    const fin = e._final && t >= e._final.t ? e._final : null, x = (e.x ?? (this.apaisado ? 0.13 : 0.5)) * this.w, y = (e.y ?? (this.apaisado ? 0.17 : 0.125)) * this.h, tam = e.tam ?? 150;
    const n = Math.max(0, Math.round(v)), txt = fin ? String(fin.texto) : e.reloj ? `${Math.floor(n / 60)}:${String(n % 60).padStart(2, '0')}` : (e.decimales ? this._cifra(v, e) : Math.round(v).toLocaleString('en-US')) + (e.unidad ? ' ' + e.unidad : '');
    const c = fin ? colorDe(fin.color, COLORES.rojo) : al ? COLORES.rojo : colorDe(e.color, '#ffffff');
    const late = fin ? 1 + 0.3 * Math.exp(-(t - fin.t) * 9) : al ? 1 + 0.07 * Math.pow(Math.max(0, Math.sin(t * Math.PI * 4)), 3) : 1;
    // el ancho se mide con la cifra más larga, para que no baile al cambiar
    let T = tam; g.font = `800 ${T * u}px ${LETRA_HUD}`; const an = g.measureText(txt.toUpperCase()).width; const cabe = 2 * Math.min(x, this.w - x) * 0.92; if (an > cabe) T *= cabe / an;
    this._ocupado.push([x - Math.max(an / 2, 230 * u), y - 130 * u, x + Math.max(an / 2, 230 * u), y + (e.pie ? 150 : 90) * u]);
    g.save(); g.translate(x, y); g.scale((0.8 + 0.2 * k) * late, (0.8 + 0.2 * k) * late); g.globalAlpha = a * k;
    const pinta = (q, yy, tt, col) => { g.font = `800 ${tt * u}px ${LETRA_HUD}`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.lineJoin = 'round'; g.lineWidth = tt * 0.17 * u; g.strokeStyle = '#0a0d12'; g.strokeText(q, 0, yy); g.fillStyle = col; g.fillText(q, 0, yy); };
    if (e.titulo) pinta(String(e.titulo).toUpperCase(), -tam * 0.66 * u, 50, '#ffffff');
    pinta(txt.toUpperCase(), 0, T, c);
    g.restore();
    if (e.pie) { g.globalAlpha = a * k; this._texto(String(e.pie).toUpperCase(), x, y + tam * 0.7 * u, { tam: 40, color: '#101316', alinea: 'center', base: 'middle', peso: 800, fondo: COLORES.amarillo }); }
  }

  /**
   * La apuesta: tarjetas A, B y C en fila. `opciones: [{ texto, t, bien }]`: hasta `t` se ve la letra; desde ahí, ✗ roja o ✓ verde
   * (`bien: true`). `ahora: [{ i, t }]`: la que se está probando, en amarillo. `y` (0..1).
   */
  opciones(e, { s, k, a }) {
    const g = this.g, u = this.u, t = e.t0 + s, L = e._opciones || [], n = L.length || 1, m = (this.w - this.m * 0.92) / 2, h = 20 * u, an = (this.w - 2 * m - h * (n - 1)) / n, al = 168 * u, y = (e.y ?? 0.125) * this.h;
    let act = -1; for (const q of e._ahora || []) if (t >= q.t) act = q.i;
    this._ocupado.push([m, y - al / 2, this.w - m, y + al / 2]);
    L.forEach((o, i) => {
      const kk = 1 - Math.pow(1 - limita((e.viene ? 1 : s / 0.3 - i * 0.35)), 3); if (kk <= 0) return;
      const hecho = o.t !== undefined && t >= o.t, ya = !hecho && i === act, salto = hecho ? 1 + 0.22 * Math.exp(-(t - o.t) * 8) : ya ? 1 + 0.03 * Math.sin(t * 9) : 1;
      const c = hecho ? (o.bien ? '#22a55b' : '#d8342b') : ya ? COLORES.amarillo : '#0b0f12', x = m + an / 2 + i * (an + h);
      g.save(); g.translate(x, y); g.scale(kk * salto, kk * salto); g.globalAlpha = a * (hecho || ya ? 0.97 : 0.82);
      g.fillStyle = c; g.beginPath(); g.roundRect ? g.roundRect(-an / 2, -al / 2, an, al, 26 * u) : g.rect(-an / 2, -al / 2, an, al); g.fill(); g.lineWidth = 5 * u; g.strokeStyle = ya ? '#101316' : '#ffffff'; g.stroke();
      g.globalAlpha = a; g.fillStyle = ya ? '#101316' : '#ffffff'; g.textAlign = 'center'; g.textBaseline = 'middle';
      if (hecho) { g.strokeStyle = '#ffffff'; g.lineWidth = 15 * u; g.lineCap = g.lineJoin = 'round'; const r = 27 * u, q = -24 * u, z = limita((t - o.t) / 0.18); g.beginPath(); if (o.bien) { g.moveTo(-r, q); g.lineTo(-r * 0.25, q + r * 0.75); g.lineTo(-r * 0.25 + r * 1.35 * z, q + r * 0.75 - r * 1.6 * z); } else { g.moveTo(-r, q - r); g.lineTo(-r + 2 * r * z, q - r + 2 * r * z); if (z > 0.5) { g.moveTo(r, q - r); g.lineTo(-r, q + r); } } g.stroke(); }
      else { g.font = `800 ${86 * u}px ${LETRA_HUD}`; g.fillText('ABCDE'[i], 0, -24 * u); }
      const txt = String(o.texto).toUpperCase(); let T = 48; g.font = `700 ${T * u}px ${LETRA_HUD}`; const w = g.measureText(txt).width; if (w > an - 24 * u) T *= (an - 24 * u) / w; g.font = `700 ${T * u}px ${LETRA_HUD}`; g.fillText(txt, 0, 50 * u);
      g.restore();
    });
  }

  /** De un extremo a otro: `titulo`, `izq` y `der` (qué es cada extremo: «TAR» → «OIL»), `valores` de 0 a 1. */
  barra(e, { s, k, a, cam, punto }) {
    const g = this.g, u = this.u, v = limita(this._valor(e, e.t0 + s)), an = 480 * u, al = 170 * u, { x, y, ancla } = this._sitio(e, cam, punto, an, al, 0.5, 0.15), c0 = rgbDe(e.colorIzq || '#3fa9ff'), c1 = rgbDe(e.colorDer || '#ff7a1f'), c = mezclaRGB(c0, c1, v);
    g.save(); g.translate(x, y); g.scale(0.7 + 0.3 * k, 0.7 + 0.3 * k); g.translate(-x, -y); this._panel(x, y, an, al, a, c, ancla);
    if (e.titulo) this._texto(String(e.titulo).toUpperCase(), x, y - al / 2 + 36 * u, { tam: 38, color: '#ffffff', alinea: 'center', base: 'middle' });
    const bx = x - an / 2 + 30 * u, bw = an - 60 * u, by = y + 2 * u, bh = 30 * u; g.globalAlpha = a; g.fillStyle = 'rgba(255,255,255,0.2)'; g.beginPath(); g.roundRect ? g.roundRect(bx, by - bh / 2, bw, bh, bh / 2) : g.rect(bx, by - bh / 2, bw, bh); g.fill();
    g.fillStyle = c; g.beginPath(); g.roundRect ? g.roundRect(bx, by - bh / 2, Math.max(bh, bw * v * k), bh, bh / 2) : g.rect(bx, by - bh / 2, bw * v * k, bh); g.fill(); g.fillStyle = '#ffffff'; g_punto(g, bx + Math.max(bh / 2, bw * v * k), by, 20 * u);
    this._texto(String(e.izq || '').toUpperCase(), bx, y + al / 2 - 32 * u, { tam: 34, color: v < 0.5 ? '#ffffff' : 'rgba(255,255,255,0.55)', base: 'middle' }); this._texto(String(e.der || '').toUpperCase(), bx + bw, y + al / 2 - 32 * u, { tam: 34, color: v >= 0.5 ? '#ffffff' : 'rgba(255,255,255,0.55)', alinea: 'right', base: 'middle' });
    g.restore();
  }
}


function rgbDe(h) { const n = parseInt(String(h).replace('#', ''), 16); return [(n >> 16) & 255, (n >> 8) & 255, n & 255]; }
function mezclaRGB(p, q, k) { return `rgb(${p.map((x, i) => Math.round(x + (q[i] - x) * limita(k))).join(',')})`; }
function g_punto(g, x, y, r) { g.beginPath(); g.arc(x, y, Math.max(0, r), 0, 7); g.fill(); }

/** Prepara la infografía de un plano: tiempos resueltos. */
export function prepararHud(lista, T, pl) {
  return (lista || []).map((e) => {
    if (!TIPOS_HUD.includes(e.tipo)) throw new Error(`plano ${pl.i}: infografía desconocida «${e.tipo}». Las que hay: ${TIPOS_HUD.join(', ')}`);
    if (Array.isArray(e.valores)) e = { ...e, _valores: e.valores.map((q) => ({ t: T(q.t), v: +q.v })) };
    if (Array.isArray(e.pasos)) e = { ...e, _pasos: e.pasos.map((q) => ({ texto: q.texto, t: T(q.t) })) };
    if (e.final) e = { ...e, _final: { ...e.final, t: T(e.final.t) } };
    if (Array.isArray(e.opciones)) e = { ...e, _opciones: e.opciones.map((q) => ({ ...q, t: q.t === undefined ? undefined : T(q.t) })), _ahora: (e.ahora || []).map((q) => ({ i: q.i, t: T(q.t) })) };
    return { ...e, t0: T(e.desde ?? e.t ?? pl.de), t1: e.hasta !== undefined ? T(e.hasta) : pl.a };
  });
}
