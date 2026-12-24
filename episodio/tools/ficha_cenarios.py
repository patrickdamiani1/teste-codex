"""Gera fichas/cenarios.png: os seis cenários renderizados no Blender, com legenda."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import skia
from rig import P_fill
from scene import FONT
ROOT = os.path.join(os.path.dirname(__file__), "..")
SETS = [("quarto", "QUARTO · cap. 0–1 · teto baixo: tudo gruda nele"),
        ("cozinha", "COZINHA · cap. 2 e pós-créditos · mesa, torradeira, luminária"),
        ("sala", "SALA · cap. 2 e 4 · o 'museu' do teto, porta para a rua"),
        ("rua", "RUA · cap. 2–4 · casa rosa com marquise, lixeira, céu aberto"),
        ("praca_dia", "PRAÇA (DIA) · cap. 4 · feira, barracas da feira (a árvore é uma camada à parte)"),
        ("praca_noite", "PRAÇA (NOITE) · cap. 5 · árvore apagada, depois acesa")]
W, H = 2400, 2280
surf = skia.Surface(W, H); c = surf.getCanvas(); c.clear(skia.Color(246, 238, 226))
f1 = skia.Font(FONT, 54); f2 = skia.Font(FONT, 26)
c.drawString("Fichas de cenário · Tudo que o Tião Solta Cai pra Cima", 60, 80, f1, P_fill("#321A38"))
c.drawString("Blender (Cycles) · contorno ameixa #321A38 · paleta coral / turquesa / amarelo quente · luz lateral", 60, 125, f2, P_fill("#321A38"))
tw, th = 1110, 624
for i, (name, label) in enumerate(SETS):
    x = 60 + (i % 2) * (tw + 60)
    y = 170 + (i // 2) * (th + 76)
    img = skia.Image.open(os.path.join(ROOT, "assets", "sets", name + ".png"))
    iw, ih = img.width(), img.height()
    # recorte 16:9 na altura do chão (onde a ação acontece)
    ch = iw * 9 / 16
    cy = min(ih - ch, max(0, ih * 0.62 - ch / 2))
    h = th
    w = tw
    c.drawImageRect(img, skia.Rect.MakeXYWH(0, cy, iw, ch), skia.Rect.MakeXYWH(x, y, w, h),
                    skia.SamplingOptions(skia.FilterMode.kLinear))
    c.drawString(label, x, y + h + 34, f2, P_fill("#321A38"))
surf.makeImageSnapshot().save(os.path.join(ROOT, "fichas", "cenarios.png"))
