// Tres propuestas de estilo propio para el canal de ingenieria (A Deeper Look Into Engineering), distintas de los otros
// canales (azul de laboratorio de los Y si, monigotes de dibujo de los largos, barrio con cielo):
//   plano  - plano tecnico vivo: papel crema con cuadricula, piezas blancas con contorno de tinta, cortes rayados como en
//            los dibujos de ingenieria (acero rayado en bermellon, tierra punteada, hormigon con grava) y un solo acento.
//   rayosx - rayos X: fondo grafito, la carcasa se vuelve un fantasma de luz y el interior brilla en ambar y blanco.
//   museo  - maqueta de museo: metal y hormigon de verdad sobre una peana de nogal, luz calida de vitrina, cortes en rojo
//            ladrillo y cartelas con letra de imprenta.
// Cada estilo da materiales, como se abre la carcasa, luces, fondo y rotulos. La maqueta (tuneladora.js) no cambia.
import * as THREE from 'three';
import * as ESCENARIOS from './escenarios.js';
import { RoomEnvironment } from '../node_modules/three/examples/jsm/environments/RoomEnvironment.js';

const tex = (w, h, pinta, rep = 1) => {
  const c = document.createElement('canvas'); c.width = w; c.height = h; pinta(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rep, rep); t.anisotropy = 8; return t;
};
const suave = t => { t = Math.max(0, Math.min(1, t)); return t * t * (3 - 2 * t); };

// --------------------------------------------------------------- corte con tapa (plano y museo)
// La mitad de atras de cada carcasa se queda (z <= 0) y su cara cortada se tapa con un material propio (stencil).
// La mitad de delante es una copia que sale volando al abrir.
function cortador(escena, capas) {
  const atras = new THREE.Plane(new THREE.Vector3(0, 0, -1), 0), delante = new THREE.Plane(new THREE.Vector3(0, 0, 1), 0);
  const tapa = new THREE.Group(); escena.add(tapa);
  let orden = 1;
  const capaGeo = new THREE.PlaneGeometry(30, 30);
  function carcasa(o, tipo, conTapa) {
    o.material = o.material.clone(); o.material.clippingPlanes = [atras]; o.renderOrder = 1000;
    const base = {depthWrite: false, depthTest: false, colorWrite: false, stencilWrite: true, stencilFunc: THREE.AlwaysStencilFunc, clippingPlanes: [atras]};
    const b = new THREE.Mesh(o.geometry, new THREE.MeshBasicMaterial({...base, side: THREE.BackSide, stencilFail: THREE.IncrementWrapStencilOp, stencilZFail: THREE.IncrementWrapStencilOp, stencilZPass: THREE.IncrementWrapStencilOp}));
    const f = new THREE.Mesh(o.geometry, new THREE.MeshBasicMaterial({...base, side: THREE.FrontSide, stencilFail: THREE.DecrementWrapStencilOp, stencilZFail: THREE.DecrementWrapStencilOp, stencilZPass: THREE.DecrementWrapStencilOp}));
    b.renderOrder = f.renderOrder = orden; o.add(b, f);
    const cm = capas[tipo].clone(); Object.assign(cm, {stencilWrite: true, stencilRef: 0, stencilFunc: THREE.NotEqualStencilFunc, stencilFail: THREE.ReplaceStencilOp, stencilZFail: THREE.ReplaceStencilOp, stencilZPass: THREE.ReplaceStencilOp});
    const c = new THREE.Mesh(capaGeo, cm); c.renderOrder = orden + 0.5; c.userData.capa = true;
    c.onAfterRender = r => r.clearStencil();
    escena.add(c); orden += 1;
    if (conTapa) {      // copia de la mitad de delante
      const d = o.clone(false); d.material = o.material.clone(); d.material.clippingPlanes = [delante];
      o.updateWorldMatrix(true, false); d.matrix.copy(o.matrixWorld); d.matrix.decompose(d.position, d.quaternion, d.scale);
      tapa.add(d);
    }
  }
  function abrir(k) {         // la tapa se separa hacia la camara y se desvanece
    const q = suave(k);
    tapa.position.set(0, q * 0.6, q * 2.2); tapa.visible = q < 0.999;
    tapa.traverse(o => { if (o.isMesh) { o.material.transparent = q > 0; o.material.opacity = 1 - q; o.material.depthWrite = q < 0.5; } });
    delante.constant = -tapa.position.z;
  }
  return {carcasa, abrir, tapa};
}

