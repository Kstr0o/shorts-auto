// Pinta los fotogramas de un episodio del canal de ingenieria con three.js (estilo rayos X), como motor/blender/pintar.py:
//   node motor/tres/ingenieria/pintar.js episodios/cutNNN.json voz/voz.json fr/
//   TROZO=3/20  solo la tercera de veinte partes        HOJA=1.5,6,12  solo esos segundos (hoja_XXXXX.jpg, para revisar)
// Deja fr/f_0000.jpg... (lo que espera montar.py video) y, en el primer trozo, fr/pos.json con donde cae cada pieza de las llamadas.
const { chromium } = require('playwright');
const fs = require('fs'), http = require('http'), path = require('path');
const [rEp, rVoz, out] = process.argv.slice(2);
const EP = JSON.parse(fs.readFileSync(rEp, 'utf8')), VOZ = JSON.parse(fs.readFileSync(rVoz, 'utf8'));
const raiz = path.join(__dirname, '..');
const TIPOS = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.woff2': 'font/woff2' };
const srv = http.createServer((req, res) => {
  const f = path.join(raiz, decodeURIComponent(req.url.split('?')[0]));
  if (!f.startsWith(raiz) || !fs.existsSync(f)) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { 'Content-Type': TIPOS[path.extname(f)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(res);
}).listen(0, '127.0.0.1', async () => {
  const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
  page.on('console', m => { if (!/GL Driver|GPU stall/.test(m.text())) console.log('pagina:', m.text()); });
  page.on('pageerror', e => { console.log('error:', e.message); process.exitCode = 1; });
  await page.addInitScript(([e, v]) => { window.EP = e; window.VOZ = v; }, [EP, VOZ]);
  await page.goto(`http://127.0.0.1:${srv.address().port}/ingenieria/pintar.html`);
  await page.waitForFunction('window.listo === true', null, { timeout: 120000 });
  const total = await page.evaluate('window.total'), avisos = await page.evaluate('window.avisos');
  avisos.forEach(a => console.log('AVISO:', a));
  if (avisos.length) process.exitCode = 1;
  fs.mkdirSync(out, { recursive: true });
  let fotos = Array.from({ length: total }, (_, i) => i);
  const trozo = process.env.TROZO;
  if (process.env.HOJA) fotos = process.env.HOJA.split(',').map(s => Math.min(total - 1, Math.round(Number(s) * 30)));
  else if (trozo) { const [i, n] = trozo.split('/').map(Number); fotos = fotos.slice(Math.floor(total * (i - 1) / n), Math.floor(total * i / n)); }
  if (!process.env.HOJA && (!trozo || trozo.startsWith('1/'))) fs.writeFileSync(path.join(out, 'pos.json'), JSON.stringify(await page.evaluate('window.posiciones()')));
  const t0 = Date.now();
  for (const f of fotos) {
    const url = await page.evaluate(n => window.pintar(n), f);
    const nombre = process.env.HOJA ? `hoja_${String(f).padStart(5, '0')}.jpg` : `f_${String(f).padStart(4, '0')}.jpg`;
    fs.writeFileSync(path.join(out, nombre), Buffer.from(url.split(',')[1], 'base64'));
  }
  console.log(`${fotos.length} de ${total} fotogramas, ${((Date.now() - t0) / 1000 / Math.max(1, fotos.length)).toFixed(2)} s por fotograma`);
  await browser.close(); srv.close();
});
