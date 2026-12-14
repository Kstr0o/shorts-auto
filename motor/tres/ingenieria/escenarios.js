// Escenarios del estilo rayos X: dan contexto a la maqueta (donde esta y que tiene alrededor).
// Encima del bloque, el mundo de verdad (ciudad de noche, solida); debajo, lo que hay bajo tierra visto en rayos X.
//   ciudad(escena, K, caja) -> {animar(t)}   caja: {x0, x1, z0, z1, suelo} del bloque de la maqueta
import * as THREE from 'three';

function rnd(seed) { let s = seed; return () => (s = (s * 16807) % 2147483647) / 2147483647; }
export function texVentanas(seed) {
  const c = document.createElement('canvas'); c.width = 64; c.height = 128; const g = c.getContext('2d'), r = rnd(seed);
  g.fillStyle = '#000'; g.fillRect(0, 0, 64, 128);
  for (let y = 4; y < 128; y += 10) for (let x = 3; x < 64; x += 8) {
    const v = r(); if (v < 0.42) { g.fillStyle = v < 0.08 ? '#ffd9a0' : v < 0.3 ? '#ffb45a' : '#7a5a3a'; g.fillRect(x, y, 5, 6); }
  }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.NearestFilter; return t;
}

export function ciudad(escena, K, caja) {
  const {x0, x1, z0, z1, suelo} = caja, g = new THREE.Group(); escena.add(g);
  const ZC = caja.calle ?? 0.6, FILA = caja.fila ?? ZC - 2.8;   // z de la calle y de la primera fila de edificios (detras)
  const r = rnd(11);
  const asfalto = new THREE.MeshStandardMaterial({color: '#1a1a1c', roughness: 0.85});
  const acera = new THREE.MeshStandardMaterial({color: '#3a3836', roughness: 0.9});
  const marca = new THREE.MeshBasicMaterial({color: '#cfc6b0'});
  const fachada = (seed, w, h) => { const t = texVentanas(seed); t.repeat.set(Math.max(1, Math.round(w / 1.2)), Math.max(1, Math.round(h / 2.4)));
    return new THREE.MeshStandardMaterial({color: '#121216', roughness: 0.8, metalness: 0.1, envMapIntensity: 0.25, emissive: '#ffffff', emissiveMap: t, emissiveIntensity: 1.3}); };
  const techo = new THREE.MeshStandardMaterial({color: '#1c1c20', roughness: 0.8, envMapIntensity: 0.3});
  const add = (geo, m, x, y, z, p = g) => { const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; p.add(o); return o; };

  // calle encima del tunel (los tuneles suelen ir bajo las calles), aceras y suelo de la ciudad alrededor del bloque
  const L = 80;
  add(new THREE.BoxGeometry(L, 0.06, 3.0), asfalto, (x0 + x1) / 2, suelo + 0.03, ZC);
  add(new THREE.BoxGeometry(L, 0.12, 1.2), acera, (x0 + x1) / 2, suelo + 0.06, ZC - 2.1);
  add(new THREE.BoxGeometry(L, 0.12, 1.2), acera, (x0 + x1) / 2, suelo + 0.06, ZC + 2.1);
  for (let x = -40; x < 40; x += 2.2) add(new THREE.BoxGeometry(1.1, 0.02, 0.1), marca, x, suelo + 0.07, ZC);
  const plaza = new THREE.MeshStandardMaterial({color: '#141416', roughness: 0.95});
  add(new THREE.BoxGeometry(L, 0.04, 40), plaza, 0, suelo - 0.03, -20 + (caja.plaza ?? z0));    // suelo de la ciudad, de `plaza` hacia atras
  // fuera del bloque el suelo se ve como una rejilla de escaner que se apaga a lo lejos
  const rej = new THREE.GridHelper(120, 120, '#5a4a30', '#2a241c'); rej.position.y = suelo - 0.01; rej.material.transparent = true; rej.material.opacity = 0.35; g.add(rej);

  // edificios detras de la calle (los de delante taparian el tunel): cerca, sobre el bloque; lejos, la silueta de la ciudad
  const cimientos = [];
  for (let x = x0 - 18; x < x1 + 18;) {
    const w = 1.4 + r() * 1.8, h = 2.5 + r() * 7, d = 1.6 + r() * 1.4, z = FILA - d / 2 - r() * 0.3;
    if (caja.libre && x + w > caja.libre[0] && x < caja.libre[1]) { x += 0.6; continue; }   // hueco para la maqueta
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

// Campo de noche: colinas, valla, camino con un coche, pueblo con luces al fondo y otros molinos con su luz roja.
// Bajo tierra (rayos X): capas, la zapata de hormigon bajo la maqueta y el cable enterrado hasta una subestacion.
export function campo(escena, K, caja) {
  const {x0, x1, z0, z1, suelo} = caja, g = new THREE.Group(); escena.add(g);
  const r = rnd(5);
  const add = (geo, m, x, y, z, p = g) => { const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; p.add(o); return o; };
  const dia = caja.hora === 'atardecer';
  const hierba = new THREE.MeshStandardMaterial({color: dia ? '#26381a' : '#1d2a17', roughness: 1});
  add(new THREE.BoxGeometry(200, 0.05, 200), hierba, 0, suelo - 0.03, 0);
  const colina = new THREE.MeshStandardMaterial({color: '#18221a', roughness: 1, flatShading: true});
  for (let i = 0; i < 14; i++) {       // colinas lejanas
    const s = add(new THREE.SphereGeometry(1, 10, 6), colina, -70 + i * 11 + r() * 5, suelo - 2, -35 - r() * 30);
    s.scale.set(8 + r() * 8, 4 + r() * 5, 6 + r() * 6);
  }
  const camino = new THREE.MeshStandardMaterial({color: '#2b2722', roughness: 1});
  const zc = caja.camino ?? z1 + 1.5;
  add(new THREE.BoxGeometry(200, 0.04, 1.6), camino, 0, suelo, zc);
  const madera = new THREE.MeshStandardMaterial({color: '#3a2a1c', roughness: 0.9});
  for (let x = -40; x < 40; x += 1.6) add(new THREE.BoxGeometry(0.08, 0.6, 0.08), madera, x, suelo + 0.3, zc - 1.1);
  add(new THREE.BoxGeometry(80, 0.05, 0.04), madera, 0, suelo + 0.5, zc - 1.1);
  const copa = new THREE.MeshStandardMaterial({color: '#16261a', roughness: 0.9, flatShading: true});
  for (let i = 0; i < 26; i++) { const x = -45 + r() * 90, z = -6 - r() * 25; if (x > x0 - 2 && x < x1 + 2 && z > z0 - 2) continue;
    add(new THREE.ConeGeometry(0.6 + r() * 0.5, 1.8 + r(), 7), copa, x, suelo + 1, z); }
  // pueblo al fondo: casitas con ventanas encendidas
  const casa = new THREE.MeshStandardMaterial({color: '#141414', roughness: 0.9}), ventana = new THREE.MeshBasicMaterial({color: '#ffbf6a'});
  for (let i = 0; i < 22; i++) { const x = 14 + r() * 30, z = -28 - r() * 10, w = 1 + r() * 1.2;
    add(new THREE.BoxGeometry(w, 0.9 + r() * 0.6, w), casa, x, suelo + 0.5, z);
    if (r() < 0.7) add(new THREE.BoxGeometry(0.2, 0.2, 0.02), ventana, x + (r() - 0.5) * w * 0.5, suelo + 0.6, z + w / 2 + 0.01); }
  // otros molinos lejos, con la luz roja de aviso
  const blanco = new THREE.MeshStandardMaterial({color: '#9a9a96', roughness: 0.5}), rojo = new THREE.MeshBasicMaterial({color: '#ff2a14'});
  const lejos = [];
  for (const [x, z] of [[-30, -30], [-18, -42], [26, -38], [40, -50], [-48, -55]]) {
    add(new THREE.CylinderGeometry(0.2, 0.35, 9, 10), blanco, x, suelo + 4.5, z);
    const rot = new THREE.Group(); rot.position.set(x, suelo + 9, z + 0.4); g.add(rot);
    for (let k = 0; k < 3; k++) { const p = add(new THREE.BoxGeometry(0.25, 4, 0.08), blanco, 0, 2, 0); const pv = new THREE.Group(); pv.rotation.z = k * 2.094; pv.add(p); rot.add(pv); }
    add(new THREE.SphereGeometry(0.15, 8, 6), rojo, x, suelo + 9.3, z); lejos.push(rot);
  }
  const coche = new THREE.Group(); g.add(coche);
  add(new THREE.BoxGeometry(0.9, 0.3, 0.42), new THREE.MeshStandardMaterial({color: '#6a6a6a', metalness: 0.5, roughness: 0.4}), 0, 0.2, 0, coche);
  add(new THREE.BoxGeometry(0.03, 0.06, 0.3), new THREE.MeshBasicMaterial({color: '#fff2d0'}), 0.46, 0.2, 0, coche);
  const faro = new THREE.SpotLight('#ffe6b0', 30, 10, 0.5, 0.5, 1.5); faro.position.set(0.5, 0.3, 0); faro.target.position.set(4, 0, 0); coche.add(faro, faro.target);
  coche.position.set(0, suelo, zc);
  if (!dia) { const luna = new THREE.DirectionalLight('#b8c4ff', 0.7); luna.position.set(10, 20, 6); escena.add(luna); }

  const sub = new THREE.Group(); g.add(sub);
  for (const [y, c] of [[suelo - 0.8, '#c8a070'], [suelo - 2.2, '#b08a60'], [suelo - 4.0, '#8a7a6a']]) {
    const pts = [[x0, z0], [x1, z0], [x1, z1], [x0, z1], [x0, z0]].map(([x, z]) => new THREE.Vector3(x, y, z));
    const ln = new THREE.Line(new THREE.BufferGeometry().setFromPoints(pts), new THREE.LineDashedMaterial({color: c, dashSize: 0.25, gapSize: 0.18, transparent: true}));
    ln.computeLineDistances(); sub.add(ln);
  }
  const [cx, cz] = caja.centro ?? [0, 0];
  const zap = new THREE.Mesh(new THREE.CylinderGeometry(1.8, 2.2, 1.6, 32, 1, true), K.fantasmaMat('#f0ece4', 1.1)); zap.position.set(cx, suelo - 1.0, cz); sub.add(zap);
  const cable = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3([[cx, suelo - 0.2, cz], [cx, suelo - 1.6, cz], [cx + 3, suelo - 1.6, cz + 1.5], [x1 + 4, suelo - 1.4, cz + 2.5]].map(p => new THREE.Vector3(...p))), 40, 0.07, 6), K.fantasmaMat('#ffd27a', 1.6));
  sub.add(cable);
  add(new THREE.BoxGeometry(1.6, 1.4, 1.2), new THREE.MeshStandardMaterial({color: '#3a3a3a', roughness: 0.6}), x1 + 4.6, suelo + 0.7, cz + 2.5);   // subestacion

  const materiales = []; sub.traverse(o => { if (o.material?.uniforms) materiales.push(o.material); if (o.isLine) materiales.push(o.material); });
  return {
    abrir(q) { materiales.forEach(m => { if (m.uniforms) m.uniforms.op.value = q; else m.opacity = 0.75 * q; }); sub.visible = q > 0.001; },
    animar(t) { lejos.forEach((o, i) => o.rotation.z = t * (0.8 + i * 0.1)); coche.position.x = ((t * 2.5) % 60) - 30; },
  };
}

