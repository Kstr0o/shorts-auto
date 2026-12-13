// Ascensor: port de motor/blender/mecanismos/ascensor.py (mismas acciones, piezas y camaras), dentro de un edificio fantasma.
import * as THREE from 'three';
import { kit } from '../bl.js';
import { V, lerp, suave } from '../base.js';

const PISOS = 3, H = 3.2, TOP = PISOS * H + 0.4;
export const ACCIONES = ['general', 'por_dentro', 'sube', 'baja', 'funciona', 'polea', 'contrapeso', 'freno', 'puertas', 'despiece', 'de_cerca', 'gira', 'lejos'];
export const PIEZAS = ['cabina', 'contrapeso', 'polea_asc', 'motor_asc', 'cables', 'guia', 'freno_seg', 'hueco'];
export const CENTRO = [0, 0, 5.0], TAM = 3.4, ALEJA = 1.5, CERRADAS = ['general', 'lejos'], SUELO_CAMARA = 0.4;
export const ESCENARIO = 'ciudad', CAJA = {x0: -9, x1: 10, z0: -6, z1: 6, suelo: 0, calle: 5.2, fila: -4.6, plaza: 3.2, libre: [-5, 6]};

export function construir(K) {
  const B = kit(K), M = B.M, hijo = B.hijo;
  const HOR = B.mat('hormigon', [0.55, 0.55, 0.52], 0, 0.9);
  // los rellanos de cada planta, en fantasma (en Blender, forjados de plastico)
  for (let k = 1; k <= PISOS; k++) B.carcasa(B.caja(`forjado${k}`, -3.0, -1.8, -1.2, 1.2, k * H - 0.15, k * H, HOR), 'hormigon');
  const hueco = B.carcasa(B.caja_hueca('hueco', -1.8, 2.6, -1.2, 1.2, 0, TOP + 1.4, 0.12, HOR), 'hormigon');
  B.caja('guia', -1.45, -1.35, -0.05, 0.05, 0, TOP, M.acero); B.caja('guia2', 1.35, 1.45, -0.05, 0.05, 0, TOP, M.acero);
  B.caja('guia_cp', 2.15, 2.25, 0.5, 0.6, 0, TOP, M.acero);
  const cab = B.vacio('cabina_piv', [0, 0, 0.1]);
  const CM = B.mat('cabina_m', [0.75, 0.72, 0.65], 0.6, 0.35);
  // cabina abierta por delante (en Blender se restaba el hueco de la puerta): fondo, lados, suelo y techo
  hijo(cab, B.caja('cabina', -1.3, 1.3, 0.84, 0.9, 0, 2.6, CM));
  for (const s of [-1, 1]) hijo(cab, B.caja(`cabina_l${s}`, s < 0 ? -1.3 : 1.24, s < 0 ? -1.24 : 1.3, -0.9, 0.9, 0, 2.6, CM));
  hijo(cab, B.caja('cabina_suelo', -1.3, 1.3, -0.9, 0.9, 0, 0.06, CM)); hijo(cab, B.caja('cabina_techo', -1.3, 1.3, -0.9, 0.9, 2.54, 2.6, CM));
  for (const s of [-1, 1]) hijo(cab, B.caja(`cabina_f${s}`, s < 0 ? -1.3 : 0.6, s < 0 ? -0.6 : 1.3, -0.9, -0.84, 0, 2.6, CM));
  const puertas = [-1, 1].map(s => [hijo(cab, B.caja(`puerta_cab${s}`, s > 0 ? 0 : -0.6, s > 0 ? 0.6 : 0, -0.95, -0.9, 0.06, 2.3, M.aluminio)), s]);
  hijo(cab, B.caja('freno_seg', -1.28, -1.12, -0.15, 0.15, -0.1, 0.25, M.rojo)); hijo(cab, B.caja('freno_seg2', 1.12, 1.28, -0.15, 0.15, -0.1, 0.25, M.rojo));
  const luz = new THREE.PointLight('#ffe6b3', 3, 4, 1.5); luz.position.set(0, 0, 2.3); cab.add(luz);
  const cp = B.vacio('contrapeso_piv', [2.2, 0.2, 0]);
  hijo(cp, B.caja('contrapeso', -0.2, 0.2, -0.55, 0.55, 0, 2.0, M.acero_o));
  for (let k = 1; k < 8; k++) hijo(cp, B.caja(`lingote${k}`, -0.21, 0.21, -0.56, 0.56, k * 0.25 - 0.01, k * 0.25 + 0.01, M.negro));
  B.carcasa(B.caja('sala_maquinas', -1.8, 2.6, -1.2, 1.2, TOP + 1.3, TOP + 1.45, B.mat('hormigon2', [0.5, 0.5, 0.48], 0, 0.9)), 'hormigon');
  const polea = B.vacio('polea_piv', [1.1, 0.2, TOP + 0.6]);
  hijo(polea, B.rueda_dentada('polea_asc', 0.5, 24, 0.3, M.acero_o, 'Y', 0.04));
  hijo(polea, B.caja('marca_polea', -0.05, 0.05, -0.16, 0.16, 0.3, 0.48, M.amarillo));
  B.cil('motor_asc', 0.4, 0.8, [1.1, 0.85, TOP + 0.6], [Math.PI / 2, 0, 0], M.azul);
  B.caja('bancada', 0.3, 2.0, -0.5, 1.3, TOP - 0.05, TOP + 0.05, M.acero_o);
  const cableC = B.cil('cables', 0.03, 1.0, [0, 0, 0], [0, 0, 0], M.acero_o), cableP = B.cil('cable_cp', 0.03, 1.0, [0, 0, 0], [0, 0, 0], M.acero_o);
  return {
    grupo: B.raiz, piezas: B.n,
    separa: [[hueco, [0, 2.4, 0]], [cab, [-0.4, -2.2, 0]], [cp, [1.4, -1.6, 0]], [polea, [0, -1.4, 1.2]]],
    animar(a, p, t) {
      let z;
      const mez = (x, y, k) => x + (y - x) * k;
      if (a === 'sube') z = mez(0.1, H + 0.1, suave(p * 1.2));
      else if (a === 'baja') z = mez(2 * H + 0.1, H + 0.1, suave(p * 1.2));
      else if (a === 'funciona') z = mez(0.1, 2 * H + 0.1, suave(p));
      else if (a === 'contrapeso') z = mez(0.1, 2 * H, suave(p));
      else if (a === 'freno') z = H + 1.2 - 0.3 * suave(p * 4);
      else if (a === 'puertas') z = H + 0.1;
      else z = H + 0.1 + 0.4 * Math.sin(t * 0.8);
      cab.position.set(0, 0, z);
      const zc = TOP - 2.0 - z + 0.2;
      cp.position.set(2.2, 0.2, zc);
      polea.rotation.set(0, -z / 0.5, 0);
      for (const [c, x, top, bot] of [[cableC, 0.6, TOP + 0.6, z + 2.6], [cableP, 1.6, TOP + 0.6, zc + 2.0]]) {
        c.position.set(x, 0.2, (top + bot) / 2); c.scale.set(1, 1, Math.max(0.01, top - bot));
      }
      const abre = a === 'puertas' ? suave((p - 0.3) * 3) : 0;
      for (const [pu, s] of puertas) pu.position.set(s * 0.6 * abre, 0, 0);
    },
    plano(a, p, q) {
      if (a === 'general') return [lerp(V(-6.5, -15, 8.5), V(-6.0, -14, 8.0), q), V(0.3, 0, 5.4), 40];
      if (a === 'polea') return [lerp(V(-1.2, -3.2, TOP + 1.6), V(-0.9, -2.8, TOP + 1.4), q), V(1.1, 0.3, TOP + 0.4), 40];
      if (a === 'contrapeso') return [lerp(V(5.0, -6.0, 6.0), V(4.6, -5.5, 5.6), q), V(1.6, 0, 4.6), 40];
      if (a === 'freno' || a === 'de_cerca') return [lerp(V(-3.4, -3.4, H + 2.8), V(-3.0, -3.0, H + 2.4), q), V(-1.0, 0, H + 1.2), 40];
      if (a === 'puertas') return [lerp(V(-0.6, -5.5, H + 1.6), V(-0.4, -4.8, H + 1.4), q), V(0, 0, H + 1.2), 40];
      return null;
    },
  };
}
