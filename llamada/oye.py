# Escucha la mezcla con Whisper y la compara con el guion frase a frase: python llamada/oye.py
import json, os; from faster_whisper import WhisperModel
AQ = os.path.dirname(os.path.abspath(__file__)); T = json.load(open(AQ + '/voz/caso1/tiempos.json')); m = WhisperModel('large-v3-turbo', device='cpu', compute_type='int8')
S, _ = m.transcribe(AQ + '/voz/caso1/mezcla.wav', language='en', word_timestamps=True, condition_on_previous_text=False); P = [(w.start, w.end, w.word.strip(), round(w.probability, 2)) for s in S for w in s.words]
R = [dict(guion=f['texto'], quien=f['quien'], ini=f['ini'], fin=f['fin'], oido=' '.join(p[2] for p in P if f['ini']-.15 <= (p[0]+p[1])/2 <= f['fin']+.15), prob=[p[3] for p in P if f['ini']-.15 <= (p[0]+p[1])/2 <= f['fin']+.15]) for f in T]
for r in R: print(r['quien'], '|', r['guion'], '|', r['oido'], '|', r['prob'])
