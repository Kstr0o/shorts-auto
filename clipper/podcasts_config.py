"""Configura el canal de podcasts desde la nube, sin portatil y sin pegar nada en los ajustes de GitHub.

Todo se guarda CIFRADO (AES-256, clave = YT_CLIENT_SECRET, que solo tiene el repo) en la rama podcasts-nube, porque el repo
es publico:
  enlace                       imprime el enlace de autorizacion de YouTube (se abre, se elige el canal de ingenieria y se
                               acepta; el navegador acaba en una pagina de error de 127.0.0.1: esa direccion lleva el codigo)
  youtube <direccion o codigo> cambia el codigo por el token de subida -> yt_token.enc
  enlace es / youtube <direccion> es  lo mismo para el canal en espanol (Ingenieria a Fondo, @IngenieriaAFondo3D) -> yt_token_es.enc
  enlace cabezones / youtube <direccion> cabezones  permiso de subida de Dos Mil Cabezones (@DosMilCabezones) -> yt_token_cabezones.enc
  enlace|youtube ... roblox / minecraft  permiso de SOLO LECTURA de Stud Town y Overworld Untold, para las estadisticas
  fuente <clave> <enlace>      guarda el enlace de la carpeta de episodios de una campana -> fuentes.enc
  entorno                      (Actions) deja el token en $GITHUB_ENV como YT_TOKEN_PODCASTS_EN, el nombre que usa el lote
                               semanal para el canal de ingenieria (serie "cut", canal PODCASTS en lote/config.json),
                               y el del canal en espanol como YT_TOKEN_PODCASTS_ES

podcasts.py lee los dos archivos si no existen los secretos YT_TOKEN_PODCASTS / FUENTES_PODCASTS.
"""
import json
import os
import subprocess
import sys
import urllib.parse
import urllib.request

REDIRECT = 'http://127.0.0.1:8765'
# canal -> (archivo del token, variable de entorno, nombre que se elige en la pantalla de Google)
CANALES = {'en': ('yt_token.enc', 'YT_TOKEN_PODCASTS', 'A Deeper Look Into Engineering (@DeeperLook3D)'),
           'es': ('yt_token_es.enc', 'YT_TOKEN_PODCASTS_ES', 'Ingeniería a Fondo (@IngenieriaAFondo3D)'),
           'cabezones': ('yt_token_cabezones.enc', 'YT_TOKEN_CABEZONES', 'Dos Mil Cabezones (@DosMilCabezones)'),
           # solo para leer estadisticas (motor/estadisticas.py): no pueden subir nada
           'roblox': ('yt_token_roblox.enc', 'YT_TOKEN_ROBLOX', 'Stud Town Stories'),
           'minecraft': ('yt_token_minecraft.enc', 'YT_TOKEN_MINECRAFT', 'Overworld Untold (@OverworldUntold)')}
LECTURA = ['https://www.googleapis.com/auth/youtube.readonly', 'https://www.googleapis.com/auth/yt-analytics.readonly']
SCOPES = ['https://www.googleapis.com/auth/youtube.upload', *LECTURA]


def ocultar(valor):
    if valor:
        print(f'::add-mask::{valor}', flush=True)


def cifrar(texto, ruta):
    subprocess.run(['openssl', 'enc', '-aes-256-cbc', '-pbkdf2', '-salt', '-a', '-pass', 'env:YT_CLIENT_SECRET', '-out', ruta],
                   input=texto.encode(), check=True)


def descifrar(ruta):
    r = subprocess.run(['openssl', 'enc', '-d', '-aes-256-cbc', '-pbkdf2', '-a', '-pass', 'env:YT_CLIENT_SECRET', '-in', ruta],
                       capture_output=True)
    return r.stdout.decode().strip() if r.returncode == 0 else ''


def cargar(estado):
    """Pone en el entorno lo guardado en la rama (sin pisar los secretos si existen)."""
    if not os.environ.get('YT_CLIENT_SECRET'):
        return
    for archivo, var, _ in CANALES.values():
        tok = os.path.join(estado, archivo)
        if not os.environ.get(var) and os.path.exists(tok):
            v = descifrar(tok); ocultar(v)
            if v:
                os.environ[var] = v
    fue = os.path.join(estado, 'fuentes.enc')
    if os.path.exists(fue):
        try:
            guardadas = json.loads(descifrar(fue) or '{}')
        except ValueError:
            guardadas = {}
        for v in guardadas.values():
            ocultar(v)
        try:
            actuales = json.loads(os.environ.get('FUENTES_PODCASTS') or '{}')
        except ValueError:
            actuales = {}
        os.environ['FUENTES_PODCASTS'] = json.dumps({**guardadas, **actuales})


