// Detalle alto (`crearCorto({ estilo: 'realista', detalle: true })`): el mismo mundo de dibujo, con más cosas que mirar.
//   - materiales: grano y relieve finos, regueros y polvo en las piezas, cantos gastados (en post.js), y un MANTO (nieve,
//     polvo o ceniza) que se posa solo en lo que mira hacia arriba, y barro a ras de suelo;
//   - suelo con relieve de verdad (`suelo.relieve`): montículos, rodadas y huellas, con las piezas apoyadas en él;
//   - ambiente: copos, motas de polvo, ceniza o polen que flotan entre la cámara y el fondo;
//   - viento en la vegetación y sombras de borde suave.
// Todo es función pura del tiempo, como el resto del motor. Sin `detalle` nada de esto se enciende: un vídeo de antes sale igual.
import * as THREE from './tres.js';
import { azar, limita, escalon } from './util.js';

export const DETALLE = { activo: false };

/** Uniformes del detalle: el plató que se pinta los pone. */
export const UD = {
  uManto: { value: 0 }, uMantoColor: { value: new THREE.Color('#f4f8ff') },
  uBarro: { value: 0 }, uBarroColor: { value: new THREE.Color('#5b4a35') }, uBarroAlto: { value: 0.7 },
  uTiempo: { value: 0 }, uViento: { value: 0.35 }, uSolD: { value: new THREE.Vector3(0, 1, 0) }, uCopos: { value: 0 },
};

/** Los mantos por nombre: `manto: 'nieve'` o `{ tipo: 'nieve', fuerza: 0.8, color }`. */
const MANTOS = { nieve: ['#f1f6ff', 1], polvo: ['#c9b48c', 0.6], ceniza: ['#8d8a88', 0.7], arena: ['#dcc08a', 0.75], hojas: ['#a8743a', 0.4] };
const BARROS = { nieve: ['#dfe8f6', 0.5, 0.32], polvo: ['#b39a72', 0.45], arena: ['#cfb07a', 0.5] };
export function resolverManto(def) {
  if (!def) return null;
  const o = typeof def === 'string' ? { tipo: def } : def, m = MANTOS[o.tipo || 'nieve'];
  if (!m) throw new Error(`manto desconocido: «${o.tipo}» (${Object.keys(MANTOS).join(', ')})`);
  const b = BARROS[o.tipo] || ['#5b4a35', 0.5];
  return { brilla: o.brilla ?? (o.tipo || 'nieve') === 'nieve', color: o.color || m[0], fuerza: o.fuerza ?? m[1], barro: o.barro ?? b[1], barroColor: o.barroColor || b[0], barroAlto: o.barroAlto ?? b[2] ?? 0.6 };
}

// ---------------------------------------------------------------------------------------------------------------------
// Sombras de borde suave: 20 tomas en espiral girada por píxel, con el radio que pone el plató (en texels)
// ---------------------------------------------------------------------------------------------------------------------
let _sombras = false;
export function sombrasSuaves() {
  if (_sombras) return;
  const c = THREE.ShaderChunk.shadowmap_pars_fragment, a = c.indexOf('#if defined( SHADOWMAP_TYPE_PCF )'), b = c.indexOf('#elif defined( SHADOWMAP_TYPE_PCF_SOFT )');
  if (a < 0 || b < 0) throw new Error('detalle.js: el shader de sombras de three ha cambiado');
  THREE.ShaderChunk.shadowmap_pars_fragment = c.slice(0, a) + `#if defined( SHADOWMAP_TYPE_PCF )
      vec2 texelSize = vec2( 1.0 ) / shadowMapSize;
      float giroS = fract( 52.9829189 * fract( dot( gl_FragCoord.xy, vec2( 0.06711056, 0.00583715 ) ) ) ) * 6.2831853;
      shadow = 0.0;
      for ( int iS = 0; iS < 20; iS ++ ) {
        float fS = float( iS ) + 0.5, aS = fS * 2.39996323 + giroS;
        shadow += texture2DCompare( shadowMap, shadowCoord.xy + vec2( cos( aS ), sin( aS ) ) * sqrt( fS / 20.0 ) * shadowRadius * texelSize, shadowCoord.z );
      }
      shadow /= 20.0;
    ` + c.slice(b);
  _sombras = true;
}

