// Base de las maquetas three.js del canal de ingenieria: lo mismo que mecanismos/_base.py + _maqueta.py de Blender
// (camaras de siempre, corte que se abre, despiece, minimo de distancia), para que los episodios valgan igual en los dos motores.
// Una maqueta (maquetas/<nombre>.js) exporta:
//   ACCIONES, PIEZAS (los mismos nombres que en Blender), CENTRO y TAM (en coordenadas de Blender: Z arriba, delante = -Y),
//   CERCA, ALEJA, CERRADAS, ESCENARIO ('ciudad'...), CAJA {x0, x1, z0, z1, suelo} (three.js) y
//   construir(K) -> {grupo, piezas: {nombre: Object3D}, separa: [[obj, [dx,dy,dz] Blender]], animar(a, p, t), plano(a, p, q, t)}
//   plano devuelve [camara, mira, lente] en coordenadas de Blender (como en Python) o null para la camara de siempre.
import * as THREE from 'three';

export const suave = t => { t = Math.max(0, Math.min(1, t)); return t * t * (3 - 2 * t); };
export const V = (x, y, z) => new THREE.Vector3(x, y, z);
export const lerp = (a, b, q) => a.clone().lerp(b, q);
export const deBlender = v => V(v.x, v.z, -v.y);            // Blender (Z arriba, delante -Y) -> three.js (Y arriba, delante +Z)
export const fovDeLente = lente => 2 * Math.atan(18 / lente) * 180 / Math.PI;   // sensor de 36 mm, vertical

export function camaraBase(M, a, p, q) {
  const C = V(...M.CENTRO), R = M.TAM, c = (v, k = R) => C.clone().add(v.multiplyScalar(k));
  if (a === 'general') return [lerp(c(V(-1.6, -4.6, 1.5)), c(V(-0.9, -4.3, 0.9)), q), C, 50];
  if (a === 'de_cerca') return [lerp(c(V(0.5, -2.0, 0.5)), c(V(0.3, -1.6, 0.3)), q), C, 60];
  if (a === 'gira') { const g = -1.2 + 2.4 * q; return [c(V(Math.sin(g) * 4.2, -Math.cos(g) * 4.2, 1.0)), C, 50]; }
  if (a === 'lejos') return [lerp(c(V(-0.8, -4.2, 1.0)), c(V(-2.5, -13, 3.5)), q), C, 50];
  if (a === 'arriba') return [lerp(c(V(0.2, -0.8, 5.0)), c(V(0.1, -0.6, 4.0)), q), C, 50];
  if (a === 'bajo') return [lerp(c(V(1.2, -3.2, -1.4)), c(V(0.8, -2.8, -1.1)), q), c(V(0, 0, 0.3)), 35];
  if (a === 'por_dentro') return [lerp(c(V(-1.5, -4.4, 1.3)), c(V(-0.8, -3.0, 0.7)), q), C, 50];
  if (a === 'despiece') return [lerp(c(V(-1.4, -4.4, 1.4)), c(V(-2.0, -5.6, 1.8)), q), C, 50];
  if (a === 'funciona') return [lerp(c(V(-0.9, -3.6, 0.8)), c(V(-0.6, -3.2, 0.6)), q), C, 50];
  let h = 0; for (const ch of a) h += ch.charCodeAt(0); h %= 5;           // angulo propio de cada accion
  const ang = [-0.7, -0.35, 0, 0.35, 0.7][h], alto = [0.6, 1.2, 0.3, 0.9, 1.5][h], d = 4.4 + (3.6 - 4.4) * q;
  return [c(V(Math.sin(ang) * d, -Math.cos(ang) * d, alto)), C, 50];
}

// Pose de la camara (three.js) de una accion en el punto p (0-1) de su frase
export function pose(M, inst, a, p, t) {
  const q = suave(p);
  let [cam, mira, lente] = inst.plano?.(a, p, q, t) || camaraBase(M, a, p, q);
  const d = cam.clone().sub(mira).multiplyScalar(M.ALEJA ?? 1);
  const minimo = (M.CERCA ?? 1.6) * M.TAM * (M.ALEJA ?? 1) * lente / 50;
  if (d.length() < minimo) d.setLength(minimo);
  // encuadre del escenario (como barrio.encuadre): plano mas abierto y algo mas alto, para que se vea donde esta la maqueta
  const L = d.length(), m2 = mira.clone().add(V(0, 0, -0.06 * L));
  const c2 = m2.clone().add(mira.clone().add(d).sub(m2).multiplyScalar(1.45)).add(V(0, 0, 0.16 * L));
  if (M.SUELO_CAMARA != null) c2.z = Math.max(c2.z, M.SUELO_CAMARA);    // que el encuadre no meta la camara bajo tierra
  const e = M.ESCALA ?? 1;    // maqueta pequena dentro de un escenario a escala real (ESCALA en la maqueta): la camara se acerca igual
  return {cam: deBlender(c2.multiplyScalar(e)), mira: deBlender(m2.multiplyScalar(e)), fov: fovDeLente(lente)};
}

// Cuanto esta abierta la carcasa (0 cerrada, 1 abierta) en una accion
export const abierta = (M, a, p) => (M.CERRADAS || ['general']).includes(a) ? 0 : a === 'por_dentro' ? suave((p - 0.1) / 0.5) : 1;

// Despiece: cada pieza registrada se aparta su distancia en la accion 'despiece'
export function despiece(inst, a, p) {
  const k = a === 'despiece' ? suave(p * 1.4) : 0;
  for (const [o, d] of inst.separa || []) {
    // se quita el desplazamiento anterior solo si nadie ha movido la pieza desde entonces (animar puede ponerla en su sitio
    // en cada fotograma: guardar una base fija congelaba el piston durante todo un trozo y saltaba al siguiente)
    const u = o.userData, off = deBlender(V(...d)).multiplyScalar(k);
    if (u.off && u.dejado?.equals(o.position)) o.position.sub(u.off);
    o.position.add(off); u.off = off; u.dejado = o.position.clone();
  }
}

// Giro que acelera y frena (velocidad que cambia por accion) sin estado entre fotogramas: se integra una vez el video
// entero (guion = [{a, dur}] que pintar.html pasa a animar) y cada fotograma lee su angulo. Asi todas las maquinas
// del render por trozos dan lo mismo y no hay saltos entre frases. vel(a, p) en rad/s; suav = cuanto sigue a vel.
export function integrar(guion, vel, suav = 0.12, fps = 30) {
  const tabla = []; let ang = 0, v = null;
  guion.forEach(({a, dur}) => {
    const n = Math.max(1, Math.round(dur * fps)), fila = [];
    for (let i = 0; i <= n; i++) { const o = vel(a, i / n); v = v === null ? o : v + (o - v) * suav; fila.push(ang); if (i < n) ang += v / fps; }
    tabla.push(fila);
  });
  return (k, p) => { const f = tabla[k], x = Math.max(0, Math.min(1, p)) * (f.length - 1), i = Math.floor(x), j = Math.min(i + 1, f.length - 1); return f[i] + (f[j] - f[i]) * (x - i); };
}
