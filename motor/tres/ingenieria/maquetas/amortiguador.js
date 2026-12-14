// Amortiguador con muelle (suspension): port de motor/blender/mecanismos/amortiguador.py (mismas acciones, piezas y
// camaras), en la rueda delantera izquierda de un coche aparcado (coche.js). La carroceria sube y baja con el muelle;
// en 'bache' pasa un resalto bajo la rueda. El muelle se simula una vez para todo el video (igual en todas las maquinas).
import { kit } from '../bl.js';
import { coche } from '../coche.js';
import { V, lerp, suave } from '../base.js';

const U = 9, RW = 0.9 * U - 0.6, DY = 1.8, ZH = -2.2, RR = 0.32 * U;   // coche; la rueda queda DY por fuera del amortiguador
export const ACCIONES = ['general', 'por_dentro', 'funciona', 'bache', 'muelle', 'aceite', 'sin_aceite', 'despiece', 'de_cerca', 'gira', 'lejos'];
export const PIEZAS = ['muelle_s', 'vastago', 'piston_amort', 'aceite', 'tubo_amort', 'copela'];
export const CENTRO = [0, 0, 0.6], TAM = 2.0, CERRADAS = ['general', 'lejos'], SUELO_CAMARA = ZH - RR + 0.4, ESCALA = 0.033;
export const ESCENARIO = 'ciudad', CAJA = {x0: -3, x1: 3, z0: -2, z1: 2, suelo: (ZH - RR) * ESCALA - 0.06, calle: -1.3, plaza: 2.6};
const FPS = 30;
const fuerza = (a, p, t) => a === 'bache' ? (0.25 < p && p < 0.3 ? -6 : 0) : ['funciona', 'aceite', 'de_cerca', 'muelle'].includes(a) ? -3 * Math.max(0, Math.sin(t * 4)) ** 8 : a === 'sin_aceite' ? (p < 0.05 ? -6 : 0) : 0;

function simular(guion) {      // muelle + rozamiento (mucho con aceite, casi nada sin el), fotograma a fotograma
  let z = 0, vz = 0, t = 0; const tabla = [];
  guion.forEach(({a, dur}) => {
    const n = Math.max(1, Math.round(dur * FPS)), fila = [];
    for (let i = 0; i <= n; i++) {
      fila.push([z, vz]); if (i === n) break;
      const roce = a === 'sin_aceite' ? 0.4 : 5.5;
      vz += (fuerza(a, i / n, t) * 8 - 30 * z - roce * vz) / FPS; z = Math.max(-0.7, Math.min(0.5, z + vz / FPS)); t += 1 / FPS;
    }
    tabla.push(fila);
  });
  return (k, p) => { const f = tabla[k], x = Math.max(0, Math.min(1, p)) * (f.length - 1), i = Math.floor(x), j = Math.min(i + 1, f.length - 1), u = x - i; return [f[i][0] + (f[j][0] - f[i][0]) * u, f[i][1] + (f[j][1] - f[i][1]) * u]; };
}

