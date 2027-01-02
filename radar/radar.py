"""Radar de tendencias: que formatos de Short estan naciendo en YouTube, antes de que se llenen. Sin IA, solo datos publicos.

  python3 radar/radar.py barrer <carpeta>          barrido del dia -> <carpeta>/estado.json.gz, hoy.md
  python3 radar/radar.py hoja <carpeta> id1,id2    hoja con las portadas de esos videos -> <carpeta>/hoja.jpg
  python3 radar/radar.py buscar <carpeta> "a|b"     quien mas hace eso en los ultimos 30 dias (1 busqueda por consulta) -> <carpeta>/buscar.md
  python3 radar/radar.py formatos <carpeta> <json>  cambia la lista de formatos vigilados (texto JSON) y rehace hoy.md

Como funciona (medido el 30/12/2026 con 12 semanas y 202.000 Shorts, ver LEEME.md):
1. Barrido, sin palabras clave: lo mas visto de los ultimos dias por categoria (busqueda) y la lista de lo mas popular de 30 paises.
   La busqueda devuelve lo mundial aunque se le pida un idioma; lo que solo pega en un pais sale en la lista.
2. De ahi se queda con los canales pequenos y nuevos y mira sus ultimos 50 Shorts. DESPEGA = 3 o mas Shorts de 1 M en 21 dias.
   ACIERTA SOLO = ademas, 6 de sus 10 ultimos Shorts pasan de 1 M: es el aviso mas temprano, antes de que nadie lo copie.
3. Formatos vigilados (<carpeta>/formatos.json): cuantos canales distintos tienen un Short de 1 M cada semana, y en que fase estan.
   Reconocer que dos titulos son el mismo formato lo hace Claude leyendo hoy.md; aqui solo se cuenta.
4. Juegos que entran nuevos en lo mas jugado de Steam y Roblox, y titulares de Know Your Meme.
Cuota: las busquedas tienen su cubo de 100 al dia, compartido con originalidad.py y nicho.py; los martes no se busca para dejarselas.
"""
import collections
import datetime as dt
import gzip
import html
import itertools
import json
import os
import re
import statistics
import sys
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor

AQUI = os.path.dirname(os.path.abspath(__file__))
CFG = json.load(open(os.path.join(AQUI, 'config.json'), encoding='utf-8'))
AHORA = dt.datetime.now(dt.timezone.utc)
HOY = AHORA.date()
HILOS = ThreadPoolExecutor(8)
GASTO = collections.Counter()
MILLON = CFG['vistas_exito']


