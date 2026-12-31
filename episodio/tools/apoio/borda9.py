"""EP09: procura cabeça cortada pela borda do quadro, sem desenhar nada.  python tools/apoio/borda9.py [planos...]   (ambiente bpy)
v = pedaço do rosto que aparece (1 = inteiro); topo = quanto do alto da cabeça passou da borda de cima (0 = nada, 1 = a cabeça toda). Também avisa quando aparece o corpo de alguém com a cabeça fora do quadro"""
import importlib, math, os, sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")]
import eventos9 as Ev
import numpy as np
Z, D, A = Ev.Z, Ev.D, Ev.A; REG = []; CORPO = []; uni = lambda v: np.asarray(v, float) / max(1e-9, np.linalg.norm(v))


def cab(k, o, gira, z, incl=None, inclina=0.0, sobe=0.0, piv=(0, 0, 0), r=1.0, quem=""):
    c = A(0, 0, z + sobe)
    if inclina:
        q0 = A(0, 0, 1.45 + sobe); m = A([1, 0, 0], [0, math.cos(inclina), -math.sin(inclina)], [0, math.sin(inclina), math.cos(inclina)]); c = (c - q0) @ m.T + q0
    M = Z.giro(gira) if np.ndim(gira) == 0 else gira; o = np.asarray(o, float)
    if incl:
        R = Z.giro(0, incl[0], incl[1]); o = o + k * (M @ (A(*piv) - R @ A(*piv))); M = M @ R
    REG.append((quem, o + k * (M @ c), k * r)); CORPO.append((quem, o + k * (M @ (c - A(0, 0, 0.45 * z)))))


class Q(Ev.Q):
    def pessoa(s, nome, o, gira=0.0, *a, k=None, sobe=0.0, inclina=0.0, incl=None, piv=(0, 0, 0), **q):
        fi = D.E.FICHAS.get(q.get("ficha") or nome); cr = bool(fi and fi["tipo"] == "crianca"); kk = k or (Z.KV if nome.startswith("voce") else Z.KC if cr else Z.KA); cab(kk, o, gira, 4.74 if nome.startswith("voce") else 4.45 if cr else 5.1, incl, inclina, sobe, piv, quem=nome)
        return super().pessoa(nome, o, gira, *a, k=k, sobe=sobe, inclina=inclina, incl=incl, piv=piv, **q)

    def otavio(s, o=Z.POLVO, gira=0.0, e="sorri", k=Z.KO, **q):
        cab(k, o, gira, 0.55, r=1.25, quem="otavio"); return super().otavio(o, gira, e, k, **q)


def proj(cam, p):
    c, a, ab, rol = cam; f = uni(a - c); r = uni(np.cross(f, (0, 0, 1))); u = np.cross(r, f); d = p - c; z = d @ f; t = math.tan(math.radians(ab / 2)); w = math.radians(rol); x, y = (d @ r) / (max(z, 1e-3) * t), (d @ u) / (max(z, 1e-3) * t); return x * math.cos(w) + y * math.sin(w), -x * math.sin(w) + y * math.cos(w), z, 1 / (max(z, 1e-3) * t)


def main(L):
    [importlib.import_module(os.path.splitext(f)[0]) for f in sorted(os.listdir(os.path.join(Ev.RAIZ, "blender"))) if f.startswith("cenas9_")]; F = Ev.Filme(); yy, xx = np.mgrid[-1:1:41j, -1:1:41j]; DI = (xx ** 2 + yy ** 2) <= 1; X, Y = xx[DI], yy[DI]; ruim = {}; sem = {}; err = {}; asp = 9 / 16
    for n in L or list(D.PLANO):
        p = D.PLANO[n]
        for q in range(p["q0"], p["q1"], 5):
            REG.clear(); CORPO.clear(); s = Q(F, p, q)
            try:
                D.CENA[n](s)
            except Exception as x:
                err[n] = repr(x)[:120]; break
            if getattr(s, "camera", None) is None:
                continue
            for quem, c, r in REG:
                x, y, z, e = proj(s.camera, c); R = r * e
                if z < 0.15 or R < 0.05:
                    continue
                v = float(((np.abs(x + X * R) <= 1) & (np.abs(y + Y * R) <= asp)).mean()); topo = float(np.clip((y + R - asp) / (2 * R), 0, 1)); lado = float(np.clip((abs(x) + R - 1) / (2 * R), 0, 1))
                bx, by, bz, _ = proj(s.camera, next(w for m, w in CORPO if m == quem))
                if v < 0.35 and bz > 0.15 and abs(bx) < 0.97 and abs(by) < asp * 0.97 and quem != "otavio":
                    sem.setdefault((n, quem), []).append((q - p["q0"]) / 30)
                if v > 0.02 and v < 0.985:
                    ruim.setdefault((n, quem), []).append(((q - p["q0"]) / 30, v, topo, lado, R))
    print("erros:", err)
    for (n, quem), G in sem.items():
        print(f"CORPO SEM CABEÇA {n:5s} {quem:10s} {len(G) / 6:4.1f}s | de {G[0]:.1f} a {G[-1]:.1f}")
    for (n, quem), G in ruim.items():
        G = np.array(G); d = (D.PLANO[n]["q1"] - D.PLANO[n]["q0"]) / 30; print(f"{n:5s} {quem:10s} {len(G) / 6:4.1f}s de {d:4.1f}s | aparece {G[:, 1].min():.2f}-{G[:, 1].max():.2f} | topo cortado até {G[:, 2].max():.2f} | lado até {G[:, 3].max():.2f} | raio {G[:, 4].mean():.2f} | de {G[0, 0]:.1f} a {G[-1, 0]:.1f}")


if __name__ == "__main__":
    main(sys.argv[1:])
