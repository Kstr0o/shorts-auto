// Grua torre: port de motor/blender/mecanismos/grua.py (mismas acciones, piezas y camaras).
import { kit } from '../bl.js';
import { V, lerp, suave } from '../base.js';

const ZJ = 8.0, XC = [-3.4, -1.2];
export const ACCIONES = ['general', 'por_dentro', 'sube', 'carro', 'gira_grua', 'funciona', 'contrapeso', 'tambor', 'gancho', 'despiece', 'de_cerca', 'gira', 'lejos'];
export const PIEZAS = ['mastil_l0', 'pluma_l0', 'contrapeso', 'carro', 'gancho', 'tambor', 'caseta', 'cabina', 'corona', 'carga'];
export const CENTRO = [2.5, 0, 5.0], TAM = 6.5, CERRADAS = ['general', 'lejos'], SUELO_CAMARA = 0.4;
export const ESCENARIO = 'ciudad', CAJA = {x0: -8, x1: 12, z0: -6, z1: 6, suelo: 0, calle: 5.5, fila: -4.5, plaza: 4, libre: [-5, 10]};

export function construir(K) {
  const B = kit(K), M = B.M, hijo = B.hijo;
  const celosia = (nombre, x0, x1, z0, z1, ancho, m, vert = false) => {
    const h = ancho / 2, n = Math.max(2, Math.floor(Math.abs(vert ? z1 - z0 : x1 - x0) / ancho)), sal = [];
    [[-h, -h], [-h, h], [h, h], [h, -h]].forEach(([a, b], i) => sal.push(vert
      ? B.cil(`${nombre}_l${i}`, 0.04, z1 - z0, [a, b, (z0 + z1) / 2], [0, 0, 0], m, 8)
      : B.cil(`${nombre}_l${i}`, 0.035, x1 - x0, [(x0 + x1) / 2, a, z0 + h + b], [0, Math.PI / 2, 0], m, 8)));
    [[-h, -h, h, -h], [h, -h, h, h], [h, h, -h, h], [-h, h, -h, -h]].forEach(([a0, b0, a1, b1], i) => {
      const pts = [];
      for (let k = 0; k <= n; k++) { const u = k / n, s = k % 2;
        pts.push(vert ? [s ? a0 : a1, s ? b0 : b1, z0 + u * (z1 - z0)] : [x0 + u * (x1 - x0), s ? a0 : a1, z0 + h + (s ? b0 : b1)]); }
      sal.push(B.curva(`${nombre}_z${i}`, pts, 0.02, m, false));
    });
    return sal;
  };
  B.caja('zapata_g', -1.2, 1.2, -1.2, 1.2, 0, 0.4, B.mat('hormigon', [0.6, 0.6, 0.58], 0, 0.85));
  // la obra que construye: estructura de hormigon de 3 plantas con pilares, forjados, esperas de acero, andamio y valla
  const HO = B.mat('hormigon_obra', [0.5, 0.5, 0.48], 0, 0.9), ARM = B.mat('ferralla', [0.55, 0.25, 0.12], 0.6, 0.5);
  for (let k = 0; k < 3; k++) {
    B.caja(`forjado_obra${k}`, 6.2, 10.6, -2.2, 2.2, (k + 1) * 1.1 - 0.12, (k + 1) * 1.1, HO);
    for (const x of [6.4, 7.8, 9.2, 10.4]) for (const y of [-2.0, 0, 2.0]) B.caja(`pilar_obra${k}${x}${y}`, x - 0.1, x + 0.1, y - 0.1, y + 0.1, k * 1.1, (k + 1) * 1.1 - 0.12, HO);
  }
  for (const x of [6.4, 7.8, 9.2, 10.4]) for (const y of [-2.0, 0, 2.0]) for (const d of [-0.05, 0.05]) B.caja(`espera${x}${y}${d}`, x + d - 0.01, x + d + 0.01, y - 0.01, y + 0.01, 3.3, 3.75, ARM);
  for (let z = 0.55; z < 3.4; z += 0.55) B.caja(`andamio_h${z.toFixed(2)}`, 6.0, 10.8, -2.45, -2.38, z, z + 0.03, M.amarillo);
  for (let x = 6.0; x <= 10.81; x += 0.8) B.caja(`andamio_v${x.toFixed(1)}`, x - 0.02, x + 0.02, -2.45, -2.41, 0, 3.4, M.amarillo);
  for (let x = -2; x < 11; x += 0.5) B.caja(`valla${x}`, x, x + 0.45, -3.2, -3.17, 0, 0.45, B.mat('valla', [0.9, 0.9, 0.9], 0, 0.6));
  B.caja('palets_obra', 2.6, 3.6, 1.2, 2.0, 0, 0.35, B.mat('palet2', [0.75, 0.5, 0.25], 0, 0.7));
  B.caja('bloques_obra', 2.7, 3.5, 1.3, 1.9, 0.35, 0.75, B.mat('bloques', [0.7, 0.68, 0.62], 0, 0.9));
  celosia('mastil', 0, 0, 0.4, ZJ - 0.5, 0.9, M.amarillo, true);
  const alta = B.vacio('giro_piv');
  const hijos = [B.cil('corona', 0.75, 0.3, [0, 0, ZJ - 0.35], [0, 0, 0], M.acero_o)];
  const pluma = celosia('pluma', 0.4, 9.0, ZJ, ZJ + 0.7, 0.7, M.amarillo);
  hijos.push(...pluma, ...celosia('contrapluma', XC[0], -0.4, ZJ, ZJ + 0.7, 0.7, M.amarillo));
  hijos.push(B.cil('torre_punta', 0.12, 2.6, [0, 0, ZJ + 1.3], [0, 0, 0], M.amarillo));
  hijos.push(B.curva('tirante1', [[0, 0, ZJ + 2.6], [6.5, 0, ZJ + 0.7]], 0.025, M.acero, false));
  hijos.push(B.curva('tirante2', [[0, 0, ZJ + 2.6], [XC[0] + 0.3, 0, ZJ + 0.7]], 0.025, M.acero, false));
  const cp = B.caja('contrapeso', XC[0] - 0.1, XC[0] + 1.1, -0.5, 0.5, ZJ - 1.4, ZJ + 0.1, B.mat('hormigon_cp', [0.55, 0.55, 0.53], 0, 0.85));
  for (let k = 1; k < 5; k++) hijos.push(B.caja(`junta_cp${k}`, XC[0] - 0.11, XC[0] + 1.11, -0.51, 0.51, ZJ - 1.4 + k * 0.3 - 0.015, ZJ - 1.4 + k * 0.3 + 0.015, M.negro));
  const cs = B.carcasa(B.caja_hueca('caseta', XC[1] - 1.0, XC[1] + 0.6, -0.55, 0.55, ZJ + 0.7, ZJ + 1.7, 0.05, M.blanco), 'escudo');
  const tambor = B.vacio('tambor_piv', [XC[1] - 0.2, 0, ZJ + 1.15]);
  hijo(tambor, B.cil('tambor', 0.3, 0.7, [0, 0, 0], [Math.PI / 2, 0, 0], M.acero_o));
  for (let k = 0; k < 4; k++) { const r = new (B.raiz.constructor)(); r.rotation.y = k * Math.PI / 2; tambor.add(r); hijo(r, B.caja(`raya${k}`, 0.28, 0.32, -0.36, 0.36, -0.03, 0.03, M.amarillo)); }
  hijos.push(cp, cs, tambor, B.cil('motor_g', 0.25, 0.5, [XC[1] + 0.25, 0, ZJ + 1.05], [0, Math.PI / 2, 0], M.azul));
  hijos.push(B.caja('cabina', 0.45, 1.4, -1.25, -0.45, ZJ - 0.9, ZJ + 0.1, M.blanco), B.caja('cabina_vidrio', 1.38, 1.42, -1.2, -0.5, ZJ - 0.75, ZJ - 0.05, M.vidrio));
  const carro = B.vacio('carro_piv', [5.0, 0, 0]);
  hijo(carro, B.caja('carro', -0.4, 0.4, -0.45, 0.45, ZJ - 0.25, ZJ, M.rojo));
  const cable = hijo(carro, B.vacio('cable_piv', [0, 0, ZJ - 0.25]));
  hijo(cable, B.cil('cable', 0.025, 1.0, [0, 0, -0.5], [0, 0, 0], M.acero));
  const gancho = hijo(carro, B.vacio('gancho_piv', [0, 0, 2]));
  hijo(gancho, B.caja('aparejo', -0.22, 0.22, -0.15, 0.15, 0, 0.35, M.amarillo));
  hijo(gancho, B.curva('gancho', [[0, 0, 0], [0, 0, -0.3], [0.12, 0, -0.42], [0.2, 0, -0.3]], 0.04, M.acero_o, false));
  for (const s of [-1, 1]) hijo(gancho, B.curva(`eslinga${s}`, [[0, 0, -0.35], [s * 0.55, 0, -1.25]], 0.015, M.negro, false));
  hijo(gancho, B.caja('carga', -0.65, 0.65, -0.5, 0.5, -1.95, -1.25, B.mat('palet', [0.75, 0.5, 0.25], 0, 0.7)));
  hijos.push(carro);
  hijos.forEach(o => alta.add(o));
  const separa = [[cp, [-1.5, 0, 0]], [cs, [0, -1.6, 0.8]], [carro, [0, -1.6, 0]], ...pluma.map(o => [o, [0, 0, 1.5]])];
  return {
    grupo: B.raiz, piezas: B.n, separa,
    animar(a, p, t) {
      let x = 5.0, L = ZJ - 0.25 - 1.95, g = 0;
      if (['sube', 'tambor', 'gancho'].includes(a)) L = ZJ - 2.2 + (2.5 - (ZJ - 2.2)) * suave(p * 1.2);
      else if (a === 'carro') { L = 2.5; x = 3 + 5 * suave(p * 1.2); }
      else if (a === 'gira_grua') { L = 2.5; g = 1.6 * suave(p); }
      else if (a === 'funciona') { L = ZJ - 2.2 + (2.5 - (ZJ - 2.2)) * suave(p * 3); x = 5 + 3 * suave(p * 3 - 1); g = 1.2 * suave(p * 3 - 2); }
      else if (['por_dentro', 'de_cerca', 'contrapeso'].includes(a)) L = 2.5 + Math.sin(t) * 0.4;
      carro.position.set(x, 0, 0); cable.scale.set(1, 1, L); gancho.position.set(0, 0, ZJ - 0.25 - L);
      alta.rotation.set(0, 0, g); tambor.rotation.set(0, -L * 3.2, 0);
    },
    plano(a, p, q) {
      if (a === 'tambor' || a === 'por_dentro') return [lerp(V(-0.2, -4.4, ZJ + 2.4), V(-0.4, -3.8, ZJ + 2.1), q), V(XC[1] - 0.2, 0, ZJ + 1.1), 40];
      if (a === 'contrapeso') return [lerp(V(1.5, -9.0, ZJ + 2.5), V(1.0, -8.2, ZJ + 2.1), q), V(XC[0] + 0.8, 0, ZJ - 0.3), 40];
      if (a === 'gancho') { const z = ZJ - 0.25 - (ZJ - 2.2 + (2.5 - (ZJ - 2.2)) * suave(p * 1.2)); return [V(3.0, -5.5, z + 1.0), V(5.0, 0, z - 0.8), 40]; }
      if (a === 'de_cerca') return [lerp(V(4.6, -8.4, ZJ + 1.6), V(4.0, -7.6, ZJ + 1.3), q), V(0.6, 0, ZJ - 0.3), 40];
      if (a === 'carro') return [lerp(V(2.0, -12, ZJ - 1.0), V(3.0, -11, ZJ - 1.5), q), V(5.5, 0, ZJ - 2.0), 40];
      return null;
    },
  };
}