// Rio de noche (puentes, molinos de agua): el agua corre a lo largo de Z entre dos muelles de piedra con edificios y farolas.
// caja: {ancho: media anchura del cauce (x), orilla: altura de los muelles, agua: altura del agua}. Bajo el agua, en rayos X,
// el lecho con sus capas y los pilotes de las pilas (caja.pilotes = [[x, z], ...]).
export function rio(escena, K, caja) {
  const g = new THREE.Group(); escena.add(g);
  g.rotation.y = caja.giro ?? 0; g.position.z = caja.desvio ?? 0;    // giro: PI/2 para un rio a lo largo de X
  const r = rnd(23), A = caja.ancho, ZO = caja.orilla, ZA = caja.agua ?? -0.15;
  const add = (geo, m, x, y, z, p = g) => { const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; p.add(o); return o; };
  const agua = new THREE.MeshStandardMaterial({color: '#04100f', metalness: 0, roughness: 0.75, envMapIntensity: 0, transparent: true, opacity: 0.94});
  add(new THREE.BoxGeometry(A * 2 + 0.2, 0.04, 200), agua, 0, ZA, 0);
  const piedra = new THREE.MeshStandardMaterial({color: '#3a3530', roughness: 0.95});
  const acera = new THREE.MeshStandardMaterial({color: '#2a2826', roughness: 0.9});
  const poste = new THREE.MeshStandardMaterial({color: '#555', metalness: 0.7, roughness: 0.4}), bombilla = new THREE.MeshBasicMaterial({color: '#ffcf8a'});
  for (const s of [-1, 1]) {
    add(new THREE.BoxGeometry(60, ZO + 3, 200), piedra, s * (A + 30), (ZO - 3) / 2, 0);              // muelle
    add(new THREE.BoxGeometry(60, 0.05, 200), acera, s * (A + 30), ZO + 0.02, 0);
    for (let z = -60; z < 60; z += 5) {
      add(new THREE.CylinderGeometry(0.04, 0.05, 1.8, 8), poste, s * (A + 0.6), ZO + 0.9, z);
      add(new THREE.SphereGeometry(0.09, 10, 8), bombilla, s * (A + 0.6), ZO + 1.8, z);
      const l = new THREE.PointLight('#ffb862', 2.5, 4, 1.6); l.position.set(s * (A + 0.5), ZO + 1.7, z); g.add(l);
      const reflejo = add(new THREE.PlaneGeometry(0.25, 2.5), new THREE.MeshBasicMaterial({color: '#ffb862', transparent: true, opacity: 0.25}), s * (A - 0.6), ZA + 0.03, z);
      reflejo.rotation.x = -Math.PI / 2;
    }
    for (let z = -70; z < 70;) {         // fila de edificios en cada orilla
      const w = 2 + r() * 3, h = 2.5 + r() * 6, d = 2 + r() * 2;
      const t = texVentanas(Math.round(z * 7 + s * 100)); t.repeat.set(Math.max(1, Math.round(w / 1.2)), Math.max(1, Math.round(h / 2.4)));
      const m = new THREE.MeshStandardMaterial({color: '#121216', roughness: 0.8, envMapIntensity: 0.25, emissive: '#ffffff', emissiveMap: t, emissiveIntensity: 1.3});
      add(new THREE.BoxGeometry(d, h, w), m, s * (A + 5 + d / 2), ZO + h / 2, z + w / 2);
      z += w + 0.3 + r() * 0.5;
    }
  }
  const luna = new THREE.DirectionalLight('#b8c4ff', 0.6); luna.position.set(-8, 20, 10); escena.add(luna);
  const sub = new THREE.Group(); g.add(sub);
  for (const [y, c] of [[ZA - 1.2, '#c8a070'], [ZA - 2.6, '#b08a60'], [ZA - 4.2, '#8a7a6a']]) {
    const pts = [[-A, -8], [A, -8], [A, 8], [-A, 8], [-A, -8]].map(([x, z]) => new THREE.Vector3(x, y, z));
    const ln = new THREE.Line(new THREE.BufferGeometry().setFromPoints(pts), new THREE.LineDashedMaterial({color: c, dashSize: 0.25, gapSize: 0.18, transparent: true}));
    ln.computeLineDistances(); sub.add(ln);
  }
  for (const [x, z] of caja.pilotes || []) for (const dz of [-0.8, 0, 0.8]) {
    const p = new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.12, 4, 12, 1, true), K.fantasmaMat('#e6d2b0', 1.1)); p.position.set(x, ZA - 2.6, z + dz); sub.add(p);
  }
  const materiales = []; sub.traverse(o => { if (o.material?.uniforms) materiales.push(o.material); if (o.isLine) materiales.push(o.material); });
  return {
    abrir(q) { materiales.forEach(m => { if (m.uniforms) m.uniforms.op.value = q; else m.opacity = 0.75 * q; }); sub.visible = q > 0.001; },
    animar() {},
  };
}

