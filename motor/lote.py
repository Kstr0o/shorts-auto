"""Lote semanal: planifica huecos, y sube lo planificado respetando la cuota de YouTube.

  python3 motor/lote.py plan     -> elige episodios de lote/cola_auto.json, asigna huecos libres, escribe lote/plan.json
                                    y deja en lote/render.json la lista de episodios a renderizar (para la matriz de Actions)
  python3 motor/lote.py subir    -> sube de lote/plan.json hasta el tope diario de cuota (ordenado por hora de publicacion)

Largos (16:9, unos 11 min) de lote/cola_largos.json: cada id (p. ej. lab002) es largos/<id>_es.json y sus Shorts anzuelo
largos/<id>_s1_es.json, _s2_, _s3_. Van en el dia y la hora de config.json "largos"; los anzuelos siempre DESPUES del largo
y solo se suben cuando el largo ya esta subido (su descripcion puede llevar {enlace_largo}). Listas para la matriz: lote/render_largos.json (motor de mapas) y lote/render_historias.json (estudio privado, Historias Sin Blanca).
Motor 3D (motor/tres): si existe largos3d/<video>.json (largo o anzuelo) o largos3d/<episodio>.json (Short diario en dos idiomas),
ese video se hace en 3D y va a lote/render_3d.json; lo demas sigue igual.
Serie por partes (HSB): un largo 3D con "partes": true deja <id>_pN_<idioma> (motor/tres/partes.py); aqui sus partes ocupan las
horas de los anzuelos (tipo 'parte') y sus anzuelos se renderizan de reserva para los huecos de las partes que no salgan.

Variables: CUOTA_SUBIDAS_DIA (20: 4 canales x 2 Shorts + largos; el limite real de la API es 100 al dia, 1 unidad por subida), YT_* (claves), DIR_LISTOS (rama listos, por defecto ./listos).
Originalidad: un episodio o largo solo entra si lote/originalidad.json lo da por "unico" (motor/originalidad.py).
Los huecos ya ocupados en YouTube (programados o publicados en los canales) se consultan por API y no se tocan.
"""
import datetime as dt
import json
import os
import sys
from zoneinfo import ZoneInfo

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
L = os.path.join(RAIZ, 'lote')
MAD = ZoneInfo('Europe/Madrid')
PST = ZoneInfo('America/Los_Angeles')  # la cuota de YouTube se repone a medianoche del Pacifico
UTC = dt.timezone.utc
import originalidad  # noqa: E402  (regla: ningun guion entra sin su comprobacion de originalidad)
sys.path.insert(0, os.path.join(RAIZ, 'motor', 'tres'))
import montar3d  # noqa: E402  (motor 3D: solo se usa para los videos que tienen guion en largos3d/)
D3 = os.path.join(RAIZ, 'largos3d')


def cargar(nombre, defecto):
    ruta = os.path.join(L, nombre)
    return json.load(open(ruta, encoding='utf-8')) if os.path.exists(ruta) else defecto


