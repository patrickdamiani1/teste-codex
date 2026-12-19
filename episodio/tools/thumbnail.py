"""Gera entrega/thumbnail.png (1280x720) a partir de um quadro do capítulo 4."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import skia
from scene import FONT
from seqs import c4_feira
ROOT = os.path.join(os.path.dirname(__file__), "..")
S = c4_feira.build()
big = skia.Surface(1920, 1080)
S.draw_frame(big.getCanvas(), 55.0)
img = big.makeImageSnapshot()
surf = skia.Surface(1280, 720)
c = surf.getCanvas()
c.drawImageRect(img, skia.Rect.MakeXYWH(0, 0, 1280, 720), skia.SamplingOptions(skia.FilterMode.kLinear))


def outlined(txt, x, y, size, fill):
    f = skia.Font(FONT, size); f.setEmbolden(True)
    st = skia.Paint(AntiAlias=True, Color=skia.Color(0x32, 0x1A, 0x38), Style=skia.Paint.kStroke_Style, StrokeWidth=size * 0.2,
                    StrokeJoin=skia.Paint.kRound_Join)
    c.drawString(txt, x, y, f, st)
    c.drawString(txt, x, y, f, skia.Paint(AntiAlias=True, Color=fill))


outlined("TUDO QUE", 760, 300, 92, skia.Color(0xFB, 0xF8, 0xF3))
outlined("ELE SOLTA", 760, 400, 92, skia.Color(0xFB, 0xF8, 0xF3))
outlined("CAI PRA", 760, 520, 112, skia.Color(0xFF, 0xC9, 0x4A))
outlined("CIMA!", 760, 640, 112, skia.Color(0xFF, 0xC9, 0x4A))
surf.makeImageSnapshot().save(os.path.join(ROOT, "entrega", "thumbnail.png"))
