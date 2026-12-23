"""Gera fichas/personagens_ep02.png: a família do Roberto, na mesma escala, com o Tião."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import skia
from rig import Rig, DEFAULT_POSE, P_fill
from scene import FONT, FACES, ARMS
W, H = 1920, 1080
surf = skia.Surface(W, H); c = surf.getCanvas(); c.clear(skia.Color(246, 238, 226))
c.drawString("Episódio 2 · Personagens", 70, 95, skia.Font(FONT, 58), P_fill("#321A38"))
ELENCO = [("tiao", "Tião", "11 anos", "happy", "relax"), ("roberto", "Roberto", "o pai", "worried", "relax"),
          ("luciana", "Luciana", "a mãe", "happy", "relax"), ("lara", "Lara", "a filha, 9 anos", "happy", "relax"),
          ("davi", "Davi", "o filho, 5 anos", "joy", "cheer")]
for i, (k, nome, desc, face, arms) in enumerate(ELENCO):
    x = 215 + i * 372
    p = dict(DEFAULT_POSE); p.update(FACES[face]); p.update(ARMS[arms]); p.update(x=x, y=900)
    if k == "roberto":
        p["pencil"] = 0.0
    Rig(k, 385).draw(c, p, shadow_y=900)
    for txt, y, s in ((nome, 975, 46), (desc, 1020, 30)):
        f = skia.Font(FONT, s)
        c.drawString(txt, x - f.measureText(txt) / 2, y, f, P_fill("#321A38"))
surf.makeImageSnapshot().save(os.path.join(os.path.dirname(__file__), "..", "fichas", "personagens_ep02.png"))
