// Panel solar: port de motor/blender/mecanismos/panel_solar.py (mismas acciones, piezas y camaras).
import { kit } from '../bl.js';
import { V, lerp } from '../base.js';

const INC = 28 * Math.PI / 180, Z0 = 1.2, CEL = [5.2, 0, 1.4];
export const ACCIONES = ['general', 'por_dentro', 'funciona', 'celula', 'corriente', 'nube', 'despiece', 'de_cerca', 'gira', 'lejos'];
export const PIEZAS = ['cristal_s', 'celulas', 'marco_s', 'caja_conexion', 'capa_n', 'capa_p', 'bombilla_s', 'sol'];
export const CENTRO = [1.8, 0, 1.4], TAM = 4.0, CERRADAS = ['general', 'lejos'], SUELO_CAMARA = 0.4;
export const HORA = 'atardecer';   // al sol, no de noche
export const ESCENARIO = 'campo', CAJA = {x0: -5, x1: 9, z0: -4, z1: 4, suelo: 0, centro: [0, 0]};

export function construir(K) {
  const B = kit(K), M = B.M, hijo = B.hijo;
  const AZUL = B.mat('celula', [0.03, 0.08, 0.35], 0.4, 0.25);
  const pan = B.vacio('panel_piv', [0, 0, Z0]); pan.rotation.set(0, -INC, 0);
  const separa = [];
  [[B.carcasa(B.caja_hueca('marco_s', -1.6, 1.6, -1.0, 1.0, -0.1, 0.12, 0.06, M.aluminio), 'escudo'), 0], [B.caja('lamina_atras', -1.54, 1.54, -0.94, 0.94, -0.04, -0.02, M.blanco), -0.5],
   [B.caja('celulas', -1.5, 1.5, -0.9, 0.9, -0.01, 0.02, AZUL), 0.4], [B.caja('cristal_s', -1.54, 1.54, -0.94, 0.94, 0.05, 0.08, M.vidrio), 0.9]]
    .forEach(([o, d]) => { hijo(pan, o); separa.push([o, [0, 0, d * 1.4]]); });
  for (let i = 1; i < 6; i++) hijo(pan, B.caja(`hilo_x${i}`, -1.5 + i * 0.5 - 0.008, -1.5 + i * 0.5 + 0.008, -0.9, 0.9, 0.02, 0.03, M.acero));
  for (let j = 1; j < 3; j++) hijo(pan, B.caja(`hilo_y${j}`, -1.5, 1.5, -0.9 + j * 0.6 - 0.01, -0.9 + j * 0.6 + 0.01, 0.02, 0.03, M.acero));
  const cj = hijo(pan, B.caja('caja_conexion', -0.3, 0.3, -0.2, 0.2, -0.22, -0.1, M.negro)); separa.push([cj, [0, 0, -0.9]]);
  B.caja('soporte_s', -0.08, 0.08, -0.08, 0.08, 0, Z0, M.acero_o);
  // contexto: un huerto solar detras (filas de paneles), inversor con su cable enterrado, valla y una casa que se alimenta
  const AZ2 = B.mat('celula2', [0.04, 0.09, 0.32], 0.5, 0.22), MAR = B.mat('marco2', [0.75, 0.77, 0.8], 0.8, 0.3);
  for (let f = 0; f < 3; f++) for (let c = 0; c < 6; c++) {
    const x = -4.2 + c * 2.2, y = 3.2 + f * 2.4, pv = B.vacio(`fila_piv${f}${c}`, [x, y, 0.8]); pv.rotation.set(0, -INC, 0);
    hijo(pv, B.caja(`fila_m${f}${c}`, -1.0, 1.0, -0.65, 0.65, -0.04, 0.0, MAR)); hijo(pv, B.caja(`fila_c${f}${c}`, -0.96, 0.96, -0.61, 0.61, 0.0, 0.03, AZ2));
    for (let i = 1; i < 4; i++) hijo(pv, B.caja(`fila_h${f}${c}${i}`, -0.96 + i * 0.48 - 0.006, -0.96 + i * 0.48 + 0.006, -0.61, 0.61, 0.03, 0.035, MAR));
    B.caja(`fila_pata${f}${c}`, x - 0.04, x + 0.04, y - 0.04, y + 0.04, 0, 0.8, M.acero_o);
  }
  B.caja('inversor_s', 1.6, 2.2, -0.3, 0.3, 0, 0.9, B.mat('inversor', [0.85, 0.86, 0.88], 0.2, 0.5));
  B.caja('led_inversor', 1.62, 1.7, -0.31, -0.3, 0.7, 0.76, B.mat('led', [0.2, 1, 0.3], 0, 0.3, [0.2, 1, 0.3], 2.5));
  B.curva('cable_panel', [[0, -0.1, Z0 - 0.2], [0.2, -0.1, 0.6], [1.6, -0.1, 0.5]], 0.025, M.negro);
  for (let x = -6; x < 10; x += 1.0) B.cil(`poste_valla_s${x}`, 0.03, 0.8, [x, -2.6, 0.4], [0, 0, 0], M.acero_o);
  B.caja('malla_s', -6, 10, -2.61, -2.59, 0.1, 0.78, B.mat('malla', [0.6, 0.62, 0.6], 0.5, 0.5, null, 0, 0, 0.35));
  B.esfera('sol', 0.6, [-3.5, 1.5, 5.5], B.mat('sol_m', [1, 0.8, 0.2], 0, 0.5, [1, 0.75, 0.15], 2));
  const LUZ = B.mat('foton', [1, 0.85, 0.2], 0, 0.3, [1, 0.85, 0.2], 2);
  const fotones = [0, 1, 2, 3].map(k => B.flujo(`foton${k}_`, [[-3.2 + 0.3 * k, 1.4 - 0.5 * k, 5.2], [-0.8 + 0.5 * k, 0.6 - 0.4 * k, Z0 + 0.45 - 0.25 * k]], 4, LUZ, 0.06));
  B.caja('capa_n', CEL[0] - 1, CEL[0] + 1, -0.6, 0.6, CEL[2] + 0.2, CEL[2] + 0.5, B.mat('n_m', [0.15, 0.3, 0.8], 0.2, 0.4));
  B.caja('capa_p', CEL[0] - 1, CEL[0] + 1, -0.6, 0.6, CEL[2] - 0.6, CEL[2] + 0.2, B.mat('p_m', [0.75, 0.25, 0.2], 0.2, 0.4));
  B.caja('contacto_atras', CEL[0] - 1, CEL[0] + 1, -0.6, 0.6, CEL[2] - 0.7, CEL[2] - 0.6, M.aluminio);
  for (let k = 0; k < 4; k++) B.caja(`dedo${k}`, CEL[0] - 0.8 + k * 0.5, CEL[0] - 0.74 + k * 0.5, -0.6, 0.6, CEL[2] + 0.5, CEL[2] + 0.58, M.acero);
  const circ = [[CEL[0] + 0.9, 0, CEL[2] + 0.55], [CEL[0] + 1.6, 0, CEL[2] + 1.4], [CEL[0] + 1.6, 0, CEL[2] + 2.0], [CEL[0] - 1.6, 0, CEL[2] + 2.0], [CEL[0] - 1.6, 0, CEL[2] - 0.65], [CEL[0] - 1.0, 0, CEL[2] - 0.65]];
  B.curva('circuito', circ, 0.03, M.cobre, false);
  const BOM = B.mat('bombilla_m', [1, 0.95, 0.8], 0, 0.2, null, 0, 0, 0.8); BOM.emissive.setRGB(1, 0.85, 0.4);
  B.esfera('bombilla_s', 0.25, [CEL[0], 0, CEL[2] + 2.0], BOM);
  const ELE = B.mat('electron', [0.2, 0.5, 1.0], 0, 0.3, [0.2, 0.5, 1.0], 2);
  const elec = B.flujo('electron', [[CEL[0] - 0.3, 0, CEL[2] + 0.15], [CEL[0] - 0.3, 0, CEL[2] + 0.5], ...circ.slice(1), [CEL[0] - 0.3, 0, CEL[2] - 0.5], [CEL[0] - 0.3, 0, CEL[2] + 0.15]], 14, ELE, 0.05);
  const fotonC = B.flujo('foton_cel', [[CEL[0] - 1.2, 0, CEL[2] + 3.2], [CEL[0] - 0.3, 0, CEL[2] + 0.15]], 4, LUZ, 0.06);
  const nube = B.esfera('nube_s', 0.9, [-8, 1.0, 4.8], M.blanco, 24); nube.scale.set(1.8, 1, 0.7);
  return {
    grupo: B.raiz, piezas: B.n, separa,
    animar(a, p, t) {
      let luz = ['general', 'lejos', 'despiece'].includes(a) ? 0 : 1;
      if (a === 'nube') { const x = -8 + 10 * p; nube.position.set(x, 1.0, 4.8); luz = 1 - 0.8 * Math.max(0, 1 - Math.abs(x + 3) / 2.5); }
      else nube.position.set(-8, 1.0, -60);
      fotones.forEach(fl => fl.mover(t, 0.8, luz > 0.3));
      fotonC.mover(t, 0.6, luz > 0.3 && ['celula', 'funciona', 'corriente', 'nube'].includes(a));
      elec.mover(t * luz, 0.18, luz > 0.1);
      BOM.emissiveIntensity = 2 * luz;
    },
    plano(a, p, q) {
      if (['celula', 'corriente', 'nube'].includes(a)) return [lerp(V(CEL[0] + 0.4, -6.0, CEL[2] + 1.4), V(CEL[0] + 0.3, -5.4, CEL[2] + 1.2), q), V(CEL[0], 0, CEL[2] + 0.7), 45];
      if (a === 'de_cerca') return [lerp(V(-0.6, -3.4, 3.2), V(-0.4, -3.0, 3.0), q), V(0.2, 0, Z0 + 0.2), 45];
      if (a === 'general' || a === 'funciona') return [lerp(V(-2.6, -6.4, 4.2), V(-2.0, -5.8, 3.8), q), V(0.6, 0, Z0 + 0.4), 50];
      return null;
    },
  };
}
