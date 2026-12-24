"""Capa do EP04: gera entrega/ep04/thumbnail.png e .jpg (1280x720). O Tião com orelhas de cachorro, o Joãozinho e um estouro só."""
import sys, os
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); sys.path.insert(0, os.path.join(R, "src"))
import skia
from PIL import Image
from scene import FONT
from rig import C, P_fill
from seqs.ep4_base import Noite, CORES, luz

c = Noite("capa", "quintal", 0, "capa", 1.0); S, u = c.S, c.u
c.cam(0.55, 3.75, t=0, zoom=1.0)
T = c.ator("tiao", 0.0, 1, 1.0, cara="shock"); c.orelhas(T); T.arms(-1, "ears", 0.01); T.pose(-1, 0, gaze_x=0.5, gaze_y=-0.5)
J = c.bicho("joaozinho", -0.72, 1, 1.2, "medo", abaixa=0.0, senta=1.0, orelha=-0.9, rabo=-0.8, gaze_x=0.5, gaze_y=-0.7, scale=1.25)
S.custom(lambda cv, t: cv.drawRect(skia.Rect.MakeWH(c.st.W, c.st.H), P_fill("#1A1040", 45)), z=-30)
S.custom(lambda cv, t: luz(cv, c.x(1.55), c.fl - 1.55 * u, 1.5 * u, "#FFB347", 150), z=-25)
c.fogo(0.0, 1.55, 1.55, CORES[3], 0.62, None)


def texto(cv, t):
    for s, y, z, cor in (("O CÉU", 760, 190, "#FFFDF5"), ("CAIU!", 975, 240, "#FFC94A")):
        f = skia.Font(FONT, z); f.setEmbolden(True); w = f.measureText(s)
        o = skia.Paint(AntiAlias=True, Color=C("#1A1030"), StrokeWidth=34); o.setStyle(skia.Paint.kStroke_Style); o.setStrokeJoin(skia.Paint.kRound_Join)
        cv.drawString(s, 1470 - w / 2, y, f, o); cv.drawString(s, 1470 - w / 2, y, f, P_fill(cor))


S.custom(texto, screen=True); S.t = 3; S.duration = 3
os.makedirs(R + "/entrega/ep04", exist_ok=True)
p = R + "/entrega/ep04/thumbnail.png"; S.still(float(sys.argv[1]) if len(sys.argv) > 1 else 0.3, p)
i = Image.open(p).convert("RGB").resize((1280, 720), Image.LANCZOS); i.save(p); i.save(p[:-3] + "jpg", quality=93)
