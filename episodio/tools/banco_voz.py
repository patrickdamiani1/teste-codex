"""Banco de voz: corta, das gravações dos roteiros (roteiros_voz.md), um pedaço curto de cada emoção.

O gerador de voz imita o jeito de falar dos primeiros segundos da referência. Por isso cada emoção tem a
própria referência, começando na frase mais viva, com as pausas de leitura encurtadas.

    python3 tools/banco_voz.py PASTA_DAS_GRAVACOES CORTES.json PASTA_DE_SAIDA

CORTES.json: {"susto": [["r2.wav", 20.7, 25.6], ["r2.wav", 27.4, 30.9]], ...} (arquivo, início, fim em segundos)
As gravações da voz de uma pessoa nunca vão para o repositório: ficam só em build/ (ignorada pelo git).
"""
import json, os, subprocess, sys
import numpy as np

SR = 48000


def le(p):
    o = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", p, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(o, np.float32).astype(float)


def nivel(x, k=SR // 100):
    return 20 * np.log10(np.sqrt((x[:len(x) // k * k].reshape(-1, k) ** 2).mean(1)) + 1e-7)


def corta(x, a, b, limite, folga=0.35):
    """ajusta as pontas no silêncio mais perto e encurta as pausas compridas para `limite` segundos"""
    k = SR // 100
    e = nivel(x)
    fala = e > np.percentile(e, 95) - 32
    i, j = int(a * 100), min(len(e) - 1, int(b * 100))
    while i > max(0, int((a - folga) * 100)) and fala[i]:
        i -= 1
    while i < j and not fala[i]:
        i += 1
    while j < min(len(e) - 1, int((b + folga) * 100)) and fala[j]:
        j += 1
    while j > i and not fala[j]:
        j -= 1
    i, j = max(0, i - 3), min(len(e), j + 9)
    o, m, mx = [], i, int(limite * 100)
    q = i
    while q < j:
        if not fala[q]:
            r = q
            while r < j and not fala[r]:
                r += 1
            if r - q > mx:                                   # tira o meio da pausa, com emenda macia
                o.append((m, q + mx // 2))
                m = r - mx // 2
            q = r
        else:
            q += 1
    o.append((m, j))
    return junta([x[p * k:r * k].copy() for p, r in o], 0.0)


def junta(ps, pausa):
    f = SR // 200
    for p in ps:
        p[:f] *= np.linspace(0, 1, f)
        p[-f:] *= np.linspace(1, 0, f)
    s = np.zeros(int(pausa * SR))
    return np.concatenate([y for p in ps for y in (p, s)][:-1])


def grava(p, x):
    v = np.abs(x) > np.abs(x).max() * 0.05
    x = x * min(10 ** (-21 / 20) / np.sqrt((x[v] ** 2).mean()), 0.8 / np.abs(x).max())
    c = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-c:a", "pcm_s16le", p], stdin=subprocess.PIPE)
    c.communicate(x.astype(np.float32).tobytes())


if __name__ == "__main__":
    pasta, cortes, sai = sys.argv[1:4]
    os.makedirs(sai, exist_ok=True)
    G = {}
    for nome, ts in json.load(open(cortes)).items():
        ps = []
        for f, a, b in ts:
            G[f] = G[f] if f in G else le(os.path.join(pasta, f))
            ps.append(corta(G[f], a, b, 0.26))
        x = junta(ps, 0.22)
        grava(os.path.join(sai, nome + ".wav"), x)
        print(f"{nome}: {len(x) / SR:.2f} s, fundo {np.percentile(nivel(x), 3):.0f} dB, fala {np.percentile(nivel(x), 95):.0f} dB")
