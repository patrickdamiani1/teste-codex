"""Foto de perfil do canal: o personagem sem nome, de moletom amarelo com "?", fazendo V com as duas mãos.

  python blender/foto_canal.py -- [--res 2400] [--samples 24] [--saida build/pov/foto_canal.png]      -> só o personagem, fundo transparente
O fundo colorido entra depois, em tools/foto_canal.py.
"""
import os, sys, math
import bpy
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI, os.path.join(AQUI, "..", "src")]
import previa_ep08 as E8
import boneco as G
from boneco import A, giro, uni
from quarto_dele import arg


def braco_v(B, s, cot, pul, dir_, palma, k=1.0):
    """um braço dobrado com a mão em V; o polegar fica do lado de dentro, como na mão de verdade"""
    T = G.braco(B, (s * 0.58, 0.06, 3.02), cot, pul, [0.33, 0.32, 0.30, 0.27], G.CASACO, dobras=(), macio=0.72, n=90, m=72); G.punho(B, T, G.CASACO2); d = uni(A(*dir_)); G.mao_v(B, T.C[-1] + d * 0.15, d, A(*palma), k, -s)


def monta():
    B = G.Boneco("ele", G.material("mat_ele", L=(-0.55, -0.50, 0.67))); B.fino = 1.30
    e = dict(yaw=5, pitch=-3, rol=-5, palp=0.40, palp_ang=-3, gx=0.10, gy=0.12, sy_e=-0.35, sa_e=-13, sy_d=1.05, sa_d=-6, boca_w=0.20, boca_c=0.75, torta=0.22, boca_x=0.05)
    G.voce(B, e, pernas=None, sem=(-1, 1)); m = 1.26
    for s in (-1, 1):
        braco_v(B, s, (s * 1.44, -0.34, 2.36), (s * 1.30, -0.92, 3.40), (s * 0.10, -0.06, 1.0), (s * -0.10, -1.0, 0.0), m)
    B.fecha(giro(0), (0, 0, 0), 1.0); return B


def main():
    res = int(arg("--res", 2400)); bpy.ops.wm.read_factory_settings(use_empty=True); sc, cam = E8.motor(res, int(arg("--samples", 24))); sc.render.resolution_y = res; sc.render.film_transparent = True; sc.render.image_settings.color_mode = "RGBA"; monta()
    alvo = A(0.0, 0.0, 4.02); p = A(0.0, -13.0, 4.30); v = alvo - p; cam.location = tuple(p); cam.rotation_euler = (math.radians(90 + math.degrees(math.atan2(v[2], abs(v[1])))), 0, 0); cam.data.lens = 18 / math.tan(math.atan(2.10 / 13.0)); sc.render.filepath = os.path.abspath(arg("--saida", os.path.join(E8.POV, "foto_canal.png"))); bpy.ops.render.render(write_still=True); print("pronto", sc.render.filepath)


if __name__ == "__main__":
    main()
