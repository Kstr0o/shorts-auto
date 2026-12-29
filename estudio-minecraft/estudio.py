"""Canales de historias de Minecraft: busca, saca todos sus videos recientes y los guarda en datos.json. Solo datos publicos (YT_API_KEY)."""
import os, re, json, html, datetime as dt
from googleapiclient.discovery import build
Y = build('youtube', 'v3', developerKey=os.environ['YT_API_KEY'], cache_discovery=False); P = json.load(open('estudio-minecraft/pedido.json')); U = [0]; hoy = dt.datetime.now(dt.timezone.utc)
def seg(s): m = re.match(r'P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?', s or ''); d, h, mi, s = (int(x or 0) for x in m.groups()); return d * 86400 + h * 3600 + mi * 60 + s
C = {}
for h in P['canales']:
    try:
        r = Y.channels().list(part='id', forHandle=h).execute(); U[0] += 1
        for c in r.get('items', []): C.setdefault(c['id'], []).append('conocido')
        if not r.get('items'): print('sin canal', h)
    except Exception as e: print(h, str(e)[:120])
for q, dias in P['busquedas']:
    try:
        r = Y.search().list(part='snippet', q=q, type='video', videoDuration='short', maxResults=50, order='viewCount', relevanceLanguage='en', publishedAfter=(hoy - dt.timedelta(days=dias)).strftime('%Y-%m-%dT%H:%M:%SZ')).execute(); U[0] += 100
        for i in r.get('items', []): C.setdefault(i['snippet']['channelId'], []).append(q)
    except Exception as e: print(q, str(e)[:160]); break
print(len(C), 'canales'); ids = list(C); I = {}
for k in range(0, len(ids), 50):
    for c in Y.channels().list(part='snippet,statistics,contentDetails', id=','.join(ids[k:k + 50]), maxResults=50).execute()['items']:
        s = c['statistics']; I[c['id']] = dict(nombre=c['snippet']['title'], usuario=c['snippet'].get('customUrl'), creado=c['snippet']['publishedAt'][:10], pais=c['snippet'].get('country'), subs=int(s.get('subscriberCount', 0)), vistas=int(s.get('viewCount', 0)), n=int(s.get('videoCount', 0)), lista=c['contentDetails']['relatedPlaylists']['uploads'], por=C[c['id']][:6])
    U[0] += 1
V = {}
for cid, c in I.items():
    pt, v = None, []
    for _ in range(P['paginas']):
        try: r = Y.playlistItems().list(part='contentDetails', playlistId=c['lista'], maxResults=50, pageToken=pt).execute()
        except Exception as e: print(c['nombre'], str(e)[:80]); break
        U[0] += 1; v += [i['contentDetails']['videoId'] for i in r['items']]; pt = r.get('nextPageToken')
        if not pt: break
    V[cid] = v
O = []; todos = [(cid, x) for cid, v in V.items() for x in v]
for k in range(0, len(todos), 50):
    t = dict((x, cid) for cid, x in todos[k:k + 50]); r = Y.videos().list(part='snippet,statistics,contentDetails', id=','.join(t), maxResults=50).execute(); U[0] += 1
    for v in r['items']:
        s = v['statistics']; O.append([v['id'], t[v['id']], html.unescape(v['snippet']['title']), int(s.get('viewCount', 0)), int(s.get('likeCount', 0)), int(s.get('commentCount', 0)), seg(v['contentDetails'].get('duration')), v['snippet']['publishedAt'][:16], v['snippet'].get('description', '')[:220]])
json.dump(dict(fecha=hoy.isoformat(), canales=I, videos=O, unidades=U[0]), open('estudio-minecraft/datos.json', 'w'), ensure_ascii=False); print(len(O), 'videos', U[0], 'unidades')