// ---------------------------------------------------------------------------------------------------------------------
// Material: se inyecta en un MeshStandardMaterial (el del mundo o el de un modelo)
// ---------------------------------------------------------------------------------------------------------------------
const RUIDO_D = /* glsl */ `
float dhash( vec3 p ) { p = fract( p * 0.3183099 + 0.1 ); p *= 17.0; return fract( p.x * p.y * p.z * ( p.x + p.y + p.z ) ); }
float druido( vec3 x ) {
  vec3 i = floor( x ), f = fract( x ); f = f * f * ( 3.0 - 2.0 * f );
  return mix( mix( mix( dhash( i ), dhash( i + vec3( 1, 0, 0 ) ), f.x ), mix( dhash( i + vec3( 0, 1, 0 ) ), dhash( i + vec3( 1, 1, 0 ) ), f.x ), f.y ),
              mix( mix( dhash( i + vec3( 0, 0, 1 ) ), dhash( i + vec3( 1, 0, 1 ) ), f.x ), mix( dhash( i + vec3( 0, 1, 1 ) ), dhash( i + vec3( 1, 1, 1 ) ), f.x ), f.y ), f.z );
}
float dfbm( vec3 p ) { return 0.55 * druido( p ) + 0.3 * druido( p * 2.03 + 1.7 ) + 0.15 * druido( p * 4.1 + 3.1 ); }
`;

function cambia(t, de, a) { if (!t.includes(de)) throw new Error('detalle.js: el shader de three ha cambiado; falta ' + de); return t.replace(de, a); }

/**
 * Añade el detalle a un material. `o`: { manto: 0..1 (cuánto manto le cae a esta pieza), desgaste: 0..1 (regueros y
 * manchas), grano: 0..1 (relieve fino), viento: bool }. Se encadena con el onBeforeCompile que ya tenga.
 */
