"""Gera uma folha de contato com quadros de uma sequência (revisão rápida).
Uso: python3 tools/stills.py c0_abertura:build saida.png t1 t2 ... (ou 'auto' n)"""
import sys, os, importlib
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import skia
mod, fn = sys.argv[1].split(":")
S = getattr(importlib.import_module("seqs." + mod), fn)()
out = sys.argv[2]
if sys.argv[3] == "auto":
    n = int(sys.argv[4]); ts = [S.duration * (i + 0.5) / n for i in range(n)]
else:
    ts = [float(x) for x in sys.argv[3:]]
cols = 4; rows = (len(ts) + cols - 1) // cols
tw, th = 480, 270
sheet = skia.Surface(tw * cols, th * rows)
c = sheet.getCanvas(); c.clear(skia.ColorBLACK)
surf = skia.Surface(1920, 1080)
f = skia.Font(None, 22)
for i, t in enumerate(ts):
    S.draw_frame(surf.getCanvas(), t)
    img = surf.makeImageSnapshot()
    x, y = (i % cols) * tw, (i // cols) * th
    c.drawImageRect(img, skia.Rect.MakeXYWH(x, y, tw, th), skia.SamplingOptions(skia.FilterMode.kLinear))
    c.drawString(f"{t:.2f}s", x + 8, y + 24, f, skia.Paint(Color=skia.ColorYELLOW))
sheet.makeImageSnapshot().save(out)
print("dur", round(S.duration, 2), "cuts", [round(x, 1) for x in sorted(S.cuts)])
