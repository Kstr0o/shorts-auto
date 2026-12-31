"""Sube a Overworld Untold el video de envio/pedido.json y lo deja programado. Lo ejecuta subir_minecraft.yml.

El repo es publico: el video llega cifrado para envio/cert.pem (openssl cms) y solo Actions tiene la clave.
Para mandar uno (SOLO con el OK escrito del usuario para ese video):
  openssl cms -encrypt -binary -aes-256-cbc -outform DER -in X.mp4 -out historia-golem/envio/video.cms historia-golem/envio/cert.pem
  pedido.json: {"titulo", "descripcion", "publicar_a": "2026-12-31T14:00:00Z"}; subir los dos juntos y quitar video.cms despues.
  Con "sustituye": id se sube aunque ese ya este programado con el mismo titulo y hora; el viejo se deja en privado a mano en Studio.
Con pedido.json = {} solo comprueba a que canal apunta el permiso y como estan sus ultimos videos.
"""
import json
import os
import subprocess
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.join(AQUI, '..', '..')
sys.path[:0] = [os.path.join(RAIZ, 'clipper'), os.path.join(RAIZ, 'motor')]
import podcasts_config
import subir
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

CANAL = 'UCspSnXxecv1Scf2XjEGDgNg'
estado = sys.argv[1]
podcasts_config.cargar(estado)
cred = Credentials(None, refresh_token=os.environ['YT_TOKEN_MINECRAFT'], client_id=os.environ['YT_CLIENT_ID'],
                   client_secret=os.environ['YT_CLIENT_SECRET'], token_uri='https://oauth2.googleapis.com/token',
                   scopes=podcasts_config.SCOPES)  # falla aqui si el permiso guardado no deja subir
yt = build('youtube', 'v3', credentials=cred)
pedido = json.load(open(os.path.join(AQUI, 'pedido.json'), encoding='utf-8'))
try:
    canal = yt.channels().list(part='snippet,contentDetails', mine=True).execute()['items'][0]
    print('canal:', canal['snippet']['title'], '| permiso de subida:', podcasts_config.SCOPES[0] in cred.granted_scopes)
    if canal['id'] != CANAL:
        sys.exit('el permiso no es de Overworld Untold: no subo nada')
except HttpError as e:  # las subidas tienen su propio cupo (100 al dia): sin cuota de lectura se puede subir, con el mismo permiso ya comprobado el 31/12
    if not pedido or 'quotaExceeded' not in str(e):
        raise
    print('sin cuota para comprobar el canal; subo con el permiso de siempre')

if pedido:  # lista de {"video": "envio-x.cms" (en la raiz), "titulo", "descripcion", "publicar_a"}
    clave = os.path.join(os.environ['RUNNER_TEMP'], 'clave.pem')
    open(clave, 'w').write(podcasts_config.descifrar(os.path.join(estado, 'envio_minecraft.enc')))
    for k, p in enumerate(pedido):
        mp4 = os.path.join(os.environ['RUNNER_TEMP'], f'video{k}.mp4')
        subprocess.run(['openssl', 'cms', '-decrypt', '-binary', '-inform', 'DER', '-inkey', clave,
                        '-in', os.path.join(RAIZ, p['video']), '-out', mp4], check=True)
        meta = os.path.join(os.environ['RUNNER_TEMP'], f'meta{k}.json')
        json.dump({**p, 'idioma': 'en', 'categoria': 20}, open(meta, 'w', encoding='utf-8'))
        subir.subir(mp4, meta, 'MINECRAFT', p['publicar_a'])
else:
    lista = canal['contentDetails']['relatedPlaylists']['uploads']
    ids = [i['contentDetails']['videoId'] for i in yt.playlistItems().list(part='contentDetails', playlistId=lista, maxResults=12).execute()['items']]
    for v in yt.videos().list(part='snippet,status,contentDetails,processingDetails', id=','.join(ids)).execute()['items']:
        e = v['status']
        print('video:', v['id'], v['snippet']['title'], '|', e['privacyStatus'], e.get('publishAt'), '|', e['uploadStatus'], e.get('rejectionReason'),
              v['processingDetails']['processingStatus'], '|', v['contentDetails']['duration'], v['contentDetails'].get('regionRestriction'), '|', repr(v['snippet']['description']))
