"""Prueba de acento de Espana para la voz Qwen en espanol. Solo genera mp3 de muestra (no toca produccion)."""
import asyncio, os, subprocess, sys
import numpy as np, soundfile as sf, torch
from qwen_tts import Qwen3TTSModel

TXT = ("Día diecinueve. Toni debe ciento cuarenta y ocho euros y se acaba de quedar encerrado. "
       "Su baño ahora es un escape room. Quince euros por jugador. "
       "Se apuntan cuatro. Toni los encierra y pone el cronómetro. "
       "Salen en dos minutos. La llave estaba pegada en el espejo. Se le olvidó esconderla.")
REF_TXT = "Aquella noche, Toni encontró una puerta que no estaba ahí el día anterior. Dudó un segundo, respiró hondo y la abrió."
INSTRUCT = ("Narrador masculino de unos 30 años, de Madrid, España. Acento castellano peninsular: pronuncia la z y la c "
            "como en España. Voz cálida y natural, ritmo ágil y fluido, tono de youtuber contando una historia, sin susurros.")
OUT = "muestras_acento"; os.makedirs(OUT, exist_ok=True)
torch.set_num_threads(os.cpu_count() or 4)

def guardar(nombre, wav, sr):
    w = os.path.join(OUT, nombre + ".wav"); sf.write(w, np.asarray(wav, dtype=np.float32).squeeze(), sr)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", w, "-b:a", "128k", w[:-4] + ".mp3"], check=True)
    print("hecho", nombre, flush=True)
    return w

def clon(m, prompt, nombre):
    torch.manual_seed(7)
    wavs, sr = m.generate_voice_clone(text=TXT, language="Spanish", voice_clone_prompt=prompt)
    guardar(nombre, wavs[0], sr)

paso = sys.argv[1]
if paso == "edge":
    import edge_tts
    asyncio.run(edge_tts.Communicate(TXT, "es-ES-AlvaroNeural").save(os.path.join(OUT, "5_edge_alvaro_espana.mp3")))
    asyncio.run(edge_tts.Communicate(REF_TXT, "es-ES-AlvaroNeural").save("ref_alvaro.mp3"))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "ref_alvaro.mp3", "-ac", "1", "-ar", "24000", "ref_alvaro.wav"], check=True)
elif paso == "diseno":
    m = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign", device_map="cpu", dtype=torch.float32)
    torch.manual_seed(7)
    wavs, sr = m.generate_voice_design(text=TXT, language="Spanish", instruct=INSTRUCT)
    guardar("2_qwen_disenada_espana", wavs[0], sr)
    torch.manual_seed(7)
    wavs, sr = m.generate_voice_design(text=REF_TXT, language="Spanish", instruct=INSTRUCT)
    sf.write("ref_disenada.wav", np.asarray(wavs[0], dtype=np.float32).squeeze(), sr)
elif paso == "base":
    m = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-Base", device_map="cpu", dtype=torch.float32)
    clon(m, m.create_voice_clone_prompt(ref_audio="voz/qwen/misterio.wav", x_vector_only_mode=True), "1_qwen_actual")
    if os.path.exists("ref_disenada.wav"):
        clon(m, m.create_voice_clone_prompt(ref_audio="ref_disenada.wav", ref_text=REF_TXT), "3_qwen_disenada_fija")
    if os.path.exists("ref_alvaro.wav"):
        clon(m, m.create_voice_clone_prompt(ref_audio="ref_alvaro.wav", ref_text=REF_TXT), "4_qwen_clon_alvaro")
