// Puente levadizo basculante: port de motor/blender/mecanismos/puente_levadizo.py (mismas acciones, piezas y camaras).
import { kit } from '../bl.js';
import { V, lerp, suave } from '../base.js';

const XP = 2.4, ZP = 1.6, ANG = 72 * Math.PI / 180;
export const ACCIONES = ['general', 'por_dentro', 'funciona', 'sube', 'contrapeso', 'motor', 'barco', 'despiece', 'de_cerca', 'gira', 'lejos'];
export const PIEZAS = ['tablero_i', 'contrapeso_i', 'eje_i', 'pila_i', 'sector_i', 'pinon_i', 'barco_p'];
export const CENTRO = [0, 0, 1.8], TAM = 4.6, CERRADAS = ['general', 'lejos'];
export const ESCENARIO = 'rio', CAJA = {ancho: 4.8, orilla: ZP + 0.2, agua: -0.15, pilotes: [[-XP - 1.1, 0], [XP + 1.1, 0]]};

export function construir(K) {
  const B = kit(K), M = B.M, hijo = B.hijo;
  const HOR = B.ruido('piedra_p', [0.5, 0.46, 0.4], [0.62, 0.58, 0.52]);
  const hojas = [], pinones = [], separa = [];
  for (const [s, lado] of [[-1, 'i'], [1, 'd']]) {
    const pila = B.carcasa(B.caja_hueca(`pila_${lado}`, s * XP + (s < 0 ? -2.4 : 0.2), s * XP + (s < 0 ? -0.2 : 2.4), -1.4, 1.4, -0.6, ZP + 0.4, 0.15, HOR), 'hormigon');
    B.caja(`calzada_${lado}`, s * XP + (s < 0 ? -6 : 0.2), s * XP + (s < 0 ? -0.2 : 6), -1.2, 1.2, ZP + 0.2, ZP + 0.4, M.acero_o);
    B.cil(`eje_${lado}`, 0.15, 3.0, [s * XP, 0, ZP], [Math.PI / 2, 0, 0], M.acero);
    const h = B.vacio(`hoja_${lado}`, [s * XP, 0, ZP]);
    const [x0, x1] = [0, -s * (XP - 0.03)].sort((a, b) => a - b);
    hijo(h, B.caja(`tablero_${lado}`, x0, x1, -1.2, 1.2, 0.2, 0.4, M.rojo));
    hijo(h, B.caja(`baranda_${lado}`, x0, x1, -1.25, -1.15, 0.4, 0.9, M.blanco));
    hijo(h, B.caja(`baranda2_${lado}`, x0, x1, 1.15, 1.25, 0.4, 0.9, M.blanco));
    const [c0, c1] = [s * 0.6, s * 1.8].sort((a, b) => a - b);
    hijo(h, B.caja(`contrapeso_${lado}`, c0, c1, -1.0, 1.0, -0.5, 0.1, M.acero_o));
    const [b0, b1] = [0, s * 0.6].sort((a, b) => a - b);
    hijo(h, B.caja(`brazo_${lado}`, b0, b1, -0.3, 0.3, -0.15, 0.15, M.acero_o));
    const sec = hijo(h, B.rueda_dentada(`sector_${lado}`, 1.0, 30, 0.12, M.laton, 'Y')); sec.position.set(0, 0.9, 0);
    const pin = B.rueda_dentada(`pinon_${lado}`, 0.3, 9, 0.12, M.acero, 'Y'); pin.position.set(s * XP, 0.9, ZP - 1.3);
    pinones.push(pin); hojas.push([h, s]);
    separa.push([pila, [s * 1.2, 1.2, 0]], [h, [s * 0.6, -1.0, 1.0]]);
  }
  const barco = B.vacio('barco_pp', [0, -8, 0]);
  hijo(barco, B.caja('barco_p', -0.7, 0.7, -1.4, 1.4, -0.2, 0.4, M.blanco));
  hijo(barco, B.cil('mastil_p', 0.06, 4.2, [0, 0, 2.4], [0, 0, 0], M.acero));
  hijo(barco, B.caja('vela_p', -0.02, 0.02, -0.1, 1.2, 1.0, 4.0, M.blanco));
  const apertura = (a, p) => a === 'funciona' ? (p < 0.4 ? suave(p * 3) : p < 0.7 ? 1 : 1 - suave((p - 0.7) * 3.3))
    : ['sube', 'contrapeso', 'motor'].includes(a) ? suave(p) : ['barco', 'por_dentro', 'de_cerca'].includes(a) ? 1 : 0;
  return {
    grupo: B.raiz, piezas: B.n, separa,
    animar(a, p) {
      const u = apertura(a, p);
      hojas.forEach(([h, s]) => h.rotation.set(0, s * ANG * u, 0));
      pinones.forEach((pin, i) => pin.rotation.set(0, -hojas[i][1] * ANG * u / 0.3, 0));
      const y = a === 'funciona' ? -8 + 16 * Math.max(0, Math.min(1, (p - 0.3) / 0.45)) : a === 'barco' ? -6 + 12 * p : null;
      barco.position.set(0, y ?? 0, y === null ? -60 : -0.1);
    },
    plano(a, p, q) {
      if (a === 'contrapeso' || a === 'de_cerca') return [lerp(V(-1.0, -5.0, 1.8), V(-1.2, -4.4, 1.6), q), V(-XP - 0.8, 0, ZP - 0.6), 45];
      if (a === 'motor') return [lerp(V(-0.8, -4.0, 0.8), V(-1.0, -3.6, 0.6), q), V(-XP, 0.9, ZP - 0.9), 45];
      if (a === 'barco') return [lerp(V(5.0, -9.0, 5.0), V(4.4, -8.0, 4.4), q), V(0, 0, 2.0), 45];
      return null;
    },
  };
}
