"""Genera la referencia espanola voz/qwen/es_alvaro.wav (+ .txt) con edge-tts es-ES-AlvaroNeural (misma que la prueba elegida)."""
import asyncio, subprocess, edge_tts
TXT = "Aquella noche, Toni encontró una puerta que no estaba ahí el día anterior. Dudó un segundo, respiró hondo y la abrió."
asyncio.run(edge_tts.Communicate(TXT, "es-ES-AlvaroNeural").save("ref.mp3"))
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "ref.mp3", "-ac", "1", "-ar", "24000", "voz/qwen/es_alvaro.wav"], check=True)
open("voz/qwen/es_alvaro.txt", "w", encoding="utf-8").write(TXT + "\n")
