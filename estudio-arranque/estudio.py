"""Se quedan mas segun pasan las horas? Solo lectura (YouTube Analytics). Por Short: vistas y vistas que se quedan
(engagedViews) por dia, y el primer dia frente a los siguientes por pais, origen y suscrito o no."""
import datetime as dt, json, os, sys
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, 'motor'); sys.path.insert(0, 'clipper')
import podcasts_config
podcasts_config.cargar('../podcasts-nube')
import estadisticas as e
from googleapiclient.discovery import build
M = 'views,engagedViews'


def canal(c):
    cred = e.credenciales(c)
    if not cred: return c, {'error': 'sin permiso'}
    ya = build('youtubeAnalytics', 'v2', credentials=cred, cache_discovery=False)
    _, vs = e.videos_del_canal(build('youtube', 'v3', credentials=cred, cache_discovery=False))
    hoy = dt.date.today().isoformat(); sal = {}
    def q(**k):
        try: return e.tabla(ya.reports().query(ids='channel==MINE', **k).execute())
        except Exception as x: return {'error': str(x)[:200]}
    l = [(i, v) for i, v in vs.items() if v['privacidad'] == 'public' and v['vistas_publicas'] >= 300 and e.segundos(v['duracion']) <= 180]
    l.sort(key=lambda x: x[1]['programado'] or x[1]['publicado'], reverse=True)
    for i, v in l[:40]:
        # dia 0 en hora del Pacifico, que es la que usa Analytics
        d0 = (dt.datetime.fromisoformat(v['publicado'].replace('Z', '+00:00')) - dt.timedelta(hours=8)).date()
        d1 = (d0 + dt.timedelta(days=1)).isoformat(); d0 = d0.isoformat(); f = f'video=={i}'
        r = {'titulo': v['titulo'], 'publicado': v['publicado'], 'dur': e.segundos(v['duracion']), 'vistas': v['vistas_publicas']}
        r['dias'] = q(startDate=d0, endDate=hoy, metrics=M + ',averageViewPercentage', dimensions='day', sort='day', filters=f)
        for n, dim in (('pais', 'country'), ('origen', 'insightTrafficSourceType'), ('sub', 'subscribedStatus')):
            r[n + '_0'] = q(startDate=d0, endDate=d0, metrics=M, dimensions=dim, sort='-views', filters=f, **({'maxResults': 25} if n == 'pais' else {}))
            if d1 <= hoy: r[n + '_1'] = q(startDate=d1, endDate=hoy, metrics=M, dimensions=dim, sort='-views', filters=f, **({'maxResults': 25} if n == 'pais' else {}))
        sal[i] = r
    return c, sal


with ThreadPoolExecutor(8) as p:
    R = dict(p.map(canal, ['TONI_ES', 'TONI_EN', 'YSI_ES', 'YSI_EN', 'ING_EN', 'ING_ES', 'ROBLOX', 'MINECRAFT']))
json.dump(R, open('estudio-arranque/datos.json', 'w'), ensure_ascii=False)
print({c: len(v) for c, v in R.items()})
