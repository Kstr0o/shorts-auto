// Biblioteca de piezas del motor 3D: materiales planos, luces, la luz por hora y sentimiento, el monigote y sus poses.
// Los decorados (decorados.js y los propios de cada largo) se montan combinando lo que hay aqui.
import * as THREE from 'three';
export { THREE };
export const W = 1920, H = 1080;
export const camara = new THREE.PerspectiveCamera(40, W / H, 0.1, 500);

// ------------------------------------------------------------------ utilidades
export const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const suave = t => { t = clamp(t); return t * t * (3 - 2 * t); };
export const mez = (a, b, k) => a + (b - a) * k;
export const mez3 = (a, b, k) => a.map((v, i) => mez(v, b[i], k));
export function rnd(seed) { let s = seed; return () => (s = (s * 16807) % 2147483647) / 2147483647; }

export const rampa = (() => {   // sombreado en 3 tonos planos: aspecto de dibujo, no de plastico
  const d = new Uint8Array([90, 90, 90, 255, 170, 170, 170, 255, 255, 255, 255, 255]);
  const t = new THREE.DataTexture(d, 3, 1); t.minFilter = t.magFilter = THREE.NearestFilter; t.needsUpdate = true; return t;
})();
export const _mats = {};
export const mat = c => _mats[c] ||= new THREE.MeshToonMaterial({color: c, gradientMap: rampa});
export const luz = (c, k = 1) => new THREE.MeshBasicMaterial({color: new THREE.Color(c).multiplyScalar(k)});
export function malla(geo, m, x = 0, y = 0, z = 0, sombra = true) { const o = new THREE.Mesh(geo, typeof m === 'string' ? mat(m) : m); o.position.set(x, y, z); o.castShadow = sombra; o.receiveShadow = true; return o; }
export const caja = (w, h, d, m, x, y, z, s) => malla(new THREE.BoxGeometry(w, h, d), m, x, y, z, s);
export const cil = (r1, r2, h, m, x, y, z, n = 12) => malla(new THREE.CylinderGeometry(r1, r2, h, n), m, x, y, z);
export const esf = (r, m, x, y, z, n = 24) => malla(new THREE.SphereGeometry(r, n, n), m, x, y, z);
export function tex(w, h, pinta) { const c = document.createElement('canvas'); c.width = w; c.height = h; pinta(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t; }
export function cartel(w, h, pinta, x, y, z, px = 512) { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({map: tex(px, Math.round(px * h / w), pinta), transparent: true})); m.position.set(x, y, z); return m; }
export const texBrillo = tex(128, 128, (g, w) => { const r = g.createRadialGradient(w / 2, w / 2, 0, w / 2, w / 2, w / 2); r.addColorStop(0, 'rgba(255,255,255,1)'); r.addColorStop(0.35, 'rgba(255,255,255,.35)'); r.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = r; g.fillRect(0, 0, w, w); });
export function brillo(c, tam, x, y, z, op = 0.8) { const s = new THREE.Sprite(new THREE.SpriteMaterial({map: texBrillo, color: c, transparent: true, opacity: op, blending: THREE.AdditiveBlending, depthWrite: false})); s.scale.set(tam, tam, 1); s.position.set(x, y, z); return s; }

export function escenario(o = {}) {
  const s = new THREE.Scene(); const u = s.userData;
  s.fog = new THREE.Fog('#000000', o.n0 || 12, o.n1 || 60);
  u.hemi = new THREE.HemisphereLight('#ffffff', '#333333', 1); s.add(u.hemi);
  const d = new THREE.DirectionalLight('#ffffff', 1); d.castShadow = true; d.shadow.mapSize.set(2048, 2048);
  const k = o.sombra || 14; Object.assign(d.shadow.camera, {left: -k, right: k, top: k, bottom: -k, near: 0.5, far: 120}); d.shadow.bias = -0.0015;
  s.add(d); u.sol = d; u.interior = !!o.interior; u.f = 1; u.ventanas = []; u.cristales = []; u.emis = []; u.bancos = [];
  return s;
}

