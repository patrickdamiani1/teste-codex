"""Figuras da capa animada do EP09 (ambiente bpy): você sentado no fundo do mar, de boa, mexendo no celular, e o seu melhor amigo vindo nadando, com a boia, para salvar você.

  python blender/capa_ep09_animada.py PASTA [res] [suave] [quem,quem...]      -> fundo.npz e um .npz por figura; quem monta a capa é tools/capa_ep09_animada.py
"""
import os, sys, math, json
import cv2, numpy as np
import capa_animada as C, diretor as D, boneco as G, elenco8 as E, elenco9 as X, elenco9b as Y
from boneco import A, uni, giro, bola, lin, passo, Tubo, Corpo, TINTA
D.LUZ.setdefault("mar_recife", ((-0.22, -0.52, 0.82), (1.0, 1.0, 1.0)))
CAM = ((-1.6, -9.0, 1.1), (1.4, 0.0, 3.0), 70, 0)                 # o cenário
FIG = ((0.0, -5.0, 1.02), (0.0, 0.0, 0.67), 34, 0)                # os bonecos: de mais longe e com mais zoom, para a cabeça não esticar perto da borda
SOL = tuple(uni(A(0.30, -0.62, 0.74))); SOL_DELE = tuple(uni(A(-0.55, -0.72, 0.52))); PONTOS = {}; FOC = 640 / math.tan(math.radians(FIG[2] / 2)); C.GRANDE.update(mao=1.0, pe=1.06)      # mão de tamanho normal
OL = A(*FIG[0]); F_ = uni(A(*FIG[1]) - OL); R_ = uni(np.cross(F_, (0, 0, 1))); U_ = np.cross(R_, F_)
em = lambda x, y, d: OL + F_ * d + R_ * ((x - 640) / FOC * d) + U_ * ((360 - y) / FOC * d)          # ponto do mundo que aparece em (x, y) de uma imagem de 1280 x 720, a d metros
marca = lambda k, p, z: PONTOS.__setitem__(k, np.asarray(p, float) - z)


def cara_celular(olha=(0.10, -0.12)):
    """de boa: olhos grandes na tela, sobrancelhas levantadas e um sorrisinho"""
    def f(B, K, *a, **kw):
        esc, cl = lin("#1B0A48"), lin("#6A4BE0")
        for lado, rx, rz, sob in ((-1, 0.228, 0.315, ((-0.66, 0.50), (-0.52, 0.60), (-0.33, 0.635), (-0.13, 0.575))), (1, 0.228, 0.315, ((0.16, 0.575), (0.36, 0.650), (0.55, 0.615), (0.69, 0.510)))):
            x, z = lado * 0.345 + olha[0], 0.04 + olha[1]; cor = lambda g: esc + (cl - esc) * (passo(-(g[..., 1] - z) / rz, 0.15, 1.05) * 0.62)[..., None]
            K.mancha(B, G.oval(x, z, rx, rz, 120), cor, 0.006, 36); K.traco(B, [(x + rx * 1.03 * math.cos(v), z + rz * 1.03 * math.sin(v)) for v in np.radians(np.linspace(158, 22, 7))], [0.05, 0.072, 0.08, 0.08, 0.08, 0.072, 0.05], TINTA, 0.012, 24)
            for dx, dz, r in ((-0.28, 0.36, 0.088), (0.36, -0.16, 0.046), (-0.02, -0.56, 0.030)):
                r = r * rz / 0.35; K.mancha(B, G.oval(x + rx * dx, z + rz * dz, r, r * 1.18, 20), "#FFFFFF", 0.020, 2)
            K.traco(B, [(p[0] + olha[0] * 0.5, p[1] + olha[1] * 0.35) for p in sob], [0.075, 0.115, 0.115, 0.075], TINTA, 0.012, 24, 12, 0.6)
            K.mancha(B, G.oval(lado * 0.62 + olha[0] * 0.7, -0.40 + olha[1] * 0.6, 0.125, 0.075, 40), "#FFB3C6", 0.004, 5)
        ox, oz = olha[0] * 0.95, olha[1] * 0.45; u = np.linspace(-1, 1, 15); K.traco(B, np.stack([ox + 0.215 * u, -0.500 + oz + 0.105 * u ** 2 - 0.02 * u], 1), 0.085, TINTA, 0.014, 60, 12)
        for l in (-1, 1):                                         # cantinhos do sorriso
            K.traco(B, [(ox + l * 0.185, -0.375 + oz), (ox + l * 0.222, -0.402 + oz), (ox + l * 0.262, -0.392 + oz)], 0.060, TINTA, 0.014, 12)
    return f


