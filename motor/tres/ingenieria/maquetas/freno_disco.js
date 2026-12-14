// Freno de disco: port de motor/blender/mecanismos/freno_disco.py (mismas acciones, piezas y camaras), montado en la
// rueda delantera izquierda de un coche aparcado en la ciudad (coche.js). Cada pieza con su color; el disco se pone al rojo.
import * as THREE from 'three';
import { kit } from '../bl.js';
import { coche } from '../coche.js';
import { V, lerp, suave, integrar } from '../base.js';

const ZP = 1.15, U = 9;       // altura de la pinza; unidades de maqueta por metro del coche
export const ACCIONES = ['general', 'por_dentro', 'funciona', 'frena', 'pastillas', 'piston', 'calor', 'despiece', 'de_cerca', 'gira', 'lejos'];
export const PIEZAS = ['disco', 'pinza', 'pastilla_ext', 'pastilla_int', 'piston_freno', 'latiguillo', 'buje'];
export const CENTRO = [0, 0, 0.3], TAM = 1.7, ALEJA = 1.3, CERRADAS = ['general', 'lejos'], SUELO_CAMARA = -2.6, ESCALA = 0.033;
export const ESCENARIO = 'ciudad', CAJA = {x0: -3, x1: 3, z0: -2, z1: 2, suelo: -0.32 * U * ESCALA - 0.06, calle: -1.3, plaza: 2.6};
const APRIETA = {frena: 1, pastillas: 1, calor: 1, piston: 1};

