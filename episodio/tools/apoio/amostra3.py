"""trecho contínuo de um parágrafo, limpo e nivelado, para o usuário ouvir"""
import sys; sys.path[:0] = ["tools", "src"]
import numpy as np, limpa_fundo as LF, corta_bloco as CB
p, sai, a, b = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]); S = "/tmp/claude-0/s/729118619992/scratchpad/modelos/limpa"
x = LF.le(p); y, snr = LF.limpa(x, S); y = y[int(a * 48000):int(b * 48000)]; e = CB.energia(y); v = e > np.percentile(e, 95) - 30; r = np.sqrt((y[:len(v) * 480].reshape(-1, 480)[v] ** 2).mean()); y = y * (10 ** (-19 / 20) / r); pk = np.abs(y).max(); y = y * min(1.0, 0.89 / pk); n = 480; y[:n] *= np.linspace(0, 1, n); y[-9600:] *= np.cos(np.linspace(0, np.pi / 2, 9600)) ** 2; LF.grava(sai, y); print(sai, round(len(y) / 48000, 2), "s pico", round(20 * np.log10(np.abs(y).max()), 1))
