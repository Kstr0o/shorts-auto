// Pinta la escena 3D a fotogramas JPG.
//   node render3d.js <carpeta> [fps]            -> toda la muestra
//   node render3d.js <carpeta> hoja 1.2,4,7.5   -> solo esos segundos (para revisar)
const { chromium } = require('playwright');
const fs = require('fs');
const http = require('http');
const path = require('path');

const [out, modo, lista] = process.argv.slice(2);
const FPS = modo === 'hoja' ? 0 : Number(modo || 30);
const raiz = __dirname;
const TIPOS = { '.html': 'text/html', '.js': 'text/javascript', '.woff2': 'font/woff2' };
const srv = http.createServer((req, res) => {
  const f = path.join(raiz, decodeURIComponent(req.url.split('?')[0]));
  if (!f.startsWith(raiz) || !fs.existsSync(f)) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { 'Content-Type': TIPOS[path.extname(f)] || 'application/octet-stream' });
  fs.createReadStream(f).pipe(res);
}).listen(0, '127.0.0.1', async () => {
  const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const page = await browser.newPage({ viewport: { width: 1920, height: 1080 } });
  page.on('console', m => console.log('pagina:', m.text()));
  page.on('pageerror', e => { console.log('error:', e.message); process.exitCode = 1; });
  await page.goto(`http://127.0.0.1:${srv.address().port}/escena.html`);
  await page.waitForFunction('window.listo === true', null, { timeout: 60000 });
  const dur = await page.evaluate('window.duracion');
  fs.mkdirSync(out, { recursive: true });
  const tiempos = FPS ? Array.from({ length: Math.round(dur * FPS) }, (_, i) => i / FPS) : lista.split(',').map(Number);
  let n = 0;
  for (const t of tiempos) {
    const url = await page.evaluate(tt => window.pintar(tt), t);
    fs.writeFileSync(path.join(out, FPS ? `f_${String(n).padStart(5, '0')}.jpg` : `t_${t.toFixed(2)}.jpg`), Buffer.from(url.split(',')[1], 'base64'));
    if (++n % 60 === 0) console.log(n, '/', tiempos.length);
  }
  console.log('duracion', dur);
  await browser.close(); srv.close();
});