export function conDetalle(m, o = {}) {
  const d = { manto: 1, desgaste: 0.6, grano: 0.6, viento: false, suelo: 0, ...o };
  const previo = Object.prototype.hasOwnProperty.call(m, 'onBeforeCompile') ? m.onBeforeCompile : null, clave = Object.prototype.hasOwnProperty.call(m, 'customProgramCacheKey') ? m.customProgramCacheKey.bind(m) : () => 'std';
  const u = { dManto: { value: d.manto }, dDesgaste: { value: d.desgaste }, dGrano: { value: d.grano } };
  m.userData.detalle = d; m.userData.uDetalle = u; m.userData.sinDetalle = previo;
  m.onBeforeCompile = (sh, r) => {
    if (previo) previo.call(m, sh, r);
    Object.assign(sh.uniforms, UD, u);
    let v = sh.vertexShader, f = sh.fragmentShader;
    v = cambia(v, '#include <common>', '#include <common>\nvarying vec3 dLocal;\nvarying float dAltura;\nuniform float uTiempo;\nuniform float uViento;');
    // coordenadas de la PIEZA (en metros): la suciedad va pegada a ella y no resbala cuando se mueve
    v = cambia(v, '#include <begin_vertex>', `#include <begin_vertex>
      dLocal = transformed * vec3( length( modelMatrix[0].xyz ), length( modelMatrix[1].xyz ), length( modelMatrix[2].xyz ) );
      #ifdef USE_INSTANCING
      dLocal += instanceMatrix[3].xyz;
      #endif`);
    if (d.viento) v = cambia(v, '#include <project_vertex>', `
      {
        #ifdef USE_INSTANCING
        vec3 dSitio = ( instanceMatrix * vec4( 0.0, 0.0, 0.0, 1.0 ) ).xyz;
        #else
        vec3 dSitio = modelMatrix[3].xyz;
        #endif
        float dAlto = max( position.y, 0.0 );
        float dF = dot( dSitio.xz, vec2( 0.31, 0.23 ) );
        float dR = sin( uTiempo * 1.7 - dF * 2.0 ) * 0.6 + sin( uTiempo * 3.9 + dF * 7.0 + position.x * 3.0 ) * 0.25 + 0.35;
        transformed.x += dR * uViento * 0.22 * pow( dAlto, 1.4 );
        transformed.z += dR * uViento * 0.08 * pow( dAlto, 1.4 );
      }
      #include <project_vertex>`);
    v = cambia(v, '#include <worldpos_vertex>', `#include <worldpos_vertex>
      { vec4 dw = vec4( transformed, 1.0 );
      #ifdef USE_INSTANCING
      dw = instanceMatrix * dw;
      #endif
      dAltura = ( modelMatrix * dw ).y; }`);
    f = cambia(f, '#include <common>', `#include <common>
      varying vec3 dLocal; varying float dAltura;
      uniform float uManto; uniform vec3 uMantoColor; uniform float uBarro; uniform vec3 uBarroColor; uniform float uBarroAlto;
      uniform float dManto; uniform float dDesgaste; uniform float dGrano; uniform vec3 uSolD; uniform float uCopos;
      #define d_SUELO ${(d.suelo || 0).toFixed(1)}
      ${RUIDO_D}`);
    f = cambia(f, '#include <normal_fragment_maps>', `#include <normal_fragment_maps>
      {
        float dLejos = 1.0 - smoothstep( 8.0, 40.0, vViewPosition.z );
        // grano: un relieve fino que coge la luz
        float dH = ( druido( dLocal * 26.0 ) * 0.6 + druido( dLocal * 9.0 ) * 1.6 ) * 0.0045 * dGrano * dLejos;
        if ( d_SUELO > 0.5 ) dH += ( dfbm( dLocal * vec3( 2.2, 2.2, 3.4 ) ) * 0.05 + druido( dLocal * 7.0 ) * 0.012 ) * ( 0.4 + 0.6 * uCopos ) * dLejos;      // ondas y grumos del suelo
        vec3 dSx = dFdx( -vViewPosition ), dSy = dFdy( -vViewPosition );
        vec3 dR1 = cross( dSy, normal ), dR2 = cross( normal, dSx );
        float dDet = dot( dSx, dR1 );
        vec3 dGrad = sign( dDet ) * ( dFdx( dH ) * dR1 + dFdy( dH ) * dR2 );
        vec3 dArriba = inverseTransformDirection( normal, viewMatrix );
        normal = normalize( abs( dDet ) * normal - dGrad + normal * 1e-9 );
        // regueros verticales en las paredes, y manchas
        float dPared = 1.0 - smoothstep( 0.35, 0.75, abs( dArriba.y ) );
        float dReg = smoothstep( 0.52, 0.8, dfbm( vec3( dLocal.x * 7.0, dLocal.y * 0.7, dLocal.z * 7.0 ) ) );
        float dMan = smoothstep( 0.5, 0.78, dfbm( dLocal * 1.7 + 11.0 ) );
        diffuseColor.rgb *= 1.0 - dDesgaste * ( 0.34 * dReg * dPared + 0.2 * dMan );
        diffuseColor.rgb = mix( diffuseColor.rgb, diffuseColor.rgb * vec3( 1.12, 1.03, 0.9 ) + 0.02, dDesgaste * 0.5 * smoothstep( 0.55, 0.9, dArriba.y ) );
        roughnessFactor = clamp( roughnessFactor + dDesgaste * ( 0.16 * dMan - 0.1 * dReg ), 0.05, 1.0 );
        // barro (o nieve pegada) en los bajos
        float dB = uBarro * dManto * ( 1.0 - smoothstep( 0.0, uBarroAlto, dAltura + ( dfbm( dLocal * 3.0 ) - 0.5 ) * uBarroAlto * 1.1 ) );
        diffuseColor.rgb = mix( diffuseColor.rgb, uBarroColor, clamp( dB, 0.0, 0.85 ) );
        // el manto: se posa en lo que mira hacia arriba, con el borde roto
        float dN = dfbm( dLocal * 2.3 + 4.0 ) * 0.7 + druido( dLocal * 13.0 ) * 0.3;
        float dM = smoothstep( 0.42, 0.58, dArriba.y + ( dN - 0.5 ) * 0.75 - ( 1.0 - uManto * dManto ) * 0.9 ) * step( 0.001, uManto * dManto );
        diffuseColor.rgb = mix( diffuseColor.rgb, uMantoColor * ( 0.93 + 0.09 * dN ), dM );
        roughnessFactor = mix( roughnessFactor, 0.92, max( dM, dB * 0.8 ) );
        // la nieve brilla: cristales sueltos que se encienden y se apagan al moverse la cámara
        float dNev = uCopos * max( dM, d_SUELO );
        if ( dNev > 0.01 && vViewPosition.z < 11.0 ) {
          vec3 dC = floor( dLocal * 95.0 ); float dA = dhash( dC );
          vec3 dCr = normalize( vec3( dhash( dC + 3.1 ), dhash( dC + 7.7 ), dhash( dC + 1.9 ) ) - 0.5 + dArriba * 0.6 );
          vec3 dMit = normalize( inverseTransformDirection( normalize( vViewPosition ), viewMatrix ) + uSolD );
          float dPu = smoothstep( 0.42, 0.2, length( fract( dLocal * 95.0 ) - 0.5 ) );
          totalEmissiveRadiance += vec3( 1.0, 1.02, 1.1 ) * 2.6 * dNev * step( 0.78, dA ) * dPu * smoothstep( 0.9, 0.985, dot( dCr, dMit ) ) * ( 1.0 - smoothstep( 5.0, 11.0, vViewPosition.z ) );
        }
        #ifdef STANDARD
        metalnessFactor *= 1.0 - max( dM, dB );
        #endif
      }`);
    sh.vertexShader = v; sh.fragmentShader = f;
  };
  m.customProgramCacheKey = () => clave() + '|detalle-1' + (d.viento ? 'v' : '') + (d.suelo ? 's' : '');
  m.needsUpdate = true;
  return m;
}

