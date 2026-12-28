"""Foto de perfil do canal: põe o fundo azul atrás do personagem e confere se fica bom dentro da bolinha do YouTube.

  1) python blender/foto_canal.py -- --saida build/pov/foto_canal.png          (ambiente bpy: só o personagem)
  2) python3 tools/foto_canal.py [build/pov/foto_canal.png] [out/foto_do_canal.png]
"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
ent = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "build", "pov", "foto_canal.png")
sai = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, "out", "foto_do_canal.png")
N = 1600


def fundo(n):
    """azul que vai do claro (em cima) para o forte (embaixo), com uma luz redonda atrás da cabeça"""
    y, x = np.mgrid[0:n, 0:n].astype(np.float32) / n; c = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32); a, b, luz = c("#58B6FF"), c("#2B63F2"), c("#A9E2FF")
    t = np.clip((y - 0.05) / 0.95, 0, 1)[..., None]; o = a * (1 - t) + b * t; r = np.sqrt((x - 0.5) ** 2 + (y - 0.36) ** 2); g = np.exp(-(r / 0.40) ** 4)[..., None] * 0.55; return o * (1 - g) + luz * g


def main():
    p = Image.open(ent).convert("RGBA"); A = np.asarray(p, np.float32) / 255; A[..., :3] *= A[..., 3:]
    q = np.stack([np.asarray(Image.fromarray(A[..., c]).resize((N, N), Image.LANCZOS)) for c in range(4)], -1); q = np.clip(q, 0, 1); k = q[..., 3:]
    som = Image.fromarray((k[..., 0] * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(N * 0.016)); d = int(N * 0.012); som = np.pad(np.asarray(som, np.float32) / 255, ((d, 0), (0, 0)))[:N, :, None] * 0.26          # sombra macia: solta o personagem do fundo
    f = fundo(N) / 255; f = f * (1 - som) + np.array([0.08, 0.06, 0.38], np.float32) * som; o = f * (1 - k) + q[..., :3]; im = Image.fromarray((np.clip(o, 0, 1) * 255 + 0.5).astype(np.uint8)); im.save(sai, optimize=True); print("pronto", sai, im.size, f"{os.path.getsize(sai) / 1e6:.2f} MB")
    # prova: como fica na bolinha, grande e pequenininho, no claro e no escuro
    W = Image.new("RGB", (1500, 760), "#FFFFFF"); ImageDraw.Draw(W).rectangle((750, 0, 1500, 760), fill="#0F0F0F"); x0 = 0
    for lado in (0, 750):
        for d, (x, yy) in {520: (30, 30), 176: (560, 40), 88: (600, 250), 48: (620, 370), 24: (632, 450)}.items():
            m = Image.new("L", (d * 4, d * 4), 0); ImageDraw.Draw(m).ellipse((0, 0, d * 4 - 1, d * 4 - 1), fill=255); W.paste(im.resize((d, d), Image.LANCZOS), (lado + x, yy), m.resize((d, d), Image.LANCZOS))
    W.save(os.path.join(ROOT, "build", "pov", "foto_canal_prova.png"))


main()