// mar(escena, K, caja): puerto de noche. caja: {superficie (y del mar), fondo (y del lecho), z0 (orilla del puerto, detras)}.
// La superficie es una lamina translucida con reflejos para que se vea lo que hay debajo (rayos X); al fondo el muelle con
// grua, edificios y un faro que barre con su luz; boyas con luz roja.
export function mar(escena, K, caja) {
  const g = new THREE.Group(); escena.add(g);
  const r = rnd(41), S = caja.superficie, F = caja.fondo, ZO = caja.z0 ?? -14;
  const add = (geo, m, x, y, z, p = g) => { const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); p.add(o); return o; };
  const lamina = new THREE.MeshStandardMaterial({color: '#061c22', metalness: 0, roughness: 0.3, envMapIntensity: 0, transparent: true, opacity: 0.4, depthWrite: false});
  add(new THREE.BoxGeometry(400, 0.02, 400), lamina, 0, S, 0);
  const ola = new THREE.GridHelper(80, 80, '#3f8f98', '#2a5c64'); ola.position.y = S + 0.02; ola.material.transparent = true; ola.material.opacity = 0.5; g.add(ola);
  const agua = new THREE.MeshBasicMaterial({color: '#03161a', transparent: true, opacity: 0.55, depthWrite: false, side: THREE.BackSide});
  add(new THREE.BoxGeometry(60, S - F, 40), agua, 0, (S + F) / 2, ZO + 20);
  add(new THREE.BoxGeometry(200, 0.1, 200), new THREE.MeshStandardMaterial({color: '#14110c', roughness: 1, envMapIntensity: 0}), 0, F - 0.05, 0);
  // muelle al fondo con farolas, grua de puerto y edificios con ventanas
  const piedra = new THREE.MeshStandardMaterial({color: '#3a3530', roughness: 0.95});
  add(new THREE.BoxGeometry(200, S - F + 1.2, 30), piedra, 0, (S + F + 1.2) / 2, ZO - 15);
  const poste = new THREE.MeshStandardMaterial({color: '#555', metalness: 0.7, roughness: 0.4}), bombilla = new THREE.MeshBasicMaterial({color: '#ffcf8a'});
  for (let x = -30; x < 30; x += 5) {
    add(new THREE.CylinderGeometry(0.05, 0.06, 2.2, 8), poste, x, S + 1.2 + 1.1, ZO - 0.6);
    add(new THREE.SphereGeometry(0.11, 10, 8), bombilla, x, S + 1.2 + 2.2, ZO - 0.6);
    const l = new THREE.PointLight('#ffb862', 3, 6, 1.6); l.position.set(x, S + 3.2, ZO - 0.3); g.add(l);
    const reflejo = add(new THREE.PlaneGeometry(0.3, 4), new THREE.MeshBasicMaterial({color: '#ffb862', transparent: true, opacity: 0.22}), x, S + 0.03, ZO + 2.2);
    reflejo.rotation.x = -Math.PI / 2;
  }
  for (let x = -40; x < 40;) {
    const w = 2 + r() * 3, h = 3 + r() * 7, d = 2 + r() * 2;
    const t = texVentanas(Math.round(x * 9 + 7)); t.repeat.set(Math.max(1, Math.round(w / 1.2)), Math.max(1, Math.round(h / 2.4)));
    const m = new THREE.MeshStandardMaterial({color: '#121216', roughness: 0.8, envMapIntensity: 0.25, emissive: '#ffffff', emissiveMap: t, emissiveIntensity: 1.3});
    add(new THREE.BoxGeometry(w, h, d), m, x + w / 2, S + 1.2 + h / 2, ZO - 4 - d / 2 - r() * 3);
    x += w + 0.4 + r() * 0.8;
  }
  const am = new THREE.MeshStandardMaterial({color: '#b07a1a', metalness: 0.4, roughness: 0.5});
  add(new THREE.BoxGeometry(0.5, 9, 0.5), am, 8, S + 1.2 + 4.5, ZO - 2); add(new THREE.BoxGeometry(9, 0.4, 0.4), am, 6, S + 1.2 + 9, ZO - 2);
  // faro en un espigon a la izquierda, con el haz girando
  const fx = -16, fz = ZO + 4;
  add(new THREE.BoxGeometry(3, S - F + 1, 10), piedra, fx, (S + F + 1) / 2, fz - 4);
  add(new THREE.CylinderGeometry(0.55, 0.8, 6, 16), new THREE.MeshStandardMaterial({color: '#d8d4cc', roughness: 0.6}), fx, S + 1 + 3, fz);
  for (let k = 0; k < 3; k++) add(new THREE.CylinderGeometry(0.62 - k * 0.07, 0.68 - k * 0.07, 0.5, 16), new THREE.MeshStandardMaterial({color: '#8a1c14', roughness: 0.6}), fx, S + 1 + 1 + k * 1.8, fz);
  add(new THREE.SphereGeometry(0.4, 16, 10), new THREE.MeshBasicMaterial({color: '#fff2c0'}), fx, S + 1 + 6.5, fz);
  const haz = new THREE.Mesh(new THREE.ConeGeometry(2.2, 26, 24, 1, true), new THREE.MeshBasicMaterial({color: '#ffe9a8', transparent: true, opacity: 0.12, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending}));
  haz.geometry.translate(0, -13, 0); haz.geometry.rotateZ(Math.PI / 2);
  const giro = new THREE.Group(); giro.position.set(fx, S + 1 + 6.5, fz); giro.add(haz); g.add(giro);
  // boyas
  const boyas = [];
  for (const [x, z] of [[-7, -3], [9, -5], [14, 4]]) {
    const b = new THREE.Group(); b.position.set(x, S, z); g.add(b);
    add(new THREE.CylinderGeometry(0.25, 0.35, 0.6, 12), new THREE.MeshStandardMaterial({color: '#a02018'}), 0, 0.2, 0, b);
    add(new THREE.SphereGeometry(0.08, 8, 6), new THREE.MeshBasicMaterial({color: '#ff3a20'}), 0, 0.6, 0, b);
    boyas.push(b);
  }
  const luna = new THREE.DirectionalLight('#b8c4ff', 0.7); luna.position.set(-8, 20, 10); escena.add(luna);
  // bajo el agua en rayos X: lecho con capas y una cadena de ancla
  const sub = new THREE.Group(); g.add(sub);
  for (const [y, c] of [[F - 0.8, '#c8a070'], [F - 2.0, '#b08a60']]) {
    const pts = [[-14, -8], [14, -8], [14, 8], [-14, 8], [-14, -8]].map(([x, z]) => new THREE.Vector3(x, y, z));
    const ln = new THREE.Line(new THREE.BufferGeometry().setFromPoints(pts), new THREE.LineDashedMaterial({color: c, dashSize: 0.25, gapSize: 0.18, transparent: true}));
    ln.computeLineDistances(); sub.add(ln);
  }
  const materiales = []; sub.traverse(o => { if (o.isLine) materiales.push(o.material); });
  return {
    abrir(q) { materiales.forEach(m => { m.opacity = 0.75 * q; }); sub.visible = q > 0.001; },
    animar(t) {
      giro.rotation.y = t * 0.9;
      boyas.forEach((b, i) => { b.position.y = S + 0.06 * Math.sin(t * 1.4 + i); b.rotation.z = 0.06 * Math.sin(t + i * 2); });
    },
  };
}

