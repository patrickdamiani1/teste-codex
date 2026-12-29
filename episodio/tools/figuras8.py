"""Imagens de apoio do EP08 (letreiros, relógio, desenhos, tela do celular): build/ep8/figuras/*.png
  python3 tools/figuras8.py            -> letreiros, relógios, desenhos e botões
  python3 tools/figuras8.py celular    -> tela do celular (precisa de rosto_macarrao.png, feito por blender/fotos8.py)
"""
import math, os, random, sys
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D = os.path.join(R, "build", "ep8", "figuras"); os.makedirs(D, exist_ok=True)
TINTA = "#1E0B50"


def fonte(t, w=700):
    f = ImageFont.truetype(os.path.join(R, "assets", "fonts", "Fredoka.ttf"), t)
    try:
        f.set_variation_by_axes([w, 100] if len(f.get_variation_axes()) > 1 else [w])
    except Exception:
        pass
    return f


def letras(t, tam, cor="#FFFFFF", cor2=None, borda=10, sombra=9, tinta=TINTA, ang=0, solta=0):
    """texto gordinho com contorno, degradê e sombra dura; solta = letras dançando"""
    f = fonte(tam); W = int(f.getlength(t)) + 4 * borda + 60 + abs(solta) * 4; H = int(tam * 1.5) + 4 * borda + 40; m = Image.new("L", (W, H), 0); d = ImageDraw.Draw(m); x = 2 * borda + 30
    for i, c in enumerate(t):
        dy = solta * math.sin(i * 1.7) if solta else 0; g = Image.new("L", (W, H), 0); ImageDraw.Draw(g).text((x, 2 * borda + 14 + dy), c, font=f, fill=255); g = g.rotate((-1) ** i * abs(solta) * 0.35, center=(x + f.getlength(c) / 2, H / 2), resample=Image.BICUBIC) if solta else g; m = ImageChops.lighter(m, g); x += f.getlength(t[:i + 1]) - f.getlength(t[:i])
    e = m.filter(ImageFilter.MaxFilter(2 * (borda // 2) + 1)).filter(ImageFilter.MaxFilter(2 * (borda // 2) + 1)).filter(ImageFilter.GaussianBlur(1.2)); e = e.point(lambda v: min(255, int(v * 1.6))); o = Image.new("RGBA", (W, H + sombra), (0, 0, 0, 0)); T = Image.new("RGBA", (W, H), tinta)
    for k in range(sombra, -1, -1):
        o.paste(T, (0, k), e)
    G = Image.new("RGB", (W, H)); c0, c1 = [tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) for c in (cor, cor2 or cor)]; [ImageDraw.Draw(G).line((0, y, W, y), tuple(int(a + (b - a) * min(1, max(0, (y / H - 0.25) / 0.5))) for a, b in zip(c0, c1))) for y in range(H)]; o.paste(G, (0, 0), m)
    if ang:
        o = o.rotate(ang, expand=True, resample=Image.BICUBIC)
    return o.crop(o.getbbox())


def salva(n, i):
    i.save(os.path.join(D, n + ".png")); return i


def cartao(t, tam, fundo, cor="#FFFFFF", icone=None):
    f = fonte(tam); w = int(f.getlength(t)) + tam * (2 if icone else 1) + 40; h = int(tam * 1.55); o = Image.new("RGBA", (w + 24, h + 30), (0, 0, 0, 0)); d = ImageDraw.Draw(o); d.rounded_rectangle((4, 14, w + 18, h + 26), h // 2, fill=TINTA); d.rounded_rectangle((4, 4, w + 18, h + 14), h // 2, fill=TINTA); d.rounded_rectangle((12, 12, w + 10, h + 6), h // 2 - 8, fill=fundo); x = (w + 22 - f.getlength(t) - (tam * 1.05 if icone == "volta" else tam if icone else 0)) / 2
    if icone == "volta":
        for k in (0, 1):
            a, b = x + k * tam * 0.42, h / 2 + 9; d.polygon([(a, b), (a + tam * 0.42, b - tam * 0.34), (a + tam * 0.42, b + tam * 0.34)], fill=cor)
        x += tam * 1.05
    if icone == "hora":
        c, r = (x + tam * 0.36, h / 2 + 9), tam * 0.38; d.ellipse((c[0] - r, c[1] - r, c[0] + r, c[1] + r), fill=cor); d.line((c[0], c[1], c[0], c[1] - r * 0.66), fill=fundo, width=9); d.line((c[0], c[1], c[0] + r * 0.46, c[1] + r * 0.16), fill=fundo, width=9); x += tam * 1.0
    d.text((x, h / 2 + 9), t, font=f, fill=cor, anchor="lm"); return o


def desenho(k, w=420, h=520):
    """desenho de criança com giz de cera"""
    g = random.Random(k); s = 2; o = Image.new("RGBA", (w * s, h * s), "#FFFDF6"); d = ImageDraw.Draw(o); P = lambda *q: [(x * s, y * s) for x, y in q]
    def giz(q, c, l=9):
        for _ in range(2):
            d.line(P(*[(x + g.uniform(-2, 2), y + g.uniform(-2, 2)) for x, y in q]), fill=c, width=l * s, joint="curve"); [d.ellipse(((x - l / 2) * s, (y - l / 2) * s, (x + l / 2) * s, (y + l / 2) * s), fill=c) for x, y in q]
    circ = lambda x, y, r, c, l=9: giz([(x + r * math.cos(a / 14 * 2 * math.pi) * (1 + g.uniform(-.04, .04)), y + r * math.sin(a / 14 * 2 * math.pi)) for a in range(15)], c, l)
    def enche(x0, y0, x1, y1, c):
        n = 7
        for i in range(n):
            y = y0 + (y1 - y0) * (i + 0.5) / n; giz([(x0 + g.uniform(-3, 3), y), (x1 + g.uniform(-3, 3), y + g.uniform(-5, 5))], c, 10)
    def boneco(x, y, k_, roupa, cabelo=None, saia=False, careca=False):
        circ(x, y, 46 * k_, "#E8A070", 7); [d.ellipse(((x + i * 16 * k_ - 5) * s, (y - 8) * s, (x + i * 16 * k_ + 5) * s, (y + 4) * s), fill="#2A1A3A") for i in (-1, 1)]; giz([(x - 18 * k_, y + 16 * k_), (x, y + 25 * k_), (x + 18 * k_, y + 16 * k_)], "#E8453C", 6); enche(x - 30 * k_, y + 56 * k_, x + 30 * k_, y + 130 * k_, roupa); giz([(x - 34 * k_, y + 74 * k_), (x - 74 * k_, y + 100 * k_)], roupa, 10); giz([(x + 34 * k_, y + 74 * k_), (x + 74 * k_, y + 100 * k_)], roupa, 10)
        [giz([(x + i * 16 * k_, y + 134 * k_), (x + i * 18 * k_, y + 188 * k_)], "#3B49B8" if not saia else "#E8A070", 11) for i in (-1, 1)]
        if cabelo:
            for i in range(9):
                a = math.pi + i * math.pi / 8; giz([(x + 44 * k_ * math.cos(a), y + 44 * k_ * math.sin(a)), (x + 62 * k_ * math.cos(a) + g.uniform(-4, 4), y + 62 * k_ * math.sin(a))], cabelo, 9)
    if k == 1:                                                   # ele e a mãe de mãos dadas
        boneco(140, 190, 1.0, "#FFC21F"); boneco(292, 172, 1.12, "#F0637A", "#4A2430", True); circ(355, 62, 34, "#FFB400", 12); [giz([(355 + 46 * math.cos(a), 62 + 46 * math.sin(a)), (355 + 62 * math.cos(a), 62 + 62 * math.sin(a))], "#FFB400", 7) for a in [i * 0.785 for i in range(8)]]; giz([(18, 420), (120, 412), (240, 424), (402, 414)], "#4DB05A", 16)
        q = [(215 + 17 * 1.5 * math.sin(a) ** 3, 82 - 1.5 * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a))) for a in [i * 2 * math.pi / 24 for i in range(25)]]; d.polygon(P(*q), fill="#F0503F")
    elif k == 2:                                                 # o cachorro caramelo
        circ(150, 220, 62, "#D88A3A", 11); enche(180, 236, 330, 320, "#E0A052"); [giz([(x, 322), (x, 392)], "#D88A3A", 14) for x in (196, 236, 292, 326)]; giz([(332, 250), (372, 200), (384, 160)], "#D88A3A", 13); [d.ellipse(((x - 7) * s, 204 * s, (x + 7) * s, 220 * s), fill="#2A1A3A") for x in (128, 172)]; d.ellipse((140 * s, 232 * s, 162 * s, 248 * s), fill="#2A1A3A"); giz([(98, 176), (74, 236), (92, 256)], "#A86424", 15); giz([(200, 176), (222, 232), (208, 252)], "#A86424", 15); giz([(20, 408), (400, 404)], "#4DB05A", 16); d.text((210 * s, 92 * s), "MEU CÃO", font=fonte(64 * s // 1, 600), fill="#3B6BE0", anchor="mm")
    elif k == 3:                                                 # a casa azul
        enche(110, 230, 310, 392, "#6CC5D9"); giz([(90, 226), (210, 120), (330, 226), (90, 226)], "#F08A3C", 15); enche(186, 312, 234, 390, "#FFC21F"); giz([(128, 262), (170, 262), (170, 300), (128, 300), (128, 262)], "#FFFFFF", 7); giz([(14, 408), (406, 400)], "#4DB05A", 17); circ(70, 70, 30, "#FFB400", 12); giz([(262, 74), (284, 58), (310, 66), (338, 56), (356, 76)], "#8FC8F0", 13); [(giz([(x, 404), (x, 372)], "#3E9A4A", 6), circ(x, 362, 10, c, 8)) for x, c in ((50, "#F0503F"), (366, "#F078A8"), (84, "#8B6BE0"))]
    elif k == 4:                                                 # "mãe, te amo"
        q = [(210 + 17 * 8.4 * math.sin(a) ** 3, 252 - 8.4 * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a))) for a in [i * 2 * math.pi / 48 for i in range(49)]]; d.polygon(P(*q), fill="#F0637A"); giz(q, "#D83A58", 11); d.text((210 * s, 232 * s), "MÃE", font=fonte(92 * s, 700), fill="#FFFFFF", anchor="mm"); d.text((210 * s, 452 * s), "te amo!", font=fonte(66 * s, 600), fill="#7A3BC4", anchor="mm"); [circ(x, y, 9, c, 8) for x, y, c in ((60, 60, "#FFB400"), (356, 80, "#35B0A0"), (52, 400, "#3B6BE0"), (366, 390, "#FFB400"))]
    elif k == 5:                                                 # foguete
        enche(168, 150, 252, 340, "#DADDEB"); giz([(166, 150), (210, 66), (254, 150)], "#F0503F", 16); giz([(166, 288), (118, 352), (166, 346)], "#F0503F", 14); giz([(254, 288), (302, 352), (254, 346)], "#F0503F", 14); circ(210, 206, 24, "#3B6BE0", 10); [giz([(x, 356), (x + g.uniform(-8, 8), 356 + h_)], c, 13) for x, h_, c in ((184, 60, "#FF9A2C"), (210, 92, "#FFC21F"), (236, 60, "#FF9A2C"))]; [d.ellipse(((x - 5) * s, (y - 5) * s, (x + 5) * s, (y + 5) * s), fill="#FFC21F") for x, y in ((60, 90), (348, 70), (90, 230), (356, 250), (60, 380), (340, 420))]
    return o.resize((w, h), Image.LANCZOS)


def relogio(t, cor="#F0503F"):
    return cartao(t, 118, cor, icone="hora")


def celular():
    W, H = 520, 1080; o = Image.new("RGBA", (W, H), "#E9E2FB"); d = ImageDraw.Draw(o); d.rectangle((0, 0, W, 132), fill="#5B3BC4"); d.ellipse((26, 34, 104, 112), fill="#FFC83A"); d.text((65, 72), "5B", font=fonte(38), fill=TINTA, anchor="mm"); d.text((122, 56), "5º B  ·  a turma", font=fonte(38, 600), fill="#FFFFFF", anchor="lm"); d.text((122, 98), "27 online", font=fonte(26, 500), fill="#D9CCFF", anchor="lm")
    def balao(y, t, cor, dir_=False, nome=None):
        f = fonte(36, 500); w = f.getlength(t) + 44; h = 66 + (34 if nome else 0); x = W - 22 - w if dir_ else 22; d.rounded_rectangle((x, y, x + w, y + h), 26, fill=cor); (d.text((x + 22, y + 24), nome, font=fonte(26, 600), fill="#E8604F", anchor="lm") if nome else None); d.text((x + 22, y + h - 34), t, font=f, fill="#2A1A4A", anchor="lm"); return y + h + 16
    y = balao(156, "vocês viram isso???", "#FFFFFF", nome="Lia"); f = os.path.join(D, "rosto_macarrao.png")
    if os.path.exists(f):
        r = Image.open(f).convert("RGBA").resize((430, 430), Image.LANCZOS); m = Image.new("L", (430, 430), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, 429, 429), 60, fill=255); d.rounded_rectangle((38, y - 8, 484, y + 438), 66, fill="#FFFFFF"); o.paste(r, (46, y), m)
    q = letras("MACARRÃO!", 66, "#FFD93A", "#FFA62B", 9, 6); o.alpha_composite(q, (int(261 - q.width / 2), y + 334)); y += 462
    y = balao(y, "kkkkkkkkkkk", "#C9F2D6", True); y = balao(y, "KKKKKKKKKK", "#FFFFFF", nome="Beto"); balao(y, "salvei a figurinha!", "#C9F2D6", True); return o


