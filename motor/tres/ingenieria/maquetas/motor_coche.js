// Motor de coche de cuatro tiempos: port de motor/blender/mecanismos/motor_coche.py (mismas acciones, piezas y camaras),
// dentro de un coche fantasma aparcado en una calle de la ciudad (ESCALA: el coche mide como los del escenario).
import { kit } from '../bl.js';
import { V, lerp } from '../base.js';

const R_CIG = 0.45, L_BIELA = 1.5, Z_CIG = -0.9, Z_CULATA = 2.0;
const TIEMPOS = {admision: 0, compresion: 1, explosion: 2, escape: 3};
export const ACCIONES = ['general', 'por_dentro', 'funciona', 'admision', 'compresion', 'explosion', 'escape', 'rapido', 'despiece', 'de_cerca', 'gira', 'lejos'];
export const PIEZAS = ['piston', 'biela', 'ciguenal', 'valvula_adm', 'valvula_esc', 'bujia', 'mezcla', 'cilindro', 'culata', 'volante'];
export const CENTRO = [0, 0, 0.5], TAM = 2.3, CERRADAS = ['general', 'lejos'], SUELO_CAMARA = -2.3, ESCALA = 0.08;
export const ESCENARIO = 'ciudad', CAJA = {x0: -3, x1: 3, z0: -2, z1: 2, suelo: -2.6 * ESCALA, calle: -1.3, plaza: 2.6};

export function construir(K) {
  const B = kit(K), M = B.M, hijo = B.hijo;
  // el coche alrededor del motor (contexto): carroceria fantasma de perfil, ruedas y faros
  const coche = B.carcasa(B.extruir('coche', [[-5.6, -1.7], [9.2, -1.7], [9.2, 2.4], [7.4, 2.9], [6.2, 5.2], [3.2, 5.3], [2.2, 3.3], [-4.9, 3.1], [-5.6, 2.2]], 5.4, B.mat('pintura', [0.55, 0.08, 0.06], 0.4, 0.35), -2.7), 'escudo');
  for (const x of [-3.5, 6.6]) for (const y of [-2.75, 2.75]) B.cil(`rueda${x}${y}`, 1.15, 0.7, [x, y, -1.45], [Math.PI / 2, 0, 0], M.goma);
  for (const y of [-2.0, 2.0]) B.caja(`faro${y}`, -5.7, -5.5, y - 0.45, y + 0.45, 1.2, 1.7, B.mat('faro', [1, 0.95, 0.8], 0, 0.2, [1, 0.92, 0.7], 2.5));
  B.carcasa(B.tubo('cilindro', 0.78, 0.62, 2.4, [0, 0, 0.8], M.aluminio));
  const cul = B.carcasa(B.caja_hueca('culata', -0.95, 0.95, -0.85, 0.85, Z_CULATA, 2.75, 0.1, M.acero_o));
  const carter = B.carcasa(B.caja_hueca('carter', -1.3, 1.3, -0.9, 0.9, -2.0, -0.4, 0.08, M.acero_o));
  const piston = B.cil('piston', 0.6, 0.75, [0, 0, 0], [0, 0, 0], M.acero);
  for (let k = 0; k < 3; k++) hijo(piston, B.cil(`aro${k}`, 0.605, 0.04, [0, 0, 0.25 - k * 0.12], [0, 0, 0], M.acero_o));
  const biela = B.caja('biela', -0.09, 0.09, -0.07, 0.07, -L_BIELA / 2, L_BIELA / 2, M.acero);
  const cig = B.vacio('ciguenal_piv', [0, 0, Z_CIG]);
  hijo(cig, B.cil('ciguenal', 0.16, 2.2, [0, 0, 0], [Math.PI / 2, 0, 0], M.acero_o));
  for (const y of [-0.22, 0.22]) hijo(cig, B.caja(`brazo${y}`, -0.25, 0.25, y - 0.06, y + 0.06, -0.35, R_CIG + 0.15, M.acero_o));
  hijo(cig, B.cil('muneca', 0.12, 0.5, [0, 0, R_CIG], [Math.PI / 2, 0, 0], M.acero));
  hijo(cig, B.cil('volante', 0.9, 0.16, [0, 0.95, 0], [Math.PI / 2, 0, 0], M.acero_o, 64));
  const valvulas = [['valvula_adm', -0.32], ['valvula_esc', 0.32]].map(([nombre, x]) => {
    const v = B.vacio(nombre + '_piv', [x, 0, Z_CULATA]);
    hijo(v, B.cil(nombre, 0.2, 0.06, [0, 0, -0.03], [0, 0, 0], M.acero));
    hijo(v, B.cil(nombre + '_vastago', 0.04, 1.0, [0, 0, 0.5], [0, 0, 0], M.acero));
    return [v, x];
  });
  const bu = B.vacio('bujia_piv', [0, 0, Z_CULATA]);
  hijo(bu, B.cil('bujia', 0.08, 0.5, [0, 0, 0.5], [0, 0, 0], M.blanco)); hijo(bu, B.cil('bujia_rosca', 0.1, 0.3, [0, 0, 0.12], [0, 0, 0], M.acero_o));
  const chispa = hijo(bu, B.esfera('chispa', 0.07, [0, 0, -0.08], B.mat('chispa', [0.6, 0.8, 1], 0, 0.3, [0.6, 0.85, 1], 2.5), 16));
  const GAS = B.mat('gas', [0.02, 0.03, 0.05], 0, 0.3, [0.3, 0.55, 1], 0.6, 0, 0.6);
  const mezcla = B.cil('mezcla', 0.6, 1.0, [0, 0, 0], [0, 0, 0], GAS);
  const COL = [[[0.3, 0.55, 1], 0.6], [[0.2, 0.4, 1], 0.85], [[1, 0.42, 0.06], null], [[0.35, 0.35, 0.37], 0.25]];
  return {
    grupo: B.raiz, piezas: B.n,
    separa: [[cul, [0, 0, 1.4]], [carter, [0, 0, -0.6]], [piston, [0, -0.6, 0.6]], [biela, [0, -1.1, 0.1]], [cig, [0, 0, -1.2]], [bu, [0, 0, 2.6]],
      ...valvulas.map(([v, x]) => [v, [x * 1.5, 0, 2.2]])],
    animar(a, p, t) {
      coche.visible = ['general', 'lejos', 'por_dentro', 'funciona', 'gira', 'despiece'].includes(a);   // en los primeros planos el coche taparia el motor
      const th = a in TIEMPOS ? Math.PI * (TIEMPOS[a] + p) : t * ({rapido: 14, general: 2.5, lejos: 2.5}[a] ?? 4);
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
      g.color.setRGB(...c); g.emissive.setRGB(...c); g.emissiveIntensity = 2.5 * (fz ?? (0.95 + (0.4 - 0.95) * u)); g.opacity = 0.7;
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
