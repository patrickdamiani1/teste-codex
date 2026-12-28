"""Corta os efeitos sonoros reais do EP08 (gravações em domínio público, CC0, do FSD50K/Freesound) para assets/sfx.

Uso: python3 tools/sons_reais.py            baixa o que faltar em build/sons8/bruto e grava os cortes
Cada som: número no Freesound, trecho, filtros, tom (semitons), quanto do som do quarto entra e o pico final.
"""
import os, math, subprocess, wave
import numpy as np
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); BRUTO = os.path.join(ROOT, "build", "sons8", "bruto"); SFX = os.path.join(ROOT, "assets", "sfx"); SR = 48000
URL = "https://huggingface.co/datasets/Fhrozen/FSD50k/resolve/main/clips/dev/%d.wav"
# nome: (id, início, fim, corta graves até, corta agudos de, tom, quarto, pico, entrada, saída)
SONS = {
    "aves_fora1": (431748, 0.0, 27.0, 1700, 11000, 0, 0.0, 0.50, 0.30, 1.0), "aves_fora2": (431746, 0.0, 10.8, 1700, 11000, 0, 0.0, 0.50, 0.30, 0.6),
    "melro1": (397061, 3.15, 6.15, 1100, 10000, 0, 0.0, 0.50, 0.15, 0.25), "melro2": (397061, 7.95, 9.75, 1100, 10000, 0, 0.0, 0.50, 0.12, 0.25),
    "macaneta": (216881, 0.36, 0.80, 120, 9000, 0, 0.25, 0.55, 0.01, 0.10), "porta_range": (216881, 0.86, 2.05, 220, 6500, -2, 0.25, 0.50, 0.03, 0.30),
    "lencol_real": (14186, 1.05, 2.05, 180, 9000, 0, 0.10, 0.45, 0.12, 0.30), "pano_real": (13849, 0.45, 1.05, 200, 9000, 0, 0.10, 0.40, 0.08, 0.20),
    "bocejo_real": (317845, 0.28, 1.40, 120, 9000, 3, 0.15, 0.50, 0.04, 0.20), "sono": (268869, 1.10, 2.05, 250, 5000, 2, 0.05, 0.40, 0.10, 0.30),
    "ar_susto": (232472, 3.45, 4.00, 150, 11000, 0, 0.18, 0.55, 0.02, 0.10), "folego1": (430627, 0.08, 0.42, 150, 7000, 2, 0.12, 0.45, 0.04, 0.10), "folego2": (430627, 0.66, 0.99, 150, 7000, 2, 0.12, 0.45, 0.04, 0.08),
    "funga1": (157163, 0.86, 1.32, 200, 10000, 2, 0.10, 0.50, 0.05, 0.12), "funga2": (157163, 3.80, 4.14, 200, 10000, 2, 0.10, 0.50, 0.03, 0.10),
    "vidro_dedo": (148949, 0.62, 1.86, 250, 4200, -5, 0.12, 0.45, 0.08, 0.20), "vidro_toque": (51038, None, 0.16, 200, 6000, -3, 0.15, 0.50, 0.002, 0.08),
    "tenis_chia": (218537, 4.00, 4.24, 500, 7000, -3, 0.25, 0.45, 0.01, 0.06)}
PASSOS = {"chinelo": (388518, 0.24, 90, 6500, 0, 0.22, 4), "tenis": (389658, 0.20, 70, 7500, 0, 0.18, 7)}          # vários passos soltos de cada gravação


def le(i):
    os.makedirs(BRUTO, exist_ok=True); f = os.path.join(BRUTO, f"{i}.wav")
    if not os.path.exists(f):
        subprocess.run(["curl", "-sSfL", "--retry", "3", "-o", f, URL % i], check=True)
    return np.frombuffer(subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", f, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).astype(float)


def filtra(x, g, a):
    X = np.fft.rfft(x, len(x) + SR // 2); f = np.fft.rfftfreq(len(x) + SR // 2, 1 / SR) + 1e-6; return np.fft.irfft(X / np.sqrt(1 + (g / f) ** 8) / np.sqrt(1 + (f / a) ** 6))[:len(x)]


def tom(x, st):
    """muda o tom junto com a velocidade, como uma fita: não deixa som de robô"""
    return x if not st else np.interp(np.arange(0, len(x) - 1, 2 ** (st / 12)), np.arange(len(x)), x)


def quarto(x, m):
    """as paredes devolvem um pouquinho do som (0,3 s)"""
    if not m:
        return x
    n = int(0.42 * SR); r = np.random.default_rng(4).standard_normal(n) * np.exp(-np.arange(n) / SR * 6.9 / 0.32); r = filtra(r, 200, 3800); r[:int(0.004 * SR)] = 0; r /= np.sqrt((r ** 2).sum()); N = len(x) + n; return np.r_[x, np.zeros(n)] + m * np.fft.irfft(np.fft.rfft(x, N) * np.fft.rfft(r, N), N)


def grava(nome, x, pico, ent, sai):
    a, b = int(ent * SR), int(sai * SR); x = x.copy(); x[:a] *= np.sin(np.linspace(0, math.pi / 2, a)) ** 2; x[-b:] *= np.cos(np.linspace(0, math.pi / 2, b)) ** 2; x *= pico / np.abs(x).max()
    with wave.open(os.path.join(SFX, nome + ".wav"), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype(np.int16).tobytes())
    print(f"{nome:12s} {len(x) / SR:5.2f} s")


def batidas(x, folga=0.16):
    """começo de cada passo"""
    k = SR // 200; e = np.sqrt((x[:len(x) // k * k].reshape(-1, k) ** 2).mean(1)); o = []
    for i in np.argsort(-e):
        if e[i] < e.max() * 0.22:
            break
        if all(abs(i - j) * k / SR > folga for j in o):
            o.append(i)
    r = []
    for i in sorted(o):
        while i > 0 and e[i - 1] > e[i] * 0.35 and e[i] > e.max() * 0.04:
            i -= 1
        r.append(i * k)
    return r


if __name__ == "__main__":
    for nome, (i, a, b, g, ag, st, q, pico, ent, sai) in SONS.items():
        x = filtra(le(i), g, ag)
        if a is None:                       # um toque só: o mais forte da gravação
            a = max(0, max(batidas(x), key=lambda j: np.abs(x[j:j + 4000]).max()) - 60) / SR; b = a + b
        grava(nome, quarto(tom(x[int(a * SR):int(b * SR)], st), q), pico, ent, sai + (0.25 if q else 0))
    for nome, (i, d, g, ag, st, q, n) in PASSOS.items():
        x = filtra(le(i), g, ag); bs = [b for b in batidas(x) if b + d * SR < len(x)]; bs = sorted(sorted(bs, key=lambda j: -np.abs(x[j:j + 6000]).max())[:n]); print(nome, "passos em", [round(b / SR, 2) for b in bs])
        for k, b in enumerate(bs):
            grava(f"{nome}{k + 1}", quarto(tom(x[max(0, b - 200):b + int(d * SR)], st), q), 0.55, 0.003, 0.22)
