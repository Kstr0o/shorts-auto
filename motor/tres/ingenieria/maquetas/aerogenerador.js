// Aerogenerador con la gondola en corte: port de motor/blender/mecanismos/aerogenerador.py (mismas acciones, piezas y camaras).
import { kit } from '../bl.js';
import { V, lerp, suave } from '../base.js';

const ZG = 8.4, GY = Math.PI / 2, FPS = 30;
export const ACCIONES = ['general', 'por_dentro', 'funciona', 'multiplicadora', 'generador', 'palas', 'orienta', 'despiece', 'de_cerca', 'gira', 'bajo', 'lejos'];
export const PIEZAS = ['palas_eolica', 'buje', 'eje_lento', 'multiplicadora', 'eje_rapido', 'generador', 'gondola', 'torre'];
export const CENTRO = [0, 0.7, ZG], TAM = 1.7, CERRADAS = ['general', 'lejos'];
export const SUELO_CAMARA = 0.4;
export const ESCENARIO = 'campo', CAJA = {x0: -6, x1: 6, z0: -4, z1: 4, suelo: 0, centro: [0, -0.6]};
export const SECUENCIAL = true;     // el giro del rotor acelera y frena: se calcula fotograma a fotograma

export function construir(K) {
  const B = kit(K), M = B.M, hijo = B.hijo;
  B.cono('torre', 0.5, 0.28, ZG - 0.4, [0, 0.6, (ZG - 0.4) / 2], [0, 0, 0], M.blanco);
  const cabeza = B.vacio('cabeza', [0, 0.6, 0]);
  const g = hijo(cabeza, B.caja_hueca('gondola', -0.6, 0.6, -0.8, 2.6, ZG - 0.55, ZG + 0.6, 0.06, M.blanco)); B.carcasa(g, 'metal');
  const rotor = hijo(cabeza, B.vacio('rotor_eolico', [0, -1.25, ZG]));
  hijo(rotor, B.cono('buje', 0.45, 0.08, 0.8, [0, -0.2, 0], [GY, 0, 0], M.blanco));
  const palas = [];
  for (let k = 0; k < 3; k++) {
    const piv = hijo(rotor, B.vacio(`raiz${k}`)); piv.rotation.set(0, 2 * Math.PI * k / 3, 0);
    palas.push(hijo(piv, B.helice(k ? `pala${k}` : 'palas_eolica', 1, 0.35, 4.6, 0.7, 0.1, 0, M.blanco, 'Y', 0.3)));
  }
  const lento = hijo(cabeza, B.vacio('lento', [0, -0.4, ZG]));
  hijo(lento, B.cil('eje_lento', 0.12, 1.3, [0, 0.6, 0], [GY, 0, 0], M.acero));
  const rg = hijo(lento, B.rueda_dentada('multiplicadora', 0.42, 28, 0.16, M.laton, 'Y')); rg.position.set(0, 1.2, 0);
  const rapido = hijo(cabeza, B.vacio('rapido', [0, 0.8, ZG + 0.56]));
  hijo(rapido, B.rueda_dentada('pinon_rapido', 0.16, 11, 0.16, M.acero_o, 'Y'));
  hijo(rapido, B.cil('eje_rapido', 0.06, 1.4, [0, 0.8, 0], [GY, 0, 0], M.acero));
  hijo(rapido, B.cil('rotor_gen', 0.26, 0.6, [0, 0.6, 0], [GY, 0, 0], M.cobre));
  const gen = hijo(cabeza, B.tubo('generador', 0.38, 0.3, 0.8, [0, 1.4, ZG + 0.56], B.mat('estator', [0.15, 0.35, 0.7], 0.6, 0.35), [GY, 0, 0])); B.carcasa(gen, 'metal');
  // detalle de la gondola: bancada, cojinete principal, disco de freno, carcasa de la multiplicadora, transformador, corona de orientacion,
  // radiador y anemometro; dentro de la torre una escalera y el cable que baja
  hijo(cabeza, B.caja('bancada_e', -0.45, 0.45, -0.7, 2.4, ZG - 0.5, ZG - 0.38, M.acero_o));
  hijo(cabeza, B.cil('cojinete_e', 0.2, 0.3, [0, -0.25, ZG], [GY, 0, 0], M.azul));
  hijo(cabeza, B.tubo('caja_multi_e', 0.52, 0.48, 0.4, [0, 0.8, ZG + 0.25], B.mat('caja_multi', [0.25, 0.45, 0.3], 0.5, 0.45, null, 0, 0, 0.45), [GY, 0, 0]));
  hijo(cabeza, B.cil('freno_e', 0.22, 0.03, [0, 1.15, ZG + 0.56], [GY, 0, 0], M.rojo));
  hijo(cabeza, B.caja('trafo_e', -0.35, 0.35, 2.0, 2.45, ZG - 0.38, ZG + 0.1, B.mat('trafo', [0.6, 0.6, 0.55], 0.3, 0.5)));
  for (let k = 0; k < 6; k++) hijo(cabeza, B.caja(`aleta_trafo${k}`, -0.37, 0.37, 2.05 + k * 0.07, 2.07 + k * 0.07, ZG - 0.36, ZG + 0.08, M.acero_o));
  hijo(cabeza, B.caja('radiador_e', -0.5, 0.5, 2.55, 2.62, ZG + 0.62, ZG + 0.95, M.acero_o));
  hijo(cabeza, B.cil('mastil_anem', 0.015, 0.4, [0.3, 2.3, ZG + 0.8], [0, 0, 0], M.acero));
  const anem = hijo(cabeza, B.vacio('anem_piv', [0.3, 2.3, ZG + 1.0]));
  for (let k = 0; k < 3; k++) { const a = k * 2 * Math.PI / 3; hijo(anem, B.esfera(`copa${k}`, 0.05, [0.12 * Math.cos(a), 0.12 * Math.sin(a), 0], M.negro, 10)); }
  B.anillo('corona_orienta', 0.33, 0.05, [0, 0.6, ZG - 0.45], M.laton);
  for (const dx of [-0.1, 0.1]) B.caja(`escalera_t${dx}`, dx - 0.01, dx + 0.01, 0.6 - 0.15, 0.6 - 0.13, 0.3, ZG - 0.6, M.acero);
  for (let z = 0.5; z < ZG - 0.6; z += 0.35) B.caja(`peldano_t${z.toFixed(2)}`, -0.1, 0.1, 0.6 - 0.15, 0.6 - 0.13, z, z + 0.015, M.acero);
  B.caja('subestacion_e', 1.0, 1.8, 0.2, 1.0, 0, 0.6, B.mat('subest', [0.5, 0.52, 0.5], 0.3, 0.6));
  const LUZ = B.mat('corriente', [1, 0.8, 0.1], 0, 0.3, [1, 0.75, 0.1], 2);
  const cable = B.flujo('chispa_cable', [[0, 1.8, ZG + 0.2], [0, 0.6, ZG - 0.6], [0, 0.6, 0.2]], 10, LUZ, 0.06);
  const viento = [[-2.5, ZG + 1.8], [2.4, ZG - 1.2], [-1.2, ZG - 2.8], [1.6, ZG + 3.0]].map(([x, z], j) => B.flujo(`viento${j}`, [[x, -6, z], [x, 4, z]], 3, M.aire, 0.05));
  const separa = [[rotor, [0, -1.6, 0]], [g, [0, 0, 1.6]], [gen, [0, 1.2, 0.5]], [rg, [0, 0, -0.9]], ...palas.map(p => [p, [0, 0, 1.2]])];
  let ang = 0, w = 0;
  return {
    grupo: B.raiz, piezas: B.n, separa,
    reiniciar() { ang = 0; w = 0; },

    animar(a, p, t) {
      anem.rotation.set(0, 0, t * 5);
      const objetivo = a === 'palas' && p > 0.35 ? 0 : 1.2;
      w += (objetivo - w) * 0.04; ang += w / FPS;
      rotor.rotation.set(0, ang, 0); lento.rotation.set(0, ang, 0); rapido.rotation.set(0, -ang * 0.42 / 0.16, 0);
      const paso = a === 'palas' ? 1.35 * suave(p * 1.6) : 0;
      palas.forEach(pa => pa.rotation.set(0, 0, paso));
      cabeza.rotation.set(0, 0, a === 'orienta' ? -0.9 * (1 - suave(p * 1.3)) : 0);
      cable.mover(t, 0.5, ['generador', 'funciona'].includes(a));
      viento.forEach(v => v.mover(t, 0.6, ['funciona', 'general', 'orienta', 'palas', 'bajo'].includes(a)));
    },
    plano(a, p, q) {
      if (a === 'general') return [lerp(V(-9, -17, 7.5), V(-8, -15.5, 7.2), q), V(0, 0, 6.0), 35];
      if (a === 'lejos') return [lerp(V(-8, -15, 7), V(-22, -45, 9), q), V(0, 0, 5.5), 35];
      if (a === 'bajo') return [lerp(V(-2.5, -5.5, 0.8), V(-2.2, -5.0, 0.7), q), V(0, 0, 8.0), 24];
      if (a === 'palas') return [lerp(V(-5, -11, 9.5), V(-4.5, -10, 9.2), q), V(0, -1, ZG), 35];
      if (a === 'orienta') return [lerp(V(-1, -7, 12.5), V(-1, -6.5, 12), q), V(0, 0.6, ZG), 35];
      if (a === 'despiece') return [lerp(V(-5.0, -8.5, ZG + 2.4), V(-5.6, -9.5, ZG + 2.8), q), V(0, 0.4, ZG + 0.4), 40];
      if (a === 'multiplicadora') return [lerp(V(-1.5, -1.2, ZG + 1.0), V(-1.2, -0.9, ZG + 0.8), q), V(0, 0.9, ZG + 0.2), 40];
      if (a === 'generador') return [lerp(V(-2.0, -1.5, ZG + 1.4), V(-1.7, -1.2, ZG + 1.1), q), V(0, 1.4, ZG + 0.2), 40];
      return null;
    },
  };
}
