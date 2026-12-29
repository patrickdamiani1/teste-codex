"""Capa do EP08 (ambiente bpy): a mãe olha para ele como se não o conhecesse, e ele está sumindo.  python blender/capa8.py PASTA [res]  -> fundo, mae, tudo (e os recortes)"""
import os, sys, math
os.environ.setdefault("LP_NUM_THREADS", "2")
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import cv2, numpy as np
import diretor as D
from diretor import *
pasta = sys.argv[1]; res = int(sys.argv[2]) if len(sys.argv) > 2 else 960; os.makedirs(pasta, exist_ok=True); F = D.Filme(res, 2 if res > 1000 else 1)


def faz(quem, preto=False):
    s = D.Quadro(F, dict(id="capa", cen="estudio", q0=543 * 30, q1=543 * 30 + 60), 543 * 30 + 20); s.sol = {k: D.PL.matriz((0, 0, -50), k=1e-4) for k in F.P.cenario("estudio")["soltas"]}; s.cam((0.0, -5.6, 1.18), (0.0, 0.0, 1.21), 45, k=0)
    if "mae" in quem:
        s.mae((-0.82, 0.10, 0.0), 32, ("duvida", dict(yaw=12, pitch=5, gx=0.75, gy=0.25, olho=1.12)), "cintura", "queixo", quieto=1.0)
    if "ele" in quem:
        s.ele((0.62, -0.12, 0.0), -14, ("medo", dict(yaw=-6, pitch=1, gx=-0.25, gy=0.05, olho=1.32, agua=1.0, gota=0.50, gota2=0.24)), "baixo", "acena", quieto=1.0)
    s.kw.update(dict(forca=(0, 0, 0)) if preto else {}); return s.fim()


for n, q, p in (("fundo", (), 0), ("mae", ("mae",), 0), ("tudo", ("mae", "ele"), 0), ("mae_p", ("mae",), 1), ("tudo_p", ("mae", "ele"), 1)):      # _p = o cenário apagado: serve para recortar os dois com perfeição
    cv2.imwrite(os.path.join(pasta, n + ".png"), faz(q, p)[..., ::-1]); print(n, flush=True)
