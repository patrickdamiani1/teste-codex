"""Figuras da capa animada do EP09 (ambiente bpy): você dentro d'água, sem entender, esticando a mão para o seu fôlego (a bolha dourada) na ponta do tentáculo do Otávio, e o Beto, o fiscal, desconfiado.

  python blender/capa_ep09_animada.py PASTA [res] [suave] [quem,quem...]      -> fundo.npz e um .npz por figura; quem monta a capa é tools/capa_ep09_animada.py
"""
import os, sys, math, json
import cv2, numpy as np
import capa_animada as C, diretor as D, boneco as G, elenco8 as E, elenco9 as X, elenco9b as Y
from boneco import A, uni, giro, bola, Tubo
D.LUZ.setdefault("mar_recife", ((-0.22, -0.52, 0.82), (1.0, 1.0, 1.0)))
CAM = ((0.35, -9.3, 2.35), (0.10, -3.0, 2.95), 66, 0); FR, DI, GI = C.olhar(CAM); SOL = tuple(uni(-0.62 * DI - 0.42 * FR + A(0, 0, 0.72))); PONTOS = {}; FOC = 640 / math.tan(math.radians(CAM[2] / 2))
OL = A(*CAM[0]); F_ = uni(A(*CAM[1]) - OL); R_ = uni(np.cross(F_, (0, 0, 1))); U_ = np.cross(R_, F_)
em = lambda x, y, d: OL + F_ * d + R_ * ((x - 640) / FOC * d) + U_ * ((360 - y) / FOC * d)          # ponto do mundo que aparece em (x, y) de uma imagem de 1280 x 720, a d metros
marca = lambda k, p, z: PONTOS.__setitem__(k, np.asarray(p, float) - z)


def ele(s, z):
    """ele boia de olho arregalado, com uma mão na cabeça e a outra esticada para a bolha"""
    C.CARA[0] = C.cara_confusa((0.095, -0.025), "ha"); K = D.KV; c = em(318, 283, 3.62)
    a = s.ele(z + c - A(0, 0, 4.74 * K), GI + 20, ("neutro", dict(yaw=10, pitch=5, rol=-7)), ((1.02, -0.24, 0.56), (0.88, -0.70, 1.52), "aberta", (-0.50, 0.85, 0), (-0.62, 0.0, 1)), ((0.92, -0.42, -0.10), (1.66, -0.86, 0.44), "aberta", (0.1, -1, 0.1), (0.95, -0.15, 0.55)), incl=(4, -6), piv=(0, 0, 2.6), quieto=1.0, som=0,
        pernas=(dict(j=(-0.44, -0.44, 0.92), p=(-0.52, 0.02, 0.10), a=-22, g=-14), dict(j=(0.44, -0.12, 0.84), p=(0.62, 0.52, 0.26), a=-52, g=16)))
    marca("cabeca", a.o_ + a.k_ * (a.M @ A(0, -0.02, 4.74)), z)


CARA_P = ["bravo", dict(yaw=-6, pitch=0.0, gx=-0.70, gy=-0.10, boca_c=0.8, boca_w=0.34, olho=1.1, palp=0.0)]


