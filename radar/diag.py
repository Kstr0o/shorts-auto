# TEMPORAL
import sys, re, statistics
sys.argv = ['x']; sys.path.insert(0, 'radar')
import radar as R
ids = 'gDpJDLgzgaY,VHvc1FzTQ8Q,gw1_pWHXyyc,nd2btzTMyPs,HYGDVByyiHI,3Kc4wNlyXMY,GUsC8syq08Y,awkNnu54mf4,JW0TrFb3v0g,p9YTZCNWsVU,qITEN6m2m34,Fre144XN7Bs,jjDUFEonv_c,vfX-26KLD-g'
for v in R.api('videos', part='snippet', id=ids)['items']:
    c = v['snippet']['channelId']
    f = R.fichas([c])[c]
    l = [i['contentDetails']['videoId'] for i in R.api('playlistItems', part='contentDetails', playlistId='UUSH' + c[2:], maxResults=50)['items']]
    vs = R.api('videos', part='snippet,statistics,contentDetails', id=','.join(l))['items']
    print('\n##', f)
    for x in vs[:30]: print('  ', x['snippet']['publishedAt'][:10], R.segundos(x['contentDetails']['duration']), 's', f"{int(x['statistics'].get('viewCount', 0)) / 1e6:.2f}M", x['snippet']['title'][:75])
