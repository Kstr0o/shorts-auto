"""Curva de retencion (100 puntos) de todos los Shorts con 100 vistas o mas de cada canal. Solo lectura (YouTube Analytics)."""
import datetime as dt, json, os, sys
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, 'motor'); sys.path.insert(0, 'clipper')
import podcasts_config
podcasts_config.cargar('../podcasts-nube')
import estadisticas as e
from googleapiclient.discovery import build


def canal(c):
    cred = e.credenciales(c)
    if not cred: return c, {'error': 'sin permiso'}
    _, vs = e.videos_del_canal(build('youtube', 'v3', credentials=cred, cache_discovery=False))
    hoy = dt.date.today().isoformat()
    base = dict(ids='channel==MINE', startDate='2026-11-01', endDate=hoy)
    def q(**k):
        # un cliente por consulta: httplib2 no admite varios hilos
        ya = build('youtubeAnalytics', 'v2', credentials=e.credenciales(c), cache_discovery=False)
        try: return e.tabla(ya.reports().query(**base, **k).execute(num_retries=3))
        except Exception as x: return {'error': str(x)[:200]}
    m = q(metrics='views,engagedViews,averageViewPercentage,averageViewDuration', dimensions='video', sort='-views', maxResults=200)
    if not isinstance(m, list): return c, m
    m = {x['video']: x for x in m if x['views'] >= 100 and x['video'] in vs and e.segundos(vs[x['video']]['duracion']) <= 180}
    def uno(i):
        r = q(metrics='audienceWatchRatio,relativeRetentionPerformance,startedWatching,stoppedWatching', dimensions='elapsedVideoTimeRatio', filters=f'video=={i}')
        v = vs[i]
        return i, {'titulo': v['titulo'], 'publicado': v['publicado'], 'dur': e.segundos(v['duracion']), **m[i],
                   'curva': [[x['elapsedVideoTimeRatio'], round(x['audienceWatchRatio'], 4), x.get('relativeRetentionPerformance'), x.get('startedWatching'), x.get('stoppedWatching')] for x in r]
                   if isinstance(r, list) else r}
    with ThreadPoolExecutor(3) as p: return c, dict(p.map(uno, m))


with ThreadPoolExecutor(8) as p:
    R = dict(p.map(canal, ['TONI_ES', 'TONI_EN', 'YSI_ES', 'YSI_EN', 'ING_EN', 'ING_ES', 'ROBLOX', 'MINECRAFT']))
json.dump(R, open('estudio-retencion/curvas.json', 'w'), ensure_ascii=False)
print({c: (len(v), v.get('error')) for c, v in R.items()})