def web(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'}), timeout=30).read()


def api(recurso, **p):
    GASTO['busquedas' if recurso == 'search' else 'unidades'] += 1
    try:
        return json.loads(web(f'https://www.googleapis.com/youtube/v3/{recurso}?' + urllib.parse.urlencode({**p, 'key': os.environ['YT_API_KEY']})))
    except urllib.error.HTTPError as e:
        GASTO['errores'] += 1
        if recurso == 'search':
            CFG['tope_busquedas'] = 0  # sin cuota de busqueda: se sigue con los canales ya conocidos
        # el cuerpo del error de YouTube no lleva la clave; la URL si, por eso no se imprime
        print('error', recurso, e.code, re.sub(r'\s+', ' ', e.read()[:160].decode(errors='replace')))
        return {'items': []}


def trozos(x, n=50):
    x = list(dict.fromkeys(x))
    return [','.join(x[k:k + n]) for k in range(0, len(x), n)]


def segundos(iso):
    m = re.match(r'P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?', iso or '')
    d, h, mi, s = (int(x or 0) for x in m.groups()) if m else (0, 0, 0, 0)
    return d * 86400 + h * 3600 + mi * 60 + s


def dia(s):
    return dt.date.fromisoformat(s[:10])


# ---------- recogida ----------

def barrido():
    """Ids de canal con lo mas visto de los ultimos dias, por categoria e idioma."""
    if HOY.weekday() == 1:
        print('martes: sin busquedas (se dejan para los guiones); solo se repasan los canales conocidos')
        return []
    desde = (AHORA - dt.timedelta(days=CFG['dias_barrido'])).strftime('%Y-%m-%dT%H:%M:%SZ')
    canales = []
    for m in CFG['mercados']:
        for q in CFG['categorias'] + [m['q']]:
            p = {'part': 'snippet', 'type': 'video', 'order': 'viewCount', 'videoDuration': 'short', 'maxResults': 50,
                 'publishedAfter': desde, 'regionCode': m['region'], 'relevanceLanguage': m['idioma'],
                 **({'videoCategoryId': q} if q.isdigit() else {'q': q})}
            for _ in range(m['paginas']):
                if GASTO['busquedas'] >= CFG['tope_busquedas']:
                    return canales
                r = api('search', **p)
                canales += [i['snippet']['channelId'] for i in r['items']]
                if not r.get('nextPageToken'):
                    break
                p['pageToken'] = r['nextPageToken']
    return canales


def populares():
    """Ids de canal con un Short de medio millon o mas en la lista de lo mas popular de cada pais.

    No gasta busquedas y es local de verdad: la busqueda devuelve lo mas visto del mundo aunque se le pida aleman."""
    def lista(pc):
        sal, p = [], {'part': 'snippet,statistics,contentDetails', 'chart': 'mostPopular', 'regionCode': pc[0], 'videoCategoryId': pc[1], 'maxResults': 50}
        while True:
            r = api('videos', **p)
            sal += [v['snippet']['channelId'] for v in r['items']
                    if segundos(v['contentDetails'].get('duration')) <= 181 and int(v['statistics'].get('viewCount', 0)) >= MILLON / 2]
            if not r.get('nextPageToken'):
                return sal
            p['pageToken'] = r['nextPageToken']
    return [c for l in HILOS.map(lista, itertools.product(CFG['paises'], CFG['categorias_lista'])) for c in l]


def fichas(ids):
    sal = {}
    for r in HILOS.map(lambda x: api('channels', part='snippet,statistics', id=x, maxResults=50), trozos(ids)):
        for c in r['items']:
            s = c['snippet']
            sal[c['id']] = {'n': s['title'], 'alta': s['publishedAt'][:10], 'pais': s.get('country'), 'hechos': int(c['statistics'].get('videoCount', 0)), 'vistas': int(c['statistics'].get('viewCount', 0)), 'subs': int(c['statistics'].get('subscriberCount', 0))}
    return sal


def cortos(canales, conocidos):
    """{id: [canal, fecha, vistas, titulo]} de los ultimos 50 Shorts de cada canal (lista UUSH); 20 si ya se miro antes."""
    listas = HILOS.map(lambda c: [i['contentDetails']['videoId'] for i in
                                  api('playlistItems', part='contentDetails', playlistId='UUSH' + c[2:], maxResults=20 if c in conocidos else 50)['items']], canales)
    sal = {}
    for r in HILOS.map(lambda x: api('videos', part='snippet,statistics', id=x, maxResults=50), trozos(i for l in listas for i in l)):
        for v in r['items']:
            sal[v['id']] = [v['snippet']['channelId'], v['snippet']['publishedAt'][:10], int(v['statistics'].get('viewCount', 0)), html.unescape(v['snippet']['title'])]
    return sal


# ---------- lectura ----------

def despegues(E):
    """Canales pequenos con 3 o mas Shorts de 1 M en 21 dias y que antes no los hacian (nuevos o recien despertados)."""
    por = collections.defaultdict(list)
    for i, (c, f, v, t) in E['videos'].items():
        por[c].append((dia(f), v, t, i))
    sal = []
    for c, vs in por.items():
        f = E['canales'].get(c)
        if not f:
            continue
        exitos = [x for x in vs if x[1] >= MILLON]
        nuevos = [x for x in exitos if (HOY - x[0]).days <= CFG['dias_despegue']]
        viejos = [x[1] for x in vs if (HOY - x[0]).days > CFG['dias_despegue'] + 7]
        maduros = [x[1] >= MILLON for x in sorted(vs) if (HOY - x[0]).days >= 2][-10:]  # con menos de 2 dias aun no se sabe
        if len(nuevos) >= 3 and (not viejos or statistics.median(viejos) < CFG['mediana_dormido']):
            sal.append({'id': c, **f, 'aciertos': sum(maduros), 'maduros': len(maduros), 'primero': min(x[0] for x in exitos).isoformat(),
                        'top': [(x[1], (re.sub(r'\s*#\S+', '', x[2]).strip() or x[2])[:90], x[3]) for x in sorted(nuevos, key=lambda x: -x[1])[:4]]})
    return sorted(sal, key=lambda d: d['primero'], reverse=True)


def fase(semanas, canales):
    """semanas: canales con exito en cada una de las 6 ultimas semanas (la ultima, la de ahora)."""
    ahora, antes = sum(semanas[-2:]), sum(semanas[-4:-2])
    if canales < 3:
        return 'semilla'
    if ahora < antes * .7:
        return 'CAYENDO'
    return 'lleno' if canales > CFG['canales_lleno'] else 'SUBIENDO'


def vigilados(E, formatos):
    sal = []
    for f in formatos:
        rx = re.compile(f['patron'], re.I)
        ex = [(dia(d), c, v, t, i) for i, (c, d, v, t) in E['videos'].items()
              if (v >= MILLON and (rx.search(t) or c in f.get('canales', [])) and (HOY - dia(d)).days < 42)]
        sem = [len({x[1] for x in ex if (HOY - x[0]).days // 7 == 5 - k}) for k in range(6)]
        n = len({x[1] for x in ex})
        sal.append({**f, 'semanas': sem, 'n': n, 'videos': len(ex), 'fase': fase(sem, n), 'top': sorted(ex, key=lambda x: -x[2])[:3]})
    return sal


def juegos(E):
    """Entradas nuevas en lo mas jugado de Steam y Roblox respecto a lo guardado; titulares de memes."""
    l = []
    try:
        r = json.loads(web('https://api.steampowered.com/ISteamChartsService/GetMostPlayedGames/v1/'))['response']['ranks']
        for x in [x for x in r if x['last_week_rank'] == -1][:5]:
            d = json.loads(web(f'https://store.steampowered.com/api/appdetails?appids={x["appid"]}&filters=basic&l=english'))[str(x['appid'])]
            l.append(f'- Steam, nuevo esta semana: {d.get("data", {}).get("name", x["appid"])} (puesto {x["rank"]}, pico {x["peak_in_game"]:,})')
    except Exception as e:
        l.append(f'- Steam no respondio ({type(e).__name__})')
    try:
        r = json.loads(web('https://apis.roblox.com/explore-api/v1/get-sorts?sessionId=radar&device=computer&country=us'))['sorts']
        ahora = {str(g['universeId']): [g['name'], g.get('playerCount', 0)] for s in r for g in s.get('games', [])}
        antes = E.get('roblox', {})
        for g, (n, j) in sorted(ahora.items(), key=lambda x: -x[1][1]):
            a = antes.get(g, [n, 0])[1]
            if antes and j >= 20000 and j >= 2 * a:
                l.append(f'- Roblox, se dispara: {n} ({a:,} -> {j:,} jugando)')
        E['roblox'] = {**antes, **ahora}
    except Exception as e:
        l.append(f'- Roblox no respondio ({type(e).__name__})')
    try:
        x = web('https://knowyourmeme.com/newsfeed.rss').decode(errors='replace')
        l += [f'- Meme: {html.unescape(t)}' for t in re.findall(r'<item>.*?<title>(.*?)</title>', x, re.S)[:12]]
    except Exception as e:
        l.append(f'- Know Your Meme no respondio ({type(e).__name__})')
    return l


def informe(E, formatos, extra):
    D = despegues(E)
    nuevos = [d for d in D if d['id'] not in E['avisados'] or E['avisados'][d['id']] == HOY.isoformat()]
    l = [f'# Radar de tendencias, {HOY.isoformat()}', '',
         f'Gasto: {GASTO["busquedas"]} busquedas, {GASTO["unidades"]} unidades, {GASTO["errores"]} errores. Canales vigilados: {len(E["canales"])}. Despegando ahora: {len(D)}.', '',
         '## Formatos vigilados (canales distintos con un Short de 1 M, 6 ultimas semanas, la ultima es esta)', '']
    for f in sorted(vigilados(E, formatos), key=lambda f: -sum(f['semanas'][-2:])):
        l.append(f'- **{f["nombre"]}**: {f["fase"]}. {f["semanas"]}, {f["n"]} canales, {f["videos"]} Shorts. ' +
                 ' | '.join(f'{x[2] / 1e6:.1f}M {x[3][:60]} ({x[4]})' for x in f['top']))
    solos = [d for d in D if d['maduros'] >= 5 and d['aciertos'] >= CFG['acierto_solo'] * d['maduros']]
    for d in solos:
        E['solos'].setdefault(d['id'], HOY.isoformat())
    hoy = [d for d in solos if E['solos'][d['id']] == HOY.isoformat()]
    fila = lambda d, n: (f'- {d["n"][:30]} ({d["alta"]}, {d["pais"] or "?"}, {d["subs"] // 1000}K) | {d["primero"][5:]} | {d["aciertos"]}/{d["maduros"]} | ' +
                         ' | '.join(f'{v / 1e6:.1f}M {t} ({i})' for v, t, i in d['top'][:n]))
    l += ['', f'## Aciertan casi siempre, nuevos hoy ({len(hoy)}): mirar si alguien mas hace ese formato', '',
          'canal (alta, pais, subs) | primer exito | Shorts de 1 M / ultimos 10 Shorts con 2 dias o mas | sus mejores titulos', '']
    l += [fila(d, 4) for d in hoy]
    l += ['', f'## Aciertan casi siempre, ya vistos otros dias ({len(solos) - len(hoy)})', '']
    l += [fila(d, 1) for d in solos if d not in hoy]
    nuevos = sorted((d for d in nuevos if d not in solos), key=lambda d: -d['aciertos'] / max(d['maduros'], 1))
    l += ['', f'## Despegan y no habian salido antes ({len(nuevos)}, los {CFG["max_lista"]} que mas aciertan)', '']
    l += [fila(d, 2) for d in nuevos[:CFG['max_lista']]]
    for d in D:
        E['avisados'].setdefault(d['id'], HOY.isoformat())
    return '\n'.join(l + ['', '## Juegos y memes', ''] + extra) + '\n'


# ---------- ordenes ----------

def cargar(carpeta):
    r = os.path.join(carpeta, 'estado.json.gz')
    E = json.load(gzip.open(r, 'rt', encoding='utf-8')) if os.path.exists(r) else {}
    return {'canales': {}, 'videos': {}, 'avisados': {}, 'solos': {}, **E}


def leer_formatos(carpeta):
    r = os.path.join(carpeta, 'formatos.json')
    return json.load(open(r if os.path.exists(r) else os.path.join(AQUI, 'formatos.json'), encoding='utf-8'))


def guardar(carpeta, E, md):
    with gzip.open(os.path.join(carpeta, 'estado.json.gz'), 'wt', encoding='utf-8') as f:
        json.dump(E, f, ensure_ascii=False)
    open(os.path.join(carpeta, 'hoy.md'), 'w', encoding='utf-8').write(md)
    print(md)


def barrer(carpeta):
    E = cargar(carpeta)
    # el cron de GitHub llega hasta 8 h tarde y puede caer despues de uno lanzado a mano: el 1/1/2027 fueron 8.083 unidades
    dia_cuota = (AHORA - dt.timedelta(hours=8)).date().isoformat()  # la cuota se repone a las 08:00 UTC
    if E.get('barrido') == dia_cuota:
        return print('el barrido de hoy ya esta hecho')
    E['barrido'] = dia_cuota
    vistos, lista = barrido(), populares()
    F = fichas(vistos + lista + list(E['canales']))
    # de la lista por paises, solo canales jovenes que ya puedan tener 3 Shorts de 1 M: son miles y mirar cada uno cuesta 2 unidades
    joven = (HOY - dt.timedelta(days=CFG['dias_joven'])).isoformat()
    vistos += [c for c in lista if c in F and F[c]['vistas'] >= 3 * MILLON and (F[c]['alta'] >= joven or F[c]['hechos'] <= CFG['videos_joven'])]
    # pequenos; los conocidos se siguen mirando 60 dias desde su ultimo exito, primero los que lo tienen mas reciente
    ultimo = collections.defaultdict(str)
    for c, f, v, t in E['videos'].values():
        if v >= MILLON:
            ultimo[c] = max(ultimo[c], f)
    vivos = sorted((c for c in E['canales'] if ultimo[c] >= (HOY - dt.timedelta(days=60)).isoformat()), key=ultimo.get, reverse=True)
    print('de la busqueda y las listas:', len(set(vistos)), '| conocidos:', len(vivos))
    mirar = [c for c in dict.fromkeys([d['id'] for d in despegues(E)] + vistos + vivos) if c in F and F[c]['subs'] <= CFG['max_subs']][:CFG['max_canales']]
    # los ya conocidos, un dia si y otro no: las 10.000 unidades del dia son de todos los canales
    hoy = [c for c in mirar if c not in E['canales'] or (ord(c[-2]) + HOY.toordinal()) % 2]
    nuevos = cortos(hoy, set(E['canales']))
    E['canales'] = {c: F[c] for c in mirar}
    limite = (HOY - dt.timedelta(days=90)).isoformat()
    E['videos'] = {i: v for i, v in {**E['videos'], **nuevos}.items() if v[1] >= limite and (v[0] in E['canales'] or v[2] >= MILLON)}  # los exitos se guardan siempre: cuentan para los formatos
    E['extra'] = juegos(E)
    guardar(carpeta, E, informe(E, leer_formatos(carpeta), E['extra']))


def hoja(carpeta, ids):
    import io
    from PIL import Image, ImageDraw
    E, W, H = cargar(carpeta), 270, 480
    ids = [i for i in ids.split(',') if re.fullmatch(r'[\w-]{11}', i)][:24]
    lienzo = Image.new('RGB', (6 * W, -(-len(ids) // 6) * (H + 24)), 'white')
    for k, i in enumerate(ids):
        x, y = k % 6 * W, k // 6 * (H + 24)
        for n in ('oar2', 'hqdefault'):  # oar2 = portada vertical del Short
            try:
                im = Image.open(io.BytesIO(web(f'https://i.ytimg.com/vi/{i}/{n}.jpg'))).convert('RGB')
                im.thumbnail((W, H))
                lienzo.paste(im, (x, y + 24))
                break
            except Exception:
                continue
        v = E['videos'].get(i)
        ImageDraw.Draw(lienzo).text((x + 4, y + 6), i + (f'  {v[2] / 1e6:.1f}M {v[1]}' if v else ''), fill='black')
    lienzo.save(os.path.join(carpeta, 'hoja.jpg'), quality=82)


def buscar(carpeta, consultas):
    desde = (AHORA - dt.timedelta(days=30)).strftime('%Y-%m-%dT%H:%M:%SZ')
    l = ['# Quien mas lo hace (ultimos 30 dias, por vistas)']
    for q in consultas.split('|'):
        r = api('search', part='snippet', type='video', q=q, order='viewCount', videoDuration='short', maxResults=50, publishedAfter=desde)
        vs = [v for x in trozos(i['id']['videoId'] for i in r['items']) for v in api('videos', part='snippet,statistics', id=x, maxResults=50)['items']]
        por = collections.defaultdict(list)
        for v in vs:
            por[v['snippet']['channelTitle']].append((int(v['statistics'].get('viewCount', 0)), html.unescape(v['snippet']['title'])[:90], v['id']))
        l += ['', f'## {q}: {len(vs)} videos, {len(por)} canales, {sum(max(x)[0] >= MILLON for x in por.values())} con 1 M', '']
        l += [f'- {c[:30]}: {len(x)} | {max(x)[0] / 1e6:.2f}M {max(x)[1]} ({max(x)[2]})' for c, x in sorted(por.items(), key=lambda z: -max(z[1])[0])[:20]]
    md = '\n'.join(l) + '\n'
    open(os.path.join(carpeta, 'buscar.md'), 'w', encoding='utf-8').write(md)
    print(md)


def formatos(carpeta, texto):
    F = json.loads(texto)
    for f in F:
        re.compile(f['patron'])
    json.dump(F, open(os.path.join(carpeta, 'formatos.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    E = cargar(carpeta)
    guardar(carpeta, E, informe(E, F, E.get('extra', [])))


if __name__ == '__main__':
    {'barrer': barrer, 'hoja': hoja, 'buscar': buscar, 'formatos': formatos}[sys.argv[1]](*sys.argv[2:])
