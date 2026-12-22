// Explosión de dibujo con volumen: bolas macizas que ruedan (de blanco a naranja y a humo), una columna de tierra, terrones que
// vuelan y caen, un anillo de polvo a ras de suelo y un destello. Todo función pura del tiempo; la pinta `Particulas`.
import * as THREE from './tres.js';
import { UNI, CAPA } from './materiales.js';
import { ruido1, limita } from './util.js';

const MAX = 420;
const VERT = /* glsl */ `
attribute vec3 iPos; attribute vec4 iTam; attribute vec4 iCol; attribute vec3 iGiro;   // iTam: x radio, y calor, z semilla, w bultos · iCol: color y disuelve
varying vec3 vN; varying vec3 vP; varying vec4 vC; varying float vCalor; varying float vVista; varying float vBulto;
float h3( vec3 p ) { p = fract( p * 0.3183099 + 0.1 ); p *= 17.0; return fract( p.x * p.y * p.z * ( p.x + p.y + p.z ) ); }
float r3( vec3 x ) { vec3 i = floor( x ), f = fract( x ); f = f * f * ( 3.0 - 2.0 * f );
  return mix( mix( mix( h3( i ), h3( i + vec3( 1, 0, 0 ) ), f.x ), mix( h3( i + vec3( 0, 1, 0 ) ), h3( i + vec3( 1, 1, 0 ) ), f.x ), f.y ), mix( mix( h3( i + vec3( 0, 0, 1 ) ), h3( i + vec3( 1, 0, 1 ) ), f.x ), mix( h3( i + vec3( 0, 1, 1 ) ), h3( i + vec3( 1, 1, 1 ) ), f.x ), f.y ), f.z ); }
mat3 giro( vec3 a ) { vec3 c = cos( a ), s = sin( a ); return mat3( c.y, 0, -s.y, 0, 1, 0, s.y, 0, c.y ) * mat3( 1, 0, 0, 0, c.x, s.x, 0, -s.x, c.x ) * mat3( c.z, s.z, 0, -s.z, c.z, 0, 0, 0, 1 ); }
float forma( vec3 d ) { float m = 0.0; for ( int i = 0; i < 9; i++ ) { float k = float( i ); vec3 c = normalize( vec3( h3( vec3( k, iTam.z, 1.3 ) ), h3( vec3( k, iTam.z, 5.1 ) ), h3( vec3( k, iTam.z, 9.7 ) ) ) - 0.5 ); float q = clamp( ( dot( d, c ) - 0.52 ) / 0.48, 0.0, 1.0 ); m = max( m, sqrt( q ) * ( 0.65 + 0.35 * h3( vec3( k, iTam.z, 3.3 ) ) ) ); } return 1.0 + iTam.w * ( m * 0.42 - 0.24 + 0.1 * r3( d * 3.6 + iTam.z ) ); }
void main() {
  mat3 g = giro( iGiro ); vec3 d = normalize( position ), t1 = normalize( cross( d, abs( d.y ) < 0.9 ? vec3( 0, 1, 0 ) : vec3( 1, 0, 0 ) ) ), t2 = cross( d, t1 ); float e = 0.12;
  float f0 = forma( d ); vec3 p0 = d * f0, p1 = normalize( d + t1 * e ) * forma( normalize( d + t1 * e ) ), p2 = normalize( d + t2 * e ) * forma( normalize( d + t2 * e ) );
  vec3 n = normalize( cross( p1 - p0, p2 - p0 ) ); if ( dot( n, d ) < 0.0 ) n = -n;
  vN = g * n; vP = iPos + g * p0 * iTam.x; vC = iCol; vCalor = iTam.y; vBulto = f0;
  vVista = dot( normalize( cameraPosition - vP ), vN );
  gl_Position = projectionMatrix * viewMatrix * vec4( vP, 1.0 );
}`;
const FRAG = /* glsl */ `
uniform vec3 uSolDir; uniform vec3 uNiebla; uniform vec3 uLuz; uniform vec3 uSombra;
varying vec3 vN; varying vec3 vP; varying vec4 vC; varying float vCalor; varying float vVista; varying float vBulto;
float h3( vec3 p ) { p = fract( p * 0.3183099 + 0.1 ); p *= 17.0; return fract( p.x * p.y * p.z * ( p.x + p.y + p.z ) ); }
float r3( vec3 x ) { vec3 i = floor( x ), f = fract( x ); f = f * f * ( 3.0 - 2.0 * f );
  return mix( mix( mix( h3( i ), h3( i + vec3( 1, 0, 0 ) ), f.x ), mix( h3( i + vec3( 0, 1, 0 ) ), h3( i + vec3( 1, 1, 0 ) ), f.x ), f.y ), mix( mix( h3( i + vec3( 0, 0, 1 ) ), h3( i + vec3( 1, 0, 1 ) ), f.x ), mix( h3( i + vec3( 0, 1, 1 ) ), h3( i + vec3( 1, 1, 1 ) ), f.x ), f.y ), f.z ); }
void main() {
  vec3 n = normalize( vN );
  if ( vC.a > 0.001 && 0.65 * r3( vP * 5.0 ) + 0.35 * r3( vP * 11.0 ) + 0.25 * clamp( vVista, 0.0, 1.0 ) < vC.a * 1.25 ) discard;   // se deshace a jirones
  float l = dot( n, normalize( uSolDir ) );
  float k = 0.6 * smoothstep( -0.18, 0.1, l ) + 0.4 * smoothstep( 0.3, 0.62, l );
  vec3 c = vC.rgb * mix( uSombra, uLuz, k ) * ( 0.86 + 0.2 * n.y );
  c *= mix( 0.72, 1.06, smoothstep( 0.78, 1.02, vBulto ) );                             // los pliegues, más oscuros
  // el fuego: blanco donde mira hacia aquí, naranja en los bordes y rojo en los pliegues, y se apaga por las crestas
  float q = clamp( vCalor * 1.5 - 0.5 + ( 1.0 - smoothstep( 0.76, 1.0, vBulto ) ) * 0.75 * step( 0.02, vCalor ), 0.0, 1.0 ) * step( 0.004, vCalor );
  vec3 f = mix( vec3( 0.95, 0.1, 0.015 ), vec3( 1.5, 0.42, 0.03 ), smoothstep( 0.05, 0.5, vCalor ) ); f = mix( f, vec3( 1.7, 1.05, 0.16 ), smoothstep( 0.4, 0.95, vCalor * ( 0.5 + 0.55 * clamp( vVista, 0.0, 1.0 ) ) ) ); f = mix( f, vec3( 2.2, 1.9, 1.1 ), smoothstep( 0.92, 1.0, vCalor ) * clamp( vVista, 0.0, 1.0 ) );
  gl_FragColor = vec4( mix( c, f, smoothstep( 0.0, 0.5, q ) ), 1.0 );
}`;