const _copias = new Map();
/** Una pieza del kit con su propio manto, desgaste o viento (sus materiales son compartidos: se copian una vez por ajuste). */
export function ajustaDetalle(g, o) {
  const k = JSON.stringify(o);
  g.traverse((x) => {
    if (!x.isMesh || x.userData.fantasma) return;
    const uno = (m) => {
      if (!m.isMeshStandardMaterial) return m;
      const id = m.uuid + k; if (_copias.has(id)) return _copias.get(id);
      const base = m.userData.detalle || {}, c = m.clone();
      const orig = m.userData.sinDetalle, claveO = Object.prototype.hasOwnProperty.call(m, 'customProgramCacheKey') ? m.customProgramCacheKey().replace(/\|detalle-1v?s?$/, '') : 'std';
      delete c.onBeforeCompile; delete c.customProgramCacheKey;
      if (orig) { c.onBeforeCompile = orig; c.customProgramCacheKey = () => claveO; }
      c.userData = {};
      conDetalle(c, { ...base, ...o }); _copias.set(id, c); return c;
    };
    x.material = Array.isArray(x.material) ? x.material.map(uno) : uno(x.material);
  });
  return g;
}

// ---------------------------------------------------------------------------------------------------------------------
// Suelo con relieve
// ---------------------------------------------------------------------------------------------------------------------
function rejillaRuido(semilla) {
  const h = (i, j) => { let n = Math.imul(i, 374761393) ^ Math.imul(j, 668265263) ^ Math.imul(semilla | 0, 2147483647); n = Math.imul(n ^ (n >>> 13), 1274126177); return ((n ^ (n >>> 16)) >>> 0) / 4294967296; };
  return (x, z) => {
    const i = Math.floor(x), j = Math.floor(z); let a = x - i, b = z - j; a = a * a * (3 - 2 * a); b = b * b * (3 - 2 * b);
    return (h(i, j) * (1 - a) + h(i + 1, j) * a) * (1 - b) + (h(i, j + 1) * (1 - a) + h(i + 1, j + 1) * a) * b;
  };
}
function distTramo(px, pz, a, b) {
  const dx = b[0] - a[0], dz = b[1] - a[1], L2 = dx * dx + dz * dz || 1e-9;
  const k = limita(((px - a[0]) * dx + (pz - a[1]) * dz) / L2), L = Math.sqrt(L2);
  return { d: Math.hypot(px - a[0] - dx * k, pz - a[1] - dz * k), lado: ((px - a[0]) * dz - (pz - a[1]) * dx) / L, s: k * L };
}

