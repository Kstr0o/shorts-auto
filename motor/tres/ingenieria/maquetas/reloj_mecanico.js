// Reloj de pendulo: port de motor/blender/mecanismos/reloj_mecanico.py (mismas acciones, piezas y camaras),
// en lo alto de una torre del reloj en una plaza de la ciudad (la caja es la sala del reloj, en fantasma).
import { kit } from '../bl.js';
import { V, lerp, suave } from '../base.js';

const T = 1.6, E = [0, 0.15, 0.6], I = [0.6, 0, 0], C = [0, -0.15, -0.45], P = [0, 0.4, 1.25], SUELO = -12;
export const ACCIONES = ['general', 'por_dentro', 'funciona', 'escape', 'pendulo', 'engranajes', 'agujas', 'despiece', 'de_cerca', 'gira', 'lejos'];
export const PIEZAS = ['pendulo', 'ancla', 'rueda_escape', 'rueda_intermedia', 'rueda_centro', 'barrilete', 'esfera_reloj', 'caja_reloj'];
export const CENTRO = [0, 0, -0.3], TAM = 2.2, ALEJA = 1.2, CERRADAS = ['general', 'lejos', 'agujas'];
export const ESCENARIO = 'ciudad', CAJA = {x0: -6, x1: 6, z0: -5, z1: 5, suelo: SUELO, calle: 5, fila: -4.5, plaza: 3.5};

