# Numeros de Dos Mil Cabezones y ultimos Shorts de los rivales. Solo lee (~4 unidades por canal). Lo lanza mil_subir.yml con "video": "" en mil/subir.json.
import os, re, datetime as dt
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
RIVALES = ['@Milcontra1k', '@ChoquedeMil', '@milcontramiles']
c = Credentials(None, refresh_token=os.environ['YT_TOKEN_CABEZONES'], client_id=os.environ['YT_CLIENT_ID'], client_secret=os.environ['YT_CLIENT_SECRET'], token_uri='https://oauth2.googleapis.com/token')
yt, ya = build('youtube', 'v3', credentials=c), build('youtubeAnalytics', 'v2', credentials=c)
def videos(**q):
    k = yt.channels().list(part='contentDetails,statistics,snippet', **q).execute()['items'][0]
    ids = [i['contentDetails']['videoId'] for i in yt.playlistItems().list(part='contentDetails', playlistId=k['contentDetails']['relatedPlaylists']['uploads'], maxResults=50).execute()['items']]
    print('\n##', k['snippet']['title'], {x: k['statistics'].get(x) for x in ('subscriberCount', 'viewCount', 'videoCount')})
    return yt.videos().list(part='snippet,status,statistics,contentDetails', id=','.join(ids)).execute()['items']
def informe(titulo, **q):
    try: r = ya.reports().query(ids='channel==MINE', startDate='2026-12-31', endDate=dt.date.today().isoformat(), **q).execute(); print('\n#', titulo, [h['name'] for h in r['columnHeaders']]); [print('  ', f) for f in r.get('rows', [])]; return r.get('rows', [])
    except Exception as e: print('\n#', titulo, 'sin datos:', str(e)[:200]); return []
for v in videos(mine=True): s = v['statistics']; print('  ', v['id'], v['status']['privacyStatus'], v['status'].get('publishAt') or v['snippet']['publishedAt'], s.get('viewCount'), 'vistas', s.get('likeCount'), 'likes', s.get('commentCount'), 'com', v['contentDetails']['duration'], v['snippet']['title'][:70])
r = informe('por video', metrics='views,engagedViews,averageViewDuration,averageViewPercentage,subscribersGained,shares', dimensions='video', sort='-views', maxResults=50)
informe('origen', metrics='views', dimensions='insightTrafficSourceType', sort='-views'); informe('paises', metrics='views', dimensions='country', sort='-views', maxResults=8)
for f in r[:4]: informe('retencion ' + f[0], metrics='audienceWatchRatio,relativeRetentionPerformance', dimensions='elapsedVideoTimeRatio', filters='video==' + f[0])
for q in RIVALES:
    for v in sorted(videos(forHandle=q), key=lambda v: -int(v['statistics'].get('viewCount', 0))): print('  ', v['statistics'].get('viewCount'), v['snippet']['publishedAt'][:10], v['contentDetails']['duration'], v['id'], re.sub(r'\s+', ' ', v['snippet']['title'])[:90])
