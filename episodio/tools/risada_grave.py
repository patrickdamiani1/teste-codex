"""Deixa a risada do Roberto grave como as falas dele (tom 0,80; corpo 0,92). Uso (ambiente do praat): ENTRADA.wav SAIDA.wav"""
import sys, numpy as np, parselmouth
from parselmouth.praat import call
s = parselmouth.Sound(sys.argv[1])
f = s.to_pitch(0.01, 60, 500).selected_array["frequency"]
m = float(np.median(f[f > 0]))
y = call(s, "Change gender", 60, 500, 0.92, m * 0.80, 1.0, 1.0)
v = y.values * min(0.075 / np.sqrt((y.values ** 2).mean()), 0.85 / np.abs(y.values).max())
parselmouth.Sound(v, y.sampling_frequency).save(sys.argv[2], "WAV")
print(f"tom {m:.0f} -> {m * 0.8:.0f} Hz")
