// Motor de coche de cuatro tiempos: port de motor/blender/mecanismos/motor_coche.py (mismas acciones, piezas y camaras),
// dentro de un coche fantasma aparcado en una calle de la ciudad (ESCALA: el coche mide como los del escenario).
import * as THREE from 'three';
import { kit } from '../bl.js';
import { V, lerp } from '../base.js';

const R_CIG = 0.45, L_BIELA = 1.5, Z_CIG = -0.9, Z_CULATA = 2.0;
const TIEMPOS = {admision: 0, compresion: 1, explosion: 2, escape: 3};
// Carroceria por secciones (como se modela un coche): en cada x una seccion redondeada entre abajo y arriba,
// con media anchura w; 'cierra' estrecha la parte alta (la cabina se mete hacia dentro).
const tramo = pts => x => { if (x <= pts[0][0]) return pts[0][1]; for (let i = 1; i < pts.length; i++) if (x <= pts[i][0]) { const [x0, a] = pts[i - 1], [x1, b] = pts[i], u = (x - x0) / (x1 - x0), q = u * u * (3 - 2 * u); return a + (b - a) * q; } return pts.at(-1)[1]; };
function seccionada(xs, abajo, arriba, ancho, cierra = 0, n = 5) {
  const M = 40, pos = [], idx = [];
  for (const x of xs) {
    const zb = abajo(x), zt = Math.max(zb + 0.001, arriba(x)), w = ancho(x), zc = (zb + zt) / 2, h = (zt - zb) / 2;
    for (let j = 0; j < M; j++) {
      const a = (j / M) * 2 * Math.PI, c = Math.cos(a), s = Math.sin(a);
      const y = Math.sign(c) * Math.abs(c) ** (2 / n), z = Math.sign(s) * Math.abs(s) ** (2 / n);
      pos.push(x, y * w * (1 - cierra * Math.max(0, z)), zc + z * h);
    }
  }
  for (let i = 0; i < xs.length - 1; i++) for (let j = 0; j < M; j++) {
    const a = i * M + j, b = i * M + (j + 1) % M, c = a + M, d = b + M; idx.push(a, b, c, b, d, c);
  }
  for (const [i, dir] of [[0, -1], [xs.length - 1, 1]]) {   // tapas delante y detras
    const k = pos.length / 3, x = xs[i]; pos.push(x, 0, (abajo(x) + Math.max(abajo(x) + 0.001, arriba(x))) / 2);
    for (let j = 0; j < M; j++) { const a = i * M + j, b = i * M + (j + 1) % M; if (dir > 0) idx.push(k, a, b); else idx.push(k, b, a); }
  }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx); g.computeVertexNormals(); return g;
}
const pasos = (a, b, k) => Array.from({length: k + 1}, (_, i) => a + (b - a) * i / k);
const VUELTA = 4 * Math.PI, VEL = {rapido: 14, general: 2.5, lejos: 2.5};
// Angulo del cigueñal continuo en todo el video (antes saltaba al cambiar de frase y el piston se "teletransportaba"):
// en cada tiempo se recorre su media vuelta; en las demas frases gira a su velocidad y ajusta las vueltas
// para llegar en fase al tiempo siguiente.
let TABLA = null;
function angulo(k, p, guion) {
  if (!TABLA) {
    TABLA = []; let th = 0;
    guion.forEach(({a, dur}, j) => {
      let d;
      if (a in TIEMPOS) d = Math.PI;
      else {
        d = (VEL[a] ?? 4) * dur;
        if (guion[j + 1]?.a in TIEMPOS) {   // llegar justo al inicio del tiempo siguiente
          let r = ((Math.PI * TIEMPOS[guion[j + 1].a] - th - d) % VUELTA + VUELTA) % VUELTA;
          if (r > VUELTA / 2 && d + r - VUELTA > Math.PI) r -= VUELTA;
          d += r;
        }
      }
      TABLA.push({th, d, dur}); th += d;
    });
    TABLA.forEach((e, j) => {   // velocidad al entrar y al salir igual que la frase de al lado: frena sin tirones
      const v = x => x && x.d / Math.max(x.dur, 0.01), propia = v(e);
      e.v0 = guion[j].a in TIEMPOS || !TABLA[j - 1] ? propia : v(TABLA[j - 1]);
      e.v1 = guion[j].a in TIEMPOS || !TABLA[j + 1] ? propia : v(TABLA[j + 1]);
    });
  }
  const {th, d, dur, v0, v1} = TABLA[k], p2 = p * p, p3 = p2 * p;
  return th + (p3 - 2 * p2 + p) * dur * v0 + (3 * p2 - 2 * p3) * d + (p3 - p2) * dur * v1;
}
export const ACCIONES = ['general', 'por_dentro', 'funciona', 'admision', 'compresion', 'explosion', 'escape', 'rapido', 'despiece', 'de_cerca', 'gira', 'lejos'];
export const PIEZAS = ['piston', 'biela', 'ciguenal', 'valvula_adm', 'valvula_esc', 'bujia', 'mezcla', 'cilindro', 'culata', 'volante'];
export const CENTRO = [0, 0, 0.5], TAM = 2.3, CERRADAS = ['general', 'lejos'], SUELO_CAMARA = -2.3, ESCALA = 0.08;
export const ESCENARIO = 'ciudad', CAJA = {x0: -3, x1: 3, z0: -2, z1: 2, suelo: -2.6 * ESCALA, calle: -1.3, plaza: 2.6};

