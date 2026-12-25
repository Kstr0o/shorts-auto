"""Recoge datos publicos de YouTube para el estudio "por que unos videos se hacen virales y otros no" (API oficial, YT_API_KEY).

Uso (lo lanza estudio_viral.yml al cambiar peticion.json): python3 estudio_viral/recoger.py
peticion.json: {"salida": "nombre", "buscar": [{"nicho","q","idioma","desde","region"}], "canales": {"nicho": ["UC..." o "@handle"]},
                "por_canal": 200, "populares": 50}
- buscar: search.list ordenado por vistas (cubo aparte de 100 llamadas al dia) -> videos y canales candidatos.
- canales: Shorts mas recientes (lista UUSH) y mas vistos (lista UUPS) de cada canal, con vistas, likes, comentarios y fecha.
Deja estudio_viral/datos/<salida>.json.gz
"""
import gzip
import json
import os
import re
import urllib.error
import urllib.parse
import urllib.request

AQUI = os.path.dirname(os.path.abspath(__file__))
CLAVE = os.environ['YT_API_KEY']
gasto = {'search': 0, 'resto': 0}


def api(recurso, **p):
    gasto['search' if recurso == 'search' else 'resto'] += 1
    url = f'https://www.googleapis.com/youtube/v3/{recurso}?' + urllib.parse.urlencode({**p, 'key': CLAVE})
    try:
        return json.load(urllib.request.urlopen(url, timeout=30))
    except urllib.error.HTTPError as e:
        motivo = json.loads(e.read() or b'{}').get('error', {}).get('errors', [{}])[0].get('reason', str(e.code))
        if motivo in ('quotaExceeded', 'rateLimitExceeded'):
            raise SystemExit(f'cuota agotada en {recurso}') if recurso != 'search' else RuntimeError('cuota de busqueda')
        return {'items': [], 'error': motivo}


def segundos(iso):
    m = re.match(r'P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?', iso or '')
    d, h, mi, s = (int(x or 0) for x in m.groups()) if m else (0, 0, 0, 0)
    return d * 86400 + h * 3600 + mi * 60 + s


def videos(ids):
    sal = {}
    ids = list(dict.fromkeys(ids))
    for k in range(0, len(ids), 50):
        r = api('videos', part='snippet,statistics,contentDetails', id=','.join(ids[k:k + 50]), maxResults=50)
        for v in r.get('items', []):
            s, st = v['snippet'], v.get('statistics', {})
            sal[v['id']] = {'t': s['title'], 'c': s['channelId'], 'cn': s['channelTitle'], 'f': s['publishedAt'], 'd': segundos(v['contentDetails'].get('duration')),
                            'v': int(st.get('viewCount', 0)), 'l': int(st.get('likeCount', 0)), 'k': int(st.get('commentCount', 0)),
                            'desc': s.get('description', '')[:300], 'tags': len(s.get('tags', [])), 'cat': s.get('categoryId'),
                            'lang': s.get('defaultAudioLanguage') or s.get('defaultLanguage')}
    return sal


def canales(ids):
    sal = {}
    ids = list(dict.fromkeys(ids))
    por_id = [i for i in ids if i.startswith('UC')]
    lotes = [('id', ','.join(por_id[k:k + 50])) for k in range(0, len(por_id), 50)] + [('forHandle', h) for h in ids if h.startswith('@')]
    for campo, valor in lotes:
        r = api('channels', part='snippet,statistics', **{campo: valor}, maxResults=50)
        for c in r.get('items', []):
            st = c.get('statistics', {})
            sal[c['id']] = {'n': c['snippet']['title'], 'h': c['snippet'].get('customUrl'), 'pais': c['snippet'].get('country'), 'alta': c['snippet']['publishedAt'][:10],
                            'subs': int(st.get('subscriberCount', 0)), 'vistas': int(st.get('viewCount', 0)), 'nv': int(st.get('videoCount', 0)),
                            'desc': c['snippet'].get('description', '')[:200], 'pedido': valor if campo == 'forHandle' else c['id']}
    return sal


def lista(pid, tope):
    ids, pag = [], None
    while len(ids) < tope:
        p = {'part': 'contentDetails', 'playlistId': pid, 'maxResults': 50}
        if pag:
            p['pageToken'] = pag
        r = api('playlistItems', **p)
        ids += [i['contentDetails']['videoId'] for i in r.get('items', [])]
        pag = r.get('nextPageToken')
        if not pag:
            break
    return ids[:tope]


def main():
    pet = json.load(open(os.path.join(AQUI, 'peticion.json'), encoding='utf-8'))
    sal = {'busquedas': [], 'videos': {}, 'canales': {}, 'listas': {}}
    for b in pet.get('buscar', []):
        p = {'part': 'snippet', 'type': 'video', 'q': b['q'], 'order': b.get('orden', 'viewCount'), 'maxResults': 50, 'videoDuration': 'short',
             'publishedAfter': b.get('desde', '2026-09-01') + 'T00:00:00Z', 'relevanceLanguage': b['idioma']}
        if b.get('region'):
            p['regionCode'] = b['region']
        try:
            r = api('search', **p)
        except RuntimeError as e:
            print(e, 'en', b['q'])
            break
        sal['busquedas'].append({**b, 'ids': [i['id']['videoId'] for i in r.get('items', [])], 'error': r.get('error')})
    sal['videos'].update(videos([i for b in sal['busquedas'] for i in b['ids']]))
    sal['canales'].update(canales([v['c'] for v in sal['videos'].values()]))
    pedidos = {n: cs for n, cs in pet.get('canales', {}).items()}
    info = canales([c for cs in pedidos.values() for c in cs])
    sal['canales'].update(info)
    por_pedido = {v['pedido']: k for k, v in info.items()}
    for n, cs in pedidos.items():
        for c in cs:
            cid = por_pedido.get(c)
            if not cid or cid in sal['listas']:
                continue
            rec = lista('UUSH' + cid[2:], pet.get('por_canal', 200))
            pop = lista('UUPS' + cid[2:], pet.get('populares', 50))
            sal['listas'][cid] = {'nicho': n, 'recientes': rec, 'populares': pop}
    sal['videos'].update(videos([i for l in sal['listas'].values() for i in l['recientes'] + l['populares'] if i not in sal['videos']]))
    sal['gasto'] = gasto
    os.makedirs(os.path.join(AQUI, 'datos'), exist_ok=True)
    with gzip.open(os.path.join(AQUI, 'datos', pet['salida'] + '.json.gz'), 'wt', encoding='utf-8') as f:
        json.dump(sal, f, ensure_ascii=False)
    print('gasto', gasto, 'videos', len(sal['videos']), 'canales', len(sal['canales']), 'listas', len(sal['listas']))


if __name__ == '__main__':
    main()
