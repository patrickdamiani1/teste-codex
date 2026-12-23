"""Deixa a voz de um personagem um pouco mais grave, a partir da própria voz do criador do canal.

Uso: python tools/voz_grave.py PASTA PERSONAGEM [tom=0.80] [corpo=0.92]
Pega os WAVs originais de PASTA/original/ (guardados na 1ª vez) e regrava os do personagem em PASTA.
tom: 0.80 = cerca de 3,9 semitons abaixo. corpo: 0.92 = garganta um pouco maior (timbre de adulto grande).
O método (Praat, PSOLA) mexe no tom sem trocar a entonação nem a duração. Precisa de praat-parselmouth.
"""
import sys, os, json, shutil
import numpy as np, parselmouth
from parselmouth.praat import call

d, quem = sys.argv[1:3]
tom = float(sys.argv[3]) if len(sys.argv) > 3 else 0.80
corpo = float(sys.argv[4]) if len(sys.argv) > 4 else 0.92
os.makedirs(os.path.join(d, "original"), exist_ok=True)


def mediana(s):
    f = s.to_pitch(0.01, 60, 400).selected_array["frequency"]
    return float(np.median(f[f > 0]))


for k, nome in json.load(open(os.path.join(d, "manifest.json"))).items():
    if k.split("|")[0] != quem:
        continue
    orig = os.path.join(d, "original", nome)
    if not os.path.exists(orig):
        shutil.copy(os.path.join(d, nome), orig)
    s = parselmouth.Sound(orig)
    m = mediana(s)
    g = call(s, "Change gender", 60, 400, corpo, m * tom, 1.0, 1.0)
    x = g.values[0][:s.values.shape[1]]
    rms = lambda v: np.sqrt((v ** 2).mean())
    x = x * min(rms(s.values[0]) / rms(x), 0.89 / np.abs(x).max())
    g = parselmouth.Sound(x, s.sampling_frequency)
    g.save(os.path.join(d, nome), "WAV")
    print(f"{m:5.0f} Hz -> {mediana(g):5.0f} Hz  {s.duration:.2f}s -> {g.duration:.2f}s  {k}")
