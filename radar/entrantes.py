"""Prueba (no se fusiona): le va mejor a quien entra pronto en un formato? Muestra por FECHA (no por vistas) de cada formato, semana a semana."""
import json, sys, os, gzip, datetime as dt, statistics as st
sys.path.insert(0, 'radar'); import radar
D = dt.date.fromisoformat; S = {'formatos': {}}
FORM = {'becomes a secret': ('"becomes a secret"', 'en', '2026-10-12'), 'what if you built a': ('"what if you built a"', 'en', '2026-11-02'), 'in this town': ('"in this town"', 'en', '2026-08-31'), 'ghibli village': ('ghibli village', 'en', '2026-08-31')}
def busca(q, idioma, a, b, orden):
    r = radar.api('search', part='snippet', type='video', q=q, order=orden, videoDuration='short', maxResults=50, relevanceLanguage=idioma, publishedAfter=f'{a}T00:00:00Z', publishedBefore=f'{b}T00:00:00Z')
    return [i['id']['videoId'] for i in r['items']]
def datos(ids):
    sal = {}
    for r in radar.HILOS.map(lambda x: radar.api('videos', part='snippet,statistics', id=x, maxResults=50), radar.trozos(ids)):
        for v in r['items']: sal[v['id']] = [v['snippet']['channelId'], v['snippet']['channelTitle'], v['snippet']['publishedAt'][:10], int(v['statistics'].get('viewCount', 0)), v['snippet']['title']]
    return sal
for n, (q, l, ini) in FORM.items():
    S['formatos'][n] = []
    a = D(ini); paso = 14 if n in ('in this town', 'ghibli village') else 7
    while a < dt.date(2026, 12, 22):
        b = a + dt.timedelta(days=paso); S['formatos'][n].append([a.isoformat(), datos(busca(q, l, a, b, 'date'))]); a = b
cs = {v[0] for f in S['formatos'].values() for _, d in f for v in d.values()}
S['canales'] = radar.fichas(cs); S['gasto'] = dict(radar.GASTO); print(S['gasto'])
json.dump(S, gzip.open('radar/datos/entrantes.json.gz', 'wt'), ensure_ascii=False)
for n, f in S['formatos'].items():
    print(n)
    for a, d in f:
        w = [v[3] for v in d.values()]; print('  ', a, len(w), 'mediana', int(st.median(w or [0])), '>=100K', sum(x >= 1e5 for x in w), '>=1M', sum(x >= 1e6 for x in w))
