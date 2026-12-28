"""Acabamento da voz feita no computador, para soar gravada no mesmo celular da voz de verdade.

  casa(x, ref) -> aproxima o brilho de cada faixa ao da gravação de verdade (no máximo 5 dB, bem suave)
  ar(x, ref)   -> o gerador só vai até 12 kHz; devolve o "ar" de cima (s, f, respiração) no nível da gravação
  pontas(x)    -> corta o silêncio das pontas sem comer a respiração nem o fim da palavra
"""
import numpy as np
from banco_voz import SR, nivel

N, H = 2048, 512
JAN = np.hanning(N + 1)[:-1]
FREQ = np.fft.rfftfreq(N, 1 / SR)


def _quadros(x):
    x = np.concatenate([np.zeros(N), x, np.zeros(N)])
    return np.stack([np.fft.rfft(x[i:i + N] * JAN) for i in range(0, len(x) - N, H)])


def _volta(Q, n):
    o = np.zeros(len(Q) * H + N)
    s = np.zeros_like(o)
    for k, q in enumerate(Q):
        o[k * H:k * H + N] += np.fft.irfft(q, N) * JAN
        s[k * H:k * H + N] += JAN ** 2
    return (o / np.maximum(s, 1e-3))[N:N + n]


def _media(Q):
    """energia média por frequência, só nos quadros com voz, em dB, alisada em 1/3 de oitava"""
    e = 10 * np.log10((np.abs(Q) ** 2).sum(1) + 1e-12)
    P = (np.abs(Q[e > np.percentile(e, 95) - 25]) ** 2).mean(0)
    o = np.empty(len(FREQ))
    for i, f in enumerate(FREQ):
        a, b = np.searchsorted(FREQ, [f / 2 ** (1 / 6), f * 2 ** (1 / 6)])
        o[i] = 10 * np.log10(P[min(a, i):max(b, i + 1)].mean() + 1e-14)
    q = (FREQ > 400) & (FREQ < 3000)
    return o - o[q].mean()


def casa(x, ref, maximo=5.0, forca=0.7):
    X = _quadros(x)
    d = np.clip((_media(_quadros(ref)) - _media(X)) * forca, -maximo, maximo)
    d[FREQ > 11000] = d[np.searchsorted(FREQ, 11000)]
    d[FREQ < 90] = 0
    return _volta(X * 10 ** (np.convolve(np.pad(d, 6, "edge"), np.ones(13) / 13, "valid") / 20), len(x))


def ar(x, ref, corte=11300, sobe=5600):
    """copia a parte alta (s, f, ar) para cima do corte e ajusta o nível pelo da gravação de verdade"""
    n = len(x)
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(n, 1 / SR)
    k, i0 = int(round(sobe * n / SR)), np.searchsorted(f, corte)
    alto = np.arange(i0, min(len(f), i0 + k))
    Y = X.copy()
    Y[alto] = X[alto - k]                                    # desloca a faixa inteira: o tempo de cada som fica igual
    Y[i0 + k:] = 0
    m, r = _media(_quadros(np.fft.irfft(Y, n))), _media(_quadros(ref))
    q = (FREQ >= corte) & (FREQ < corte + sobe)
    g = np.clip(r[q] - m[q], -40, 6)
    g = np.interp(f[alto], FREQ[q], np.convolve(np.pad(g, 10, "edge"), np.ones(21) / 21, "valid"))
    s = np.clip((f[alto] - corte) / 700, 0, 1)
    Y[alto] = X[alto] * (1 - s) + Y[alto] * 10 ** (g / 20) * s * np.clip((corte + sobe - f[alto]) / 900, 0, 1)
    return np.fft.irfft(Y, n)


def pontas(x, antes=0.05, depois=0.12, queda=34):
    k = SR // 100
    e = nivel(x)
    v = np.where(e > np.percentile(e, 95) - queda)[0]
    a, b = max(0, int((v[0] / 100 - antes) * SR)), min(len(x), int(((v[-1] + 1) / 100 + depois) * SR))
    y = x[a:b].copy()
    f = int(0.012 * SR)
    y[:f] *= np.linspace(0, 1, f)
    f = int(min(0.08, depois) * SR)
    y[-f:] *= np.linspace(1, 0, f)
    return y
