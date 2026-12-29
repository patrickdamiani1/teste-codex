"""Gera fichas/personagens.png: turnaround e expressões de cada personagem."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import skia
from rig import Rig, DEFAULT_POSE, P_fill, SPECS
from scene import FONT, FACES, ARMS
W, H = 2400, 1500
surf = skia.Surface(W, H); c = surf.getCanvas(); c.clear(skia.Color(246, 238, 226))
f1 = skia.Font(FONT, 54); f2 = skia.Font(FONT, 26)
c.drawString("Fichas de personagem · Tudo que o Tião Solta Cai pra Cima", 60, 80, f1, P_fill("#321A38"))
rows = [("tiao", "TIÃO · 11 anos · 1,35 m · moletom coral, bermuda turquesa, lápis amarelo atrás da orelha"),
        ("bia", "BIA · 15 anos · 1,62 m · camiseta turquesa, calça lilás, ELÁSTICO AMARELO no rabo de cavalo"),
        ("cida", "DONA CIDA · feirante · 1,52 m · vestido turquesa, avental coral, óculos redondos, apito")]
poses = [dict(), dict(facing=-1), dict(head_turn=0.7, gaze_x=1, **{k: v for k, v in ARMS["point"].items()}),
         dict(**FACES["joy"], **{k: v for k, v in ARMS["cheer"].items()}), dict(**FACES["shock"], **{k: v for k, v in ARMS["panic"].items()}),
         dict(**FACES["annoyed"]), dict(**FACES["worried"]), dict(talk=0.8, vowel="a")]
for ri, (key, label) in enumerate(rows):
    y0 = 140 + ri * 450
    c.drawString(label, 60, y0 + 30, f2, P_fill("#321A38"))
    r = Rig(key, 260 / SPECS[key]["height_m"] * (1.35 if key != "tiao" else 1.0) / 1.35 * 1.0)
    for i, pp in enumerate(poses):
        p = dict(DEFAULT_POSE); p.update(pp)
        p["x"] = 170 + i * 290; p["y"] = y0 + 420
        r.draw(c, p, shadow_y=p["y"])
surf.makeImageSnapshot().save(os.path.join(os.path.dirname(__file__), "..", "fichas", "personagens.png"))
