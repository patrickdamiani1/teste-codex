"""Conserta, nos cenários já assados, os triângulos grandes que ficaram com uma cor de luz só (o meio deles estava atrás de um móvel).
A posição na textura de luz é refeita a partir do triângulo vizinho do mesmo plano.   python blender/conserta_luz.py NOME..."""
import os, sys
import numpy as np
CEN = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "build", "ep8", "cenarios")


def conserta(nome, minimo=0.004):
    f = os.path.join(CEN, nome + ".npz"); z = dict(np.load(f, allow_pickle=True)); T = z["malha"].reshape(-1, 3, 16).copy(); L = z["luz"]; H, W = L.shape[:2]; p, uv = T[:, :, :3].astype(np.float64), T[:, :, 6:8].astype(np.float64); ar = 0.5 * np.linalg.norm(np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]), axis=1); deg = np.abs(uv - uv[:, :1]).max((1, 2)) < 1e-7; falta = set(np.flatnonzero(deg & (ar > minimo)).tolist()); n0 = len(falta)
    N = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]); N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12); D = (N * p[:, 0]).sum(1); chave = lambda v: (round(v[0] * 2000), round(v[1] * 2000), round(v[2] * 2000)); E = {}; perto = set()
    for i in falta:
        for v in p[i]:
            perto.add(chave(v))
    q = np.round(p * 2000).astype(np.int64); cand = np.flatnonzero(ar > minimo * 0.2)
    for i in cand:
        k = [tuple(v) for v in q[i]]
        if sum(v in perto for v in k) >= 2:
            for a, b in ((0, 1), (1, 2), (2, 0)):
                E.setdefault(frozenset((k[a], k[b])), []).append(i)
    ok = 0; muda = True; Lz = L.max(-1)
    while muda and falta:
        muda = False
        for i in list(falta):
            k = [tuple(v) for v in q[i]]
            for a, b in ((0, 1), (1, 2), (2, 0)):
                for j in E.get(frozenset((k[a], k[b])), ()):
                    if j == i or j in falta or deg[j] or N[i] @ N[j] < 0.9995 or abs(D[i] - D[j]) > 2e-3:
                        continue
                    e1, e2 = p[j, 1] - p[j, 0], p[j, 2] - p[j, 0]; G = np.array([[e1 @ e1, e1 @ e2], [e1 @ e2, e2 @ e2]]); du = np.stack([uv[j, 1] - uv[j, 0], uv[j, 2] - uv[j, 0]])
                    if abs(np.linalg.det(G)) < 1e-14:
                        continue
                    r = p[i] - p[j, 0]; co = np.linalg.solve(G, np.stack([r @ e1, r @ e2])).T; u = uv[j, 0] + co @ du
                    if u.min() < -1e-4 or u.max() > 1.0001:
                        continue
                    s = np.array([[1/3, 1/3, 1/3], [.8, .1, .1], [.1, .8, .1], [.1, .1, .8], [.45, .45, .1], [.45, .1, .45], [.1, .45, .45]]) @ u; y, x = np.clip((s[:, 1] * H).astype(int), 0, H - 1), np.clip((s[:, 0] * W).astype(int), 0, W - 1)
                    if (Lz[y, x] > 1e-5).sum() < 2:
                        continue
                    uv[i] = u; deg[i] = False; falta.discard(i); ok += 1; muda = True; break
                else:
                    continue
                break
    T[:, :, 6:8] = uv; z["malha"] = T.reshape(z["malha"].shape).astype(z["malha"].dtype); np.savez(f[:-4] + "_novo.npz", **z); os.replace(f[:-4] + "_novo.npz", f); print(nome, "grandes sem luz:", n0, "consertados:", ok, flush=True)


if __name__ == "__main__":
    for n in sys.argv[1:]:
        conserta(n)
