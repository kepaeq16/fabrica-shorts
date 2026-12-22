// El motor: `crearCorto({...})` monta platós, reparto y planos, se engancha a `hf-seek` de HyperFrames y pinta el
// instante que se le pida. Todo es función del tiempo: mismo t, mismos píxeles. La referencia de uso es API.md.
import * as THREE from './tres.js';
import '../kit/index.js';
import { Plato } from './plato.js';
import { Actor, prepararFicha, evaluarActor } from './reparto.js';
import { prepararCamara, evaluarCamara, aplicarCamara, apaisar, PLANOS } from './camara.js';
import { Tuberia } from './post.js';
import { Subtitulos } from './subtitulos.js';
import { Efectos } from './efectos.js';
import { Multitud } from './multitud.js';
import { resolverLuz, mezclarLuz, LUCES_REALISTAS } from './luces.js';
import { limita } from './util.js';
import { ESTILO } from './materiales.js';
import { crearEntornos, modelosDe, cargarModelos, EfectosReales, Particulas, prepararParticulas } from './realista.js';
import { Hud, prepararHud } from './hud.js';
import { DETALLE, sombrasSuaves } from './detalle.js';
import { prepararAcciones, aplicarAcciones } from './anima.js';

export { Pieza, pieza, medidas } from './ayudas.js';
export { tex, texturaPropia, TEXTURAS } from './pintura.js';
export { registrar, hacer, KIT, FICHAS } from './registro.js';
export { LUCES, NOMBRES_LUZ, LUCES_REALISTAS } from './luces.js';
export { nodosDe } from './realista.js';
export { TIPOS_HUD } from './hud.js';
export { PLANOS } from './camara.js';
export { EXPRESIONES, POSES, SOMBREROS, PELOS, PATRONES, OBJETOS } from './personaje.js';
export { EFECTOS } from './efectos.js';
export { FONDOS } from './cielo.js';
export * as util from './util.js';
export * as anima from './anima.js';
export { THREE };

const TRANSICIONES = { corte: 0, destello: 4, fundido: 7, barrido: 9 };   // duración en fotogramas

function normalizaPalabras(lista) {
  return lista.map((p, i) => ({
    i: p.i ?? i,
    texto: String(p.texto ?? p.palabra ?? p.word ?? p.text ?? ''),
    ini: +(p.ini ?? p.inicio ?? p.start ?? 0),
    fin: +(p.fin ?? p.end ?? 0),
  }));
}

class Corto {
  constructor(def) {
    this.def = def;
    this.raiz = document.querySelector('[data-composition-id]') || document.body;
    this.ancho = def.ancho ?? (+this.raiz.dataset.width || 1080);
    this.alto = def.alto ?? (+this.raiz.dataset.height || 1920);
    this.fps = def.fps ?? 30;
    const durHtml = +this.raiz.dataset.duration || 0;
    this.duracion = def.duracion ?? durHtml;
    if (durHtml && def.duracion && Math.abs(durHtml - def.duracion) > 0.05) console.warn(`[motor] la duración de la historia (${def.duracion} s) no coincide con data-duration del index.html (${durHtml} s): manda el index.html`);
    this.montado = false; this.tiempos = {}; this.pendiente = null; this.errores = [];
    const estilo = 'position:absolute;inset:0;width:100%;height:100%;display:block';
    this.lienzo = document.createElement('canvas'); this.lienzo.width = this.ancho; this.lienzo.height = this.alto; this.lienzo.id = 'corto-3d';
    this.lienzo.setAttribute('style', estilo); this.lienzo.setAttribute('data-layout-allow-overflow', '');
    this.lienzoHud = document.createElement('canvas'); this.lienzoHud.width = this.ancho; this.lienzoHud.height = this.alto; this.lienzoHud.id = 'corto-hud';
    this.lienzoHud.setAttribute('style', estilo + ';pointer-events:none'); this.lienzoHud.setAttribute('data-layout-allow-overflow', '');
    this.lienzoSub = document.createElement('canvas'); this.lienzoSub.width = this.ancho; this.lienzoSub.height = this.alto; this.lienzoSub.id = 'corto-subtitulos';
    this.lienzoSub.setAttribute('style', estilo + ';pointer-events:none'); this.lienzoSub.setAttribute('data-layout-allow-overflow', '');
    this.raiz.append(this.lienzo, this.lienzoHud, this.lienzoSub);
    this.realista = def.estilo === 'realista';
    if (def.estilo && !['realista', 'dibujos'].includes(def.estilo)) console.warn(`[motor] estilo desconocido «${def.estilo}» (realista o dibujos)`);
    ESTILO.realista = this.realista;   // antes de montar nada: decide el material del mundo
    this.detalle = this.realista && !!def.detalle; DETALLE.activo = this.detalle;
    if (def.detalle && !this.realista) console.warn("[motor] `detalle` es del modo realista: falta estilo: 'realista'");
    if (this.detalle) sombrasSuaves();
    window.addEventListener('hf-seek', (e) => { if (this.montado) this.render(e.detail.time); else this.pendiente = e.detail.time; });
    this.listo = this._montar().catch((err) => { this._falla(err); throw err; });
  }

  _falla(err) {
    console.error('[motor] ' + (err && err.stack ? err.stack : err));
    const g = this.lienzoSub.getContext('2d');
    g.fillStyle = '#7a0d1a'; g.fillRect(0, 0, this.ancho, this.alto);
    g.fillStyle = '#ffffff'; g.font = '28px monospace'; g.textBaseline = 'top';
    const texto = 'ERROR AL MONTAR EL CORTO\n' + String(err && err.message ? err.message : err);
    let y = 60; for (const linea of texto.split('\n')) for (let i = 0; i < linea.length; i += 58) { g.fillText(linea.slice(i, i + 58), 40, y); y += 38; }
  }