// contorno de tinta: copia por detras un poco hinchada (casco invertido)
function contorno(o, color, w) {
  const m = new THREE.MeshBasicMaterial({color, side: THREE.BackSide, clippingPlanes: o.material.clippingPlanes});
  m.onBeforeCompile = s => { s.vertexShader = s.vertexShader.replace('#include <begin_vertex>', `vec3 transformed = position + normal * ${w.toFixed(4)};`); };
  const c = new THREE.Mesh(o.geometry, m); c.userData.contorno = true; c.renderOrder = o.renderOrder; o.add(c);
}

function envMap(renderer) {
  const pm = new THREE.PMREMGenerator(renderer); return pm.fromScene(new RoomEnvironment(), 0.04).texture;
}

// --------------------------------------------------------------- rotulos comunes
function caja2d(g, x, y, w, h, r) { g.beginPath(); g.roundRect(x, y, w, h, r); }
function textoAjustado(g, txt, maxW, tam, fuente) { let t = tam; do { g.font = `${fuente.replace('$', t)}`; t -= 2; } while (g.measureText(txt).width > maxW && t > 20); return t + 2; }

// =============================================================== PLANO TECNICO
function plano(renderer, escena) {
  const TINTA = '#1d2733', ACENTO = '#e4472a', PAPEL = '#f3ecdc';
  const rayado = (fondo, linea, paso = 22, g2 = 3) => tex(256, 256, (g, w) => { g.fillStyle = fondo; g.fillRect(0, 0, w, w); g.strokeStyle = linea; g.lineWidth = g2; for (let i = -w; i < w * 2; i += paso) { g.beginPath(); g.moveTo(i, 0); g.lineTo(i + w, w); g.stroke(); } }, 70);
  const tierra = tex(256, 256, (g, w) => { g.fillStyle = '#efe2c4'; g.fillRect(0, 0, w, w); g.fillStyle = '#8a6a44'; let s = 7; const r = () => (s = (s * 16807) % 2147483647) / 2147483647; for (let i = 0; i < 260; i++) { g.beginPath(); g.arc(r() * w, r() * w, 1.2 + r() * 2.2, 0, 7); g.fill(); } g.strokeStyle = '#8a6a44'; g.lineWidth = 2; for (let i = 0; i < 26; i++) { const x = r() * w, y = r() * w; g.beginPath(); g.moveTo(x, y); g.lineTo(x + 10, y - 4); g.stroke(); } }, 14);
  const grava = tex(256, 256, (g, w) => { g.fillStyle = '#e9e5dc'; g.fillRect(0, 0, w, w); g.strokeStyle = '#5c6670'; g.lineWidth = 2; let s = 3; const r = () => (s = (s * 16807) % 2147483647) / 2147483647; for (let i = 0; i < 70; i++) { const x = r() * w, y = r() * w, a = r() * 6, t = 6 + r() * 6; g.beginPath(); for (let k = 0; k < 3; k++) g.lineTo(x + Math.cos(a + k * 2.1) * t, y + Math.sin(a + k * 2.1) * t); g.closePath(); g.stroke(); } }, 45);
  const capas = {
    terreno: new THREE.MeshBasicMaterial({map: tierra}), roca: new THREE.MeshBasicMaterial({map: tierra}),
    cesped: new THREE.MeshBasicMaterial({color: '#9fb57f'}), escudo: new THREE.MeshBasicMaterial({map: rayado(PAPEL, ACENTO)}),
    hormigon: new THREE.MeshBasicMaterial({map: grava}),
  };
  const C = {terreno: '#efe4cc', roca: '#e8dcc0', cesped: '#c6d4ad', escudo: '#fbf8f1', cabeza: '#fbf8f1', radio: '#ffffff', disco: '#c9c4ba',
    tornillo: '#fbf8f1', cinta: '#3a4450', gato: '#d9d6cf', cuerpo_gato: '#fbf8f1', hormigon: '#ece8df', tierra: '#a8875c'};
  const mats = {};
  const cor = cortador(escena, capas);
  escena.add(new THREE.HemisphereLight('#ffffff', '#cbbf9f', 2.2));
  const sol = new THREE.DirectionalLight('#ffffff', 1.6); sol.position.set(-6, 14, 9); sol.castShadow = true; sol.shadow.mapSize.set(2048, 2048);
  Object.assign(sol.shadow.camera, {left: -14, right: 14, top: 14, bottom: -14}); sol.shadow.bias = -0.0008; sol.shadow.radius = 4; escena.add(sol);
  return {
    nombre: 'Plano vivo',
    mat: n => mats[n] ||= new THREE.MeshLambertMaterial({color: C[n] || '#ffffff'}),
    carcasa: (o, tipo) => cor.carcasa(o, tipo, tipo !== 'hormigon'),
    abrir: cor.abrir,
    final(grupo) {
      const lista = []; grupo.traverse(o => { if (o.isMesh && !o.isInstancedMesh && o.userData.parte) lista.push(o); });
      cor.tapa.traverse(o => { if (o.isMesh && o.userData.parte) lista.push(o); });
      lista.forEach(o => contorno(o, TINTA, o.userData.parte === 'helice' ? 0.01 : 0.022));
    },
    resaltar(o, si) { o.traverse(m => { if (m.isMesh && m.userData.parte && !m.userData.contorno) { m.material = m.material.clone(); m.material.color.set(si ? ACENTO : (C[m.userData.parte] || '#fff')); } }); },
    fondo(g, W, H) {
      g.fillStyle = PAPEL; g.fillRect(0, 0, W, H);
      g.strokeStyle = 'rgba(29,39,51,0.07)'; g.lineWidth = 1; for (let x = 0; x < W; x += 30) { g.beginPath(); g.moveTo(x + .5, 0); g.lineTo(x + .5, H); g.stroke(); } for (let y = 0; y < H; y += 30) { g.beginPath(); g.moveTo(0, y + .5); g.lineTo(W, y + .5); g.stroke(); }
      g.strokeStyle = 'rgba(29,39,51,0.14)'; for (let x = 0; x < W; x += 150) { g.beginPath(); g.moveTo(x + .5, 0); g.lineTo(x + .5, H); g.stroke(); } for (let y = 0; y < H; y += 150) { g.beginPath(); g.moveTo(0, y + .5); g.lineTo(W, y + .5); g.stroke(); }
    },
    marco(g, W, H) {   // margen y cajetin de plano
      g.strokeStyle = TINTA; g.lineWidth = 3; g.strokeRect(36, 36, W - 72, H - 72); g.lineWidth = 1.2; g.strokeRect(48, 48, W - 96, H - 96);
      g.font = '500 24px "Plex"'; g.fillStyle = TINTA; g.fillText('A DEEPER LOOK  ·  SHEET 07  ·  SCALE 1:200', 70, H - 66);
    },
    gancho(g, W, H, txt, a) {
      g.globalAlpha = a; const t = textoAjustado(g, txt, W - 220, 70, '600 $px "Plex"');
      const w = g.measureText(txt).width + 70; g.fillStyle = PAPEL; g.fillRect((W - w) / 2, 250, w, t + 60); g.strokeStyle = TINTA; g.lineWidth = 4; g.strokeRect((W - w) / 2, 250, w, t + 60);
      g.fillStyle = TINTA; g.textAlign = 'center'; g.fillText(txt, W / 2, 250 + t + 18); g.textAlign = 'left'; g.globalAlpha = 1;
    },
    capitulo(g, W, H, n, de, txt, a) {
      g.globalAlpha = a; g.fillStyle = TINTA; g.font = '600 92px "Plex"'; g.fillText(String(n).padStart(2, '0'), 80, 190);
      g.font = '500 34px "Plex"'; g.fillStyle = '#6b7480'; g.fillText('/' + String(de).padStart(2, '0'), 200, 190);
      g.fillStyle = ACENTO; g.fillRect(80, 214, 120, 6); g.fillStyle = TINTA; g.font = '600 46px "Plex"'; g.fillText(txt, 80, 280); g.globalAlpha = 1;
    },
    llamada(g, W, H, px, py, titulo, sub, lado, ty, a) {
      g.globalAlpha = a; const tx = lado === 'der' ? W - 110 : 110;
      g.strokeStyle = TINTA; g.lineWidth = 3; g.beginPath(); g.arc(px, py, 16, 0, 7); g.stroke(); g.beginPath(); g.moveTo(px - 26, py); g.lineTo(px + 26, py); g.moveTo(px, py - 26); g.lineTo(px, py + 26); g.stroke();
      const codo = lado === 'der' ? Math.max(px + 60, W - 470) : Math.min(px - 60, 470);
      g.beginPath(); g.moveTo(px, py); g.lineTo(codo, ty); g.lineTo(tx, ty); g.stroke();
      g.font = '600 50px "Plex"'; const tw = Math.max(g.measureText(titulo.toUpperCase()).width, (g.font = '500 32px "Plex"', g.measureText(sub).width)) + 30;
      g.fillStyle = PAPEL; g.fillRect(lado === 'der' ? tx - tw + 15 : tx - 15, ty - 70, tw, 135); g.fillRect(lado === 'der' ? tx - tw + 15 : tx - 15, ty - 4, tw, 8);
      g.beginPath(); g.moveTo(codo, ty); g.lineTo(tx, ty); g.stroke();
      g.textAlign = lado === 'der' ? 'right' : 'left'; g.fillStyle = TINTA; g.font = '600 50px "Plex"'; g.fillText(titulo.toUpperCase(), tx, ty - 16);
      g.font = '500 32px "Plex"'; g.fillStyle = ACENTO; g.fillText(sub, tx, ty + 42); g.textAlign = 'left'; g.globalAlpha = 1;
    },
  };
}

