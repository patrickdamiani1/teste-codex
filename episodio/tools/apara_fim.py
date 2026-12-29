"""Tira só o silêncio (e o ruidinho solto depois dele) que sobra no começo e no fim das falas. A fala não muda.

Uso: python3 tools/apara_fim.py PASTA
"""
import sys, os, json, subprocess
import numpy as np

d, SR = sys.argv[1], 48000
for k, nome in json.load(open(os.path.join(d, "manifest.json"))).items():
    p = os.path.join(d, nome)
    x = np.frombuffer(subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", p, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).astype(np.float64)
    q = SR // 50; e = np.sqrt(np.convolve(x ** 2, np.ones(q) / q, "same")); i = np.where(e > e.max() * 0.03)[0]
    cortes = np.where(np.diff(i) > 0.7 * SR)[0]                       # silêncio longo
    fim = i[-1]
    for c in cortes:                                                 # depois dele só um pedacinho? é sobra
        if i[-1] - i[c + 1] < 0.3 * SR:
            fim = i[c]; break
    a, b = max(0, i[0] - int(0.05 * SR)), min(len(x), fim + int(0.14 * SR))
    y = x[a:b].copy(); m = int(0.06 * SR); y[-m:] *= np.linspace(1, 0, m); y[:200] *= np.linspace(0, 1, 200)
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-c:a", "pcm_s16le", p], input=y.astype(np.float32).tobytes(), check=True)
    print(f"{len(x)/SR:.2f} -> {len(y)/SR:.2f}  {k}")
