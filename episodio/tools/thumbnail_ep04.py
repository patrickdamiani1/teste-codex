"""Capas do EP04 (1280x720), em entrega/ep04/: thumbnail (fundo liso, minimalista) e thumbnail_cenario (a vila na noite da virada)."""
import sys, os, math
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); sys.path.insert(0, os.path.join(R, "src"))
import skia
from PIL import Image
from scene import FONT, W, H
from rig import C, P_fill
from seqs.ep4_base import Noite, CORES, luz


def capa(nome, cenario):
    c = Noite("capa", "vila_festa" if cenario else "quintal", 0, "capa", 1.0); S, u = c.S, c.u
    c.cam(0.95, 3.05, t=0, zoom=1.0)
    T = c.ator("tiao", 0.1, 1, 1.0, cara="shock", eyes="open"); c.orelhas(T)
    T.pose(-1, 0, eyes="open", gaze_x=0.8, gaze_y=0.1, brow=1.0, ls=-125, le=-15, rs=125, re=15, hand_l="open", hand_r="open")
    J = c.bicho("joaozinho", 1.55, -1, 1.2, "surpreso", senta=1.0, orelha=0.5, gaze_x=0.8, gaze_y=-0.5, scale=1.15)
    if cenario:
        # a vila inteira ao fundo, com o céu, as luzinhas e um estouro só
        def vila(cv, t):
            w = S.cam.get("w", t); x0 = S.cam.get("cx", t) - w / 2; y0 = S.cam.get("cy", t) - w * 9 / 32; f = w / 1280
            cv.save(); cv.translate(x0, y0); cv.scale(f, f)
            cv.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeLinear([skia.Point(0, 0), skia.Point(0, 420)], [C("#1B1F66"), C("#6A4BB0")])))
            for r, n in ((95, 20), (62, 14), (32, 8)):
                for i in range(n):
                    a = i * 6.2832 / n + r; cv.drawCircle(600 + math.cos(a) * r, 95 + math.sin(a) * r, r * 0.055 + 2, P_fill("#FFD34F" if r != 62 else "#FF8FC0"))
            luz(cv, 600, 95, 190, "#FFB347", 130)
            cv.drawImageRect(c.st.image(None), skia.Rect.MakeXYWH(-110, -80, 1500, 843.75), skia.SamplingOptions(skia.CubicResampler.Mitchell()))
            cv.drawRect(skia.Rect.MakeXYWH(-150, -150, 1600, 1100), P_fill("#1A1050", 35)); cv.restore()
        S.custom(vila, z=-15)
    else:
        S.custom(lambda cv, t: cv.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeRadial(
            skia.Point(c.x(0.35), c.fl - 0.8 * u), 2.4 * u, [C("#2FA8E0"), C("#1565B8")]))), z=-29)

    def texto(cv, t):
        for s, y, z, cor in (("VIREI", 225, 205, "#FFFDF5"), ("CACHORRO?!", 395, 160, "#FFC94A")):
            f = skia.Font(FONT, z); f.setEmbolden(True); w = f.measureText(s)
            for dx, k in ((9, "#1A1030"), (0, None)):
                o = skia.Paint(AntiAlias=True, Color=C("#1A1030"), StrokeWidth=30); o.setStyle(skia.Paint.kStroke_Style); o.setStrokeJoin(skia.Paint.kRound_Join)
                cv.drawString(s, 1330 - w / 2 + dx, y + dx, f, o)
            cv.drawString(s, 1330 - w / 2, y, f, P_fill(cor))
    S.custom(texto, screen=True); S.t = 3; S.duration = 3
    p = f"{R}/entrega/ep04/{nome}.png"; S.still(0.75, p)
    i = Image.open(p).convert("RGB").resize((1280, 720), Image.LANCZOS); i.save(p); i.save(p[:-3] + "jpg", quality=93)


capa("thumbnail", False); capa("thumbnail_cenario", True)
