// Kit · mundo «detalle»: el mar de verdad. Olas con cuerpo (Gerstner), crestas de espuma, destellos del sol y ondas donde algo
// cae. Refleja el cielo del plató. Todo función pura del tiempo, y lo que flota puede preguntar dónde está el agua.
import * as THREE from '../src/tres.js';
import { registrar } from '../src/registro.js';
import { UNI, CAPA } from '../src/materiales.js';

// dirección (grados), largo de onda (m) y parte de la altura de cada tren de olas
const TRENES = [[12, 23, 0.36], [-28, 14.5, 0.24], [47, 9.1, 0.16], [-61, 5.7, 0.11], [83, 3.7, 0.075], [-9, 2.3, 0.055]];
const G = 9.81, MAX_ONDAS = 8;

registrar('oceano', { mundo: 'detalle', desc: 'Mar con olas de verdad (400 m a la redonda, y = 0 el nivel medio): crestas de espuma, brillo del sol y reflejo del cielo. Ponlo con `suelo: false`. `oleaje`: altura de las olas en metros de valle a cresta (0,2 un lago, 0,9 mar abierto, 2 temporal), `rumbo` (grados: hacia dónde van), `color` y `claro` (el fondo y la luz que atraviesa la cresta), `espuma` 0..1. **Lo que flota**: en `alFotograma`, `const a = piezas.mar.userData.agua(x, z, t)` da `{ y, gira: [rx, 0, rz] }`. **Lo que cae**: `piezas.mar.userData.ondas([{ en: [x, z], t: 2.1, fuerza: 1 }], t)` abre anillos desde ese instante (y encima, la partícula `salpicadura`, en el mismo sitio y momento). `estela: { en: [x, z], rumbo, largo, ancho }` en esa misma llamada pinta la espuma que deja un barco.', op: { oleaje: 0.8, rumbo: 0, color: '#075a8c', claro: '#37c6c2', espuma: 0.6, velocidad: 1, zona: 26 } }, (o) => {
  const g = new THREE.Group(), N = 300, R = 420, z0 = o.zona;
  // rejilla: apretada cerca (de 15 cm a medio metro) y ancha lejos
  const pos = new Float32Array((N + 1) * (N + 1) * 3), idx = new Uint32Array(N * N * 6), lejos = (u) => { const a = Math.abs(u); return Math.sign(u) * (a * z0 + Math.pow(a, 5) * (R - z0)); };
  for (let i = 0; i <= N; i++) for (let j = 0; j <= N; j++) { const k = (i * (N + 1) + j) * 3; pos[k] = lejos((j / N) * 2 - 1); pos[k + 2] = lejos((i / N) * 2 - 1); }
  let q = 0; for (let i = 0; i < N; i++) for (let j = 0; j < N; j++) { const a = i * (N + 1) + j, b = a + 1, c = a + N + 1, d = c + 1; idx.set([a, c, b, b, c, d], q); q += 6; }
  const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(pos, 3)); geo.setAttribute('normal', new THREE.BufferAttribute(new Float32Array(pos.length).map((_, i) => (i % 3 === 1 ? 1 : 0)), 3)); geo.setIndex(new THREE.BufferAttribute(idx, 1));
  const ondas = TRENES.map(([gr, L, p]) => { const a = ((gr + o.rumbo) * Math.PI) / 180, k = (2 * Math.PI) / L; return { dx: Math.cos(a), dz: -Math.sin(a), k, w: Math.sqrt(G * k) * o.velocidad, A: (p * o.oleaje) / 2 }; });
  const U = { uT: { value: 0 }, uSol: UNI.uSolDir, uHondo: { value: new THREE.Color(o.color) }, uAire: { value: new THREE.Color('#ffffff') }, uClaro: { value: new THREE.Color(o.claro) }, uEspuma: { value: o.espuma }, uAlto: { value: Math.max(0.05, o.oleaje) },
    uOla: { value: ondas.map((w) => new THREE.Vector4(w.dx, w.dz, w.k, w.w)) }, uAmp: { value: ondas.map((w) => w.A) }, uAnillo: { value: Array.from({ length: MAX_ONDAS }, () => new THREE.Vector4(0, 0, -99, 0)) }, uEstela: { value: new THREE.Vector4(0, 0, 0, 0) }, uEstelaTam: { value: new THREE.Vector2(0, 1) } };
  const m = new THREE.MeshStandardMaterial({ color: '#ffffff', roughness: 0.16, metalness: 0, envMapIntensity: 0.95 });
  const COMUN = `
uniform float uT; uniform vec4 uOla[6]; uniform float uAmp[6]; uniform vec4 uAnillo[${MAX_ONDAS}]; varying vec3 vAgua; varying float vCresta;
vec3 oleaje( vec2 p, out vec3 n, out float cresta ) {
  vec3 d = vec3( 0.0 ); vec3 nn = vec3( 0.0, 1.0, 0.0 ); cresta = 0.0; float cerca = 1.0 - smoothstep( 120.0, 330.0, length( p ) );
  for ( int i = 0; i < 6; i++ ) { vec4 w = uOla[ i ]; float A = uAmp[ i ] * mix( 0.25, 1.0, cerca ), f = w.z * dot( w.xy, p ) - w.w * uT + float( i ) * 1.7, S = sin( f ), C = cos( f ), q = min( 0.78 / ( w.z * max( A, 1e-4 ) * 6.0 ), 1.9 );
    d.xz += q * A * w.xy * C; d.y += A * S; nn.xz -= w.xy * w.z * A * C; nn.y -= q * w.z * A * S; cresta += q * w.z * A * S; }
  for ( int i = 0; i < ${MAX_ONDAS}; i++ ) { vec4 r = uAnillo[ i ]; float s = uT - r.z; if ( r.w <= 0.0 || s < 0.0 || s > 5.0 ) continue; vec2 e = p - r.xy; float D = length( e ) + 1e-3, fr = 0.4 + s * 3.1, x = D - fr, am = r.w * 0.34 * exp( - x * x * 0.55 ) * exp( - s * 0.75 ) / ( 0.6 + 0.16 * D );
    float F = x * 3.6; d.y += am * cos( F ); nn.xz += normalize( e ) * am * 3.6 * sin( F ); cresta += am * 1.3 * max( cos( F ), 0.0 ); }
  n = normalize( nn ); return d;
}
float h2( vec2 p ) { vec3 q = fract( vec3( p.xyx ) * 0.1031 ); q += dot( q, q.yzx + 33.33 ); return fract( ( q.x + q.y ) * q.z ); }
float n2( vec2 p ) { vec2 i = floor( p ), f = fract( p ); f = f * f * ( 3.0 - 2.0 * f ); return mix( mix( h2( i ), h2( i + vec2( 1, 0 ) ), f.x ), mix( h2( i + vec2( 0, 1 ) ), h2( i + vec2( 1, 1 ) ), f.x ), f.y ); }
`;
  m.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, U);
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\n' + COMUN)
      .replace('#include <beginnormal_vertex>', 'vec3 nOla; float cr; vec3 dOla = oleaje( position.xz, nOla, cr ); vec3 objectNormal = nOla; vCresta = cr;')
      .replace('#include <begin_vertex>', 'vec3 transformed = position + dOla; vAgua = vec3( position.x, dOla.y, position.z );');
    // el reflejo, siempre del cielo: la cara de atrás de una ola miraría al suelo del entorno y saldrían rayas grises
    const EN = THREE.ShaderChunk.envmap_physical_pars_fragment, FI = 'reflectVec = inverseTransformDirection( reflectVec, viewMatrix );';
    if (!EN.includes(FI)) throw new Error('oceano: no encuentro el reflejo en el shader de three');
    s.fragmentShader = s.fragmentShader.replace('#include <envmap_physical_pars_fragment>', EN.replace(FI, FI + ' reflectVec = normalize( vec3( reflectVec.x, abs( reflectVec.y ) + 0.05, reflectVec.z ) );'));
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\n' + COMUN + `
uniform vec3 uSol, uHondo, uClaro, uAire; uniform float uEspuma, uAlto; uniform vec4 uEstela; uniform vec2 uEstelaTam;
// encaje de espuma: celdas redondas cuyo borde es la red
float celdas( vec2 p ) { vec2 i = floor( p ), f = fract( p ); float a = 9.0, b = 9.0; for ( int y = -1; y <= 1; y++ ) for ( int x = -1; x <= 1; x++ ) { vec2 g = vec2( float( x ), float( y ) ), o = vec2( h2( i + g ), h2( i + g + 17.3 ) ); o = 0.5 + 0.42 * sin( uT * 0.7 + 6.283 * o ); float d = length( g + o - f ); if ( d < a ) { b = a; a = d; } else if ( d < b ) b = d; } return b - a; }`)
      .replace('#include <normal_fragment_begin>', `#include <normal_fragment_begin>
  vec3 nG; float crG; oleaje( vAgua.xz, nG, crG ); float dist = length( vViewPosition ), fino = 1.0 - smoothstep( 14.0, 90.0, dist );
  vec2 rz = vec2( n2( vAgua.xz * 2.1 + uT * vec2( 0.7, 0.35 ) ) - n2( vAgua.xz * 2.1 + vec2( 0.45, 0.0 ) + uT * vec2( 0.7, 0.35 ) ), n2( vAgua.xz * 2.1 - uT * vec2( 0.3, 0.6 ) + 9.0 ) - n2( vAgua.xz * 2.1 + vec2( 0.0, 0.45 ) - uT * vec2( 0.3, 0.6 ) + 9.0 ) );
  nG = normalize( nG + vec3( rz.x, 0.0, rz.y ) * mix( 0.12, 0.34, fino ) ); normal = normalize( ( viewMatrix * vec4( nG, 0.0 ) ).xyz );`)
      .replace('#include <color_fragment>', `#include <color_fragment>
  vec3 vista = normalize( cameraPosition - vAgua ); float alt = clamp( vAgua.y / uAlto + 0.5, 0.0, 1.0 );
  // dentro de la ola: hondo en el valle, claro donde la luz atraviesa la cresta; en dos o tres tonos, como pintado
  float claro = smoothstep( 0.42, 0.95, alt + 0.14 * ( n2( vAgua.xz * 0.9 ) - 0.5 ) ); claro = mix( claro, floor( claro * 3.0 + 0.5 ) / 3.0, 0.5 );
  vec3 tinte = mix( vec3( 1.0 ), uAire / max( max( uAire.r, uAire.g ), max( uAire.b, 1e-3 ) ), 0.8 );      // el agua se tiñe del aire del plató
  vec3 agua = mix( uHondo, uClaro, claro * 0.62 ) * tinte;
  float zE = 0.0; if ( uEstelaTam.x > 0.0 ) { vec2 e = vAgua.xz - uEstela.xy; float l = dot( e, -uEstela.zw ), a = abs( dot( e, vec2( -uEstela.w, uEstela.z ) ) ), k = clamp( l / uEstelaTam.x, 0.0, 1.0 ), an = uEstelaTam.y * ( 0.5 + 1.6 * k ); zE = step( 0.0, l ) * step( l, uEstelaTam.x ) * ( 1.0 - k ) * ( smoothstep( an, an * 0.55, a ) * 0.62 + 0.8 * smoothstep( an * 0.28, 0.0, abs( a - an * 0.86 ) ) ); }
  float red = celdas( vAgua.xz * 0.95 + 0.25 * vec2( n2( vAgua.xz * 1.7 ), n2( vAgua.xz * 1.7 + 5.0 ) ) ), red2 = celdas( vAgua.xz * 2.3 + 3.0 );
  float cuanta = clamp( smoothstep( 0.30, 0.86, vCresta * 1.15 + 0.24 * ( n2( vAgua.xz * 0.35 + uT * 0.12 ) - 0.42 ) ) * uEspuma * 1.7 + zE, 0.0, 1.25 );
  float espuma = clamp( smoothstep( 0.30 * cuanta + 0.02, 0.0, red - 0.10 * cuanta ) * step( 0.04, cuanta ) + smoothstep( 0.62, 1.05, cuanta ) * ( 0.55 + 0.45 * smoothstep( 0.35, 0.05, red2 ) ), 0.0, 1.0 ) * smoothstep( 0.03, 0.28, cuanta );
  diffuseColor.rgb = mix( agua, vec3( 0.95, 0.985, 1.0 ), espuma );`)
      .replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\n roughnessFactor = mix( mix( 0.12, 0.3, smoothstep( 20.0, 160.0, length( vViewPosition ) ) ), 0.95, espuma );')
      .replace('#include <lights_fragment_maps>', '#include <lights_fragment_maps>\n radiance *= mix( vec3( 1.0 ), tinte * tinte * 1.15, 1.0 - espuma );')
      .replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>
  // la cresta encendida a contraluz y los destellos del sol, gordos y pocos
  vec3 sol = normalize( uSol ); float contra = pow( clamp( dot( vista, - normalize( vec3( sol.x, 0.12, sol.z ) ) ), 0.0, 1.0 ), 2.0 );
  totalEmissiveRadiance += uClaro * tinte * ( 0.05 + 0.5 * contra ) * claro * ( 1.0 - espuma );
  vec3 h = normalize( sol + vista ); float br = pow( clamp( dot( nG, h ), 0.0, 1.0 ), 260.0 ), ch = step( 0.6, n2( vAgua.xz * 3.2 + uT * vec2( 1.3, -0.9 ) ) );
  totalEmissiveRadiance += vec3( 1.0, 0.95, 0.82 ) * smoothstep( 0.25, 0.6, br ) * ch * 1.7 * ( 1.0 - espuma );`);
  };
  m.customProgramCacheKey = () => 'oceano-1';
  const malla = new THREE.Mesh(geo, m); malla.receiveShadow = true; malla.castShadow = false; malla.frustumCulled = false; malla.layers.set(CAPA.SIN_TINTA); malla.userData.fantasma = true; g.add(malla);
  g.userData.partes = {}; g.userData.anima = [(t) => { U.uT.value = t; let e = g; while (e.parent) e = e.parent; if (e.fog) U.uAire.value.copy(e.fog.color); for (const r of U.uAnillo.value) r.set(0, 0, -99, 0); U.uEstelaTam.value.set(0, 1); }];
  /** Altura e inclinación del agua en (x, z) a los `t` segundos. `largo`: lo que mide lo que flota (un barco grande no sigue las olas pequeñas). */
  g.userData.agua = (x, z, t, largo = 2) => {
    let y = 0, sx = 0, sz = 0;
    ondas.forEach((w, i) => { const f = w.k * (w.dx * x + w.dz * z) - w.w * t + i * 1.7, a = w.A * Math.min(1, (2 * Math.PI) / w.k / (largo * 1.6)); y += a * Math.sin(f); sx += w.dx * w.k * a * Math.cos(f); sz += w.dz * w.k * a * Math.cos(f); });
    return { y, gira: [(Math.atan(sz) * 180) / Math.PI, 0, (-Math.atan(sx) * -180) / Math.PI] };
  };
  g.userData.ondas = (lista = [], t, { estela = null } = {}) => {
    U.uAnillo.value.forEach((v, i) => { const e = lista[i]; if (e) v.set(e.en[0], e.en[1], e.t, e.fuerza ?? 1); else v.set(0, 0, -99, 0); });
    if (estela) { const a = ((estela.rumbo ?? 0) * Math.PI) / 180; U.uEstela.value.set(estela.en[0], estela.en[1], Math.cos(a), -Math.sin(a)); U.uEstelaTam.value.set(estela.largo ?? 14, estela.ancho ?? 1.6); }
  };
  return g;
});
