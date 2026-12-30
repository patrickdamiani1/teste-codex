"""Tira o barulho de fundo de uma gravação de voz (gente falando, TV, chiado, eco da sala) sem mexer na voz.  Rede: DeepFilterNet3 (MIT/Apache 2.0), rodando com onnxruntime

Uso: python tools/limpa_fundo.py PASTA_DA_REDE ENTRADA SAIDA.wav [limite em dB]        (limite = quanto o fundo pode baixar; sem nada, tira tudo)
"""
import math, os, subprocess, sys, wave
import numpy as np
SR, N, H, NB, NF, ORD, OLHA = 48000, 960, 480, 32, 96, 5, 2
JAN = np.sin(np.pi / 2 * np.sin(np.pi * (np.arange(N) + 0.5) / N) ** 2)


def faixas():
    """quantas linhas do espectro cabem em cada uma das 32 faixas de ouvido"""
    e = lambda f: 9.265 * math.log1p(f / (24.7 * 9.265)); g = lambda n: 24.7 * 9.265 * (math.exp(n / 9.265) - 1); a, b = e(0), e(SR / 2); p, o, w = 0, 0, []
    for i in range(1, NB + 1):
        f = round(g(a + i * (b - a) / NB) / (SR / N)); n = f - p - o; o, n = (2 - n, 2) if n < 2 else (0, n); w.append(n); p = f
    w[-1] += 1; w[-1] -= sum(w) - (N // 2 + 1); return np.array(w)


W = faixas(); INI = np.r_[0, np.cumsum(W)[:-1]]; _REDE = {}


def rede(pasta):
    if pasta not in _REDE:
        import onnxruntime as o; k = o.SessionOptions(); k.intra_op_num_threads = int(os.environ.get("FIOS", 2)); _REDE[pasta] = [o.InferenceSession(f"{pasta}/{n}.onnx", k, providers=["CPUExecutionProvider"]) for n in ("enc", "erb_dec", "df_dec")]
    return _REDE[pasta]


def limpa(x, pasta, lim=None):
    """x = 48 kHz mono; devolve do mesmo tamanho"""
    n = len(x); z = np.concatenate([np.zeros(H), x, np.zeros(N * 4)]); T = (len(z) - N) // H + 1; X = np.fft.rfft(np.stack([z[i * H:i * H + N] for i in range(T)]) * JAN, axis=1) / N; a = 0.99
    e = 10 * np.log10(np.add.reduceat(np.abs(X) ** 2, INI, axis=1) / W + 1e-10); c = X[:, :NF].astype(np.complex128); st = np.linspace(-60, -90, NB); su = np.linspace(0.001, 0.0001, NF); E = np.empty((T, NB)); C = np.empty((T, NF), complex)
    for t in range(T):
        st = e[t] * (1 - a) + st * a; E[t] = (e[t] - st) / 40; su = np.abs(c[t]) * (1 - a) + su * a; C[t] = c[t] / np.sqrt(su)
    E = np.concatenate([E[OLHA:], np.zeros((OLHA, NB))]).astype(np.float32); C = np.concatenate([C[OLHA:], np.zeros((OLHA, NF))]); enc, er, df = rede(pasta)
    e0, e1, e2, e3, emb, c0, snr = enc.run(None, dict(feat_erb=E[None, None], feat_spec=np.stack([C.real, C.imag])[None].astype(np.float32)))
    m = er.run(["m"], dict(emb=emb, e3=e3, e2=e2, e1=e1, e0=e0))[0][0, 0]; k = df.run(["coefs"], dict(emb=emb, c0=c0))[0].reshape(T, NF, ORD, 2); k = k[..., 0] + 1j * k[..., 1]
    Y = X * np.repeat(m, W, axis=1); q = np.concatenate([np.zeros((ORD - 1 - OLHA, NF)), X[:, :NF], np.zeros((OLHA, NF))]); Y[:, :NF] = sum(q[i:i + T] * k[:, :, i] for i in range(ORD))
    if lim: r = 10 ** (-abs(lim) / 20); Y = X * r + Y * (1 - r)
    y = np.zeros(len(z)); f = np.fft.irfft(Y, N, axis=1) * N * JAN
    for i in range(T): y[i * H:i * H + N] += f[i]
    return y[H:H + n], snr[0, :, 0]


def le(p, sr=SR): return np.frombuffer(subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", p, "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).astype(float)


def grava(p, x, sr=SR):
    w = wave.open(p, "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes()); w.close()


if __name__ == "__main__":
    x = le(sys.argv[2]); y, snr = limpa(x, sys.argv[1], float(sys.argv[4]) if len(sys.argv) > 4 else None); grava(sys.argv[3], y); print(os.path.basename(sys.argv[3]), round(len(x) / SR, 1), "s | clareza média", round(float(np.median(snr)), 1), "dB")
