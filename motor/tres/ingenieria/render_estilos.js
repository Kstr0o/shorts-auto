// Pinta la muestra de un estilo: node ingenieria/render_estilos.js <estilo> <carpeta> [fps | hoja 1,4,7]
const { chromium } = require('playwright');
const fs = require('fs'), http = require('http'), path = require('path');
const [estilo, out, modo, lista] = process.argv.slice(2);
const raiz = path.join(__dirname, '..');
const TIPOS = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.woff2': 'font/woff2' };
const srv = http.createServer((req, res) => {
  const f = path.join(raiz, decodeURIComponent(req.url.split('?')[0]));
  if (!f.startsWith(raiz) || !fs.existsSync(f)) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { 'Content-Type': TIPOS[path.extname(f)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(res);
}).listen(0, '127.0.0.1', async () => {
  const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
  page.on('console', m => console.log('pagina:', m.text()));
  page.on('pageerror', e => { console.log('error:', e.message); process.exitCode = 1; });
  await page.goto(`http://127.0.0.1:${srv.address().port}/ingenieria/estilos.html?estilo=${estilo}`);
  await page.waitForFunction('window.listo === true', null, { timeout: 120000 });
  const dur = await page.evaluate('window.duracion'), fps = modo === 'hoja' ? 0 : Number(modo || 30);
  const tiempos = fps ? Array.from({ length: Math.round(dur * fps) }, (_, i) => i / fps) : lista.split(',').map(Number);
  fs.mkdirSync(out, { recursive: true });
  const t0 = Date.now(); let n = 0;
  for (const t of tiempos) {
    const url = await page.evaluate(tt => window.pintar(tt), t);
    fs.writeFileSync(path.join(out, fps ? `f_${String(n).padStart(5, '0')}.jpg` : `t_${t.toFixed(2)}.jpg`), Buffer.from(url.split(',')[1], 'base64'));
    n++;
  }
  console.log(estilo, n, 'fotogramas', ((Date.now() - t0) / 1000 / n).toFixed(2), 's/fotograma');
  await browser.close(); srv.close();
});
