// Submarino: port de motor/blender/mecanismos/submarino.py (mismas acciones, piezas y camaras), en un puerto de noche
// (escenario mar: el mar y el fondo los pone el escenario en vez de las cajas de Blender).
import { kit } from '../bl.js';
import { V, lerp, suave } from '../base.js';

const SUP = 2.6, TANQUES = [-2.2, 2.0];
export const ACCIONES = ['general', 'por_dentro', 'funciona', 'sumerge', 'emerge', 'tanques', 'timones', 'despiece', 'de_cerca', 'gira', 'lejos'];
export const PIEZAS = ['casco', 'tanque_lastre0', 'agua_tanque0', 'botella_aire0', 'helice_sub', 'timon_p', 'vela_sub'];
export const CENTRO = [0, 0, 1.2], TAM = 4.6, CERRADAS = ['general', 'lejos'];
export const ESCENARIO = 'mar', CAJA = {superficie: SUP, fondo: -3.0, z0: -22};

function estado(a, p) {     // [lleno 0..1, profundidad, timon, burbujas]
  if (a === 'funciona') {
    if (p < 0.5) { const k = suave(p * 2.2); return [k, -2.2 * suave((p - 0.15) * 2.8), -0.3 * k, false]; }
    const k = 1 - suave((p - 0.5) * 2.5); return [k, -2.2 * k, 0.25 * (1 - k), p < 0.85];
  }
  if (a === 'sumerge' || a === 'tanques') { const k = suave(p * 1.3); return [k, a === 'sumerge' ? -2.2 * suave((p - 0.3) * 1.6) : 0, -0.3 * k, false]; }
  if (a === 'emerge') { const k = 1 - suave(p * 1.3); return [k, -2.2 * (1 - suave((p - 0.2) * 1.4)), 0.25, p < 0.7]; }
  if (a === 'timones') return [0.5, -1.0, -0.35 * Math.sin(p * Math.PI), false];
  if (a === 'por_dentro' || a === 'de_cerca') return [0.5, 0, 0, false];
  return [0, 0, 0, false];
}

export function construir(K) {
  const B = kit(K), M = B.M, hijo = B.hijo;
  const GR = B.mat('gris_sub', [0.2, 0.22, 0.25], 0.4, 0.45);
  const sub = B.vacio('sub_piv', [0, 0, SUP]);
  const cas = hijo(sub, B.carcasa(B.esfera('casco', 1.0, [0, 0, 0], GR, 64))); cas.scale.set(4, 1, 1);
  const vela = hijo(sub, B.carcasa(B.caja('vela_sub', -0.9, 0.3, -0.25, 0.25, 0.7, 1.7, GR)));
  const niveles = TANQUES.map((x, k) => {
    hijo(sub, B.caja(`tanque_lastre${k}`, x - 0.6, x + 0.6, -0.02, 0.6, -0.7, 0.4, B.mat(`tq${k}`, [0.6, 0.62, 0.65], 0.3, 0.4, null, 0, 0, 0.35)));
    const piv = hijo(sub, B.vacio(`agua_piv${k}`, [x, 0.285, -0.68]));
    hijo(piv, B.caja(`agua_tanque${k}`, -0.57, 0.57, -0.285, 0.285, 0, 1, M.agua));
    hijo(sub, B.cil(`botella_aire${k}`, 0.14, 0.9, [x + (k === 0 ? 1.0 : -1.0), 0.3, -0.4], [0, Math.PI / 2, 0], M.verde));
    return piv;
  });
  hijo(sub, B.cil('motor_sub', 0.35, 0.9, [3.0, 0.2, 0], [0, Math.PI / 2, 0], M.acero_o));
  const hel = hijo(sub, B.vacio('helice_piv', [4.15, 0, 0])); hijo(hel, B.helice('helice_sub', 5, 0.08, 0.55, 0.22, 0.03, 0.6, M.laton, 'X'));
  const tim = [[-2.6, 'timon_p'], [3.3, 'timon_p2']].map(([x, n]) => { const piv = hijo(sub, B.vacio(`${n}_piv`, [x, 0, 0])); hijo(piv, B.caja(n, -0.3, 0.3, -1.6, 1.6, -0.03, 0.03, GR)); return piv; });
  const burb = B.mat('burb', [0.85, 0.95, 1.0], 0, 0.1, null, 0, 0, 0.6);
  const burbujas = TANQUES.map((x, k) => { const f = B.flujo(`burbuja${k}_`, [[x, 0.3, 0.6], [x, 0.3, 4.0]], 5, burb, 0.08); f.bolas.forEach(o => hijo(sub, o)); return f; });
  return {
    grupo: B.raiz, piezas: B.n,
    separa: [[cas, [0, 1.8, 0]], [vela, [0, 0, 1.2]], [hel, [1.2, 0, 0]], [niveles[0], [0, -0.8, 0]], [niveles[1], [0, -0.8, 0]]],
    animar(a, p, t) {
      const [lleno, z, ti, bu] = estado(a, p);
      sub.position.set(0, 0, SUP - 0.55 + z); sub.rotation.set(0, -ti * 0.25, 0);
      niveles.forEach(n => n.scale.set(1, 1, Math.max(0.02, 1.05 * lleno)));
      tim.forEach(piv => piv.rotation.set(0, ti, 0));
      hel.rotation.set(['general', 'lejos', 'despiece'].includes(a) ? 0 : t * 6, 0, 0);
      burbujas.forEach(b => b.mover(t, 0.6, bu));
    },
    plano(a, p, q) {
      const z = SUP - 0.55 + estado(a, p)[1];
      if (a === 'tanques') return [lerp(V(-1.0, -4.2, z + 1.0), V(-1.2, -3.8, z + 0.9), q), V(TANQUES[0], 0, z), 45];
      if (a === 'de_cerca') return [lerp(V(5.6, -3.0, z + 1.0), V(5.2, -2.6, z + 0.8), q), V(4.1, 0, z), 45];
      if (['funciona', 'sumerge', 'emerge', 'timones'].includes(a)) return [lerp(V(-2.0, -12.0, 2.0), V(-1.6, -11.0, 1.6), q), V(0, 0, 0.8), 45];
      return null;
    },
  };
}
