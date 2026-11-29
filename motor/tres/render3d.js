// Pinta la escena 3D a fotogramas JPG.
//   node render3d.js <carpeta> [fps]            -> todo el guion
//   node render3d.js <carpeta> hoja 1.2,4,7.5   -> solo esos segundos (para revisar)
//   node render3d.js <carpeta> validar          -> un fotograma del centro de cada plano; falla si hay avisos o errores
// El guion y los decorados propios del largo van por entorno: GUION=muestra.json EXTRA=his030.js
// TROZO=2/4 pinta solo la segunda cuarta parte (para repartir el render en varias maquinas).
const { chromium } = require('playwright');
const fs = require('fs');
const http = require('http');
const path = require('path');

const [out, modo, lista] = process.argv.slice(2);
const FPS = modo === 'hoja' || modo === 'validar' ? 0 : Number(modo || 30);
const raiz = __dirname;
const TIPOS = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.woff2': 'font/woff2' };
const srv = http.createServer((req, res) => {
  const f = path.join(raiz, decodeURIComponent(req.url.split('?')[0]));
  if (!f.startsWith(raiz) || !fs.existsSync(f)) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { 'Content-Type': TIPOS[path.extname(f)] || 'application/octet-stream' });
  fs.createReadStream(f).pipe(res);
}).listen(0, '127.0.0.1', async () => {
  const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const guion = process.env.GUION || 'muestra.json', vertical = /^(vertical|9:16)$/.test(JSON.parse(fs.readFileSync(path.join(raiz, guion), 'utf8')).formato || '');
  const page = await browser.newPage({ viewport: vertical ? { width: 1080, height: 1920 } : { width: 1920, height: 1080 } });
  page.on('console', m => console.log('pagina:', m.text()));
  page.on('pageerror', e => { console.log('error:', e.message); process.exitCode = 1; });
  const q = new URLSearchParams({ guion }); if (process.env.EXTRA) q.set('extra', process.env.EXTRA); if (vertical) q.set('formato', 'vertical');
  await page.goto(`http://127.0.0.1:${srv.address().port}/escena.html?${q}`);
  await page.waitForFunction('window.listo === true', null, { timeout: 60000 });
  const dur = await page.evaluate('window.duracion');
  fs.mkdirSync(out, { recursive: true });
  const avisos = await page.evaluate('window.avisos'); avisos.forEach(a => console.log('AVISO:', a));
  let tiempos = FPS ? Array.from({ length: Math.round(dur * FPS) }, (_, i) => i / FPS)
    : modo === 'validar' ? (await page.evaluate('window.planos')).map(p => p.ini + p.dur / 2) : lista.split(',').map(Number);
  let n = 0;
  if (FPS && process.env.TROZO) { const [k, de] = process.env.TROZO.split('/').map(Number), a = Math.floor(tiempos.length * (k - 1) / de), b = Math.floor(tiempos.length * k / de); tiempos = tiempos.slice(a, b); n = a; }
  if (modo === 'validar' && avisos.length) process.exitCode = 1;
  for (const t of tiempos) {
    const url = await page.evaluate(tt => window.pintar(tt), t);
    fs.writeFileSync(path.join(out, FPS ? `f_${String(n).padStart(5, '0')}.jpg` : `t_${t.toFixed(2)}.jpg`), Buffer.from(url.split(',')[1], 'base64'));
    if (++n % 60 === 0) console.log(n);
  }
  console.log('duracion', dur, 'planos', (await page.evaluate('window.planos')).length);
  await browser.close(); srv.close();
});
