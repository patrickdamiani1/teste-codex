import numpy as np, wave, sys, time
sys.path[:0] = ["src"]
import ep9_previa as R
from faster_whisper import WhisperModel
w = wave.open(sys.argv[1]); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32).reshape(-1, w.getnchannels()).mean(1) / 32768; n = len(x) // 3 * 3; x = x[:n].reshape(-1, 3).mean(1)
m = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=2)
for c, (a, z) in R.FALA.items():
    y = x[int(max(0, a - 0.15) * 16000):int((z + 0.15) * 16000)]; y = np.concatenate([np.zeros(4800, np.float32), y, np.zeros(8000, np.float32)]); s, _ = m.transcribe(y, language="pt", beam_size=5, condition_on_previous_text=False); print(f"{c:10s} | {R.FALAS[c][1]:52s} | {' '.join(q.text.strip() for q in s)}")
