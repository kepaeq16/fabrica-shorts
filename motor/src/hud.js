// Infografía técnica encima de la imagen (un lienzo 2D entre el 3D y los subtítulos): etiquetas con línea guía, cotas,
// anillos, arcos de ángulo, conos de visión, líneas de tiro, flechas, la ficha técnica, avisos, la vista por la mira y
// la gráfica de barras que presenta un soldadito (comparar pesos, calibres, blindajes).
// Los puntos son del mundo 3D y se proyectan con la cámara del fotograma: la infografía va pegada a la máquina.
// Todo es función del tiempo: cada elemento entra (se dibuja) y sale solo, entre `desde` y `hasta`.
import * as THREE from './tres.js';
import { limita, escalon, rad } from './util.js';

export const LETRA_HUD = "'Barlow Condensed', 'Arial Narrow', sans-serif";
const COLORES = { blanco: '#ffffff', amarillo: '#ffd23f', rojo: '#ff3b30', cian: '#3fd8ff', verde: '#5cf28a', naranja: '#ff8a1f' };
export const TIPOS_HUD = ['etiqueta', 'cota', 'anillo', 'arco', 'cono', 'linea', 'flecha', 'ficha', 'aviso', 'dato', 'mira', 'grafica', 'pregunta'];
const colorDe = (c, porDefecto) => COLORES[c] || c || porDefecto;

export class Hud {
  constructor(lienzo, ancho, alto) {
    this.c = lienzo; this.g = lienzo.getContext('2d'); this.w = ancho; this.h = alto;
    this.u = alto / 1920;   // unidad: px a 1920 de alto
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
    for (const e of lista.slice().sort((p, q) => p.t0 - q.t0)) {
      if (t < e.t0 || t > e.t1) continue;
      const s = t - e.t0;
      const entra = limita(s / (e.entra ?? 0.35)), sale = 1 - escalon(e.t1 - 0.22, e.t1, t);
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
    const dx = (lado === 'izq' ? -1 : 1) * (e.largo ?? 0.16) * this.w;
    let dy = (e.alto ?? -0.06) * this.h;
    // que no se pise con otra: si su texto cae encima de una etiqueta ya puesta, sube o baja hasta un hueco
    const tam = (e.tam ?? 46) * u, anT = String(e.texto).length * tam * 0.52 + 24 * u, alT = tam * (e.sub ? 2.1 : 1.35);
    const caja = (d) => { const x1 = lado === 'izq' ? x + dx - anT : x + dx * 0.45; return [x1, y + d - alT * 0.85, x1 + anT, y + d + alT * 0.55]; };
    const choca = (b) => this._ocupado.some((o) => b[0] < o[2] && b[2] > o[0] && b[1] < o[3] && b[3] > o[1]);
    const d0 = dy;
    for (let i = 0; i < 10 && choca(caja(dy)); i++) dy = d0 + (i % 2 ? 1 : -1) * alT * 1.05 * Math.ceil((i + 1) / 2);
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
      this._texto(e.texto.toUpperCase(), lado === 'izq' ? fin[0] : codo[0] + 4 * u, fin[1] - 12 * u, { tam: e.tam ?? 46, color: c, alinea: lado === 'izq' ? 'right' : 'left' });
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
    const y0 = (e.y ?? (e.donde === 'abajo' ? 0.8 : 0.1)) * this.h, x0 = this.w * 0.08, an = this.w * 0.84;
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
    const g = this.g, u = this.u, cx = this.w / 2, cy = (e.y ?? 0.42) * this.h, r = (e.radio ?? 0.44) * this.w;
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
    const an = (e.ancho ?? 0.8) * this.w, fila = 92 * u, alto = (112 + n * 92 + (e.nota ? 56 : 0) + 24) * u;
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
}


function g_punto(g, x, y, r) { g.beginPath(); g.arc(x, y, Math.max(0, r), 0, 7); g.fill(); }

/** Prepara la infografía de un plano: tiempos resueltos. */
export function prepararHud(lista, T, pl) {
  return (lista || []).map((e) => {
    if (!TIPOS_HUD.includes(e.tipo)) throw new Error(`plano ${pl.i}: infografía desconocida «${e.tipo}». Las que hay: ${TIPOS_HUD.join(', ')}`);
    return { ...e, t0: T(e.desde ?? e.t ?? pl.de), t1: e.hasta !== undefined ? T(e.hasta) : pl.a };
  });
}