export function construir(K) {
  const B = kit(K), M = B.M, hijo = B.hijo;
  const C = coche(B, {U, ox: 0.9, z0: ZH - RR, yc: RW - DY, sin: ['0.9,-1']});
  C.partes.forEach(o => { o.userData.zb = o.position.z; });
  // la rueda de este lado, translucida, con su mangueta y el brazo de abajo
  const neum = B.tubo('neumatico_s', RR, 0.215 * U, 0.22 * U, [0, -DY, ZH], B.mat('goma_s', [0.05, 0.05, 0.06], 0, 0.85, null, 0, 0, 0.35), [Math.PI / 2, 0, 0]);
  const llanta = B.tubo('llanta_s', 0.215 * U, 0.2 * U, 0.2 * U, [0, -DY, ZH], B.mat('llanta_s', [0.75, 0.78, 0.82], 1, 0.2, null, 0, 0, 0.3), [Math.PI / 2, 0, 0]);
  const GRIS = B.mat('mangueta_m', [0.35, 0.37, 0.42], 0.8, 0.4);
  B.cil('buje_s', 0.6, 0.5, [0, -DY + 0.2, ZH], [Math.PI / 2, 0, 0], GRIS);
  B.caja('mangueta', -0.25, 0.25, -DY + 0.4, 0.15, ZH - 0.25, -1.75, GRIS);
  B.caja('brazo_abajo', -1.4, 1.4, -DY + 0.3, 3.2, ZH - 0.75, ZH - 0.45, B.mat('brazo_m', [0.12, 0.12, 0.14], 0.6, 0.5));
  B.carcasa(B.tubo('tubo_amort', 0.42, 0.36, 2.6, [0, 0, -0.5], B.mat('tubo_m', [0.2, 0.45, 0.95], 0.8, 0.35)), 'metal');
  const ACEITE = B.mat('aceite_m', [0.95, 0.55, 0.08], 0, 0.1, [0.9, 0.5, 0.06], 0.5, 0, 0.55);
  B.cil('aceite', 0.35, 2.45, [0, 0, -0.5], [0, 0, 0], ACEITE);
  B.cil('ojo_abajo', 0.2, 0.3, [0, 0, -2.0], [Math.PI / 2, 0, 0], M.acero);
  B.cil('plato_abajo', 0.75, 0.08, [0, 0, -0.6], [0, 0, 0], B.mat('plato_m', [0.15, 0.4, 0.9], 0.8, 0.3));
  const arriba = B.vacio('arriba', [0, 0, 2.6]);        // lo que sube y baja: vastago, piston y copela
  hijo(arriba, B.cil('vastago', 0.1, 2.6, [0, 0, -1.3], [0, 0, 0], B.mat('vastago_m', [0.9, 0.92, 0.95], 1, 0.08)));
  const pi = hijo(arriba, B.cil('piston_amort', 0.35, 0.22, [0, 0, -2.6], [0, 0, 0], B.mat('piston_a', [0.1, 0.8, 0.4], 0.7, 0.3)));
  for (let k = 0; k < 4; k++) hijo(pi, B.cil(`agujero${k}`, 0.05, 0.24, [0.2 * Math.cos(k * 1.57), 0.2 * Math.sin(k * 1.57), 0], [0, 0, 0], M.negro));
  hijo(arriba, B.cil('copela', 0.75, 0.08, [0, 0, -0.05], [0, 0, 0], B.mat('copela_m', [1, 0.5, 0.1], 0.6, 0.35)));
  hijo(arriba, B.cil('soporte', 0.3, 0.3, [0, 0, 0.15], [0, 0, 0], M.goma));
  const muelle = B.muelle('muelle_s', 0.62, 3.1, 7, 0.06, B.mat('muelle_m', [0.9, 0.08, 0.06], 0.5, 0.3)); muelle.position.set(0, 0, -0.56);
  const gotas = [0, 1].map(j => B.flujo(`gota${j}`, [[0, 0, 0.3], [0, 0, -0.3]], 3, B.mat('gota_a', [1, 0.65, 0.15], 0, 0.2, [1, 0.6, 0.1], 1.8), 0.045));
  const resalto = B.cil('resalto', 0.9, 2.4, [0, -DY, -60], [Math.PI / 2, 0, 0], B.mat('resalto_m', [0.95, 0.75, 0.1], 0, 0.6));
  resalto.scale.set(1, 1, 1);
  let sim = null;
  return {
    grupo: B.raiz, piezas: B.n, separa: [[arriba, [0, 0, 1.6]], [muelle, [0, -1.3, 0.3]]],
    animar(a, p, t, k, guion) {
      sim ??= simular(guion);
      const [z, vz] = sim(k, p);
      arriba.position.set(0, 0, 2.6 + z);
      muelle.scale.set(1, 1, (2.6 + z - 0.05 + 0.56) / 3.1);
      C.partes.forEach(o => { o.position.z = o.userData.zb + z; });     // la carroceria va con la copela
      C.fundir(['general', 'lejos'].includes(a) ? (k ? suave(p / 0.25) : 1) : a === 'por_dentro' ? Math.max(0, 1 - p / 0.35) ** 1.5 : 0);
      neum.visible = llanta.visible = !['aceite', 'de_cerca', 'despiece'].includes(a);
      const ver = Math.abs(vz) > 0.2 && a !== 'sin_aceite';
      gotas.forEach((g, j) => {
        const x = 0.2 * Math.cos(j * Math.PI), y = 0.2 * Math.sin(j * Math.PI);
        g.pts = [V(x, y, z + 0.25), V(x, y, z - 0.25)]; if (vz < 0) g.pts.reverse();
        g.largos = [0.5]; g.total = 0.5; g.mover(t, 1.2, ver);
      });
      // el resalto pasa bajo la rueda justo cuando llega el golpe (p 0.25-0.3)
      const u = a === 'bache' ? (p - 0.275) / 0.1 : null;
      resalto.position.set(u !== null && Math.abs(u) < 3 ? -u * 2.5 : 0, -DY, u !== null && Math.abs(u) < 3 ? ZH - RR - 0.55 : -60);
    },
    plano(a, p, q) {
      if (a === 'general' || a === 'lejos') return [lerp(V(-26, -40, 13), V(-24, -37, 12), q), V(14, 5, -2), 40];
      if (a === 'aceite' || a === 'de_cerca') return [lerp(V(-1.7, -3.4, 0.9), V(-1.4, -3.0, 0.7), q), V(0, 0, 0.0), 45];
      if (a === 'muelle') return [lerp(V(-1.4, -2.6, 1.6), V(-1.1, -2.3, 1.4), q), V(0, 0, 0.8), 45];
      if (['bache', 'funciona', 'sin_aceite'].includes(a)) return [lerp(V(-5.5, -9.5, 1.2), V(-5.0, -8.8, 1.0), q), V(0, -0.8, -0.6), 45];
      return null;
    },
  };
}
