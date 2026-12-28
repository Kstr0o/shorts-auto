"""Voz: edge-tts (voces neuronales de Microsoft, gratis) con tiempos por palabra.
Si edge-tts no esta disponible, usa Piper (offline) y estima los tiempos.
"""
import asyncio
import json
import os
import re
import subprocess
import time
import wave

# por idioma, de la preferida a las de reserva; un episodio usa siempre una sola voz
# 19/11: en espanol todo lo nuevo va con Jorge
# 23/11: el ingles pasa a Qwen3-TTS (sintetizar_qwen), con Supertonic M5 de reserva
VOCES_EDGE= {'es': ['es-MX-JorgeNeural', 'es-ES-AlvaroNeural'],
             'en': ['en-US-AndrewMultilingualNeural', 'en-US-BrianMultilingualNeural', 'en-US-GuyNeural']}
VOCES_PIPER= {'es': 'es-carlfm-x-low.onnx', 'en': 'en-us-ryan-high.onnx'}
RATE= {'es': '+0%', 'en': '-6%'}


class VozFallo(Exception):
    pass


def _duracion(path):
    out= subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', path],
                        capture_output=True, text=True).stdout
    return float(out.strip())


async def _edge(texto, voz_edge, idioma, mp3):
    import edge_tts
    proxy= os.environ.get('EDGE_PROXY')
    c= edge_tts.Communicate(texto, voz_edge, rate=RATE[idioma], boundary='WordBoundary', proxy=proxy)
    palabras= []
    with open(mp3, 'wb') as f:
        async for m in c.stream():
            if m['type'] == 'audio':
                f.write(m['data'])
            elif m['type'] == 'WordBoundary':
                ini= m['offset'] / 1e7
                palabras.append({'p': m['text'], 'ini': ini, 'fin': ini + m['duration'] / 1e7})
    return palabras


def _estimar(texto, dur):
    # reparto el tiempo por longitud de palabra y sumo pausas en la puntuacion
    toks= texto.split()
    pesos= [len(re.sub(r'\W', '', t)) + 2 + (4 if re.search(r'[.,!?;:…]$', t) else 0) for t in toks]
    tot= sum(pesos) or 1
    t= 0.05
    util= dur - 0.15
    res= []
    for tok, w in zip(toks, pesos):
        d= util * w / tot
        res.append({'p': tok, 'ini': t, 'fin': t + d * 0.85})
        t+= d
    return res


def sintetizar(texto, idioma, wav_out, motor='edge', voz_edge=None, dir_piper=None):
    """Genera wav (mono 44.1k) y devuelve (duracion, palabras[{p, ini, fin}]).
    Con motor 'edge' reintenta y, si no hay manera, lanza VozFallo para que el episodio cambie de voz entero."""
    palabras= None
    if motor == 'edge':
        mp3= wav_out.replace('.wav', '.mp3')
        ultimo= None
        for intento in range(4):
            try:
                palabras= asyncio.run(_edge(texto, voz_edge or VOCES_EDGE[idioma][0], idioma, mp3))
                if os.path.getsize(mp3) > 1000:
                    break
                palabras= None
            except Exception as e:
                ultimo= e
                palabras= None
            time.sleep(2 + 3 * intento)
        if palabras is None:
            raise VozFallo(f'{voz_edge}: {ultimo}')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', mp3, '-ac', '1', '-ar', '44100', wav_out], check=True)
        # los WordBoundary traen la palabra sin puntuacion: recupero los tokens originales
        toks= texto.split()
        if len(toks) == len(palabras):
            for w, t in zip(palabras, toks):
                w['p']= t
        else:
            palabras= []
    else:
        modelo= os.path.join(dir_piper or os.environ.get('DIR_PIPER', '.'), VOCES_PIPER[idioma])
        tmp= wav_out.replace('.wav', '_raw.wav')
        subprocess.run(['python3', '-m', 'piper', '-m', modelo, '-f', tmp, '--length-scale', '0.92'],
                       input=texto.encode(), check=True, capture_output=True)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-ac', '1', '-ar', '44100', wav_out], check=True)
    dur= _duracion(wav_out)
    if not palabras:
        palabras= _estimar(texto, dur)
    return dur, palabras


_LENG= ['es']  # idioma del episodio que se esta alineando


def _norm(t):
    # las cifras cuentan como su lectura en letra, asi "28" y "veintiocho" casan; sin tildes para tolerar al transcriptor
    num= _numero_en if _LENG[0] == 'en' else _numero_es
    t= re.sub(r'\$(\d+)', r'\1 dollars', t.lower()).replace('€', 'euros')
    t= re.sub(r'\d+', lambda m: num(int(m.group(0))) if len(m.group(0)) < 7 else m.group(0), t)
    t= t.translate(str.maketrans('áéíóúü', 'aeiouu'))
    return re.sub(r'[^0-9a-zñ]', '', t)