// =============================================================== RAYOS X
function rayosx(renderer, escena) {
  const AMBAR = '#ffb22e';
  escena.environment = envMap(renderer);
  const fantasma = (c, k = 1) => new THREE.ShaderMaterial({
    uniforms: {color: {value: new THREE.Color(c)}, op: {value: 0}, k: {value: k}}, transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending,
    vertexShader: 'varying vec3 n; varying vec3 v; void main(){ vec4 mv = modelViewMatrix * vec4(position,1.); n = normalize(normalMatrix*normal); v = normalize(-mv.xyz); gl_Position = projectionMatrix*mv; }',
    fragmentShader: 'uniform vec3 color; uniform float op; uniform float k; varying vec3 n; varying vec3 v; void main(){ float f = pow(1.-abs(dot(normalize(n),normalize(v))), 2.2); gl_FragColor = vec4(color*(f*1.1+0.035)*op*k, 1.); }',
  });
  const C = {terreno: '#4a4038', roca: '#463c34', cesped: '#3c4a30', escudo: '#7a6a50', cabeza: '#ffb22e', radio: '#ffd27a', disco: '#f2f2f2', tornillo: '#ff7a3d',
    cinta: '#3a3a3a', gato: '#e6e6e6', cuerpo_gato: '#ff7a3d', hormigon: '#9c9c98', tierra: '#d08a4a'};
  const G = {terreno: '#b89870', roca: '#806a54', cesped: '#5a7044', escudo: '#ffd27a', hormigon: '#f0ece4', metal: '#bcd8ff'};
  const mats = {}, solidos = [], fantasmas = [], lineas = []; let esc = null;
  escena.add(new THREE.HemisphereLight('#fff1dc', '#1a1410', 0.5));
  const k = new THREE.DirectionalLight('#ffe2b8', 2.4); k.position.set(-5, 10, 8); escena.add(k);
  const rim = new THREE.DirectionalLight('#ffffff', 1.6); rim.position.set(6, 3, -9); escena.add(rim);
  const brilloIn = new THREE.PointLight(AMBAR, 6, 9, 1.6); brilloIn.position.set(0.5, 0.2, 0.6); escena.add(brilloIn);
  return {
    nombre: 'Rayos X', luz: brilloIn,
    mat: n => mats[n] ||= new THREE.MeshStandardMaterial({color: C[n] || '#fff', metalness: ['cabeza', 'disco', 'gato', 'radio'].includes(n) ? 0.8 : 0.2, roughness: 0.35,
      emissive: ['tierra', 'tornillo', 'cuerpo_gato'].includes(n) ? C[n] : '#000', emissiveIntensity: 0.35}),
    carcasa(o, tipo) {
      o.material = o.material.clone(); o.material.transparent = true; solidos.push(o);
      const gm = fantasma(G[tipo] || '#ffd27a', tipo === 'hormigon' ? 0.55 : tipo === 'escudo' ? 1.3 : tipo === 'metal' ? 0.6 : 0.75); const gh = new THREE.Mesh(o.geometry, gm); gh.renderOrder = 5; o.add(gh); fantasmas.push(gm);
      if (tipo !== 'hormigon') { const lm = new THREE.LineBasicMaterial({color: G[tipo] || '#ffd27a', transparent: true, opacity: 0, depthWrite: false}); o.add(new THREE.LineSegments(new THREE.EdgesGeometry(o.geometry, 25), lm)); lineas.push(lm); }
    },
    fantasmaMat: (c, k) => fantasma(c, k),
    contexto(caja, nombre = 'ciudad', hora = 'noche') {
      this.hora = hora; esc = ESCENARIOS[nombre](escena, this, {...caja, hora});
      if (hora === 'atardecer') { escena.add(new THREE.HemisphereLight('#ffd9b0', '#3a2a20', 0.6)); const s = new THREE.DirectionalLight('#ffb070', 2.2); s.position.set(-12, 6, 6); escena.add(s); }
    },
    animar(t) { esc?.animar(t); },
    abrir(kk) {
      const q = suave(kk);
      solidos.forEach(o => { o.material.opacity = 1 - q; o.material.depthWrite = q < 0.5; });
      fantasmas.forEach(m => m.uniforms.op.value = q);
      lineas.forEach(m => m.opacity = 0.55 * q);
      esc?.abrir(q);
    },
    final() {},
    resaltar(o, si) { o.traverse(m => { if (m.isMesh && m.userData.parte) { m.material = m.material.clone(); m.material.emissive.set(si ? AMBAR : (['tierra', 'tornillo', 'cuerpo_gato'].includes(m.userData.parte) ? C[m.userData.parte] : '#000')); m.material.emissiveIntensity = si ? 0.9 : 0.35; } }); },
    fondo(g, W, H) {
      if (this.hora === 'atardecer') { const c = g.createLinearGradient(0, 0, 0, H); c.addColorStop(0, '#1c1a3a'); c.addColorStop(0.35, '#6a3a4a'); c.addColorStop(0.55, '#e0874a'); c.addColorStop(0.62, '#2a1f14'); c.addColorStop(1, '#060606'); g.fillStyle = c; g.fillRect(0, 0, W, H); return; }
      const r = g.createLinearGradient(0, 0, 0, H); r.addColorStop(0, '#08080a'); r.addColorStop(0.45, '#1c1712'); r.addColorStop(0.62, '#2a1f14'); r.addColorStop(1, '#060606');
      g.fillStyle = r; g.fillRect(0, 0, W, H);
      g.fillStyle = 'rgba(255,255,255,0.025)'; for (let y = 0; y < H; y += 6) g.fillRect(0, y, W, 2);
    },
    marco(g, W, H, t) {   // linea de escaneo (pie: texto de abajo a la izquierda)
      const y = ((t * 0.22) % 1) * H; const gr = g.createLinearGradient(0, y - 90, 0, y); gr.addColorStop(0, 'rgba(255,178,46,0)'); gr.addColorStop(1, 'rgba(255,178,46,0.10)');
      g.fillStyle = gr; g.fillRect(0, y - 90, W, 90); g.fillStyle = 'rgba(255,178,46,0.35)'; g.fillRect(0, y, W, 2);
      g.font = '500 26px "Grotesk"'; g.fillStyle = 'rgba(255,255,255,0.45)'; g.fillText(this.pie ?? 'A DEEPER LOOK', 64, H - 64);
    },
    gancho(g, W, H, txt, a) {
      g.globalAlpha = a; const fb = g.createLinearGradient(0, 180, 0, 470); fb.addColorStop(0, 'rgba(6,6,6,0)'); fb.addColorStop(0.35, 'rgba(6,6,6,0.82)'); fb.addColorStop(0.7, 'rgba(6,6,6,0.82)'); fb.addColorStop(1, 'rgba(6,6,6,0)'); g.fillStyle = fb; g.fillRect(0, 180, W, 290);
      const t = textoAjustado(g, txt, W - 160, 80, '700 $px "Grotesk"'); g.fillStyle = '#fff'; g.textAlign = 'center';
      g.shadowColor = 'rgba(255,178,46,0.6)'; g.shadowBlur = 24; g.fillText(txt, W / 2, 330); g.shadowBlur = 0;
      const w = g.measureText(txt).width; g.fillStyle = AMBAR; g.fillRect((W - w * 0.5) / 2, 360, w * 0.5, 8); g.textAlign = 'left'; g.globalAlpha = 1;
    },
    capitulo(g, W, H, n, de, txt, a) {
      g.globalAlpha = a; g.font = '700 40px "Grotesk"'; const w = g.measureText(txt).width;
      caja2d(g, 70, 140, 92, 64, 32); g.fillStyle = AMBAR; g.fill(); g.fillStyle = '#111'; g.fillText(String(n), 102, 186);
      g.fillStyle = '#fff'; g.fillText(txt, 182, 186); g.font = '500 28px "Grotesk"'; g.fillStyle = 'rgba(255,255,255,0.5)'; g.fillText(`${n} of ${de}`, 182 + w + 22, 186); g.globalAlpha = 1;
    },
    llamada(g, W, H, px, py, titulo, sub, lado, ty, a, t) {
      g.globalAlpha = a; const tx = lado === 'der' ? W - 90 : 90; const pul = 1 + 0.25 * Math.sin(t * 6);
      g.fillStyle = AMBAR; g.shadowColor = AMBAR; g.shadowBlur = 30; g.beginPath(); g.arc(px, py, 12, 0, 7); g.fill(); g.shadowBlur = 0;
      g.strokeStyle = 'rgba(255,178,46,0.7)'; g.lineWidth = 2; g.beginPath(); g.arc(px, py, 28 * pul, 0, 7); g.stroke();
      g.strokeStyle = 'rgba(255,255,255,0.85)'; g.lineWidth = 2; g.beginPath(); g.moveTo(px, py); g.lineTo(px, ty); g.lineTo(tx, ty); g.stroke();
      g.textAlign = lado === 'der' ? 'right' : 'left'; g.fillStyle = '#fff'; g.font = '700 54px "Grotesk"'; g.fillText(titulo, tx, ty - 18);
      g.fillStyle = AMBAR; g.font = '500 34px "Grotesk"'; g.fillText(sub, tx, ty + 44); g.textAlign = 'left'; g.globalAlpha = 1;
    },
  };
}

