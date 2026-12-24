"""Capa do EP05 (1280x720), em entrega/ep05/: Tião de luvas e a avó, também de luvas, atrás dele."""
import sys, os
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); sys.path.insert(0, os.path.join(R, "src"))
import skia
from PIL import Image
from scene import FONT, W, H
from rig import C, P_fill
from seqs.ep5_base import Treino

c = Treino("capa", "ringue_avo", 0, "capa"); S, u = c.S, c.u
c.cam(0.75, 3.0, t=0, zoom=1.0)
V = c.ator("vo", 0.62, -1, 0.9, cara="grin", scale=0.96); V.pose(-1, 0, eyes="open", gaze_x=0.7, gaze_y=0.1, ls=30, le=110, rs=35, re=105, hand_l="luva_azul", hand_r="luva_azul")
T = c.tiao(10, -0.22, 1, 1.2, "shock"); T.pose(-1, 0, scale=1.1, eyes="open", gaze_x=0.0, gaze_y=0.0, rs=118, re=16, ls=-118, le=-16, hand_l="luva", hand_r="luva")
S.custom(lambda cv, t: cv.drawRect(skia.Rect.MakeWH(c.st.W, c.st.H), P_fill("#2A1240", 70)), z=0.1)


def texto(cv, t):
    for s, y, z, cor in (("MINHA AVÓ", 340, 134, "#FFFDF5"), ("ME TREINOU?!", 505, 114, "#FFC94A")):
        f = skia.Font(FONT, z); f.setEmbolden(True); w = f.measureText(s); x = 1455 - w / 2
        for dx in (9, 0):
            o = skia.Paint(AntiAlias=True, Color=C("#1A1030"), StrokeWidth=30); o.setStyle(skia.Paint.kStroke_Style); o.setStrokeJoin(skia.Paint.kRound_Join)
            cv.drawString(s, x + dx, y + dx, f, o)
        cv.drawString(s, x, y, f, P_fill(cor))


S.custom(texto, screen=True); S.t = 3; S.duration = 3
p = f"{R}/entrega/ep05/thumbnail.png"; S.still(0.35, p)
i = Image.open(p).convert("RGB").resize((1280, 720), Image.LANCZOS); i.save(p); i.save(p[:-3] + "jpg", quality=93)