  // -------------------------------------------------------------------------------------------------------------------
  async _montar() {
    const t0 = performance.now();
    const def = this.def;
    // palabras
    let palabras = def.palabras || [];
    if (typeof palabras === 'string') palabras = await (await fetch(palabras)).json();
    this.palabras = normalizaPalabras(palabras);
    // tipografía (para subtítulos, carteles y letras de la ropa)
    // con las letras de este guion: así se cargan también los alfabetos que no son el latino (fuentes.css los reparte por letras)
    const letras = 'Añoñí ¿¡' + [...new Set(this.palabras.map((w) => w.texto + w.texto.toUpperCase()).join(''))].join('');
    try { await Promise.race([document.fonts.load('900 72px Nunito', letras), new Promise((r) => setTimeout(r, 4000))]); } catch (e) { /* sin tipografía: sans del sistema */ }
    if (this.realista) { try { await Promise.race([document.fonts.load("600 48px 'Barlow Condensed'", 'ABC 0123456789°'), new Promise((r) => setTimeout(r, 4000))]); } catch (e) { /* sin letra técnica: la condensada del sistema */ } }
    // modelos .glb (antes de montar los platós que los usan)
    const modelos = modelosDe(def);
    if (modelos.length) { const t2 = performance.now(); await cargarModelos(modelos); this.tiempos.modelos = Math.round(performance.now() - t2); }
    if (!document.fonts.check('900 72px Nunito')) console.warn('[motor] no está cargada la tipografía Nunito: falta <link rel="stylesheet" href="./motor/fuentes/fuentes.css"> en el index.html');

    // three
    const r = new THREE.WebGLRenderer({ canvas: this.lienzo, antialias: false, alpha: false, powerPreference: 'high-performance', preserveDrawingBuffer: true });
    r.setPixelRatio(1); r.setSize(this.ancho, this.alto, false);
    r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFShadowMap; r.toneMapping = THREE.NoToneMapping;
    r.debug.checkShaderErrors = true;
    this.renderer = r;
    const gl = r.getContext(), ext = gl.getExtension('WEBGL_debug_renderer_info');
    this.gpu = ext ? String(gl.getParameter(ext.UNMASKED_RENDERER_WEBGL)) : 'desconocida';
    const software = /swiftshader|llvmpipe|software|basic render/i.test(this.gpu);
    const pedida = new URLSearchParams(location.search).get('calidad') || def.calidad;
    this.calidad = pedida || (software ? 'baja' : 'alta');
    this.camara = new THREE.PerspectiveCamera(40, this.ancho / this.alto, 0.12, 1400);
    this.tuberia = new Tuberia(r, this.ancho, this.alto, { calidad: this.calidad });
    if (def.tinta) Object.assign(this.tuberia.tinta, def.tinta);
    if (this.realista) {
      r.shadowMap.type = this.detalle ? THREE.PCFShadowMap : THREE.PCFSoftShadowMap; r.localClippingEnabled = true;
      this.tuberia.tinta.activa = false;
      if (this.detalle) { Object.assign(this.tuberia.ao, { radio: 0.75, fuerza: 1.15, canto: 0.55 }); this.tuberia.dosTonos = 0.5; this.tuberia.mSalida.uniforms.uNitidez.value = def.nitidez ?? 0.55; }
      this.tuberia.ao.activa = def.ao !== false; if (def.ao && typeof def.ao === 'object') Object.assign(this.tuberia.ao, def.ao);
      this.entornos = crearEntornos(r);
      this.efReal = new EfectosReales();
    }
    // con detalle y tarjeta, desenfoque de movimiento de 8 instantes; por software, no (las fotos tardarían ocho veces más)
    const ob = new URLSearchParams(location.search).get('obturador');
    this.obturador = def.obturador === false ? null : ob ? { n: +ob } : this.detalle && !software ? { n: 16, ...(def.obturador || {}) } : null;
    this.hud = new Hud(this.lienzoHud, this.ancho, this.alto);

    // platós
    this.platos = {};
    for (const [nombre, pd] of Object.entries(def.platos || {})) {
      const t1 = performance.now();
      this.platos[nombre] = new Plato(nombre, pd, { calidad: this.calidad }); this.platos[nombre].altoPx = this.alto;
      if (this.entornos) { const p = this.platos[nombre]; p.entornos = this.entornos; p.aplicarLuz(p.luz); p.particulas = new Particulas(); p.escena.add(p.particulas.grupo); }
      this.tiempos['plato:' + nombre] = Math.round(performance.now() - t1);
    }
    // reparto
    this.reparto = {};
    for (const [nombre, ad] of Object.entries(def.reparto || {})) this.reparto[nombre] = new Actor(nombre, ad);
    // planos
    this._prepararPlanos();
    // clips: planos ya renderizados en Blender (vídeos del index.html); aquí solo su tiempo, su cámara y su infografía
    await this._prepararClips();
    // subtítulos
    this.subtitulos = new Subtitulos(this.lienzoSub, this.ancho, this.alto, this.palabras, { ...(this.detalle ? { salta: true, tam: 0.041 } : {}), ...(def.subtitulos === false ? { activo: false } : def.subtitulos || {}) });

    this.montado = true;
    // calentar: compila programas y sube texturas (un fotograma de cada plató)
    const vistos = new Set();
    this._sondea();
    for (const pl of this.planos) if (!vistos.has(pl.plato)) { vistos.add(pl.plato); this.render(pl.de + 0.001); }
    { const px = new Uint8Array(4); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); }   // que la tarjeta termine: el montaje medido es el de verdad
    this.tiempos.montaje = Math.round(performance.now() - t0);
    this.render(this.pendiente ?? window.__hfThreeTime ?? 0);
    console.info(`[motor] montado en ${this.tiempos.montaje} ms · calidad ${this.calidad} · ${this.gpu}`);
    return this;
  }

  /** Convierte un tiempo de la historia a segundos: número, 'p12' (inicio de la palabra 12), 'p12f' (su final), 'p12+0.2', '+0.5' (desde el inicio del plano). */
  tiempo(x, t0 = 0) {
    if (typeof x === 'number') return x;
    if (x && typeof x === 'object') { const w = this._palabra(x.p); return (x.fin ? w.fin : w.ini) + (x.mas || 0); }
    const s = String(x).trim();
    let m = /^p(\d+)(f)?\s*([+-]\s*\d*\.?\d+)?$/i.exec(s);
    if (m) { const w = this._palabra(+m[1]); return (m[2] ? w.fin : w.ini) + (m[3] ? parseFloat(m[3].replace(/\s/g, '')) : 0); }
    m = /^([+-]\s*\d*\.?\d+)$/.exec(s);
    if (m) return t0 + parseFloat(m[1].replace(/\s/g, ''));
    if (!isNaN(parseFloat(s))) return parseFloat(s);
    throw new Error(`no entiendo el tiempo «${x}» (vale: 3.2, 'p12', 'p12f', 'p12+0.2', '+0.5')`);
  }
  _palabra(i) {
    const w = this.palabras[i];
    if (!w) throw new Error(`la historia pide la palabra ${i} y palabras.json tiene ${this.palabras.length}`);
    return w;
  }
  /** ¿Suena alguna palabra en t? (para mover la boca) */
  palabraEn(t) {
    const p = this.palabras; let lo = 0, hi = p.length - 1, r = -1;
    while (lo <= hi) { const m = (lo + hi) >> 1; if (p[m].ini <= t + 0.03) { r = m; lo = m + 1; } else hi = m - 1; }
    return r >= 0 && t <= p[r].fin + 0.05;
  }

  _prepararPlanos() {
    const lista = (this.def.planos || []).map((p) => ({ ...p }));
    if (!lista.length) throw new Error('la historia no tiene planos');
    let previo = 0;
    lista.forEach((p, i) => { p.de = p.de === undefined ? (i === 0 ? 0 : null) : this.tiempo(p.de, previo); if (p.de !== null) previo = p.de; });
    lista.forEach((p, i) => { if (p.de === null) throw new Error(`al plano ${i} le falta «de» (cuándo empieza)`); });
    lista.sort((a, b) => a.de - b.de);
    this.planos = lista.map((p, i) => {
      const sig = lista[i + 1];
      const a = p.a !== undefined ? this.tiempo(p.a, p.de) : sig ? sig.de : this.duracion || p.de + 5;
      const plato = this.platos[p.plato];
      if (!plato) throw new Error(`el plano ${i} pide el plató «${p.plato}» y no existe (hay: ${Object.keys(this.platos).join(', ')})`);
      const T = (x) => this.tiempo(x, p.de);
      const P = (x) => (typeof x === 'string' ? plato._punto(x) : x ? x.slice() : [0, 0, 0]);
      const actores = {};
      for (const [nombre, f] of Object.entries(p.actores || {})) {
        if (!this.reparto[nombre]) throw new Error(`el plano ${i} usa al actor «${nombre}» y no está en el reparto`);
        actores[nombre] = prepararFicha(f, T, P, p.de);
      }
      const tr = typeof p.transicion === 'object' ? p.transicion : { tipo: p.transicion || 'corte' };
      if (!(tr.tipo in TRANSICIONES)) throw new Error(`transición desconocida: «${tr.tipo}» (corte, destello, fundido, barrido)`);
      const camara = prepararCamara(p.camara, T, p.de);
      for (const c of camara) if (c.plano && !PLANOS[c.plano]) throw new Error(`plano de cámara desconocido: «${c.plano}»`);
      let luz = null;
      if (p.luz && typeof p.luz === 'object' && p.luz.de && p.luz.a) luz = { de: resolverLuz(p.luz.de), a: resolverLuz(p.luz.a), desde: T(p.luz.desde ?? p.de), hasta: p.luz.hasta !== undefined ? T(p.luz.hasta) : a };
      else if (p.luz) luz = { fija: resolverLuz(p.luz) };
      const multitudes = (p.multitudes || Object.keys(plato.def.multitudes || {})).slice();
      const fin = a, base = { i, de: p.de, a: fin };
      const acc = prepararAcciones(p, T, i);
      if (acc.particulas.length && !this.realista) throw new Error(`el plano ${i}: lo que «deja» una acción (polvo, humo, chispas) es del modo realista`);
      const deTiempo = (lista) => (lista || []).map((e) => ({ ...e, desde: T(e.desde ?? e.t ?? p.de), hasta: e.hasta !== undefined ? T(e.hasta) : fin }));
      if ((p.rayosX || p.corte || p.resalta || p.particulas) && !this.realista) throw new Error(`el plano ${i} usa rayosX, corte, resalta o particulas: son del modo realista (crearCorto({ estilo: 'realista', ... }))`);
      const extra = {
        hud: prepararHud(p.hud, T, base),
        rayosX: deTiempo(p.rayosX), corte: deTiempo(p.corte), resalta: deTiempo(p.resalta),
        particulas: this.realista ? prepararParticulas([...(p.particulas || []), ...acc.particulas], T, (x) => this._punto3(plato, x, null, p.de), base) : [],
      };
      return {
        ...extra,
        ...p, ...extra, i, de: p.de, a, plato: p.plato, actores, camara, luz, multitudes,
        transicion: { tipo: tr.tipo, dur: (tr.fotogramas ?? TRANSICIONES[tr.tipo]) / this.fps, sentido: tr.sentido === 'izq' ? -1 : 1 },
        acciones: acc.lista,
        sacudidas: [...(p.sacudidas || []), ...acc.sacudidas].map((s) => (typeof s === 'object' ? { t: T(s.t), fuerza: s.fuerza ?? 1 } : { t: T(s), fuerza: 1 })),
        efectos: (p.efectos || []).map((e) => ({ ...e, t: T(e.t ?? p.de), dur: e.hasta !== undefined ? T(e.hasta) - T(e.t ?? p.de) : e.dur, en: Array.isArray(e.en) || e.en === undefined ? e.en : (plato.marcas[e.en] ? plato.marcas[e.en] : e.en) })),
      };
    });
    // un instrumento que mide lo mismo en dos planos seguidos se queda puesto: ni se va ni vuelve a entrar en el corte
    const idHud = (e) => (['termometro', 'medidor', 'barra', 'contador', 'pasos', 'vivo', 'opciones'].includes(e.tipo) ? e.tipo + '|' + (e.titulo || e.antes || '') : null);
    for (let i = 1; i < this.planos.length; i++) for (const e of this.planos[i].hud) {
      const id = idHud(e), v = id && this.planos[i - 1].hud.find((x) => idHud(x) === id && x.t1 >= this.planos[i].de - 0.06);
      if (v && e.t0 <= this.planos[i].de + 0.06) { v.sigue = true; e.viene = true; }
    }
    // multitudes: se montan una vez por plató
    this.multitudes = {};
    for (const [np, plato] of Object.entries(this.platos)) for (const [nm, md] of Object.entries(plato.def.multitudes || {})) {
      const m = new Multitud(nm, { ...md, en: plato._punto(md.en), mueve: md.mueve ? { ...md.mueve, desde: this.tiempo(md.mueve.desde ?? 0) } : null });
      this.multitudes[np + '/' + nm] = m; plato.escena.add(m.grupo);
    }
    this.efectos = {};
    for (const [np, plato] of Object.entries(this.platos)) { this.efectos[np] = new Efectos(); plato.escena.add(this.efectos[np].grupo); }
  }

  // -------------------------------------------------------------------------------------------------------------------
  /** Una pieza o una parte por nombre: 'tanque' o 'tanque.torreta'. */
  _objeto(plato, nombre) {
    const [pz, ...resto] = String(nombre).split('.');
    const g = plato.piezas[pz];
    if (!g) return null;
    if (!resto.length) return g;
    const parte = (g.userData.partes || {})[resto.join('.')];
    if (!parte) console.warn(`[motor] la pieza «${pz}» no tiene la parte «${resto.join('.')}» (tiene: ${Object.keys(g.userData.partes || {}).join(', ') || 'ninguna'})`);
    return parte || null;
  }

  /**
   * Un punto del mundo (Vector3) a partir de: [x, y, z]; una marca; un actor del plano; 'pieza' o 'pieza.parte' (el
   * centro de su caja); o { en: <lo anterior>, lado: '+x' | '-y' ... (el centro de esa cara de la caja), mas: [dx, dy, dz] }.
   */
  _punto3(plato, x, pl, t) {
    const V = new THREE.Vector3();
    if (x && x.isVector3) return V.copy(x);
    if (Array.isArray(x)) return V.set(x[0], x[1], x[2]);
    if (x && typeof x === 'object') {
      const p = this._punto3(plato, x.en, pl, t);
      if (x.lado) {
        const o = typeof x.en === 'string' ? this._objeto(plato, x.en) : null;
        if (o) {
          const b = new THREE.Box3().setFromObject(o), m = /^([+-])([xyz])$/.exec(x.lado);
          if (!m) throw new Error(`punto: «lado» tiene que ser '+x', '-x', '+y', '-y', '+z' o '-z' (es «${x.lado}»)`);
          p[m[2]] = m[1] === '+' ? b.max[m[2]] : b.min[m[2]];
        }
      }
      if (x.mas) p.add(new THREE.Vector3(...x.mas));
      return p;
    }
    if (typeof x === 'string') {
      if (pl && pl.actores[x]) { const s = this._sujeto(pl, plato, x, t); return V.set(s.pos[0], s.pos[1] + s.altura * 0.8, s.pos[2]); }
      const o = this._objeto(plato, x);
      if (o) return new THREE.Box3().setFromObject(o).getCenter(V);
      if (plato.marcas[x]) return V.set(...plato.marcas[x]);
      throw new Error(`no encuentro «${x}»: ni pieza con id, ni parte, ni marca del plató «${plato.nombre}», ni actor del plano`);
    }
    throw new Error('punto vacío');
  }

  _sujeto(pl, plato, nombre, t) {
    if (Array.isArray(nombre)) return { pos: nombre, altura: 0 };
    if (pl.actores[nombre]) {
      const actor = this.reparto[nombre];
      const e = evaluarActor(pl.actores[nombre], t, { actor, t0: pl.de, t1: pl.a });
      return { pos: e.pos, altura: actor.altura * (e.escala ?? 1) * (1 - 0.3 * e.agachado), rotZ: e.rotZ };
    }
    if (plato.piezas[nombre]) {
      const b = new THREE.Box3().setFromObject(plato.piezas[nombre]);
      return { pos: [(b.min.x + b.max.x) / 2, b.min.y, (b.min.z + b.max.z) / 2], altura: b.max.y - b.min.y, ancho: Math.hypot(b.max.x - b.min.x, b.max.z - b.min.z) };
    }
    if (plato.marcas[nombre]) return { pos: plato.marcas[nombre], altura: 0 };
    throw new Error(`plano ${pl.i}: la cámara apunta a «${nombre}» y no es un actor del plano, ni una pieza con id, ni una marca del plató «${plato.nombre}»`);
  }

  /**
   * Un plano con desenfoque de movimiento: `obturador: { n: 8, angulo: 180 }` pinta n instantes repartidos por el rato que el
   * obturador está abierto y los suma. De paso, cada uno va movido una fracción de píxel: bordes más limpios.
   */
  _pintaPlano(pl, t, destino) {
    const o = this.obturador && pl.obturador !== undefined ? (pl.obturador ? { ...this.obturador, ...pl.obturador } : null) : this.obturador; if (!o || o.n < 2) return this._pintaInstante(pl, t, destino);
    const abre = (o.angulo ?? 180) / 360 / this.fps, cam = this.camara, plato = this.platos[pl.plato];
    // cuántos instantes: los justos para que en un barrido de cámara no se vean copias (uno por cada 5 px de recorrido)
    const pose = (tt) => apaisar(evaluarCamara(pl.camara, Math.max(0, tt), (n, x) => this._sujeto(pl, plato, n, x), this.ancho / this.alto), this.ancho > this.alto && { ...(this.def.apaisado || {}), ...(pl.apaisado || {}) });
    plato.restaurar();
    const A = pose(t - abre / 2), B = pose(t + abre / 2), pA = new THREE.Vector3(...A.pos), pB = new THREE.Vector3(...B.pos), dA = new THREE.Vector3(...A.mira).sub(pA), dB = new THREE.Vector3(...B.mira).sub(pB);
    const px = ((dA.angleTo(dB) + pA.distanceTo(pB) / Math.max(1, Math.min(dA.length(), dB.length()) * 0.7)) / ((A.fov * Math.PI) / 180)) * this.alto;
    const n = Math.round(limita(px / 5, o.n, o.max ?? 40));
    this._tSac = t;                       // la sacudida es la del fotograma: si cada instante lleva la suya, se ven dos imágenes
    for (let k = 0; k < n; k++) {
      const u = (k + 0.5) / n, jx = ((k * 0.7548776662) % 1) - 0.5, jy = ((k * 0.569840291) % 1) - 0.5;
      cam.setViewOffset(this.ancho, this.alto, jx, jy, this.ancho, this.alto);
      this._pintaInstante(pl, Math.max(0, t + (u - 0.5) * abre), destino);
      this.tuberia.acumula(destino, k, n);
    }
    cam.clearViewOffset(); this._tSac = undefined;
    this._pintaInstante(pl, t, null);      // sin pintar: deja la cámara y las piezas en el instante justo, para la infografía
  }
  _pintaInstante(pl, t, destino) {
    const plato = this.platos[pl.plato], cam = this.camara, aspecto = this.ancho / this.alto;
    // las piezas con id vuelven a su reposo: la cámara y lo que sigue las ven igual pinte quien pinte este fotograma
    plato.restaurar();
    // luz
    let luz = plato.luz;
    if (pl.luz) luz = pl.luz.fija || mezclarLuz(pl.luz.de, pl.luz.a, limita((t - pl.luz.desde) / Math.max(1e-3, pl.luz.hasta - pl.luz.desde)));
    plato.aplicarLuz(luz);
    // cámara
    const sujeto = (n, tt) => this._sujeto(pl, plato, n, tt);
    const pose = apaisar(evaluarCamara(pl.camara, t, sujeto, aspecto), aspecto > 1 && { ...(this.def.apaisado || {}), ...(pl.apaisado || {}) });
    aplicarCamara(cam, pose, t, pl.sacudidas, this.fps, pl.mano ?? this.def.mano ?? 0, this._tSac ?? t);
    // actores
    for (const a of Object.values(this.reparto)) a.grupo.visible = false;
    const derecha = new THREE.Vector3(1, 0, 0).applyQuaternion(cam.quaternion);
    const estados = {};
    for (const [nombre, f] of Object.entries(pl.actores)) {
      const actor = this.reparto[nombre];
      estados[nombre] = evaluarActor(f, t, { actor, t0: pl.de, t1: pl.a, palabraEn: (x) => this.palabraEn(x) });
    }
    for (const [nombre, e] of Object.entries(estados)) {
      const actor = this.reparto[nombre];
      if (e.miraA) {
        const o = estados[e.miraA] ? { pos: estados[e.miraA].pos, altura: this.reparto[e.miraA].altura } : this._sujeto(pl, plato, e.miraA, t);
        const d = (o.pos[0] - e.pos[0]) * derecha.x + (o.pos[2] - e.pos[2]) * derecha.z;
        if (Math.abs(d) > 0.05 && Math.abs(e.lado) > 0.99) e.lado = Math.sign(d);
        e.cara = [0.45, limita(((o.pos[1] + o.altura * 0.8) - (e.pos[1] + actor.altura * 0.8)) * -0.35, -0.6, 0.6)];
      }
      if (actor.grupo.parent !== plato.escena) plato.escena.add(actor.grupo);
      actor.actualizar(e, cam, this.alto, plato.dirSol);
    }
    // sombras: una caja fija por plano, alrededor de lo que encuadran sus claves
    if (!pl._sombra) {
      let cx = 0, cy = 0, cz = 0, n = 0; const poses = [];
      for (const c of pl.camara) { const p = evaluarCamara([c], c.t, sujeto, aspecto); poses.push(p); cx += p.mira[0]; cy += p.mira[1]; cz += p.mira[2]; n++; }
      cx /= n; cy /= n; cz /= n; let radio = 7;
      for (const p of poses) { const d = Math.hypot(p.pos[0] - p.mira[0], p.pos[1] - p.mira[1], p.pos[2] - p.mira[2]); radio = Math.max(radio, Math.hypot(p.mira[0] - cx, p.mira[2] - cz) + d * Math.tan((p.fov * Math.PI) / 360) * 2.2 + 3); }
      pl._sombra = { centro: new THREE.Vector3(cx, 0, cz), radio: Math.min(pl.radioSombra ?? radio, 90) };
    }
    plato.preparar(t, cam, pl._sombra.centro, pl._sombra.radio);
    // multitudes y efectos
    for (const [clave, m] of Object.entries(this.multitudes)) if (clave.startsWith(pl.plato + '/')) { m.grupo.visible = pl.multitudes.includes(clave.split('/')[1]); if (m.grupo.visible) m.actualizar(t, cam, plato); }
    this.efectos[pl.plato].actualizar(pl.efectos, t, cam, (nombre, ancla, v) => { const a = this.reparto[nombre]; return a && estados[nombre] ? a.ancla(ancla, v) : null; });
    if (pl.acciones.length) aplicarAcciones(pl.acciones, t, (n) => this._objeto(plato, n));
    if (typeof pl.alFotograma === 'function') { pl.alFotograma(t - pl.de, { t, plato, piezas: plato.piezas, camara: cam, actores: estados, THREE }); cam.updateMatrixWorld(true); }   // si ha movido la cámara, la infografía tiene que saberlo
    if (this.realista) {
      plato.escena.updateMatrixWorld(true);
      this.efReal.aplicar(pl, t, (n) => this._objeto(plato, n), (x) => this.tiempo(x, pl.de));
      plato.particulas.actualizar(pl.particulas, t);
    }
    // foco: cada clave de cámara enfoca a su sujeto (o a `foco`); al moverse la cámara, se pasa de uno a otro
    const _f = new THREE.Vector3(), _adelante = new THREE.Vector3(0, 0, -1).applyQuaternion(cam.quaternion);
    const focoDe = (c) => {
      const objetivo = c.foco ?? pl.foco ?? (typeof c.a === 'string' ? c.a : null);
      const explicito = c.desenfoque ?? pl.desenfoque;
      if (objetivo === null || objetivo === false || explicito === 0) return { dist: 5, px: 0 };
      const px = explicito ?? (c.foco !== undefined || pl.foco !== undefined ? 12 : ({ detalle: 15, primer: 13, medio: 9 }[c.plano] ?? 0));
      if (typeof objetivo === 'number') return { dist: objetivo, px };
      if (typeof objetivo === 'string' && estados[objetivo]) this.reparto[objetivo].ancla('ojos', _f);
      else { const s = this._sujeto(pl, plato, objetivo, t); _f.set(s.pos[0], s.pos[1] + s.altura * 0.6, s.pos[2]); }
      return { dist: Math.max(0.3, _f.sub(cam.position).dot(_adelante)), px };
    };
    let fc = focoDe(pl.camara[pose.i]);
    if (pose.e < 1 && pose.i > 0) { const fa = focoDe(pl.camara[pose.i - 1]); fc = { dist: fa.dist + (fc.dist - fa.dist) * pose.e, px: fa.px + (fc.px - fa.px) * pose.e }; }
    const foco = fc.dist, desenfoque = fc.px;
    if (destino === null) return;
    this.tuberia.pintar(destino, { escena: plato.escena, camara: cam, foco, desenfoque, ao: pl.ao, grado: { ...luz.grado, ...(this.def.grado || {}), ...(pl.grado || {}) } });
  }

  /**
   * Cada plano, puesto en pose en tres instantes al montar (sin pintar): si su `alFotograma` o una pieza falla, se sabe ya y se
   * dice qué plano es. Sin esto, un fallo en un plano dejaba en pantalla el último fotograma bueno y la comprobación pasaba.
   */
  _sondea() {
    for (const pl of this.planos) for (const k of [0.02, 0.5, 0.98]) {
      const t = pl.de + (pl.a - pl.de) * k;
      try { this._pintaInstante(pl, t, null); } catch (err) { const e = new Error(`el plano ${pl.i + 1} falla en ${t.toFixed(2)} s: ${err && err.message}`); e.stack = (err && err.stack) || e.stack; throw e; }
    }
  }

  /** Pinta el instante t (segundos). */
  render(t) {
    if (!this.montado) { this.pendiente = t; return; }
    const t0 = performance.now();
    t = Math.max(0, Math.round(t * 1e6) / 1e6);   // el mismo instante nominal da siempre el mismo número (HyperFrames no siempre lo pasa con los mismos decimales)
    // un clip de Blender: el lienzo 3D se esconde (debajo está su <video>) y encima van su infografía y los subtítulos
    const clip = this._clipEn(t);
    if (clip) {
      if (this.lienzo.style.visibility !== 'hidden') this.lienzo.style.visibility = 'hidden';
      this._pintaClip(clip, t); this.subtitulos.pintar(t);
      this.tiempos.fotograma = Math.round((performance.now() - t0) * 10) / 10; this.t = t; return;
    }
    if (this.lienzo.style.visibility === 'hidden') this.lienzo.style.visibility = 'visible';
    const P = this.planos;
    let i = 0; while (i + 1 < P.length && P[i + 1].de <= t) i++;
    const pl = P[i], sig = P[i + 1];
    let tr = null;
    if (i > 0 && pl.transicion.dur > 0 && t < pl.de + pl.transicion.dur / 2 + 1e-6) tr = { A: P[i - 1], B: pl };
    else if (sig && sig.transicion.dur > 0 && t >= sig.de - sig.transicion.dur / 2 - 1e-6) tr = { A: pl, B: sig };
    let salida = { tipo: 0 };
    if (tr && tr.B.transicion.tipo === 'destello') {
      const f = Math.round((t - tr.B.de) * this.fps);
      salida.destello = { '-2': 0.3, '-1': 0.7, 0: 1, 1: 0.55, 2: 0.2 }[f] ?? 0;
      this._pintaPlano(pl, t, 0);
    } else if (tr) {
      const k = limita((t - (tr.B.de - tr.B.transicion.dur / 2)) / tr.B.transicion.dur);
      this._pintaPlano(tr.A, t, 0); this._pintaPlano(tr.B, t, 1);
      salida = { tipo: tr.B.transicion.tipo === 'fundido' ? 1 : 2, mezcla: k, sentido: tr.B.transicion.sentido };
    } else this._pintaPlano(pl, t, 0);
    this.tuberia.presentar(salida);
    // infografía del plano que se ve (en una transición, la del que entra, ya con su cámara)
    const conHud = !tr || tr.B.transicion.tipo === 'destello' ? pl : pl === tr.B ? pl : null;
    if (conHud && conHud.hud.length) {
      const plato = this.platos[conHud.plato];
      this.hud.pintar(conHud.hud, t, this.camara, (x) => this._punto3(plato, x, conHud, t));
    } else this.hud.limpiar();
    this.subtitulos.pintar(t);
    this.tiempos.fotograma = Math.round((performance.now() - t0) * 10) / 10;
    this.t = t;
  }

  // ---------------------------------------------------------------------------------------------------------------------
  // Clips de Blender. `def.clips` (o './clips.json'): [{ nombre, src, de, a, mediaDe, anclas: 'clips/x.json', hud: [...] }].
  // El vídeo lo pone HyperFrames (un <video class="clip"> por clip en el index.html, lo escribe blender/clips.py); el
  // motor, en su tramo, esconde el 3D y pinta la infografía con la cámara de Blender de cada fotograma y sus anclas
  // ({ fps, fov, cam: [[16 números, columnas]], anclas: { nombre: [[x, y, z], ...] } }, ya en ejes de three: Y arriba).
  async _prepararClips() {
    let lista = this.def.clips ?? './clips.json';
    if (typeof lista === 'string') {
      const r = await fetch(lista).catch(() => null);
      if (r && r.ok) { try { lista = await r.json(); } catch (e) { throw new Error(`no puedo leer los clips (${lista}): ${e.message}`); } }
      else if (this.def.clips) throw new Error(`no encuentro los clips (${this.def.clips})`);
      else lista = [];
    }
    this.clips = [];
    for (const [i, c] of lista.entries()) {
      const de = this.tiempo(c.de), a = this.tiempo(c.a, de);
      if (!(a > de)) throw new Error(`el clip ${i} («${c.nombre}») acaba antes de empezar`);
      let an = null;
      if (c.anclas) { try { an = await (await fetch(c.anclas)).json(); } catch (e) { console.warn(`[motor] el clip «${c.nombre}» no tiene anclas legibles (${c.anclas}): sin infografía pegada`); } }
      const base = { i: 'clip ' + (c.nombre || i), de, a };
      this.clips.push({ ...c, de, a, mediaDe: c.mediaDe || 0, an, hud: prepararHud(c.hud, (x) => this.tiempo(x, de), base) });
    }
    this.clips.sort((x, y) => x.de - y.de);
  }
  _clipEn(t) {
    for (const c of this.clips || []) if (t >= c.de - 1e-6 && t < c.a - 1e-6) return c;
    return null;
  }
  _pintaClip(c, t) {
    if (!c.hud.length || !c.an || !c.an.cam || !c.an.cam.length) { this.hud.limpiar(); return; }
    const an = c.an, n = an.cam.length;
    const f = Math.max(0, Math.min(n - 1, Math.round((t - c.de + c.mediaDe) * (an.fps || this.fps))));
    const cam = this.camara;
    cam.matrixWorld.fromArray(an.cam[f]); cam.matrixWorld.decompose(cam.position, cam.quaternion, cam.scale);
    cam.matrixWorldInverse.copy(cam.matrixWorld).invert();
    cam.fov = an.fov || 40; cam.aspect = this.ancho / this.alto; cam.updateProjectionMatrix();
    const punto = (x) => {
      const V = new THREE.Vector3();
      if (Array.isArray(x)) return V.set(x[0], x[1], x[2]);
      if (x && typeof x === 'object') { const p = punto(x.en); if (x.mas) p.add(new THREE.Vector3(...x.mas)); return p; }
      if (typeof x === 'string') {
        const L = an.anclas || {}, k = L[x] ? x : L[x.split('.').pop()] ? x.split('.').pop() : null;
        if (!k) throw new Error(`el clip «${c.nombre}» no tiene el ancla «${x}» (tiene: ${Object.keys(L).join(', ')})`);
        const q = L[k][Math.min(f, L[k].length - 1)]; return V.set(q[0], q[1], q[2]);
      }
      throw new Error('punto vacío');
    };
    this.hud.pintar(c.hud, t, cam, punto);
  }

  /** Mide el coste medio de pintar n fotogramas repartidos por el vídeo (ms). Fuerza a la GPU a terminar cada uno. */
  medir(n = 20) {
    const gl = this.renderer.getContext(), px = new Uint8Array(4); let total = 0, peor = 0;
    for (let k = 0; k < n; k++) {
      const t = ((k + 0.37) / n) * this.duracion, t0 = performance.now();
      this.render(t); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px);
      const d = performance.now() - t0; total += d; peor = Math.max(peor, d);
    }
    return { media: Math.round((total / n) * 10) / 10, peor: Math.round(peor * 10) / 10, montaje: this.tiempos.montaje, calidad: this.calidad, gpu: this.gpu };
  }
}

