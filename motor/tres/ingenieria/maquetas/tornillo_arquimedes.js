// Tornillo de Arquimedes: port de motor/blender/mecanismos/tornillo_arquimedes.py (mismas acciones, piezas y camaras).
import * as THREE from 'three';
import { kit } from '../bl.js';
import { V, lerp } from '../base.js';

const LARGO = 4.6, VUELTAS = 6, R0 = 0.12, R1 = 0.55, TH = 55 * Math.PI / 180, BASE = [-1.6, 0, 0.2];
export const ACCIONES = ['general', 'por_dentro', 'funciona', 'bolsas', 'sale_arriba', 'abajo', 'despiece', 'de_cerca', 'gira', 'lejos'];
export const PIEZAS = ['rosca_a', 'eje_a', 'tubo_t', 'bolsa0', 'motor_t', 'canal_t'];
export const CENTRO = [0.4, 0, 1.5], TAM = 3.2, CERRADAS = ['general', 'lejos'], SUELO_CAMARA = 0.4;
export const HORA = 'atardecer';
export const ESCENARIO = 'campo', CAJA = {x0: -5, x1: 6, z0: -3, z1: 3, suelo: 0, centro: [0.5, 0], camino: 4.5};

export function construir(K) {
  const B = kit(K), M = B.M, hijo = B.hijo;
  const MAD = B.mat('madera_t', [0.42, 0.25, 0.12], 0, 0.6);
  const tor = B.vacio('tornillo_piv', BASE); tor.rotation.set(0, TH, 0);
  const tb = hijo(tor, B.carcasa(B.tubo('tubo_t', 0.64, 0.58, LARGO - 0.3, [0, 0, LARGO / 2 + 0.1], MAD), 'escudo'));
  const gir = hijo(tor, B.vacio('giro_t'));
  const pos = [], n = VUELTAS * 32;          // la rosca: una cinta helicoidal de R0 a R1
  for (let i = 0; i < n; i++) for (const j of [i, i + 1]) {
    const a = 2 * Math.PI * VUELTAS * j / n, z = LARGO * j / n;
    pos.push([R0 * Math.cos(a), R0 * Math.sin(a), z], [R1 * Math.cos(a), R1 * Math.sin(a), z]);
  }
  const tri = []; for (let i = 0; i < pos.length; i += 4) tri.push(...pos[i], ...pos[i + 1], ...pos[i + 3], ...pos[i], ...pos[i + 3], ...pos[i + 2]);
  const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.Float32BufferAttribute(tri, 3)); geo.computeVertexNormals();
  const rosca = hijo(gir, B.caja('rosca_a', 0, 0.01, 0, 0.01, 0, 0.01, MAD)); rosca.geometry = geo; rosca.position.set(0, 0, 0);
  rosca.material = MAD.clone(); rosca.material.side = THREE.DoubleSide;
  hijo(gir, B.cil('eje_a', R0, LARGO + 0.6, [0, 0, LARGO / 2], [0, 0, 0], M.acero_o));
  const mot = hijo(tor, B.cil('motor_t', 0.3, 0.5, [0, 0, LARGO + 0.6], [0, 0, 0], M.verde));
  const bolsas = Array.from({length: VUELTAS}, (_, k) => { const b = hijo(tor, B.esfera(`bolsa${k}`, 0.3, [0, 0, 0], M.agua, 24)); b.scale.set(0.9, 1.2, 0.55); return b; });
  B.caja('estanque', -4.5, 0.5, -2.0, 2.0, -0.6, 0.0, M.agua);
  B.caja('fondo_e', -4.6, 0.6, -2.1, 2.1, -0.7, -0.6, B.mat('tierra', [0.25, 0.18, 0.12], 0, 0.9));
  const tx = BASE[0] + LARGO * Math.sin(TH), tz = BASE[2] + LARGO * Math.cos(TH);
  B.caja_hueca('canal_t', tx + 0.2, tx + 3.0, -0.7, 0.7, tz - 1.1, tz - 0.6, 0.06, MAD);
  B.caja('agua_canal', tx + 0.26, tx + 2.94, -0.64, 0.64, tz - 1.04, tz - 0.75, M.agua);
  B.caja('pilar_t', tx + 1.0, tx + 2.2, -0.5, 0.5, -0.6, tz - 1.1, B.mat('piedra_t', [0.5, 0.48, 0.45], 0, 0.8));
  const chorro = Array.from({length: 6}, (_, k) => B.esfera(`cae${k}`, 0.08, [0, 0, -60], M.agua, 12));
  const fin = [tx + 0.25, tz - 0.2];
  return {
    grupo: B.raiz, piezas: B.n, separa: [[tb, [0, 1.4, 0]], [mot, [0.8, 0, 0.6]]],
    animar(a, p, t) {
      const on = !['general', 'lejos', 'despiece'].includes(a), w = on ? t * 2.4 : 0;
      gir.rotation.set(0, 0, w);
      const paso = LARGO / VUELTAS, u = ((w / (2 * Math.PI)) % 1 + 1) % 1;
      bolsas.forEach((b, k) => { const z = (k + u) * paso; b.position.set(...(z < LARGO - 0.1 ? [0.33, 0, z] : [0, 0, -80])); });
      chorro.forEach((c, k) => { const s = (t * 1.5 + k / 6) % 1; c.position.set(...(on ? [fin[0] + 0.3 * s, 0, fin[1] - 0.8 * s * s] : [0, 0, -60])); });
    },
    plano(a, p, q) {
      if (a === 'bolsas' || a === 'de_cerca') return [lerp(V(-1.2, -3.2, 2.6), V(-1.0, -2.8, 2.4), q), V(0.3, 0, 1.4), 45];
      if (a === 'sale_arriba') return [lerp(V(3.6, -3.6, 4.0), V(3.2, -3.2, 3.8), q), V(2.4, 0, 2.6), 45];
      if (a === 'abajo') return [lerp(V(-2.8, -3.4, 1.0), V(-2.4, -3.0, 0.8), q), V(-1.4, 0, 0.3), 45];
      return null;
    },
  };
}
