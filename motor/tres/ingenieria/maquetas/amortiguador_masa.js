// Amortiguador de masa de un rascacielos: port de motor/blender/mecanismos/amortiguador_masa.py (mismas acciones, piezas y camaras).
import { kit } from '../bl.js';
import { V, lerp, suave } from '../base.js';

const H = 10.0, ZP = 9.2, LC = 2.0, W = 2.4;
export const ACCIONES = ['general', 'por_dentro', 'funciona', 'sin_bola', 'viento', 'bola', 'pistones', 'despiece', 'de_cerca', 'gira', 'lejos'];
export const PIEZAS = ['torre_a', 'bola_a', 'cable_a', 'piston_a', 'planta_a', 'suelo_a'];
export const CENTRO = [0, 0, 5.2], TAM = 5.6, CERCA = 0.6, CERRADAS = ['general', 'lejos'];
export const SUELO_CAMARA = 0.4;
export const ESCENARIO = 'ciudad', CAJA = {x0: -8, x1: 8, z0: -5, z1: 5, suelo: 0, calle: 4.2, fila: -3.4, plaza: 2.7};

export function construir(K) {
  const B = kit(K), M = B.M, hijo = B.hijo;
  const VID = B.mat('cristal_a', [0.35, 0.55, 0.75], 0.3, 0.15);
  B.n.suelo_a = B.caja('suelo_a', -2, 2, -2, 2, -0.05, 0, B.mat('suelo_a', [0.55, 0.57, 0.6], 0, 0.85));   // la acera bajo la torre (el resto lo pone la ciudad)
  [[-4.5, 2.5, 4.2], [4.0, 3.0, 5.6], [-3.8, -2.2, 2.8], [4.6, -1.8, 3.4]].forEach(([x, y, h], i) =>
    B.caja(`vecino_a${i}`, x - 1.0, x + 1.0, y - 1.0, y + 1.0, 0, h, B.mat(`vecino_a${i}`, [0.02, 0.02, 0.024], 0.2, 0.8)));
  const edif = B.vacio('edif_piv');
  const torre = hijo(edif, B.caja_hueca('torre_a', -1.2, 1.2, -1.2, 1.2, 0, H, 0.08, VID)); B.carcasa(torre, 'escudo');
  for (let k = 1; k < 10; k++) { if (k === 7 || k === 8) continue; hijo(edif, B.caja(k === 1 ? 'planta_a' : `planta_a${k}`, -1.12, 1.12, -1.12, 1.12, k - 0.05, k + 0.03, M.blanco)); }
  hijo(edif, B.caja('azotea_a', -1.25, 1.25, -1.25, 1.25, H, H + 0.15, M.acero_o));
  hijo(edif, B.cil('antena_a', 0.04, 1.4, [0, 0, H + 0.8], [0, 0, 0], M.acero));
  const pend = hijo(edif, B.vacio('pendulo_piv', [0, 0, ZP]));
  hijo(pend, B.esfera('bola_a', 0.55, [0, 0, -LC], B.mat('bola_a', [0.85, 0.65, 0.15], 1, 0.25)));
  [[-0.3, -0.3], [0.3, -0.3], [-0.3, 0.3], [0.3, 0.3]].forEach(([cx, cy], i) => hijo(pend, B.caja(i ? `cable_a${i}` : 'cable_a', cx - 0.02, cx + 0.02, cy - 0.02, cy + 0.02, -LC + 0.3, 0, M.acero)));
  const pistones = [], cuerpos = [];
  for (const s of [-1, 1]) {
    cuerpos.push(hijo(edif, B.cil(s < 0 ? 'piston_a' : 'piston_a2', 0.09, 0.55, [s * 0.85, 0, ZP - LC], [0, Math.PI / 2, 0], M.rojo)));
    pistones.push([hijo(edif, B.cil(`vastago_a${s}`, 0.04, 0.5, [0, 0, 0], [0, Math.PI / 2, 0], M.acero)), s]);
  }
  const viento = [0, 1, 2].map(k => B.flujo(`viento_a${k}`, [[-9, -0.8 + 0.8 * k, 3 + 2.2 * k], [9, -0.8 + 0.8 * k, 3 + 2.2 * k]], 6, M.aire, 0.09));
  const calor = Array.from({length: 10}, (_, i) => hijo(edif, B.esfera(`calor_a${i}`, 0.05, [0, 0, -60], M.gas, 8)));

  function balanceo(a, p, t) {
    if (a === 'sin_bola') return [0.06 * Math.sin(W * t), 0];
    if (['funciona', 'bola', 'pistones', 'de_cerca', 'por_dentro', 'viento'].includes(a)) {
      const amp = 0.06 * (['funciona', 'bola'].includes(a) ? Math.exp(-2.2 * p) : 0.6);
      return [amp * Math.sin(W * t), -amp * 5 * Math.sin(W * t)];
    }
    return [0, 0];
  }
  return {
    grupo: B.raiz, piezas: B.n, separa: [[pend, [0, -3.0, 0.8]], [torre, [0, 2.0, 0]]],
    animar(a, p, t) {
      const [e, b] = balanceo(a, p, t);
      edif.rotation.set(0, e, 0); pend.rotation.set(0, b, 0);
      const k = a === 'sin_bola' ? 0.001 : 1;
      pend.scale.setScalar(k); cuerpos.forEach(o => o.scale.setScalar(k));
      const bx = Math.sin(b) * LC;
      for (const [vs, s] of pistones) {
        const xm = s * 1.1, xb = bx + s * 0.55;
        vs.position.set((xm + xb) / 2, 0, ZP - LC * Math.cos(b));
        vs.scale.set(k, k, k * Math.max(0.1, Math.abs(xm - xb) / 0.5));
      }
      viento.forEach((fl, j) => fl.mover(t + j * 0.3, 0.25, ['viento', 'funciona', 'sin_bola'].includes(a)));
      const frena = ['pistones', 'funciona'].includes(a) && Math.abs(b) > 0.05;
      calor.forEach((c, i) => { const s = i % 2 ? 1 : -1;
        c.position.set(...(frena ? [s * (0.95 + 0.1 * Math.sin(i + t * 9)), 0.1 * Math.cos(i * 3 + t * 7), ZP - LC + 0.15 + ((t * 0.6 + i * 0.1) % 0.6)] : [0, 0, -60])); });
    },
    plano(a, p, q) {
      if (a === 'bola' || a === 'de_cerca') return [lerp(V(1.6, -4.6, ZP - 0.4), V(1.2, -3.8, ZP - 0.6), q), V(0, 0, ZP - LC + 0.3), 45];
      if (a === 'pistones') return [lerp(V(2.4, -3.6, ZP - 1.0), V(2.0, -3.0, ZP - 1.2), q), V(0.8, 0, ZP - LC), 45];
      if (a === 'por_dentro') return [lerp(V(-3.0, -12.0, 8.0), V(-2.4, -10.0, 8.6), q), V(0, 0, ZP - 1.4), 45];
      return null;
    },
  };
}
