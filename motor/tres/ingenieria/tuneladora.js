// Tuneladora (TBM) en three.js: la misma maqueta que motor/blender/mecanismos/tuneladora.py, con el tunel a lo largo de X,
// Y hacia arriba y el corte por delante (+Z). No sabe nada del estilo: pide los materiales al kit `K` (ver estilos.js).
//   K.mat(nombre)  -> material de cada parte (terreno, roca, cesped, escudo, cabeza, disco, tornillo, cinta, gato, cuerpo_gato,
//                     hormigon, junta, tierra)
//   K.carcasa(o, tapa) -> el estilo decide como se abre (corte con tapa, fantasma...)
import * as THREE from 'three';

export const R = 1.5, XF = 2.0, N_ANILLOS = 6;
const suave = t => { t = Math.max(0, Math.min(1, t)); return t * t * (3 - 2 * t); };

// cilindro hueco a lo largo de X, de x0 a x0+largo (cerrado: sirve para el corte con tapa)
function tuboX(r, ri, largo, x0, seg = 64) {
  const s = new THREE.Shape(); s.absarc(0, 0, r, 0, Math.PI * 2, false);
  const h = new THREE.Path(); h.absarc(0, 0, ri, 0, Math.PI * 2, true); s.holes.push(h);
  const g = new THREE.ExtrudeGeometry(s, {depth: largo, bevelEnabled: false, curveSegments: seg});
  g.rotateY(Math.PI / 2); g.translate(x0, 0, 0); return g;
}
// trozo de anillo (dovela) entre los angulos a0 y a1
function dovela(r, ri, largo, a0, a1) {
  const s = new THREE.Shape(); s.absarc(0, 0, r, a0, a1, false); s.absarc(0, 0, ri, a1, a0, true);
  const g = new THREE.ExtrudeGeometry(s, {depth: largo, bevelEnabled: false, curveSegments: 24});
  g.rotateY(Math.PI / 2); g.translate(-largo / 2, 0, 0); return g;
}
const cilX = (r, largo, seg = 32) => new THREE.CylinderGeometry(r, r, largo, seg).rotateZ(Math.PI / 2);

