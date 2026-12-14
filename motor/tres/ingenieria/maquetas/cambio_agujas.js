// Cambio de agujas (desvio de tren), hecho para three.js: la via recta va a lo largo de X y el desvio se abre hacia +Y.
// Un motor junto a la via mueve las dos agujas a la vez; un bogie pasa por el desvio. Cada pieza con su color:
// carriles plata, agujas azules, corazon morado, contracarriles naranja, tirantes amarillos, motor rojo, engranajes verdes.
// Medido en metros con U = 2 unidades por metro (ancho de via 1,435 m). Coordenadas de Blender (Z arriba, delante = -Y).
import * as THREE from 'three';
import { kit } from '../bl.js';
import { V, lerp, suave } from '../base.js';

const U = 2, R = 60, XT = 34, L = 12, HUECO = 0.25, HR = 0.34;   // radio del desvio, fin de la curva, largo de aguja, hueco, alto del carril
const G = 1.505, G0 = 1.365;                                     // cara de fuera de los carriles de apoyo y de dentro de las agujas
const d = x => x <= 0 ? 0 : x <= XT ? x * x / (2 * R) : XT * XT / (2 * R) + (x - XT) * XT / R;      // eje del desvio
const recta = s => [s, 0], desvio = s => [s, d(s)];
const XF = Math.sqrt(4 * G0 * R);                                // corazon: donde se cruzan los dos carriles de dentro
export const ACCIONES = ['general', 'por_dentro', 'funciona', 'agujas', 'motor', 'cerrojo', 'corazon', 'pestana', 'calefaccion', 'despiece', 'de_cerca', 'gira', 'lejos'];
export const PIEZAS = ['aguja_recta', 'aguja_desvio', 'carril_apoyo', 'corazon', 'contracarril', 'tirante', 'motor_agujas', 'barra_mando', 'cerrojo', 'calefactor', 'traviesa', 'senal', 'bogie'];
export const CENTRO = [6, 0, 0.4], TAM = 3, CERCA = 0.9, ALEJA = 1, CERRADAS = ['general', 'lejos'], SUELO_CAMARA = 0.5, ESCALA = 0.15;
export const ESCENARIO = 'via', CAJA = {x0: -3, x1: 6, z0: -2.4, z1: 1.2, suelo: -1.0 * 0.15, hilo: 1.7, postes: [-14, -6.5, 9.5, 17, 24.5]};

// perfil de carril (lateral, alto): patin, alma y cabeza
const PERFIL = [[-0.15, 0], [0.15, 0], [0.15, 0.03], [0.025, 0.07], [0.025, 0.24], [0.07, 0.26], [0.07, HR], [-0.07, HR], [-0.07, 0.26], [-0.025, 0.24], [-0.025, 0.07], [-0.15, 0.03]];
// barre un perfil a lo largo de un camino del plano (centro(s) -> [x, y]) desplazado `off` hacia la izquierda; ancho(s) estrecha
function barrer(centro, s0, s1, off, perfil = PERFIL, ancho = () => 1, paso = 0.4) {
  const n = Math.max(2, Math.ceil((s1 - s0) / paso) + 1), anillos = [];
  for (let i = 0; i < n; i++) {
    const s = s0 + (s1 - s0) * i / (n - 1), [x, y] = centro(s), [xa, ya] = centro(s + 0.01), tx = xa - x, ty = ya - y, l = Math.hypot(tx, ty), nx = -ty / l, ny = tx / l, w = ancho(s);
    anillos.push(perfil.map(([q, h]) => [x + nx * (off + q * w), y + ny * (off + q * w), h]));
  }
  const pos = [], m = perfil.length;
  for (let i = 1; i < n; i++) for (let j = 0; j < m; j++) { const a = anillos[i - 1][j], b = anillos[i - 1][(j + 1) % m], c = anillos[i][(j + 1) % m], e = anillos[i][j]; pos.push(...a, ...b, ...c, ...a, ...c, ...e); }
  const tri = THREE.ShapeUtils.triangulateShape(perfil.map(([q, h]) => new THREE.Vector2(q, h)), []);
  for (const an of [anillos[0], anillos[n - 1]]) for (const [a, b, c] of tri) pos.push(...an[a], ...an[b], ...an[c]);
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.computeVertexNormals(); return g;
}

