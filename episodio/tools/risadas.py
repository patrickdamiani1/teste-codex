"""Junta tomadas de risada (voz clonada do dono do canal, Chatterbox Turbo com [laugh]) em risadas prontas.

Uso (ambiente com librosa e praat): python tools/risadas.py PASTA_TOMADAS PASTA_SAIDA
Só corta o silêncio e emenda. A única mudada de tom é a do Roberto, igual às falas dele.
"""
import sys, os, numpy as np, librosa, soundfile as sf
ent, sai = sys.argv[1:3]
SR = 48000
RISOS = {"davi": ["b3", "a5", "a2"], "davi_curta": ["b3"], "lara": ["b1", "b5", "e2"], "lara_curta": ["b1", "b5"],
         "tiao": ["e1", "e4"], "luciana": ["b2"], "roberto": ["e3"]}


def corta(n):
    x, _ = librosa.load(f"{ent}/t_{n}.wav", sr=SR)
    e = np.convolve(np.abs(x), np.ones(960) / 960, "same")
    a = np.where(e > e.max() * 0.06)[0]
    x = x[max(0, a[0] - 960): a[-1] + 2400].copy()
    e = np.convolve(np.abs(x), np.ones(960) / 960, "same") > e.max() * 0.04
    # respiros internos com no máximo 0,16 s
    out, ini, lim = [], 0, int(0.16 * SR)
    q = np.flatnonzero(np.diff(np.r_[1, e.astype(int), 1]))
    for s, f in zip(q[::2], q[1::2]):
        if f - s > lim:
            out.append(x[ini:s + lim // 2]); ini = f - lim // 2
    out.append(x[ini:])
    return cola(out)


def cola(ps, k=480):
    y = ps[0].copy()
    r = np.linspace(0, 1, k)
    for p in ps[1:]:
        p = p.copy(); y[-k:] = y[-k:] * (1 - r) + p[:k] * r
        y = np.r_[y, p[k:]]
    return y


os.makedirs(sai, exist_ok=True)
for nome, ts in RISOS.items():
    ps = [corta(n) for n in ts]
    ps = [p * 0.075 / np.sqrt((p ** 2).mean()) for p in ps]
    y = cola(ps)
    if nome == "roberto":
        import parselmouth
        from parselmouth.praat import call
        s = parselmouth.Sound(y.astype(float), SR)
        f = s.to_pitch(0.01, 60, 500).selected_array["frequency"]
        y = call(s, "Change gender", 60, 500, 0.92, float(np.median(f[f > 0])) * 0.80, 1.0, 1.0).values[0]
    y = y * min(1, 0.85 / np.abs(y).max())
    y[-2400:] *= np.linspace(1, 0, 2400)
    sf.write(f"{sai}/{nome}.wav", y, SR, subtype="PCM_16")
    print(f"{nome}: {len(y) / SR:.2f}s  rms={np.sqrt((y ** 2).mean()):.3f}")
