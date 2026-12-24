"""Capas do EP04 (1280x720), em entrega/ep04/: thumbnail (medo de fogos) e thumbnail_abraco (não solte fogos)."""
import sys, os, math
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); sys.path.insert(0, os.path.join(R, "src"))
import skia
from PIL import Image
from scene import FONT, W, H
from rig import C, P_fill
from seqs.ep4_base import Noite, CORES, luz


def capa(nome, abraco, linhas, tx, FX):
    c = Noite("capa", "vila_festa", 0, "capa", 1.0); S, u = c.S, c.u
    if abraco:       # o Tião protege o Joãozinho do barulho
        c.cam(0.95, 2.75, t=0, zoom=1.0)
        T = c.ator("tiao", 0.2, 1, 1.0, cara="worried", scale=1.12); c.baixa(T, -2, "joelhos", 0.01)
        T.pose(-1, 0, rs=42, re=18, ls=30, le=30, lean=6, gaze_x=0.7, gaze_y=-0.8, eyes="open")
        J = c.bicho("joaozinho", 0.72, -1, 1.1, "medo", abaixa=1.0, rabo=-1.0, orelha=-1.0, gaze_y=-0.6, scale=1.3)
    else:
        c.cam(0.95, 3.05, t=0, zoom=1.0)
        T = c.ator("tiao", 0.1, 1, 1.0, cara="shock")
        T.pose(-1, 0, eyes="open", gaze_x=0.8, gaze_y=0.2, brow=1.0, ls=-125, le=-15, rs=125, re=15, hand_l="open", hand_r="open")
        J = c.bicho("joaozinho", 1.55, -1, 1.2, "medo", senta=1.0, orelha=-1.0, rabo=-0.8, gaze_x=0.6, gaze_y=-0.7, scale=1.2)

    # a vila inteira ao fundo, com o céu, as luzinhas e um estouro só
    def vila(cv, t):
        w = S.cam.get("w", t); x0 = S.cam.get("cx", t) - w / 2; y0 = S.cam.get("cy", t) - w * 9 / 32; f = w / 1280
        cv.save(); cv.translate(x0, y0); cv.scale(f, f)
        cv.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeLinear([skia.Point(0, 0), skia.Point(0, 420)], [C("#1B1F66"), C("#6A4BB0")])))
        for r, n in ((95, 20), (62, 14), (32, 8)):
            for i in range(n):
                a = i * 6.2832 / n + r; cv.drawCircle(FX + math.cos(a) * r, 95 + math.sin(a) * r, r * 0.055 + 2, P_fill("#FFD34F" if r != 62 else "#FF8FC0"))
        luz(cv, FX, 95, 190, "#FFB347", 130)
        cv.drawImageRect(c.st.image(None), skia.Rect.MakeXYWH(-150, -105, 1580, 888.75), skia.SamplingOptions(skia.CubicResampler.Mitchell()))
        cv.drawRect(skia.Rect.MakeXYWH(-150, -150, 1600, 1100), P_fill("#1A1050", 35)); cv.restore()
    S.custom(vila, z=-15)

    def texto(cv, t):
        for s, y, z, cor in linhas:
            f = skia.Font(FONT, z); f.setEmbolden(True); w = f.measureText(s)
            for dx in (9, 0):
                o = skia.Paint(AntiAlias=True, Color=C("#1A1030"), StrokeWidth=30); o.setStyle(skia.Paint.kStroke_Style); o.setStrokeJoin(skia.Paint.kRound_Join)
                cv.drawString(s, tx - w / 2 + dx, y + dx, f, o)
            cv.drawString(s, tx - w / 2, y, f, P_fill(cor))
    S.custom(texto, screen=True); S.t = 3; S.duration = 3
    p = f"{R}/entrega/ep04/{nome}.png"; S.still(0.75, p)
    i = Image.open(p).convert("RGB").resize((1280, 720), Image.LANCZOS); i.save(p); i.save(p[:-3] + "jpg", quality=93)


capa("thumbnail", False, (("MEDO DE", 225, 185, "#FFFDF5"), ("FOGOS?!", 425, 215, "#FFC94A")), 1390, 540)
capa("thumbnail_abraco", True, (("NÃO SOLTE", 460, 158, "#FFFDF5"), ("FOGOS!", 670, 235, "#FFC94A")), 1390, 930)