export function construir(K) {
  const B = kit(K), M = B.M, hijo = B.hijo;
  const RW = 0.9 * U - 0.6;                       // la rueda delantera izquierda del coche cae en y = -RW
  const C = coche(B, {U, ox: 0.9, z0: -0.32 * U, yc: RW, sin: ['0.9,-1']});
  // la rueda de este lado, en fantasma: neumatico y llanta para que se vea el freno por dentro
  const neum = B.tubo('neumatico_f', 0.32 * U, 0.215 * U, 0.22 * U, [0, -0.6, 0], B.mat('goma_f', [0.05, 0.05, 0.06], 0, 0.85, null, 0, 0, 0.35), [Math.PI / 2, 0, 0]);
  const llanta = B.tubo('llanta_f', 0.215 * U, 0.2 * U, 0.2 * U, [0, -0.6, 0], B.mat('llanta_f', [0.75, 0.78, 0.82], 1, 0.2, null, 0, 0, 0.3), [Math.PI / 2, 0, 0]);
  const DISCO = B.mat('disco_m', [0.62, 0.63, 0.66], 1, 0.3, [1, 0.2, 0.02], 0.01);
  const rueda = B.vacio('rueda', [0, 0, 0]);
  hijo(rueda, B.tubo('disco', 1.4, 0.55, 0.14, [0, 0, 0], DISCO, [Math.PI / 2, 0, 0]));
  const RAN = B.mat('ranura_m', [0.25, 0.26, 0.3], 1, 0.4);
  for (let k = 0; k < 18; k++) {                  // rayas y agujeros para que se note el giro
    const a = 2 * Math.PI * k / 18;
    hijo(rueda, B.malla(`ranura${k}`, new THREE.BoxGeometry(0.04, 0.15, 0.6).translate(0, 0, 1.0).rotateY(a), RAN));
    hijo(rueda, B.cil(`agujero${k}`, 0.045, 0.16, [0.82 * Math.sin(a + 0.17), 0, 0.82 * Math.cos(a + 0.17)], [Math.PI / 2, 0, 0], M.negro));
  }
  hijo(rueda, B.cil('buje', 0.55, 0.5, [0, 0.25, 0], [Math.PI / 2, 0, 0], B.mat('buje_m', [0.3, 0.32, 0.36], 0.9, 0.35)));
  const ORO = B.mat('esparrago_m', [0.85, 0.65, 0.2], 1, 0.25);
  for (let k = 0; k < 5; k++) { const a = 2 * Math.PI * k / 5; hijo(rueda, B.cil(`esparrago${k}`, 0.06, 0.4, [0.32 * Math.cos(a), -0.18, 0.32 * Math.sin(a)], [Math.PI / 2, 0, 0], ORO)); }
  // pinza roja: cuerpo de dentro macizo, puente arriba y cuerpo de fuera translucido para ver pastillas y piston
  const ROJO = B.mat('pinza_m', [0.85, 0.08, 0.05], 0.3, 0.3), ROJO_T = B.mat('pinza_t', [0.9, 0.1, 0.06], 0.3, 0.3, null, 0, 0, 0.4);
  const pz = B.vacio('pinza_piv', [0, 0, 0]);
  hijo(pz, B.caja('pinza', -0.55, 0.55, 0.14, 0.5, ZP - 0.45, ZP + 0.45, ROJO));
  hijo(pz, B.caja('pinza_puente', -0.55, 0.55, -0.5, 0.5, ZP + 0.22, ZP + 0.45, ROJO));
  hijo(pz, B.caja('pinza_fuera', -0.55, 0.55, -0.5, -0.14, ZP - 0.45, ZP + 0.22, ROJO_T));
  hijo(pz, B.caja('pinza_letras', -0.3, 0.3, -0.505, -0.5, ZP - 0.1, ZP + 0.05, B.mat('pinza_raya', [0.95, 0.95, 0.95], 0, 0.4)));
  B.caja('soporte', -0.25, 0.25, 0.45, 0.7, ZP - 0.2, ZP + 0.2, B.mat('soporte_m', [0.35, 0.35, 0.38], 0.8, 0.4));
  const PAST = B.mat('pastilla_m', [0.95, 0.62, 0.08], 0.2, 0.6), FRIC = B.mat('friccion_m', [0.2, 0.16, 0.12], 0, 0.9), PLACA = B.mat('placa_m', [0.12, 0.45, 0.85], 0.8, 0.3);
  const pastilla = (nombre, s) => {
    const o = B.caja(nombre, -0.4, 0.4, -0.05, 0.05, -0.225, 0.225, PAST);
    hijo(o, B.caja(nombre + '_friccion', -0.38, 0.38, s * 0.05 - 0.012, s * 0.05 + 0.012, -0.21, 0.21, FRIC));
    hijo(o, B.caja(nombre + '_placa', -0.42, 0.42, Math.min(-s * 0.05, -s * 0.09), Math.max(-s * 0.05, -s * 0.09), -0.245, 0.245, PLACA));
    return o;
  };
  const pext = pastilla('pastilla_ext', 1), pint = pastilla('pastilla_int', -1);
  const piston = B.cil('piston_freno', 0.24, 0.22, [0, 0, ZP - 0.15], [Math.PI / 2, 0, 0], B.mat('piston_m', [0.75, 0.85, 0.95], 1, 0.15));
  const lat = B.curva('latiguillo', [[0.5, -0.35, ZP + 0.3], [1.1, -0.4, ZP + 0.6], [1.6, -0.2, ZP + 1.4]], 0.05, B.mat('latiguillo_m', [0.06, 0.06, 0.07], 0, 0.6));
  B.cil('racor', 0.08, 0.14, [0.5, -0.35, ZP + 0.3], [0, 0, 0], ORO);
  const LIQ = B.mat('liquido', [0.2, 0.6, 1], 0, 0.3, [0.25, 0.65, 1], 1.4);
  const liquido = B.flujo('liq', [[1.6, -0.2, ZP + 1.4], [1.1, -0.4, ZP + 0.6], [0.5, -0.38, ZP + 0.3], [0.05, -0.38, ZP - 0.1]], 8, LIQ, 0.05);
  const calor = B.anillo('calor', 0.98, 0.42, [0, 0, 0], B.mat('calor_m', [1, 0.3, 0.02], 0, 0.5, [1, 0.35, 0.05], 2.5, 0, 0.5), [Math.PI / 2, 0, 0]);
  calor.scale.set(1, 1, 0.18);
  let giro = null;
  return {
    grupo: B.raiz, piezas: B.n,
    separa: [[pz, [0, 0, 1.3]], [pext, [0, -1.0, 0.7]], [pint, [0, 1.0, 0.7]], [piston, [0, -1.6, 0.7]], [rueda, [0, 0, -0.6]], [lat, [0.4, 0, 1.0]]],
    animar(a, p, t, k, guion) {
      const apr = a in APRIETA ? suave(p * 3) : a === 'funciona' ? (0.3 < p && p < 0.75 ? 1 : 0) : 0;
      giro ??= integrar(guion, (aa, pp) => {
        const ap = aa in APRIETA ? suave(pp * 3) : aa === 'funciona' ? (0.3 < pp && pp < 0.75 ? 1 : 0) : 0;
        return 6 * (1 - (aa === 'calor' ? 0.7 : 1) * ap);
      });
      rueda.rotation.set(0, giro(k, p), 0);
      neum.visible = llanta.visible = !['pastillas', 'piston', 'despiece'].includes(a);
      C.fundir(['general', 'lejos'].includes(a) ? (k ? suave(p / 0.25) : 1) : a === 'por_dentro' ? Math.max(0, 1 - p / 0.35) ** 1.5 : 0);
      const g = 0.06 * (1 - apr);                  // hueco entre pastilla y disco
      pext.position.set(0, -0.12 - g, ZP - 0.175); pint.position.set(0, 0.12 + g, ZP - 0.175); piston.position.set(0, -0.29 - g, ZP - 0.15);
      liquido.mover(t, 0.6, apr > 0.2);
      const rojo = a === 'calor' ? suave(p * 1.3) : a === 'frena' ? 0.25 * suave(p * 2) : 0;
      const dm = B.n.disco.material; dm.emissive.setRGB(1, 0.22, 0.02); dm.emissiveIntensity = Math.max(0.01, 2.5 * rojo); dm.color.setRGB(0.62 + 0.38 * rojo, 0.63 - 0.3 * rojo, 0.66 - 0.55 * rojo);   // el estilo clona: se usa el de la malla
      calor.visible = rojo > 0.05; calor.material.opacity = 0.6 * rojo;
      calor.material.emissiveIntensity = 2.5 * rojo;
    },
    plano(a, p, q) {
      if (a === 'general' || a === 'lejos') return [lerp(V(-22, -36, 14), V(-20, -33, 13), q), V(12, 4, 0), 40];
      if (a === 'pastillas') return [lerp(V(-1.0, -1.9, ZP + 0.9), V(-0.7, -1.6, ZP + 0.7), q), V(0, 0, ZP - 0.2), 45];
      if (a === 'piston') return [lerp(V(0.9, -1.8, ZP + 0.6), V(0.7, -1.5, ZP + 0.4), q), V(0, -0.3, ZP - 0.1), 45];
      if (a === 'despiece') return [lerp(V(-3.5, -7.5, 2.6), V(-4.0, -8.5, 3.0), q), V(0, -0.3, 0.5), 40];
      return null;
    },
  };
}