def contrato(w=560, h=1500):
    """contrato comprido da estrela, assinado com um ponto de interrogação (o personagem não tem nome)"""
    s = 2; o = Image.new("RGBA", (w * s, h * s), (0, 0, 0, 0)); d = ImageDraw.Draw(o); P = [(x, y * s) for y, x in [(10, 10 * s), (10, (w - 10) * s)]] + [((w - 10 - 4 * math.sin(i * 0.9)) * s, (10 + (h - 20) * i / 30) * s) for i in range(31)] + [((10 + 4 * math.sin(i * 0.9)) * s, (h - 10 - (h - 20) * i / 30) * s) for i in range(31)]; d.polygon(P, fill="#FFF8E2", outline="#D9B978"); g = random.Random(4)
    t = lambda x, y, q, f, c, a="mm": d.text((x * s, y * s), q, font=fonte(f * s, 700), fill=c, anchor=a); t(w / 2, 96, "CONTRATO", 84, "#5A3BC4"); t(w / 2, 168, "de pedido para estrela", 36, "#8B6BE0"); d.line([(60 * s, 206 * s), ((w - 60) * s, 206 * s)], fill="#F2B632", width=5 * s)
    for i, q in enumerate(("Eu queria que", "todo mundo", "esquecesse de mim.")):
        t(w / 2, 280 + 62 * i, q, 50, "#2A1A4A")
    y = 480
    while y < 1130:
        x = 60; fim = w - 60 - (g.random() * 160 if g.random() < 0.3 else 0)
        while x < fim:
            l = min(fim - x, 24 + g.random() * 70); d.line([(x * s, y * s), ((x + l) * s, y * s)], fill="#B9AED6", width=7 * s); x += l + 14
        y += 34
    t(w / 2, 1168, "(ninguém lê essa parte)", 28, "#A79BC8"); d.line([(80 * s, 1390 * s), ((w - 80) * s, 1390 * s)], fill="#2A1A4A", width=5 * s); t(w / 2, 1424, "assinatura", 32, "#8B6BE0"); t(w / 2, 1300, "?", 210, "#E8453C"); d.ellipse(((w - 190) * s, 1210 * s, (w - 60) * s, 1340 * s), outline="#F2A21F", width=9 * s); t(w - 125, 1276, "OK", 56, "#F2A21F"); return o.resize((w, h), Image.LANCZOS)