def cara_aflita(olha=(-0.10, -0.06), iris="#8A5230"):
    """prendendo o ar, de olho arregalado: sobrancelhas de preocupação, bochechas cheias e um biquinho"""
    def f(B, K, *a, **kw):
        for lado in (-1, 1):
            x, z, rx, rz = lado * 0.375 + olha[0] * 0.55, -0.045 + olha[1] * 0.4, 0.270, 0.345
            K.mancha(B, G.oval(x, z, rx + 0.045, rz + 0.045, 90), TINTA, 0.006, 24); K.mancha(B, G.oval(x, z, rx, rz, 90), "#FFFFFF", 0.012, 24); px, pz = x + olha[0], z + olha[1]
            K.mancha(B, G.oval(px, pz, 0.158, 0.205, 60), TINTA, 0.018, 12); K.mancha(B, G.oval(px, pz, 0.135, 0.180, 60), iris, 0.022, 10); K.mancha(B, G.oval(px, pz, 0.085, 0.120, 50), "#160830", 0.026, 8); K.mancha(B, G.oval(px - 0.055, pz + 0.085, 0.052, 0.064, 24), "#FFFFFF", 0.032, 3); K.mancha(B, G.oval(px + 0.05, pz - 0.075, 0.026, 0.032, 16), "#FFFFFF", 0.032, 2)
            K.traco(B, [(lado * 0.13 + olha[0] * 0.4, 0.565), (lado * 0.30 + olha[0] * 0.4, 0.530), (lado * 0.48 + olha[0] * 0.4, 0.445), (lado * 0.63 + olha[0] * 0.4, 0.330)], [0.12, 0.15, 0.14, 0.09], TINTA, 0.014, 24, 12, 0.6)
            K.mancha(B, G.oval(lado * 0.70 + olha[0] * 0.3, -0.42, 0.135, 0.10, 40), "#FF7E6B", 0.006, 5)
        ox, oz = olha[0] * 0.6, -0.545; K.mancha(B, G.oval(ox, oz, 0.115, 0.085, 50), "#560C30", 0.008, 6); K.traco(B, [(ox + 0.125 * math.cos(v), oz + 0.095 * math.sin(v)) for v in np.linspace(0, 2 * np.pi, 25)], 0.072, TINTA, 0.016, 60, 12)
    return f


def celular(B, o, M, k):
    """celular de costas para quem vê: capinha escura, câmeras e um friso claro na borda (a tela fica para -y)"""
    Q = lambda p: np.asarray(p, float) @ np.asarray(M).T * k + np.asarray(o, float); E.celular(B, o, M, k, "#2A3050"); g = np.linspace(-1, 1, 4)
    B.poe(Q(bola((-0.155, 0.045, 0.40), (0.125, 0.040, 0.165), 14, 26)), "#46507E", 0.016)
    for x, z in ((-0.155, 0.475), (-0.155, 0.325)):
        B.poe(Q(bola((x, 0.080, z), (0.062, 0.022, 0.062), 10, 20)), "#0E1022", 0.010); B.poe(Q(bola((x - 0.018, 0.102, z + 0.02), (0.017, 0.006, 0.017), 6, 10)), "#FFFFFF", 0, chapado=True)


def mochila(B, Cp, M, o, cor="#F0503F", cor2="#C9342E", tira="#2BB7A9"):
    """mochila cheia nas costas, com bolso e a alça passando pelo ombro"""
    B.poe(Corpo([(1.36, 0.60, 0.36, 0, 0.92), (1.50, 0.74, 0.47, 0, 0.95), (2.15, 0.78, 0.52, 0, 0.98), (2.85, 0.72, 0.47, 0, 0.94), (3.22, 0.54, 0.36, 0, 0.88), (3.36, 0.32, 0.20, 0, 0.84)], 30, 52, 2.7, 4, M=M, o=o).P, cor)
    B.poe(Corpo([(1.46, 0.46, 0.16, 0, 1.38), (1.60, 0.56, 0.23, 0, 1.42), (2.12, 0.56, 0.23, 0, 1.45), (2.28, 0.44, 0.14, 0, 1.40)], 16, 36, 2.7, 4, M=M, o=o).P, cor2)
    for l in (-1, 1):
        p, n = Cp.frente(A(l * 0.36, l * 0.38, l * 0.42, l * 0.48), A(3.36, 3.05, 2.70, 2.36), 0.03); B.poe(Tubo(p, 0.105, 30, 14, 4, n, 0.34).P, tira)


MAO = G.mao


def mao_por_tras(B, *a, **k):
    """mão que segura o celular por trás: o polegar fica do lado da tela, escondido (é a sexta peça da mão)"""
    n, po = [0], B.poe
    def poe(*q, **w):
        n[0] += 1; return None if n[0] == 6 else po(*q, **w)
    B.poe = poe
    try:
        return MAO(B, *a, **k)
    finally:
        B.poe = po


