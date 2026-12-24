"""Deixa a fala do dono do canal com jeito de velhinho, sem efeito metálico: um pouco mais devagar e mais baixa
(como fita tocada mais lenta), com o tremor leve de voz de idoso e um sopro rouco que acompanha a fala.

Uso: python3 tools/voz_idoso.py PASTA PERSONAGEM SEMITONS TREMOR     (ex.: noel -0.8 1.0)
"""
import sys, os, json, shutil, subprocess
import numpy as np

d, quem, st, tremor = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4])
SR = 48000
os.makedirs(os.path.join(d, "original"), exist_ok=True)
for k, nome in json.load(open(os.path.join(d, "manifest.json"))).items():
    if k.split("|")[0] != quem:
        continue
    p, o = os.path.join(d, nome), os.path.join(d, "original", nome)
    if not os.path.exists(o):
        shutil.copy(p, o)
    r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", o, "-af", f"aresample={SR},asetrate={round(SR * 2 ** (st / 12))},aresample={SR}:filter_size=64",
                        "-ac", "1", "-f", "f32le", "-"], capture_output=True, check=True)
    x = np.frombuffer(r.stdout, np.float32).astype(np.float64); n = len(x); t = np.arange(n) / SR
    rng = np.random.default_rng(len(k))
    # tremor irregular: ~5 vezes por segundo, no tom (0,3 semitom) e no volume (uns 8%)
    fase = 2 * np.pi * np.cumsum(5.1 + 0.7 * np.interp(t, np.arange(0, t[-1] + 0.5, 0.25), rng.normal(0, 1, len(np.arange(0, t[-1] + 0.5, 0.25))))) / SR
    prof = tremor * 0.018 / (2 * np.pi * 5.1)
    x = np.interp(t + prof * np.sin(fase), t, x) * (1 + 0.08 * tremor * np.sin(fase + 0.8))
    # sopro: ruído suave só onde há voz
    q = SR // 50; e = np.sqrt(np.convolve(x ** 2, np.ones(q) / q, "same"))
    F = np.fft.rfft(rng.normal(0, 1, n)); f = np.fft.rfftfreq(n, 1 / SR); F *= (f > 1200) * np.exp(-((f - 2600) / 2200) ** 2)
    s = np.fft.irfft(F, n); s /= s.std() + 1e-9
    y = x + 0.045 * tremor * e * s
    y *= np.sqrt((x ** 2).mean() / (y ** 2).mean()); y *= min(1, 0.97 / np.abs(y).max())
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-c:a", "pcm_s16le", p], input=y.astype(np.float32).tobytes(), check=True)
    print(f"velhinho {k}")
