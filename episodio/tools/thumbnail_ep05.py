"""Capa do EP05 (1280x720), em entrega/ep05/: a avó faz "xiu" e o Tião carrega um saco de lixo com 1000 kg de anilhas dentro."""
import sys, os
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); sys.path.insert(0, os.path.join(R, "src"))
import skia
from PIL import Image
from scene import FONT, W, H
from rig import C, P_fill
from seqs.ep5_base import Treino

c = Treino("capa", "casa_avo", 0, "capa"); S, u = c.S, c.u
c.cam(0.5, 3.45, t=0, zoom=1.0)
T = c.tiao(10, -0.38, 1, 1.2, "worried"); T.pose(-1, 0, scale=1.02, eyes="open", gaze_x=0.5, gaze_y=0.3, lean=-10, rs=float(os.environ.get("TS", 101)), re=6, ls=-float(os.environ.get("TL", 80)), le=-6, hand_l="fist", hand_r="fist")
V = c.ator("vo", 1.42, -1, 0.9, cara="smug", scale=0.98); V.pose(-1, 0, eyes="open", gaze_x=-0.1, gaze_y=0.0, rs=float(os.environ.get("RS", 74)), re=float(os.environ.get("RE", 143)), hand_r="point")
S.custom(lambda cv, t: cv.drawRect(skia.Rect.MakeWH(c.st.W, c.st.H), P_fill("#2A1240", 60)), z=0.1)


BX, BY, ES = (float(os.environ.get(k, v)) for k, v in (('BX', 0.075), ('BY', 0.7), ('ES', 0.72)))


def anilha(cv, x, y, r, cor, rot=0):
    cv.save(); cv.translate(x, y); cv.rotate(rot)
    cv.drawCircle(0, 0, r, P_fill("#2B1836")); cv.drawCircle(0, 0, r - 0.022 * u, P_fill(cor)); cv.drawCircle(0, 0, r * 0.62, P_fill("#2B1836", 60))
    cv.drawCircle(0, 0, r * 0.28, P_fill("#2B1836")); cv.drawCircle(0, 0, r * 0.16, P_fill("#D9D3E6")); cv.restore()


def saco(cv, t):
    """saco de lixo preto, com um lado transparente mostrando os pesos"""
    x, y = c.st.at(BX, 0.0, 1.3); cv.save(); cv.drawOval(skia.Rect.MakeXYWH(x - 0.4 * u, y - 0.02 * u, 0.8 * u, 0.09 * u), P_fill("#1A1030", 80))
    cv.translate(x, y - BY * u); cv.rotate(-3); cv.scale(ES, ES); cv.translate(0, 0.86 * u)      # pendurado na mão, pelo nó
    p = skia.Path(); p.moveTo(-0.06 * u, -0.86 * u)
    p.cubicTo(-0.2 * u, -0.8 * u, -0.5 * u, -0.62 * u, -0.5 * u, -0.3 * u); p.cubicTo(-0.5 * u, -0.05 * u, -0.42 * u, 0.02 * u, -0.25 * u, 0.02 * u)
    p.lineTo(0.27 * u, 0.02 * u); p.cubicTo(0.45 * u, 0.02 * u, 0.52 * u, -0.06 * u, 0.5 * u, -0.32 * u); p.cubicTo(0.48 * u, -0.62 * u, 0.2 * u, -0.8 * u, 0.06 * u, -0.86 * u); p.close()
    b = skia.Path()     # as pontas amarradas do saco
    b.moveTo(0, -0.84 * u); b.cubicTo(-0.22 * u, -0.95 * u, -0.2 * u, -1.1 * u, -0.1 * u, -1.05 * u); b.lineTo(0, -0.98 * u); b.lineTo(0.1 * u, -1.05 * u); b.cubicTo(0.2 * u, -1.1 * u, 0.22 * u, -0.95 * u, 0, -0.84 * u); b.close()
    for q in (b, p):
        o = skia.Paint(AntiAlias=True, Color=C("#1A1030"), StrokeWidth=0.05 * u); o.setStyle(skia.Paint.kStroke_Style); o.setStrokeJoin(skia.Paint.kRound_Join)
        cv.drawPath(q, o); cv.drawPath(q, P_fill("#4A4560"))
    cv.save(); cv.clipPath(p, doAntiAlias=True)
    for a in ((-0.3, -0.16, 0.17, "#E2433C"), (0.3, -0.17, 0.18, "#3E7FD0"), (0.0, -0.13, 0.15, "#FFC94A"), (-0.17, -0.42, 0.15, "#3FB8AC"), (0.18, -0.45, 0.15, "#E2433C"), (0.01, -0.63, 0.1, "#3E7FD0")):
        anilha(cv, a[0] * u, a[1] * u, a[2] * u, a[3])
    cv.drawPath(p, P_fill("#2B2740", 88))        # o plástico por cima
    br = skia.Path(); br.moveTo(-0.4 * u, -0.2 * u); br.quadTo(-0.42 * u, -0.5 * u, -0.18 * u, -0.68 * u)
    o = skia.Paint(AntiAlias=True, Color=C("#FFFFFF", 120), StrokeWidth=0.035 * u); o.setStyle(skia.Paint.kStroke_Style); o.setStrokeCap(skia.Paint.kRound_Cap); cv.drawPath(br, o)
    cv.restore()
    r = skia.Rect.MakeXYWH(-0.36 * u, -0.41 * u, 0.72 * u, 0.24 * u); cv.rotate(-4)
    cv.drawRoundRect(r.makeOutset(0.022 * u, 0.022 * u), 0.05 * u, 0.05 * u, P_fill("#1A1030")); cv.drawRoundRect(r, 0.035 * u, 0.035 * u, P_fill("#FFC94A"))
    f = skia.Font(FONT, 0.18 * u); f.setEmbolden(True); s = "1000 KG"; cv.drawString(s, -f.measureText(s) / 2, -0.225 * u, f, P_fill("#1A1030"))
    cv.restore()


S.custom(saco, z=1.1); S.t = 3; S.duration = 3
p = os.environ.get("SAIDA", f"{R}/entrega/ep05/thumbnail.png"); S.still(0.35, p)
i = Image.open(p).convert("RGB").resize((1280, 720), Image.LANCZOS); i.save(p); i.save(p[:-3] + "jpg", quality=93)
