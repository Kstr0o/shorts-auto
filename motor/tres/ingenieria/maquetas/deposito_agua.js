// Deposito elevado (torre de agua): port de motor/blender/mecanismos/deposito_agua.py (mismas acciones, piezas y camaras).
import { kit } from '../bl.js';
import { V, lerp, suave } from '../base.js';

const XD = -2.5, ZT0 = 5.2, ZT1 = 6.8, RT = 1.3, XC = 3.0;
export const ACCIONES = ['general', 'por_dentro', 'funciona', 'bombea', 'baja', 'presion', 'deposito', 'despiece', 'de_cerca', 'gira', 'lejos'];
export const PIEZAS = ['deposito_d', 'agua_d', 'columna_d', 'bomba_d', 'tuberia_d', 'casa_d', 'grifo_d', 'manometro_d'];
export const CENTRO = [0, 0, 2.6], TAM = 4.2, CERCA = 0.8, CERRADAS = ['general', 'lejos'], SUELO_CAMARA = 0.4;
export const ESCENARIO = 'ciudad', CAJA = {x0: -8, x1: 8, z0: -5, z1: 5, suelo: 0, calle: 7.2, fila: -5.2};

export function construir(K) {
  const B = kit(K), M = B.M, hijo = B.hijo;
  const HOR = B.ruido('hormigon_d', [0.6, 0.6, 0.57], [0.74, 0.73, 0.7]), TIE = B.ruido('tierra_d', [0.36, 0.26, 0.17], [0.5, 0.38, 0.25]);
  B.carcasa(B.caja('cesped_d', -8, 8, -5, 5, -0.05, 0, B.mat('cesped_d', [0.03, 0.07, 0.025], 0, 0.9)), 'cesped');
  B.carcasa(B.caja('subsuelo_d', -8, 8, -5, 5, -1.2, -0.05, TIE), 'terreno');
  const dep = B.carcasa(B.tubo('deposito_d', RT, RT - 0.08, ZT1 - ZT0, [XD, 0, (ZT0 + ZT1) / 2], M.blanco), 'escudo');
  B.cil('techo_d', RT + 0.1, 0.15, [XD, 0, ZT1 + 0.05], [0, 0, 0], M.azul);
  const aguaP = B.vacio('agua_piv', [XD, 0, ZT0 + 0.08]); hijo(aguaP, B.cil('agua_d', RT - 0.1, 1.0, [0, 0, 0.5], [0, 0, 0], M.agua));
  B.n.agua_d.userData.parte = 'agua_d';
  const col = B.carcasa(B.tubo('columna_d', 0.45, 0.38, ZT0, [XD, 0, ZT0 / 2], HOR), 'hormigon');
  B.cil('tubo_sube_d', 0.1, ZT0, [XD + 0.15, 0, ZT0 / 2], [0, 0, 0], M.acero_o);
  B.cil('tubo_baja_d', 0.1, ZT0 + 1.0, [XD - 0.15, 0, ZT0 / 2 - 0.5], [0, 0, 0], M.acero_o);
  const bomba = B.cil('bomba_d', 0.3, 0.5, [XD + 1.0, 0, 0.25], [0, 0, 0], M.rojo);
  B.curva('tuberia_d', [[XD - 0.15, 0, -0.5], [XC - 0.6, 0, -0.5], [XC - 0.6, 0, 0.9], [XC + 0.2, 0, 0.9]], 0.1, M.acero_o, false);
  const casa = B.carcasa(B.caja_hueca('casa_d', XC - 1.2, XC + 1.2, -1.0, 1.0, 0, 2.0, 0.1, B.mat('fachada_d', [0.9, 0.82, 0.68], 0, 0.8)), 'escudo');
  const tej = B.extruir('tejado_d', [[XC - 1.4, 2.0], [XC + 1.4, 2.0], [XC, 3.0]], 2.2, M.rojo);
  B.caja('grifo_d', XC + 0.15, XC + 0.45, -0.06, 0.06, 0.85, 0.95, M.acero);
  B.caja('fregadero_d', XC - 0.1, XC + 0.9, -0.4, 0.4, 0.5, 0.6, M.acero);
  B.cil('manometro_d', 0.18, 0.06, [XC - 0.6, -0.12, 1.25], [Math.PI / 2, 0, 0], M.blanco);
  const aguja = B.vacio('aguja_piv', [XC - 0.6, -0.16, 1.25]); hijo(aguja, B.caja('aguja_d', -0.01, 0.01, -0.005, 0.005, 0, 0.14, M.rojo));
  // mas detalle: barandilla y escalera del deposito, caseta de la bomba, mas casas del pueblo con su ramal de tuberia
  B.anillo('barandilla_d', RT + 0.25, 0.025, [XD, 0, ZT0 + 0.45], M.acero); B.anillo('pasarela_d', RT + 0.12, 0.12, [XD, 0, ZT0 - 0.02], M.acero_o);
  for (let k = 0; k < 16; k++) { const a = k / 16 * 2 * Math.PI; B.cil(`balaustre_d${k}`, 0.015, 0.45, [XD + (RT + 0.25) * Math.cos(a), (RT + 0.25) * Math.sin(a), ZT0 + 0.22], [0, 0, 0], M.acero); }
  for (const dy of [-0.18, 0.18]) B.caja(`escalera_l${dy}`, XD + 0.46, XD + 0.5, dy - 0.02, dy + 0.02, 0, ZT0, M.acero);
  for (let z = 0.3; z < ZT0; z += 0.3) B.caja(`peldano_d${z.toFixed(1)}`, XD + 0.46, XD + 0.5, -0.18, 0.18, z, z + 0.03, M.acero);
  B.carcasa(B.caja_hueca('caseta_bomba_d', XD + 0.55, XD + 1.5, -0.55, 0.55, 0, 0.8, 0.05, B.mat('caseta_d', [0.7, 0.68, 0.62], 0, 0.8)), 'hormigon');
  B.cil('valvula_d', 0.12, 0.25, [XC - 0.6, 0, 0.3], [Math.PI / 2, 0, 0], M.rojo);
  const FACH = [[0.95, 0.85, 0.7], [0.75, 0.82, 0.9], [0.9, 0.78, 0.78]];
  [XC + 2.9, XC + 5.6, XC - 3.2].forEach((x, i) => {
    const y = i === 2 ? 2.6 : 0;
    B.carcasa(B.caja_hueca(`casa_v${i}`, x - 1.0, x + 1.0, y - 0.9, y + 0.9, 0, 1.7, 0.1, B.mat(`fachada_v${i}`, FACH[i], 0, 0.8)), 'escudo');
    B.extruir(`tejado_v${i}`, [[x - 1.2, 1.7], [x + 1.2, 1.7], [x, 2.6]], 2.0, M.rojo, y - 1.0);
    B.caja(`ventana_v${i}`, x - 0.35, x + 0.35, y - 0.92, y - 0.9, 0.8, 1.3, B.mat('ventana_luz', [1, 0.85, 0.55], 0, 0.4, [1, 0.8, 0.45], 1.2));
    B.curva(`ramal_v${i}`, [[XC - 0.6, 0, -0.5], [x, y * 0.6, -0.5], [x, y, 0.6]], 0.06, M.acero_o, false);
    B.caja(`grifo_v${i}`, x - 0.15, x + 0.15, y - 0.05, y + 0.05, 0.6, 0.68, M.acero);
  });
  const sube = B.flujo('sube_d', [[XD + 1.0, 0, 0.3], [XD + 0.15, 0, 0.3], [XD + 0.15, 0, ZT0 + 0.3]], 14, M.aire, 0.08);
  const baja = B.flujo('baja_d', [[XD - 0.15, 0, ZT0 + 0.1], [XD - 0.15, 0, -0.5], [XC - 0.6, 0, -0.5], [XC - 0.6, 0, 0.9], [XC + 0.4, 0, 0.9], [XC + 0.4, 0, 0.6]], 26, M.aire, 0.08);
  const chorro = B.flujo('chorro_d', [[XC + 0.4, 0, 0.85], [XC + 0.4, 0, 0.6]], 6, M.agua, 0.05);
  const luna = B.esfera('luna_d', 0.5, [0, 0, -60], B.mat('luna_d', [0.9, 0.9, 1], 0, 0.5, [0.8, 0.85, 1], 2.5));
  const sol = B.esfera('sol_d', 0.6, [0, 0, -60], B.mat('sol_d', [1, 0.7, 0.2], 0, 0.5, [1, 0.6, 0.15], 2.5));
  const fase = (a, p) => {
    if (a === 'funciona') return [p < 0.5, p >= 0.5, p < 0.5 ? 0.3 + 0.65 * suave(p * 2) : 0.95 - 0.35 * suave((p - 0.5) * 2)];
    if (a === 'bombea') return [true, false, 0.3 + 0.65 * suave(p)];
    if (['baja', 'presion', 'de_cerca'].includes(a)) return [false, true, 0.9 - 0.15 * p];
    return [false, false, 0.85];
  };
  return {
    grupo: B.raiz, piezas: B.n,
    separa: [[dep, [0, 0, 1.4]], [col, [-1.2, 0, 0]], [bomba, [0.6, -1.0, 0]], [casa, [1.2, 0, 0]], [tej, [1.2, 0, 1.0]]],
    animar(a, p, t) {
      const [llena, gasta, nivel] = fase(a, p);
      aguaP.scale.set(1, 1, Math.max(0.01, (ZT1 - ZT0 - 0.16) * nivel));
      sube.mover(t, 0.3, llena); baja.mover(t, 0.25, gasta); chorro.mover(t, 1.2, gasta);
      bomba.rotation.set(0, 0, llena ? t * 6 : 0);
      aguja.rotation.set(0, gasta || a === 'por_dentro' ? 0.8 - 1.6 * nivel : 0.8, 0);
      luna.position.set(...(llena ? [-6, 4, 7.5] : [0, 0, -60])); sol.position.set(...(gasta ? [5, 4, 7.5] : [0, 0, -60]));
    },
    plano(a, p, q) {
      if (a === 'presion' || a === 'de_cerca') return [lerp(V(XC + 0.6, -3.6, 1.6), V(XC + 0.4, -3.0, 1.4), q), V(XC, 0, 1.0), 45];
      if (a === 'deposito') return [lerp(V(XD + 3.0, -5.0, ZT1 + 1.6), V(XD + 2.4, -4.2, ZT1 + 1.2), q), V(XD, 0, ZT0 + 0.6), 45];
      if (a === 'bombea') return [lerp(V(XD + 4.0, -7.5, 3.0), V(XD + 3.4, -6.6, 3.6), q), V(XD, 0, 3.0), 45];
      return null;
    },
  };
}
