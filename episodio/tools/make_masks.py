"""Gera camadas de primeiro plano recortadas dos cenários (ex.: a lixeira da rua),
para que os personagens passem por trás delas."""
import os
import numpy as np
from PIL import Image, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
SETS = os.path.join(HERE, "..", "assets", "sets")


def bin_layer():
    src = os.path.join(SETS, "rua.png")
    out = os.path.join(SETS, "rua_bin.png")
    im = Image.open(src).convert("RGB")
    a = np.asarray(im).astype(int)
    mask = np.zeros(a.shape[:2], np.uint8)
    x0, x1, y0, y1 = 600, 960, 2330, 2745
    sub = a[y0:y1, x0:x1]
    m = (sub[..., 1] - sub[..., 0]) > 30
    mask[y0:y1, x0:x1] = m * 255
    mk = Image.fromarray(mask).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(1.2))
    rgba = im.copy()
    rgba.putalpha(mk)
    rgba.save(out)
    print("ok", out, int(m.sum()))


def tree_alpha():
    """O pós-processamento (nlmeans) perde o alfa das camadas da árvore; o fundo
    renderizado é preto puro, então o alfa é recuperado por recorte."""
    for n in ("praca_dia_tree", "praca_noite_tree", "praca_noite_tree_lit"):
        f = os.path.join(SETS, n + ".png")
        im = Image.open(f).convert("RGBA")
        a = np.asarray(im).astype(np.int32)
        if a[..., 3].min() < 255:
            continue
        m = a[..., :3].max(-1)
        mask = Image.fromarray(((m > 10) * 255).astype(np.uint8))
        mask = mask.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1.0))
        im.putalpha(mask)
        im.save(f)
        print("alfa", n)


if __name__ == "__main__":
    bin_layer()
    tree_alpha()