/**
 * Crea el corto. Registra su promesa en `window.__hf.buildReady.corto` y deja `window.__corto` para depurar
 * (`__corto.render(t)`, `__corto.medir()`, `__corto.tiempos`).
 */
export function crearCorto(def) {
  const corto = new Corto(def);
  window.__hf = window.__hf || {};
  window.__hf.buildReady = window.__hf.buildReady || {};
  window.__hf.buildReady.corto = corto.listo.catch(() => corto);
  window.__corto = corto;
  return corto;
}

/**
 * Banco de pruebas de un plató: lo enseña desde tres cámaras (una por segundo: fotos en 0.5, 1.5 y 2.5) con dos
 * figurantes para la escala. El plató puede traer `banco: { centro, camaras: [...], figurantes: [[x,y,z], ...] }`.
 */
export function crearBanco(plato, o = {}) {
  const b = { ...(plato.banco || {}), ...o };
  const centro = b.centro || (plato.marcas && plato.marcas.centro) || [0, 0, 0];
  const fig = b.figurantes || [[centro[0] - 0.8, centro[1], centro[2] + 0.4], [centro[0] + 0.9, centro[1], centro[2]]];
  const amp = b.amplitud ?? 14;
  const camaras = b.camaras || [
    { a: [centro[0], centro[1] + amp * 0.24, centro[2]], alto: amp, apunta: 0, lado: 0, altura: 6, focal: 30 },
    { a: [centro[0], centro[1] + amp * 0.14, centro[2]], alto: amp * 0.6, apunta: 0, lado: 38, altura: 5, focal: 35 },
    { a: 'figurante1', plano: 'medio', lado: -16, focal: 50 },
  ];
  const actores = { figurante1: { en: fig[0], mira: 'der', pose: 'jarras', expresion: 'neutro' }, figurante2: { en: fig[1], mira: 'izq', pose: 'saludar', expresion: 'contento' } };
  // un plató con luz del modo realista se prueba en el modo realista (si no, sus piezas `modelo` ni se cargan)
  const nombreLuz = typeof plato.luz === 'string' ? plato.luz : plato.luz && plato.luz.base;
  const estilo = b.estilo ?? (LUCES_REALISTAS.includes(nombreLuz) ? 'realista' : undefined);
  return crearCorto({
    duracion: b.duracion ?? camaras.length, subtitulos: false, palabras: [], ...(estilo ? { estilo } : {}),
    platos: { banco: plato },
    reparto: { figurante1: { ropa: { color: '#d1495b', cinturon: '#5b3a29' } }, figurante2: { cuerpo: 'tunica', ropa: { color: '#2e86ab', patron: 'franjas', color2: '#f6f5ae' }, sombrero: 'gorro' } },
    planos: camaras.map((c, i) => ({ plato: 'banco', de: i, camara: { ...c, empuje: 0 }, actores, desenfoque: c.desenfoque ?? 0 })),
    ...(b.corto || {}),
  });
}