/**
 * El relieve de un suelo. Opciones: `alto` (m, montículos; 0,35), `libre: [[x, z, r]...]` (círculos llanos donde se apoya
 * lo que importa; por defecto uno de 7 m en el centro), `colinas` (m, lomas a partir de `lejos`), `rodadas: [{ puntos:
 * [[x, z]...], via: 2.4, ancho: 0.45, hondo: 0.13 }]`, `huellas: [{ puntos, hondo }]`, `semilla`.
 * Devuelve { altura(x, z), marca(x, z) } (marca: 0 llano, 1 pisado).
 */
export function crearRelieve(o = {}) {
  const c = { alto: 0.35, libre: [[0, 0, 7]], colinas: 5, lejos: 45, rodadas: [], huellas: [], semilla: 1, ...o };
  const n1 = rejillaRuido(c.semilla), n2 = rejillaRuido(c.semilla + 7), n3 = rejillaRuido(c.semilla + 19);
  const rod = c.rodadas.map((r) => ({ via: 2.4, ancho: 0.45, hondo: 0.13, ...r })), hue = c.huellas.map((r) => ({ hondo: 0.07, paso: 0.62, ...r }));
  const tramos = (r, x, z) => { let m = null, s0 = 0; for (let i = 1; i < r.puntos.length; i++) { const q = distTramo(x, z, r.puntos[i - 1], r.puntos[i]); if (!m || q.d < m.d) m = { ...q, s: q.s + s0 }; s0 += Math.hypot(r.puntos[i][0] - r.puntos[i - 1][0], r.puntos[i][1] - r.puntos[i - 1][1]); } return m; };
  const pisado = (x, z) => {
    let h = 0, k = 0;
    for (const r of rod) {
      const q = tramos(r, x, z); if (!q || q.d > r.via) continue;
      const e = Math.abs(Math.abs(q.d) - r.via / 2), w = r.ancho / 2;
      const dentro = 1 - escalon(w * 0.75, w * 1.15, e), cresta = Math.max(0, 1 - Math.abs(e - w * 1.55) / (w * 0.6));
      // la marca de los eslabones
      const dib = dentro * (0.5 + 0.5 * Math.sin(q.s * 2 * Math.PI / 0.32));
      h += -r.hondo * dentro + r.hondo * 0.6 * cresta * cresta * (0.7 + 0.6 * n3(x * 3, z * 3)) + dib * r.hondo * 0.28;
      k = Math.max(k, dentro * (0.7 + 0.3 * dib));
    }
    for (const r of hue) {
      const q = tramos(r, x, z); if (!q || q.d > 0.5) continue;
      const i = Math.round(q.s / r.paso), ds = q.s - i * r.paso, dl = q.lado - (i % 2 ? 0.13 : -0.13);
      const e = Math.hypot(ds / 0.17, dl / 0.08), d = 1 - escalon(0.7, 1.15, e);
      h += -r.hondo * d + r.hondo * 0.3 * Math.max(0, 1 - Math.abs(e - 1.4) / 0.4); k = Math.max(k, d);
    }
    return [h, k];
  };
  const libre = (x, z) => { let k = 1; for (const [lx, lz, lr] of c.libre) k = Math.min(k, escalon(lr * 0.8, lr * 1.6, Math.hypot(x - lx, z - lz))); return k; };
  const altura = (x, z) => {
    const k = libre(x, z), D = Math.hypot(x, z);
    const m = (n1(x * 0.13, z * 0.13) * 0.65 + n2(x * 0.42, z * 0.42) * 0.35 - 0.42) * 2 * c.alto;
    const fino = (n3(x * 1.7, z * 1.7) - 0.5) * 0.05 * (c.alto > 0 ? 1 : 0);
    const loma = c.colinas * escalon(c.lejos, c.lejos * 3, D) * n2(x * 0.018 + 5, z * 0.018 + 3);
    return m * k + fino * (0.35 + 0.65 * k) + loma + pisado(x, z)[0];
  };
  return { altura, marca: (x, z) => pisado(x, z)[1], def: c };
}

