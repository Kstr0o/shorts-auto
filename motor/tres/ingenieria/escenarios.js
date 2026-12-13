// Escenarios del estilo rayos X: dan contexto a la maqueta (donde esta y que tiene alrededor).
// Encima del bloque, el mundo de verdad (ciudad de noche, solida); debajo, lo que hay bajo tierra visto en rayos X.
//   ciudad(escena, K, caja) -> {animar(t)}   caja: {x0, x1, z0, z1, suelo} del bloque de la maqueta
import * as THREE from 'three';

function rnd(seed) { let s = seed; return () => (s = (s * 16807) % 2147483647) / 2147483647; }
function texVentanas(seed) {
  const c = document.createElement('canvas'); c.width = 64; c.height = 128; const g = c.getContext('2d'), r = rnd(seed);
  g.fillStyle = '#000'; g.fillRect(0, 0, 64, 128);
  for (let y = 4; y < 128; y += 10) for (let x = 3; x < 64; x += 8) {
    const v = r(); if (v < 0.42) { g.fillStyle = v < 0.08 ? '#ffd9a0' : v < 0.3 ? '#ffb45a' : '#7a5a3a'; g.fillRect(x, y, 5, 6); }
  }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.NearestFilter; return t;
}

export function ciudad(escena, K, caja) {
  const {x0, x1, z0, z1, suelo} = caja, g = new THREE.Group(); escena.add(g);
  const r = rnd(11);
  const asfalto = new THREE.MeshStandardMaterial({color: '#1a1a1c', roughness: 0.85});
  const acera = new THREE.MeshStandardMaterial({color: '#3a3836', roughness: 0.9});
  const marca = new THREE.MeshBasicMaterial({color: '#cfc6b0'});
  const fachada = (seed, w, h) => { const t = texVentanas(seed); t.repeat.set(Math.max(1, Math.round(w / 1.2)), Math.max(1, Math.round(h / 2.4)));
    return new THREE.MeshStandardMaterial({color: '#121216', roughness: 0.8, metalness: 0.1, envMapIntensity: 0.25, emissive: '#ffffff', emissiveMap: t, emissiveIntensity: 1.3}); };
  const techo = new THREE.MeshStandardMaterial({color: '#1c1c20', roughness: 0.8, envMapIntensity: 0.3});
  const add = (geo, m, x, y, z, p = g) => { const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; p.add(o); return o; };

  // calle encima del tunel (los tuneles suelen ir bajo las calles), aceras y suelo de la ciudad alrededor del bloque
  const L = 80, ZC = 0.6;
  add(new THREE.BoxGeometry(L, 0.06, 3.0), asfalto, (x0 + x1) / 2, suelo + 0.03, ZC);
  add(new THREE.BoxGeometry(L, 0.12, 1.2), acera, (x0 + x1) / 2, suelo + 0.06, ZC - 2.1);
  add(new THREE.BoxGeometry(L, 0.12, 1.2), acera, (x0 + x1) / 2, suelo + 0.06, ZC + 2.1);
  for (let x = -40; x < 40; x += 2.2) add(new THREE.BoxGeometry(1.1, 0.02, 0.1), marca, x, suelo + 0.07, ZC);
  const plaza = new THREE.MeshStandardMaterial({color: '#141416', roughness: 0.95});
  add(new THREE.BoxGeometry(L, 0.04, 40), plaza, 0, suelo - 0.03, -20 + z0 - 0.0);    // detras
  // fuera del bloque el suelo se ve como una rejilla de escaner que se apaga a lo lejos
  const rej = new THREE.GridHelper(120, 120, '#5a4a30', '#2a241c'); rej.position.y = suelo - 0.01; rej.material.transparent = true; rej.material.opacity = 0.35; g.add(rej);

  // edificios detras de la calle (los de delante taparian el tunel): cerca, sobre el bloque; lejos, la silueta de la ciudad
  const cimientos = [];
  for (let x = x0 - 18; x < x1 + 18;) {
    const w = 1.4 + r() * 1.8, h = 2.5 + r() * 7, d = 1.6 + r() * 1.4, z = ZC - 2.8 - d / 2 - r() * 0.3;
    const e = add(new THREE.BoxGeometry(w, h, d), [fachada(x * 7 + 3, d, h), fachada(x * 7 + 3, d, h), techo, techo, fachada(x * 11 + 5, w, h), fachada(x * 11 + 5, w, h)], x + w / 2, suelo + h / 2, z);
    if (x + w / 2 > x0 && x + w / 2 < x1) cimientos.push([x + w / 2, z, w, d]);
    x += w + 0.25 + r() * 0.4;
    void e;
  }
  for (let i = 0; i < 90; i++) {       // silueta lejana
    const w = 3 + r() * 6, h = 6 + r() * 26, x = -90 + i * 2.2 + r(), z = -30 - r() * 40;
    add(new THREE.BoxGeometry(w, h, w), fachada(i * 13 + 1, w, h), x, suelo + h / 2, z);
  }

  // farolas y arboles en la acera de delante (bajos: no tapan)
  const poste = new THREE.MeshStandardMaterial({color: '#555', metalness: 0.7, roughness: 0.4});
  const bombilla = new THREE.MeshBasicMaterial({color: '#ffcf8a'});
  const copa = new THREE.MeshStandardMaterial({color: '#1f3320', roughness: 0.9});
  for (let x = x0 - 12; x < x1 + 12; x += 4.5) {
    add(new THREE.CylinderGeometry(0.04, 0.05, 1.8, 8), poste, x, suelo + 0.9, ZC + 2.4);
    add(new THREE.SphereGeometry(0.09, 10, 8), bombilla, x, suelo + 1.8, ZC + 2.2);
    const l = new THREE.PointLight('#ffb862', 2.5, 4, 1.6); l.position.set(x, suelo + 1.7, ZC + 2.0); g.add(l);
    add(new THREE.CylinderGeometry(0.05, 0.06, 0.8, 6), poste, x + 2.2, suelo + 0.4, ZC + 2.5);
    add(new THREE.IcosahedronGeometry(0.45, 0), copa, x + 2.2, suelo + 1.05, ZC + 2.5);
  }

  // coches que pasan por encima del tunel con sus faros
  const coches = [], CC = ['#8a1c14', '#d8d4cc', '#2c2c30', '#b07a1a', '#3a4a3a'];
  for (let i = 0; i < 7; i++) {
    const c = new THREE.Group(), sentido = i % 2 ? 1 : -1; g.add(c);
    const cm = new THREE.MeshStandardMaterial({color: CC[i % CC.length], metalness: 0.5, roughness: 0.35});
    add(new THREE.BoxGeometry(0.9, 0.22, 0.42), cm, 0, 0.17, 0, c); add(new THREE.BoxGeometry(0.5, 0.18, 0.38), cm, -0.05, 0.36, 0, c);
    const faro = new THREE.MeshBasicMaterial({color: '#fff2d0'}), piloto = new THREE.MeshBasicMaterial({color: '#ff2a14'});
    add(new THREE.BoxGeometry(0.03, 0.05, 0.08), faro, 0.46, 0.2, 0.13, c); add(new THREE.BoxGeometry(0.03, 0.05, 0.08), faro, 0.46, 0.2, -0.13, c);
    add(new THREE.BoxGeometry(0.03, 0.05, 0.08), piloto, -0.46, 0.2, 0.13, c); add(new THREE.BoxGeometry(0.03, 0.05, 0.08), piloto, -0.46, 0.2, -0.13, c);
    c.rotation.y = sentido > 0 ? 0 : Math.PI; c.position.set(0, suelo + 0.06, ZC + (sentido > 0 ? 0.7 : -0.7));
    coches.push({c, sentido, fase: r() * 40, vel: 2.2 + r() * 1.2});
  }

  // bajo tierra en rayos X: capas del terreno, cimientos de los edificios, tuberias y una linea de metro que cruza por encima
  const gm = (c, k) => K.fantasmaMat(c, k), sub = new THREE.Group(); g.add(sub);
  const capas = [[suelo - 0.9, '#c8a070'], [suelo - 2.4, '#b08a60'], [suelo - 4.4, '#8a7a6a']];
  for (const [y, c] of capas) {
    const pts = [[x0, z0], [x1, z0], [x1, z1], [x0, z1], [x0, z0]].map(([x, z]) => new THREE.Vector3(x, y, z));
    const ln = new THREE.Line(new THREE.BufferGeometry().setFromPoints(pts), new THREE.LineDashedMaterial({color: c, dashSize: 0.25, gapSize: 0.18, transparent: true}));
    ln.computeLineDistances(); sub.add(ln);
  }
  for (const [x, z, w, d] of cimientos) {       // pilotes bajo cada edificio
    for (const dx of [-w / 3, w / 3]) {
      const p = new THREE.Mesh(new THREE.CylinderGeometry(0.1, 0.1, 2.6, 12), gm('#e6d2b0', 1.1)); p.position.set(x + dx, suelo - 1.3, Math.max(z, z0 + 0.3)); sub.add(p);
    }
  }
  const tubo = (r_, largo, c, x, y, z, eje) => { const t = new THREE.Mesh(new THREE.CylinderGeometry(r_, r_, largo, 20, 1, true), gm(c, r_ > 0.5 ? 0.6 : 1.2)); t.position.set(x, y, z); if (eje === 'x') t.rotation.z = Math.PI / 2; else t.rotation.x = Math.PI / 2; sub.add(t); return t; };
  tubo(0.18, x1 - x0, '#7fd6c0', (x0 + x1) / 2, suelo - 0.55, ZC - 0.9, 'x');        // agua
  tubo(0.32, z1 - z0, '#d0b080', -5.5, suelo - 0.8, (z0 + z1) / 2, 'z');               // alcantarilla
  tubo(0.08, x1 - x0, '#ffd27a', (x0 + x1) / 2, suelo - 0.35, ZC + 1.2, 'x');         // cables
  const metro = tubo(0.6, z1 - z0, '#f0ece4', -6.8, -2.55, (z0 + z1) / 2, 'z');      // metro antiguo: la tuneladora pasa justo encima

  const materiales = []; sub.traverse(o => { if (o.material?.uniforms) materiales.push(o.material); if (o.isLine) materiales.push(o.material); });
  return {
    abrir(q) { materiales.forEach(m => { if (m.uniforms) m.uniforms.op.value = q; else m.opacity = 0.75 * q; }); sub.visible = q > 0.001; },
    animar(t) {
      for (const k of coches) { const x = ((k.fase + t * k.vel) % 50) - 25; k.c.position.x = (x0 + x1) / 2 + k.sentido * x; }
    },
    metro,
  };
}