def coracao(w=420):
    """coração vermelho com contorno e brilho"""
    s = 3; o = Image.new("RGBA", (w * s, w * s), (0, 0, 0, 0)); d = ImageDraw.Draw(o); f = lambda k: [((w / 2 + k * 16 * math.sin(a) ** 3 * w / 40) * s, (w * 0.47 - k * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)) * w / 40) * s) for a in (i * math.pi / 90 for i in range(180))]; d.polygon(f(1.13), fill=TINTA); d.polygon(f(1.0), fill="#F0445A"); d.ellipse((w * 0.27 * s, w * 0.22 * s, w * 0.41 * s, w * 0.35 * s), fill="#FFB3BE"); return o.resize((w, w), Image.LANCZOS)


def nota(dupla=False, w=300, c0="#FFE98A", c1="#FFB52E"):
    """nota de música dourada, gordinha, com contorno"""
    m = Image.new("L", (w * 3, w * 3), 0); d = ImageDraw.Draw(m); k = w * 3 / 300.0; R = lambda *q: tuple(v * k for v in q)
    if dupla:
        d.ellipse(R(44, 190, 124, 250), fill=255); d.ellipse(R(172, 172, 252, 232), fill=255); d.rectangle(R(100, 74, 124, 220), fill=255); d.rectangle(R(228, 56, 252, 202), fill=255); d.polygon([v for p in ((100, 60), (252, 38), (252, 88), (100, 110)) for v in R(*p)], fill=255)
    else:
        d.ellipse(R(66, 180, 158, 250), fill=255); d.rectangle(R(132, 46, 158, 214), fill=255); d.polygon([v for p in ((132, 46), (158, 42), (222, 98), (226, 140), (158, 100)) for v in R(*p)], fill=255)
    m = m.filter(ImageFilter.GaussianBlur(5 * k)).point(lambda v: 255 if v > 118 else 0); e = m.filter(ImageFilter.GaussianBlur(9 * k)).point(lambda v: 255 if v > 26 else 0); G = Image.new("RGB", m.size); g = ImageDraw.Draw(G); a, b = [tuple(int(c[j:j + 2], 16) for j in (1, 3, 5)) for c in (c0, c1)]
    [g.line((0, y, m.width, y), tuple(int(p + (q - p) * y / m.height) for p, q in zip(a, b))) for y in range(m.height)]; o = Image.new("RGBA", m.size, (0, 0, 0, 0)); o.paste(Image.new("RGB", m.size, TINTA), (0, 0), e); o.paste(G, (0, 0), m); return o.resize((w, w), Image.LANCZOS)