export function construir(K) {
  const g = new THREE.Group(), P = {};
  const m = (geo, nombre, x = 0, y = 0, z = 0, padre = g) => {
    const o = new THREE.Mesh(geo, K.mat(nombre)); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true;
    o.userData.parte = nombre; padre.add(o); return o;
  };

  // terreno: un bloque cortado con el tunel hasta el frente de excavacion; delante, roca sin excavar
  const sh = new THREE.Shape(); sh.moveTo(-3.5, -3.5); sh.lineTo(3.5, -3.5); sh.lineTo(3.5, 3.0); sh.lineTo(-3.5, 3.0); sh.lineTo(-3.5, -3.5);
  const hueco = new THREE.Path(); hueco.absarc(0, 0, R + 0.05, 0, Math.PI * 2, true); sh.holes.push(hueco);
  const tg = new THREE.ExtrudeGeometry(sh, {depth: XF + 9, bevelEnabled: false, curveSegments: 64}); tg.rotateY(Math.PI / 2); tg.translate(-9, 0, 0);
  P.terreno = m(tg, 'terreno'); K.carcasa(P.terreno, 'terreno');
  P.roca = m(new THREE.BoxGeometry(4, 6.5, 7), 'roca', XF + 2, -0.25, 0); K.carcasa(P.roca, 'roca');
  P.cesped = m(new THREE.BoxGeometry(15, 0.12, 7), 'cesped', -1.5, 3.06, 0); K.carcasa(P.cesped, 'cesped');

  // escudo de acero
  P.escudo = m(tuboX(R, R - 0.08, 3.4, XF - 3.6), 'escudo'); K.carcasa(P.escudo, 'escudo');

  // rueda de corte: disco, 6 radios, discos de acero y cono central
  P.cabeza = new THREE.Group(); P.cabeza.position.set(XF - 0.15, 0, 0); g.add(P.cabeza);
  m(cilX(R - 0.06, 0.2, 64), 'cabeza', 0, 0, 0, P.cabeza);
  const cono = new THREE.ConeGeometry(0.32, 0.45, 24).rotateZ(-Math.PI / 2); m(cono, 'radio', 0.32, 0, 0, P.cabeza);
  for (let i = 0; i < 6; i++) {
    const a = i * Math.PI / 3, br = new THREE.Group(); br.rotation.x = a; P.cabeza.add(br);
    m(new THREE.BoxGeometry(0.22, R - 0.15, 0.26), 'radio', 0.14, (R - 0.15) / 2, 0, br);
    for (const rr of [0.5, 0.88, 1.24]) {
      const d = m(new THREE.CylinderGeometry(0.12, 0.12, 0.06, 24), 'disco', 0.27, rr, 0, br); d.rotation.x = Math.PI / 2;
      if (i === 0 && rr === 1.24) P.disco = d;
    }
  }

  // tornillo sin fin: tubo y helice, de la cabeza (abajo) hacia atras (arriba)
  const A = new THREE.Vector3(XF - 0.45, -0.95, 0), B = new THREE.Vector3(XF - 4.6, -0.18, 0);
  P.tornillo = new THREE.Group(); P.tornillo.position.copy(A).lerp(B, 0.5); g.add(P.tornillo);
  P.tornillo.quaternion.setFromUnitVectors(new THREE.Vector3(1, 0, 0), A.clone().sub(B).normalize());
  const L = A.distanceTo(B);
  m(cilX(0.08, L, 16), 'tornillo', 0, 0, 0, P.tornillo);
  P.helice = new THREE.Group(); P.tornillo.add(P.helice);
  const pts = []; for (let i = 0; i <= 260; i++) { const u = i / 260, a = u * Math.PI * 2 * 11; pts.push(new THREE.Vector3(-L / 2 + u * L, Math.cos(a) * 0.2, Math.sin(a) * 0.2)); }
  m(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 520, 0.035, 6), 'tornillo', 0, 0, 0, P.helice);

  // cinta que saca la tierra hacia atras
  P.cinta = m(new THREE.BoxGeometry(XF - 4.3 + 9, 0.1, 0.7), 'cinta', (XF - 4.3 - 9) / 2, -0.25, 0);

  // gatos hidraulicos alrededor del escudo: empujan contra el ultimo anillo
  P.gatos = [];
  for (let i = 0; i < 8; i++) {
    const a = i * Math.PI / 4 + Math.PI / 8, gp = new THREE.Group();
    gp.position.set(XF - 3.35, Math.cos(a) * (R - 0.27), Math.sin(a) * (R - 0.27)); g.add(gp);
    m(cilX(0.11, 0.8, 16), 'cuerpo_gato', 0.4, 0, 0, gp);
    const vas = new THREE.Group(); gp.add(vas);
    m(cilX(0.065, 0.62, 12), 'gato', -0.31, 0, 0, vas);
    gp.userData.vas = vas; P.gatos.push(gp);
    if (i === 1) P.gato = gp;
  }

  // anillos de hormigon (6 dovelas cada uno). El primero se monta pieza a pieza.
  P.anillos = [];
  const W = 0.55, X0 = XF - 4.2;
  for (let i = 0; i <= N_ANILLOS; i++) {
    const an = new THREE.Group(); an.position.x = X0 - 0.58 * i; g.add(an); an.userData.dovelas = [];
    for (let k = 0; k < 6; k++) {
      const a0 = k * Math.PI / 3 + 0.012 + i * 0.4, a1 = (k + 1) * Math.PI / 3 - 0.012 + i * 0.4;
      const d = m(dovela(R, R - 0.18, W, a0, a1), 'hormigon', 0, 0, 0, an); K.carcasa(d, 'hormigon');
      d.userData.dir = new THREE.Vector3(0, Math.sin((a0 + a1) / 2), -Math.cos((a0 + a1) / 2));
      an.userData.dovelas.push(d);
    }
    P.anillos.push(an);
  }
  P.anillo = P.anillos[0];

  // terrones que caen del frente, suben por el tornillo y se van por la cinta
  const camino = [new THREE.Vector3(XF - 0.3, -1.05, 0), A, B, new THREE.Vector3(B.x - 0.1, -0.13, 0), new THREE.Vector3(-9, -0.13, 0)];
  const largos = camino.slice(1).map((p, i) => p.distanceTo(camino[i])), total = largos.reduce((a, b) => a + b);
  const punto = u => { let d = (u % 1) * total; for (let i = 0; i < largos.length; i++) { if (d <= largos[i]) return camino[i].clone().lerp(camino[i + 1], d / largos[i]); d -= largos[i]; } return camino.at(-1).clone(); };
  const N = 40, terron = new THREE.IcosahedronGeometry(0.1, 0);
  P.terrones = new THREE.InstancedMesh(terron, K.mat('tierra'), N); P.terrones.castShadow = true; g.add(P.terrones);
  const tmp = new THREE.Object3D();

  // t: segundos; f: {gira, tierra, empuje (0-1), monta (0-1)}
  function animar(t, f) {
    P.cabeza.rotation.x = f.gira ? t * 0.9 : 0;
    P.helice.rotation.x = f.gira ? -t * 4 : 0;
    for (let i = 0; i < N; i++) {
      const p = f.tierra ? punto(t * 0.045 + i / N) : new THREE.Vector3(0, -80, 0);
      tmp.position.copy(p); tmp.rotation.set(i, i * 2.3, t + i); tmp.scale.setScalar(0.7 + (i * 37 % 10) / 20); tmp.updateMatrix();
      P.terrones.setMatrixAt(i, tmp.matrix);
    }
    P.terrones.instanceMatrix.needsUpdate = true;
    for (const gp of P.gatos) { gp.userData.vas.position.x = -0.5 * suave(f.empuje); }
    P.anillo.userData.dovelas.forEach((d, k) => {    // cada dovela llega desde el centro del tunel, una detras de otra
      const q = suave((f.monta * 7 - k) / 1.4);
      d.position.copy(d.userData.dir).multiplyScalar(-(1 - q) * 1.1);
      d.position.x = (1 - q) * 0.6;
      d.visible = f.monta >= 1 || q > 0.001;
    });
  }
  return {grupo: g, P, animar};
}