/** La malla del relieve: densa cerca del centro y abierta hacia el horizonte. */
export function mallaRelieve(rel, { material, color = '#ffffff', metros = null, tam = 900, calidad = 'alta', pisadoColor = null }) {
  const N = calidad === 'baja' ? 300 : 440, R0 = rel.def.zona ?? 16, H = tam / 2;
  const eje = (i) => { const u = (i / N) * 2 - 1, a = Math.abs(u); return Math.sign(u) * (a < 0.62 ? (a / 0.62) * R0 : R0 + (H - R0) * Math.pow((a - 0.62) / 0.38, 3.2) + (a - 0.62) * 20 * (1 - (a - 0.62) / 0.38)); };
  const xs = Array.from({ length: N + 1 }, (_, i) => eje(i)), cen = rel.def.centro || [0, 0];
  const n = (N + 1) * (N + 1), pos = new Float32Array(n * 3), uv = new Float32Array(n * 2), col = new Float32Array(n * 3), emi = new Float32Array(n * 3), tid = new Float32Array(n).fill(1);
  const base = new THREE.Color(color), pis = pisadoColor ? new THREE.Color(pisadoColor) : base.clone().multiplyScalar(0.74), c = new THREE.Color();
  let k = 0;
  for (let j = 0; j <= N; j++) for (let i = 0; i <= N; i++, k++) {
    const x = xs[i] + cen[0], z = xs[j] + cen[1], y = rel.altura(x, z), m = rel.marca(x, z);
    pos.set([x, y, z], k * 3); uv.set(metros ? [x / metros[0], -z / metros[1]] : [x / 4, -z / 4], k * 2);
    const hondo = limita(0.95 + y * 0.45, 0.78, 1.06);
    c.copy(base).lerp(pis, m).multiplyScalar(hondo); col.set([c.r, c.g, c.b], k * 3);
  }
  const idx = new Uint32Array(N * N * 6); k = 0;
  for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) { const a = j * (N + 1) + i, b = a + 1, d = a + N + 1, e = d + 1; idx.set([a, d, b, b, d, e], k); k += 6; }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); g.setAttribute('color', new THREE.BufferAttribute(col, 3));
  g.setAttribute('emite', new THREE.BufferAttribute(emi, 3)); g.setAttribute('tid', new THREE.BufferAttribute(tid, 1)); g.setIndex(new THREE.BufferAttribute(idx, 1)); g.computeVertexNormals();
  const malla = new THREE.Mesh(g, material); malla.receiveShadow = true; malla.castShadow = false;
  return malla;
}

// ---------------------------------------------------------------------------------------------------------------------
// Ambiente: lo que flota en el aire
// ---------------------------------------------------------------------------------------------------------------------
const AIRES = {   // n, tamaño (m), velocidad (m/s), vaivén (m), color, alfa, caja [x, y, z]
  nieve: { n: 1500, tam: 0.045, vel: [0.35, -0.95, 0.1], vaiven: 0.25, color: '#ffffff', alfa: 0.95, caja: [26, 14, 26] },
  ventisca: { n: 2600, tam: 0.04, vel: [3.6, -1.3, 0.4], vaiven: 0.3, color: '#ffffff', alfa: 0.8, caja: [26, 14, 26] },
  polvo: { n: 420, tam: 0.022, vel: [0.12, 0.03, 0.05], vaiven: 0.35, color: '#fff0cf', alfa: 0.6, caja: [16, 8, 16] },
  ceniza: { n: 500, tam: 0.035, vel: [0.3, -0.3, 0.05], vaiven: 0.5, color: '#4a4744', alfa: 0.8, caja: [20, 12, 20] },
  polen: { n: 300, tam: 0.03, vel: [0.25, 0.05, 0.08], vaiven: 0.5, color: '#fffbe0', alfa: 0.75, caja: [18, 8, 18] },
  pavesas: { n: 160, tam: 0.03, vel: [0.3, 0.9, 0.05], vaiven: 0.5, color: '#ff9a3c', alfa: 1, caja: [16, 9, 16], brilla: 3 },
};
export const NOMBRES_AIRE = Object.keys(AIRES);