def gota(w=120, h=180):
    """gota de chuva parada no ar, com contorno e brilho"""
    s = 6; m = Image.new("L", (w * s, h * s), 0); d = ImageDraw.Draw(m); r = 0.36 * w * s; cx, cy = w * s / 2, h * s * 0.66; d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=255); d.polygon([(cx, h * s * 0.07)] + [(cx + r * math.cos(a), cy - r * math.sin(a)) for a in (0.42, math.pi - 0.42)], fill=255); m = m.filter(ImageFilter.GaussianBlur(4 * s)).point(lambda v: 255 if v > 120 else 0)
    e = m.filter(ImageFilter.GaussianBlur(4 * s)).point(lambda v: 255 if v > 30 else 0); G = Image.new("RGB", m.size); g = ImageDraw.Draw(G); [g.line((0, y, m.width, y), tuple(int(p + (q - p) * y / m.height) for p, q in zip((236, 246, 255), (96, 168, 240)))) for y in range(m.height)]; o = Image.new("RGBA", m.size, (0, 0, 0, 0)); o.paste(Image.new("RGB", m.size, "#2C4FA8"), (0, 0), e); o.paste(G, (0, 0), m); d = ImageDraw.Draw(o); d.ellipse((cx - 0.55 * r, cy - 0.35 * r, cx - 0.15 * r, cy + 0.25 * r), fill=(255, 255, 255, 255)); d.ellipse((cx - 0.30 * r, cy + 0.38 * r, cx - 0.08 * r, cy + 0.60 * r), fill=(255, 255, 255, 230)); return o.resize((w, h), Image.LANCZOS)


