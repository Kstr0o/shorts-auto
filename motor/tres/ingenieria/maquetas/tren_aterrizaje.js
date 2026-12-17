// Tren de aterrizaje principal de un avion de pasajeros, hecho para three.js, en el avion de avion.js aparcado en el aeropuerto.
// La pata se recoge hacia el fuselaje girando sobre su munon; el amortiguador (aceite y nitrogeno) se aprieta al tocar suelo.
// Cada pieza con su color: munon dorado, cilindro azul, vastago cromado, compas naranja, tirante verde, actuador morado,
// frenos de carbono que se ponen al rojo. U = 1,45 unidades por metro, coordenadas de Blender (Z arriba, delante = -Y).
import * as THREE from 'three';
import { kit } from '../bl.js';
import { V, lerp, suave, integrar } from '../base.js';
import { avion, ZS } from '../avion.js';

const GX = Math.PI / 2, PX = 2.2, PY = 5.4, PZ = 0.45;        // munon (eje de giro de la pata)
const RR = 0.92, ZR = ZS + RR;                                  // radio de rueda (0,63 m) y altura del eje con el avion en el suelo
const LARGO = PZ - ZR;                                          // del munon al eje de las ruedas con la pata sin apretar del todo
export const ACCIONES = ['general', 'por_dentro', 'funciona', 'sube', 'baja', 'aterriza', 'amortiguador', 'frenos', 'bloqueo', 'despiece', 'de_cerca', 'gira', 'lejos'];
export const PIEZAS = ['munon', 'cilindro', 'vastago', 'compas', 'tirante', 'actuador', 'ruedas', 'frenos_carbono', 'compuerta', 'aceite', 'nitrogeno'];
export const CENTRO = [PX, PY, -0.6], TAM = 2.2, CERCA = 0.9, ALEJA = 1, CERRADAS = ['general', 'lejos'], SUELO_CAMARA = ZS + 0.35, ESCALA = 0.2;
export const ESCENARIO = 'aeropuerto', CAJA = {x0: -8, x1: 8, z0: -4, z1: 3, suelo: ZS * 0.2};

