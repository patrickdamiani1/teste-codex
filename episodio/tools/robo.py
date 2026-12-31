"""Dá uma nota de "voz de gente" para cada pedaço de 0,4 s de uma fala: aprende a diferença entre as gravações de verdade do dono do canal e as vozes que soaram robóticas.
Acima de 0 = mais perto da voz de verdade; abaixo de 0 = mais perto da robótica.  A voz aprovada do EP09 dá 1,8 e a gravação de verdade 2,2.

  PRAAT/bin/python tools/robo.py mede SAIDA.npz limpa|nada ARQUIVO.wav...              (limpa = tira o fundo antes)
  CB/bin/python tools/robo.py treina MODELO.pkl REAL.npz ROBO.npz [ROBO.npz...]
  CB/bin/python tools/robo.py nota MODELO.pkl MEDIDAS.npz SAIDA.json
"""
import json, os, pickle, sys, warnings
import numpy as np
warnings.filterwarnings("ignore"); sys.path[:0] = ["src", "tools"]


def janelas(x):
    """104 medidas em janelas de 0,4 s, de 0,1 em 0,1 s: timbre, variação, movimento do som, tom, tremido e harmonia"""
    import mede_palavras as MP
    q = x[:len(x) // 240 * 240].reshape(-1, 240); r = 10 * np.log10((q ** 2).mean(1) + 1e-12); v = r > np.percentile(r, 95) - 24; x = x * 0.1 / np.sqrt((q[v] ** 2).mean() + 1e-12)          # mesmo volume para todo mundo
    F, H, L, P = MP.trilhas(x); e = L.max(1); viva = e > np.percentile(e, 95) - 30; f = np.where(F > 0, F, np.nan); st = 12 * np.log2(f / (np.nanmedian(f) if (F > 0).any() else 100)); Q = L - L.mean(1, keepdims=True); D = np.abs(np.diff(Q, axis=0, prepend=Q[:1])); O, T = [], []
    for i in range(0, max(1, len(F) - 39), 10):
        j = slice(i, i + 40); v = viva[j]
        if v.sum() < 24 or (F[j] > 0).sum() < 12: continue
        q, d, s = Q[j][v], D[j][v].reshape(v.sum(), 8, 5).mean(2), st[j]; ds = np.diff(s); ok = ~np.isnan(ds) & (np.abs(ds) < 3); ds = ds[ok]; h = H[j][(F[j] > 0) & (H[j] > -100)]; dd = np.diff(ds) if len(ds) > 2 else np.zeros(1); par = np.convolve(np.abs(ds) < 0.12, np.ones(6), "valid").max() / 6 if len(ds) >= 6 else 0
        O.append(np.r_[q.mean(0), q.std(0), d.mean(0), d.std(0), np.nanpercentile(s, 90) - np.nanpercentile(s, 10), np.abs(ds).mean() if len(ds) else 0, np.abs(dd).mean(), par, h.mean() if len(h) else 0, h.std() if len(h) else 0, (F[j] > 0).mean(), v.mean()]); T.append(i * 0.01)
    return np.array(O, np.float32).reshape(-1, 104), np.array(T, np.float32)


def tabela(n):
    d = np.load(n); return d["X"], d["G"], d["T"]


def treina(sai, real, *robo):
    from sklearn.linear_model import LogisticRegression; from sklearn.metrics import roc_auc_score; from sklearn.pipeline import make_pipeline; from sklearn.preprocessing import StandardScaler
    novo = lambda: make_pipeline(StandardScaler(), LogisticRegression(C=0.02, max_iter=500)); R, G, _ = tabela(real); N = np.concatenate([tabela(q)[0] for q in robo]); X = np.concatenate([R, N]); y = np.r_[np.ones(len(R)), np.zeros(len(N))]; w = np.where(y > 0, 1 / len(R), 1 / len(N)); w *= len(w) / w.sum(); f = np.r_[[int(g[1]) if g[1:2].isdigit() else sum(map(ord, g)) % 7 + 1 for g in G], np.arange(len(N)) * 7 // len(N) + 1]; p = np.zeros(len(y))
    for k in np.unique(f): t = f == k; p[t] = novo().fit(X[~t], y[~t], logisticregression__sample_weight=w[~t]).decision_function(X[t])
    print("acerto (1 = perfeito):", round(roc_auc_score(y, p, sample_weight=w), 3), "| de verdade", np.percentile(p[y > 0], (5, 50, 95)).round(2), "| robótica", np.percentile(p[y == 0], (5, 50, 95)).round(2)); pickle.dump(novo().fit(X, y, logisticregression__sample_weight=w), open(sai, "wb"))


def nota(modelo, med, sai):
    X, G, T = tabela(med); p = pickle.load(open(modelo, "rb")).decision_function(X); O = {}
    for g, t, v in zip(G, T, p): O.setdefault(str(g), []).append([round(float(t), 2), round(float(v), 2)])
    json.dump(O, open(sai, "w"))


def mede(sai, modo, *A):
    import limpa_fundo as LF; X, G, T = [], [], []; rede = os.environ.get("REDE", "")
    for p in sorted(A):
        x = LF.le(p); x = LF.limpa(x, rede)[0] if modo == "limpa" else x; o, t = janelas(x[:len(x) // 2 * 2].reshape(-1, 2).mean(1)); X.append(o); T.append(t); G += [os.path.basename(p)] * len(o)
    np.savez(sai, X=np.concatenate(X), T=np.concatenate(T), G=np.array(G))


if __name__ == "__main__":
    dict(mede=mede, treina=treina, nota=nota)[sys.argv[1]](*sys.argv[2:])