def carimbo(t="CANCELADO", cor="#E8323A"):
    """carimbo vermelho"""
    f = fonte(150); W = int(f.getlength(t)) + 130; H = 260; m = Image.new("L", (W, H), 0); d = ImageDraw.Draw(m); d.rounded_rectangle((10, 10, W - 10, H - 10), 40, outline=255, width=18); d.text((W / 2, H / 2), t, font=f, fill=255, anchor="mm"); o = Image.new("RGBA", (W, H), (0, 0, 0, 0)); o.paste(Image.new("RGB", (W, H), "#FFFFFF"), (0, 0), m.filter(ImageFilter.MaxFilter(15))); o.paste(Image.new("RGB", (W, H), cor), (0, 0), m); return o.rotate(10, expand=True, resample=Image.BICUBIC)


def quadros():
    """fotos do tamanho de cada moldura da cozinha"""
    for i, (n, w, h, cx) in enumerate((("foto_ele", 0.52, 0.66, 0.5), ("foto_mae", 0.60, 0.46, 0.5), ("foto_amigo", 0.40, 0.40, 0.55), ("foto_cao", 0.54, 0.70, 0.5), ("foto_avo", 0.62, 0.48, 0.5)), 1):
        im = Image.open(os.path.join(D, n + ".png")).convert("RGB"); W, H = im.size; r = w / h; cw, ch = (W, W / r) if W / H < r else (H * r, H); x = (W - cw) * cx; y = (H - ch) * 0.4; im = im.crop((int(x), int(y), int(x + cw), int(y + ch))).resize((int(900 * w), int(900 * h)), Image.LANCZOS); salva(f"quadro{i}", im.convert("RGBA"))