// ------------------------------------------------------------------ la luz la decide la historia: hora del dia + sentimiento
export const HORAS = {
  dia:   {cielo: ['#4f9fe0', '#a9d8ff', '#e6f5ff'], hemi: ['#ffffff', '#c8d2dc', 1.75], sol: ['#fff3d8', 1.5, [0.45, 1, 0.6]], niebla: '#d4e9f8', f: 0.12, cristal: '#cfeaff'},
  tarde: {cielo: ['#5a4a94', '#f0865a', '#ffd9a0'], hemi: ['#ffd2b0', '#7a5a60', 1.35], sol: ['#ffac64', 1.7, [-0.9, 0.42, 0.5]], niebla: '#f2b890', f: 0.55, cristal: '#ffb46a'},
  noche: {cielo: ['#070a20', '#1a1c4a', '#3a2a5a'], hemi: ['#8f9ee0', '#221c34', 0.85], sol: ['#a9b8ff', 0.5, [-0.5, 1, -0.4]], niebla: '#171a3c', f: 1, cristal: '#161a3a'},
};
// k: cuanta luz; tinte: color que se mezcla encima; sat: saturacion; vin: fuerza de la vineta; cerca: la niebla se acerca
export const ANIMOS = {
  neutro:   {k: 1, tinte: null, sat: 1, vin: 0.4},
  alegre:   {k: 1.1, tinte: ['#ffe9a0', 0.1], sat: 1.15, vin: 0.2},
  calido:   {k: 1, tinte: ['#ff9a40', 0.16], sat: 1.08, vin: 0.35},
  tension:  {k: 0.8, tinte: ['#ff2a14', 0.2], sat: 1.1, vin: 0.75, cerca: 0.8},
  misterio: {k: 0.82, tinte: ['#3048e0', 0.2], sat: 0.9, vin: 0.65, cerca: 0.7},
  triste:   {k: 0.85, tinte: ['#5a7a9a', 0.2], sat: 0.55, vin: 0.55},
};
export const _cielos = {};
export function ambientar(s, hora = 'noche', animo = 'neutro') {
  const h = HORAS[hora], a = ANIMOS[animo], u = s.userData;
  s.background = _cielos[hora] ||= tex(8, 256, (g, w, hh) => { const gr = g.createLinearGradient(0, 0, 0, hh); h.cielo.forEach((c, i) => gr.addColorStop(i / (h.cielo.length - 1) * 0.75, c)); g.fillStyle = gr; g.fillRect(0, 0, w, hh); });
  u.n0 ??= s.fog.near; u.n1 ??= s.fog.far; s.fog.color.set(h.niebla); s.fog.near = u.n0 * (a.cerca || 1); s.fog.far = u.n1 * (a.cerca || 1);
  u.hemi.color.set(h.hemi[0]); u.hemi.groundColor.set(h.hemi[1]); u.hemi.intensity = h.hemi[2] * a.k * (u.interior && hora === 'noche' ? 0.8 : 1);
  u.sol.color.set(h.sol[0]); u.sol.intensity = h.sol[1] * a.k * (u.interior ? 0.7 : 1); u.sol.position.set(h.sol[2][0] * 40, h.sol[2][1] * 40, h.sol[2][2] * 40);
  u.f = h.f;
  s.traverse(o => {
    if (o.isPointLight) { o.userData.k ??= o.intensity; o.intensity = o.userData.k * h.f; }
    else if ((o.isSprite || o.userData.haz) && !o.userData.fijo) { o.userData.op ??= o.material.opacity; o.material.opacity = o.userData.op * (0.25 + 0.75 * h.f); }
  });
  u.ventanas.forEach(v => { v.material.map = v.userData.tex[hora]; });
  u.cristales.forEach(m => m.color.set(h.cristal));
  u.emis.forEach(m => { m.emissiveIntensity = 0.6 * (hora === 'noche' ? 1 : hora === 'tarde' ? 0.45 : 0); });
  u.bancos.forEach(b => b.material.color.set(h.niebla));
  u.grado = a;
}
// ventana con lo que se ve fuera, pintada para cada hora
export function ventana(s, w, h, x, y, z, marco = '#3a2420') {
  const pinta = hora => (g, W, H) => { const c = HORAS[hora].cielo, gr = g.createLinearGradient(0, 0, 0, H); c.forEach((k, i) => gr.addColorStop(i / (c.length - 1), k)); g.fillStyle = gr; g.fillRect(0, 0, W, H);
    if (hora === 'noche') { g.fillStyle = '#fff0e0'; g.beginPath(); g.arc(W * 0.74, H * 0.26, 30, 0, 7); g.fill(); }
    const q = rnd(9); for (let i = 0; i < 9; i++) { const bw = 40 + q() * 40, bh = 60 + q() * 200; g.fillStyle = hora === 'noche' ? '#10102a' : hora === 'tarde' ? '#5a3040' : '#8aa6c0'; g.fillRect(i * 58, H - bh, bw, bh); g.fillStyle = hora === 'dia' ? '#b8d0e4' : '#ffc060'; for (let k = 0; k < 8; k++) if (q() < 0.5) g.fillRect(i * 58 + 8 + (k % 2) * 16, H - bh + 14 + Math.floor(k / 2) * 30, 8, 12); }
    g.strokeStyle = marco; g.lineWidth = 18; g.strokeRect(0, 0, W, H); g.beginPath(); g.moveTo(W / 2, 0); g.lineTo(W / 2, H); g.moveTo(0, H / 2); g.lineTo(W, H / 2); g.stroke(); };
  const m = cartel(w, h, pinta('noche'), x, y, z); m.userData.tex = {noche: m.material.map, dia: tex(512, Math.round(512 * h / w), pinta('dia')), tarde: tex(512, Math.round(512 * h / w), pinta('tarde'))};
  s.add(m); s.userData.ventanas.push(m); return m;
}
export function foco(s, c, k, x, y, z, dist = 12) { const p = new THREE.PointLight(c, k, dist, 1.6); p.position.set(x, y, z); s.add(p); return p; }