def polvo(s, z):
    """o Otávio gigante, atrás, segurando a bolha dourada"""
    C.CARA[0] = None; k = 1.0; d = 5.6; o = z + em(960, 396, d); w = lambda x, y, e: z + em(x, y, e); g = GI - 14
    a = s.ator("otavio", o, k); M = giro(g, 2, -4); q = lambda *P: [(p - o) @ M / k for p in P]; e = dict(D.ex(CARA_P[0])); e.update(CARA_P[1])
    T = {7: q(o + M @ A(-0.42, -0.10, -0.72), w(800, 610, 5.1), w(690, 640, 4.6), w(610, 560, 4.3), w(604, 450, 4.2), w(622, 372, 4.2)), 0: q(o + M @ A(0.42, -0.10, -0.72), w(1110, 640, 5.0), w(1210, 560, 4.7), w(1236, 440, 4.6), w(1190, 372, 4.6), w(1160, 410, 4.5)),
         1: q(o + M @ A(0.55, 0.05, -0.80), w(1160, 720, 5.2), w(1290, 700, 5.0), w(1330, 600, 5.0), w(1290, 540, 5.0))}
    Y.otavio(a, e, 1.4, T, sem=(2, 3, 4, 5, 6)); a.fecha(M, o, k); marca("polvo", o, z); marca("ponta", w(622, 372, 4.2), z); i = 0
    for j, (n, m) in enumerate(a.F):                              # a viseira é uma peça inteira aqui: ganha sombra e contorno, e a cabeça não aparece por trás dela
        if np.abs(a.V[i:i + n * m, 6:9] - G.lin("#46E6B0")).max() < 1e-3:
            a.marca[j] = (a.marca[j][0], False, True); a.V[i:i + n * m, 9] = 0.7
        elif not a.marca[j][1] and np.abs(a.V[i:i + n * m, 6:9] - G.lin("#F0503F")).max() > 1e-3:
            a.V[i:i + n * m, 9] = np.minimum(a.V[i:i + n * m, 9], 0.7)     # pele lisa: sem dobra de pano (só a gravata tem)
        i += n * m


def beto(s, z):
    C.CARA[0] = None; k = 0.30; o = z + em(512, 598, 3.9); a = s.ator("beto", o, k); e = dict(D.ex("bravo")); e.update(yaw=0, pitch=8, gx=-0.45, gy=0.35); Y.beto(a, e, 0.22, 0.4, 1.0); a.fecha(giro(GI - 22, 6, 5), o, k * 1.1); marca("beto", o, z)


def peixes(s, z):
    """peixinhos de olho na confusão"""
    a = s.ator("peixes", z, 1.0); L = ((96, 236, 5.4, 0.50, 0, (1, 0.45, -0.10)), (78, 330, 5.2, 0.42, 1, (1, 0.4, 0.10)), (704, 226, 7.4, 0.46, 3, (-1, 0.7, 0.0)), (1204, 104, 6.8, 0.56, 4, (-1, 0.6, -0.05)))
    n = ["palhaco", *[q for q in X.PEIXES if q != "palhaco"]] if "palhaco" in X.PEIXES else list(X.PEIXES)
    for i, (x, y, d, k, c, v) in enumerate(L):
        X.peixinho(a, z + em(x, y, d), X.base(uni(R_ * v[0] + F_ * -v[1] + A(0, 0, v[2]))), k, n[c % len(n)], 1.3 * i, 0.018)
    a.fecha()


QUEM = dict(peixes=peixes, polvo=polvo, beto=beto, ele=ele)
if __name__ == "__main__":
    pasta = sys.argv[1]; res = int(sys.argv[2]) if len(sys.argv) > 2 else 960; ss = int(sys.argv[3]) if len(sys.argv) > 3 else 1; so = sys.argv[4].split(",") if len(sys.argv) > 4 else ["fundo", *QUEM]; os.makedirs(pasta, exist_ok=True); F = D.Filme(res, ss)
    if "fundo" in so:
        np.savez(os.path.join(pasta, "fundo.npz"), **C.passes(F, "mar_recife", CAM)); print("fundo", flush=True)
    for q in so:
        if q in QUEM:
            im = C.camada(F, CAM, QUEM[q], SOL, fino={"ele": 1.25, "polvo": 1.45, "beto": 1.35}.get(q, 1.3), dentro={"ele": 2.6, "polvo": 2.2, "beto": 1.8}.get(q, 0)); np.savez(os.path.join(pasta, q + ".npz"), im=im); print(q, im.shape, flush=True)
    if PONTOS:
        f = os.path.join(pasta, "pontos.json"); velho = json.load(open(f)) if os.path.exists(f) else {}; json.dump({**velho, **{k: [float(x) * 1280 / res for x in C.tela(CAM, res, v)[:2]] for k, v in PONTOS.items()}}, open(f, "w"))