def ele(s, z):
    """ele sentado na areia, meio deitado para trás, com o celular nas duas mãos"""
    C.CARA[0] = cara_celular(); k = D.KV; inc = -0.28; o = z + A(-0.94, 0.0, -1.30 * k); M = A([1, 0, 0], [0, math.cos(inc), -math.sin(inc)], [0, math.sin(inc), math.cos(inc)]); q0 = A(0, 0, 1.45); oT = q0 - M @ q0
    def extra(a, Cp, Kb):
        a.parte("mochila"); mochila(a, Cp, M, oT); a.parte("celular"); celular(a, cel, giro(180, 0, 0) @ giro(0, 30, 0), 1.0); a.parte("corpo")
    cel, u, v, n = A(0.10, -1.40, 3.12), giro(180, 0, 0) @ giro(0, 30, 0) @ A(0, 0, 1), A(1, 0, 0), giro(180, 0, 0) @ giro(0, 30, 0) @ A(0, 1, 0)          # celular: centro, para cima, para o lado e para as costas dele
    def br(l, lado, alto, cot):                                  # mão aberta nas costas do celular: l = -1 a de cá, +1 a de lá
        d = uni(-l * 0.08 * v + u); w = M.T @ (cel + v * lado + u * alto + n * 0.19 - d * 0.17 - oT) - A(l * 0.58, 0.06, 3.04); return (cot, (l * w[0], w[1], w[2]), "aberta", tuple(-n * A(l, 1, 1)), tuple(d * A(l, 1, 1)))
    G.mao = mao_por_tras; a = s.ele(o, 42, ("neutro", dict(yaw=-8, pitch=-9, rol=4)), br(-1, -0.29, -0.56, (0.44, -0.55, -0.90)), br(1, 0.29, -0.58, (0.44, -0.55, -0.90)), inclina=inc, quieto=1.0, respira=0.0, som=0,
        pernas=(dict(j=(-0.50, -0.98, 2.30), p=(-0.56, -1.74, 1.30), a=0, g=-8), dict(j=(0.46, -1.12, 1.98), p=(0.60, -2.08, 1.32), a=26, g=14)), extra=extra); G.mao = MAO
    marca("cabeca", a.o_ + a.k_ * (a.M @ (M @ A(0, -0.02, 4.74) + oT)), z); marca("celular", a.o_ + a.k_ * (a.M @ A(0.10, -1.40, 3.12)), z)


def cabeca_para(M, frente, cima):
    """giro da cabeça (yaw, pitch, rol), dentro do corpo M, que deixa o rosto virado para `frente` com o topo para `cima` (no mundo)"""
    y = -uni(A(*frente)); c = A(*cima); c = uni(c - (c @ y) * y); R = M.T @ np.stack([np.cross(y, c), y, c], 1); return dict(yaw=math.degrees(math.atan2(-R[0, 1], R[1, 1])), pitch=math.degrees(math.asin(-R[2, 1])), rol=math.degrees(math.atan2(-R[2, 0], R[2, 2])))


BOLA, CABECA, ROSTO_E, CHEIA, PESCOCO, CARA_E = E.bola, E.Cabeca, E.rosto, [None], [A(0, 0, 0)], [None]; E.rosto = lambda B, K, *a, **k: (CARA_E[0] or ROSTO_E)(B, K, *a, **k)


def bola_cheia(c, r, n=24, m=32, *a, **k):
    P = BOLA(c, r, n, m, *a, **k); return CABECA.incha(CHEIA[0], P) if CHEIA[0] is not None and (n, m) == (52, 76) else P          # a cabeça dele com as bochechas cheias de ar


E.bola = bola_cheia; E.Cabeca = lambda c, *a, **k: CABECA(np.asarray(c, float) + PESCOCO[0], *a, **k)                              # quem nada olha para a frente: a cabeça vai para trás


class So:
    def __init__(s, e):
        s.e = e


def boia(B, Q, R=1.0, r=0.25):
    """boia de salvar: laranja e branca, com a cordinha"""
    n = 96; a = np.linspace(0, 2 * np.pi, n + 1); b = np.linspace(0, 2 * np.pi, 25); P = np.stack([(R + r * np.cos(b)[None]) * np.cos(a)[:, None], (R + r * np.cos(b)[None]) * np.sin(a)[:, None], np.broadcast_to(r * np.sin(b)[None], (n + 1, 25))], -1); f = (a / (2 * np.pi) * 8 + 0.5) % 2 < 1; cor = np.where(f[:, None, None], lin("#FF4B33"), lin("#FFFFFF")) * np.ones((n + 1, 25, 1)); B.poe(Q(P), cor)


