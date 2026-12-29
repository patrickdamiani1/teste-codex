"""Fotos e figurinhas que aparecem dentro do EP08 (ambiente bpy): build/ep8/figuras/{rosto_macarrao,riso1..3,foto_*}.png
  python blender/fotos8.py [nomes]"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cv2
import diretor as D
from diretor import *
from cenas8_1 import ri


def chapa(F, cen, f, T=100.0, tam=None):
    D.PLANOS and None; q = int(T * FPS); s = D.Quadro(F, dict(id="foto", cen=cen, q0=q - 30, q1=q + 30), q); f(s); return s.fim()


def corta(im, w, h):
    H, W = im.shape[:2]; k = max(w / W, h / H); im = cv2.resize(im, (int(W * k + 0.5), int(H * k + 0.5)), interpolation=cv2.INTER_AREA); y, x = (im.shape[0] - h) // 2, (im.shape[1] - w) // 2; return im[y:y + h, x:x + w]


def guarda(n, im, a=None):
    im = im[..., ::-1]; cv2.imwrite(os.path.join(FIG, n + ".png"), im if a is None else np.dstack([im, a]))


def rosto(s):
    s.cam((0.12, -1.75, 1.42), (0, 0, 1.40), 44, k=0); s.ele((0, 0, 0), 4, ("sem_graca", dict(gx=0, sy_e=0.7, sy_d=0.7, olho=1.12, boca_w=0.14)), mac=0.3, quieto=1)


def riso(n, ap):
    def f(s):
        k = KC; s.cam((0.10, -1.55, 1.18), (0, 0, 1.17), 40, k=0); q = ri(3, ap); q["be"] = "solto"; q["bd"] = "solto"; q["tomba"] = 0; q.pop("sobe"); s.figurante("riso", n, (0, 0, 0), 4, 3, lambda _: q)
    return f


def abraco_mae(s):
    s.cam((0.0, -3.3, 1.12), (0.0, 0.0, 1.06), 40, k=0); s.mae((-0.24, 0.02, 0), 14, ("feliz", dict(rol=9, yaw=4, abre=0.12)), "acena", ((0.80, 0.38, -0.40), (1.35, 0.50, -0.50), "solta", None, None)); s.ele((0.30, -0.10, 0), -10, ("feliz", dict(rol=-10, abre=0.15)), ((0.70, 0.42, -0.30), (1.20, 0.60, -0.30), "solta", None, None), "vitoria")


def com_avo(s):
    o = A(13.05, 1.35, 0); s.cam(o + A(-0.2, -3.05, 1.12), o + A(0.10, 0.10, 1.02), 40, k=0); s.pessoa("avo", o + A(-0.20, 0.10, 0), 10, ("feliz", dict(rol=8)), "aberto", mv("abraco", (0.5, 0, 0.1))); s.ele(o + A(0.36, -0.06, 0), -8, ("feliz", dict(rol=-9, abre=0.14)), "coracao", "acena")


def so_ele(s):
    s.cam((-0.3, -2.9, 1.10), (0.0, 0.0, 1.02), 58, k=0); s.ele((0, 0, 0), -4, ("rimuito", dict(rol=6, abre=0.10)), "vitoria", "vitoria", sobe=0.5)


def com_cao(s):
    s.cam((0.1, -2.7, 1.0), (-0.10, 0.0, 0.84), 62, k=0); s.ele((0.16, 0.05, 0), -6, ("feliz", dict(rol=-8, yaw=-14, abre=0.12)), mv("abraco", (0.3, 0, -0.5)), "acena"); s.bicho("cao", (-0.42, -0.10, 0), 24, ("alegre", {}), lingua=0.9, rabo=0.4, senta=1.0)


def com_amigo(s):
    s.cam((0.0, -2.9, 1.08), (0.0, 0.0, 1.04), 45, k=0); s.pessoa("amigo", (-0.36, 0.05, 0), 8, ("rimuito", dict(rol=7, pitch=4)), "vitoria", mv("aberto", (-0.25, 0.2, 0.3))); s.ele((0.34, 0.0, 0), -8, ("feliz", dict(rol=-7, abre=0.16)), mv("aberto", (-0.3, 0.25, 0.2)), "vitoria")


if __name__ == "__main__":
    so = sys.argv[1:]; F = D.Filme(1280, 2); q = lambda n: not so or n in so
    if q("rosto_macarrao"): guarda("rosto_macarrao", corta(chapa(F, "estudio", rosto), 640, 640))
    m = np.zeros((420, 420), np.uint8); cv2.circle(m, (210, 210), 190, 255, -1, cv2.LINE_AA); m = cv2.GaussianBlur(m, (0, 0), 6)
    for i, (n, ap) in enumerate((("menina", 0), ("colega", 0), ("c1", 0)), 1):
        if q("riso"): im = corta(chapa(F, "estudio", riso(n, ap)), 420, 420).copy(); cv2.circle(im, (210, 210), 193, (255, 255, 255), 9, cv2.LINE_AA); guarda(f"riso{i}", im, m)
    for n, c, f in (("foto_amigo", "pracinha", com_amigo), ("foto_mae", "pracinha", abraco_mae), ("foto_avo", "rua_dia", com_avo)):
        if q(n): guarda(n, corta(chapa(F, c, f), 800, 620))
    for n, f in (("foto_ele", so_ele), ("foto_cao", com_cao)):
        if q(n): guarda(n, corta(chapa(F, "pracinha", f), 556, 700))
