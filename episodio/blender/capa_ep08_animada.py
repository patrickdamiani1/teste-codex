"""Figuras da capa animada do EP08 (ambiente bpy): você confuso, com a mão ficando transparente no meio da rua, a mãe assustada apontando, o amigo e o cachorro sem entender.

  python blender/capa_ep08_animada.py PASTA [res] [suave] [quem,quem...]      -> fundo.npz e um .npz por figura; quem monta a capa é tools/capa_ep08_animada.py
"""
import os, sys, math, json
import cv2, numpy as np
import capa_animada as C, diretor as D, boneco as G, elenco8 as E
from boneco import A, uni, giro, bola, Tubo
CAM = ((6.6, -2.7, 0.75), (-4.0, 0.95, 1.90), 72, 0); FR, DI, GI = C.olhar(CAM); SOL = tuple(uni(-0.62 * DI - 0.42 * FR + A(0, 0, 0.72))); PONTOS = {}
onde = lambda longe, lado, z=0.0: A(CAM[0][0], CAM[0][1], 0) + FR * longe + DI * lado + A(0, 0, z)
do_corpo = lambda a, p: a.o_ + a.k_ * (a.M @ A(*p)) - A(0, 0, C.ALTO)


def ele(s, z):
    """ele olha a mão ficando transparente e coça a cabeça sem entender"""
    C.CARA[0] = C.cara_confusa((-0.09, -0.05)); C.GRANDE["mao_e"] = 1.0; cot, pul, dd = (0.84, -0.46, -0.78), (1.54, -0.96, 0.08), (0.34, -0.22, 1)         # esta mão está mais perto da câmera: com 1,0 as duas ficam do mesmo tamanho na imagem
    a = s.ele(z + onde(3.12, -0.66), GI + 12, ("neutro", dict(yaw=-18, pitch=-6, rol=9)), (cot, pul, "aberta", (0.12, -1, 0.05), dd), ((1.02, -0.24, 0.56), (0.86, -0.76, 1.52), "aberta", (-0.50, 0.85, 0), (-0.62, 0.0, 1)), incl=(-3, -4), quieto=1.0, som=0,
        pernas=(dict(j=(-0.46, -0.24, 0.96), p=(-0.56, -0.12, 0.0), a=0, g=-20), dict(j=(0.46, -0.20, 0.98), p=(0.60, 0.10, 0.0), a=0, g=22)))
    om = A(-0.58, 0.06, 3.04); v = lambda q: om + A(-q[0], q[1], q[2]); w = v(pul); PONTOS.update(cabeca=do_corpo(a, (0, -0.02, 4.74)), ombro=do_corpo(a, om), cotovelo=do_corpo(a, v(cot)), pulso=do_corpo(a, w), dedos=do_corpo(a, w + uni(A(*dd)) * 1.1))


def some(lugar, P):
    """quanto cada ponto dele aparece: a mão bem transparente, como no episódio, e a manga voltando aos poucos até o cotovelo"""
    if lugar == "mao_e":
        return np.full(len(P), 0.38)
    if lugar != "braco_e":
        return np.ones(len(P))
    o, c, w = (PONTOS[k] for k in ("ombro", "cotovelo", "pulso")); d = []
    for a, b in ((o, c), (c, w)):
        u = np.clip((P - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1); d.append((np.linalg.norm(P - a - u[:, None] * (b - a), axis=1), u))
    t = np.where(d[1][0] < d[0][0], d[1][1], 0.0); return 1 - 0.54 * G.passo(t, 0.08, 0.95)


def mae(s, z):
    C.CARA[0] = C.cara_mae(); a = s.mae(z + onde(3.12, 1.36), GI - 24, ("neutro", dict(yaw=-10, pitch=1, rol=6)), ((0.74, -0.40, 0.02), (1.40, -1.02, 0.40), "aponta", (0, -0.3, -1), None), ((0.86, -0.16, 0.12), (1.06, -0.60, 0.98), "aberta", (0.1, -1, 0), None), incl=(9, 8), quieto=1.0, som=0, fase=0.9); PONTOS.update(mae=do_corpo(a, (0, -0.02, 4.74)))


def amigo(s, z):
    C.CARA[0] = None; a = s.pessoa("amigo", z + onde(4.9, 0.36), GI - 4, ("duvida", dict(yaw=-26, rol=-9, gx=-0.5, olho=1.14, abre=0.07, redonda=1.0)), "ombros", "ombros", quieto=1.0, som=0); PONTOS.update(amigo=do_corpo(a, (0, -0.02, 4.4)))


def cao(s, z):
    C.CARA[0] = None; a = s.bicho("cao", z + onde(4.25, 0.66), GI - 22, ("duvida", dict(yaw=-24, rol=16, gx=-0.4, olho=1.15, pitch=6)), senta=1.0); PONTOS.update(cao=do_corpo(a, (0, -0.02, 2.9)))


QUEM = dict(ele=ele, mae=mae, amigo=amigo, cao=cao)
if __name__ == "__main__":
    pasta = sys.argv[1]; res = int(sys.argv[2]) if len(sys.argv) > 2 else 960; ss = int(sys.argv[3]) if len(sys.argv) > 3 else 1; so = sys.argv[4].split(",") if len(sys.argv) > 4 else ["fundo", *QUEM]; os.makedirs(pasta, exist_ok=True); F = D.Filme(res, ss)
    if "fundo" in so:
        np.savez(os.path.join(pasta, "fundo.npz"), **C.passes(F, "rua_dia", CAM)); print("fundo", flush=True)
    for q in so:
        if q in QUEM:
            im, so_ = C.camada(F, CAM, QUEM[q], SOL, fino={"ele": 1.25, "mae": 1.25}.get(q, 1.5), dentro={"ele": 2.6, "mae": 2.4, "amigo": 1.6, "cao": 1.6}.get(q, 0), sombra=True, vidro=some if q == "ele" else None); C.GRANDE.pop("mao_e", None); np.savez(os.path.join(pasta, q + ".npz"), im=im, sombra=so_); print(q, flush=True)
    if PONTOS:
        f = os.path.join(pasta, "pontos.json"); velho = json.load(open(f)) if os.path.exists(f) else {}; json.dump({**velho, **{k: [float(x) * 1280 / res for x in C.tela(CAM, res, v)[:2]] for k, v in PONTOS.items()}}, open(f, "w"))
