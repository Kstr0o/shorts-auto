// Las piezas de motor/blender/comun.py y mecanismos/_maqueta.py en three.js, en COORDENADAS DE BLENDER (Z arriba, delante -Y),
// para portar las maquetas casi linea a linea. Todo cuelga de `raiz`, girada -90 grados en X: asi sale con Y arriba en three.js.
//   const B = kit(K); B.caja('torre', x0, x1, y0, y1, z0, z1, m) ... ; return {grupo: B.raiz, piezas: B.n, ...}
// Diferencias con Blender: caja_hueca y tubo no restan (en rayos X la carcasa es un fantasma), y no hay restar().
import * as THREE from 'three';

const lin = c => new THREE.Color().setRGB(c[0], c[1], c[2], THREE.LinearSRGBColorSpace);

export class Flujo {    // bolitas que corren por un camino de puntos; mover(t, vel, visible) en cada fotograma
  constructor(B, nombre, pts, n, m, r = 0.05, cerrado = false) {
    this.pts = pts.map(p => new THREE.Vector3(...p)); if (cerrado) this.pts.push(this.pts[0].clone());
    this.largos = this.pts.slice(1).map((p, i) => p.distanceTo(this.pts[i])); this.total = this.largos.reduce((a, b) => a + b, 0);
    this.bolas = Array.from({length: n}, (_, i) => B.esfera(`${nombre}${i}`, r, [0, 0, -80], m, 12)); this.n = n;
  }
  punto(u) {
    let d = ((u % 1) + 1) % 1 * this.total;
    for (let i = 0; i < this.largos.length; i++) { if (d <= this.largos[i]) return this.pts[i].clone().lerp(this.pts[i + 1], this.largos[i] ? d / this.largos[i] : 0); d -= this.largos[i]; }
    return this.pts.at(-1).clone();
  }
  mover(t, vel = 0.25, visible = true) { this.bolas.forEach((b, i) => b.position.copy(visible ? this.punto(t * vel + i / this.n) : new THREE.Vector3(0, 0, -80))); }
}