// ------------------------------------------------------------------ el monigote
export const pega = (o, ax, ay, r = 0.314) => { o.position.set(r * Math.sin(ax) * Math.cos(ay), r * Math.sin(ay), r * Math.cos(ax) * Math.cos(ay)); o.rotation.order = 'YXZ'; o.rotation.y = ax; o.rotation.x = -ay; };
// Cabeza negra grande con halo de color, ojos crema pequenos, cuerpo de sudadera y brazos y piernas de palo.
export function monigote(o = {}) {
  const {color = '#37c8b4', halo = '#ff7a2e', pelo = null, peloColor = '#3a2014', gabardina = false, corbata = null, k = 1} = o;
  const tinta = luz('#0d0a0c'), crema = luz('#fff0e0'); tinta.fog = crema.fog = false;
  const m = new THREE.Group(); const u = m.userData;
  u.cuerpo = new THREE.Group(); u.cuerpo.position.y = 0.95; m.add(u.cuerpo);
  const torso = cil(0.2, gabardina ? 0.34 : 0.27, gabardina ? 0.95 : 0.66, color, 0, gabardina ? 0.22 : 0.36, 0, 14); u.cuerpo.add(torso);
  if (!gabardina) u.cuerpo.add(cil(0.275, 0.275, 0.07, new THREE.Color(color).multiplyScalar(0.72).getStyle(), 0, 0.05, 0, 14));
  u.cuerpo.add(esf(0.2, color, 0, 0.69, 0, 14));
  if (corbata) u.cuerpo.add(caja(0.07, 0.36, 0.02, luz(corbata), 0, 0.48, 0.225, false));
  u.cabeza = new THREE.Group(); u.cabeza.position.y = 1.08; u.cuerpo.add(u.cabeza);
  u.cabeza.add(malla(new THREE.SphereGeometry(0.335, 32, 24), new THREE.MeshBasicMaterial({color: halo, side: THREE.BackSide}), 0, 0, 0, false));
  const bola = esf(0.31, tinta, 0, 0, 0, 32); u.cabeza.add(bola);
  u.ojos = []; u.cejas = [];
  for (const sx of [-1, 1]) {
    const ojo = malla(new THREE.CircleGeometry(0.046, 20), crema, 0, 0, 0, false); u.cabeza.add(ojo); u.ojos.push(ojo); pega(ojo, sx * 0.36, 0.1);
    const ceja = caja(0.1, 0.02, 0.006, crema, 0, 0, 0, false); u.cabeza.add(ceja); u.cejas.push(ceja); pega(ceja, sx * 0.36, 0.44);
  }
  u.boca = caja(0.1, 0.02, 0.006, crema, 0, 0, 0, false); u.cabeza.add(u.boca); pega(u.boca, 0, -0.4);
  u.bocaO = malla(new THREE.CircleGeometry(0.036, 16), crema, 0, 0, 0, false); u.bocaO.scale.set(0.8, 1.15, 1); u.cabeza.add(u.bocaO); pega(u.bocaO, 0, -0.42); u.bocaO.visible = false;
  u.bocaS = malla(new THREE.TorusGeometry(0.055, 0.011, 6, 16, Math.PI), crema, 0, 0, 0, false); u.cabeza.add(u.bocaS); pega(u.bocaS, 0, -0.28); u.bocaS.rotation.z = Math.PI; u.bocaS.visible = false;
  if (pelo === 'coleta') { u.cabeza.add(malla(new THREE.SphereGeometry(0.325, 24, 16, 0, Math.PI * 2, 0, Math.PI * 0.42), peloColor, 0, 0.02, -0.02, false)); u.cabeza.add(esf(0.13, peloColor, 0, 0.18, -0.36, 12)); }
  if (pelo === 'corto') u.cabeza.add(malla(new THREE.SphereGeometry(0.325, 24, 16, 0, Math.PI * 2, 0, Math.PI * 0.36), peloColor, 0, 0.02, -0.02, false));
  if (pelo === 'sombrero') { u.cabeza.add(cil(0.46, 0.46, 0.03, peloColor, 0, 0.2, 0, 20)); u.cabeza.add(cil(0.25, 0.28, 0.24, peloColor, 0, 0.32, 0, 20)); }
  const palo = (l) => { const c = cil(0.036, 0.036, l, tinta, 0, -l / 2, 0, 8); return c; };
  u.brazos = []; u.codos = []; u.piernas = []; u.rodillas = [];
  for (const sx of [-1, 1]) {
    const b = new THREE.Group(); b.position.set(sx * 0.23, 0.66, 0); b.add(palo(0.36)); b.rotation.z = sx * 0.12;
    const c = new THREE.Group(); c.position.y = -0.36; c.add(palo(0.34)); c.add(esf(0.05, tinta, 0, -0.35, 0, 10)); b.add(c);
    u.cuerpo.add(b); u.brazos.push(b); u.codos.push(c);
    const p = new THREE.Group(); p.position.set(sx * 0.1, 0.02, 0); p.add(palo(0.48));
    const r = new THREE.Group(); r.position.y = -0.48; r.add(palo(0.46)); r.add(caja(0.09, 0.05, 0.19, tinta, 0, -0.47, 0.05)); p.add(r);
    u.cuerpo.add(p); u.piernas.push(p); u.rodillas.push(r);
  }
  m.scale.setScalar(k);
  return m;
}
export function sentar(m, alto = 0.5) { const u = m.userData; u.cuerpo.position.y = alto; for (let i = 0; i < 2; i++) { u.piernas[i].rotation.x = -1.5; u.rodillas[i].rotation.x = 1.5; } }
export function brazo(m, i, hombro, codo, abre = 0.12) { const u = m.userData, sx = i ? 1 : -1; u.brazos[i].rotation.set(hombro, 0, sx * abre); u.codos[i].rotation.x = codo; }
export function alOido(m, i = 1) { brazo(m, i, -0.55, -2.35, 0.3); }
export function cara(m, e, t = 0, mira = [0, 0]) {
  const u = m.userData;
  const par = (t * 0.31 + m.id * 0.37) % 1 < 0.035 ? 0.1 : 1;
  const E = {miedo: [1.25, 0.3, 0.52], preocupado: [1, 0.24, 0.42], serio: [0.8, -0.2, 0.36], triste: [0.85, 0.32, 0.38], mueca: [0.75, -0.3, 0.36], feliz: [1, 0.06, 0.46], normal: [0.9, 0, 0.42]}[e] || [1, 0, 0.42];
  u.ojos.forEach((o, i) => { pega(o, (i ? 1 : -1) * 0.36 + mira[0] * 0.13, 0.1 + mira[1] * 0.08); o.scale.set(E[0], E[0] * par, 1); });
  u.cejas.forEach((c, i) => { pega(c, (i ? 1 : -1) * 0.36 + mira[0] * 0.08, E[2]); c.rotation.z = (i ? -1 : 1) * E[1]; });
  u.boca.visible = e !== 'miedo' && e !== 'feliz'; u.bocaO.visible = e === 'miedo'; u.bocaS.visible = e === 'feliz'; u.boca.rotation.z = e === 'mueca' ? 0.2 : 0;
}
export function respira(m, t, f = 1) { const u = m.userData; u.cuerpo.scale.y = 1 + Math.sin(t * 2.1 * f + m.id) * 0.012; u.cabeza.rotation.z = Math.sin(t * 0.9 + m.id) * 0.03; }

export function movil(c = '#bfe6ff') { const g = new THREE.Group(); g.add(caja(0.09, 0.17, 0.012, luz('#0d0a0c'), 0, 0, 0, false)); g.add(caja(0.078, 0.15, 0.002, luz(c), 0, 0, 0.008, false)); return g; }
export function ondas(n, c, r0 = 0.5) { const g = new THREE.Group(); g.userData.aros = []; for (let i = 0; i < n; i++) { const a = new THREE.Mesh(new THREE.TorusGeometry(1, 0.02, 6, 48, Math.PI * 0.7), new THREE.MeshBasicMaterial({color: c, transparent: true, depthWrite: false})); a.rotation.z = -Math.PI * 0.35; g.add(a); g.userData.aros.push(a); } g.userData.r0 = r0; return g; }
export function moverOndas(g, t, vel = 0.8, rmax = 1.4) { g.userData.aros.forEach((a, i) => { const k = (t * vel + i / g.userData.aros.length) % 1; a.scale.setScalar(g.userData.r0 + k * rmax); a.material.opacity = (1 - k) * 0.85; }); }
