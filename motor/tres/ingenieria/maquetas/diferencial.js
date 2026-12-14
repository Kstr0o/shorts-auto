// Diferencial: port de motor/blender/mecanismos/diferencial.py (mismas acciones, piezas y camaras), en el eje de atras
// de un coche aparcado en la ciudad (coche.js). Cada engranaje con su color; aceite que la corona va salpicando.
// El diferencial se monta girado (sus ruedas, en x en el .py, aqui van a los lados del coche, en y).
import { kit } from '../bl.js';
import { coche } from '../coche.js';
import { V, lerp, suave, integrar } from '../base.js';

const RC = 1.0, RS = 0.22, RP = 0.3, U = 5, RW = 0.9 * U - 0.6;     // radios de corona, satelites y planetarios; coche
export const ACCIONES = ['general', 'por_dentro', 'funciona', 'curva', 'atascada', 'pinon_corona', 'satelites', 'despiece', 'de_cerca', 'gira', 'lejos'];
export const PIEZAS = ['pinon_dif', 'corona', 'satelite', 'planetario_izq', 'palier_izq', 'rueda_dif_izq', 'rueda_dif_der', 'caja_dif'];
export const CENTRO = [0, 0, 0], TAM = 2.2, CERRADAS = ['general', 'lejos'], SUELO_CAMARA = -1.4, ESCALA = 0.06;
export const ESCENARIO = 'ciudad', CAJA = {x0: -3, x1: 3, z0: -2, z1: 2, suelo: -0.32 * U * ESCALA - 0.06, calle: -1.3, plaza: 2.6};
const W = a => ['general', 'lejos'].includes(a) ? 0.8 : 1.6;                     // vueltas de la corona (rad/s)
const DIF = (a, p) => a === 'curva' ? 0.5 * suave(p * 2) : a === 'atascada' ? -1 : 0;
const Lc = (x, y, z) => V(y, x, z);     // camaras del .py al coche (el diferencial es simetrico: se ve igual)

