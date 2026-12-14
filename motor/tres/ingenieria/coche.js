// Coche compacto de 5 puertas generico (sin marcas) para poner alrededor de las maquetas de coche (motor, frenos,
// suspension, diferencial...). Medido en metros: x desde el paragolpes delantero, y desde el centro, z desde el suelo.
// Uso: const C = coche(B, {U, ox, z0, yc, sin}); C.fundir(op) en animar (0 = invisible, 1 = entero).
//   U unidades de maqueta por metro, ox = metro de x que cae en x=0, z0 = z de la maqueta donde esta el suelo,
//   yc = y del centro del coche en la maqueta, sin = ruedas que no se ponen (p. ej. ['0.9,-1'] = delantera izquierda).
import * as THREE from 'three';

// Carroceria por secciones (como se modela un coche): en cada x una seccion redondeada entre abajo y arriba,
// con media anchura w; 'cierra' estrecha la parte alta (la cabina se mete hacia dentro).
export const tramo = pts => x => { if (x <= pts[0][0]) return pts[0][1]; for (let i = 1; i < pts.length; i++) if (x <= pts[i][0]) { const [x0, a] = pts[i - 1], [x1, b] = pts[i], u = (x - x0) / (x1 - x0), q = u * u * (3 - 2 * u); return a + (b - a) * q; } return pts.at(-1)[1]; };
export function seccionada(xs, abajo, arriba, ancho, cierra = 0, n = 5, radio = null) {
  // seccion = rectangulo de esquinas redondeadas (radio fijo: costados planos y sin bultos); sin radio, superelipse
  const K = 10, M = radio ? 4 * K : 40, pos = [], idx = [];
  for (const x of xs) {
    const zb = abajo(x), zt = Math.max(zb + 0.001, arriba(x)), w = ancho(x), zc = (zb + zt) / 2, h = (zt - zb) / 2;
    for (let j = 0; j < M; j++) {
      let y, z;
      if (radio) {
        const r = Math.min(radio, h * 0.95, w * 0.95), q = Math.floor(j / K), a = (q + (j % K) / K) * Math.PI / 2;
        const cy = (q === 0 || q === 3 ? 1 : -1) * (w - r), cz = (q < 2 ? 1 : -1) * (h - r);
        y = (cy + r * Math.cos(a)) / w; z = (cz + r * Math.sin(a)) / h;
      } else {
        const a = (j / M) * 2 * Math.PI, c = Math.cos(a), s = Math.sin(a);
        y = Math.sign(c) * Math.abs(c) ** (2 / n); z = Math.sign(s) * Math.abs(s) ** (2 / n);
      }
      pos.push(x, y * w * (1 - cierra * Math.max(0, z)), zc + z * h);
    }
  }
  for (let i = 0; i < xs.length - 1; i++) for (let j = 0; j < M; j++) {
    const a = i * M + j, b = i * M + (j + 1) % M, c = a + M, d = b + M; idx.push(a, b, c, b, d, c);
  }
  for (const [i, dir] of [[0, -1], [xs.length - 1, 1]]) {   // tapas delante y detras
    const k = pos.length / 3, x = xs[i]; pos.push(x, 0, (abajo(x) + Math.max(abajo(x) + 0.001, arriba(x))) / 2);
    for (let j = 0; j < M; j++) { const a = i * M + j, b = i * M + (j + 1) % M; if (dir > 0) idx.push(k, a, b); else idx.push(k, b, a); }
  }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx); g.computeVertexNormals(); return g;
}
export const pasos = (a, b, k) => Array.from({length: k + 1}, (_, i) => a + (b - a) * i / k);

export const RUEDAS = {delante: 0.9, detras: 3.59, y: m => 0.9 - 0.6 / m, r: 0.32};   // ejes y radio (metros)