// Aeropuerto de noche (motores de avion, tren de aterrizaje): plataforma de hormigon con lineas amarillas de guiado,
// pista con luces de borde al fondo, terminal con ventanales encendidos, torre de control, otros aviones y un coche de apoyo.
// caja: {x0, x1, z0, z1, suelo}. Bajo el hormigon, en rayos X, las capas del firme.
export function aeropuerto(escena, K, caja) {
  const {x0, x1, z0, z1, suelo} = caja, g = new THREE.Group(); escena.add(g);
  const r = rnd(23);
  const add = (geo, m, x, y, z, p = g) => { const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; p.add(o); return o; };
  add(new THREE.BoxGeometry(240, 0.05, 240), new THREE.MeshStandardMaterial({color: '#1c1d21', roughness: 0.9}), 0, suelo - 0.03, 0);   // plataforma
  const amarillo = new THREE.MeshBasicMaterial({color: '#e8b21a'});
  add(new THREE.BoxGeometry(120, 0.01, 0.08), amarillo, 0, suelo + 0.002, z1 + 1.2);
  for (let x = -60; x < 60; x += 6) add(new THREE.BoxGeometry(0.08, 0.01, 2.5), amarillo, x, suelo + 0.002, z1 + 2.6);
  // pista al fondo con luces de borde y de eje
  const pista = new THREE.MeshStandardMaterial({color: '#18191c', roughness: 0.95});
  add(new THREE.BoxGeometry(240, 0.02, 6), pista, 0, suelo + 0.001, -26);
  const blanca = new THREE.MeshBasicMaterial({color: '#f2f0e8'}), luzB = new THREE.MeshBasicMaterial({color: '#fff1c8'}), luzV = new THREE.MeshBasicMaterial({color: '#3cff8a'}), luzA = new THREE.MeshBasicMaterial({color: '#4a7dff'});
  for (let x = -110; x < 110; x += 5) { add(new THREE.BoxGeometry(2.2, 0.01, 0.12), blanca, x, suelo + 0.012, -26);
    add(new THREE.SphereGeometry(0.07, 6, 4), luzB, x, suelo + 0.08, -29.1); add(new THREE.SphereGeometry(0.07, 6, 4), luzB, x + 2.5, suelo + 0.08, -22.9); }
  for (let x = -110; x < 110; x += 3) add(new THREE.SphereGeometry(0.05, 6, 4), luzA, x, suelo + 0.06, -13);   // calle de rodaje
  for (let x = -30; x < 30; x += 2) add(new THREE.SphereGeometry(0.05, 6, 4), luzV, x, suelo + 0.05, -16);
  // terminal con ventanales y pasarelas, torre de control
  const fachada = (seed, w, h) => { const t = texVentanas(seed); t.repeat.set(Math.round(w / 1.2), Math.max(1, Math.round(h / 1.6)));
    return new THREE.MeshStandardMaterial({color: '#101216', roughness: 0.6, metalness: 0.2, emissive: '#ffffff', emissiveMap: t, emissiveIntensity: 1.2}); };
  add(new THREE.BoxGeometry(90, 4, 8), fachada(31, 90, 4), -10, suelo + 2, -46);
  add(new THREE.BoxGeometry(92, 0.4, 10), new THREE.MeshStandardMaterial({color: '#1c1e22', roughness: 0.7}), -10, suelo + 4.2, -46);
  const gris = new THREE.MeshStandardMaterial({color: '#3a3d44', roughness: 0.6, metalness: 0.3});
  for (const x of [-40, -20, 0, 20]) add(new THREE.BoxGeometry(1.2, 1.2, 9), gris, x, suelo + 3, -37);
  add(new THREE.CylinderGeometry(0.9, 1.2, 16, 12), gris, 34, suelo + 8, -52);
  add(new THREE.CylinderGeometry(2.6, 2.0, 2.2, 12), new THREE.MeshStandardMaterial({color: '#0d1a22', emissive: '#4aa8ff', emissiveIntensity: 0.6, roughness: 0.2, metalness: 0.6}), 34, suelo + 17, -52);
  const baliza = add(new THREE.SphereGeometry(0.25, 8, 6), new THREE.MeshBasicMaterial({color: '#ff2a14'}), 34, suelo + 18.5, -52);
  // otros aviones aparcados en la terminal (siluetas con luces de posicion)
  const fus = new THREE.MeshStandardMaterial({color: '#c9ccd2', roughness: 0.45, metalness: 0.2});
  for (const x of [-45, -25, -5]) {
    const a = add(new THREE.CylinderGeometry(1, 1, 16, 16), fus, x, suelo + 1.6, -33); a.rotation.x = Math.PI / 2;
    const ala = add(new THREE.BoxGeometry(16, 0.2, 3), fus, x, suelo + 1.2, -32); ala.rotation.y = 0.15;
    add(new THREE.BoxGeometry(0.2, 3, 2.2), fus, x, suelo + 3.4, -25.6);
    add(new THREE.SphereGeometry(0.12, 6, 4), new THREE.MeshBasicMaterial({color: '#ff2a14'}), x - 8, suelo + 1.2, -32);
    add(new THREE.SphereGeometry(0.12, 6, 4), new THREE.MeshBasicMaterial({color: '#2aff5a'}), x + 8, suelo + 1.2, -32);
  }
  // coche de apoyo con rotativo naranja que pasa por la plataforma
  const coche = new THREE.Group(); g.add(coche);
  add(new THREE.BoxGeometry(1.4, 0.5, 0.7), new THREE.MeshStandardMaterial({color: '#d8d4c8', roughness: 0.5}), 0, 0.3, 0, coche);
  const rot = add(new THREE.SphereGeometry(0.1, 8, 6), new THREE.MeshBasicMaterial({color: '#ff9a1a'}), 0, 0.62, 0, coche);
  coche.position.set(0, suelo, z1 + 6);
  if (caja.hora !== 'atardecer') { const luna = new THREE.DirectionalLight('#b8c4ff', 0.6); luna.position.set(-10, 20, 8); escena.add(luna); }
  const foco = new THREE.SpotLight('#ffe2b0', 22, 40, 0.6, 0.6, 1.2); foco.position.set(x0 - 6, suelo + 12, z1 + 8); foco.target.position.set((x0 + x1) / 2, suelo, (z0 + z1) / 2); escena.add(foco, foco.target);
  // bajo el hormigon, en rayos X: capas del firme
  const sub = new THREE.Group(); g.add(sub);
  for (const [y, c] of [[suelo - 0.6, '#c8c0b0'], [suelo - 1.6, '#a89880'], [suelo - 3.0, '#8a7a6a']]) {
    const pts = [[x0, z0], [x1, z0], [x1, z1], [x0, z1], [x0, z0]].map(([x, z]) => new THREE.Vector3(x, y, z));
    const ln = new THREE.Line(new THREE.BufferGeometry().setFromPoints(pts), new THREE.LineDashedMaterial({color: c, dashSize: 0.25, gapSize: 0.18, transparent: true}));
    ln.computeLineDistances(); sub.add(ln);
  }
  const materiales = []; sub.traverse(o => { if (o.isLine) materiales.push(o.material); });
  return {
    abrir(q) { materiales.forEach(m => { m.opacity = 0.75 * q; }); sub.visible = q > 0.001; },
    animar(t) { coche.position.x = ((t * 3) % 80) - 40; rot.visible = Math.sin(t * 12) > 0; baliza.visible = Math.sin(t * 3) > -0.2; },
  };
}

