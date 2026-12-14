// Molino de agua: port de motor/blender/mecanismos/molino_agua.py (mismas acciones, piezas y camaras).
import { kit } from '../bl.js';
import { V, lerp } from '../base.js';

const R = 1.6, ZR = 1.9, YH = 1.6;
export const ACCIONES = ['general', 'por_dentro', 'funciona', 'rueda', 'engranajes', 'piedras', 'despiece', 'de_cerca', 'gira', 'lejos'];
export const PIEZAS = ['rueda_agua', 'canal_m', 'rueda_foso', 'linterna', 'piedra_volandera', 'piedra_fija', 'tolva'];
export const CENTRO = [0, 1.4, 2.4], TAM = 3.8, ALEJA = 1.1, CERRADAS = ['general', 'lejos'], SUELO_CAMARA = 0.4;
export const ESCENARIO = 'rio', CAJA = {ancho: 2.0, orilla: 0.0, agua: -0.1, giro: Math.PI / 2, desvio: 1.0};

export function construir(K) {
  const B = kit(K), M = B.M, hijo = B.hijo;
  const MAD = B.mat('madera_m', [0.35, 0.2, 0.1], 0, 0.6), PIE = B.ruido('piedra_m', [0.45, 0.43, 0.4], [0.6, 0.58, 0.55]);
  const casa = B.carcasa(B.caja_hueca('casa_m', -1.8, 1.8, YH - 0.5, YH + 2.6, 0, 6.0, 0.12, PIE), 'hormigon');
  const rue = B.vacio('rueda_piv', [0, 0, ZR]);
  for (const y of [-0.4, 0.4]) hijo(rue, B.anillo(y < 0 ? 'rueda_agua' : 'aro_m2', R, 0.06, [0, y, 0], MAD, [Math.PI / 2, 0, 0]));
  for (let k = 0; k < 16; k++) {
    const a = 2 * Math.PI * k / 16, piv = hijo(rue, B.vacio(`cang_piv${k}`)); piv.rotation.set(0, a, 0);
    hijo(piv, B.caja(`cangilon${k}`, R - 0.45, R, -0.42, 0.42, -0.03, 0.03, MAD));
    if (k % 2 === 0) hijo(piv, B.caja(`radio_m${k}`, 0, R, -0.05, 0.05, -0.04, 0.04, MAD));
  }
  hijo(rue, B.cil('eje_m', 0.1, YH + 1.4, [0, (YH + 1.4) / 2 - 0.5, 0], [Math.PI / 2, 0, 0], M.acero_o));
  const fos = B.rueda_dentada('rueda_foso', 1.0, 28, 0.15, MAD, 'Y'); fos.position.set(0, YH + 0.4, ZR);
  const lin = B.rueda_dentada('linterna', 0.4, 10, 0.15, MAD, 'Z'); lin.position.set(0, YH + 0.82, ZR + 1.05);
  const vert = B.vacio('eje_vert', [0, YH + 0.82, 0]); hijo(vert, B.cil('eje_vertical', 0.08, 1.6, [0, 0, ZR + 1.8], [0, 0, 0], M.acero_o));
  B.cil('piedra_fija', 0.95, 0.3, [0, YH + 0.82, ZR + 2.45], [0, 0, 0], PIE);
  const vol = B.cil('piedra_volandera', 0.95, 0.3, [0, YH + 0.82, ZR + 2.78], [0, 0, 0], PIE);
  hijo(vol, B.caja('marca_piedra', 0.2, 0.9, -0.05, 0.05, 0.15, 0.17, M.negro));
  B.cono('tolva', 0.12, 0.6, 0.7, [0, YH + 0.82, ZR + 3.5], [0, 0, 0], MAD);
  B.caja_hueca('canal_m', -3.6, -0.3, -0.45, 0.45, ZR + R + 0.1, ZR + R + 0.4, 0.05, MAD);
  B.caja('pie_canal', -3.4, -3.0, -0.3, 0.3, 0, ZR + R + 0.1, MAD);
  const agua = B.flujo('agua_m', [[-3.6, 0, ZR + R + 0.25], [-0.4, 0, ZR + R + 0.25], [0.3, 0, ZR + R - 0.1], [1.4, 0, ZR + 0.8], [1.7, 0, ZR - 0.4], [1.0, 0, ZR - 1.5], [0.5, 0, 0.0]], 18, M.aire, 0.08);
  const harina = B.flujo('harina', [[0.9, YH + 0.82, ZR + 2.5], [1.2, YH + 0.82, ZR + 2.3], [1.25, YH + 0.82, ZR + 1.3]], 8, B.mat('harina', [0.95, 0.93, 0.88], 0, 0.9), 0.045);
  return {
    grupo: B.raiz, piezas: B.n,
    separa: [[casa, [0, 2.0, 0]], [rue, [0, -1.4, 0]], [fos, [0, 0, -0.8]], [lin, [0, 0, 0.7]], [vol, [0, 0, 1.6]], [vert, [0, 0, 0.3]]],
    animar(a, p, t) {
      const on = !['general', 'lejos', 'despiece'].includes(a), w = on ? t * 0.8 : 0, g = w * 28 / 10;
      rue.rotation.set(0, w, 0); fos.rotation.set(0, w, 0); lin.rotation.set(0, 0, g); vert.rotation.set(0, 0, g); vol.rotation.set(0, 0, g);
      agua.mover(t, 0.4, a !== 'despiece'); harina.mover(t, 0.5, on && a !== 'rueda');
    },
    plano(a, p, q) {
      if (a === 'general' || a === 'funciona') return [lerp(V(6.5, -11.5, 6.0), V(5.8, -10.2, 5.4), q), V(0.2, 0.6, ZR + 1.2), 42];   // desde el rio: los edificios de la orilla no tapan la rueda
      if (a === 'de_cerca' || a === 'rueda') return [lerp(V(2.6, -5.0, 3.4), V(2.2, -4.4, 3.2), q), V(0.4, 0, ZR + 0.6), 45];
      if (a === 'engranajes') return [lerp(V(2.2, -2.4, ZR + 1.6), V(1.9, -2.0, ZR + 1.4), q), V(0, YH + 0.5, ZR + 0.7), 45];
      if (a === 'piedras') return [lerp(V(2.4, -2.0, ZR + 3.6), V(2.0, -1.6, ZR + 3.4), q), V(0, YH + 0.8, ZR + 2.6), 45];
      return null;
    },
  };
}
