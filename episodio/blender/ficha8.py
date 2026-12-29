"""Foto da turma do EP08, de corpo inteiro, para a ficha dos personagens (ambiente bpy).  python blender/ficha8.py SAIDA.png [res]  (uma em cima da outra: família e bichos; escola e rua)"""
import os, sys
os.environ.setdefault("LP_NUM_THREADS", "2")
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import cv2, numpy as np
import diretor as D
from diretor import *
res = int(sys.argv[2]) if len(sys.argv) > 2 else 1920; F = D.Filme(res, 2 if res > 1000 else 1)


def foto(gente, bichos=()):
    s = D.Quadro(F, dict(id="ficha", cen="estudio", q0=543 * 30, q1=543 * 30 + 60), 543 * 30 + 20); s.sol = {k: D.PL.matriz((0, 0, -50), k=1e-4) for k in F.P.cenario("estudio")["soltas"]}; s.cam((0.0, -8.3, 1.35), (0.0, 0.0, 0.84), 40, k=0); n = len(gente); x = -0.5 * sum(g[4] for g in gente)
    for q, e, b, d, w in gente:
        o = (x + w / 2, 0.0, 0); x += w; g = -o[0] * 5
        if q == "voce":
            s.ele(o, g, e, b, d)
        elif q == "mae":
            s.mae(o, g, e, b, d)
        elif q == "estrela":
            s.estrela((o[0], 0, 0.95), g, e, b, d, brilha=0.3)
        elif q in ("cao", "gato"):
            s.bicho(q, (o[0], -0.25, 0), 22 if o[0] < 0 else -22, e, rabo=0.3)
        else:
            s.pessoa(q, o, g, e, b, d)
    return s.fim()[..., ::-1]


a = foto([("gato", "calmo", 0, 0, 0.62), ("mae", "alegre", "baixo", "coracao", 0.80), ("voce", "alegre", "cintura", "acena", 0.92), ("avo", "alegre", "coracao", "baixo", 0.80), ("amigo", "alegre", "baixo", "vitoria", 0.80), ("cao", "calmo", 0, 0, 0.66), ("estrela", "alegre", "acena", "baixo", 0.80)])
b = foto([("menina", "alegre", "acena", "baixo", 0.66), ("colega", "alegre", "baixo", "cintura", 0.66), ("prof", "alegre", "baixo", "cintura", 0.72), ("zeca", "alegre", "baixo", "acena", 0.76), ("cantina", "alegre", "cintura", "baixo", 0.74), ("sorveteiro", "alegre", "baixo", "acena", 0.76), ("vizinha", "neutro", "cintura", "baixo", 0.72), ("vizinho", "neutro", "baixo", "cintura", 0.70)])
cv2.imwrite(sys.argv[1], np.vstack([a, b])); print(sys.argv[1])