export function construir(K) {
  const B = kit(K), M = B.M, hijo = B.hijo;
  const PIEDRA = B.mat('piedra_r', [0.62, 0.55, 0.45], 0, 0.85);
  const caja = B.carcasa(B.caja_hueca('caja_reloj', -1.35, 1.35, -0.8, 0.8, -3.6, 1.95, 0.08, PIEDRA), 'hormigon');
  B.carcasa(B.caja('torre_r', -1.6, 1.6, -1.0, 1.0, SUELO, -3.6, PIEDRA), 'hormigon');
  B.carcasa(B.extruir('tejado_r', [[-1.7, 1.95], [1.7, 1.95], [0, 4.2]], 2.0, B.mat('tejado_r', [0.25, 0.3, 0.32], 0.3, 0.5)), 'escudo');
  const esf = B.carcasa(B.cil('esfera_reloj', 1.0, 0.04, [0, -0.82, -0.45], [Math.PI / 2, 0, 0], M.blanco));
  for (let k = 0; k < 12; k++) {
    const g = B.vacio(`marca_piv${k}`, [0, -0.85, -0.45]); g.rotation.set(0, 2 * Math.PI * k / 12, 0);
    hijo(g, B.carcasa(B.caja(`marca${k}`, -0.03, 0.03, -0.01, 0.01, 0.78, 0.92, M.negro)));
  }
  const min = B.vacio('min_piv', [0, -0.88, -0.45]), hor = B.vacio('hor_piv', [0, -0.86, -0.45]);
  hijo(min, B.carcasa(B.caja('aguja_minutos', -0.03, 0.03, -0.015, 0.015, -0.1, 0.85, M.negro)));
  hijo(hor, B.carcasa(B.caja('aguja_horas', -0.045, 0.045, -0.015, 0.015, -0.08, 0.55, M.negro)));
  const rueda = (nombre, r, d, m, loc, alto) => { const g = B.vacio(nombre + '_piv', loc); hijo(g, B.rueda_dentada(nombre, r, d, 0.07, m, 'Y', alto)); return g; };
  const esc = rueda('rueda_escape', 0.45, 30, M.laton, E, 0.09), pin1 = rueda('pinon_escape', 0.16, 8, M.acero, [E[0], 0, E[2]]);
  const int = rueda('rueda_intermedia', 0.69, 42, M.laton, I), pin2 = rueda('pinon_inter', 0.16, 8, M.acero, [I[0], -0.15, I[2]]);
  const cen = rueda('rueda_centro', 0.59, 36, M.laton, C);
  for (const [nombre, [x, , z]] of [['eje_e', E], ['eje_i', I], ['eje_c', C]]) B.cil(nombre, 0.035, 0.9, [x, 0.15, z], [Math.PI / 2, 0, 0], M.acero);
  B.caja('platina', -1.1, 1.1, 0.55, 0.62, -1.0, 1.6, M.laton);
  const bar = B.vacio('barrilete_piv', [-0.7, 0.3, 0.55]);
  hijo(bar, B.tubo('barrilete', 0.42, 0.38, 0.2, [0, 0, 0], M.laton, [Math.PI / 2, 0, 0]));
  hijo(bar, B.curva('muelle_real', Array.from({length: 81}, (_, i) => { const r = 0.36 * (0.15 + 0.85 * i / 80); return [r * Math.cos(i * 0.4), 0, r * Math.sin(i * 0.4)]; }), 0.012, M.acero, false));
  const anc = B.vacio('ancla_piv', [P[0], 0.15, P[2]]);
  for (const [nombre, x0, x1, z0, z1] of [['ancla', -0.5, 0.5, -0.36, -0.28], ['ancla_tallo', -0.04, 0.04, -0.36, 0.05], ['paleta_i', -0.5, -0.42, -0.62, -0.3], ['paleta_d', 0.42, 0.5, -0.62, -0.3]])
    hijo(anc, B.caja(nombre, x0, x1, -0.05, 0.05, z0, z1, M.acero_o));
  const pen = B.vacio('pendulo_piv', P);
  hijo(pen, B.caja('varilla', -0.025, 0.025, -0.02, 0.02, -2.9, 0, M.laton));
  hijo(pen, B.cil('pendulo', 0.34, 0.08, [0, 0, -2.95], [Math.PI / 2, 0, 0], M.laton));
  return {
    grupo: B.raiz, piezas: B.n,
    separa: [[caja, [0, 1.6, 0]], [esf, [0, -1.4, 0]], [min, [0, -1.6, 0]], [hor, [0, -1.5, 0]], [pen, [0, -0.4, -1.0]], [anc, [0, -0.6, 0.7]], [bar, [-0.9, 0, 0.4]]],
    animar(a, p, t) {
      const th = ['general', 'lejos'].includes(a) ? 0 : 0.22 * Math.sin(2 * Math.PI * t / T);
      pen.rotation.set(0, th, 0); anc.rotation.set(0, th * 0.5, 0);
      const medio = T / 2, n = Math.floor(t / medio), salto = suave(Math.min(1, (t / medio - n) * 6));
      const ae = -(2 * Math.PI / 30) * (n + salto), ai = -ae * 8 / 42, ac = -ai * 8 / 36;
      for (const [o, g] of [[esc, ae], [pin1, ae], [int, ai], [pin2, ai], [cen, ac], [bar, ac * 0.25]]) o.rotation.set(0, g, 0);
      const rapido = a === 'agujas' ? 2 * Math.PI * t / 4 : ac;
      min.rotation.set(0, rapido, 0); hor.rotation.set(0, rapido / 12 + 1.3, 0);
    },
    plano(a, p, q) {
      if (a === 'escape' || a === 'de_cerca') return [lerp(V(0.9, -3.0, 1.4), V(0.7, -2.6, 1.2), q), V(0, 0.1, 0.8), 45];
      if (a === 'engranajes') return [lerp(V(1.8, -3.2, 0.6), V(1.5, -2.8, 0.4), q), V(0.2, 0, 0.1), 45];
      if (a === 'pendulo') return [lerp(V(-1.6, -5.5, -0.6), V(-1.3, -5.0, -0.8), q), V(0, 0.3, -0.6), 45];
      if (a === 'agujas') return [lerp(V(0.9, -6.4, 0.2), V(0.7, -5.8, 0.0), q), V(0, -0.7, -0.45), 40];
      if (a === 'general') return [lerp(V(-7, -12, -3), V(-6.4, -11, -2.6), q), V(0, 0, -1.6), 40];   // desde la plaza: la torre y el reloj
      return null;
    },
  };
}