// Via de tren en el campo de noche (cambio de agujas, bogie, frenos de tren): la via va a lo largo de X en z = 0 y la pone
// la maqueta; aqui van el terraplen, los postes de catenaria con su hilo, una estacion al fondo con un tren parado,
// arboles, valla y pueblo. caja.hilo = altura del hilo de contacto. Bajo tierra, en rayos X: capas, dren y cable de senales.
export function via(escena, K, caja) {
  const {x0, x1, z0, z1, suelo} = caja, g = new THREE.Group(); escena.add(g);
  const r = rnd(41);
  const add = (geo, m, x, y, z, p = g) => { const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; p.add(o); return o; };
  const dia = caja.hora === 'atardecer';
  add(new THREE.BoxGeometry(220, 0.05, 220), new THREE.MeshStandardMaterial({color: dia ? '#26381a' : '#1b2616', roughness: 1}), 0, suelo - 0.05, 0);
  const tierra = new THREE.MeshStandardMaterial({color: '#2a241e', roughness: 1});
  add(new THREE.BoxGeometry(220, 0.12, 3.4), tierra, 0, suelo - 0.03, -0.25);       // terraplen bajo el balasto
  const colina = new THREE.MeshStandardMaterial({color: '#151d16', roughness: 1, flatShading: true});
  for (let i = 0; i < 16; i++) { const s = add(new THREE.SphereGeometry(1, 10, 6), colina, -80 + i * 11 + r() * 5, suelo - 2, -32 - r() * 30); s.scale.set(8 + r() * 8, 4 + r() * 5, 6 + r() * 6); }
  // catenaria: postes del lado de la camara con su brazo y el hilo de contacto sobre la via recta
  const hilo = caja.hilo ?? 1.7, poste = new THREE.MeshStandardMaterial({color: '#4a4e55', metalness: 0.6, roughness: 0.5});
  const cobre = new THREE.MeshStandardMaterial({color: '#b87a40', metalness: 0.8, roughness: 0.35});
  for (const x of caja.postes ?? [-14, -6.5, 9, 16.5, 24]) {
    add(new THREE.BoxGeometry(0.08, hilo + 0.5, 0.08), poste, x, suelo + (hilo + 0.5) / 2, 1.0);
    add(new THREE.BoxGeometry(0.05, 0.05, 1.2), poste, x, suelo + hilo + 0.35, 0.45);
    add(new THREE.BoxGeometry(0.02, 0.3, 0.02), poste, x, suelo + hilo + 0.18, 0);
  }
  add(new THREE.BoxGeometry(220, 0.012, 0.012), cobre, 0, suelo + hilo, 0);
  add(new THREE.BoxGeometry(220, 0.01, 0.01), cobre, 0, suelo + hilo + 0.3, 0);
  // valla y arboles
  const madera = new THREE.MeshStandardMaterial({color: '#3a2a1c', roughness: 0.9});
  for (let x = -60; x < 60; x += 1.6) add(new THREE.BoxGeometry(0.05, 0.4, 0.05), madera, x, suelo + 0.2, 2.6);
  add(new THREE.BoxGeometry(120, 0.03, 0.03), madera, 0, suelo + 0.32, 2.6);
  const copa = new THREE.MeshStandardMaterial({color: '#16261a', roughness: 0.9, flatShading: true});
  for (let i = 0; i < 40; i++) { const x = -55 + r() * 110, z = -5 - r() * 22; if (x > x0 - 1 && x < x1 + 6 && z > -7) continue;
    add(new THREE.ConeGeometry(0.5 + r() * 0.5, 1.6 + r(), 7), copa, x, suelo + 0.9, z); }
  // estacion al fondo de la recta: anden con farolas y un tren parado con las ventanas encendidas
  add(new THREE.BoxGeometry(16, 0.28, 1.4), new THREE.MeshStandardMaterial({color: '#4a4844', roughness: 0.8}), 22, suelo + 0.14, 1.7);
  add(new THREE.BoxGeometry(6, 1.2, 1.6), new THREE.MeshStandardMaterial({color: '#1c1c1e', roughness: 0.8, emissive: '#ffffff', emissiveMap: texVentanas(7), emissiveIntensity: 1}), 24, suelo + 0.85, 3.2);
  const farol = new THREE.MeshBasicMaterial({color: '#ffd9a0'});
  for (let x = 15; x < 30; x += 3) { add(new THREE.BoxGeometry(0.04, 0.9, 0.04), poste, x, suelo + 0.7, 2.2); add(new THREE.SphereGeometry(0.07, 8, 6), farol, x, suelo + 1.15, 2.2);
    const l = new THREE.PointLight('#ffcf8a', 0.6, 3, 2); l.position.set(x, suelo + 1.1, 2.0); g.add(l); }
  const tv = texVentanas(13); tv.repeat.set(8, 1);
  const tren = new THREE.MeshStandardMaterial({color: '#2a3a52', roughness: 0.5, metalness: 0.3, emissive: '#ffffff', emissiveMap: tv, emissiveIntensity: 0.9});
  for (let k = 0; k < 3; k++) add(new THREE.BoxGeometry(5.8, 0.9, 0.85), tren, 18 + k * 6, suelo + 0.65, -4.5);
  const casa = new THREE.MeshStandardMaterial({color: '#141414', roughness: 0.9}), ventana = new THREE.MeshBasicMaterial({color: '#ffbf6a'});
  for (let i = 0; i < 20; i++) { const x = -40 + r() * 30, z = -26 - r() * 10, w = 1 + r() * 1.2;
    add(new THREE.BoxGeometry(w, 0.9 + r() * 0.6, w), casa, x, suelo + 0.5, z);
    if (r() < 0.7) add(new THREE.BoxGeometry(0.2, 0.2, 0.02), ventana, x + (r() - 0.5) * w * 0.5, suelo + 0.6, z + w / 2 + 0.01); }
  if (!dia) { const luna = new THREE.DirectionalLight('#b8c4ff', 0.7); luna.position.set(10, 20, 6); escena.add(luna); }
  const foco = new THREE.SpotLight('#ffe2b0', 14, 30, 0.6, 0.6, 1.2); foco.position.set(x0 - 3, suelo + 8, z1 + 5); foco.target.position.set((x0 + x1) / 2, suelo, 0); escena.add(foco, foco.target);
  // bajo tierra en rayos X: capas, tubo de drenaje y cable de senales
  const sub = new THREE.Group(); g.add(sub);
  for (const [y, c] of [[suelo - 0.5, '#c8a070'], [suelo - 1.4, '#b08a60'], [suelo - 2.6, '#8a7a6a']]) {
    const pts = [[x0, z0], [x1, z0], [x1, z1], [x0, z1], [x0, z0]].map(([x, z]) => new THREE.Vector3(x, y, z));
    const ln = new THREE.Line(new THREE.BufferGeometry().setFromPoints(pts), new THREE.LineDashedMaterial({color: c, dashSize: 0.25, gapSize: 0.18, transparent: true}));
    ln.computeLineDistances(); sub.add(ln);
  }
  const dren = new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.12, x1 - x0 + 8, 16, 1, true).rotateZ(Math.PI / 2), K.fantasmaMat('#9fd0ff', 1.1)); dren.position.set((x0 + x1) / 2, suelo - 0.7, 1.2); sub.add(dren);
  const cable = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3([[x0 - 4, suelo - 0.35, 0.9], [x1 + 4, suelo - 0.35, 0.9]].map(p => new THREE.Vector3(...p))), 8, 0.04, 6), K.fantasmaMat('#ffd27a', 1.6));
  sub.add(cable);
  const materiales = []; sub.traverse(o => { if (o.material?.uniforms) materiales.push(o.material); if (o.isLine) materiales.push(o.material); });
  return {
    abrir(q) { materiales.forEach(m => { if (m.uniforms) m.uniforms.op.value = q; else m.opacity = 0.75 * q; }); sub.visible = q > 0.001; },
    animar() {},
  };
}

