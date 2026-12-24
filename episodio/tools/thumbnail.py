"""Capa do EP01: gera entrega/thumbnail.png e .jpg (1280x720, 16:9).

Minimalista: fundo liso, Tião de corpo inteiro, a estrela caindo pra cima e o título.
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
import skia
import props as PR
from rig import Rig, DEFAULT_POSE, P_line, SPECS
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


# fundo liso: roxo com um brilho suave atrás do Tião
c.drawPaint(skia.Paint(Color=col("#4B35A0")))
TX, CHAO = 330, 676
brilho(TX, 330, 640, "#8468E0", 255)

r = Rig("tiao", 585 / SPECS["tiao"]["height_m"])
p = dict(DEFAULT_POSE); p.update(FACES["shock"])
p.update(x=TX, y=CHAO, gaze_x=0.75, gaze_y=-0.8, eyes="open", hand_l="open", hand_r="open",
         ls=-118, le=-32, rs=118, re=32, reach=1.15)
r.draw(c, p, shadow_y=CHAO)

# a estrela, caindo pra cima
SX = 925
for dx, y0, n in ((-62, 262, 50), (0, 262, 92), (62, 262, 50)):
    c.drawLine(SX + dx, y0, SX + dx, y0 + n, P_line(11, "#FFFDF5", a=235))
brilho(SX, 136, 210, "#FFE9A8", 110)
c.save(); c.translate(SX, 136); c.rotate(10); PR.star(c, 350, dict()); c.restore()
texto("CAI PRA", 632, 490, 128, "#FFFDF5")
texto("CIMA?!", 632, 650, 166, "#FFC94A")

img = surf.makeImageSnapshot().resize(W, H, skia.SamplingOptions(skia.CubicResampler.Mitchell()))
img.save(os.path.join(ROOT, "entrega", "thumbnail.png"))
img.save(os.path.join(ROOT, "entrega", "thumbnail.jpg"), skia.kJPEG, 93)