export function kit(K) {
  const raiz = new THREE.Group(); raiz.rotation.x = -Math.PI / 2;
  const n = {};
  const poner = (nombre, geo, m, loc = [0, 0, 0], rot = [0, 0, 0]) => {
    const o = new THREE.Mesh(geo, m || B.M.plastico); o.name = nombre; o.position.set(...loc); o.rotation.set(...rot);
    o.castShadow = o.receiveShadow = true; o.userData.parte = nombre; raiz.add(o); n[nombre] = o; return o;
  };
  const B = {
    raiz, n, K,
    mat(nombre, color, metal = 0, rug = 0.4, emis = null, fuerza = 0, vidrio = 0, alfa = 1) {
      const m = new THREE.MeshStandardMaterial({color: lin(color), metalness: metal, roughness: rug});
      if (emis && fuerza) { m.emissive = lin(emis); m.emissiveIntensity = Math.min(fuerza, 2.5); }
      if (vidrio || alfa < 1) { m.transparent = true; m.opacity = vidrio ? 0.3 : alfa; m.depthWrite = false; }
      m.name = nombre; return m;
    },
    ruido(nombre, c1, c2, escala, metal = 0, rug = 0.5, emis = null, fuerza = 0) { return B.mat(nombre, c1.map((v, i) => (v + c2[i]) / 2), metal, rug, emis, fuerza); },
    caja: (nombre, x0, x1, y0, y1, z0, z1, m) => poner(nombre, new THREE.BoxGeometry(x1 - x0, y1 - y0, z1 - z0), m, [(x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2]),
    caja_hueca: (nombre, x0, x1, y0, y1, z0, z1, g, m) => B.caja(nombre, x0, x1, y0, y1, z0, z1, m),
    cil: (nombre, r, prof, loc, rot = [0, 0, 0], m, v = 48) => poner(nombre, new THREE.CylinderGeometry(r, r, prof, v).rotateX(Math.PI / 2), m, loc, rot),
    cono: (nombre, r1, r2, prof, loc = [0, 0, 0], rot = [0, 0, 0], m, v = 48) => poner(nombre, new THREE.CylinderGeometry(r2, r1, prof, v).rotateX(Math.PI / 2), m, loc, rot),
    esfera: (nombre, r, loc, m, seg = 32) => poner(nombre, new THREE.SphereGeometry(r, seg, Math.max(8, seg / 2)), m, loc),
    tubo(nombre, r, ri, alto, loc = [0, 0, 0], m, rot = [0, 0, 0]) {
      const s = new THREE.Shape(); s.absarc(0, 0, r, 0, Math.PI * 2, false); const h = new THREE.Path(); h.absarc(0, 0, ri, 0, Math.PI * 2, true); s.holes.push(h);
      return poner(nombre, new THREE.ExtrudeGeometry(s, {depth: alto, bevelEnabled: false, curveSegments: 48}).translate(0, 0, -alto / 2), m, loc, rot);
    },
    anillo: (nombre, r, grosor, loc = [0, 0, 0], m, rot = [0, 0, 0]) => poner(nombre, new THREE.TorusGeometry(r, grosor, 12, 64), m, loc, rot),
    vacio(nombre, loc = [0, 0, 0]) { const g = new THREE.Group(); g.name = nombre; g.position.set(...loc); raiz.add(g); n[nombre] = g; return g; },
    curva(nombre, pts, grosor, m, liso = true) {
      const v = pts.map(p => new THREE.Vector3(...p));
      const c = liso ? new THREE.CatmullRomCurve3(v) : (() => { const cp = new THREE.CurvePath(); for (let i = 1; i < v.length; i++) cp.add(new THREE.LineCurve3(v[i - 1], v[i])); return cp; })();
      return poner(nombre, new THREE.TubeGeometry(c, Math.max(16, pts.length * 24), grosor, 10, false), m);
    },
    malla: (nombre, geo, m) => poner(nombre, geo, m),   // geometria hecha a mano en la maqueta
    extruir(nombre, poly, grosor, m, y0 = null) {      // poligono en el plano XZ extruido en Y
      const s = new THREE.Shape(poly.map(([x, z]) => new THREE.Vector2(x, z)));
      const g = new THREE.ExtrudeGeometry(s, {depth: grosor, bevelEnabled: false}).rotateX(Math.PI / 2).translate(0, (y0 ?? -grosor / 2) + grosor, 0);
      return poner(nombre, g, m);
    },
    muelle(nombre, r, alto, vueltas, grosor, m) {
      const pts = []; const k = Math.round(vueltas * 24);
      for (let i = 0; i <= k; i++) { const a = i / 24 * 2 * Math.PI; pts.push([r * Math.cos(a), r * Math.sin(a), alto * i / k]); }
      return B.curva(nombre, pts, grosor, m);
    },
    rueda_dentada(nombre, r, dientes, ancho, m, eje = 'Z', alto = null) {
      const h = alto || r * 0.16, s = new THREE.Shape(), pasos = dientes * 4;
      for (let i = 0; i <= pasos; i++) { const a = i / pasos * 2 * Math.PI, rr = (i % 4 < 2) ? r + h * 0.25 : r - h * 0.5; i ? s.lineTo(rr * Math.cos(a), rr * Math.sin(a)) : s.moveTo(rr * Math.cos(a), rr * Math.sin(a)); }
      const g = new THREE.ExtrudeGeometry(s, {depth: ancho, bevelEnabled: false}).translate(0, 0, -ancho / 2);
      if (eje === 'Y') g.rotateX(Math.PI / 2); else if (eje === 'X') g.rotateY(Math.PI / 2);
      return poner(nombre, g, m);
    },
    helice(nombre, palas, r_in, r_out, cuerda, grosor = 0.03, paso = 0.6, m, eje = 'X', afilar = 1, fase = 0) {
      const geos = [];
      for (let k = 0; k < palas; k++) {
        const g = new THREE.BufferGeometry(), c1 = cuerda, c2 = cuerda * afilar, t = grosor / 2;
        const v = [[-c1 / 2, -t, r_in], [c1 / 2, -t, r_in], [-c1 / 2, t, r_in], [c1 / 2, t, r_in], [-c2 / 2, -t, r_out], [c2 / 2, -t, r_out], [-c2 / 2, t, r_out], [c2 / 2, t, r_out]];
        const caras = [[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]];
        const pos = []; for (const [a, b, c, d] of caras) pos.push(...v[a], ...v[b], ...v[c], ...v[a], ...v[c], ...v[d]);
        g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.computeVertexNormals();
        // en Blender: pala a lo largo de Z, girada `paso` en Z y repartida alrededor del eje X
        g.applyMatrix4(new THREE.Matrix4().makeRotationZ(paso)); g.applyMatrix4(new THREE.Matrix4().makeRotationX(fase + 2 * Math.PI * k / palas));
        if (eje === 'Y') g.applyMatrix4(new THREE.Matrix4().makeRotationZ(Math.PI / 2)); else if (eje === 'Z') g.applyMatrix4(new THREE.Matrix4().makeRotationY(-Math.PI / 2));
        geos.push(g);
      }
      const pos = geos.flatMap(g => [...g.attributes.position.array]), g = new THREE.BufferGeometry();
      g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.computeVertexNormals();
      const o = poner(nombre, g, m); o.material = o.material.clone(); o.material.side = THREE.DoubleSide; return o;
    },
    flujo: (...a) => new Flujo(B, ...a),
    carcasa: (o, tipo = 'escudo') => { K.carcasa(o, tipo); return o; },
    hijo: (padre, o) => { padre.add(o); return o; },
  };
  B.M = {
    acero: B.mat('acero', [0.75, 0.77, 0.8], 1, 0.25), acero_o: B.mat('acero_o', [0.3, 0.32, 0.36], 1, 0.4),
    aluminio: B.mat('aluminio', [0.85, 0.86, 0.88], 1, 0.35), laton: B.mat('laton', [0.83, 0.58, 0.22], 1, 0.25),
    cobre: B.mat('cobre', [0.85, 0.42, 0.25], 1, 0.3), goma: B.mat('goma', [0.03, 0.03, 0.035], 0, 0.8),
    rojo: B.mat('rojo', [0.75, 0.06, 0.04], 0.2, 0.35), azul: B.mat('azul', [0.04, 0.2, 0.62], 0.2, 0.35),
    amarillo: B.mat('amarillo', [0.95, 0.62, 0.04], 0.1, 0.4), verde: B.mat('verde', [0.1, 0.5, 0.18], 0.1, 0.4),
    blanco: B.mat('blanco', [0.85, 0.85, 0.83], 0, 0.35), negro: B.mat('negro', [0.02, 0.02, 0.025], 0.2, 0.45),
    plastico: B.mat('plastico', [0.55, 0.57, 0.6], 0, 0.45), vidrio: B.mat('vidrio', [0.9, 0.95, 1], 0, 0.03, null, 0, 1),
    agua: B.mat('agua', [0.15, 0.45, 0.85], 0, 0.1, [0.1, 0.4, 0.9], 0.4, 0, 0.75),
    fuego: B.mat('fuego', [1, 0.4, 0.05], 0, 0.5, [1, 0.42, 0.06], 2),
    corte: B.mat('corte', [0.9, 0.32, 0.08], 0, 0.6),
    aire: B.mat('aire', [0.05, 0.25, 0.9], 0, 0.4, [0.1, 0.4, 1], 1.5),
    gas: B.mat('gas_cal', [1, 0.4, 0.05], 0, 0.4, [1, 0.38, 0.05], 2),
  };
  return B;
}
