# TEMPORAL: lista de lo mas popular por pais (1 unidad, sin gastar busquedas) contra el barrido por busqueda
import sys, json, gzip, re, itertools
sys.argv = ['x']; sys.path.insert(0, 'radar')
import radar as R
PAISES = 'US GB CA AU DE FR IT ES MX AR CO BR PT IN PK ID PH VN TH JP KR TR PL NL SE RO SA EG ZA RU'.split()
CATS = '1 2 15 17 20 22 23 24 25 26 27 28'.split()
def lista(pc):
    p, c = pc; sal = []; tok = {}
    for n in range(4):
        r = R.api('videos', part='snippet,statistics,contentDetails', chart='mostPopular', regionCode=p, videoCategoryId=c, maxResults=50, **tok)
        for v in r['items']:
            s = v['snippet']; sal.append([p, c, n, v['id'], s['channelId'], s['publishedAt'], v['contentDetails'].get('duration', ''), int(v['statistics'].get('viewCount', 0)), s['title']])
        if not r.get('nextPageToken'): break
        tok = {'pageToken': r['nextPageToken']}
    return sal
L = [x for l in R.HILOS.map(lista, itertools.product(PAISES, CATS)) for x in l]
json.dump(L, gzip.open('radar/datos/lista.json.gz', 'wt'))
print(len(L), R.GASTO)