export function construir(K) {
  const B = kit(K), M = B.M, hijo = B.hijo;
  const C = coche(B, {U, ox: 3.59, z0: -0.32 * U, sin: ['3.59,-1', '3.59,1']});
  const dif = B.vacio('dif_piv', [0, 0, 0]); dif.rotation.set(0, 0, -Math.PI / 2);
  const ORO = B.mat('corona_m', [0.95, 0.68, 0.18], 1, 0.22), AZUL = B.mat('pinon_m', [0.15, 0.4, 0.9], 0.9, 0.3);
  const VERDE = B.mat('satelite_m', [0.1, 0.78, 0.35], 0.8, 0.3), NAR = B.mat('planetario_m', [1, 0.45, 0.08], 0.8, 0.3);
  const caja = hijo(dif, B.carcasa(B.tubo('caja_dif', 1.35, 1.27, 1.6, [0.15, 0, 0], M.acero_o, [0, Math.PI / 2, 0]), 'metal'));
  const portador = hijo(dif, B.vacio('portador', [0, 0, 0]));
  hijo(portador, B.cil('corona', RC, 0.12, [0.62, 0, 0], [0, Math.PI / 2, 0], ORO, 96));
  for (let k = 0; k < 36; k++) {
    const a = 2 * Math.PI * k / 36, d = hijo(portador, B.caja(`diente_co${k}`, -0.07, 0.07, -0.05, 0.05, -0.06, 0.06, ORO));
    d.position.set(0.49, 0.85 * Math.cos(a), 0.85 * Math.sin(a)); d.rotation.set(a, 0, 0);
  }
  for (let k = 0; k < 8; k++) { const a = 2 * Math.PI * k / 8; hijo(portador, B.cil(`perno_co${k}`, 0.04, 0.2, [0.62, 0.6 * Math.cos(a), 0.6 * Math.sin(a)], [0, Math.PI / 2, 0], M.acero)); }
  hijo(portador, B.carcasa(B.tubo('jaula', 0.62, 0.56, 0.9, [0, 0, 0], M.acero, [0, Math.PI / 2, 0]), 'metal'));
  hijo(portador, B.cil('cruceta', 0.05, 1.1, [0, 0, 0], [0, 0, 0], M.acero));
  const sats = [1, -1].map(s => { const piv = hijo(portador, B.vacio('sat_piv', [0, 0, s * 0.36])); hijo(piv, B.rueda_dentada(s > 0 ? 'satelite' : 'satelite2', RS, 10, 0.12, VERDE)); return piv; });
  const planet = [[-1, 'izq'], [1, 'der']].map(([s, nombre]) => {
    const piv = hijo(dif, B.vacio(`eje_${nombre}`, [0, 0, 0]));
    const g = hijo(piv, B.rueda_dentada(`planetario_${nombre}`, RP, 12, 0.12, NAR, 'X')); g.position.set(s * 0.36, 0, 0);
    const L = RW - 0.7;
    hijo(piv, B.cil(`palier_${nombre}`, 0.08, L, [s * (0.36 + L / 2), 0, 0], [0, Math.PI / 2, 0], B.mat('palier_m', [0.8, 0.82, 0.86], 1, 0.2)));
    hijo(piv, B.cil(`junta_${nombre}`, 0.16, 0.3, [s * (RW - 0.5), 0, 0], [0, Math.PI / 2, 0], M.goma));
    hijo(piv, B.cil(`rueda_dif_${nombre}`, 0.32 * U, 0.22 * U, [s * RW, 0, 0], [0, Math.PI / 2, 0], M.goma, 64));
    hijo(piv, B.cil(`llanta_dif_${nombre}`, 0.22 * U, 0.22 * U + 0.06, [s * RW, 0, 0], [0, Math.PI / 2, 0], B.mat('llanta_dif', [0.55, 0.57, 0.6], 1, 0.3), 48));
    hijo(piv, B.caja(`marca_${nombre}`, s * RW - 0.62, s * RW + 0.62, -0.1, 0.1, 0.3, 1.0, M.amarillo));
    return piv;
  });
  const pinon = hijo(dif, B.vacio('pinon_piv', [0.49 - 0.07 - 0.3, -0.85, 0]));
  hijo(pinon, B.rueda_dentada('pinon_dif', 0.3, 9, 0.2, AZUL, 'Y'));
  hijo(pinon, B.cil('cardan', 0.09, 12, [0, -6.2, 0], [Math.PI / 2, 0, 0], B.mat('cardan_m', [0.4, 0.42, 0.46], 0.9, 0.35)));
  hijo(dif, B.caja('aceite_dif', -0.55, 0.85, -1.15, 1.15, -1.25, -0.8, B.mat('aceite_m', [0.12, 0.05, 0.005], 0, 0.15, null, 0, 0, 0.8)));
  const aceite = B.flujo('gota', Array.from({length: 25}, (_, i) => { const a = -2 * Math.PI * i / 24; return [1.1 * Math.cos(a), -0.74, 1.1 * Math.sin(a)]; }), 16,
    B.mat('gota_m', [1, 0.6, 0.1], 0, 0.2, [1, 0.55, 0.08], 1.6), 0.04);
  let tc = null, dl = null;
  return {
    grupo: B.raiz, piezas: B.n,
    separa: [[pinon, [0, -1.4, 0]], [planet[0], [-1.0, 0, 0]], [planet[1], [1.0, 0, 0]], [sats[0], [0, 0, 0.7]], [sats[1], [0, 0, -0.7]]],
    animar(a, p, t, k, guion) {
      tc ??= integrar(guion, aa => W(aa)); dl ??= integrar(guion, (aa, pp) => DIF(aa, pp) * W(aa));
      const c = tc(k, p), d = dl(k, p);
      const izq = a !== 'atascada' ? c + d : 0, der = a !== 'atascada' ? c - d : 2 * c;
      const sat = a === 'atascada' ? (der - c) * RP / RS : d * RP / RS;
      portador.rotation.set(c, 0, 0);
      planet[0].rotation.set(izq, 0, 0); planet[1].rotation.set(der, 0, 0);
      sats.forEach((s, i) => s.rotation.set(0, 0, sat * (i ? -1 : 1)));
      pinon.rotation.set(0, -c * 0.85 / 0.3, 0);
      C.fundir(['general', 'lejos'].includes(a) ? (k ? suave(p / 0.25) : 1) : a === 'por_dentro' ? Math.max(0, 1 - p / 0.35) ** 1.5 : 0);
      aceite.mover(c / (2 * Math.PI), 1, !['general', 'lejos', 'despiece'].includes(a));
    },
    plano(a, p, q) {
      if (a === 'general' || a === 'lejos') return [lerp(V(21, -9, 8), V(19, -8.2, 7.2), q), V(-5, 0.5, -0.3), 40];
      if (a === 'pinon_corona') return [lerp(Lc(-1.3, -2.6, 1.1), Lc(-1.0, -2.2, 0.9), q), Lc(0.3, -0.7, 0), 45];
      if (a === 'satelites') return [lerp(Lc(-1.2, -3.0, 1.2), Lc(-1.0, -2.7, 1.0), q), Lc(0, 0, 0), 45];
      if (a === 'despiece') return [lerp(Lc(-3.0, -7.0, 2.6), Lc(-3.4, -8.0, 3.0), q), Lc(0, -0.3, 0), 40];
      if (['curva', 'atascada', 'funciona'].includes(a)) return [lerp(V(5.5, -7.5, 4.2), V(5.0, -6.8, 3.8), q), V(0, 0, 0), 45];
      return null;
    },
  };
}