if __name__ == "__main__":
    if "celular" in sys.argv:
        salva("tela_figurinha", celular()); sys.exit()
    if "quadros" in sys.argv:
        quadros(); sys.exit()
    salva("gota", gota()); salva("nota1", nota()); salva("nota2", nota(True)); salva("cancelado", carimbo())
    salva("tit_a", letras("E SE NINGUÉM", 178, "#FFFFFF", "#DDEBFF", 16, 14, solta=5)); salva("tit_b", letras("LEMBRASSE DE VOCÊ", 178, "#FFFFFF", "#DDEBFF", 16, 14, solta=5)); salva("tit_q", letras("?", 420, "#FFE03A", "#FFA51F", 22, 20))
    salva("ontem", cartao("1 DIA ANTES", 124, "#F0503F", icone="volta")); salva("hoje", cartao("HOJE", 124, "#2BA89A"))
    for a, b in (("r2330", "23:30"), ("r2338", "23:38"), ("r2345", "23:45"), ("r2352", "23:52"), ("r2359", "23:59"), ("r0000", "00:00")):
        salva(a, relogio(b, "#F0503F" if b != "00:00" else "#2BA89A"))
    salva("n10", letras("10!", 460, "#FFE03A", "#FF8A1F", 24, 20)); salva("vez1", letras("1!", 400, "#FFE03A", "#FF8A1F", 24, 20)); salva("vez2", letras("2!", 400, "#FFE03A", "#FF8A1F", 24, 20))
    for n in "54321":
        salva("n" + n, letras(n, 460, "#FFE03A", "#FF8A1F", 24, 20))
    salva("inscrever", letras("INSCREVER-SE", 150, "#FFFFFF", "#FFFFFF", 2, 0, "#FFFFFF")); salva("inscrito", letras("INSCRITO!", 150, "#FFFFFF", "#FFFFFF", 2, 0, "#FFFFFF")); salva("interroga", letras("?", 300, "#FFE03A", "#FFA51F", 18, 12)); salva("exclama", letras("!", 300, "#FFE03A", "#FFA51F", 18, 12)); salva("bum", letras("POW!", 230, "#FFE03A", "#FF6A2A", 18, 14, solta=8)); salva("bum2", letras("PÁ!", 250, "#FFE03A", "#FF6A2A", 18, 14, solta=8)); salva("ploft", letras("PLOFT!", 230, "#FFF2B0", "#FFC21F", 18, 14, solta=10)); salva("toin", letras("TÓIM!", 220, "#FFFFFF", "#BFE6FF", 18, 12, solta=8)); salva("tarde", letras("MAIS TARDE...", 96, "#FFFFFF", "#DDEBFF", 10, 8))
    b = Image.new("RGBA", (1000, 330), (0, 0, 0, 0)); d = ImageDraw.Draw(b); d.rounded_rectangle((10, 10, 990, 226), 96, fill=TINTA); d.polygon([(400, 200), (600, 200), (500, 326)], fill=TINTA); d.rounded_rectangle((24, 24, 976, 206), 84, fill="#FFFFFF"); d.polygon([(424, 196), (576, 196), (500, 300)], fill="#FFFFFF"); d.text((500, 116), "COMENTA AQUI!", font=fonte(108), fill="#7A5BE0", anchor="mm"); salva("comenta", b)
    salva("contrato", contrato()); salva("coracao", coracao())
    for k in range(1, 6):
        salva(f"desenho{k}", desenho(k))
    print(len(os.listdir(D)), "imagens")