export function construir(K) {
  const B = kit(K), M = B.M, hijo = B.hijo;
  const doble = m => { m.side = THREE.DoubleSide; return m; };
  const A = avion(B, {sinTren: true, motor: true});
  const todo = B.vacio('avion_entero', [0, 0, 0]);               // sube y baja entero al aterrizar
  A.partes.forEach(o => hijo(todo, o));
  const piv = hijo(todo, B.vacio('pata', [PX, PY, PZ]));         // gira sobre X para recogerse hacia +Y
  const ORO = B.mat('munon_m', [0.95, 0.72, 0.15], 1, 0.25), AZUL = B.mat('cilindro_m', [0.15, 0.4, 0.95], 0.6, 0.3);
  const CROMO = B.mat('vastago_m', [0.92, 0.94, 0.97], 1, 0.08), NAR = B.mat('compas_m', [1, 0.5, 0.05], 0.5, 0.35);
  hijo(todo, B.cil('munon', 0.13, 1.4, [PX, PY, PZ], [0, GX, 0], ORO));
  for (const dx of [-0.7, 0.7]) hijo(todo, B.caja(`herraje${dx}`, PX + dx - 0.12, PX + dx + 0.12, PY - 0.2, PY + 0.2, PZ, PZ + 0.35, M.acero_o));
  // cilindro de fuera (translucido: se ve el aceite y el nitrogeno) y vastago que entra al apretarse
  const cil = hijo(piv, B.tubo('cilindro', 0.2, 0.17, 1.15, [0, 0, -0.55], doble(B.mat('cilindro_t', [0.15, 0.4, 0.95], 0.5, 0.3, null, 0, 0, 0.45))));
  hijo(piv, B.anillo('collar', 0.21, 0.035, [0, 0, -1.1], AZUL));
  hijo(piv, B.anillo('collar2', 0.21, 0.035, [0, 0, -0.02], AZUL));
  const ACEITE = B.mat('aceite_m', [0.9, 0.45, 0.03], 0, 0.2, [1, 0.45, 0.02], 0.5, 0, 0.8), N2 = B.mat('nitrogeno_m', [0.2, 0.85, 1], 0, 0.2, [0.2, 0.8, 1], 0.6, 0, 0.55);
  const aceite = hijo(piv, B.cil('aceite', 0.165, 1, [0, 0, 0], [0, 0, 0], ACEITE)), n2 = hijo(piv, B.cil('nitrogeno', 0.165, 1, [0, 0, 0], [0, 0, 0], N2));
  const orificio = hijo(piv, B.cil('orificio', 0.17, 0.04, [0, 0, -0.45], [0, 0, 0], M.acero_o));
  const desliza = hijo(piv, B.vacio('deslizante', [0, 0, 0]));   // vastago + eje + ruedas: sube dentro del cilindro al apretarse
  hijo(desliza, B.cil('vastago', 0.15, 1.1, [0, 0, -LARGO + 0.6], [0, 0, 0], CROMO));
  hijo(desliza, B.caja('cabeza_eje', -0.2, 0.2, -0.2, 0.2, -LARGO - 0.15, -LARGO + 0.12, M.acero_o));
  hijo(desliza, B.cil('eje_ruedas', 0.07, 1.5, [0, 0, -LARGO], [GX, 0, 0], M.blanco));
  const gotas = B.flujo('gota', [[0, 0, -0.2], [0, 0, -0.44], [0, 0, -0.7]], 6, B.mat('gota_m', [1, 0.6, 0.1], 0, 0.3, [1, 0.55, 0.05], 1.2), 0.035);
  gotas.bolas.forEach(b => hijo(piv, b));
  // ruedas dobles con neumatico, llanta y pila de discos de carbono con su carcasa dorada de pistones
  const GOMA = B.mat('neumatico_m', [0.05, 0.05, 0.055], 0, 0.85), LLANTA = B.mat('llanta_m', [0.78, 0.8, 0.84], 1, 0.25);
  const GOMA_T = doble(B.mat('neumatico_t', [0.08, 0.08, 0.09], 0, 0.8, null, 0, 0, 0.3)), LLANTA_T = doble(B.mat('llanta_t', [0.7, 0.75, 0.8], 0.8, 0.3, null, 0, 0, 0.25));
  const CARB = B.mat('carbono_m', [0.06, 0.06, 0.065], 0.3, 0.6, [1, 0.15, 0.01], 0.01), CARB2 = B.mat('carbono2_m', [0.3, 0.3, 0.32], 0.5, 0.5, [1, 0.3, 0.05], 0.01);
  const ruedas = [];
  for (const s of [-1, 1]) {
    const r = hijo(desliza, B.vacio(`rueda${s}`, [0, s * 0.48, -LARGO]));
    hijo(r, B.anillo(`neumatico${s}`, RR - 0.17, 0.17, [0, 0, 0], s < 0 ? GOMA_T : GOMA, [GX, 0, 0])).scale.set(1, 1, 1.25);   // la de la camara, translucida: se ven los frenos
    hijo(r, B.tubo(`llanta${s}`, RR - 0.3, 0.2, 0.36, [0, 0, 0], s < 0 ? LLANTA_T : LLANTA, [GX, 0, 0]));
    for (let k = 0; k < 6; k++) hijo(r, B.caja(`radio${s}${k}`, -0.03, 0.03, s * 0.19 - 0.01, s * 0.19 + 0.01, 0.1, RR - 0.32, M.acero_o)).rotation.set(0, k * Math.PI / 3, 0);
    ruedas.push(r);
    for (let k = 0; k < 5; k++) hijo(desliza, B.cil(`disco${s}${k}`, 0.5, 0.04, [0, s * (0.2 + k * 0.05), -LARGO], [GX, 0, 0], k % 2 ? CARB2 : CARB));
    hijo(desliza, B.caja(`pinza_freno${s}`, -0.2, 0.2, s * 0.17 - 0.03, s * 0.46 + 0.03, -LARGO + 0.38, -LARGO + 0.6, ORO));
  }
  B.n.frenos_carbono = B.n['disco-12'];   // la pieza de PIEZAS: el disco de en medio de la rueda de la camara
  const CALOR = B.mat('calor_freno', [0.15, 0.02, 0], 0, 0.5, [1, 0.12, 0], 1.3, 0, 0.4);
  const calores = [-1, 1].map(s => hijo(desliza, B.cil(`calor${s}`, 0.53, 0.26, [0, s * 0.3, -LARGO], [GX, 0, 0], CALOR)));
  // compas (dos brazos naranja en tijera) que impide que el vastago gire
  const compas = [hijo(piv, B.vacio('compas_arriba', [0, -0.24, -1.05])), hijo(desliza, B.vacio('compas_abajo', [0, -0.24, -LARGO + 0.1]))];
  const brazo = (p, nombre) => hijo(p, B.caja(nombre, -0.05, 0.05, -0.04, 0.04, -0.42, 0, NAR));
  brazo(compas[0], 'compas'); brazo(compas[1], 'compas2');
  // tirante lateral plegable (verde) del ala a la pata, con su bloqueo rojo; actuador hidraulico (morado)
  const VERDE = B.mat('tirante_m', [0.2, 0.85, 0.3], 0.5, 0.35), MORADO = B.mat('actuador_m', [0.6, 0.25, 0.9], 0.6, 0.3), ROJO = B.mat('bloqueo_m', [1, 0.1, 0.08], 0.5, 0.35);
  const barra = (nombre, r, m) => hijo(todo, B.cil(nombre, r, 1, [0, 0, 0], [0, 0, 0], m));
  const t1 = barra('tirante', 0.07, VERDE), t2 = barra('tirante2', 0.07, VERDE), bl1 = barra('bloqueo', 0.035, ROJO), bl2 = barra('bloqueo2', 0.035, ROJO);
  const act1 = barra('actuador', 0.1, MORADO), act2 = barra('vastago_act', 0.05, CROMO), rod = hijo(todo, B.esfera('rodilla', 0.1, [0, 0, 0], ROJO, 14));
  const alinear = (o, a, b) => { const d = b.clone().sub(a); o.position.copy(a).add(b).multiplyScalar(0.5); o.scale.set(1, 1, d.length()); o.quaternion.setFromUnitVectors(V(0, 0, 1), d.normalize()); };
  const ALA = V(PX + 0.3, PY + 1.0, PZ + 0.5), ESTR = V(PX + 0.6, PY + 1.6, PZ + 0.35);
  // compuertas: la de la pata (va con ella) y la del fuselaje, que se abre para dejarla pasar
  const GRIS = doble(B.mat('compuerta_m', [0.75, 0.78, 0.82], 0.4, 0.4, null, 0, 0, 0.75));
  const cpata = hijo(piv, B.caja('compuerta', -0.45, 0.45, -0.3, -0.27, -1.0, 0.05, GRIS));
  const pc = hijo(todo, B.vacio('piv_compuerta', [PX, PY + 2.6, ZS + 3.6 * 1.45 - 2.75]));
  const comp = hijo(pc, B.caja('compuerta_vientre', -0.8, 0.8, -1.6, 0, -0.03, 0.03, GRIS));
  // tuberias hidraulicas con el liquido que corre al mover la pata; humo de las ruedas al tocar suelo
  const LIQ = B.mat('hidraulico', [0.2, 1, 0.4], 0, 0.3, [0.2, 1, 0.4], 1.0);
  hijo(todo, B.curva('tubo_hidr', [[PX + 0.6, PY + 3.0, PZ + 0.6], [PX + 0.6, PY + 2.0, PZ + 0.5], [ESTR.x, ESTR.y, ESTR.z]], 0.03, M.negro));
  const liquido = B.flujo('liq', [[PX + 0.6, PY + 3.0, PZ + 0.6], [PX + 0.6, PY + 2.0, PZ + 0.5], [ESTR.x, ESTR.y, ESTR.z]], 6, LIQ, 0.045);
  liquido.bolas.forEach(b => hijo(todo, b));
  const HUMO = B.mat('humo', [0.75, 0.75, 0.78], 0, 0.9, null, 0, 0, 0.5);
  const humo = Array.from({length: 22}, (_, i) => B.esfera(`humo${i}`, 0.2, [0, 0, -80], HUMO.clone(), 10));
  const PIEDRA = B.mat('chispa_t', [1, 0.7, 0.2], 0, 0.3, [1, 0.6, 0.1], 1.4);
  const chispas = Array.from({length: 16}, (_, i) => B.esfera(`chispa${i}`, 0.025, [0, 0, -80], PIEDRA, 8));

  // estado continuo para todo el video: recogida (0 abajo, 1 arriba), altura del avion y giro de las ruedas
  const OBJ = {funciona: p => p < 0.12 ? 0 : p < 0.62 ? 1 : 0, sube: p => p < 0.1 ? 0 : 1, baja: p => p < 0.1 ? 1 : 0};
  let tabla = null;
  const leer = (k, p, guion) => {
    if (!tabla) { let s = 0; tabla = guion.map(({a, dur}) => { const n = Math.max(1, Math.round(dur * 30)), f = [];
      for (let i = 0; i <= n; i++) { f.push(s); const o = OBJ[a] ? OBJ[a](i / n) : 0; if (i < n) s += Math.max(-1 / 50, Math.min(1 / 50, o - s)); } return f; }); }
    const f = tabla[k], x = Math.max(0, Math.min(1, p)) * (f.length - 1), i = Math.floor(x), j = Math.min(i + 1, f.length - 1); return f[i] + (f[j] - f[i]) * (x - i);
  };
  const TOCA = 0.45;                                              // momento del toque en 'aterriza'
  const alto = (a, p) => a === 'aterriza' ? 1.6 * (1 - suave(p / TOCA)) : 0;
  const vel = (a, p) => a === 'aterriza' ? (p < TOCA ? 0 : 28) : a === 'frenos' ? 28 * (1 - suave(p / 0.85)) : a === 'amortiguador' ? 6 : 0;
  let giro = null;
  const separa = [[cil, [0, 0, -1.4]], [desliza, [0, 1.6, 0]], [compas[0], [0, 0, -0.9]], [compas[1], [0, 0, -0.9]], [comp, [0, -1.0, 0]], [orificio, [0, 0, -1.4]]];
  return {
    grupo: B.raiz, piezas: B.n, separa,
    animar(a, p, t, k, guion) {
      giro ??= integrar(guion, vel, 0.35);
      A.fundir(['general', 'lejos'].includes(a) ? (k ? suave(p / 0.25) : 1) : a === 'por_dentro' ? Math.max(0, 1 - p / 0.35) ** 1.5 : ['aterriza', 'sube', 'baja', 'funciona'].includes(a) ? 0.12 : 0);
      ruedas[0].visible = !['frenos', 'amortiguador', 'bloqueo', 'de_cerca'].includes(a);   // la rueda de la camara se quita para ver los frenos
      cpata.visible = ['general', 'lejos', 'sube', 'baja', 'funciona', 'aterriza'].includes(a);
      A.luces(t);
      const r = leer(k, p, guion), h = alto(a, p);
      todo.position.z = h;
      // apriete del amortiguador: con el peso 0,22; al tocar suelo baja hasta 0,42 y rebota; en el aire 0
      let c = r > 0.02 ? 0 : 0.22;
      if (a === 'aterriza') { const u = (p - TOCA) / (1 - TOCA); c = p < TOCA ? 0.22 * suave((p - TOCA + 0.08) / 0.08) : 0.22 + 0.2 * Math.exp(-u * 5) * Math.cos(u * 11); }
      if (a === 'amortiguador') c = 0.22 + 0.16 * Math.sin(p * Math.PI * 3) ** 2;
      piv.rotation.x = r * GX;
      desliza.position.z = c;
      const lleno = 0.55 - c * 0.9;                               // el aceite sube al cerrar el vastago y aprieta el nitrogeno
      aceite.scale.set(1, 1, 0.5 + c * 0.7); aceite.position.z = -0.85 + (0.5 + c * 0.7) / 2;
      n2.scale.set(1, 1, Math.max(0.05, lleno)); n2.position.z = -0.04 - Math.max(0.05, lleno) / 2;
      gotas.mover(t, 1.2, (a === 'aterriza' && p > TOCA) || a === 'amortiguador');
      // compas: los dos brazos se cierran al subir el vastago
      const dz = (-LARGO + 0.1 + c) - (-1.05), ang = Math.acos(Math.max(-1, Math.min(1, -dz / 0.84)));
      compas[0].rotation.set(0, ang, 0); compas[1].rotation.set(0, Math.PI - ang, 0);
      // tirante: el punto de la pata gira con ella; la rodilla sale de dos barras de largo fijo (se pliega sola)
      const pie = V(0, 0, -0.55).applyAxisAngle(V(1, 0, 0), piv.rotation.x).add(V(PX, PY, PZ));
      const l1 = 0.725, l2 = 0.725, D = pie.distanceTo(ALA), u = Math.min(1, D / (l1 + l2)), mid = ALA.clone().lerp(pie, 0.5);
      const fuera = V(-1, 0, 0.3).normalize(), knee = mid.add(fuera.multiplyScalar(Math.sqrt(Math.max(0, l1 * l1 - (D / 2) ** 2))));
      alinear(t1, ALA, knee); alinear(t2, knee, pie); rod.position.copy(knee);
      const lk = V(PX - 0.5, PY + 0.8, PZ + 0.4); alinear(bl1, lk, lk.clone().lerp(knee, 0.5 + 0.5 * (1 - u))); alinear(bl2, lk.clone().lerp(knee, 0.5 + 0.5 * (1 - u)), knee);
      const ap = V(0, 0, -0.25).applyAxisAngle(V(1, 0, 0), piv.rotation.x).add(V(PX, PY, PZ)), mitad = ESTR.clone().lerp(ap, 0.55);
      alinear(act1, ESTR, mitad); alinear(act2, mitad, ap);
      liquido.mover(t, 1.0, ['funciona', 'sube', 'baja'].includes(a) && r > 0.02 && r < 0.98);
      pc.rotation.x = -1.4 * suave(r * 8) * (1 - 0.8 * suave((r - 0.9) / 0.1));    // se abre para dejarla pasar y se vuelve a cerrar
      // ruedas, frenos y humo
      const g = giro(k, p); ruedas.forEach(w => w.rotation.set(0, g, 0));
      const rojo = a === 'frenos' ? suave(p / 0.6) : 0;
      [CARB, CARB2].forEach(m => { m.emissiveIntensity = 0.01 + 1.6 * rojo; });
      calores.forEach(o => { o.visible = rojo > 0.05; o.material.opacity = 0.45 * rojo * (0.85 + 0.15 * Math.sin(t * 9)); });
      const hu = a === 'aterriza' && p > TOCA ? 1 - (p - TOCA) / (1 - TOCA) : 0;
      humo.forEach((s, i) => {
        if (hu <= 0) { s.position.set(0, 0, -80); return; }
        const v = ((p - TOCA) * 3.5 + i / humo.length) % 1;
        s.position.set(PX + 0.4 + 3.2 * v, PY + (i % 2 ? 0.48 : -0.48) + 0.4 * Math.sin(i * 2.1) * v, ZS + 0.15 + 0.9 * v);
        s.scale.setScalar(0.5 + 3 * v); s.material.opacity = 0.55 * (1 - v) * Math.min(1, hu * 2);
      });
      chispas.forEach((s, i) => {
        if (rojo < 0.3) { s.position.set(0, 0, -80); return; }
        const v = (t * 1.8 + i / chispas.length) % 1, an = i * 2.4;
        s.position.set(PX + 0.5 * Math.cos(an) * (0.6 + v), PY + (i % 2 ? 0.3 : -0.3), ZR + c + 0.5 * Math.sin(an) * (0.6 + v) - 0.8 * v * v);
      });
    },
    plano(a, p, q) {
      if (a === 'general') return [lerp(V(13, -15, -0.8), V(12, -13.5, -0.9), q), V(PX - 2, PY, -0.4), 32];
      if (a === 'lejos') return [lerp(V(-14, -18, 2), V(-30, -36, 6), q), V(4, 5, 0.5), 32];
      if (a === 'por_dentro') return [lerp(V(PX - 4.2, PY - 6.5, 0.6), V(PX - 3.6, PY - 5.8, 0.4), q), V(PX, PY, -0.5), 36];
      if (a === 'funciona' || a === 'sube' || a === 'baja') return [lerp(V(PX - 3.2, PY - 5.2, -1.7), V(PX - 2.8, PY - 4.7, -1.75), q), V(PX, PY + 0.6, -0.2), 34];
      if (a === 'aterriza') return [lerp(V(PX + 4.5, PY - 5.5, -1.3), V(PX + 4.0, PY - 5.0, -1.35), q), V(PX, PY, -1.0), 36];
      if (a === 'amortiguador') return [lerp(V(PX - 1.8, PY - 2.6, -0.4), V(PX - 1.5, PY - 2.3, -0.45), q), V(PX, PY, -0.6), 42];
      if (a === 'frenos') return [lerp(V(PX - 2.0, PY - 3.4, -0.9), V(PX - 1.7, PY - 3.0, -0.95), q), V(PX, PY - 0.4, ZR), 42];
      if (a === 'bloqueo') return [lerp(V(PX - 1.8, PY - 3.2, 0.2), V(PX - 1.5, PY - 2.8, 0.1), q), V(PX, PY - 1.0, -0.1), 42];
      if (a === 'de_cerca') return [lerp(V(PX - 1.2, PY - 1.8, -0.9), V(PX - 1.0, PY - 1.6, -0.95), q), V(PX, PY - 0.2, -0.9), 45];
      if (a === 'despiece') return [lerp(V(PX - 2.6, PY - 4.6, 0.2), V(PX - 3.0, PY - 5.2, 0.3), q), V(PX, PY, -0.6), 34];
      return null;
    },
  };
}