def guardar(nombre, datos):
    json.dump(datos, open(os.path.join(L, nombre), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)


def iso(d):
    return d.astimezone(UTC).strftime('%Y-%m-%dT%H:%M:%SZ')


def yt_de(canal):
    from google.oauth2.credentials import Credentials
    from googleapiclient.discovery import build
    cred = Credentials(None, refresh_token=os.environ[f'YT_TOKEN_{canal}'], client_id=os.environ['YT_CLIENT_ID'],
                       client_secret=os.environ['YT_CLIENT_SECRET'], token_uri='https://oauth2.googleapis.com/token')
    return build('youtube', 'v3', credentials=cred)


def ocupados(canal):
    """Horas (UTC) en que el canal ya tiene un video programado o publicado recientemente."""
    yt = yt_de(canal)
    lista = yt.channels().list(part='contentDetails', mine=True).execute()['items'][0]['contentDetails']['relatedPlaylists']['uploads']
    ids = [i['contentDetails']['videoId'] for i in yt.playlistItems().list(part='contentDetails', playlistId=lista, maxResults=50).execute().get('items', [])]
    horas = []
    for v in yt.videos().list(part='snippet,status', id=','.join(ids)).execute().get('items', []):
        t = v['status'].get('publishAt') or v['snippet'].get('publishedAt')
        if t:
            horas.append(dt.datetime.fromisoformat(t.replace('Z', '+00:00')))
    return horas


def valido(ep_json):
    """Un episodio solo entra si esta completo en sus idiomas (por defecto es y en; "idiomas": ["es"] o ["en"] = un solo canal)."""
    d = json.load(open(ep_json, encoding='utf-8'))
    idiomas = d.get('idiomas') or ['es', 'en']
    for idi in idiomas:
        if not (d.get('titulo', {}).get(idi) and d.get('descripcion', {}).get(idi) and d.get('tags', {}).get(idi)):
            return f'faltan titulo/descripcion/tags en {idi}'
    for i, e in enumerate(d['escenas']):
        t = e['texto']
        # en LabMotor "" es una frase quitada (ver labmotor/README.md); la del gancho nunca puede faltar
        if any(not t.get(idi) and not ('labmotor' in d and i and t.get(idi) == '') for idi in idiomas):
            return f'escena {i}: falta texto'
        if len(idiomas) == 2 and t['en'] == t['es'] and len(t['en']) > 25:
            return f'escena {i}: texto en ingles igual al espanol'
    return None


def idiomas_de(ep):
    """Idiomas de un episodio: el campo "idiomas" de su json (None si no lo trae: episodio antiguo, es + en juntos)."""
    for ruta in (os.path.join(D3, ep + '.json'), os.path.join(RAIZ, 'episodios', ep + '.json')):
        if os.path.exists(ruta):
            try:
                v = json.load(open(ruta, encoding='utf-8')).get('idiomas')
            except Exception:
                return None
            return [i.upper() for i in v] if v else None
    return None


def plan_largos(cfg, pl, ocup, margen, avisos):
    """Asigna a cada largo pendiente su dia de la semana (config "largos") y a sus anzuelos las horas siguientes."""
    import largo_mapas
    import historia
    cola = cargar('cola_largos.json', [])

    def validar(c, ruta):
        if not os.path.exists(ruta):
            return ['no existe el json']
        if ruta.startswith(D3):
            return montar3d.validar_guion(ruta)
        return historia.validar(ruta) if c.get('motor') == 'kaz' else largo_mapas.validar(ruta)
    ya = {v['video'] for v in pl['videos']}
    # LOTE_HOY (AAAA-MM-DD): planificar como si fuera ese dia (para repetir un plan que fallo pasada la medianoche)
    hoy = dt.date.fromisoformat(os.environ['LOTE_HOY']) if os.environ.get('LOTE_HOY') else dt.datetime.now(MAD).date()
    nuevos = []
    for serie, c in (cfg.get('largos') or {}).items():
        pend = [i for i in cola if i.startswith(serie) and f'{i}_{c["idioma"]}' not in ya]
        hechos = 0
        for dia in range(1, cfg['horizonte_dias'] + 1):
            if not pend or hechos >= c.get('max_semana', 1):
                break
            fecha = hoy + dt.timedelta(days=dia)
            if fecha.weekday() not in c['dias']:
                continue
            hh, mm = map(int, c['hora'].split(':'))
            cuando = dt.datetime.combine(fecha, dt.time(hh, mm), MAD)
            canal = c['canal']
            if any(abs(o - cuando) < margen for o in ocup[canal]):
                avisos.append(f'largo {serie}: {fecha} {c["hora"]} ya ocupado en {canal}')
                continue
            while pend:
                lid = pend.pop(0)
                vid = f'{lid}_{c["idioma"]}'
                carpeta = os.path.join(RAIZ, c.get('carpeta', 'largos'))
                ruta = os.path.join(carpeta, vid + '.json')
                en3d = os.path.exists(os.path.join(D3, vid + '.json'))  # con guion 3D, el largo y sus anzuelos van por motor/tres
                if en3d:
                    carpeta, ruta = D3, os.path.join(D3, vid + '.json')
                motor = 'tres' if en3d else c.get('motor', 'mapas')
                mal = validar(c, ruta)
                if not mal:  # regla de originalidad: el largo (sus anzuelos van con el) tiene que estar comprobado
                    o = originalidad.estado(lid, json.load(open(ruta, encoding='utf-8')).get('titulo'))
                    mal = [o] if o else []
                if mal:
                    avisos.append(f'{vid}: ' + '; '.join(mal[:5]))
                    continue
                pl['videos'].append({'video': vid, 'canal': canal, 'publishAt': iso(cuando), 'estado': 'pendiente', 'tipo': 'largo'})
                ocup[canal].append(cuando)
                nuevos.append((motor, vid))
                partes = en3d and json.load(open(ruta, encoding='utf-8')).get('partes')
                if partes:
                    # serie por partes (HSB desde el 8/12): el render del largo deja <id>_pN_<idioma> y van en las horas de los
                    # anzuelos. Sus anzuelos se renderizan de reserva: subir() pone uno en el hueco de cada parte que no salga.
                    for n, a in enumerate(c.get('anzuelos', []), 1):
                        hh, mm = map(int, a['hora'].split(':'))
                        h = dt.datetime.combine(fecha + dt.timedelta(days=a['dias']), dt.time(hh, mm), MAD)
                        if h <= cuando:
                            h = cuando + dt.timedelta(hours=3 * n)
                        while any(abs(o - h) < margen for o in ocup[canal]):
                            h += margen
                        pl['videos'].append({'video': f'{lid}_p{n}_{c["idioma"]}', 'canal': canal, 'publishAt': iso(h),
                                             'estado': 'pendiente', 'tipo': 'parte', 'largo': vid})
                        ocup[canal].append(h)
                for n, a in enumerate(c.get('anzuelos', []), 1):
                    sid = f'{lid}_s{n}_{c["idioma"]}'
                    rs = os.path.join(carpeta, sid + '.json')
                    if not os.path.exists(rs):
                        continue
                    mal = validar(c, rs)
                    if mal:
                        avisos.append(f'{sid}: ' + '; '.join(mal[:5]))
                        continue
                    if partes:
                        nuevos.append((motor, sid))
                        continue
                    hh, mm = map(int, a['hora'].split(':'))
                    h = dt.datetime.combine(fecha + dt.timedelta(days=a['dias']), dt.time(hh, mm), MAD)
                    if h <= cuando:  # regla: el anzuelo nunca antes que el largo
                        h = cuando + dt.timedelta(hours=4)
                    while any(abs(o - h) < margen for o in ocup[canal]):
                        h += margen
                    pl['videos'].append({'video': sid, 'canal': canal, 'publishAt': iso(h), 'estado': 'pendiente', 'tipo': 'anzuelo', 'largo': vid})
                    ocup[canal].append(h)
                    nuevos.append((motor, sid))
                hechos += 1
                break
        if pend:
            avisos.append(f'largos {serie} para otra semana: {pend}')
    return nuevos


def con_3d(ep):
    if os.path.exists(os.path.join(D3, ep + '.json')):
        return True
    ruta = os.path.join(RAIZ, 'episodios', ep + '.json')
    return os.path.exists(ruta) and any(k in json.load(open(ruta, encoding='utf-8')) for k in ('blender', 'labmotor'))


def con_labmotor(ep):
    """20/12 (decision del dueno): Y si con escena propia del LabMotor (labmotor/escenas/), formato del pie y el pomo"""
    ruta = os.path.join(RAIZ, 'episodios', ep + '.json')
    return os.path.exists(ruta) and 'labmotor' in json.load(open(ruta, encoding='utf-8'))


def plan():
    cfg = cargar('config.json', None)
    cola = cargar('cola_auto.json', [])
    pl = cargar('plan.json', {'videos': []})
    cuota = int(os.environ.get('CUOTA_SUBIDAS_DIA') or 20)
    ya = {v['video'].rsplit('_', 1)[0] for v in pl['videos']}
    pendientes = [e for e in cola if e not in ya]
    avisos = []
    listos_dir = os.environ.get('DIR_LISTOS', os.path.join(RAIZ, 'listos'))
    ocup = {}
    sin_token = set()
    sin_idioma = set()  # (serie, idioma) de una serie por_idioma cuyo canal de ese idioma no tiene token: solo se salta ese idioma
    for serie, c in cfg['series'].items():
        # solo los canales de los idiomas de la serie ("idiomas" en config.json; por defecto ES y EN)
        idis = [i.upper() for i in c.get('idiomas', ['es', 'en'])]
        if c.get('por_idioma'):
            for i in idis:
                if f'YT_TOKEN_{c["canal"]}_{i}' not in os.environ:
                    sin_idioma.add((serie, i))
                    avisos.append(f'serie {serie}: sin token de YouTube de {c["canal"]}_{i}, ese idioma no se planifica')
            idis = [i for i in idis if (serie, i) not in sin_idioma]
        if not idis or any(f'YT_TOKEN_{c["canal"]}_{i}' not in os.environ for i in idis):
            sin_token.add(serie)
            avisos.append(f'serie {serie}: sin token de YouTube de {c["canal"]}, no se planifica')
            continue
        for idi in idis:
            canal = f'{c["canal"]}_{idi}'
            ocup[canal] = ocupados(canal) + [dt.datetime.fromisoformat(v['publishAt'].replace('Z', '+00:00'))
                                              for v in pl['videos'] if v['canal'] == canal]
    for c in (cfg.get('largos') or {}).values():
        if c['canal'] not in ocup:
            ocup[c['canal']] = ocupados(c['canal']) + [dt.datetime.fromisoformat(v['publishAt'].replace('Z', '+00:00'))
                                                       for v in pl['videos'] if v['canal'] == c['canal']]
    margen = dt.timedelta(minutes=cfg['margen_minutos'])
    ahora = dt.datetime.now(UTC)
    # primero los largos: los Shorts se reparten en los huecos que dejen libres
    largos = plan_largos(cfg, pl, ocup, margen, avisos)
    tope = cuota * cfg['horizonte_dias']  # videos que caben en la cuota del horizonte
    total = sum(1 for v in pl['videos'] if v['estado'] == 'pendiente')  # (los largos de esta semana se suman abajo)
    # huecos futuros ordenados en el tiempo
    huecos = []
    # LOTE_HOY (AAAA-MM-DD): planificar como si fuera ese dia (para repetir un plan que fallo pasada la medianoche)
    hoy = dt.date.fromisoformat(os.environ['LOTE_HOY']) if os.environ.get('LOTE_HOY') else dt.datetime.now(MAD).date()
    for dia in range(1, cfg['horizonte_dias'] + 1):
        for serie, c in cfg['series'].items():
            if serie in sin_token:
                continue
            # "desde_dia": la serie empieza N dias despues del lote (canal de ingenieria: 3 = sabado, para que le de tiempo a pintarse)
            fecha = hoy + dt.timedelta(days=dia + c.get('desde_dia', 1) - 1)
            for h in c['huecos']:
                def hora(txt, mas=0):
                    hh, mm = map(int, txt.split(':'))
                    return dt.datetime.combine(fecha + dt.timedelta(days=mas), dt.time(hh, mm), MAD)
                huecos.append((hora(h['es']), hora(h['en'], h['en_dia_mas']), serie, c['canal']))
    huecos.sort(key=lambda x: x[0])
    total += len(largos)
    nuevos, tres, lab = [], [], []
    for es, en, serie, canal in huecos:
        if cfg['series'][serie].get('por_idioma'):
            # 3/12 (decision del dueno): cada idioma es su propio hueco y lleva su propio tema (El Laboratorio solo es, Mad Maybe Lab solo en).
            # Toma el siguiente episodio que declare ese idioma ("idiomas" en su json); los antiguos sin ese campo no entran aqui.
            for idi, h in (('ES', es), ('EN', en)):
                if (serie, idi) in sin_idioma or idi not in [i.upper() for i in cfg['series'][serie].get('idiomas', ['es', 'en'])]:
                    continue
                if total + 1 > tope or any(abs(o - h) < margen for o in ocup[f'{canal}_{idi}']):
                    continue
                # 13/12 (decision del dueno): ningun Y si sale en 2D. Solo entran los que tienen largos3d/<ep>.json o campo "blender";
                # los demas se quedan en la cola sin planificar hasta que tengan su version 3D.
                ep = next((e for e in pendientes if e.startswith(serie) and idi in (idiomas_de(e) or []) and con_3d(e)), None)
                if ep is None:
                    continue
                en3d = os.path.exists(os.path.join(D3, ep + '.json'))
                ruta = os.path.join(D3, ep + '.json') if en3d else os.path.join(RAIZ, 'episodios', ep + '.json')
                mal = valido(ruta) or (en3d and '; '.join(montar3d.validar_guion(ruta))) or originalidad.estado(ep, json.load(open(ruta, encoding='utf-8')).get('titulo'))
                pendientes.remove(ep)
                if mal:
                    avisos.append(f'{ep}: {mal}'); continue
                pl['videos'].append({'video': f'{ep}_{idi.lower()}', 'canal': f'{canal}_{idi}', 'publishAt': iso(h), 'estado': 'pendiente'})
                ocup[f'{canal}_{idi}'].append(h)
                total += 1
                if en3d:
                    tres.append(f'{ep}_{idi.lower()}')
                elif con_labmotor(ep):
                    lab.append(f'{ep}_{idi.lower()}')
                elif ep not in nuevos:
                    nuevos.append(ep)
            continue
        if total + 2 > tope or not any(e.startswith(serie) for e in pendientes):
            continue
        # "idiomas" en config.json: en que canales publica la serie (por defecto ES y EN).
        # 23/11: la serie "ep" solo en ingles, porque TONI_ES es Historias Sin Blanca, que va en ingles y solo lleva anzuelos de sus largos.
        idiomas = [i.upper() for i in cfg['series'][serie].get('idiomas', ['es', 'en'])]
        horas = [(i, h) for i, h in (('ES', es), ('EN', en)) if i in idiomas]
        if any(abs(o - h) < margen for i, h in horas for o in ocup[f'{canal}_{i}']):
            continue
        ep = next((e for e in pendientes if e.startswith(serie)), None)
        if ep is None:
            continue
        ruta = os.path.join(RAIZ, 'episodios', ep + '.json')
        en3d = os.path.exists(os.path.join(D3, ep + '.json'))  # Short diario con guion 3D (los dos idiomas en un archivo)
        if en3d:
            ruta = os.path.join(D3, ep + '.json')
        if not os.path.exists(ruta):
            avisos.append(f'{ep}: no existe el json'); pendientes.remove(ep); continue
        mal = valido(ruta) or (en3d and '; '.join(montar3d.validar_guion(ruta))) or originalidad.estado(ep, json.load(open(ruta, encoding='utf-8')).get('titulo'))
        if mal:
            avisos.append(f'{ep}: {mal}'); pendientes.remove(ep); continue
        pendientes.remove(ep)
        for idi, h in horas:
            pl['videos'].append({'video': f'{ep}_{idi.lower()}', 'canal': f'{canal}_{idi}', 'publishAt': iso(h), 'estado': 'pendiente'})
            ocup[f'{canal}_{idi}'].append(h)
            if en3d:
                tres.append(f'{ep}_{idi.lower()}')
        total += len(horas)
        if not en3d:
            nuevos.append(ep)
    avisos += [f'{e}: sin version 3D (largos3d/{e}.json, "blender" o "labmotor"), no se planifica' for e in pendientes if e.startswith('ysi') and not con_3d(e)]
    guardar('plan.json', pl)
    guardar('render.json', nuevos)
    guardar('render_largos.json', [v for m, v in largos if m not in ('kaz', 'tres')])
    guardar('render_3d.json', [v for m, v in largos if m == 'tres'] + tres)
    guardar('render_historias.json', [v for m, v in largos if m == 'kaz'])
    guardar('render_lab.json', lab)
    print('largos y anzuelos planificados:', [v for _, v in largos])
    print('episodios planificados:', nuevos, 'en 3D:', tres, 'LabMotor:', lab)
    print('avisos:', avisos)
    print(f'videos pendientes de subir: {total} (tope por cuota: {tope})')
    if pendientes:
        print('sin hueco o fuera de cuota esta semana:', pendientes)


def subir():
    cuota = int(os.environ.get('CUOTA_SUBIDAS_DIA') or 20)
    pl = cargar('plan.json', {'videos': []})
    estado_f = os.path.join(RAIZ, 'estado.json')
    estado = json.load(open(estado_f)) if os.path.exists(estado_f) else {}
    dia = dt.datetime.now(PST).strftime('%Y-%m-%d')
    usadas = estado.setdefault('subidas_dia', {})
    n = usadas.get(dia, 0)
    listos = os.environ.get('DIR_LISTOS', os.path.join(RAIZ, 'listos'))
    import subir as s
    ahora = dt.datetime.now(UTC)
    for v in sorted(pl['videos'], key=lambda x: x['publishAt']):
        if v['estado'] != 'pendiente':
            continue
        cuando = dt.datetime.fromisoformat(v['publishAt'].replace('Z', '+00:00'))
        if cuando < ahora + dt.timedelta(minutes=20):
            v['estado'] = 'perdido'  # ya paso su hora sin poder subirse: lo replanifica la siguiente semana
            print('PERDIDO (sin cuota a tiempo):', v['video'])
            continue
        if n >= cuota:
            print(f'tope diario de {cuota} subidas alcanzado; el resto queda para manana')
            break
        meta = None
        if v.get('largo'):
            lg = next((x for x in pl['videos'] if x['video'] == v['largo']), None)
            if not lg or lg['estado'] != 'subido':
                print('anzuelo en espera hasta que se suba su largo:', v['video'])
                continue
        mp4 = os.path.join(listos, v['video'] + '.mp4')
        if not os.path.exists(mp4) and os.path.exists(mp4 + '.part00'):
            # los videos de mas de 100 MB van a listos en trozos .partNN
            import glob
            with open(mp4, 'wb') as f:
                for parte in sorted(glob.glob(mp4 + '.part*')):
                    f.write(open(parte, 'rb').read())
        if not os.path.exists(mp4) and v.get('tipo') == 'parte':
            # el largo salio con menos partes que huecos: va un anzuelo de reserva de ese largo para no perder el dia
            usados = {x['video'] for x in pl['videos']}
            lid, idi = v['video'].rsplit('_p', 1)[0], v['video'].rsplit('_', 1)[1]
            sid = next((f'{lid}_s{k}_{idi}' for k in range(1, 10) if f'{lid}_s{k}_{idi}' not in usados
                        and os.path.exists(os.path.join(listos, f'{lid}_s{k}_{idi}.mp4'))), None)
            if not sid:
                v['estado'] = 'sin_parte'
                print('no hay esa parte ni anzuelo de reserva:', v['video'])
                continue
            print('no hay', v['video'], '-> anzuelo de reserva', sid)
            v['video'], v['tipo'] = sid, 'anzuelo'
            mp4 = os.path.join(listos, sid + '.mp4')
        if not os.path.exists(mp4):
            print('falta el mp4 en listos:', v['video'])
            continue
        try:
            os.environ['YT_PRIVACIDAD'] = 'private'
            meta = mp4.replace('.mp4', '.json')
            if v.get('largo'):
                d = json.load(open(meta, encoding='utf-8'))
                d['descripcion'] = d.get('descripcion', '').replace('{enlace_largo}', 'https://youtu.be/' + lg['id'])
                meta = meta.replace('.json', '_enlace.json')
                json.dump(d, open(meta, 'w', encoding='utf-8'), ensure_ascii=False)
            v['id'] = s.subir(mp4, meta, v['canal'], v['publishAt'])
            v['estado'] = 'subido'
            n += 1
        except Exception as e:
            print('FALLO', v['video'], type(e).__name__, str(e)[:300])
            if 'quota' in str(e).lower():
                break
        finally:
            usadas[dia] = n
            guardar('plan.json', pl)
            json.dump(estado, open(estado_f, 'w'), indent=1)
    for k in sorted(usadas)[:-10]:
        del usadas[k]
    guardar('plan.json', pl)
    json.dump(estado, open(estado_f, 'w'), indent=1)
    print(f'subidas hoy (dia de cuota {dia}): {n}/{cuota}')


if __name__ == '__main__':
    {'plan': plan, 'subir': subir}[sys.argv[1]]()
