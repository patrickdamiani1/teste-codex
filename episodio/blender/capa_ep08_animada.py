"""Figuras da capa animada do EP08 (ambiente bpy): você se desmanchando no meio da rua, a mãe assustada apontando, o amigo e o cachorro sem entender.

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
    C.CARA[0] = C.cara_ele(); cot, pul = (0.94, -0.40, 0.02), (1.72, -0.98, 0.56)
    a = s.ele(z + onde(3.12, -0.58), GI + 12, ("neutro", dict(yaw=-8, pitch=2, rol=8, gx=-0.75, gy=0.05)), (cot, pul, "aberta", (0.25, -1, 0.1), (-0.45, -0.25, 1)), ((0.98, -0.30, -0.02), (0.66, -0.55, 1.06), "aberta", (-0.9, 0.35, 0), (-0.30, 0.05, 1)), incl=(-7, -5), quieto=1.0, som=0,
        pernas=(dict(j=(-0.62, -0.30, 0.96), p=(-0.78, -0.16, 0.0), a=0, g=-22), dict(j=(0.60, -0.26, 0.98), p=(0.84, 0.14, 0.0), a=0, g=26)))
    om = A(-0.58, 0.06, 3.04); v = lambda q: om + A(-q[0], q[1], q[2]); w = v(pul); PONTOS.update(cabeca=do_corpo(a, (0, -0.02, 4.74)), cotovelo=do_corpo(a, v(cot)), pulso=do_corpo(a, w), dedos=do_corpo(a, w + uni(A(-0.45, -0.25, 1)) * 1.0))


def cubos(s, z):
    """os pedacinhos dele indo embora: brancos os da mão, amarelos os da manga"""
    ele(s, z); s.at.clear(); g = np.random.default_rng(21); c, w, f = (PONTOS[k] for k in ("cotovelo", "pulso", "dedos")); vai = uni(-0.80 * DI + A(0, 0, 0.60)); B = s.ator("cubos", z, 1.0); feitos = []
    while len(feitos) < 44:
        u = g.random(); mao = u > 0.26; b = w + (f - w) * g.uniform(0.40, 1.20) if mao else c + (w - c) * g.uniform(0.62, 1.05); d = (0.02 if mao else 0.13) + 0.56 * g.random() ** 1.25; p = b + vai * d + np.cross(vai, FR) * g.normal(0, 0.05 + 0.13 * d) - FR * g.uniform(0.0, 0.10); k = 0.078 * (1 - 0.66 * d / 0.62) * g.uniform(0.80, 1.12)
        if all(np.linalg.norm(p - q) > 0.62 * (k + r) for q, r in feitos):
            feitos.append((p, k)); C.cubo(B, p, k, "#FFFFFF" if mao else G.CASACO if g.random() < 0.72 else G.CASACO2, g.uniform(-45, 45, 3), linha=0.0058)
    B.fecha(np.eye(3), z, 1.0)


def mae(s, z):
    C.CARA[0] = C.cara_mae(); a = s.mae(z + onde(3.12, 1.36), GI - 24, ("neutro", dict(yaw=-10, pitch=1, rol=6)), ((0.74, -0.40, 0.02), (1.40, -1.02, 0.40), "aponta", (0, -0.3, -1), None), ((0.86, -0.16, 0.12), (1.06, -0.60, 0.98), "aberta", (0.1, -1, 0), None), incl=(9, 8), quieto=1.0, som=0, fase=0.9); PONTOS.update(mae=do_corpo(a, (0, -0.02, 4.74)))


def choro(s, z):
    """lágrimas pulando do rosto dele"""
    ele(s, z); s.at.clear(); o = z + PONTOS["cabeca"] - FR * 0.10; B = s.ator("choro", o, 0.28)
    for x, y, r, dx, dy in ((-1.42, -0.10, 0.17, 1, 0.35), (-1.78, 0.30, 0.12, 1, -0.05), (-1.50, -0.62, 0.11, 1, 0.75), (1.62, 0.52, 0.13, -1, -0.15), (1.86, 0.10, 0.10, -1, 0.2)):
        C.gota(B, DI * x + A(0, 0, y), DI * dx + A(0, 0, dy), r)
    B.fecha(np.eye(3), o, 0.28)


def amigo(s, z):
    C.CARA[0] = None; a = s.pessoa("amigo", z + onde(4.9, 0.36), GI - 4, ("duvida", dict(yaw=-26, rol=-9, gx=-0.5, olho=1.14, abre=0.07, redonda=1.0)), "ombros", "ombros", quieto=1.0, som=0); PONTOS.update(amigo=do_corpo(a, (0, -0.02, 4.4)))


def cao(s, z):
    C.CARA[0] = None; a = s.bicho("cao", z + onde(4.25, 0.66), GI - 22, ("duvida", dict(yaw=-24, rol=16, gx=-0.4, olho=1.15, pitch=6)), senta=1.0); PONTOS.update(cao=do_corpo(a, (0, -0.02, 2.9)))


QUEM = dict(ele=ele, cubos=cubos, choro=choro, mae=mae, amigo=amigo, cao=cao)
if __name__ == "__main__":
    pasta = sys.argv[1]; res = int(sys.argv[2]) if len(sys.argv) > 2 else 960; ss = int(sys.argv[3]) if len(sys.argv) > 3 else 1; so = sys.argv[4].split(",") if len(sys.argv) > 4 else ["fundo", *QUEM]; os.makedirs(pasta, exist_ok=True); F = D.Filme(res, ss)
    if "fundo" in so:
        np.savez(os.path.join(pasta, "fundo.npz"), **C.passes(F, "rua_dia", CAM)); print("fundo", flush=True)
    for q in so:
        if q in QUEM:
            im, so_ = C.camada(F, CAM, QUEM[q], SOL, fino={"ele": 1.25, "mae": 1.25}.get(q, 1.5), dentro={"ele": 2.6, "mae": 2.4, "amigo": 1.6, "cao": 1.6}.get(q, 0), sombra=True); np.savez(os.path.join(pasta, q + ".npz"), im=im, sombra=so_); print(q, flush=True)
    if PONTOS:
        f = os.path.join(pasta, "pontos.json"); velho = json.load(open(f)) if os.path.exists(f) else {}; json.dump({**velho, **{k: [float(x) * 1280 / res for x in C.tela(CAM, res, v)[:2]] for k, v in PONTOS.items()}}, open(f, "w"))
