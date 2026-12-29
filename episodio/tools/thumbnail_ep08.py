"""Capa do EP08 (1280x720), em entrega/ep08/: a mãe pergunta quem é ele, e ele está se desmanchando.
As figuras vêm de blender/capa8.py (fundo, mãe, tudo). Uso: python3 tools/thumbnail_ep08.py [PASTA]"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); os.chdir(R); P = sys.argv[1] if len(sys.argv) > 1 else "build/ep8/capa"
fu, ma, tu = (np.asarray(Image.open(f"{P}/{n}.png").convert("RGB"), np.float32) for n in ("fundo", "mae", "tudo")); H, W = tu.shape[:2]; E = W / 1920
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); x, y = xx / W, yy / H
# fundo liso e limpo: roxo com luz atrás dos dois e o chão mais claro
r = np.clip(np.hypot((x - 0.5) / 0.75, (y - 0.52) / 0.80), 0, 1)[..., None]; cor = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32); bg = cor("#8A6CFF") * (1 - r) ** 1.2 + cor("#4527A8") * (1 - (1 - r) ** 1.2)
c = np.clip(((x - 0.5) / 0.60) ** 2 + ((y - 1.06) / 0.215) ** 2, 0, 9); a = np.clip((1 - c) / 0.035, 0, 1)[..., None]; bg = bg * (1 - a) + (cor("#C9B4FF") * (1 - 0.25 * y[..., None]) + 18) * a
le = lambda n: np.asarray(Image.open(f"{P}/{n}.png").convert("RGB"), np.float32); mp, tp = le("mae_p"), le("tudo_p")
al = lambda A, B: np.clip(1.25 * (1 - np.abs(A - B).max(2) / np.maximum(fu.max(2), 30)) - 0.22, 0, 1)      # onde o cenário apagado não muda nada, é boneco
mm = al(ma, mp); me = np.clip(al(tu, tp) - mm, 0, 1) * (np.abs(tu - ma).max(2) > 2)
im = bg.copy()
for (cx, cy, rx) in ((0.325, 0.955, 0.075), (0.640, 0.972, 0.085)):
    s = np.clip(1 - np.hypot((x - cx) / rx, (y - cy) / 0.022), 0, 1)[..., None]; im *= 1 - 0.42 * s ** 0.8
im = im * (1 - mm[..., None]) + ma * mm[..., None]
# ele se desmancha em quadradinhos, do braço que acena e das pernas para fora
g = np.random.default_rng(11); q = int(round(15 * E)); ys, xs = np.where(me > 0.5); x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max(); fica = me.copy(); voa = []
for j in range(y0 // q, y1 // q + 1):
    for i in range(x0 // q, x1 // q + 1):
        b = (slice(j * q, (j + 1) * q), slice(i * q, (i + 1) * q)); m = me[b]
        if m.size and m.mean() > 0.05:
            u = ((i * q - x0) / (x1 - x0) * 0.92 + (j * q - y0) / (y1 - y0) * 0.42 - 0.74) / 0.52; k = u - g.random() * 0.75
            if k > 0:
                fica[b] = 0; d = (30 + 330 * k ** 1.25) * E * (0.55 + 0.9 * g.random()); an = np.radians(-28 + g.normal(0, 24)); voa.append((k, i * q + d * np.cos(an), j * q + d * np.sin(an), q * (1.02 - 0.55 * min(1, k)), tu[b][m > 0.5].mean(0) if (m > 0.5).any() else tu[b].mean((0, 1)), float(np.clip(1.15 - 0.75 * k, 0.2, 1)) * min(1, m.mean() * 1.6)))
im = im * (1 - fica[..., None]) + tu * fica[..., None]; o = Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)).convert("RGBA")
for k, X, Y, t, co, al in sorted(voa, key=lambda v: -v[0]):
    z = Image.new("RGBA", (int(t * 2.2) + 2,) * 2, (0, 0, 0, 0)); d = ImageDraw.Draw(z); h = z.width / 2; d.rounded_rectangle((h - t / 2, h - t / 2, h + t / 2, h + t / 2), t * 0.22, fill=(*map(int, co), int(255 * al))); z = z.rotate(float(g.uniform(-40, 40)) * min(1, k * 2), Image.BICUBIC); o.alpha_composite(z, (max(0, min(W - z.width, int(X))), max(0, min(H - z.height, int(Y)))))
i = o.convert("RGB").resize((1280, 720), Image.LANCZOS); f = ImageFont.truetype("assets/fonts/Fredoka.ttf", 132); f.set_variation_by_axes([700, 100][:len(f.get_variation_axes())]); d = ImageDraw.Draw(i); pal = ["QUEM", "É", "VOCÊ?"]; lar = [d.textlength(p, font=f) for p in pal]; vao = 52
for dy, e1, c1, c2 in ((96, 18, "#1A1030", "#1A1030"), (89, 12, "#FFD23F", "#2A1240")):
    X = 640 - (sum(lar) + vao * 2) / 2
    for p, l in zip(pal, lar):
        d.text((X, dy), p, font=f, fill=c1, stroke_width=e1, stroke_fill=c2, anchor="lm"); X += l + vao
os.makedirs("entrega/ep08", exist_ok=True); p = os.environ.get("SAIDA", "entrega/ep08/thumbnail.png"); i.save(p); i.save(p[:-3] + "jpg", quality=93); print(p, len(voa), "pedacinhos")
