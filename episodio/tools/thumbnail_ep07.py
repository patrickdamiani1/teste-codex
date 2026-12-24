"""Capa do EP07 (1280x720), em entrega/ep07/: o Super Tião dando um soco no monstro de pedra."""
import sys, os, math
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); sys.path.insert(0, os.path.join(R, "src")); os.chdir(R)
from PIL import Image, ImageDraw, ImageFont
import skia
from seqs.ep7_base import *
from seqs.ep7_base import _raios, _lascas

c = Heroi("capa", "ceu_cidade", "capa", ceu="dia"); S, u = c.S, c.u; S.keep_feet = False
S.custom(lambda cv, t: _raios(cv, 0.2, c.x(0.35), c.fl - 2.7 * u, "#FFFFFF", 70, 16), z=-20)
Mo = c.monstro(2.0, 3.55); Mo.a.key(-1, 0, y=c.fl - 0.62 * u); Mo.pose(-1, 0, inclina=4, olho_x=-0.9, olho_y=0.3, boca=0.9); Mo.pose(-1, 0, rach=3.0)
T = c.tiao(0, 1, 2, "grin", heroi=True, scale=2.0); T.auto_blink = False; T.pose(-1, 0, x=c.x(-1.55), y=c.fl - 0.95 * u, tilt=24, rs=112, re=0, reach=1.35, ls=-30, le=60, lt=-10, rt=16, rk=40, lk=20, hand_r="fist", hand_l="fist", vento=0.95, gaze_x=0.0)
_lascas(c, 0.4, c.x(0.95), c.fl - 2.3 * u, 5, 12)
S.cut(0, c.x(0.2), c.fl - 2.72 * u, 8.4 * u); S.t = 3; S.duration = 3
p = os.environ.get("SAIDA", "entrega/ep07/thumbnail.png"); S.still(0.52, p); i = Image.open(p).convert("RGB").resize((1280, 720), Image.LANCZOS)
f = ImageFont.truetype("assets/fonts/Fredoka.ttf", int(os.environ.get("TAM", 118))); f.set_variation_by_axes([700, 100][:len(f.get_variation_axes())]); d = ImageDraw.Draw(i); s = os.environ.get("TEXTO", "VIREI SUPER-HERÓI?")
d.text((640, 84), s, font=f, fill="#1A1030", stroke_width=16, stroke_fill="#1A1030", anchor="mm"); d.text((640, 78), s, font=f, fill="#FFD23F", stroke_width=11, stroke_fill="#2A1240", anchor="mm")
i.save(p); i.save(p[:-3] + "jpg", quality=93)
