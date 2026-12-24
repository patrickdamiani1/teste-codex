"""Capa do EP03: gera entrega/ep03/thumbnail.png e .jpg (1280x720). Tião em cores, o resto do mundo parado e cinza."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
import skia
import props as PR
from rig import Rig, DEFAULT_POSE, P_line, P_fill, SPECS
from scene import FONT, FACES

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
W, H, K = 1280, 720, 2
surf = skia.Surface(W * K, H * K)
c = surf.getCanvas(); c.scale(K, K)
col = lambda h, a=255: skia.Color(int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), a)
CHAO, TX = 684, 255
CUBICO = skia.SamplingOptions(skia.CubicResampler.Mitchell())


def boneco(k, x, alt, face, **kw):
    m = Rig(k, alt / SPECS[k]["height_m"])
    p = dict(DEFAULT_POSE); p.update(FACES[face]); p.update(x=x, y=CHAO); p.update(kw)
    m.draw(c, p, shadow_y=CHAO)


def prop(nome, x, y, esc, rot=0, **a):
    c.save(); c.translate(x, y); c.rotate(rot); PR.DRAW[nome](c, esc, a); c.restore()


def mundo():
    bg = skia.Image.open(os.path.join(ROOT, "assets", "sets", "parquinho.png"))
    c.drawImageRect(bg, skia.Rect.MakeXYWH(250, 260, 2560, 1440), skia.Rect.MakeWH(W, H), CUBICO)
    boneco("bia", 1110, 385, "shock", facing=-1, eyes="open", gaze_x=0.8, ls=95, le=5, rs=112, re=0, hand_l="open", hand_r="open")
    boneco("davi", 905, 235, "joy", facing=-1, y=CHAO - 34, ls=-100, le=-20, rs=120, re=15, lt=25, lk=35)
    prop("ball", 745, 395, 520, -20)


def texto(s, x, y, size, fill, esp=0.05):
    f = skia.Font(FONT, size); f.setEmbolden(True)
    for ch in s:
        for w in (0.06, 0.0):
            p = skia.Paint(AntiAlias=True, Color=col(fill))
            if w:
                p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(size * w); p.setStrokeJoin(skia.Paint.kRound_Join)
            c.drawString(ch, x, y, f, p)
        x += f.measureText(ch) + size * esp


# o mundo parado: cinza azulado
r, g, b = .30, .59, .11
s = 0.10
M = lambda t, o: [t * ((1 - s) * r + (s if o == 0 else 0)), t * ((1 - s) * g + (s if o == 1 else 0)), t * ((1 - s) * b + (s if o == 2 else 0)), 0, 0.02]
c.saveLayer(None, skia.Paint(ColorFilter=skia.ColorFilters.Matrix(M(.80, 0) + M(.90, 1) + M(1.10, 2) + [0, 0, 0, 1, 0])))
mundo(); c.restore()
# a bolha de cor em volta do Tião
q = skia.Path(); q.addCircle(TX - 10, 400, 385)
c.save(); c.clipPath(q, doAntiAlias=True); mundo(); c.restore()
for w, a in ((34, 60), (18, 120), (7, 255)):
    p = P_line(w, "#FFF3C4"); p.setAlpha(a); c.drawPath(q, p)

boneco("tiao", TX, 578, "grin", eyes="open", gaze_x=0.9, gaze_y=0.1, brow=0.5, ls=-125, le=-15, rs=86, re=30, hand_l="open", hand_r="grip")
RX, RY = 490, 462
c.drawCircle(RX, RY, 170, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial((RX, RY), 170, [col("#FFE27A", 190), col("#FFE27A", 0)])))
prop("relogio", RX, RY - 95, 820, 0, hora=90.0, glow=0.5, aperta=0.0)

for dx, sombra in ((6, 1), (0, 0)):
    texto("PAREI", 668 + dx, 142 + dx, 128, "#1A1030" if sombra else "#FFFDF5")
    texto("O TEMPO!", 668 + dx, 262 + dx, 112, "#1A1030" if sombra else "#FFC94A")

os.makedirs(os.path.join(ROOT, "entrega", "ep03"), exist_ok=True)
img = surf.makeImageSnapshot().resize(W, H, CUBICO)
img.save(os.path.join(ROOT, "entrega", "ep03", "thumbnail.png"))
img.save(os.path.join(ROOT, "entrega", "ep03", "thumbnail.jpg"), skia.kJPEG, 93)