// Taller mecanico (piezas de coche: frenos, diferencial, amortiguador, motor): el coche dentro de un taller con luz de
// tubos, panel de herramientas sobre el banco, carro rojo, pila de neumaticos, estanteria de latas, elevador de dos
// columnas, bidones y polvo flotando en la luz. Por la ventana alta se ve la noche. caja: {x0, x1, z0, z1, suelo, metro}
// (metro = unidades por metro: U * ESCALA de la maqueta, 0.3 por defecto). Bajo el suelo, en rayos X: capas, canaleta y aire.
function texPanel() {
  const c = document.createElement('canvas'); c.width = 512; c.height = 256; const g = c.getContext('2d'), r = rnd(7);
  g.fillStyle = '#a8865a'; g.fillRect(0, 0, 512, 256);
  g.fillStyle = '#5a4630'; for (let y = 8; y < 256; y += 16) for (let x = 8; x < 512; x += 16) g.fillRect(x - 1.5, y - 1.5, 3, 3);
  const COL = ['#c8ccd2', '#d23a2a', '#2a62c8', '#e8b21a', '#3a3a3e', '#3fa04a'];
  for (let i = 0; i < 16; i++) {          // llaves fijas en fila
    const x = 24 + i * 15, h = 40 + i * 3; g.fillStyle = COL[0]; g.fillRect(x, 20, 5, h); g.beginPath(); g.arc(x + 2.5, 20, 6, 0, 7); g.fill();
  }
  for (let i = 0; i < 6; i++) {           // martillos, destornilladores y alicates de colores
    const x = 290 + i * 36, k = COL[1 + (i % 5)];
    g.fillStyle = '#6a4a2a'; g.fillRect(x, 30, 6, 70); g.fillStyle = '#4a4a50'; g.fillRect(x - 10, 24, 26, 12);
    g.fillStyle = k; g.fillRect(x + 1, 130, 6, 44); g.fillStyle = '#b8bcc4'; g.fillRect(x + 3, 174, 2, 40);
  }
  for (let i = 0; i < 5; i++) { g.strokeStyle = COL[1 + i]; g.lineWidth = 6; g.beginPath(); g.arc(50 + i * 48, 170, 18 + r() * 6, 0, 7); g.stroke(); }   // rollos de cable y mangueras
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t;
}
export function taller(escena, K, caja) {
  const {x0, x1, z0, z1, suelo} = caja, S = caja.metro ?? 0.3, g = new THREE.Group(); escena.add(g);
  const r = rnd(17), cx = (x0 + x1) / 2;
  const add = (geo, m, x, y, z, p = g) => { const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; p.add(o); return o; };
  const B = (w, h, d) => new THREE.BoxGeometry(w * S, h * S, d * S);                  // cajas en metros
  const P = (x, y, z) => [cx + x * S, suelo + y * S, z * S];
  const mat = (color, rough = 0.6, metal = 0) => new THREE.MeshStandardMaterial({color, roughness: rough, metalness: metal});
  // suelo de resina gris con lineas amarillas de la zona de trabajo
  add(B(60, 0.05, 60), mat('#1e2024', 0.6, 0.05), ...P(0, -0.03, 0));
  const am = new THREE.MeshBasicMaterial({color: '#e8b21a'});
  for (const z of [-2.4, 2.4]) add(B(8, 0.01, 0.12), am, ...P(0, 0.003, z));
  for (const x of [-4, 4]) add(B(0.12, 0.01, 4.8), am, ...P(x, 0.003, 0));
  // paredes: zocalo azul, pared clara y ventana alta con la noche detras
  const pared = mat('#4e4a44', 0.9), zocalo = mat('#2f5a86', 0.7);
  add(B(40, 7, 0.3), pared, ...P(0, 3.5, -6)); add(B(40, 1.2, 0.32), zocalo, ...P(0, 0.6, -6));
  add(B(0.3, 7, 30), pared, ...P(-10, 3.5, 6)); add(B(0.32, 1.2, 30), zocalo, ...P(-10, 0.6, 6));
  add(B(14, 1.0, 0.34), new THREE.MeshBasicMaterial({color: '#1a2640'}), ...P(-1, 5.2, -6));
  // panel de herramientas y banco de trabajo
  add(B(6, 2.2, 0.05), new THREE.MeshStandardMaterial({map: texPanel(), roughness: 0.8}), ...P(2.5, 2.3, -5.8));
  const madera = mat('#8a5a32', 0.7);
  add(B(6, 0.08, 0.9), madera, ...P(2.5, 0.92, -5.3));
  for (const x of [-0.3, 5.3]) for (const z of [-5.7, -4.95]) add(B(0.08, 0.9, 0.08), mat('#3a3a3e', 0.5, 0.6), ...P(x, 0.45, z));
  add(B(0.5, 0.35, 0.35), mat('#2a62c8', 0.4, 0.3), ...P(0.5, 1.14, -5.3));      // tornillo de banco y caja de piezas
  add(B(0.7, 0.25, 0.4), mat('#e8b21a', 0.5), ...P(4.2, 1.08, -5.3));
  // carro de herramientas rojo con cajones
  const rojo = mat('#b8261c', 0.35, 0.4); add(B(1.3, 1.05, 0.6), rojo, ...P(-2.2, 0.6, -5.3));
  for (let k = 0; k < 5; k++) add(B(1.2, 0.02, 0.02), mat('#d8d8dc', 0.3, 0.9), ...P(-2.2, 0.25 + k * 0.18, -4.99));
  // pilas de neumaticos y estanteria con latas junto a la pared izquierda
  const goma = mat('#161618', 0.85);
  for (const [x, z, n] of [[7.2, -4.9, 5], [8.0, -4.4, 3], [6.6, -3.9, 2]])
    for (let k = 0; k < n; k++) { const t = add(new THREE.TorusGeometry(0.3 * S, 0.11 * S, 10, 24), goma, ...P(x, 0.11 + k * 0.22, z)); t.rotation.x = Math.PI / 2; }
  const balda = mat('#5a5e66', 0.5, 0.6);
  for (let k = 0; k < 3; k++) {
    add(B(0.5, 0.04, 3), balda, ...P(-9.6, 0.6 + k * 0.7, 0));
    for (let i = 0; i < 7; i++) add(new THREE.CylinderGeometry(0.09 * S, 0.09 * S, 0.28 * S, 12), mat(['#d23a2a', '#2a62c8', '#e8b21a', '#3fa04a'][(i + k) % 4], 0.4, 0.3), ...P(-9.6, 0.76 + k * 0.7, -1.2 + i * 0.4));
  }
  for (const z of [-1.5, 1.5]) add(B(0.06, 2.2, 0.06), balda, ...P(-9.35, 1.1, z));
  // elevador de dos columnas (al lado, libre) y bidones
  const azul = mat('#2a5aa8', 0.4, 0.5);
  for (const z of [-1.7, 1.7]) { add(B(0.35, 4, 0.35), azul, ...P(9.5, 2, z)); add(B(1.6, 0.08, 0.15), mat('#e8b21a', 0.5, 0.4), ...P(8.9, 0.12, z)); }
  add(B(0.3, 0.3, 3.8), azul, ...P(9.5, 4, 0));
  for (const [x, z, c] of [[-4.0, -5.3, '#a8281c'], [-4.7, -5.4, '#2a4aa8'], [9.2, -5.2, '#3a3a3e']]) add(new THREE.CylinderGeometry(0.3 * S, 0.3 * S, 0.9 * S, 20), mat(c, 0.45, 0.4), ...P(x, 0.45, z));
  // tubos de luz colgados y su luz
  const tubo = new THREE.MeshBasicMaterial({color: '#fffaf0'});
  for (const [x, z] of [[-3, -2], [3, -2], [-3, 2.5], [3, 2.5]]) {
    add(B(2.4, 0.08, 0.2), tubo, ...P(x, 5.4, z));
    const l = new THREE.PointLight('#ffe8c8', 0.6, 12 * S, 1.2); l.position.set(...P(x, 5.1, z)); g.add(l);
  }
  const foco = new THREE.SpotLight('#ffe0b8', 3, 20 * S, 0.7, 0.6, 1); foco.position.set(...P(-3, 6, 6)); foco.target.position.set(...P(0, 0, 0)); escena.add(foco, foco.target);
  // polvo flotando en la luz (cada mota sigue una curva fija del tiempo: igual en todas las maquinas)
  const N = 260, base = [], pos = new Float32Array(N * 3);
  for (let i = 0; i < N; i++) base.push([(r() - 0.5) * 14, 0.4 + r() * 5, -5 + r() * 9, r() * 6.28]);
  const motas = new THREE.Points(new THREE.BufferGeometry().setAttribute('position', new THREE.BufferAttribute(pos, 3)),
    new THREE.PointsMaterial({color: '#ffe6b8', size: 0.035 * S, transparent: true, opacity: 0.55, depthWrite: false, blending: THREE.AdditiveBlending}));
  g.add(motas);
  // bajo el suelo en rayos X: capas de la solera, canaleta de desague y tubo de aire comprimido
  const sub = new THREE.Group(); g.add(sub);
  for (const [y, c] of [[-0.3, '#c8c0b0'], [-0.9, '#a89880'], [-1.8, '#8a7a6a']]) {
    const pts = [[x0, z0], [x1, z0], [x1, z1], [x0, z1], [x0, z0]].map(([x, z]) => new THREE.Vector3(x, suelo + y * S, z));
    const ln = new THREE.Line(new THREE.BufferGeometry().setFromPoints(pts), new THREE.LineDashedMaterial({color: c, dashSize: 0.25 * S, gapSize: 0.18 * S, transparent: true}));
    ln.computeLineDistances(); sub.add(ln);
  }
  const canal = new THREE.Mesh(new THREE.CylinderGeometry(0.15 * S, 0.15 * S, 16 * S, 16, 1, true).rotateZ(Math.PI / 2), K.fantasmaMat('#9fd0ff', 1.1)); canal.position.set(...P(0, -0.3, 3)); sub.add(canal);
  const aire = new THREE.Mesh(new THREE.CylinderGeometry(0.05 * S, 0.05 * S, 16 * S, 10, 1, true).rotateZ(Math.PI / 2), K.fantasmaMat('#ffd27a', 1.6)); aire.position.set(...P(0, -0.2, -3.5)); sub.add(aire);
  const materiales = []; sub.traverse(o => { if (o.material?.uniforms) materiales.push(o.material); if (o.isLine) materiales.push(o.material); });
  return {
    abrir(q) { materiales.forEach(m => { if (m.uniforms) m.uniforms.op.value = q; else m.opacity = 0.75 * q; }); sub.visible = q > 0.001; },
    animar(t) {
      base.forEach(([x, y, z, f], i) => { pos[i * 3] = cx + (x + 0.3 * Math.sin(t * 0.21 + f)) * S; pos[i * 3 + 1] = suelo + (y + 0.25 * Math.sin(t * 0.33 + f * 2)) * S; pos[i * 3 + 2] = (z + 0.3 * Math.cos(t * 0.17 + f)) * S; });
      motas.geometry.attributes.position.needsUpdate = true;
    },
  };
}