// =============================================================== MAQUETA DE MUSEO
function museo(renderer, escena) {
  const ROJO = '#a8321f', CARTON = '#f7f3ea';
  escena.environment = envMap(renderer); escena.environmentIntensity = 0.55;
  const estratos = tex(64, 512, (g, w, h) => { const c = ['#7a5636', '#8f6a45', '#6b4a2e', '#a07a50', '#5e4129', '#8a6440']; let y = 0, i = 0; while (y < h) { const t = 30 + (i * 53 % 70); g.fillStyle = c[i % c.length]; g.fillRect(0, y, w, t); y += t; i++; } });
  estratos.repeat.set(1, 4); estratos.wrapS = THREE.ClampToEdgeWrapping;
  const capas = {
    terreno: new THREE.MeshBasicMaterial({map: estratos}), roca: new THREE.MeshBasicMaterial({color: '#6e6258'}),
    cesped: new THREE.MeshBasicMaterial({color: '#4f7a2e'}), escudo: new THREE.MeshBasicMaterial({color: ROJO}), hormigon: new THREE.MeshBasicMaterial({color: '#b9b5ab'}),
  };
  const C = {terreno: ['#8a6a4a', 0, 0.95], roca: ['#7a6e64', 0, 0.9], cesped: ['#5c8a36', 0, 0.9], escudo: ['#d8a21c', 0.6, 0.4], cabeza: ['#cfd2d6', 1, 0.32],
    radio: ['#d8a21c', 0.6, 0.4], disco: ['#e8eaec', 1, 0.2], tornillo: ['#b8792e', 0.8, 0.35], cinta: ['#1e1e1e', 0, 0.8], gato: ['#e2e4e6', 1, 0.18],
    cuerpo_gato: ['#b3261e', 0.3, 0.4], hormigon: ['#aaa69d', 0, 0.85], tierra: ['#7b5a3a', 0, 0.95]};
  const mats = {};
  const cor = cortador(escena, capas);
  escena.add(new THREE.HemisphereLight('#fff6e8', '#5a4636', 0.6));
  const foco = new THREE.SpotLight('#ffe8c8', 900, 60, 0.55, 0.6, 1.6); foco.position.set(-8, 22, 14); foco.castShadow = true; foco.shadow.mapSize.set(2048, 2048); foco.shadow.bias = -0.0006; escena.add(foco, foco.target);
  const relleno = new THREE.DirectionalLight('#dfe8ff', 0.5); relleno.position.set(10, 4, 6); escena.add(relleno);
  // peana de nogal con filo de laton
  const peana = new THREE.Group(); peana.position.y = -3.5;
  const nogal = new THREE.MeshStandardMaterial({color: '#3a2416', roughness: 0.45, metalness: 0});
  const p1 = new THREE.Mesh(new THREE.BoxGeometry(17, 1.2, 9), nogal); p1.position.y = -0.6; p1.receiveShadow = p1.castShadow = true;
  const p2 = new THREE.Mesh(new THREE.BoxGeometry(17.3, 0.12, 9.3), new THREE.MeshStandardMaterial({color: '#c8a050', metalness: 1, roughness: 0.3})); p2.position.y = -0.05;
  const p3 = new THREE.Mesh(new THREE.BoxGeometry(16, 6, 8), nogal); p3.position.y = -4.2;
  peana.add(p1, p2, p3); peana.position.x = -1.5; escena.add(peana);
  return {
    nombre: 'Maqueta de museo',
    mat: n => mats[n] ||= new THREE.MeshStandardMaterial({color: (C[n] || ['#fff'])[0], metalness: (C[n] || [0, 0])[1], roughness: (C[n] || [0, 0, 0.5])[2]}),
    carcasa: (o, tipo) => cor.carcasa(o, tipo, tipo !== 'hormigon'),
    abrir: cor.abrir,
    final() {},
    resaltar(o, si) { o.traverse(m => { if (m.isMesh && m.userData.parte) { m.material = m.material.clone(); m.material.emissive = new THREE.Color(si ? '#ff7a2a' : '#000'); m.material.emissiveIntensity = si ? 0.45 : 0; } }); },
    fondo(g, W, H) {
      const gr = g.createLinearGradient(0, 0, 0, H); gr.addColorStop(0, '#5b5048'); gr.addColorStop(0.55, '#8b7d6f'); gr.addColorStop(1, '#3a322c');
      g.fillStyle = gr; g.fillRect(0, 0, W, H);
      const r = g.createRadialGradient(W / 2, H * 0.42, 50, W / 2, H * 0.45, H * 0.6); r.addColorStop(0, 'rgba(255,236,205,0.35)'); r.addColorStop(1, 'rgba(255,236,205,0)'); g.fillStyle = r; g.fillRect(0, 0, W, H);
    },
    marco(g, W, H) {
      const v = g.createRadialGradient(W / 2, H / 2, H * 0.3, W / 2, H / 2, H * 0.75); v.addColorStop(0, 'rgba(0,0,0,0)'); v.addColorStop(1, 'rgba(0,0,0,0.45)'); g.fillStyle = v; g.fillRect(0, 0, W, H);
    },
    gancho(g, W, H, txt, a) {
      g.globalAlpha = a; const t = textoAjustado(g, txt, W - 200, 84, '400 $px "Serif"'); const w = g.measureText(txt).width + 90;
      g.fillStyle = CARTON; g.shadowColor = 'rgba(0,0,0,0.35)'; g.shadowBlur = 30; g.shadowOffsetY = 10; g.fillRect((W - w) / 2, 230, w, t + 80); g.shadowBlur = 0; g.shadowOffsetY = 0;
      g.fillStyle = '#231a14'; g.textAlign = 'center'; g.fillText(txt, W / 2, 230 + t + 28); g.textAlign = 'left'; g.globalAlpha = 1;
    },
    capitulo(g, W, H, n, de, txt, a) {
      g.globalAlpha = a; const R = ['I', 'II', 'III', 'IV', 'V', 'VI'][n - 1];
      g.fillStyle = '#f3e6cf'; g.font = '400 40px "Serif"'; g.fillText(`Chapter ${R}`, 80, 170); g.fillStyle = '#c8a050'; g.fillRect(80, 190, 70, 3);
      g.fillStyle = '#fff'; g.font = '400 64px "Serif"'; g.fillText(txt.charAt(0) + txt.slice(1).toLowerCase(), 80, 262); g.globalAlpha = 1;
    },
    llamada(g, W, H, px, py, titulo, sub, lado, ty, a) {
      g.globalAlpha = a; g.font = '400 50px "Serif"'; const w = Math.max(g.measureText(titulo).width, 300) + 120; const x = lado === 'der' ? W - 70 - w : 70;
      g.strokeStyle = '#f3e6cf'; g.lineWidth = 2.5; g.beginPath(); g.moveTo(px, py); g.lineTo(lado === 'der' ? x : x + w, ty); g.stroke();
      g.fillStyle = '#f3e6cf'; g.beginPath(); g.arc(px, py, 9, 0, 7); g.fill();
      g.fillStyle = CARTON; g.shadowColor = 'rgba(0,0,0,0.35)'; g.shadowBlur = 24; g.shadowOffsetY = 8; g.fillRect(x, ty - 70, w, 140); g.shadowBlur = 0; g.shadowOffsetY = 0;
      g.fillStyle = '#c8a050'; g.beginPath(); g.arc(x + 50, ty, 26, 0, 7); g.fill(); g.fillStyle = '#231a14'; g.font = '400 30px "Serif"'; g.textAlign = 'center'; g.fillText('i', x + 50, ty + 10); g.textAlign = 'left';
      g.fillStyle = '#231a14'; g.font = '400 50px "Serif"'; g.fillText(titulo, x + 96, ty - 6); g.fillStyle = '#6b5a4a'; g.font = 'italic 400 30px "Serif"'; g.fillText(sub, x + 96, ty + 38); g.globalAlpha = 1;
    },
  };
}

export const ESTILOS = {plano, rayosx, museo};
