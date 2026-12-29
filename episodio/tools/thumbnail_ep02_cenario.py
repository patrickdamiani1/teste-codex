"""Capa do EP02: gera entrega/ep02/thumbnail_cenario.png e .jpg (1280x720, 16:9).

Com cenário: a casa escura do começo, o Tião assustado, o Roberto no espelho e as crianças com medo.
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
import skia
import props as PR
from rig import Rig, DEFAULT_POSE, P_line, P_fill, SPECS
from scene import FONT, FACES

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
W, H, K = 1280, 720, 2
surf = skia.Surface(W * K, H * K)
c = surf.getCanvas()
c.scale(K, K)
col = lambda h, a=255: skia.Color(int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), a)


def brilho(x, y, r, h, a):
    c.drawCircle(x, y, r, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial((x, y), r, [col(h, a), col(h, 0)])))


def texto(s, x, y, size, fill, esp=0.05):
    """letra grossa, sem contorno, com espaço entre as letras"""
    f = skia.Font(FONT, size); f.setEmbolden(True)
    for ch in s:
        for w in (0.06, 0.0):
            p = skia.Paint(AntiAlias=True, Color=col(fill))
            if w:
                p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(size * w); p.setStrokeJoin(skia.Paint.kRound_Join)
            c.drawString(ch, x, y, f, p)
        x += f.measureText(ch) + size * esp


# cenário: a casa do começo do episódio, um pouco mais viva e com luz atrás do Tião
CHAO, TX = 680, 215
casa = skia.Image.open(os.path.join(ROOT, "assets", "sets", "casa_antes.png"))
s, k = 1.5, 1.35   # saturação e brilho
R, G, B = [(1 - s) * v for v in (.213, .715, .072)]
viva = skia.ColorFilters.Matrix([k * (R + s), k * G, k * B, 0, .01, k * R, k * (G + s), k * B, 0, .01, k * R, k * G, k * (B + s), 0, .03, 0, 0, 0, 1, 0])
c.drawImageRect(casa, skia.Rect.MakeXYWH(330, 300, 2640, 1485), skia.Rect.MakeWH(W, H),
                skia.SamplingOptions(skia.CubicResampler.Mitchell()), skia.Paint(ColorFilter=viva))
brilho(TX, 330, 430, "#FF9A3C", 95)
c.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Shader=skia.GradientShader.MakeLinear([(700, 0), (900, 0)], [col("#1A1030", 0), col("#1A1030", 135)])))


# o espelho, com o Roberto dentro
EX, EW, EH = 570, 256, 606
fora = skia.Path(); fora.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(EX - EW / 2, CHAO - EH, EW, EH), 90, 90))
vidro = skia.Path(); vidro.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(EX - EW / 2 + 17, CHAO - EH + 17, EW - 34, EH - 34), 74, 74))
brilho(EX, 390, 360, "#5C9CFF", 85)
c.drawPath(fora, P_fill("#D9964A")); c.drawPath(fora, P_line(11))
c.save(); c.clipPath(vidro, doAntiAlias=True)
c.drawColor(col("#4E6590"))
m = Rig("roberto", 520 / SPECS["roberto"]["height_m"])
p = dict(DEFAULT_POSE); p.update(FACES["annoyed"])
p.update(x=EX, y=CHAO - 32, facing=-1, gaze_x=0.6, ls=14, le=10, rs=14, re=10, hand_l="fist", hand_r="fist")
m.draw(c, p, shadow_y=CHAO - 32)
q = skia.Path(); q.moveTo(EX + 60, 0); q.lineTo(EX + 120, 0); q.lineTo(EX - 80, 720); q.lineTo(EX - 140, 720); q.close()
c.drawPath(q, P_fill("#FFFFFF", 30))
c.restore()
c.drawPath(vidro, P_line(7))

# as crianças com medo, abraçadinhas embaixo do texto
brilho(1000, 560, 260, "#FF9A3C", 70)
for k, x, alt, f, gx in (("davi", 1072, 250, -1, -0.8), ("lara", 950, 305, -1, -0.8)):
    m = Rig(k, alt / SPECS[k]["height_m"])
    p = dict(DEFAULT_POSE); p.update(FACES["scared"])
    p.update(x=x, y=CHAO, facing=f, gaze_x=0.9, eyes="open", ls=30, le=95, rs=30, re=95)
    m.draw(c, p, shadow_y=CHAO)

r = Rig("tiao", 570 / SPECS["tiao"]["height_m"])
p = dict(DEFAULT_POSE); p.update(FACES["shock"])
p.update(x=TX, y=CHAO, gaze_x=0.9, gaze_y=-0.1, eyes="open", hand_l="open", hand_r="open",
         ls=-118, le=-32, rs=118, re=32, reach=1.15)
r.draw(c, p, shadow_y=CHAO)

for dx, cor in ((6, 1), (0, 0)):
    texto("VIREI", 752 + dx, 178 + dx, 150, "#1A1030" if cor else "#FFFDF5")
    texto("ELE?!", 752 + dx, 338 + dx, 172, "#1A1030" if cor else "#FFC94A")

os.makedirs(os.path.join(ROOT, "entrega", "ep02"), exist_ok=True)
img = surf.makeImageSnapshot().resize(W, H, skia.SamplingOptions(skia.CubicResampler.Mitchell()))
img.save(os.path.join(ROOT, "entrega", "ep02", "thumbnail_cenario.png"))
img.save(os.path.join(ROOT, "entrega", "ep02", "thumbnail_cenario.jpg"), skia.kJPEG, 93)
