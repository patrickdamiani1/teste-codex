import numpy as np, wave, sys
sys.path[:0] = ["src", "tools"]
import ep9_previa as R
SR = 48000
def le(f):
    w = wave.open(f); return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32).reshape(-1, w.getnchannels()) / 32768
b, s = le("build/ep9/som_bruto.wav"), le("build/ep9/som_sem_voz.wav"); v = b - s; n = len(v); f = np.fft.rfftfreq(n, 1 / SR) + 1e-6; H = (1 / np.sqrt(1 + (300 / f) ** 6) / np.sqrt(1 + (f / 4500) ** 6))[:, None]
vb, sb = np.fft.irfft(np.fft.rfft(v, axis=0) * H, n, axis=0), np.fft.irfft(np.fft.rfft(s, axis=0) * H, n, axis=0)
rms = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9)
print("fala        início  voz   fundo  diferença  | na faixa da voz (300-4500 Hz)")
for c, (a, z) in R.FALA.items():
    i, j = int(a * SR), int(z * SR); print(f"{c:10s} {a:6.2f} {rms(v[i:j]):6.1f} {rms(s[i:j]):6.1f} {rms(v[i:j]) - rms(s[i:j]):6.1f}     | {rms(vb[i:j]) - rms(sb[i:j]):6.1f}")
k = SR // 4; e = [rms(s[i:i + k]) for i in range(0, len(s) - k, k)]
for i in range(0, len(e), 20): print(f"{i / 4:5.1f}s", " ".join(f"{x:4.0f}" for x in e[i:i + 20]))