/**
 * Vitrina de piezas: enseña una pieza por segundo (fotos en 0.5, 1.5, 2.5...) con un figurante al lado para la escala.
 * `lista`: nombres del kit o `['nombre', { opciones }]`. `o`: { luz: 'dia', suelo: 'hierba', lado: 28, altura: 14 }.
 */
export function crearVitrina(lista, o = {}) {
  const sep = o.separacion ?? 34;
  const entradas = lista.map((e) => (Array.isArray(e) ? e : [e, {}]));
  const plato = {
    luz: o.luz || 'dia', suelo: o.suelo ?? 'hierba', cielo: { nubes: 7 },
    piezas: entradas.map(([n, op = {}], i) => [n, { ...op, en: [i * sep, 0, 0], id: 'v' + i }]),
    marcas: {},
    montar(pl) {
      entradas.forEach((_, i) => { const b = new THREE.Box3().setFromObject(pl.piezas['v' + i]); pl.marcas['f' + i] = [b.max.x + 0.75, 0, Math.min(b.max.z, 1.5) - 0.1]; });
    },
  };
  return crearCorto({
    duracion: entradas.length, subtitulos: false, palabras: [],
    platos: { vitrina: plato },
    reparto: { figurante1: { ropa: { color: '#d1495b', cinturon: '#5b3a29' } } },
    planos: entradas.map((_, i) => ({
      plato: 'vitrina', de: i, desenfoque: 0, radioSombra: 26,
      camara: { a: 'v' + i, plano: 'entero', apunta: 0.5, lado: o.lado ?? 28, altura: o.altura ?? 14, focal: 40, empuje: 0 },
      actores: o.figurante === false ? {} : { figurante1: { en: 'f' + i, mira: 'izq', pose: 'abajo' } },
    })),
  });
}
