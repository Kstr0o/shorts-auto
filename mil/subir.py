# Sube a Dos Mil Cabezones el video de mil/subir.json (lo lanza mil_subir.yml). Antes comprueba que el permiso es de ese canal.
import glob, json, os, sys
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQ + '/../clipper', AQ + '/../motor']
import podcasts_config, subir
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
CANAL = 'UCDThK-iZ4qcT-F5aXOkILWw'; P = json.load(open(AQ + '/subir.json')); podcasts_config.cargar('pn')
yt = build('youtube', 'v3', credentials=Credentials(None, refresh_token=os.environ['YT_TOKEN_CABEZONES'], client_id=os.environ['YT_CLIENT_ID'], client_secret=os.environ['YT_CLIENT_SECRET'], token_uri='https://oauth2.googleapis.com/token'))
c = yt.channels().list(part='snippet,statistics', mine=True).execute()['items'][0]; print('canal:', c['snippet']['title'], c['id'], c['statistics'])
if c['id'] != CANAL: sys.exit('el permiso es de otro canal: no subo nada')
if P['video']:
    v = AQ + '/v.mp4'; open(v, 'wb').write(b''.join(open(f, 'rb').read() for f in sorted(glob.glob(f"{AQ}/listo/{P['video']}.mp4.*")))); subir.subir(v, f"{AQ}/{P['video']}/ficha.json", 'CABEZONES', P['hora'])
