"""Tira os pontinhos pretos do babado dos toldos nos cenários já assados (o disco e a tira ficam no mesmo plano e a luz gravada saiu manchada).
A frente e as costas do babado passam a usar uma cor de luz limpa só.   python blender/conserta_toldo.py [NOME...]"""
import os, sys
import numpy as np
CEN = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "build", "ep8", "cenarios")
TOLDOS = {"mar_pier_festa": [(3.20, -0.08, 3.57, 2.9, 1.2, 9)], "vila": [(-8.0, 4.15, 2.62, 3.5, 1.05, 9), "FLORES"], "vila_tarde": [(-8.0, 4.15, 2.62, 3.5, 1.05, 9), "FLORES"]}


def conserta(nome, flores=None):
    f = os.path.join(CEN, nome + ".npz"); f = os.path.realpath(f); z = dict(np.load(f, allow_pickle=True)); T = z["malha"].reshape(-1, 3, 16).copy(); L = z["luz"]; H, W = L.shape[:2]; P = T[:, :, :3].astype(np.float64); c = P.mean(1); N = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12); tot = 0
    for q in TOLDOS[nome]:
        x, y, zz, w, d, n = flores if q == "FLORES" else q; yb = y - d; r = w / n / 2
        for i in range(n):
            qx = x - w / 2 + w * (i + 0.5) / n; dentro = (np.abs(c[:, 0] - qx) < r * 1.02) & (np.abs(c[:, 1] - yb) < 0.03) & (c[:, 2] > zz - 0.25 - r * 1.05) & (c[:, 2] < zz - 0.14)
            for s in (-1, 1):
                t = np.flatnonzero(dentro & (N[:, 1] * s > 0.9))
                if not len(t):
                    continue
                am = []
                for j in t:                                      # amostras só na metade de baixo, onde nada se sobrepõe
                    for b in ((1/3, 1/3, 1/3), (.6, .2, .2), (.2, .6, .2), (.2, .2, .6)):
                        p = np.array(b) @ P[j]
                        if p[2] < zz - 0.27:
                            u = np.array(b) @ T[j, :, 6:8]; am.append((*u, *L[min(H - 1, int(u[1] * H)), min(W - 1, int(u[0] * W))]))
                if not am:
                    continue
                am = np.array(am, float); lu = am[:, 2:].sum(1); k = np.argsort(lu)[int(len(lu) * 0.6)]; T[t, :, 6:8] = am[k, :2]; tot += len(t)
    z["malha"] = T.reshape(z["malha"].shape).astype(z["malha"].dtype); np.savez(f[:-4] + "_novo.npz", **z); os.replace(f[:-4] + "_novo.npz", f); print(nome, "triângulos do babado limpos:", tot, flush=True)


if __name__ == "__main__":
    fl = [float(v) for v in os.environ.get("FLORES", "").split(",") if v]
    for n in sys.argv[1:] or TOLDOS:
        conserta(n, (*fl, 9) if fl else None)