export function construir(K) {
  const B = kit(K), M = B.M, hijo = B.hijo;
  // el coche alrededor del motor (contexto): carroceria por secciones con capo, cabina de cristal mas estrecha,
  // techo y montantes; se desvanece poco a poco al entrar (antes era una caja y desaparecia de golpe)
  const PINT = B.mat('pintura', [0.62, 0.07, 0.05], 0.5, 0.25), VID = B.mat('vidrio_coche', [0.16, 0.24, 0.32], 0.6, 0.05, null, 0, 0, 0.8);
  const ancho = tramo([[-6.0, 2.15], [-5.0, 2.5], [-3.0, 2.62], [7.5, 2.62], [9.3, 2.45], [9.75, 2.25]]);
  const cintura = tramo([[-6.0, 1.0], [-5.6, 2.2], [-4.6, 2.9], [-1.5, 3.45], [2.3, 3.75], [8.0, 3.85], [9.3, 3.55], [9.75, 2.4]]);
  const techo = tramo([[2.1, 3.75], [4.6, 5.95], [5.5, 6.2], [7.4, 6.15], [8.3, 5.7], [9.0, 3.85]]);
  const arco = c => [[c - 1.45, -0.95], [c - 1.3, -0.45], [c - 0.85, -0.05], [c, 0.12], [c + 0.85, -0.05], [c + 1.3, -0.45], [c + 1.45, -0.95]];   // pasos de rueda
  const bajo = tramo([[-6.0, -0.45], [-5.2, -0.95], ...arco(-3.5), ...arco(6.6), [8.9, -0.95], [9.75, -0.4]]);
  const coche = B.malla('coche', seccionada(pasos(-6.0, 9.75, 140), bajo, cintura, ancho, 0, 9), PINT);
  const cabina = B.malla('cabina', seccionada(pasos(2.1, 8.9, 50), x => cintura(x) - 0.3, techo, x => ancho(x) - 0.12, 0.28, 6), VID);
  const tejado = B.malla('tejado', seccionada(pasos(4.5, 8.3, 30), x => techo(x) - 0.22, x => techo(x) + 0.04, x => (ancho(x) - 0.12) * 0.74, 0, 8), PINT);
  const cocheP = [coche, cabina, tejado];
  for (const y of [-1, 1]) {
    cocheP.push(B.caja(`maneta${y}`, 5.6, 6.1, y * 2.63 - 0.04, y * 2.63 + 0.04, 3.05, 3.2, B.mat('cromo', [0.85, 0.86, 0.9], 1, 0.15)),
      B.caja(`espejo${y}`, 2.5, 2.75, y * 2.7 - 0.18, y * 2.7 + 0.18, 3.85, 4.1, PINT),
      B.caja(`puerta${y}`, 5.3, 5.33, y * 2.62 - 0.03, y * 2.62 + 0.03, -0.5, 3.6, B.mat('junta', [0.15, 0.02, 0.02], 0, 0.6)));
  }
  const ruedas = [];
  for (const x of [-3.5, 6.6]) for (const y of [-2.3, 2.3]) {
    ruedas.push(B.cil(`rueda${x}${y}`, 1.15, 0.7, [x, y, -1.45], [Math.PI / 2, 0, 0], B.mat('goma_coche', [0.05, 0.05, 0.06], 0, 0.8)));
    ruedas.push(B.cil(`llanta${x}${y}`, 0.62, 0.74, [x, y, -1.45], [Math.PI / 2, 0, 0], B.mat('llanta', [0.75, 0.77, 0.8], 1, 0.2)));
  }
  cocheP.push(...ruedas,
    B.caja('paragolpes_d', -6.1, -5.8, -1.9, 1.9, -0.6, -0.2, B.mat('plastico', [0.08, 0.08, 0.09], 0, 0.6)),
    B.caja('paragolpes_t', 9.55, 9.85, -1.9, 1.9, -0.55, -0.15, B.mat('plastico', [0.08, 0.08, 0.09], 0, 0.6)),
    B.caja('rejilla', -6.05, -5.85, -1.1, 1.1, 0.0, 0.8, B.mat('rejilla', [0.12, 0.12, 0.14], 0.8, 0.4)));
  for (const y of [-1.85, 1.85]) {
    cocheP.push(B.caja(`faro${y}`, -5.85, -5.45, y - 0.45, y + 0.45, 1.25, 1.65, B.mat('faro', [1, 0.95, 0.8], 0, 0.2, [1, 0.92, 0.7], 2.5)));
    cocheP.push(B.caja(`piloto${y}`, 9.45, 9.72, y - 0.4, y + 0.4, 1.9, 2.4, B.mat('piloto', [0.9, 0.05, 0.04], 0, 0.3, [1, 0.08, 0.04], 1.8)));
  }
  cocheP.forEach(o => { o.userData.op0 = o.material.opacity; });   // fijado al construir: igual en todas las maquinas
  const fundir = o => { o.material.transparent = true; o.material.depthWrite = o.material.opacity > 0.99; o.visible = o.material.opacity > 0.01; };
  const MET = B.mat('bloque', [0.55, 0.6, 0.66], 0.8, 0.35);
  B.carcasa(B.tubo('cilindro', 0.78, 0.62, 2.4, [0, 0, 0.8], MET), 'metal');
  const cul = B.carcasa(B.caja_hueca('culata', -0.95, 0.95, -0.85, 0.85, Z_CULATA, 2.75, 0.1, MET), 'metal');
  const tapa = B.carcasa(B.caja('tapa_balancines', -0.9, 0.9, -0.6, 0.6, 2.75, 3.45, MET), 'metal');
  const carter = B.carcasa(B.caja_hueca('carter', -1.3, 1.3, -0.9, 0.9, -2.0, -0.4, 0.08, MET), 'metal');
  B.caja('aceite', -1.22, 1.22, -0.82, 0.82, -1.95, -1.6, B.mat('aceite', [0.35, 0.2, 0.04], 0, 0.15, [0.5, 0.28, 0.05], 0.6, 0, 0.8));
  // piston pulido con aros oscuros y bulon; biela de acero azulado; ciguenal oscuro con contrapesos
  const PIST = B.mat('piston_m', [0.82, 0.84, 0.88], 1, 0.2), AZUL = B.mat('biela_m', [0.22, 0.36, 0.62], 0.8, 0.3), OSC = B.mat('cig_m', [0.16, 0.17, 0.2], 0.9, 0.35);
  const piston = B.cil('piston', 0.6, 0.75, [0, 0, 0], [0, 0, 0], PIST);
  for (let k = 0; k < 3; k++) hijo(piston, B.cil(`aro${k}`, 0.608, 0.045, [0, 0, 0.25 - k * 0.12], [0, 0, 0], M.negro));
  hijo(piston, B.cil('bulon', 0.1, 1.0, [0, 0, -0.15], [Math.PI / 2, 0, 0], M.acero));
  const biela = B.caja('biela', -0.09, 0.09, -0.07, 0.07, -L_BIELA / 2, L_BIELA / 2, AZUL);
  hijo(biela, B.cil('biela_ojo', 0.16, 0.16, [0, 0, -L_BIELA / 2], [Math.PI / 2, 0, 0], AZUL));
  hijo(biela, B.cil('biela_ojo2', 0.12, 0.16, [0, 0, L_BIELA / 2], [Math.PI / 2, 0, 0], AZUL));
  const cig = B.vacio('ciguenal_piv', [0, 0, Z_CIG]);
  hijo(cig, B.cil('ciguenal', 0.16, 2.2, [0, 0, 0], [Math.PI / 2, 0, 0], OSC));
  for (const y of [-0.22, 0.22]) {
    hijo(cig, B.caja(`brazo${y}`, -0.25, 0.25, y - 0.06, y + 0.06, -0.1, R_CIG + 0.15, OSC));
    hijo(cig, B.cil(`contrapeso${y}`, 0.55, 0.12, [0, y, -0.25], [Math.PI / 2, 0, 0], OSC)).scale.set(1, 1, 1);
  }
  hijo(cig, B.cil('muneca', 0.12, 0.5, [0, 0, R_CIG], [Math.PI / 2, 0, 0], M.acero));
  hijo(cig, B.rueda_dentada('volante', 0.9, 60, 0.16, OSC, 'Y')).position.set(0, 0.95, 0);
  hijo(cig, B.rueda_dentada('pinon_distribucion', 0.25, 16, 0.08, M.laton, 'Y')).position.set(0, 1.15, 0);
  // valvulas (admision azulada, escape rojiza por el calor), muelles, arboles de levas y correa
  const VCOL = {valvula_adm: B.mat('vadm', [0.35, 0.6, 1], 0.7, 0.3, [0.2, 0.45, 1], 0.4), valvula_esc: B.mat('vesc', [0.9, 0.4, 0.2], 0.7, 0.3, [1, 0.35, 0.1], 0.4)};
  const valvulas = [['valvula_adm', -0.32], ['valvula_esc', 0.32]].map(([nombre, x]) => {
    const v = B.vacio(nombre + '_piv', [x, 0, Z_CULATA]);
    hijo(v, B.cil(nombre, 0.2, 0.06, [0, 0, -0.03], [0, 0, 0], VCOL[nombre]));
    hijo(v, B.cil(nombre + '_vastago', 0.04, 1.0, [0, 0, 0.5], [0, 0, 0], M.acero));
    B.muelle(nombre + '_muelle', 0.1, 0.45, 6, 0.015, M.laton).position.set(x, 0, Z_CULATA + 0.45);
    return [v, x];
  });
  const levas = [-0.32, 0.32].map((x, i) => {
    const g = B.vacio(`leva_piv${i}`, [x, 0, Z_CULATA + 1.13]);
    hijo(g, B.cil(`arbol_levas${i}`, 0.06, 1.1, [0, 0, 0], [Math.PI / 2, 0, 0], OSC));
    const l = hijo(g, B.cil(`leva${i}`, 0.12, 0.14, [0, 0, 0], [Math.PI / 2, 0, 0], M.acero)); l.scale.set(1, 1.6, 1); l.position.set(0, 0, 0.05);
    hijo(g, B.rueda_dentada(`pinon_leva${i}`, 0.25, 16, 0.08, M.laton, 'Y')).position.set(0, 1.15, 0);
    return g;
  });
  B.curva('correa', [[-0.32, 1.15, Z_CULATA + 1.4], [0.32, 1.15, Z_CULATA + 1.4], [0.6, 1.15, Z_CULATA + 1.1], [0.3, 1.15, Z_CIG - 0.2], [-0.3, 1.15, Z_CIG - 0.2], [-0.6, 1.15, Z_CULATA + 1.1], [-0.32, 1.15, Z_CULATA + 1.4]], 0.025, M.goma);
  // tubos de admision (azul) y escape (oxido), y el cable de la bujia
  B.curva('admision', [[-0.4, 0, Z_CULATA + 0.35], [-1.2, 0, Z_CULATA + 0.5], [-1.9, 0, Z_CULATA + 1.1], [-2.3, 0, Z_CULATA + 1.2]], 0.16, B.mat('tubo_adm', [0.2, 0.45, 0.85], 0.4, 0.4, null, 0, 0, 0.75));
  B.curva('escape', [[0.4, 0, Z_CULATA + 0.35], [1.2, 0, Z_CULATA + 0.4], [1.8, 0, Z_CULATA - 0.3], [2.1, 0, -1.2]], 0.16, B.mat('tubo_esc', [0.45, 0.22, 0.12], 0.6, 0.6));
  B.curva('cable_bujia', [[0, 0, Z_CULATA + 0.75], [0.1, 0.4, Z_CULATA + 1.6], [0.8, 0.8, Z_CULATA + 1.9]], 0.03, B.mat('cable', [0.7, 0.05, 0.04], 0, 0.5));
  const bu = B.vacio('bujia_piv', [0, 0, Z_CULATA]);
  hijo(bu, B.cil('bujia', 0.08, 0.5, [0, 0, 0.5], [0, 0, 0], M.blanco)); hijo(bu, B.cil('bujia_rosca', 0.1, 0.3, [0, 0, 0.12], [0, 0, 0], M.acero_o));
  const chispa = hijo(bu, B.esfera('chispa', 0.09, [0, 0, -0.08], B.mat('chispa', [0.7, 0.9, 1], 0, 0.3, [0.6, 0.85, 1], 2.5), 16));
  const GAS = B.mat('gas', [0.2, 0.5, 1], 0, 0.3, [0.3, 0.55, 1], 0.6, 0, 0.85);
  const mezcla = B.cil('mezcla', 0.6, 1.0, [0, 0, 0], [0, 0, 0], GAS); mezcla.renderOrder = 6;
  const COL = [[[0.02, 0.25, 0.9], 0.25], [[0.08, 0.3, 1], 0.35], [[1, 0.32, 0.04], null], [[0.22, 0.22, 0.25], 0.05]];
  return {
    grupo: B.raiz, piezas: B.n,
    separa: [[cul, [0, 0, 1.4]], [tapa, [0, 0, 2.0]], ...levas.map(l => [l, [0, 0, 2.0]]), [carter, [0, 0, -0.6]], [piston, [0, -0.6, 0.6]], [biela, [0, -1.1, 0.1]], [cig, [0, 0, -1.2]], [bu, [0, 0, 2.6]],
      ...valvulas.map(([v, x]) => [v, [x * 1.5, 0, 2.2]])],
    animar(a, p, t, k, guion) {
      const op = ['general', 'lejos'].includes(a) ? 1 : a === 'por_dentro' ? Math.max(0, 1 - p / 0.35) ** 1.5 : 0;   // en los primeros planos el coche taparia el motor
      cocheP.forEach(o => { o.material.opacity = op * o.userData.op0; fundir(o); });
      const th = angulo(k, p, guion);
      const fi = ((th % (4 * Math.PI)) + 4 * Math.PI) % (4 * Math.PI);
      const px = R_CIG * Math.sin(th), pz = Z_CIG + R_CIG * Math.cos(th), zp = pz + Math.sqrt(L_BIELA ** 2 - px ** 2);
      cig.rotation.set(0, th, 0);
      piston.position.set(0, 0, zp + 0.15);
      biela.position.set(px / 2, 0, (pz + zp) / 2); biela.rotation.set(0, Math.atan2(-px, zp - pz), 0);
      const techo = zp + 0.15 + 0.375;
      mezcla.position.set(0, 0, (techo + Z_CULATA) / 2); mezcla.scale.set(1, 1, Math.max(0.01, Z_CULATA - techo));
      const tiempo = Math.min(3, Math.floor(fi / Math.PI)), u = fi / Math.PI - tiempo;
      valvulas.forEach(([v, x], i) => { const abre = (tiempo === 0 && i === 0) || (tiempo === 3 && i === 1); v.position.set(x, 0, Z_CULATA - (abre ? 0.22 * Math.sin(Math.PI * u) : 0)); });
      const [c, fz] = COL[tiempo];
      const g = mezcla.material;   // (el estilo clona los materiales: se usa el de la malla)
      g.color.setRGB(...c); g.emissive.setRGB(...c); g.emissiveIntensity = 2.5 * (fz ?? (1 + (0.35 - 1) * u)); g.opacity = 0.85; g.depthWrite = true;
      levas.forEach(l => l.rotation.set(0, th / 2 + Math.PI, 0));
      chispa.scale.setScalar(tiempo === 2 && u < 0.12 ? 1 : 0.01);
    },
    plano(a, p, q) {
      if (a === 'general') return [lerp(V(-13, -17, 7), V(-12, -15.5, 6.2), q), V(1.5, 0, 1.0), 40];
      if (a === 'de_cerca') return [lerp(V(-1.6, -3.4, 2.6), V(-1.1, -2.8, 2.3), q), V(0, 0, 1.8), 50];
      if (a in TIEMPOS) return [lerp(V(-2.4, -7.6, 1.8), V(-2.0, -7.0, 1.5), q), V(0, 0, 0.6), 50];
      if (a === 'despiece') return [lerp(V(-2.6, -8.5, 2.2), V(-3.2, -10, 2.6), q), V(0, 0, 0.8), 50];
      return null;
    },
  };
}