export class Aire {
  constructor(def) {
    const d = typeof def === 'string' ? { tipo: def } : def, b = AIRES[d.tipo];
    if (!b) throw new Error(`ambiente desconocido: «${d.tipo}» (${NOMBRES_AIRE.join(', ')})`);
    const o = { ...b, ...d, n: Math.round((d.n ?? b.n) * (d.densidad ?? 1)) }, r = azar(d.semilla ?? 5);
    const p = new Float32Array(o.n * 3), q = new Float32Array(o.n * 2);
    for (let i = 0; i < o.n; i++) { p.set([r(), r(), r()], i * 3); q.set([r() * 6.283, 0.55 + r() * 0.9], i * 2); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(p, 3)); g.setAttribute('azar', new THREE.BufferAttribute(q, 2));
    this.mat = new THREE.ShaderMaterial({
      transparent: true, depthWrite: false,
      uniforms: { uT: { value: 0 }, uCaja: { value: new THREE.Vector3(...o.caja) }, uVel: { value: new THREE.Vector3(...o.vel) }, uVaiven: { value: o.vaiven }, uTam: { value: o.tam }, uColor: { value: new THREE.Color(o.color).multiplyScalar(o.brilla || 1) }, uAlfa: { value: o.alfa }, uPx: { value: 1920 }, uSuelo: { value: o.suelo ?? 0.02 } },
      vertexShader: /* glsl */ `
        attribute vec2 azar; uniform float uT; uniform vec3 uCaja; uniform vec3 uVel; uniform float uVaiven; uniform float uTam; uniform float uPx; uniform float uSuelo;
        varying float vA;
        void main() {
          vec3 p = position * uCaja + uVel * ( 0.7 + 0.6 * azar.y ) * uT;
          p.x += sin( uT * ( 0.7 + azar.y ) + azar.x ) * uVaiven; p.z += cos( uT * ( 0.5 + azar.y ) + azar.x * 1.7 ) * uVaiven;
          p = cameraPosition + ( fract( ( p - cameraPosition ) / uCaja + 0.5 ) - 0.5 ) * uCaja;
          vec4 mv = viewMatrix * vec4( p, 1.0 );
          float z = -mv.z;
          vec3 b = abs( p - cameraPosition ) / ( uCaja * 0.5 );
          vA = ( 1.0 - smoothstep( 0.75, 1.0, max( b.x, max( b.y, b.z ) ) ) ) * smoothstep( 0.6, 1.8, z ) * step( uSuelo, p.y );
          gl_Position = projectionMatrix * mv;
          float px = uTam * azar.y * projectionMatrix[1][1] * uPx * 0.5 / max( z, 0.1 );
          vA *= min( 1.0, px / 1.6 );
          gl_PointSize = clamp( px, 1.6, uPx * 0.02 );
        }`,
      fragmentShader: /* glsl */ `
        uniform vec3 uColor; uniform float uAlfa; varying float vA;
        void main() { float r = length( gl_PointCoord - 0.5 ) * 2.0; float a = ( 1.0 - smoothstep( 0.35, 1.0, r ) ) * uAlfa * vA; if ( a < 0.01 ) discard; gl_FragColor = vec4( uColor, a ); }`,
    });
    this.puntos = new THREE.Points(g, this.mat); this.puntos.frustumCulled = false; this.puntos.renderOrder = 40; this.puntos.name = 'aire:' + d.tipo;
    this.puntos.raycast = () => {};
  }
  poner(t, alto) { this.mat.uniforms.uT.value = t; this.mat.uniforms.uPx.value = alto; }
}
