"""medidas em janelas de 0,4 s (de 0,1 em 0,1 s) para separar a fala de verdade da fala que soou robótica.  praat: python ep10_janelas.py SAIDA.npz limpa|nada PADRÃO... """
import glob, os, sys, numpy as np
sys.path[:0] = ["tools"]; import limpa_fundo as LF, mede_palavras as MP
REDE = "/tmp/claude-0/s/729118619992/scratchpad/modelos/limpa"

def janelas(x):
    q = x[:len(x) // 240 * 240].reshape(-1, 240); r = 10 * np.log10((q ** 2).mean(1) + 1e-12); v = r > np.percentile(r, 95) - 24; x = x * 0.1 / np.sqrt((q[v] ** 2).mean() + 1e-12)          # mesmo volume para todo mundo
    F, H, L, P = MP.trilhas(x); e = L.max(1); viva = e > np.percentile(e, 95) - 30; f = np.where(F > 0, F, np.nan); st = 12 * np.log2(f / (np.nanmedian(f) if (F > 0).any() else 100)); Q = L - L.mean(1, keepdims=True); D = np.abs(np.diff(Q, axis=0, prepend=Q[:1])); O, T = [], []
    for i in range(0, max(1, len(F) - 39), 10):
        j = slice(i, i + 40); v = viva[j]
        if v.sum() < 24 or (F[j] > 0).sum() < 12: continue
        q, d, s = Q[j][v], D[j][v].reshape(v.sum(), 8, 5).mean(2), st[j]; ds = np.diff(s); ok = ~np.isnan(ds) & (np.abs(ds) < 3); ds = ds[ok]; h = H[j][(F[j] > 0) & (H[j] > -100)]; dd = np.diff(ds) if len(ds) > 2 else np.zeros(1); par = np.convolve(np.abs(ds) < 0.12, np.ones(6), "valid").max() / 6 if len(ds) >= 6 else 0
        O.append(np.r_[q.mean(0), q.std(0), d.mean(0), d.std(0), np.nanpercentile(s, 90) - np.nanpercentile(s, 10), np.abs(ds).mean() if len(ds) else 0, np.abs(dd).mean(), par, h.mean() if len(h) else 0, h.std() if len(h) else 0, (F[j] > 0).mean(), v.mean()]); T.append(i * 0.01)
    return np.array(O, np.float32).reshape(-1, 104), np.array(T, np.float32)

if __name__ == "__main__":
    X, G, T = [], [], []
    A = sorted(p for q in sys.argv[3:] for p in glob.glob(q))
    for p in A:
        x = LF.le(p); x = LF.limpa(x, REDE)[0] if sys.argv[2] == "limpa" else x; x = x[:len(x) // 2 * 2].reshape(-1, 2).mean(1); o, t = janelas(x); X.append(o); T.append(t); G += [os.path.basename(p)] * len(o)
    np.savez(sys.argv[1], X=np.concatenate(X), T=np.concatenate(T), G=np.array(G)); print(sys.argv[1], len(A), "arquivos", len(G), "janelas")