export function coche(B, {U = 7, ox = 0.75, z0 = -2.6, yc = 0, sin = []} = {}) {
  const X = m => (m - ox) * U, Zs = m => z0 + m * U;
  // el coche alrededor del motor (contexto): compacto de 5 puertas generico (sin marcas), medido en metros y pasado
  // a unidades de la maqueta (U por metro) para que el motor quepa bajo un capo bajo; se desvanece poco a poco al entrar
  const T = pts => tramo(pts.map(([x, v]) => [X(x), v]));
  const PINT = B.mat('pintura', [0.62, 0.05, 0.04], 0.45, 0.22), VID = B.mat('vidrio_coche', [0.1, 0.14, 0.18], 0.85, 0.04, null, 0, 0, 0.85);
  const NEG = B.mat('negro_brillo', [0.03, 0.03, 0.035], 0.3, 0.25), CROMO = B.mat('llanta', [0.78, 0.8, 0.83], 1, 0.18);
  const ancho = T([[0, 0.72], [0.25, 0.86], [0.8, 0.9], [3.9, 0.9], [4.25, 0.85], [4.37, 0.78]].map(([x, w]) => [x, w * U]));
  const cintura = T([[0, Zs(0.5)], [0.07, Zs(0.72)], [0.3, Zs(0.86)], [0.75, Zs(0.9)], [1.45, Zs(0.9)], [3.9, Zs(1.0)], [4.28, Zs(0.97)], [4.37, Zs(0.62)]]);
  const techo = T([[1.42, Zs(0.89)], [2.25, Zs(1.42)], [2.6, Zs(1.47)], [3.45, Zs(1.46)], [3.9, Zs(1.39)], [4.3, Zs(1.02)]]);
  const arco = (c, r) => [[c - r, 0.2], [c - r * 0.9, 0.38], [c - r * 0.6, 0.55], [c, 0.66], [c + r * 0.6, 0.55], [c + r * 0.9, 0.38], [c + r, 0.2]];
  const bajo = T([[0, 0.24], [0.15, 0.18], ...arco(0.9, 0.42), ...arco(3.59, 0.42), [4.25, 0.2], [4.37, 0.3]].map(([x, z]) => [x, Zs(z)]));
  const coche = B.malla('coche', seccionada(pasos(X(0), X(4.37), 160), bajo, cintura, ancho, 0.06, 7, 0.16 * U), PINT);
  const cabina = B.malla('cabina', seccionada(pasos(X(1.42), X(4.3), 60), x => cintura(x) - 0.4, techo, x => ancho(x) - 0.25, 0.25, 6, 0.12 * U), VID);
  const tejado = B.malla('tejado', seccionada(pasos(X(2.25), X(4.05), 40), x => techo(x) - 0.12, x => techo(x) + 0.04, x => (ancho(x) - 0.25) * 0.7, 0, 8), PINT);
  const cocheP = [coche, cabina, tejado];
  const W = 0.9 * U;
  cocheP.push(
    B.caja('rejilla', X(0.01), X(0.06), -0.42 * U, 0.42 * U, Zs(0.34), Zs(0.52), NEG),                  // parrilla negra (sin logo)
    B.caja('toma_baja', X(0.0), X(0.05), -0.55 * U, 0.55 * U, Zs(0.22), Zs(0.3), NEG),
    B.caja('alerón', X(3.82), X(4.12), -0.62 * U, 0.62 * U, Zs(1.36), Zs(1.4), NEG),
    B.caja('luneta_marco', X(4.2), X(4.3), -0.6 * U, 0.6 * U, Zs(0.98), Zs(1.02), NEG));
  for (const y of [-1, 1]) {
    cocheP.push(
      B.caja(`faro${y}`, X(0.06), X(0.32), y * 0.68 * U - 0.13 * U, y * 0.68 * U + 0.13 * U, Zs(0.66), Zs(0.74), B.mat('faro', [1, 0.97, 0.9], 0, 0.2, [1, 0.95, 0.85], 2.5)),
      B.caja(`piloto${y}`, X(4.2), X(4.33), y * 0.64 * U - 0.13 * U, y * 0.64 * U + 0.13 * U, Zs(0.88), Zs(0.96), B.mat('piloto', [0.9, 0.04, 0.03], 0, 0.3, [1, 0.06, 0.03], 2.2)),
      B.caja(`espejo${y}`, X(1.55), X(1.72), y * (W + 0.1) - 0.4, y * (W + 0.1) + 0.4, Zs(0.98), Zs(1.08), NEG),
      B.caja(`maneta${y}`, X(2.35), X(2.47), y * W - 0.06, y * W + 0.06, Zs(0.95), Zs(0.98), PINT),
      B.caja(`maneta2${y}`, X(3.25), X(3.37), y * W - 0.06, y * W + 0.06, Zs(0.96), Zs(0.99), PINT),
      B.caja(`puerta${y}`, X(2.8), X(2.81), y * W - 0.03, y * W + 0.03, Zs(0.3), Zs(0.9), NEG),
      B.caja(`puerta_d${y}`, X(1.6), X(1.61), y * W - 0.03, y * W + 0.03, Zs(0.35), Zs(0.88), NEG));
    for (const xr of [0.9, 3.59]) if (!sin.includes(`${xr},${y}`)) {   // rueda: neumatico, llanta plateada con radios y buje
      const c = [X(xr), y * (W - 0.6), Zs(0.32)];
      cocheP.push(B.cil(`neumatico${xr}${y}`, 0.32 * U, 0.22 * U, c, [Math.PI / 2, 0, 0], B.mat('goma_coche', [0.04, 0.04, 0.045], 0, 0.85)),
        B.cil(`llanta${xr}${y}`, 0.22 * U, 0.22 * U + 0.06, c, [Math.PI / 2, 0, 0], CROMO),
        B.cil(`buje${xr}${y}`, 0.05 * U, 0.22 * U + 0.12, c, [Math.PI / 2, 0, 0], NEG));
      for (let k = 0; k < 5; k++) {
        const a = k * 2 * Math.PI / 5;
        cocheP.push(B.malla(`radio${xr}${y}${k}`, new THREE.BoxGeometry(0.08 * U, 0.04, 0.4 * U).translate(0, 0, 0.2 * U).rotateY(a).translate(c[0], c[1] + y * (0.11 * U + 0.06), c[2]), NEG));
      }
    }
  }
  if (yc) cocheP.forEach(o => { o.position.y += yc; });
  cocheP.forEach(o => { o.userData.op0 = o.material.opacity; });   // fijado al construir: igual en todas las maquinas
  return {
    partes: cocheP,
    fundir(op) {
      cocheP.forEach(o => { const m = o.material; m.opacity = op * o.userData.op0; m.transparent = true; m.depthWrite = m.opacity > 0.99; o.visible = m.opacity > 0.01; });
    },
  };
}