def enlace(canal='en'):
    nombre = CANALES[canal][2]
    q = {'client_id': os.environ['YT_CLIENT_ID'], 'redirect_uri': REDIRECT, 'response_type': 'code',
         'scope': ' '.join(LECTURA if canal in ('roblox', 'minecraft') else SCOPES),
         'access_type': 'offline', 'prompt': 'consent select_account'}
    url = 'https://accounts.google.com/o/oauth2/v2/auth?' + urllib.parse.urlencode(q)
    print(f'\nABRE ESTE ENLACE, elige el canal {nombre} y acepta:\n')
    print(url)  # en el log sale con el client_id tapado: por eso tambien va al movil
    tema = os.environ.get('AVISO_TEMA', '').strip()
    if tema:
        req = urllib.request.Request(f'https://ntfy.sh/{tema}', method='POST', data=(
            f'Abre el enlace, elige {nombre} y acepta. Al final saldra un error en 127.0.0.1: '
            f'copia esa direccion entera y pegala en GitHub > Actions > Canal de ingenieria - permiso de subida > codigo_youtube'
            f'{f" (con canal = {canal})" if canal != "en" else ""}.').encode(),
            headers={'Title': f'Autorizar canal ({canal})', 'Click': url, 'Actions': f'view, Autorizar, {url}', 'Priority': 'high'})
        urllib.request.urlopen(req, timeout=20)
        print('Enlace enviado tambien al movil (ntfy).')
    print('\nAl final el navegador dara error en 127.0.0.1: copia esa direccion entera y pegala en "codigo_youtube".\n')


def youtube(entrada, estado, canal='en'):
    import re
    codigo = entrada.strip()
    m = re.search(r'[?&]code=([^&#\s]+)', codigo)
    if m:
        codigo = m.group(1)
    for _ in range(3):  # a veces llega codificado dos veces (4%252F...)
        codigo = urllib.parse.unquote(codigo)
    codigo = codigo.strip().strip('"\'')
    print('codigo leido:', len(codigo), 'caracteres, empieza por', codigo[:2])
    ocultar(codigo)
    datos = urllib.parse.urlencode({'code': codigo, 'client_id': os.environ['YT_CLIENT_ID'],
                                    'client_secret': os.environ['YT_CLIENT_SECRET'], 'redirect_uri': REDIRECT,
                                    'grant_type': 'authorization_code'}).encode()
    try:
        r = json.load(urllib.request.urlopen(urllib.request.Request('https://oauth2.googleapis.com/token', data=datos), timeout=30))
    except urllib.error.HTTPError as e:
        sys.exit(f'Google rechazo el codigo ({e.code}): {e.read().decode()[:200]}. Vuelve a abrir el enlace (el codigo caduca en minutos).')
    ocultar(r.get('access_token')); ocultar(r.get('refresh_token'))
    if not r.get('refresh_token'):
        sys.exit('Google no devolvio token de refresco: vuelve a abrir el enlace y acepta todos los permisos')
    cifrar(r['refresh_token'], os.path.join(estado, CANALES[canal][0]))
    # compruebo a que canal apunta (sin imprimir nada secreto)
    req = urllib.request.Request('https://www.googleapis.com/youtube/v3/channels?part=snippet&mine=true',
                                 headers={'Authorization': 'Bearer ' + r['access_token']})
    try:
        canal = json.load(urllib.request.urlopen(req, timeout=30))['items'][0]['snippet']
        print('Token guardado para el canal:', canal['title'], canal.get('customUrl', ''))
    except Exception as e:
        print('Token guardado (no pude leer el nombre del canal:', type(e).__name__, ')')


def fuente(clave, url, estado):
    ocultar(url)
    ruta = os.path.join(estado, 'fuentes.enc')
    try:
        todas = json.loads(descifrar(ruta) or '{}') if os.path.exists(ruta) else {}
    except ValueError:
        todas = {}
    todas[clave] = url.strip()
    cifrar(json.dumps(todas), ruta)
    print(f'Enlace de {clave} guardado (cifrado).')


if __name__ == '__main__':
    estado = os.environ.get('ESTADO', '../podcasts-nube')
    if sys.argv[1] == 'enlace':
        enlace(sys.argv[2] if len(sys.argv) > 2 else 'en')
    elif sys.argv[1] == 'youtube':
        youtube(sys.argv[2], estado, sys.argv[3] if len(sys.argv) > 3 else 'en')
    elif sys.argv[1] == 'fuente':
        fuente(sys.argv[2], sys.argv[3], estado)
    elif sys.argv[1] == 'entorno':
        cargar(estado)
        if os.environ.get('YT_TOKEN_PODCASTS'):
            with open(os.environ['GITHUB_ENV'], 'a') as f:
                f.write(f"YT_TOKEN_PODCASTS_EN={os.environ['YT_TOKEN_PODCASTS']}\n")
        else:
            print('sin token del canal de ingenieria: sus videos no se pueden planificar ni subir')
        if os.environ.get('YT_TOKEN_PODCASTS_ES'):
            with open(os.environ['GITHUB_ENV'], 'a') as f:
                f.write(f"YT_TOKEN_PODCASTS_ES={os.environ['YT_TOKEN_PODCASTS_ES']}\n")
        else:
            print('sin token del canal de ingenieria en espanol: sus videos no se planifican')
