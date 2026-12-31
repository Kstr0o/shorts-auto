"""Busca canales de videos largos en ingles con menos de 3 meses y mediana alta de vistas. Solo datos publicos.
python3 nichos_largos/buscar.py "consulta|consulta..." salida.json   (1 busqueda de cuota por consulta)"""
import datetime as dt, json, os, statistics, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'radar'))
from radar import AHORA, GASTO, HILOS, api, fichas, segundos, trozos

desde = (AHORA - dt.timedelta(days=30)).strftime('%Y-%m-%dT%H:%M:%SZ')
corte = (AHORA - dt.timedelta(days=92)).strftime('%Y-%m-%d')
visto = {}
for n, q in enumerate(sys.argv[1].split('|')):
    r = api('search', part='snippet', type='video', order='viewCount', maxResults=50, q=q, publishedAfter=desde,
            videoDuration='long' if n % 2 else 'medium', relevanceLanguage='en', regionCode='US')
    for i in r['items']:
        visto.setdefault(i['snippet']['channelId'], set()).add(q)
F = {c: f for c, f in fichas(visto).items() if f['alta'] >= corte}
print(len(visto), 'canales,', len(F), 'nuevos')
listas = dict(zip(F, HILOS.map(lambda c: [i['contentDetails']['videoId'] for i in api(
    'playlistItems', part='contentDetails', playlistId='UULF' + c[2:], maxResults=50)['items']], F)))
V = {}
for r in HILOS.map(lambda x: api('videos', part='snippet,statistics,contentDetails', id=x, maxResults=50), trozos(i for l in listas.values() for i in l)):
    for v in r['items']:
        V[v['id']] = {'id': v['id'], 'f': v['snippet']['publishedAt'], 't': v['snippet']['title'], 'v': int(v['statistics'].get('viewCount', 0)),
                      's': segundos(v['contentDetails'].get('duration')), 'l': v['snippet'].get('defaultAudioLanguage', '')}
sal = []
ayer = (AHORA - dt.timedelta(days=2)).strftime('%Y-%m-%dT%H:%M:%SZ')
for c, f in F.items():
    vs = [V[i] for i in listas[c] if i in V]
    m = [v['v'] for v in vs if v['f'] < ayer]
    if m:
        sal.append({'c': c, **f, 'q': sorted(visto[c]), 'mediana': statistics.median(m), 'maduros': len(m), 'videos': vs})
sal.sort(key=lambda x: -x['mediana'])
json.dump({'gasto': dict(GASTO), 'canales': sal}, open(sys.argv[2], 'w'), ensure_ascii=False)
print(dict(GASTO), len(sal))