const _c = new THREE.Color();
/** Cómo se va una bola: aguanta y luego se encoge redonda, sin romperse. */
const encoge = (k, desde) => { const x = limita((k - desde) / (1 - desde)); return Math.sqrt(Math.max(0, 1 - x * x)); };
export class Explosiones {
  constructor() {
    const g = new THREE.InstancedBufferGeometry(), b = new THREE.IcosahedronGeometry(1, 9); g.setAttribute('position', b.attributes.position); if (b.index) g.setIndex(b.index);
    const at = (n) => { const a = new THREE.InstancedBufferAttribute(new Float32Array(MAX * n), n); a.setUsage(THREE.DynamicDrawUsage); return a; };
    this.a = { iPos: at(3), iTam: at(4), iCol: at(4), iGiro: at(3) }; for (const k in this.a) g.setAttribute(k, this.a[k]);
    this.mat = new THREE.ShaderMaterial({ vertexShader: VERT, fragmentShader: FRAG, side: THREE.DoubleSide, uniforms: { uSolDir: UNI.uSolDir, uNiebla: { value: new THREE.Color('#c9d6e4') }, uLuz: { value: new THREE.Color(1.75, 1.62, 1.42) }, uSombra: { value: new THREE.Color(0.42, 0.46, 0.6) } } });
    this.malla = new THREE.Mesh(g, this.mat); this.malla.frustumCulled = false; this.malla.layers.set(CAPA.SIN_TINTA); this.malla.visible = false; this.n = 0; this.nl = 0; this.laminas = [];
  }
  empieza() { this.n = 0; this.nl = 0; }
  _pon(x, y, z, r, calor, sem, bultos, color, deshace, gx = 0, gy = 0, gz = 0) {
    if (this.n >= MAX || r <= 0.002) return; const i = this.n++; _c.set(color);
    this.a.iPos.setXYZ(i, x, y, z); this.a.iTam.setXYZW(i, r, calor, sem, bultos); this.a.iCol.setXYZW(i, _c.r, _c.g, _c.b, deshace); this.a.iGiro.setXYZ(i, gx, gy, gz);
  }
  /** Una explosión `e` ({ en, escala, tierra, humo, fuego, semilla }) a los `s` segundos de estallar. `luz(x, y, z, tam, color, alfa)` pinta el resplandor y `nube(…, giro)` el polvo blando. */
  pinta(e, s, luz, nube) {
    const S = e.escala, o = e.en, R = (i, k) => ruido1(i + e.semilla * 37, k), vida = 2.3 * Math.sqrt(S / 1.2 + 0.2);
    if (s < 0.16 && e.fuego > 0) { const k = s / 0.16; luz(o.x, o.y + S * 0.4, o.z, S * (3 + 5 * k), '#fff0c0', 1 - k); luz(o.x, o.y + S * 0.3, o.z, S * (1.2 + 2 * k), '#ffffff', 1 - k * k); }
    if (s < 0.6 && e.fuego > 0) luz(o.x, o.y + S * (0.4 + s), o.z, S * 5, '#ff8a2a', 0.34 * (1 - s / 0.6) * e.fuego);
    // bolas de fuego que se vuelven humo
    const nb = 52;
    for (let i = 0; i < nb; i++) {
      const v = vida * (0.62 + 0.38 * R(i, 6)), k = s / v; if (k >= 1) continue;
      const az = i * 2.39996 + R(i, 1), el = 0.12 + 1.35 * Math.pow(R(i, 2), 0.8), d = S * (0.22 + 0.9 * R(i, 3)) * (1 - Math.exp(-7 * s / Math.sqrt(S)));
      const x = o.x + Math.cos(az) * Math.cos(el) * d, z = o.z + Math.sin(az) * Math.cos(el) * d, y = o.y + S * 0.15 + Math.sin(el) * d * 1.15 + S * (0.75 * s + 0.12 * s * s) * (0.5 + 0.7 * R(i, 4));
      const r = S * (0.17 + 0.3 * Math.pow(R(i, 5), 1.3)) * (0.35 + 0.65 * (1 - Math.exp(-13 * s))) * (1 + 0.55 * k) * encoge(limita(k * 1.35), 0.3), calor = e.fuego * limita(1.25 - s / (0.5 + 0.6 * R(i, 7)));
      // al enfriarse, cada bola se deshace en humo blando: lo macizo mengua y la nube crece en su sitio (sin esto quedaban albóndigas)
      if (k > 0.3) { const h = (k - 0.3) / 0.7; nube(x, y, z, S * (0.75 + 1.0 * h) * (0.7 + 0.6 * R(i, 5)), i % 3 ? e.humo : e.humo2, 0.5 * Math.sin(Math.PI * Math.pow(h, 0.7)), i * 1.3 + s * 0.5); }
      this._pon(x, y, z, r, calor, i * 3.7 + e.semilla + s * 0.55, 0.95, i % 3 ? e.humo : e.humo2, 0, s * (0.7 * R(i, 8)), i, s * 0.5);
    }
    // la columna de tierra: chorros que suben muy deprisa y se abren
    for (let i = 0; i < 90; i++) {
      const nace = 0.012 * (i % 5), q = s - nace; if (q <= 0) continue;
      const az = i * 2.39996, ab = 0.1 + 0.34 * R(i, 11), v0 = Math.sqrt(S) * (4.6 + 5.2 * R(i, 12)), g = 9.8, y = v0 * q - (g / 2) * q * q, vv = (2 * v0) / g; if (q > vv * 0.96) continue;
      const r = S * (0.028 + 0.085 * Math.pow(R(i, 13), 2.2)) * (0.7 + 1.1 * Math.min(1, q * 1.7)) * encoge(q / vv, 0.3), x = o.x + Math.cos(az) * ab * v0 * q * 0.8, z = o.z + Math.sin(az) * ab * v0 * q * 0.8;
      this._pon(x, o.y + y, z, r, 0, i * 5.1, 1.0, i % 2 ? e.tierra : e.tierra2, 0, q * 3, i, q * 2);
    }
    // terrones: vuelan, caen y se quedan
    for (let i = 0; i < 44; i++) {
      const az = R(i, 21) * 6.283, h = Math.sqrt(S) * (1.2 + 3.6 * R(i, 22)), v0 = Math.sqrt(S) * (3 + 5.5 * R(i, 23)), g = 9.8, tf = (2 * v0) / g, q = Math.min(s, tf), rr = S * (0.022 + 0.05 * Math.pow(R(i, 24), 3));
      this._pon(o.x + Math.cos(az) * h * q, o.y + Math.max(rr * 0.4, v0 * q - (g / 2) * q * q), o.z + Math.sin(az) * h * q, rr, 0, i * 9.3, 1.5, i % 2 ? e.tierra : e.tierra2, 0, q * (6 + 9 * R(i, 25)), i, q * 7);
    }
    // el anillo de polvo que corre por el suelo y la neblina que queda: nubecillas blandas
    for (let i = 0; i < 46; i++) {
      const v = 1.7 * (0.7 + 0.5 * R(i, 31)), k = s / v; if (k >= 1) continue;
      const az = i * 2.39996 + R(i, 32), d = S * (0.3 + 2.7 * (1 - Math.pow(1 - k, 3.4)) * (0.72 + 0.4 * R(i, 33))), tam = S * (0.55 + 1.7 * Math.sqrt(k)) * (0.7 + 0.5 * R(i, 34));
      nube(o.x + Math.cos(az) * d, o.y + tam * 0.4, o.z + Math.sin(az) * d, tam, e.polvo, 0.8 * Math.pow(1 - k, 1.1) * limita((s - 0.05) * 3.2), i * 1.9 + s * 0.4);
    }
    for (let i = 0; i < 12; i++) {
      const k = (s - 0.35) / (vida * 1.25); if (k <= 0 || k >= 1) continue;
      const az = i * 2.39996, d = S * (0.3 + 0.8 * R(i, 41) + 0.5 * k), tam = S * (1.1 + 1.5 * k);
      nube(o.x + Math.cos(az) * d, o.y + S * (0.5 + 1.5 * R(i, 42) + 1.3 * k), o.z + Math.sin(az) * d, tam, e.humo2, 0.34 * Math.sin(Math.PI * Math.sqrt(k)), i + s * 0.3);
    }
  }
  /** Algo que cae al agua: corona de gotas, un chorro que sube después y vuelve a caer, y espuma al pie. `e`: { en, escala, agua, espuma, semilla }. */
  salpica(e, s, nube) {
    const S = e.escala, o = e.en, R = (i, k) => ruido1(i + e.semilla * 53, k), g = 9.8, vS = Math.sqrt(S);
    for (let i = 0; i < 90; i++) {                          // gotas sueltas: dos anillos de gotas abiertas hacia fuera
      const az = i * 2.39996 + R(i, 1) * 0.3, dentro = i % 3 === 0, v0 = vS * (dentro ? 5.6 : 3.7) * (0.75 + 0.5 * R(i, 2)), h = vS * (dentro ? 1.0 : 2.3) * (0.7 + 0.6 * R(i, 3)), q = s - 0.02 * R(i, 4), tf = (2 * v0) / g; if (q <= 0 || q > tf) continue;
      const r = S * (0.014 + 0.05 * Math.pow(R(i, 5), 2.5)) * encoge(q / tf, 0.55), y = v0 * q - (g / 2) * q * q, d = S * 0.32 + h * q;
      this._pon(o.x + Math.cos(az) * d, o.y + y, o.z + Math.sin(az) * d, r, 0, i, 0.12, i % 4 ? e.agua : e.espuma, 0, i, i, i);
    }
    this._lamina(e, s, S, vS, R);
    for (let i = 0; i < 22; i++) { const v = 1.5 * (0.7 + 0.5 * R(i, 8)), k = s / v; if (k >= 1) continue; const az = i * 2.39996, d = S * (0.3 + 1.5 * (1 - Math.pow(1 - k, 2.4)) * (0.6 + 0.5 * R(i, 9))), tam = S * (0.4 + 0.7 * k); nube(o.x + Math.cos(az) * d, o.y + tam * 0.3, o.z + Math.sin(az) * d, tam, '#f4fbff', 0.55 * (1 - k) * limita(s * 9), i + s); }
  }
  /** La corona y el chorro, de una pieza: una superficie de revolución con picos, brillante, que se abre, se rompe y cae. */
  _lamina(e, s, S, vS, R) {
    const NA = 72, NC = 14, NJ = 26, total = (NA + 1) * (NC + NJ);
    let m = this.laminas[this.nl++];
    if (!m) {
      const g = new THREE.BufferGeometry(), idx = []; for (const k of ['position', 'color']) g.setAttribute(k, new THREE.BufferAttribute(new Float32Array(total * 3), 3));
      const tira = (f0, n) => { for (let i = 0; i < n - 1; i++) for (let j = 0; j < NA; j++) { const a = (f0 + i) * (NA + 1) + j, b = a + 1, c = a + NA + 1, d = c + 1; idx.push(a, c, b, b, c, d); } }; tira(0, NC); tira(NC, NJ); g.setIndex(idx);
      m = new THREE.Mesh(g, new THREE.MeshPhysicalMaterial({ vertexColors: true, roughness: 0.12, metalness: 0, clearcoat: 0.6, clearcoatRoughness: 0.1, side: THREE.DoubleSide, envMapIntensity: 1.1 }));
      m.frustumCulled = false; m.layers.set(CAPA.SIN_TINTA); m.castShadow = false; this.laminas.push(m); (this.malla.parent || this.padre).add(m);
    }
    m.visible = true; m.position.copy(e.en);
    const P = m.geometry.attributes.position, C = m.geometry.attributes.color, A = _c.set(e.agua).clone(), B = new THREE.Color(e.espuma), T1 = 0.72 * vS, k = Math.min(1, s / T1), alto = S * 1.25 * Math.sin(Math.min(1, k * 1.04) * Math.PI) * (1 - 0.25 * k), cl = new THREE.Color();
    let q = 0;
    for (let i = 0; i < NC; i++) for (let j = 0; j <= NA; j++) {       // la corona: abierta hacia fuera, con picos desiguales en el borde
      const u = i / (NC - 1), a = (j / NA) * 6.28318, n = 11, pico = Math.pow(0.5 + 0.5 * Math.cos(a * n + 0.7 * Math.sin(a * 3)), 1.6) * (0.55 + 0.6 * ruido1(Math.round((a / 6.28318) * n) % n, e.semilla + 4)), h = alto * u * (0.55 + 0.75 * pico * u), r = S * (0.3 + 0.62 * k) * (1 + (0.5 + 0.35 * k) * u * u) * (1 + 0.05 * Math.sin(a * 5 + s * 9)) * (1 - 0.1 * u * u * (1 - pico));
      P.setXYZ(q, Math.cos(a) * r, k >= 1 ? -50 : h - S * Math.max(0, k - 0.82) * 2.4, Math.sin(a) * r); cl.copy(A).lerp(B, limita(u * u * (0.5 + 0.7 * pico) + 0.12)); C.setXYZ(q, cl.r, cl.g, cl.b); q++;
    }
    const x = s - 0.2 * vS, T2 = 1.0 * vS, kj = limita(x / T2), hj = x > 0 ? S * 2.3 * 4 * kj * (1 - kj) : 0;
    for (let i = 0; i < NJ; i++) for (let j = 0; j <= NA; j++) {       // el chorro: ancho al pie, cuello fino y una gota gorda arriba
      const u = i / (NJ - 1), a = (j / NA) * 6.28318, gota = 0.13 * Math.sqrt(Math.max(0, 1 - Math.pow((u - 0.9) / 0.1, 2))), r = S * Math.max(u >= 1 ? 0 : 0.3 * Math.pow(1 - u, 3.2) + 0.055 * (1 - u) + 0.028 * (u < 0.97 ? 1 : 0), u > 0.8 ? gota : 0) * (hj > 0.02 * S ? 1 : 0) * (1 + 0.07 * Math.sin(u * 17 - s * 14));
      P.setXYZ(q, Math.cos(a) * r + S * 0.05 * u * u * Math.sin(s * 5), hj * u, Math.sin(a) * r); cl.copy(A).lerp(B, limita(u * u * 0.95 + 0.1)); C.setXYZ(q, cl.r, cl.g, cl.b); q++;
    }
    P.needsUpdate = C.needsUpdate = true; m.geometry.computeVertexNormals();
  }
  acaba() { for (let i = this.nl; i < this.laminas.length; i++) this.laminas[i].visible = false; this.malla.visible = this.n > 0; this.malla.geometry.instanceCount = this.n; for (const k in this.a) this.a[k].needsUpdate = true; }
}