def amigo(s, z):
    """o melhor amigo mergulhando, prendendo o ar, com uma mão esticada para ele"""
    C.CARA[0] = None; k = 0.186; H = uni(A(-0.93, -0.30, -0.07)); f = A(-0.10, -0.80, -0.58); f = uni(f - (f @ H) * H); y = -f; M = np.stack([np.cross(y, H), y, H], 1); o = z + em(1020, 180, 5.0) - k * (M @ A(0, 0, 2.4)); PESCOCO[0] = M.T @ A(0.26, 0.10, 0.72); CARA_E[0] = cara_aflita()
    e = dict(D.ex("medo")); e.update(cabeca_para(M, (-0.52, -0.84, -0.20), (-0.20, 0.0, 1.0)), bochecha=0.40, gx=-0.5, gy=-0.35, abre=0.0, redonda=0.0, boca_w=0.09, boca_c=-0.2)
    a = s.ator("amigo", o, k); CHEIA[0] = So(e); fi = E.FICHAS["amigo"]
    pernas = (dict(j=(-0.40, -0.46, 0.98), p=(-0.50, -0.34, 0.10), a=-58, g=-4), dict(j=(0.36, 0.06, 0.88), p=(0.42, 0.72, 0.18), a=-62, g=4))          # batendo as pernas: uma para baixo, a outra para cima
    Cc, K = E.pessoa(a, fi, ((0.34, -0.34, 0.80), (0.20, -0.42, 1.98), "aberta", tuple(M.T @ A(-0.15, -0.95, -0.35) * A(-1, 1, 1)), tuple(M.T @ uni(A(-0.95, -0.15, 0.10)) * A(-1, 1, 1))), ((0.62, 0.02, -0.52), (0.78, -0.10, -1.20), "solta", None, None), e, pernas, 0.0, 0.0, 0.0, s.T, 0.0)
    boia(a, lambda P: P @ giro(0, 12, 6).T + A(0, 0.02, 2.00), 0.98, 0.25); a.fecha(M, o, k); a.M, a.o_, a.k_ = M, o, k; CHEIA[0] = CARA_E[0] = None; PESCOCO[0] = A(0, 0, 0)
    marca("amigo", o + k * (M @ K.c), z); marca("boca", o + k * (M @ K.em(0, -0.55, 0.1)[0]), z); marca("pes", o + k * (M @ A(0, 0.5, 0.2)), z)


def peixes(s, z):
    a = s.ator("peixes", z, 1.0); L = ((560, 330, 5.4, 0.16, 0, (-1, 0.45, 0.10)), (72, 120, 5.2, 0.15, 1, (1, 0.4, 0.10)), (1108, 676, 5.4, 0.15, 3, (-1, 0.7, 0.0)))
    n = ["palhaco", *[q for q in X.PEIXES if q != "palhaco"]] if "palhaco" in X.PEIXES else list(X.PEIXES)
    for i, (x, y, d, k, c, v) in enumerate(L):
        X.peixinho(a, z + em(x, y, d), X.base(uni(R_ * v[0] + F_ * -v[1] + A(0, 0, v[2]))), k, n[c % len(n)], 1.3 * i, 0.030 * k)
    a.fecha()


QUEM = dict(peixes=peixes, amigo=amigo, ele=ele)
if __name__ == "__main__":
    pasta = sys.argv[1]; res = int(sys.argv[2]) if len(sys.argv) > 2 else 960; ss = int(sys.argv[3]) if len(sys.argv) > 3 else 1; so = sys.argv[4].split(",") if len(sys.argv) > 4 else ["fundo", *QUEM]; os.makedirs(pasta, exist_ok=True); F = D.Filme(res, ss)
    if "fundo" in so:
        np.savez(os.path.join(pasta, "fundo.npz"), **C.passes(F, "mar_recife", CAM)); print("fundo", flush=True)
    for q in so:
        if q in QUEM:
            im = C.camada(F, FIG, QUEM[q], SOL_DELE if q == "amigo" else SOL, luz=(1.16, 1.14, 1.12) if q == "amigo" else (1.0, 1.0, 1.0), fino={"ele": 1.25, "amigo": 1.25}.get(q, 0.7), dentro={"ele": 2.6, "amigo": 2.0}.get(q, 0), sombra=q == "ele"); im, so_ = im if q == "ele" else (im, None); np.savez(os.path.join(pasta, q + ".npz"), im=im, **({} if so_ is None else dict(sombra=so_))); print(q, im.shape, flush=True)
    if PONTOS:
        f = os.path.join(pasta, "pontos.json"); velho = json.load(open(f)) if os.path.exists(f) else {}; json.dump({**velho, **{k: [float(x) * 1280 / res for x in C.tela(FIG, res, v)[:2]] for k, v in PONTOS.items()}}, open(f, "w"))