export function construir(K) {
  const B = kit(K), M = B.M, hijo = B.hijo;
  const doble = m => { m.side = THREE.DoubleSide; return m; };
  const PLATA = doble(B.mat('carril_m', [0.72, 0.74, 0.78], 1, 0.28)), AZUL = doble(B.mat('aguja_m', [0.2, 0.55, 1], 0.8, 0.25)),
    MORADO = doble(B.mat('corazon_m', [0.62, 0.25, 0.85], 0.7, 0.3)), NARANJA = doble(B.mat('contra_m', [1, 0.5, 0.08], 0.6, 0.35));
  const carril = (nombre, centro, s0, s1, off, m, ancho, paso) => B.malla(nombre, barrer(centro, s0, s1, off, PERFIL, ancho, paso), m);
  // carriles de apoyo (los de fuera) y cerrados, de -70 a 80 en la recta y hasta 75 en el desvio
  carril('carril_apoyo', recta, -160, 220, -G, PLATA, undefined, 4);
  carril('apoyo_desvio', desvio, -160, 140, G, PLATA);
  carril('cerrado_recta', recta, L, XF - 0.6, G0, PLATA);
  carril('cerrado_desvio', desvio, L, XF - 0.6, -G0, PLATA);
  carril('salida_recta', recta, XF + 0.2, 220, G0, PLATA, undefined, 4);
  carril('salida_desvio', desvio, XF + 0.2, 140, -G0, PLATA);
  // agujas: giran sobre el talon (x = L); la punta se afila
  const afila = s => 0.35 + 0.65 * suave(s / 4);
  const pivA = B.vacio('piv_aguja_recta', [L, G0, 0]), pivB = B.vacio('piv_aguja_desvio', [L, d(L) - G0, 0]);
  const agA = hijo(pivA, carril('aguja_recta', recta, 0, L, G0, AZUL, afila)); agA.position.set(-L, -G0, 0);
  const agB = hijo(pivB, carril('aguja_desvio', desvio, 0, L, -G0, AZUL, afila)); agB.position.set(-L, -(d(L) - G0), 0);
  // corazon (pieza de acero al manganeso) con sus carriles de pata de liebre, y contracarriles enfrente
  const nariz = []; for (let s = XF - 0.2; s <= XF + 4; s += 0.4) nariz.push([s, G0 + 0.05]); for (let s = XF + 4; s >= XF - 0.2; s -= 0.4) nariz.push([s, d(s) - G0 - 0.05]);
  B.malla('corazon', new THREE.ExtrudeGeometry(new THREE.Shape(nariz.map(([x, y]) => new THREE.Vector2(x, y))), {depth: 0.12, bevelEnabled: false}), MORADO).position.z = 0.2;
  B.caja('corazon_base', XF - 1.5, XF + 4.5, G0 - 0.4, G0 + 0.9, 0.0, 0.12, MORADO);
  carril('pata_liebre_r', recta, XF - 2.2, XF + 2.5, G0 - 0.16, MORADO, () => 0.8);
  carril('pata_liebre_d', desvio, XF - 2.2, XF + 2.5, -G0 + 0.16, MORADO, () => 0.8);
  carril('contracarril', recta, XF - 2.5, XF + 3, -G + 0.24, NARANJA, () => 0.7);
  carril('contracarril_d', desvio, XF - 2.5, XF + 3, G - 0.24, NARANJA, () => 0.7);
  // traviesas de hormigon (largas en el desvio), placas, clips verdes y placas de deslizamiento doradas bajo las agujas
  const HORM = B.mat('traviesa_m', [0.2, 0.19, 0.17], 0, 0.85), CLIP = B.mat('clip_m', [0.15, 0.75, 0.3], 0.4, 0.4), ORO = B.mat('placa_desl', [0.95, 0.72, 0.2], 1, 0.25);
  const trav = [], clips = [], placas = [];
  for (let x = -160; x < 220; x += 1.2) {
    const yi = -G - 0.9, yo = x > 0 && x < XF + 6 ? d(x) + G + 0.9 : G + 0.9;
    trav.push([x, (yi + yo) / 2, yo - yi, 0]);
    if (x > XF + 6 && x < 140) { const a = Math.atan(x > XT ? XT / R : x / R); trav.push([x, d(x), 2 * G + 1.8, a]); }
    for (const y of [-G, x > 0 ? d(x) + G : G]) clips.push([x, y]);
    if (x > 0.3 && x < L) placas.push([x, G0], [x, d(x) - G0]);
  }
  const inst = (nombre, geo, m, lista, f) => { const o = new THREE.InstancedMesh(geo, m, lista.length), q = new THREE.Object3D(); lista.forEach((v, i) => { f(q, v); q.updateMatrix(); o.setMatrixAt(i, q.matrix); });
    o.name = nombre; o.userData.parte = nombre; o.castShadow = o.receiveShadow = true; B.raiz.add(o); B.n[nombre] = o; return o; };
  inst('traviesa', new THREE.BoxGeometry(0.52, 1, 0.4), HORM, trav, (q, [x, y, l, a]) => { q.position.set(x, y, -0.2); q.scale.set(1, l, 1); q.rotation.set(0, 0, a); });
  inst('clips', new THREE.BoxGeometry(0.3, 0.5, 0.08), CLIP, clips, (q, [x, y]) => { q.position.set(x, y, 0.04); });
  inst('placas_desl', new THREE.BoxGeometry(0.36, 0.42, 0.04), ORO, placas, (q, [x, y]) => { q.position.set(x, y, 0.0); });
  // balasto: piedras sueltas entre traviesas
  const piedras = []; let sem = 7; const rn = () => (sem = (sem * 16807) % 2147483647) / 2147483647;
  for (let i = 0; i < 14000; i++) { const x = -40 + rn() * 110, y = -G - 2.4 + rn() * ((x > 0 ? d(Math.min(x, 75)) : 0) + 2 * G + 4.8); piedras.push([x, y, rn(), rn()]); }
  inst('balasto', new THREE.DodecahedronGeometry(0.1, 0), B.mat('piedra_m', [0.09, 0.075, 0.06], 0, 0.95), piedras, (q, [x, y, a, b]) => { q.position.set(x, y, -0.12 + 0.06 * a); q.rotation.set(a * 6, b * 6, a * b * 6); q.scale.setScalar(0.45 + 0.5 * b); });
  B.malla('lecho_desvio', barrer(desvio, 12, 140, 0, [[-3.4, -1.0], [3.4, -1.0], [3.4, -0.14], [-3.4, -0.14]], () => 1, 2), B.mat('lecho_d', [0.05, 0.04, 0.035], 0, 1));
  B.caja('lecho', -160, 220, -G - 2.6, G + 2.6, -1.0, -0.14, B.mat('lecho_m', [0.05, 0.04, 0.035], 0, 1));
  // tirantes (amarillos) que unen las dos agujas y mueven las dos a la vez
  const AMA = B.mat('tirante_m', [1, 0.82, 0.1], 0.5, 0.35);
  const tirantes = [0.7, 3.8].map((x, j) => B.caja(j ? `tirante${j}` : 'tirante', x - 0.08, x + 0.08, -G0 - 0.1, G0 + 0.1, 0.1, 0.18, AMA));
  // motor de agujas al lado de la via: caja que se abre, motor electrico rojo, reductora verde, barra de mando y comprobadores
  const MX = 2.4, MY = -G - 1.9;
  B.caja('caja_motor', MX - 1.6, MX + 1.6, MY - 0.75, MY + 0.75, -0.25, 0.75, doble(B.mat('caja_motor_m', [0.1, 0.16, 0.25], 0.5, 0.45, null, 0, 0, 0.22)));
  const tapa = B.caja('tapa_motor', MX - 1.65, MX + 1.65, MY - 0.8, MY + 0.8, 0.75, 0.85, B.mat('tapa_m', [0.95, 0.65, 0.05], 0.4, 0.4));
  B.cil('motor_agujas', 0.32, 1.0, [MX - 0.8, MY + 0.1, 0.3], [0, Math.PI / 2, 0], B.mat('motor_m', [0.85, 0.1, 0.08], 0.4, 0.35));
  const rotor = B.vacio('rotor_motor', [MX - 0.8, MY + 0.1, 0.3]);
  for (let k = 0; k < 6; k++) { const a = k * Math.PI / 3; hijo(rotor, B.caja(`rayo_motor${k}`, -0.52, -0.5, -0.02, 0.02, -0.25, 0.25, M.blanco)).rotation.set(a, 0, 0); }
  hijo(rotor, B.cil('eje_motor', 0.05, 1.5, [0.2, 0, 0], [0, Math.PI / 2, 0], M.acero));
  const VERDE = B.mat('engranaje_m', [0.2, 0.85, 0.35], 0.6, 0.3), VERDE2 = B.mat('engranaje2_m', [0.55, 0.95, 0.2], 0.6, 0.3);
  const e1 = B.rueda_dentada('engranaje1', 0.16, 12, 0.1, VERDE, 'X'); e1.position.set(MX - 0.15, MY + 0.1, 0.3);
  const e2 = B.rueda_dentada('engranaje2', 0.42, 30, 0.1, VERDE2, 'X'); e2.position.set(MX - 0.15, MY + 0.1 + 0.58, 0.3);
  B.caja('reductora', MX - 0.3, MX, MY - 0.45, MY + 1.1, -0.2, 0.75, doble(B.mat('reductora_m', [0.2, 0.7, 0.35], 0.3, 0.4, null, 0, 0, 0.25)));
  const mando = B.caja('barra_mando', MX + 0.35, MX + 0.6, MY - 0.6, -G0 + 0.15, 0.12, 0.26, B.mat('mando_m', [1, 0.45, 0.05], 0.6, 0.3));
  const comprobA = B.caja('comprobador', MX + 0.9, MX + 1.0, MY - 0.4, -G0 - 0.25, 0.18, 0.24, B.mat('compr_m', [0.2, 0.9, 1], 0.6, 0.3));
  const CER = B.mat('cerrojo_m', [1, 0.15, 0.45], 0.6, 0.3);
  const cerrojos = [[0.35, -G], [0.35, G]].map(([x, y], j) => { const p = B.vacio(j ? 'piv_cerrojo2' : 'piv_cerrojo', [x, y + (j ? 0.35 : -0.35), 0.06]);
    hijo(p, B.caja(j ? 'cerrojo2' : 'cerrojo', -0.12, 0.12, -0.05, 0.05, 0, 0.35, CER)); hijo(p, B.caja(`gancho${j}`, -0.12, 0.12, j ? -0.35 : 0.05, j ? -0.05 : 0.35, 0.28, 0.36, CER)); return p; });
  // calefactores: tiras rojas en el patin de los carriles de apoyo (se encienden con nieve)
  const CAL = B.mat('calefactor_m', [0.4, 0.04, 0.02], 0.3, 0.4, [1, 0.12, 0.02], 0.1);
  const cal = [B.malla('calefactor', barrer(recta, 0, L, -G + 0.12, [[-0.03, 0.02], [0.03, 0.02], [0.03, 0.07], [-0.03, 0.07]]), CAL),
               B.malla('calefactor2', barrer(desvio, 0, L, G - 0.12, [[-0.03, 0.02], [0.03, 0.02], [0.03, 0.07], [-0.03, 0.07]]), CAL)];
  const NIEVE = B.mat('nieve', [0.9, 0.95, 1], 0, 0.6, [0.6, 0.7, 0.9], 0.4), VAPOR = B.mat('vapor', [0.9, 0.9, 0.95], 0, 0.8, null, 0, 0, 0.35);
  const copos = Array.from({length: 46}, (_, i) => B.esfera(`copo${i}`, 0.04, [0, 0, -80], NIEVE, 8));
  const vapor = Array.from({length: 18}, (_, i) => B.esfera(`vapor${i}`, 0.12, [0, 0, -80], VAPOR, 10));
  // senal: verde con via recta, amarilla con desvio
  B.cil('senal', 0.06, 3.0, [-8, -G - 2.0, 1.5], [0, 0, 0], B.mat('mastil_m', [0.2, 0.2, 0.22], 0.6, 0.5));
  B.caja('cabeza_senal', -8.22, -7.78, -G - 2.2, -G - 1.85, 2.4, 3.3, M.negro);
  const lv = B.esfera('luz_verde', 0.11, [-8, -G - 2.22, 3.08], B.mat('luz_verde_m', [0.1, 1, 0.3], 0, 0.3, [0.1, 1, 0.3], 0.01), 14);
  const la = B.esfera('luz_amarilla', 0.11, [-8, -G - 2.22, 2.65], B.mat('luz_amarilla_m', [1, 0.75, 0.05], 0, 0.3, [1, 0.7, 0.05], 0.01), 14);
  // bogie que pasa: bastidor azul, ejes con ruedas de pestana, cajas de grasa amarillas, muelles rojos y zapatas
  const bogie = B.vacio('bogie', [0, 0, 0]);
  const RAD = 0.92, perfilR = [[0.25, -0.14], [0.9, -0.14], [0.92, 0.06], [1.0, 0.09], [1.0, 0.12], [0.94, 0.14], [0.25, 0.14]];
  const ACERO = B.mat('rueda_m', [0.8, 0.8, 0.82], 1, 0.25), BAS = B.mat('bastidor_m', [0.15, 0.25, 0.6], 0.5, 0.4), ROJO = B.mat('muelle_m', [1, 0.15, 0.1], 0.5, 0.35);
  const ruedas = [];
  for (const ex of [-2.5, 2.5]) {
    const eje = hijo(bogie, B.vacio(`eje${ex}`, [ex, 0, HR + RAD]));
    hijo(eje, B.cil(`eje_bogie${ex}`, 0.09, 3.8, [0, 0, 0], [Math.PI / 2, 0, 0], M.acero));
    for (const s of [-1, 1]) {
      const w = hijo(eje, B.malla(`rueda${ex}${s}`, new THREE.LatheGeometry(perfilR.map(([r, a]) => new THREE.Vector2(r, a)), 48), ACERO));
      w.position.set(0, s * 1.42, 0); w.scale.set(1, -s, 1);
      for (let k = 0; k < 6; k++) hijo(w, B.caja(`radio${ex}${s}${k}`, -0.03, 0.03, -0.145, -0.14, 0.3, 0.85, M.negro)).rotation.set(0, k * Math.PI / 3, 0);
    }
    ruedas.push(eje);
    for (const s of [-1, 1]) {
      hijo(bogie, B.caja(`caja_grasa${ex}${s}`, ex - 0.25, ex + 0.25, s * 1.85 - 0.18, s * 1.85 + 0.18, HR + RAD - 0.25, HR + RAD + 0.25, M.amarillo));
      const mu = hijo(bogie, B.muelle(`muelle${ex}${s}`, 0.14, 0.45, 5, 0.035, ROJO)); mu.position.set(ex, s * 1.85, HR + RAD + 0.25);
      hijo(bogie, B.caja(`zapata${ex}${s}`, ex - (ex > 0 ? 1.0 : -0.75), ex - (ex > 0 ? 0.75 : -1.0), s * 1.42 - 0.12, s * 1.42 + 0.12, HR + 0.5, HR + 1.3, M.negro));
    }
  }
  for (const s of [-1, 1]) hijo(bogie, B.caja(`bastidor${s}`, -3.3, 3.3, s * 1.85 - 0.16, s * 1.85 + 0.16, HR + RAD + 0.7, HR + RAD + 1.0, BAS));
  hijo(bogie, B.caja('travesano', -0.5, 0.5, -1.85, 1.85, HR + RAD + 0.6, HR + RAD + 1.0, BAS));
  const CHIS = B.mat('chispa', [1, 0.6, 0.15], 0, 0.3, [1, 0.5, 0.1], 1.6);
  const chispas = Array.from({length: 26}, (_, i) => B.esfera(`chispa${i}`, 0.035, [0, 0, -80], CHIS, 8));

  // posicion de las agujas: 0 = via recta, 1 = desvio. Se calcula una vez para todo el video (sin saltos entre frases)
  const objetivo = (a, p) => ({funciona: p < 0.08 ? 0 : 1, agujas: p < 0.12 || p > 0.6 ? 1 : 0, de_cerca: p < 0.5 ? 0 : 1, motor: p < 0.15 || p > 0.65 ? 0 : 1,
    cerrojo: p < 0.25 ? 1 : 0, corazon: 1, pestana: 1, general: 0, por_dentro: 0}[a]);
  let tabla = null;
  const sigma = (k, p, guion) => {
    if (!tabla) { let s = 0; tabla = guion.map(({a, dur}) => { const n = Math.max(1, Math.round(dur * 30)), f = [];
      for (let i = 0; i <= n; i++) { f.push(s); const o = objetivo(a, i / n); if (o != null && i < n) s += Math.max(-1 / 36, Math.min(1 / 36, o - s)); } return f; }); }
    const f = tabla[k], x = Math.max(0, Math.min(1, p)) * (f.length - 1), i = Math.floor(x), j = Math.min(i + 1, f.length - 1); return f[i] + (f[j] - f[i]) * (x - i);
  };
  // el bogie va por la recta o por el desvio; (x, y, rumbo) del centro
  const enVia = (x, des) => des ? [x, d(x), Math.atan(x <= 0 ? 0 : x <= XT ? x / R : XT / R)] : [x, 0, 0];
  const separa = [[pivA, [0, -1.4, 0]], [pivB, [0, -1.8, 0]], [tapa, [0, -2.4, 0]], [mando, [0, -1.0, 0]], [comprobA, [0, -0.7, 0]], ...tirantes.map(t => [t, [0, -2.2, 0]]),
    [B.n.corazon, [0, -1.2, 0]], [B.n.motor_agujas, [0, -0.8, 1.2]], [rotor, [0, -0.8, 1.2]]];
  return {
    grupo: B.raiz, piezas: B.n, separa,
    animar(a, p, t, k, guion) {
      const s = sigma(k, p, guion);
      tapa.visible = ['general', 'lejos', 'funciona'].includes(a) || (a === 'por_dentro' && p < 0.3);
      pivA.rotation.z = -s * HUECO / L; pivB.rotation.z = -(s - 1) * HUECO / L;      // giran sobre el talon: la punta se mueve HUECO
      tirantes.forEach((o, j) => { o.position.y = -s * HUECO * (1 - [0.7, 3.8][j] / L); });
      mando.position.y = -s * HUECO * (1 - 0.7 / L); comprobA.position.y = -s * HUECO * 0.9;
      rotor.rotation.x = s * 60; e1.rotation.x = s * 60; e2.rotation.x = -s * 60 * 12 / 30;
      cerrojos.forEach((c, j) => { c.rotation.x = (j ? -1 : 1) * 0.8 * suave(Math.min(s, 1 - s) / 0.08); });
      const verde = s < 0.5; lv.material.emissiveIntensity = verde ? 2.2 : 0.02; la.material.emissiveIntensity = verde ? 0.02 : 2.2 * (0.7 + 0.3 * Math.sin(t * 8));
      // bogie: solo cuando pasa
      const viaje = {funciona: p > 0.38 ? -30 + 78 * (p - 0.38) / 0.62 : null, corazon: XF - 16 + 30 * p, pestana: -10 + 16 * p}[a];
      bogie.visible = viaje != null;
      if (viaje != null) {
        const [x, y, r] = enVia(viaje, s > 0.5); bogie.position.set(x, y, 0); bogie.rotation.set(0, 0, r);
        ruedas.forEach(e => e.rotation.set(0, viaje / RAD, 0));
      }
      // chispas al pasar la pestana por la punta de la aguja y por el corazon
      const zona = viaje == null ? null : [[0, -G0 + 0.05], [XF, G0]].find(([zx]) => Math.abs(viaje + 2.5 - zx) < 1.8 || Math.abs(viaje - 2.5 - zx) < 1.8);
      chispas.forEach((c, i) => {
        if (!zona || a === 'funciona') { c.position.set(0, 0, -80); return; }
        const u = ((t * 2.6 + i / chispas.length * 1.7) % 1), ang = i * 2.39, [zx, zy] = zona, ex = Math.abs(viaje + 2.5 - zx) < 1.8 ? viaje + 2.5 : viaje - 2.5;
        const [px, py] = enVia(ex, true);
        c.position.set(px - 0.3 - 1.4 * u, py + zy + 0.4 * Math.cos(ang) * u, HR + 0.05 + 0.9 * u * Math.abs(Math.sin(ang)) - 1.6 * u * u);
        c.scale.setScalar(1 - u);
      });
      // calefaccion: tiras al rojo, nieve que cae y se funde, vapor que sube
      const ca = a === 'calefaccion' ? suave(p / 0.3) : 0;
      cal.forEach(o => { o.material.emissiveIntensity = 0.1 + 2.0 * ca * (0.9 + 0.1 * Math.sin(t * 7)); });
      copos.forEach((c, i) => {
        if (a !== 'calefaccion') { c.position.set(0, 0, -80); return; }
        const u = (t * 0.35 + i * 0.137) % 1, x = (i * 0.61) % 11 - 1.5, y = ((i * 0.37) % 1) * 2 * G - G + 0.4 * Math.sin(t + i);
        const z = 3.2 - 3.2 * u; c.position.set(x + 0.3 * Math.sin(t * 1.3 + i), y, Math.max(z, 0.38)); c.scale.setScalar(z < 0.6 ? Math.max(0.01, 1 - ca) : 1);
      });
      vapor.forEach((v, i) => {
        if (ca < 0.2) { v.position.set(0, 0, -80); return; }
        const u = (t * 0.4 + i / vapor.length) % 1, x = (i * 0.73) % L, y = i % 2 ? -G + 0.12 : d(x) + G - 0.12;
        v.position.set(x, y, 0.1 + 1.4 * u); v.scale.setScalar(0.4 + 2 * u); v.material.opacity = 0.35 * (1 - u) * ca;
      });
    },
    plano(a, p, q) {
      if (a === 'general') return [lerp(V(-14, -24, 16), V(-12, -22, 15), q), V(8, 2, 0), 32];
      if (a === 'lejos') return [lerp(V(-20, -24, 10), V(-36, -44, 20), q), V(12, 4, 0), 32];
      if (a === 'funciona') return [lerp(V(-12, -15, 8.5), V(-10, -14, 8), q), V(9, 2, 0.4), 32];
      if (a === 'por_dentro') return [lerp(V(-1.5, -9, 4.5), V(-1, -8, 4), q), V(MX, MY + 0.6, 0.2), 40];
      if (a === 'agujas') return [lerp(V(-3.2, -3.4, 2.4), V(-2.8, -3.0, 2.2), q), V(2.5, 0, 0.2), 38];
      if (a === 'de_cerca') return [lerp(V(-1.2, -2.2, 1.2), V(-1.0, -2.0, 1.1), q), V(0.8, -G + 0.2, 0.25), 42];
      if (a === 'motor') return [lerp(V(MX - 2, -6.4, 2.4), V(MX - 1.6, -6.0, 2.2), q), V(MX, MY + 0.3, 0.3), 42];
      if (a === 'cerrojo') return [lerp(V(-1.6, -3.4, 1.6), V(-1.4, -3.1, 1.4), q), V(0.4, -G, 0.2), 42];
      if (a === 'corazon') return [lerp(V(XF - 5, -4.2, 3.2), V(XF - 4, -3.8, 2.9), q), V(XF + 1, G0, 0.3), 38];
      if (a === 'pestana') return [lerp(V(-3.5, -3.6, 0.9), V(-2.8, -3.4, 0.85), q), V(1.5, -G + 0.2, 0.5), 38];
      if (a === 'calefaccion') return [lerp(V(-2.5, -4.5, 2.4), V(-2, -4, 2.2), q), V(4, 0, 0.3), 38];
      if (a === 'despiece') return [lerp(V(-6, -14, 8), V(-7, -16, 9), q), V(4, -1, 0.5), 34];
      return null;
    },
  };
}