def alinear(textos, marcas):
    """Reparte las marcas de palabra (de una narracion continua) entre las escenas.
    textos: lista de textos por escena. marcas: [{p, ini, fin}] en orden.
    Tolera que el servicio junte, parta o cambie palabras (cifras, simbolos): lo que no encuentra lo reparte en el hueco.
    Devuelve una lista por escena de [{p, ini, fin}] con los tokens tal y como se muestran, o None si no cuadra."""
    ms= [(_norm(m['p']), m['ini'], m['fin']) for m in marcas if _norm(m['p'])]
    toks= []  # [escena, texto, ini, fin]
    for i, texto in enumerate(textos):
        for tok in texto.split():
            if not _norm(tok) and toks and toks[-1][0] == i:
                toks[-1][1]+= ' ' + tok
            elif _norm(tok):
                toks.append([i, tok, None, None])
    j, hallados= 0, 0
    for t in toks:
        n= _norm(t[1])
        k_ok= None
        for k in range(j, min(j + 5, len(ms))):
            m= ms[k][0]
            if m == n or (len(m) >= 3 and n.startswith(m)) or (len(n) >= 3 and m.startswith(n)):
                k_ok= k
                break
        if k_ok is None:
            continue
        t[2], t[3]= ms[k_ok][1], ms[k_ok][2]
        acum= len(ms[k_ok][0])
        j= k_ok + 1
        while acum < len(n) and j < len(ms) and n[acum:].startswith(ms[j][0]):
            acum+= len(ms[j][0])
            t[3]= ms[j][2]
            j+= 1
        hallados+= 1
    if not toks or hallados < 0.8 * len(toks):
        # el emparejado paso a paso se perdio: busco anclas con un alineado global de las dos secuencias
        import difflib
        for t in toks:
            t[2]= t[3]= None
        hallados= 0
        sm= difflib.SequenceMatcher(None, [_norm(t[1]) for t in toks], [m[0] for m in ms], autojunk=False)
        for blo in sm.get_matching_blocks():
            for q in range(blo.size):
                toks[blo.a + q][2], toks[blo.a + q][3]= ms[blo.b + q][1], ms[blo.b + q][2]
                hallados+= 1
        print(f'  alineado global: {hallados}/{len(toks)} palabras', flush=True)
        if not toks or hallados < 0.5 * len(toks):
            return None
    # relleno los huecos repartiendo el tiempo entre la palabra conocida anterior y la siguiente
    fin_total= marcas[-1]['fin']
    i= 0
    while i < len(toks):
        if toks[i][2] is None:
            k= i
            while k < len(toks) and toks[k][2] is None:
                k+= 1
            t_a= toks[i - 1][3] if i > 0 else 0.0
            t_b= toks[k][2] if k < len(toks) else fin_total
            paso= max(t_b - t_a, 0.05 * (k - i)) / (k - i)
            for q in range(i, k):
                toks[q][2]= t_a + paso * (q - i)
                toks[q][3]= t_a + paso * (q - i + 1)
            i= k
        else:
            i+= 1
    for a, b in zip(toks, toks[1:]):  # nunca hacia atras
        b[2]= max(b[2], a[2] + 0.01)
        b[3]= max(b[3], b[2] + 0.05)
    res= [[] for _ in textos]
    for e, p, ini, fin in toks:
        res[e].append({'p': p, 'ini': ini, 'fin': max(fin, ini + 0.05)})
    if any(not r for r in res):
        return None
    return res


def sintetizar_continuo(textos, idioma, wav_out, voz_edge):
    """Lee todo el episodio de un tiron (la entonacion fluye entre frases) y devuelve (duracion, palabras por escena)."""
    texto= ' '.join(t.strip() for t in textos)
    _LENG[0]= idioma
    mp3= wav_out.replace('.wav', '.mp3')
    marcas, ultimo= None, None
    for intento in range(4):
        try:
            marcas= asyncio.run(_edge(texto, voz_edge, idioma, mp3))
            if marcas and os.path.getsize(mp3) > 1000:
                break
            marcas= None
        except Exception as e:
            ultimo= e
            marcas= None
        time.sleep(2 + 3 * intento)
    if not marcas:
        raise VozFallo(f'{voz_edge}: {ultimo}')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', mp3, '-ac', '1', '-ar', '44100', wav_out], check=True)
    por_escena= alinear(textos, marcas)
    if por_escena is None:
        raise VozFallo(f'{voz_edge}: no pude alinear las palabras ({len(marcas)} marcas)')
    return _duracion(wav_out), por_escena


# como se escribe para que lo lea bien (el subtitulo sigue mostrando la palabra original)
PRONUNCIA= {'es': {'app': 'ap', 'apps': 'aps'}, 'en': {}}
# diccionario ampliable sin tocar codigo: motor/pronunciacion.json con {"es": {"palabra": "como se lee"}, "en": {...}}
try:
    for _idi, _d in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pronunciacion.json'), encoding='utf-8')).items():
        PRONUNCIA.setdefault(_idi, {}).update(_d)
except (OSError, ValueError):
    pass
# idiomas que narra el motor expresivo (Chatterbox); el resto sigue con edge
CHATTER= {'es': {'exaggeration': 0.5, 'cfg_weight': 0.5},
          'en': {'exaggeration': 0.5, 'cfg_weight': 0.4}}  # cfg mas bajo = ritmo algo mas pausado
