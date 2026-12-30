"""Prueba (no se fusiona): le va mejor a quien entra pronto en un formato? Muestra por FECHA (no por vistas) de cada formato, semana a semana."""
import json, sys, os, gzip, datetime as dt, statistics as st
sys.path.insert(0, 'radar'); import radar
D = dt.date.fromisoformat; S = {'formatos': {}, 'huecos': {}}
FORM = {'becomes a secret': ('"becomes a secret"', 'en', '2026-10-12'), 'what if you built a': ('"what if you built a"', 'en', '2026-11-02'), 'in this town': ('"in this town"', 'en', '2026-08-31'), 'ghibli village': ('ghibli village', 'en', '2026-08-31')}
HUECO = {'es que harias': ('qué harías animación emergencia', 'es'), 'es que harias 2': ('¿qué harías tú? te quedas o sales', 'es'), 'en what would you do': ('what would you do animation emergency', 'en'), 'en stay or run': ('would you stay or run animation what would you do', 'en'),
         'en strongest': ('whose bite is strongest animation test', 'en'), 'es fuerza': ('qué animal tiene más fuerza prueba animación', 'es'), 'en million players': ('1,000,000 minecraft players simulation', 'en'), 'es construir': ('¿por qué construir encima de? animación 3d', 'es'), 'en why build': ('why would you build on top of 3d animation', 'en')}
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
for n, (q, l) in HUECO.items(): S['huecos'][n] = datos(busca(q, l, radar.HOY - dt.timedelta(days=21), radar.HOY + dt.timedelta(days=1), 'viewCount'))
cs = {v[0] for f in S['formatos'].values() for _, d in f for v in d.values()} | {v[0] for d in S['huecos'].values() for v in d.values()}
S['canales'] = radar.fichas(cs); S['gasto'] = dict(radar.GASTO); print(S['gasto'])
json.dump(S, gzip.open('radar/datos/entrantes.json.gz', 'wt'), ensure_ascii=False)
for n, f in S['formatos'].items():
    print(n)
    for a, d in f:
        w = [v[3] for v in d.values()]; print('  ', a, len(w), 'mediana', int(st.median(w or [0])), '>=100K', sum(x >= 1e5 for x in w), '>=1M', sum(x >= 1e6 for x in w))
