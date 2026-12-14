"""Sube un Short a YouTube con la API oficial.

Uso: python3 subir.py salida/ep001_es.mp4 salida/ep001_es.json CANAL
CANAL es el sufijo del secreto con el refresh token, p. ej. TONI_ES -> YT_TOKEN_TONI_ES (canal de clips: CLIPS -> YT_TOKEN_CLIPS)
Variables: YT_CLIENT_ID, YT_CLIENT_SECRET, YT_TOKEN_<CANAL>, YT_PRIVACIDAD (private | public)
"""
import json
import os
import re
import sys

from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

def ya_programado(yt, publicar_a, titulo):
    """Id de un video del canal con ese mismo titulo y programado a esa misma hora, o None. Evita subir dos veces el mismo video
    cuando dos ejecuciones coinciden o una no pudo guardar el plan. Si el token no puede leer el canal (clips), no comprueba."""
    import datetime as dt
    try:
        lista= yt.channels().list(part='contentDetails', mine=True).execute()['items'][0]['contentDetails']['relatedPlaylists']['uploads']
        ids= [i['contentDetails']['videoId'] for i in yt.playlistItems().list(part='contentDetails', playlistId=lista, maxResults=50).execute().get('items', [])]
        hora= dt.datetime.fromisoformat(publicar_a.replace('Z', '+00:00'))
        for v in yt.videos().list(part='snippet,status', id=','.join(ids)).execute().get('items', []):
            t= v['status'].get('publishAt')
            if t and v['snippet']['title'] == titulo and abs((dt.datetime.fromisoformat(t.replace('Z', '+00:00')) - hora).total_seconds()) < 60:
                return v['id']
    except Exception as e:
        print('no pude comprobar duplicados:', type(e).__name__)
    return None


def subir(mp4, meta_json, canal, publicar_a=None):
    """publicar_a: hora ISO en UTC (2026-11-13T14:00:00Z) para dejarlo programado; YouTube lo exige en privado hasta entonces."""
    meta= json.load(open(meta_json, encoding='utf-8'))
    es_clip= meta.get('formato') == 'clip'
    if es_clip and str(meta.get('fuente', '')).startswith('http') and canal in ('TONI_ES', 'TONI_EN', 'YSI_ES', 'YSI_EN'):
        # clips de videos ajenos nunca a los 4 canales de siempre (avisos de copyright pueden arrastrar la cuenta)
        sys.exit(f'clip de {meta["fuente"]} bloqueado en {canal}: usar un canal de clips en otra cuenta de Google')
    if canal.startswith('PODCASTS'):
        # canales de ingenieria (14/12, decision del dueno): sin enlaces en la descripcion (cree que YouTube los ensena menos)
        meta['descripcion']= re.sub(r'\n*(Sources|Fuentes):\n(https?://\S+\n?)+', '\n', meta['descripcion'])
        meta['descripcion']= re.sub(r'\n{3,}', '\n\n', re.sub(r'https?://\S+', '', meta['descripcion'])).strip()
    cred= Credentials(None, refresh_token=os.environ[f'YT_TOKEN_{canal}'], client_id=os.environ['YT_CLIENT_ID'],
                      client_secret=os.environ['YT_CLIENT_SECRET'], token_uri='https://oauth2.googleapis.com/token')
    yt= build('youtube', 'v3', credentials=cred)
    sintetico= meta.get('sintetico', True)
    cuerpo= {
        'snippet': {'title': meta['titulo'][:100], 'description': meta['descripcion'], 'tags': meta.get('tags', []),
                    'categoryId': str(meta['categoria']) if meta.get('categoria') else '24' if es_clip or str(meta.get('formato', '')).startswith('cuento') else ('23' if canal.startswith('TONI') else '27'),
                    'defaultLanguage': meta['idioma'], 'defaultAudioLanguage': meta['idioma']},
        'status': {'privacyStatus': os.environ.get('YT_PRIVACIDAD', 'private'), 'selfDeclaredMadeForKids': False,
                   'containsSyntheticMedia': sintetico},  # marco que es generado salvo clips de video real
    }
    if publicar_a:
        cuerpo['status']['privacyStatus']= 'private'
        cuerpo['status']['publishAt']= publicar_a
    if publicar_a:
        previo= ya_programado(yt, publicar_a, cuerpo['snippet']['title'])
        if previo:
            print('YA ESTABA SUBIDO (mismo titulo y hora), no se repite:', 'https://youtube.com/shorts/' + previo)
            return previo
    req= yt.videos().insert(part='snippet,status', body=cuerpo, media_body=MediaFileUpload(mp4, chunksize=-1, resumable=True))
    resp= None
    while resp is None:
        _, resp= req.next_chunk()
    print('subido:', 'https://youtube.com/shorts/' + resp['id'])
    mini= meta.get('miniatura')
    if mini:
        ruta= os.path.join(os.path.dirname(mp4), mini)
        try:
            yt.thumbnails().set(videoId=resp['id'], media_body=MediaFileUpload(ruta)).execute(); print('miniatura puesta:', mini)
        except Exception as e:
            print('miniatura NO puesta:', str(e)[:200])
    if publicar_a:
        # compruebo como lo ha dejado YouTube: debe seguir programado, no privado sin fecha
        try:
            st= yt.videos().list(part='status', id=resp['id']).execute()['items'][0]['status']
            print('estado:', resp['id'], st.get('privacyStatus'), 'publishAt=', st.get('publishAt'))
        except Exception as e:  # el token del canal de clips solo tiene permiso de subida: no puede leer
            print('estado: sin permiso de lectura para comprobarlo', type(e).__name__)
    return resp['id']


if __name__ == '__main__':
    subir(sys.argv[1], sys.argv[2], sys.argv[3])
