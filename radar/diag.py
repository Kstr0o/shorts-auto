# TEMPORAL: por que el barrido no caza @nichtauflegen
import sys, json, re, datetime as dt
sys.argv = ['x']
sys.path.insert(0, 'radar')
import radar as R
c = R.api('channels', part='id,snippet,statistics', forHandle='nichtauflegen')['items'][0]
cid = c['id']; print(cid, c['snippet']['title'], c['snippet'].get('country'), c['statistics'])
ids = [i['contentDetails']['videoId'] for i in R.api('playlistItems', part='contentDetails', playlistId='UUSH' + cid[2:], maxResults=50)['items']]
for v in R.api('videos', part='snippet,statistics,contentDetails', id=','.join(ids[:50]))['items']:
    s = v['snippet']; print(v['id'], s['publishedAt'], s['categoryId'], s.get('defaultLanguage'), s.get('defaultAudioLanguage'), v['contentDetails']['duration'], v['statistics'].get('viewCount'), s['title'][:70])
desde = (R.AHORA - dt.timedelta(days=5)).strftime('%Y-%m-%dT%H:%M:%SZ')
def s(nombre, **p):
    it = R.api('search', **{'part': 'snippet', 'type': 'video', 'order': 'viewCount', 'videoDuration': 'short', 'maxResults': 50, 'publishedAfter': desde, 'regionCode': 'DE', 'relevanceLanguage': 'de', **p})['items']
    vs = R.api('videos', part='snippet,statistics', id=','.join(i['id']['videoId'] for i in it))['items'] if it else []
    L = [(v['snippet'].get('defaultAudioLanguage') or '?')[:2] for v in vs]
    vis = [int(v['statistics'].get('viewCount', 0)) for v in vs]
    print('\n##', nombre, len(it), 'idiomas', {k: L.count(k) for k in set(L)}, 'esta:', any(i['snippet']['channelId'] == cid for i in it), 'vistas', (max(vis), min(vis)) if vis else '')
    for v in vs[:50:7]: print('  ', v['statistics'].get('viewCount'), v['snippet'].get('defaultAudioLanguage'), v['snippet']['categoryId'], v['snippet']['title'][:70])
s('cat 24 de', videoCategoryId='24')
s('cat 22 de', videoCategoryId='22')
s('palabras der|die|das|und|ist', q='der|die|das|und|ist')
s('palabras + cat 24', q='der|die|das|und|ist', videoCategoryId='24')
s('deutsch', q='deutsch')
print('\nchart'); 
for k in ('24', '1', '22'):
    it = R.api('videos', part='snippet,statistics', chart='mostPopular', regionCode='DE', videoCategoryId=k, maxResults=50)['items']
    print(k, len(it), [v['snippet']['title'][:30] for v in it[:5]])
print(R.GASTO)