_chatter= {}
# muestra de la propia voz del motor (sacada de un video que sono bien) para que el timbre sea siempre el mismo
REF_VOZ= {'es': os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets', 'voz', 'ref_es.wav')}


def _hablado(texto, idioma):
    for a, b in PRONUNCIA.get(idioma, {}).items():
        texto= re.sub(rf'\b{re.escape(a)}\b', b, texto, flags=re.IGNORECASE)
    # cifras y simbolos en letra, que este motor no los lee bien
    if idioma == 'es':
        texto= re.sub(r'(\d+)\s*€', lambda m: re.sub(r'uno$', 'un', _numero_es(int(m.group(1))).replace('veintiuno', 'veintiún')) + (' euro' if m.group(1) == '1' else ' euros'), texto)
        texto= re.sub(r'(\d+)\s*%', lambda m: _numero_es(int(m.group(1))) + ' por ciento', texto)
        texto= re.sub(r'\d+', lambda m: _numero_es(int(m.group(0))), texto)
    elif idioma == 'en':
        texto= re.sub(r'\$(\d+)(?= (?:fine|bill|bet|prize|tip|check|loan)\b)', lambda m: _numero_en(int(m.group(1))) + ' dollar', texto)  # a three hundred dollar fine
        texto= re.sub(r'\$(\d+)', lambda m: _numero_en(int(m.group(1))) + (' dollar' if m.group(1) == '1' else ' dollars'), texto)
        texto= re.sub(r'(\d+)\s*%', lambda m: _numero_en(int(m.group(1))) + ' percent', texto)
        texto= re.sub(r'\d+', lambda m: _numero_en(int(m.group(0))), texto)
    return texto


_UE= 'zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen'.split()
_DE= 'twenty thirty forty fifty sixty seventy eighty ninety'.split()


def _numero_en(n):
    if n < 20:
        return _UE[n]
    if n < 100:
        return _DE[n // 10 - 2] + ('-' + _UE[n % 10] if n % 10 else '')
    if 1100 <= n < 2000 and n % 100:
        return _numero_en(n // 100) + ' ' + ('oh ' if n % 100 < 10 else '') + _numero_en(n % 100)  # anos: nineteen sixty-four
    if n < 1000:
        return _UE[n // 100] + ' hundred' + (' ' + _numero_en(n % 100) if n % 100 else '')
    if n < 1000000:
        return _numero_en(n // 1000) + ' thousand' + (' ' + _numero_en(n % 1000) if n % 1000 else '')
    return str(n)


_U= 'cero uno dos tres cuatro cinco seis siete ocho nueve diez once doce trece catorce quince dieciséis diecisiete dieciocho diecinueve veinte veintiuno veintidós veintitrés veinticuatro veinticinco veintiséis veintisiete veintiocho veintinueve'.split()
_D= {30: 'treinta', 40: 'cuarenta', 50: 'cincuenta', 60: 'sesenta', 70: 'setenta', 80: 'ochenta', 90: 'noventa'}
_C= ['', 'ciento', 'doscientos', 'trescientos', 'cuatrocientos', 'quinientos', 'seiscientos', 'setecientos', 'ochocientos', 'novecientos']


def _numero_es(n):
    if n < 30:
        return _U[n]
    if n < 100:
        return _D[n // 10 * 10] + (' y ' + _U[n % 10] if n % 10 else '')
    if n == 100:
        return 'cien'
    if n < 1000:
        return _C[n // 100] + (' ' + _numero_es(n % 100) if n % 100 else '')
    if n < 1000000:
        miles= 'mil' if n // 1000 == 1 else re.sub(r'uno$', 'ún' if n // 1000 == 21 else 'un', _numero_es(n // 1000)) + ' mil'
        return miles + (' ' + _numero_es(n % 1000) if n % 1000 else '')
    return str(n)


def _marcas_whisper(wav, idioma):
    """Tiempos por palabra escuchando el audio ya generado."""
    from faster_whisper import WhisperModel
    if 'w' not in _chatter:
        _chatter['w']= WhisperModel('small', device='cpu', compute_type='int8')
    segs, _= _chatter['w'].transcribe(wav, language=idioma, word_timestamps=True, vad_filter=False)
    return [{'p': w.word.strip(), 'ini': w.start, 'fin': w.end} for sg in segs for w in sg.words]


def _limpiar_bordes(a, marcas, sr):
    """Quita los ruiditos sueltos que el motor deja antes de la primera palabra y despues de la ultima,
    y suaviza los extremos para que la union entre tramos no haga clic."""
    import torch
    if not marcas:
        return a, marcas
    v= int(sr * 0.03)
    x= a[0]
    rms= lambda i: float(torch.sqrt(torch.mean(x[max(i, 0):i + v] ** 2) + 1e-12))
    umbral= max(0.004, 0.04 * float(torch.sqrt(torch.mean(x ** 2))))
    # desde la primera palabra voy hacia atras hasta encontrar silencio; desde la ultima, hacia delante
    i= int(marcas[0]['ini'] * sr)
    while i > 0 and rms(i - v) >= umbral:
        i-= v
    j= min(int(marcas[-1]['fin'] * sr), x.shape[0])
    while j < x.shape[0] and rms(j) >= umbral:
        j+= v
    i= max(i - int(sr * 0.04), 0)
    j= min(j + int(sr * 0.08), x.shape[0])
    if j - i < sr * 0.3:
        return a, marcas
    b= a[:, i:j].clone()
    f= int(sr * 0.02)
    rampa= torch.linspace(0, 1, f)
    b[0, :f]*= rampa
    b[0, -f:]*= rampa.flip(0)
    t0= i / sr
    return b, [{'p': w['p'], 'ini': max(w['ini'] - t0, 0), 'fin': max(w['fin'] - t0, 0.02)} for w in marcas]


def _limpiar_huecos(a, marcas, sr, n=0):
    """Quita los ruidos largos que el motor mete a veces en las pausas entre frases dentro de un tramo.
    Solo cuenta un sonido aislado por silencio y de al menos 0.25 s: lo mas corto es el final de una palabra
    (la t de 'left', la s de 'minutes') y no se toca. Devuelve (audio, marcas)."""
    import numpy as np
    x= np.asarray(a[0])
    v= int(sr * 0.02)
    rms= lambda i: float(np.sqrt(np.mean(x[max(i, 0):max(i, 0) + v] ** 2) + 1e-12))
    umbral= max(0.004, 0.04 * float(np.sqrt(np.mean(x ** 2))))
    tope= int(sr * 0.3)
    quitar= np.zeros(x.shape[0], dtype=bool)
    marcas= [dict(w) for w in marcas]
    # voy de atras hacia delante para que al quitar un trozo solo se muevan las palabras ya revisadas
    for k in range(len(marcas) - 2, -1, -1):
        w1, w2= marcas[k], marcas[k + 1]
        if w2['ini'] - w1['fin'] < 0.35:
            continue
        # avanzo desde el final de la palabra hasta que calla, y retrocedo desde la siguiente hasta que calla
        p= p0= int(w1['fin'] * sr)
        while p < x.shape[0] and p - p0 < tope and rms(p) >= umbral:
            p+= v
        q= q0= min(int(w2['ini'] * sr), x.shape[0])
        while q > p and q0 - q < tope and rms(q - v) >= umbral:
            q-= v
        # tramos con sonido dentro de la pausa (uno los que estan casi pegados)
        suena= [i for i in range(p, q, v) if rms(i) >= 1.5 * umbral]
        rachas= []
        for i in suena:
            if rachas and i - rachas[-1][1] <= 4 * v:
                rachas[-1][1]= i + v
            else:
                rachas.append([i, i + v])
        fuera= 0
        for r0, r1 in rachas:
            if r1 - r0 >= int(sr * 0.25):
                quitar[max(r0 - v, p):min(r1 + v, q)]= True
                fuera+= min(r1 + v, q) - max(r0 - v, p)
                print(f'    tramo {n}: quito un ruido de {(r1 - r0) / sr:.2f}s en la pausa tras "{w1["p"]}"', flush=True)
        if fuera:
            # si aun queda una pausa larga, la dejo en 0.4 s
            resto= (q - p) - fuera
            sobra= resto - int(sr * 0.4)
            if sobra > 0:
                libres= np.flatnonzero(~quitar[p:q])[:sobra] + p
                quitar[libres]= True
                fuera+= len(libres)
            for w in marcas[k + 1:]:
                w['ini']-= fuera / sr
                w['fin']-= fuera / sr
    if not quitar.any():
        return a, marcas
    quedan= np.flatnonzero(~quitar)
    if hasattr(a, 'clone'):
        import torch
        return a[:, torch.from_numpy(quedan)], marcas
    return a[:, quedan], marcas


def _quitar_inventadas(a, marcas, variantes, sr, n=0):
    """Quita las palabras que el motor se inventa (no estan en el guion) cuando van sueltas, separadas por silencio
    de lo anterior y de lo siguiente: el tipico sonido raro entre dos frases. Devuelve (audio, marcas)."""
    import difflib
    import numpy as np
    # los signos sueltos que whisper devuelve como palabra ('-') no cuentan
    marcas= [w for w in marcas if _norm(w['p'])]
    oido= [_norm(w['p']) for w in marcas]
    sobra= None
    for esp in variantes:
        ins= set()
        for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, esp, oido, autojunk=False).get_opcodes():
            if tag == 'insert':
                ins.update(range(j1, j2))
        sobra= ins if sobra is None else sobra & ins
    sobra= {j for j in (sobra or set()) if oido[j]}
    if not sobra:
        return a, marcas
    total= a.shape[1]
    quitar= np.zeros(total, dtype=bool)
    fuera= set()
    j= 0
    while j < len(marcas):
        if j not in sobra:
            j+= 1
            continue
        k= j
        while k + 1 < len(marcas) and k + 1 in sobra:
            k+= 1
        antes= marcas[j]['ini'] - marcas[j - 1]['fin'] if j else 9.0
        desp= marcas[k + 1]['ini'] - marcas[k]['fin'] if k + 1 < len(marcas) else 9.0
        if not (antes >= 0.18 and desp >= 0.18) and (j == 0 or k + 1 == len(marcas)):
            # whisper a veces estira la palabra vecina y no deja hueco: miro el silencio en el propio audio
            x= np.asarray(a[0])
            v= int(sr * 0.02)
            um= max(0.004, 0.04 * float(np.sqrt(np.mean(x ** 2))))
            suena= [float(np.sqrt(np.mean(x[i:i + v] ** 2))) >= um for i in range(0, total - v, v)]
            rachas= []
            for q, on in enumerate(suena):
                if on and rachas and q - rachas[-1][1] <= 4:
                    rachas[-1][1]= q + 1
                elif on:
                    rachas.append([q, q + 1])
            if len(rachas) >= 2:
                if k + 1 == len(marcas) and rachas[-1][0] - rachas[-2][1] >= 15 and rachas[-1][1] - rachas[-1][0] <= 40:
                    quitar[min(rachas[-2][1] * v + int(0.1 * sr), total):]= True
                    fuera.update(range(j, k + 1))
                    print(f'    tramo {n}: quito un sonido suelto al final ({" ".join(w["p"] for w in marcas[j:k + 1])})', flush=True)
                elif j == 0 and rachas[1][0] - rachas[0][1] >= 15 and rachas[0][1] - rachas[0][0] <= 40:
                    quitar[:max(rachas[1][0] * v - int(0.1 * sr), 0)]= True
                    fuera.update(range(j, k + 1))
                    print(f'    tramo {n}: quito un sonido suelto al principio ({" ".join(w["p"] for w in marcas[j:k + 1])})', flush=True)
        elif antes >= 0.18 and desp >= 0.18:
            ini= int((marcas[j - 1]['fin'] + 0.1) * sr) if j else 0
            fin= int((marcas[k + 1]['ini'] - 0.12) * sr) if k + 1 < len(marcas) else total
            if j and k + 1 < len(marcas):
                ini= min(ini + int(0.25 * sr), fin)  # entre dos frases dejo una pausa normal
            quitar[ini:fin]= True
            fuera.update(range(j, k + 1))
            print(f'    tramo {n}: quito palabras inventadas: {" ".join(w["p"] for w in marcas[j:k + 1])}', flush=True)
        j= k + 1
    if not fuera:
        return a, marcas
    acum= np.cumsum(quitar) / sr
    res= []
    for q, w in enumerate(marcas):
        if q in fuera:
            continue
        c= float(acum[min(int(w['ini'] * sr), total - 1)])
        res.append({'p': w['p'], 'ini': w['ini'] - c, 'fin': w['fin'] - c})
    quedan= np.flatnonzero(~quitar)
    if hasattr(a, 'clone'):
        import torch
        return a[:, torch.from_numpy(quedan)], res
    return a[:, quedan], res


# idiomas en los que se vigila el ritmo de la voz (acelerones, pausas cortas entre frases, tramos a distinta velocidad)
RITMO= {'es'}
PAUSA_TRAMO= {'es': 0.34}  # silencio entre tramos; el resto de idiomas 0.18


def _letras(p):
    # letras que se pronuncian en una palabra oida por whisper (las cifras cuentan como su lectura, mas o menos)
    return sum(5 if c.isdigit() else 1 for c in _norm(p)) or 1


def _ritmo(marcas):
    """Devuelve (letras por segundo del tramo, irregularidad). La irregularidad compara la ventana de 4 palabras
    mas rapida con la mediana: 1.0 es un ritmo parejo y por encima de ~1.6 hay un aceleron que se nota."""
    if len(marcas) < 2:
        return 0.0, 1.0
    total= sum(_letras(w['p']) for w in marcas) / max(marcas[-1]['fin'] - marcas[0]['ini'], 0.2)
    vent= []
    for i in range(len(marcas) - 3):
        g= marcas[i:i + 4]
        d= g[-1]['fin'] - g[0]['ini']
        if d > 0.25:
            vent.append(sum(_letras(w['p']) for w in g) / d)
    if len(vent) < 3:
        return total, 1.0
    med= sorted(vent)[len(vent) // 2]
    return total, max(vent) / max(med, 1e-6)


def _pausas_frase(a, marcas, sr, n=0):
    """Dentro de un tramo, si tras un punto, una interrogacion o dos puntos la voz casi no para, alarga la pausa
    a 0.3 s (mete silencio en mitad del hueco); y si se queda callada mas de 0.75 s, la deja en 0.5 s."""
    import torch
    marcas= [dict(w) for w in marcas]
    trozos, ult= [], 0
    for k in range(len(marcas) - 1):
        w1, w2= marcas[k], marcas[k + 1]
        hueco= w2['ini'] - w1['fin']
        fin_frase= w1['p'].strip()[-1:] in '.?!:…'
        cambio= 0.0
        if fin_frase and 0.0 <= hueco < 0.24:
            cambio= 0.30 - hueco
        elif hueco > 0.75:
            cambio= 0.5 - hueco
        if abs(cambio) < 0.03:
            continue
        medio= int((w1['fin'] + max(hueco, 0) / 2) * sr)
        if cambio > 0:
            trozos+= [a[:, ult:medio], torch.zeros(1, int(cambio * sr))]
            ult= medio
        else:
            quita= int(-cambio * sr)
            trozos.append(a[:, ult:medio - quita // 2])
            ult= medio + quita - quita // 2
        for w in marcas[k + 1:]:
            w['ini']+= cambio
            w['fin']+= cambio
    if not trozos:
        return a, marcas
    print(f'    tramo {n}: ajusto pausas entre frases', flush=True)
    return torch.cat(trozos + [a[:, ult:]], dim=1), marcas


def _igualar_velocidad(piezas, sr, tmp):
    """piezas: lista de [audio, marcas, letras/s]. Los tramos que van claramente mas rapidos o mas lentos que la mediana
    se estiran o encogen (sin cambiar el tono) para que todo el video vaya a la misma velocidad."""
    import torch
    import torchaudio
    vs= sorted(p[2] for p in piezas if p[2] > 0)
    if len(vs) < 3:
        return piezas
    med= vs[len(vs) // 2]
    for n, p in enumerate(piezas):
        if p[2] <= 0:
            continue
        f= max(0.87, min(1.15, med / p[2]))  # factor de velocidad: menos de 1 = mas lento
        if abs(f - 1) < 0.06:
            continue
        ent, sal= tmp + '_v0.wav', tmp + '_v1.wav'
        torchaudio.save(ent, p[0], sr)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', ent, '-filter:a', f'atempo={f:.3f}', '-ar', str(sr), sal], check=True)
        b, _= torchaudio.load(sal)
        print(f'    tramo {n}: iba a {p[2]:.1f} letras/s (mediana {med:.1f}), velocidad x{f:.2f}', flush=True)
        p[0]= b[:1]
        p[1]= [{'p': w['p'], 'ini': w['ini'] / f, 'fin': w['fin'] / f} for w in p[1]]
    return piezas


def _generar_tramo(m, txt, idioma, n, tmp, original=None):
    """Genera un tramo y lo escucha: si patina o inventa palabras lo repite (hasta 5 veces) y se queda con el mejor.
    Devuelve (audio, marcas de palabra relativas al tramo, parecido con el texto)."""
    import difflib
    import torch
    import torchaudio
    esperado= [_norm(t) for t in txt.split() if _norm(t)]
    # whisper suele escribir la palabra original (YouTube) y no su lectura (yutub): comparo con las dos formas
    esperado_o= [_norm(t) for t in (original or txt).split() if _norm(t)]
    mejor= None
    for intento in range(5):
        torch.manual_seed(1000 * n + intento)
        kw= dict(CHATTER[idioma])
        con_ref= os.path.exists(REF_VOZ.get(idioma, ''))
        if con_ref and _chatter.get('ref') != idioma:
            kw['audio_prompt_path']= REF_VOZ[idioma]  # misma voz en todos los videos; queda cargada para los siguientes tramos
        elif not con_ref and _chatter.get('ref') and _chatter.get('conds0') is not None:
            m.conds= _chatter['conds0']  # este idioma usa la voz de serie del motor
        try:
            a= m.generate(txt, language_id=idioma, temperature=0.7, **kw)
        except TypeError:
            a= m.generate(txt, language_id=idioma, **kw)
        _chatter['ref']= idioma if con_ref else None
        marcas, parecido= [], 0.0
        try:
            torchaudio.save(tmp, a, m.sr)
            marcas= _marcas_whisper(tmp, idioma)
            oido= [_norm(x['p']) for x in marcas]
            sm= difflib.SequenceMatcher(None, ''.join(esperado), ''.join(oido), autojunk=False)
            parecido= max(sm.ratio(), difflib.SequenceMatcher(None, ''.join(esperado_o), ''.join(oido), autojunk=False).ratio())
            # si al final dice algo que no esta en el texto, corto ahi
            ult= 0
            for esp in (esperado, esperado_o):
                bloques= difflib.SequenceMatcher(None, esp, oido, autojunk=False).get_matching_blocks()
                ult= max([ult] + [bl.b + bl.size for bl in bloques if bl.size])
            # solo recorto si de verdad sobra texto: con cifras whisper parte las palabras distinto y no hay que cortar nada
            if 0 < ult < len(oido) and len(oido) - ult >= 2 and parecido < 0.9 and len(''.join(oido[ult:])) >= 10:
                corte= marcas[ult - 1]['fin'] + 0.15
                a= a[:, :int(corte * m.sr)]
                marcas= marcas[:ult]
                print(f'    tramo {n}: recorto {len(oido) - ult} palabras sobrantes al final', flush=True)
        except Exception as e:
            print(f'    sin comprobacion ({e!r})', flush=True)
            return a, [], 0.0
        a, marcas= _quitar_inventadas(a, marcas, (esperado, esperado_o), m.sr, n)
        antes= a.shape[1]
        a, marcas= _limpiar_huecos(a, marcas, m.sr, n)
        # si hubo que quitar un ruido largo o sobran palabras (repite un trozo), este intento no vale: pruebo otro
        sobran= len([o for o in oido if o]) - max(len(esperado), len(esperado_o))
        if (antes - a.shape[1]) / m.sr >= 0.6 or sobran >= 2:
            print(f'    tramo {n}: intento dudoso (ruido largo o {sobran} palabras de mas)', flush=True)
            parecido= min(parecido, 0.9)
        a, marcas= _limpiar_bordes(a, marcas, m.sr)
        if idioma in RITMO:
            vel, irregular= _ritmo(marcas)
            if irregular > 1.6 and intento < 3:
                # hay un aceleron dentro del tramo: pruebo otra toma (como mucho tres veces por esto)
                print(f'    tramo {n}: ritmo irregular ({irregular:.2f}), pruebo otra toma', flush=True)
                parecido= min(parecido, 0.92)
            a, marcas= _pausas_frase(a, marcas, m.sr, n)
        print(f'    tramo {n} intento {intento}: parecido {parecido:.2f}', flush=True)
        if parecido < 0.99:
            print('      oido: ' + ' '.join(f'{w["p"]}[{w["ini"]:.2f}-{w["fin"]:.2f}]' for w in marcas), flush=True)
        if mejor is None or parecido > mejor[2]:
            mejor= (a, marcas, parecido)
        if parecido >= 0.93:
            break
    return mejor


def sintetizar_chatter(textos, idioma, wav_out):
    """Narra el episodio con Chatterbox (entonacion mas humana) por tramos cortos y devuelve (duracion, palabras por escena)."""
    try:
        import torch
        import torchaudio
        from chatterbox.mtl_tts import ChatterboxMultilingualTTS
        if 'm' not in _chatter:
            _chatter['m']= ChatterboxMultilingualTTS.from_pretrained(device='cpu')
            _chatter['conds0']= getattr(_chatter['m'], 'conds', None)
        m= _chatter['m']
        _LENG[0]= idioma
        # junto escenas seguidas en tramos de hasta ~120 letras para que la frase fluya sin desviarse
        tramos, act= [], []
        for i, t in enumerate(textos):
            if act and sum(len(textos[k]) for k in act) + len(t) > 120:
                tramos.append(act)
                act= []
            act.append(i)
        if act:
            tramos.append(act)
        trozos, limites, marcas, t0= [], [], [], 0.0
        seg_pausa= PAUSA_TRAMO.get(idioma, 0.18)
        pausa= torch.zeros(1, int(m.sr * seg_pausa))
        piezas= []
        for n, tr in enumerate(tramos):
            orig= ' '.join(textos[k].strip() for k in tr)
            txt= _hablado(orig, idioma)
            a, ms, parecido= _generar_tramo(m, txt, idioma, n, wav_out.replace('.wav', '_t.wav'), orig)
            piezas.append([a, ms, _ritmo(ms)[0] if idioma in RITMO else 0.0])
        if idioma in RITMO:
            piezas= _igualar_velocidad(piezas, m.sr, wav_out.replace('.wav', ''))
        for (a, ms, _), tr in zip(piezas, tramos):
            d= a.shape[1] / m.sr
            limites.append((tr, t0, t0 + d))
            marcas+= [{'p': x['p'], 'ini': x['ini'] + t0, 'fin': min(x['fin'], d) + t0} for x in ms]
            trozos+= [a, pausa]
            t0+= d + seg_pausa
        crudo= wav_out.replace('.wav', '_c.wav')
        torchaudio.save(crudo, torch.cat(trozos, dim=1), m.sr)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', crudo, '-ac', '1', '-ar', '44100', wav_out], check=True)
    except Exception as e:
        raise VozFallo(f'chatter: {e!r}')
    dur= _duracion(wav_out)
    por_escena= alinear(textos, marcas) if marcas else None
    if por_escena is None:
        # sin marcas fiables: reparto cada tramo (cuyos limites si conozco) por longitud de palabra
        print('  tiempos estimados por tramo', flush=True)
        if marcas:
            print('  whisper oyo: ' + ' '.join(x['p'] for x in marcas), flush=True)
        por_escena= [[] for _ in textos]
        for tr, a, b in limites:
            est= _estimar(' '.join(textos[k].strip() for k in tr), b - a)
            q= 0
            for k in tr:
                c= len(textos[k].split())
                por_escena[k]= [{'p': w['p'], 'ini': w['ini'] + a, 'fin': w['fin'] + a} for w in est[q:q + c]]
                q+= c
        if any(not r for r in por_escena):
            raise VozFallo('chatter: escena sin palabras')
    return dur, por_escena


_qwen= {}
# 23/11: voz inglesa elegida por el usuario (Qwen3-TTS 1.7B, Apache-2.0). Misma voz clonada de una
# referencia por tono; el tono sale del campo "tono_voz" del episodio o, si no hay, de la serie.
TONOS_QWEN= ('misterio', 'energia', 'humor', 'drama')
TONO_POR_SERIE= {'ep': 'humor', 'how': 'energia', 'ysi': 'energia', 'his': 'misterio'}
DIR_QWEN= os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'voz', 'qwen')


def tono_de(ep):
    t= (os.environ.get('VOZ_TONO') or ep.get('tono_voz') or TONO_POR_SERIE.get(ep.get('serie', 'ep'), 'misterio')).lower()
    return t if t in TONOS_QWEN else 'misterio'


def sintetizar_qwen(textos, idioma, wav_out, tono='misterio'):
    """Narra con Qwen3-TTS 1.7B Base clonando la referencia del tono (CPU, ~5x tiempo real).
    Mismo contrato que sintetizar_supertonic: escena a escena, palabras repartidas por letras."""
    if idioma not in ('en', 'es'):
        raise VozFallo('qwen: solo ingles y espanol')
    try:
        import numpy as np
        import soundfile as sf
        import torch
        if 'm' not in _qwen:
            from qwen_tts import Qwen3TTSModel
            torch.set_num_threads(os.cpu_count() or 4)
            _qwen['m']= Qwen3TTSModel.from_pretrained('Qwen/Qwen3-TTS-12Hz-1.7B-Base', device_map='cpu', dtype=torch.float32)
        m= _qwen['m']
        clave= tono if idioma == 'en' else 'es'
        if clave not in _qwen:
            if idioma == 'es' and os.path.exists(os.path.join(DIR_QWEN, 'es_voz.wav')):
                # 18/12: el usuario quiere para siempre la voz clonada de es_voz.wav (14 s con su texto exacto), clonada
                # ENTERA (timbre, tono y entonacion), igual que el audio de prueba que aprobo
                with open(os.path.join(DIR_QWEN, 'es_voz.txt'), encoding='utf-8-sig') as f:
                    _qwen[clave]= m.create_voice_clone_prompt(ref_audio=os.path.join(DIR_QWEN, 'es_voz.wav'), ref_text=f.read().strip())
            elif idioma == 'es':
                # 23/11: voz inglesa hablando espanol (solo el timbre); reserva si falta es_voz.wav
                _qwen[clave]= m.create_voice_clone_prompt(ref_audio=os.path.join(DIR_QWEN, 'misterio.wav'), x_vector_only_mode=True)
            else:
                with open(os.path.join(DIR_QWEN, f'{tono}.txt'), encoding='utf-8') as f:
                    _qwen[clave]= m.create_voice_clone_prompt(ref_audio=os.path.join(DIR_QWEN, f'{tono}.wav'), ref_text=f.read().strip())
        prompt= _qwen[clave]
        lengua= 'English' if idioma == 'en' else 'Spanish'
        if idioma == 'es' and len(textos) > 1 and os.environ.get('VOZ_ES_SEGUIDA', '1') != '0':
            # 18/12: en espanol el guion ENTERO de una vez (como el audio aprobado): pausas y enfasis naturales.
            # Si no sale bien, sigue abajo escena a escena con la misma voz.
            try:
                return _qwen_seguida(m, prompt, textos, wav_out)
            except Exception as e:
                print(f'  qwen seguida no valio ({e!r}): escena a escena', flush=True)
        sr= None
        trozos, limites, t0= [], [], 0.0
        for t in textos:
            torch.manual_seed(7)
            wavs, sr= m.generate_voice_clone(text=_hablado(t, idioma), language=lengua, voice_clone_prompt=prompt)
            a= np.asarray(wavs[0], dtype=np.float32).squeeze()
            a= _acortar_silencios(a, sr, 0.45)
            nz= np.where(np.abs(a) > 0.01)[0]
            if len(nz):
                a= a[max(0, nz[0] - int(sr * 0.06)):nz[-1] + int(sr * 0.06)]
            d= len(a) / sr
            limites.append((t0, t0 + d))
            pausa= np.zeros(int(sr * 0.18), dtype=np.float32)
            trozos+= [a, pausa]
            t0+= d + len(pausa) / sr
        sf.write(wav_out.replace('.wav', '_q.wav'), np.concatenate(trozos), sr)
        por_escena= _marcas_qwen(wav_out.replace('.wav', '_q.wav'), textos, limites, idioma)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', wav_out.replace('.wav', '_q.wav'), '-ac', '1', '-ar', '44100', wav_out], check=True)
    except VozFallo:
        raise
    except Exception as e:
        raise VozFallo(f'qwen: {e!r}')
    return _duracion(wav_out), por_escena


def _qwen_seguida(m, prompt, textos, wav_out, tomas=3):
    """Espanol: narra el guion entero en una sola pasada (hasta 3 tomas, semillas 11+97*t como en el PC), escucha
    cada toma con whisper, se queda con la que mejor dice el guion y reparte las palabras entre escenas."""
    import difflib
    import numpy as np
    import soundfile as sf
    import torch
    _LENG[0]= 'es'
    texto= ' '.join(_hablado(t.strip(), 'es') for t in textos)
    esperado= ''.join(_norm(w) for t in textos for w in t.split())
    tmp= wav_out.replace('.wav', '_qs.wav')
    mejor= None
    for t in range(tomas):
        torch.manual_seed(11 + 97 * t)
        wavs, sr= m.generate_voice_clone(text=texto, language='Spanish', voice_clone_prompt=prompt)
        a= np.asarray(wavs[0], dtype=np.float32).squeeze()
        nz= np.where(np.abs(a) > 0.01)[0]
        if len(nz):
            a= a[max(0, nz[0] - int(sr * 0.04)):nz[-1] + int(sr * 0.1)]
        a= _acortar_silencios(a, sr, 0.5)  # las pausas naturales se respetan; las de mas de 0,5 s se acortan
        sf.write(tmp, a, sr)
        marcas= _marcas_whisper(tmp, 'es')
        oido= ''.join(_norm(x['p']) for x in marcas)
        parecido= difflib.SequenceMatcher(None, esperado, oido, autojunk=False).ratio()
        print(f'  qwen seguida toma {t}: parecido {parecido:.3f}, {len(a) / sr:.1f} s', flush=True)
        if mejor is None or parecido > mejor[0]:
            mejor= (parecido, a, sr, marcas)
        if parecido >= 0.98:
            break
    parecido, a, sr, marcas= mejor
    if parecido < 0.93:
        raise VozFallo(f'qwen seguida: parecido {parecido:.2f}')
    por_escena= alinear(textos, marcas)
    if por_escena is None or any(not r for r in por_escena):
        raise VozFallo('qwen seguida: no cuadran las escenas')
    sf.write(tmp, a, sr)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-ac', '1', '-ar', '44100', wav_out], check=True)
    return _duracion(wav_out), por_escena


def _marcas_qwen(wav, textos, limites, idioma):
    """Subtitulos: tiempos reales por palabra con faster-whisper dentro de cada escena (los limites de escena
    son exactos porque cada escena se genera aparte). Si whisper no esta o no cuadra, reparto por letras."""
    oidas= []
    try:
        _LENG[0]= idioma
        oidas= _marcas_whisper(wav, idioma)
    except Exception as e:
        print(f'  subtitulos sin whisper ({type(e).__name__}): reparto por letras', flush=True)
    res= []
    for t, (a, b) in zip(textos, limites):
        dentro= [m for m in oidas if a - 0.05 <= (m['ini'] + m['fin']) / 2 <= b + 0.05]
        esc= None
        if dentro:
            dentro= [{'p': m['p'], 'ini': max(a, m['ini']), 'fin': min(b, m['fin'])} for m in dentro]
            al= alinear([t], dentro)
            esc= [{'p': w['p'], 'ini': max(a, w['ini']), 'fin': max(a + 0.05, w['fin'])} for w in al[0]] if al else None
        if esc is None:
            toks= t.split()
            pesos= [max(1, len(re.sub(r'\W', '', w))) for w in toks]
            tot, q, d, esc= sum(pesos), 0.0, b - a, []
            for w, pw in zip(toks, pesos):
                esc.append({'p': w, 'ini': a + d * q / tot, 'fin': a + d * (q + pw) / tot})
                q+= pw
        res.append(esc)
    return res


def _acortar_silencios(a, sr, max_s):
    """Deja como mucho max_s segundos en cada silencio interno (Qwen a veces hace pausas largas)."""
    import numpy as np
    v= max(1, int(0.02 * sr))
    out, sil= [], 0
    for i in range(0, len(a), v):
        trozo= a[i:i + v]
        if np.abs(trozo).max() > 0.01:
            sil= 0
            out.append(trozo)
        else:
            sil+= len(trozo)
            if sil <= max_s * sr:
                out.append(trozo)
    return np.concatenate(out) if out else a


_super= {}


def sintetizar_supertonic(textos, idioma, wav_out):
    """Narra el episodio con Supertonic-3 (voz M5, CPU) escena a escena y devuelve (duracion, palabras por escena).
    Cada escena se sintetiza por separado: los limites de escena son exactos y las palabras se reparten por letras."""
    try:
        import numpy as np
        import soundfile as sf
        if 'm' not in _super:
            from supertonic import TTS
            _super['m']= TTS(model='supertonic-3')
            _super['sr']= getattr(_super['m'], 'sample_rate', 44100)
        tts, sr= _super['m'], _super['sr']
        estilo= tts.get_voice_style(os.environ.get('VOZ_SUPERTONIC', 'M5'))
        pausa= np.zeros(int(sr * 0.18), dtype=np.float32)
        trozos, por_escena, t0= [], [], 0.0
        for t in textos:
            txt= _hablado(t, idioma)
            wav, _ = tts.synthesize(txt, voice_style=estilo, lang=idioma)
            a= np.asarray(wav, dtype=np.float32).squeeze()
            # recorto silencios largos de los bordes (dejo ~60 ms)
            nz= np.where(np.abs(a) > 0.01)[0]
            if len(nz):
                a= a[max(0, nz[0] - int(sr * 0.06)):nz[-1] + int(sr * 0.06)]
            d= len(a) / sr
            toks= t.split()
            pesos= [max(1, len(re.sub(r'\W', '', w))) for w in toks]
            tot, q, marcas= sum(pesos), 0.0, []
            for w, pw in zip(toks, pesos):
                marcas.append({'p': w, 'ini': t0 + d * q / tot, 'fin': t0 + d * (q + pw) / tot})
                q+= pw
            por_escena.append(marcas)
            trozos+= [a, pausa]
            t0+= d + len(pausa) / sr
        sf.write(wav_out.replace('.wav', '_s.wav'), np.concatenate(trozos), sr)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', wav_out.replace('.wav', '_s.wav'), '-ac', '1', '-ar', '44100', wav_out], check=True)
    except Exception as e:
        raise VozFallo(f'supertonic: {e!r}')
    return _duracion(wav_out), por_escena


def opciones(idioma):
    """Lista de (motor, voz) a probar en orden para un episodio completo."""
    if os.environ.get('MOTOR_VOZ') == 'supertonic':
        return [('supertonic', None)] + [('edge', v) for v in VOCES_EDGE[idioma]]
    if os.environ.get('MOTOR_VOZ') == 'edge_tts':
        # espanol: Jorge (si Microsoft corta el servicio, Supertonic M5); ingles: Supertonic M5 como siempre
        if idioma != 'es':
            # ingles: voz Qwen elegida el 23/11 (VOZ_EN=supertonic vuelve a la de antes); reserva Supertonic M5
            primero= [] if os.environ.get('VOZ_EN') == 'supertonic' else [('qwen', None)]
            return primero + [('supertonic', None)] + [('edge', v) for v in VOCES_EDGE[idioma]]
        primero= [('qwen', None)] if os.environ.get('VOZ_ES') == 'qwen' else []
        return primero + [('edge', v) for v in VOCES_EDGE[idioma]] + [('supertonic', None)]
    if os.environ.get('MOTOR_VOZ', 'edge') != 'edge':
        return [('piper', None)]
    antes= [('chatter', None)] if idioma in CHATTER else []
    return antes + [('edge', v) for v in VOCES_EDGE[idioma]] + [('piper', None)]
