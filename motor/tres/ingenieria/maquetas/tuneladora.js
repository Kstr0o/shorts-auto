// Tuneladora: la misma maqueta que motor/blender/mecanismos/tuneladora.py (mismas acciones, piezas y camaras).
import { construir as geometria, XF } from '../tuneladora.js';
import { V, lerp } from '../base.js';

export const ACCIONES = ['general', 'por_dentro', 'funciona', 'cabeza', 'tornillo', 'anillos', 'gatos', 'despiece', 'de_cerca', 'gira', 'lejos'];
export const PIEZAS = ['terreno_t', 'cabeza_t', 'disco_t', 'escudo_t', 'tornillo_t', 'cinta_t', 'gato_t', 'anillo_t'];
export const CENTRO = [0, 0, 0], TAM = 3.4, CERCA = 0.9, CERRADAS = ['general'];
export const ESCENARIO = 'ciudad', CAJA = {x0: -9, x1: 6, z0: -3.5, z1: 3.5, suelo: 3.12};

export function construir(K) {
  const T = geometria(K), P = T.P;
  const piezas = {terreno_t: P.terreno, cabeza_t: P.cabeza, disco_t: P.disco, escudo_t: P.escudo, tornillo_t: P.tornillo,
    cinta_t: P.cinta, gato_t: P.gato, anillo_t: P.anillo};
  const separa = [[P.escudo, [0, 0, 2.2]], [P.cabeza, [2.0, 0, 0]], [P.tornillo, [0, -2.5, 0]], [P.anillo, [-1.2, 0, -2.0]],
    ...P.gatos.map(g => [g, [-0.6, 0, 0]])];
  return {
    grupo: T.grupo, piezas, separa,
    animar(a, p, t) {
      T.animar(t, {
        gira: ['funciona', 'cabeza', 'de_cerca', 'tornillo', 'por_dentro', 'gatos', 'anillos'].includes(a),
        tierra: ['funciona', 'tornillo', 'cabeza', 'por_dentro'].includes(a),
        empuje: ['gatos', 'funciona'].includes(a) ? p : 0,
        monta: ['anillos', 'funciona'].includes(a) ? Math.max(0, Math.min(1, (p - 0.2) / 0.6)) : 1,
      });
    },
    plano(a, p, q) {
      if (a === 'cabeza' || a === 'de_cerca') return [lerp(V(XF + 3.6, -2.6, 1.2), V(XF + 3.0, -2.2, 1.0), q), V(XF, 0, 0), 45];
      if (a === 'tornillo') return [lerp(V(XF - 2.0, -7.0, 1.8), V(XF - 2.4, -6.2, 1.5), q), V(XF - 2.6, 0, -0.5), 45];
      if (a === 'general') return [lerp(V(-13.9, -13.4, 5.3), V(-12.6, -12.2, 4.8), q), V(-1.5, 0, 0.4), 45];   // de frente: calle encima y tunel debajo
      if (a === 'anillos' || a === 'gatos') return [lerp(V(XF - 2.0, -5.0, 1.4), V(XF - 2.6, -4.4, 1.2), q), V(XF - 4.0, 0, 0), 45];
      return null;
    },
  };
}
