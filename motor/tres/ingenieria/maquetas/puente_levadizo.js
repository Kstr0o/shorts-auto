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
    hijo(h, B.caja(`tablero_${lado}`, x0, x1, -1.2, 1.2, 0.2, 0.4, B.mat('asfalto_p', [0.12, 0.12, 0.13], 0, 0.85)));
    for (const y of [-0.9, 0, 0.9]) hijo(h, B.caja(`viga_${lado}${y}`, x0, x1, y - 0.06, y + 0.06, -0.05, 0.2, M.rojo));
    for (let x = x0 + 0.2; x < x1 - 0.2; x += 0.55) hijo(h, B.caja(`raya_${lado}${x.toFixed(2)}`, x, x + 0.3, -0.03, 0.03, 0.4, 0.41, M.blanco));
    for (const y of [-1.2, 1.2]) {
      hijo(h, B.caja(y < 0 ? `baranda_${lado}` : `baranda2_${lado}`, x0, x1, y - 0.03, y + 0.03, 0.82, 0.88, M.acero));
      for (let x = x0; x <= x1 + 0.01; x += 0.3) hijo(h, B.caja(`balaustre_${lado}${y}${x.toFixed(1)}`, x - 0.015, x + 0.015, y - 0.015, y + 0.015, 0.4, 0.85, M.acero));
    }
    const [c0, c1] = [s * 0.6, s * 1.8].sort((a, b) => a - b);
    hijo(h, B.caja(`contrapeso_${lado}`, c0, c1, -1.0, 1.0, -0.5, 0.1, M.acero_o));
    const [b0, b1] = [0, s * 0.6].sort((a, b) => a - b);
    hijo(h, B.caja(`brazo_${lado}`, b0, b1, -0.3, 0.3, -0.15, 0.15, M.acero_o));
    const sec = hijo(h, B.rueda_dentada(`sector_${lado}`, 1.0, 30, 0.12, M.laton, 'Y')); sec.position.set(0, 0.9, 0);
    const pin = B.rueda_dentada(`pinon_${lado}`, 0.3, 9, 0.12, M.acero, 'Y'); pin.position.set(s * XP, 0.9, ZP - 1.3);
    pinones.push(pin); hojas.push([h, s]);
    separa.push([pila, [s * 1.2, 1.2, 0]], [h, [s * 0.6, -1.0, 1.0]]);
  }
  // casetas de mando, farolas, barreras, semaforos y coches esperando en los tramos fijos
  const AMB = B.mat('semaforo', [1, 0.35, 0.1], 0, 0.4, [1, 0.25, 0.05], 2.5), FAROLA = B.mat('farola_p', [1, 0.85, 0.6], 0, 0.4, [1, 0.8, 0.5], 2.5);
  for (const s of [-1, 1]) {
    const xc = s * (XP + 1.3);
    B.caja(`caseta_p${s}`, xc - 0.5, xc + 0.5, 1.3, 2.0, ZP + 0.4, ZP + 1.4, B.mat('caseta_p', [0.62, 0.58, 0.5], 0, 0.8));
    B.extruir(`tejado_p${s}`, [[xc - 0.6, ZP + 1.4], [xc + 0.6, ZP + 1.4], [xc, ZP + 1.9]], 0.8, B.mat('pizarra', [0.2, 0.22, 0.25], 0, 0.6), 1.25);
    B.caja(`ventana_p${s}`, xc - 0.3, xc + 0.3, 1.28, 1.3, ZP + 0.8, ZP + 1.2, FAROLA);
    for (const y of [-1.25, 1.25]) for (const dx of [1.5, 3.5]) {
      B.cil(`farola_p${s}${y}${dx}`, 0.03, 1.2, [s * (XP + dx), y, ZP + 1.0], [0, 0, 0], M.acero_o);
      B.esfera(`luz_p${s}${y}${dx}`, 0.08, [s * (XP + dx), y, ZP + 1.65], FAROLA, 10);
    }
    B.caja(`barrera_p${s}`, s * (XP + 0.6) - 0.03, s * (XP + 0.6) + 0.03, -1.1, 0.1, ZP + 0.85, ZP + 0.92, M.rojo);
    B.cil(`semaforo_p${s}`, 0.03, 0.9, [s * (XP + 0.7), -1.2, ZP + 0.85], [0, 0, 0], M.acero_o);
    B.esfera(`luz_sem${s}`, 0.06, [s * (XP + 0.7), -1.25, ZP + 1.3], AMB, 10);
    [[1.6, -0.55, [0.6, 0.08, 0.06]], [2.9, -0.55, [0.85, 0.85, 0.82]], [4.2, 0.55, [0.12, 0.25, 0.5]]].forEach(([dx, y, c], i) => {
      const x = s * (XP + dx), m = B.mat(`coche_p${s}${i}`, c, 0.5, 0.35);
      B.caja(`coche_p${s}${i}`, x - 0.45, x + 0.45, y - 0.22, y + 0.22, ZP + 0.45, ZP + 0.7, m);
      B.caja(`techo_p${s}${i}`, x - 0.25, x + 0.2, y - 0.2, y + 0.2, ZP + 0.7, ZP + 0.88, m);
      B.caja(`faro_p${s}${i}`, x - s * 0.46 - 0.01, x - s * 0.46 + 0.01, y - 0.15, y + 0.15, ZP + 0.55, ZP + 0.62, FAROLA);
    });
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
      const y = a === 'funciona' ? -6 + 12 * Math.max(0, Math.min(1, (p - 0.3) / 0.45)) : a === 'barco' ? -6 + 12 * p : null;
      barco.position.set(0, y ?? 0, y === null ? -60 : -0.1);
    },
    plano(a, p, q) {
      if (a === 'contrapeso' || a === 'de_cerca') return [lerp(V(-1.0, -5.0, 1.8), V(-1.2, -4.4, 1.6), q), V(-XP - 0.8, 0, ZP - 0.6), 45];
      if (a === 'motor') return [lerp(V(-0.8, -4.0, 0.8), V(-1.0, -3.6, 0.6), q), V(-XP, 0.9, ZP - 0.9), 45];
      if (a === 'funciona') return [lerp(V(-4.5, -10.5, 7.0), V(-4.0, -9.5, 6.4), q), V(0, 1.0, 1.0), 45];   // alta y a un lado: el barco pasa por debajo sin tapar
      if (a === 'barco') return [lerp(V(5.0, -9.0, 5.0), V(4.4, -8.0, 4.4), q), V(0, 0, 2.0), 45];
      return null;
    },
  };
}
