"""Prueba (temporal): que devuelve cada fuente gratis. Solo datos publicos."""
import json, os, re, sys, gzip, datetime as dt, urllib.request, urllib.parse, urllib.error
from concurrent.futures import ThreadPoolExecutor
K = os.environ['YT_API_KEY']; H = ThreadPoolExecutor(8); G = {'search': 0, 'resto': 0}
def api(r, **p):
    G['search' if r == 'search' else 'resto'] += 1
    try: return json.load(urllib.request.urlopen(f'https://www.googleapis.com/youtube/v3/{r}?' + urllib.parse.urlencode({**p, 'key': K}), timeout=30))
    except urllib.error.HTTPError as e: return {'items': [], 'error': e.read()[:300].decode(errors='replace')}
def seg(s):
    m = re.match(r'P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?', s or ''); d, h, mi, s = (int(x or 0) for x in m.groups()) if m else (0,)*4
    return d*86400 + h*3600 + mi*60 + s
def web(u, ua='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/131 Safari/537.36', datos=None):
    try:
        r = urllib.request.urlopen(urllib.request.Request(u, data=datos, headers={'User-Agent': ua, 'Accept-Language': 'en-US,en;q=0.9'}), timeout=20)
        b = r.read(); return {'ok': r.status, 'n': len(b), 'texto': b[:4000].decode(errors='replace')}
    except Exception as e: return {'error': str(e)[:200]}
P = json.load(open('radar/pedido.json')); S = {'busquedas': [], 'videos': {}, 'canales': {}, 'fuentes': {}}
for b in P['buscar']:
    p = {'part': 'snippet', 'type': 'video', 'maxResults': 50, 'order': 'viewCount', **b}; r = api('search', **p)
    S['busquedas'].append({**b, 'ids': [i['id']['videoId'] for i in r.get('items', [])], 'sig': r.get('nextPageToken'), 'error': r.get('error')})
ids = list(dict.fromkeys(i for b in S['busquedas'] for i in b['ids']))
for r in H.map(lambda x: api('videos', part='snippet,statistics,contentDetails', id=x, maxResults=50), [','.join(ids[k:k+50]) for k in range(0, len(ids), 50)]):
    for v in r.get('items', []):
        s, t = v['snippet'], v.get('statistics', {})
        S['videos'][v['id']] = {'t': s['title'], 'c': s['channelId'], 'cn': s['channelTitle'], 'f': s['publishedAt'], 'd': seg(v['contentDetails'].get('duration')), 'v': int(t.get('viewCount', 0)), 'l': int(t.get('likeCount', 0)), 'k': int(t.get('commentCount', 0)), 'desc': s.get('description', '')[:300], 'tg': s.get('tags', [])[:15], 'cat': s.get('categoryId'), 'lang': s.get('defaultAudioLanguage') or s.get('defaultLanguage')}
cs = list({v['c'] for v in S['videos'].values()})
for r in H.map(lambda x: api('channels', part='snippet,statistics', id=x, maxResults=50), [','.join(cs[k:k+50]) for k in range(0, len(cs), 50)]):
    for c in r.get('items', []):
        t = c.get('statistics', {}); S['canales'][c['id']] = {'n': c['snippet']['title'], 'h': c['snippet'].get('customUrl'), 'pais': c['snippet'].get('country'), 'alta': c['snippet']['publishedAt'][:10], 'subs': int(t.get('subscriberCount', 0)), 'vistas': int(t.get('viewCount', 0)), 'nv': int(t.get('videoCount', 0))}
if P.get('listas_max_subs'):
    pq = [c for c, i in S['canales'].items() if i['subs'] <= P['listas_max_subs']]
    ls = dict(zip(pq, H.map(lambda c: [i['contentDetails']['videoId'] for i in api('playlistItems', part='contentDetails', playlistId='UUSH' + c[2:], maxResults=50).get('items', [])], pq)))
    S['listas'] = ls; todos = list(dict.fromkeys(i for l in ls.values() for i in l)); S['cortos'] = {}
    for r in H.map(lambda x: api('videos', part='snippet,statistics', id=x, maxResults=50), [','.join(todos[k:k+50]) for k in range(0, len(todos), 50)]):
        for v in r.get('items', []): S['cortos'][v['id']] = [v['snippet']['channelId'], v['snippet']['publishedAt'][:16], int(v.get('statistics', {}).get('viewCount', 0)), v['snippet']['title']]
S['fuentes'] = dict(zip(P.get('fuentes', {}), H.map(web, P.get('fuentes', {}).values())))
S['gasto'] = G; os.makedirs('radar/datos', exist_ok=True)
json.dump(S, gzip.open(f"radar/datos/{P['salida']}.json.gz", 'wt'), ensure_ascii=False); print(G, len(S['videos']), len(S['canales']))
for b in S['busquedas']: print(b.get('q'), b.get('videoCategoryId'), len(b['ids']), (b['error'] or '')[:200])
for n, f in S['fuentes'].items(): print(n, f.get('ok'), f.get('n'), f.get('error'))
