"""Imagens de apoio do EP09 (título, carteirinha, senha, notas, vidros, bolha do fôlego...): build/ep9/figuras/*.png    python3 tools/figuras9.py [nome ...]"""
import math, os, random, shutil, sys
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import figuras8 as F8
from figuras8 import R, TINTA, cartao, fonte, letras
D = os.path.join(R, "build", "ep9", "figuras"); os.makedirs(D, exist_ok=True); FEITAS = {}


def fig(f):
    FEITAS[f.__name__] = f; return f


def salva(n, i):
    i.save(os.path.join(D, n + ".png")); return i


def grade(n):
    y, x = np.mgrid[0:n, 0:n].astype(np.float32); return (x - n / 2 + 0.5) / (n / 2), (n / 2 - y - 0.5) / (n / 2)


sm = lambda v, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))
hexa = lambda c: np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], np.float32)


def rgba(cor, a):
    return Image.fromarray(np.dstack([np.clip(cor, 0, 255), np.clip(a, 0, 1) * 255]).astype(np.uint8), "RGBA")


@fig
def titulo():
    salva("tit1", letras("E SE VOCÊ PUDESSE", 118, "#FFFFFF", "#D8F6FF", 13, 12)); salva("tit2", letras("RESPIRAR", 236, "#FFE45C", "#FFB02E", 17, 16)); salva("tit3", letras("DEBAIXO D'ÁGUA", 172, "#8FF3FF", "#2FB9F2", 15, 14)); salva("tit4", letras("?", 330, "#FFE45C", "#FF9A2E", 17, 16))


@fig
def cartoes():
    salva("hoje", cartao("HOJE DE MANHÃ", 74, "#FF8A2B", icone="hora")); salva("volta", cartao("VOLTANDO O FILME", 60, "#7A5BD0", icone="volta")); salva("duas_horas", letras("2 HORAS DEPOIS...", 150, "#FFFFFF", "#BDEBFF", 14, 13, solta=9)); salva("ano98", cartao("1998", 92, "#B07A4A")); salva("cinquenta", cartao("50 ANOS ATRÁS", 74, "#B07A4A")); salva("agora_", cartao("NO DIA SEGUINTE", 74, "#FF8A2B", icone="hora"))
    for i, t in enumerate(("10 metros", "20 metros", "30 metros", "50 metros", "100 metros", "1.000 metros")):
        salva(f"fundo{i}", letras(t, 120 + 10 * i, "#FFFFFF", ("#D8F6FF", "#BDEBFF", "#9FD8FF", "#8FB8FF", "#A9A0FF", "#FF9AD0")[i], 12, 11))
    for i, (h, m) in enumerate(((16, 20), (16, 32), (16, 41), (16, 50), (16, 57), (17, 0))):
        relogio(h, m, i)


def relogio(h, m, i):
    o = Image.new("RGBA", (360, 150), (0, 0, 0, 0)); d = ImageDraw.Draw(o); d.rounded_rectangle((4, 10, 356, 146), 44, fill=TINTA); d.rounded_rectangle((4, 2, 356, 136), 44, fill=TINTA); d.rounded_rectangle((14, 12, 346, 126), 34, fill="#FF7A4A" if i < 5 else "#E0364A"); c = (74, 84); d.pieslice((c[0] - 40, c[1] - 40, c[0] + 40, c[1] + 40), 180, 360, fill="#FFE45C")
    for k in range(5):
        a = math.pi + (k + 0.5) * math.pi / 5; d.line((c[0] + 47 * math.cos(a), c[1] + 47 * math.sin(a), c[0] + 60 * math.cos(a), c[1] + 60 * math.sin(a)), fill="#FFE45C", width=8)
    d.line((22, 88, 126, 88), fill="#FFFFFF", width=8); d.text((236, 70), f"{h}:{m:02d}", font=fonte(82), fill="#FFFFFF", anchor="mm"); salva(f"hora{i}", o)


@fig
def sons():
    for n, t, c, c2, ang in (("splash", "SPLASH!", "#FFFFFF", "#8FE8FF", 6), ("plop", "PLOP!", "#FFFFFF", "#8FE8FF", -5), ("toc", "TOC!", "#FFE45C", "#FF9A2E", 7), ("cras", "CRÁS!", "#FFFFFF", "#9FE0FF", -6), ("blub", "BLUB!", "#C8F8FF", "#5FC8F8", 5), ("priii", "PRIII!", "#FFE45C", "#FF8A2E", -5), ("carimbada", "PÁ!", "#FF8A7A", "#E0364A", 8), ("bum", "BUM!", "#FFE45C", "#FF8A2E", 7), ("bum2", "PÁ!", "#FFE45C", "#FF8A2E", -7), ("crec", "CREC!", "#FFFFFF", "#FFC8A8", 6), ("vrum", "VRUUM!", "#FFE45C", "#FF8A2E", -4), ("clac", "CLAC CLAC!", "#FFFFFF", "#FFC8DC", 5)):
        salva(n, letras(t, 190, c, c2, 15, 14, ang=ang, solta=8))


@fig
def notas():
    for n, c in ((10, "#3DBB6E"), (9, "#2F8FE8"), (8, "#FF8A2B"), (0, "#F0503F")):
        o = Image.new("RGBA", (260, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(o); d.rounded_rectangle((4, 4, 256, 296), 34, fill=TINTA); d.rounded_rectangle((16, 16, 244, 284), 24, fill="#FFFDF2"); d.rounded_rectangle((16, 16, 244, 58), 24, fill=c); d.rectangle((16, 42, 244, 58), fill=c); d.text((130, 172), str(n), font=fonte(176), fill=c, anchor="mm"); salva(f"nota{n}", o)


@fig
def senha():
    o = Image.new("RGBA", (420, 560), (0, 0, 0, 0)); d = ImageDraw.Draw(o); P = [(14, 30)]
    for i in range(15):
        P += [(14 + 28 * i, 30 if i % 2 == 0 else 6)]
    P += [(406, 30)] + [(406, 530)] + [(406 - 28 * i, 530 if i % 2 == 0 else 554) for i in range(15)] + [(14, 530)]; d.polygon(P, fill=TINTA); Q = [(x * 0.955 + 9.5, y * 0.965 + 9.8) for x, y in P]; d.polygon(Q, fill="#FFF8DC"); d.text((210, 92), "SENHA", font=fonte(86), fill="#7A5BD0", anchor="mm"); d.text((210, 286), "1", font=fonte(330), fill="#F0503F", anchor="mm"); d.line((52, 446, 368, 446), fill="#D8CDB0", width=6); d.text((210, 486), "aguarde sua vez", font=fonte(40, 600), fill="#8A7FB8", anchor="mm"); salva("senha1", o)


@fig
def telas():
    o = Image.new("RGBA", (540, 1080), "#24164F"); d = ImageDraw.Draw(o); c = (270, 400)
    for i, r in enumerate((60, 120, 180)):
        d.arc((c[0] - r, c[1] - r, c[0] + r, c[1] + r), 225, 315, fill="#6A5AA8", width=30)
    d.ellipse((248, 378, 292, 422), fill="#6A5AA8"); d.line((130, 250, 410, 520), fill="#FF5A4A", width=34); d.text((270, 650), "SEM", font=fonte(150), fill="#FFFFFF", anchor="mm"); d.text((270, 800), "SINAL", font=fonte(150), fill="#FFFFFF", anchor="mm"); d.rounded_rectangle((190, 26, 350, 52), 13, fill="#120A30"); salva("sem_sinal", o)


@fig
def etiqueta():
    o = Image.new("RGBA", (720, 430), (0, 0, 0, 0)); d = ImageDraw.Draw(o); d.text((360, 104), "OBJETO", font=fonte(116), fill="#5A3BC4", anchor="mm"); d.text((360, 236), "3.000.001", font=fonte(138), fill="#F0503F", anchor="mm"); d.text((360, 358), "sem dono", font=fonte(80, 600), fill="#9A7A4A", anchor="mm"); salva("objeto", o)
    o = Image.new("RGBA", (600, 260), (0, 0, 0, 0)); d = ImageDraw.Draw(o); d.rounded_rectangle((4, 4, 596, 256), 60, fill=TINTA); d.rounded_rectangle((18, 18, 582, 242), 48, fill="#FFD23A")
    for i in range(12):
        for j in range(2):
            if (i + j) % 2 == 0:
                d.rectangle((36 + 44 * i, 190 + 20 * j, 80 + 44 * i, 210 + 20 * j), fill=TINTA)
    d.text((300, 108), "TÁXI", font=fonte(170), fill=TINTA, anchor="mm"); salva("taxi", o)


def onda_texto(o, seed=3, amp=4.0):
    a = np.asarray(o).astype(np.float32); H, W = a.shape[:2]; y, x = np.mgrid[0:H, 0:W]; x2 = np.clip(x + amp * np.sin(y / 17 + seed) + amp * 0.6 * np.sin(y / 7.3), 0, W - 1).astype(int); y2 = np.clip(y + amp * np.sin(x / 23 + seed), 0, H - 1).astype(int); return Image.fromarray(a[y2, x2].astype(np.uint8))


@fig
def carta():
    g = random.Random(4)
    for n, legivel in (("carta_borrada", False), ("carta", True)):
        W, H = 900, 640; o = Image.new("RGBA", (W, H), "#FFF3D0"); d = ImageDraw.Draw(o)
        for _ in range(26):
            x, y, r = g.uniform(0, W), g.uniform(0, H), g.uniform(30, 120); m = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(m).ellipse((x - r, y - r * 0.7, x + r, y + r * 0.7), outline=(214, 180, 120, 70), width=6, fill=(244, 222, 170, 60)); o = Image.alpha_composite(o, m)
        d = ImageDraw.Draw(o); az = "#3B4FA8"
        if legivel:
            for i, t in enumerate(("Otávio, meu amigo.", "Eu não esqueci de você.", "Todo dia, às 5, eu jogo", "o seu pão com queijo.", "Me espera.", "             Nilo")):
                d.text((70, 84 + 88 * i), t, font=fonte(68 if i else 78, 600), fill=az, anchor="lm")
        else:
            d.text((80, 170), "Para:", font=fonte(110, 600), fill=az, anchor="lm"); d.text((390, 166), "O", font=fonte(220, 700), fill=az, anchor="lm"); m = Image.new("RGBA", (W, H), (0, 0, 0, 0)); q = ImageDraw.Draw(m); q.text((548, 176), "távio", font=fonte(150, 700), fill=(59, 79, 168, 150), anchor="lm"); m = onda_texto(m, 2, 15).filter(ImageFilter.GaussianBlur(20)); o = Image.alpha_composite(o, m); m = Image.new("RGBA", (W, H), (0, 0, 0, 0)); q = ImageDraw.Draw(m)
            for i in range(3):
                q.text((80, 350 + 90 * i), ("eu não esqueci de você, todo", "dia eu jogo o seu pão com", "queijo. me espera"), font=fonte(64, 600), fill=(59, 79, 168, 190), anchor="lm") if False else q.text((80, 350 + 90 * i), ("eu não esqueci de você, todo", "dia eu jogo o seu pão com", "queijo. me espera")[i], font=fonte(64, 600), fill=(59, 79, 168, 170), anchor="lm")
            o = Image.alpha_composite(o, onda_texto(m, 5, 9).filter(ImageFilter.GaussianBlur(9)))
            for _ in range(9):                                   # pingos de tinta
                x, y, r = g.uniform(500, 860), g.uniform(110, 250), g.uniform(5, 16); m = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(m).ellipse((x - r, y - r, x + r, y + r), fill=(59, 79, 168, 110)); o = Image.alpha_composite(o, m.filter(ImageFilter.GaussianBlur(3)))
        salva(n, o)


@fig
def carteirinha():
    W, H = 1000, 630; o = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(o); d.rounded_rectangle((0, 0, W - 1, H - 1), 56, fill=TINTA); m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).rounded_rectangle((14, 14, W - 15, H - 15), 44, fill=255); G = Image.new("RGBA", (W, H)); g = ImageDraw.Draw(G)
    for y in range(H):
        u = y / H; g.line((0, y, W, y), fill=tuple(int(a + (b - a) * u) for a, b in zip((143, 236, 255), (62, 160, 240))))
    for i in range(14):
        a = i * 0.9; x, y, r = 520 + 440 * math.cos(a * 1.3), 360 + 230 * math.sin(a * 1.9), 14 + 26 * (i % 3); g.ellipse((x - r, y - r, x + r, y + r), outline=(255, 255, 255), width=5)
    g.rectangle((0, 0, W, 128), fill="#2F63C8"); g.text((W / 2, 72), "CARTEIRINHA DE PEIXE", font=fonte(78), fill="#FFFFFF", anchor="mm"); g.rounded_rectangle((52, 172, 392, 566), 26, fill="#FFFFFF"); f = os.path.join(D, "rosto_peixe.png")
    if os.path.exists(f):
        i = Image.open(f).convert("RGBA").resize((312, 366), Image.LANCZOS); G.paste(i, (66, 186), i)
    for i, (a, b) in enumerate((("NOME:", "?"), ("TIPO:", "peixe careca"), ("NADA?", "mais ou menos"))):
        g.text((432, 214 + 118 * i), a, font=fonte(44, 700), fill="#1B3F98", anchor="lm"); g.text((432, 268 + 118 * i), b, font=fonte(66, 600), fill=TINTA, anchor="lm")
    o.paste(G, (0, 0), m); c = Image.new("RGBA", (W, H), (0, 0, 0, 0)); q = ImageDraw.Draw(c); q.ellipse((728, 196, 948, 416), outline=(224, 54, 74, 235), width=12); q.text((838, 306), "APROVADO", font=fonte(38), fill=(224, 54, 74, 245), anchor="mm"); c = c.rotate(16, center=(838, 306), resample=Image.BICUBIC); salva("carteirinha", Image.alpha_composite(o, c))


@fig
def vidros():
    """vidros vistos de frente: aquário na cabeça (água em vários níveis), pote, cúpula, lente e rachadura"""
    n = 640; x, y = grade(n); r = np.hypot(x, y); aro = sm(r, 0.90, 0.945) * (1 - sm(r, 0.972, 0.99)); tinta = sm(r, 0.955, 0.970) * (1 - sm(r, 0.988, 0.998)); br = np.clip(1.25 - np.hypot((x + 0.52) / 0.16, (y - 0.52) / 0.26) , 0, 1) ** 0.8; g = np.radians(38); xr, yr = x * np.cos(g) + y * np.sin(g), -x * np.sin(g) + y * np.cos(g); br = np.clip(1.2 - np.hypot((xr + 0.0) / 0.34, (yr - 0.79) / 0.055), 0, 1) ** 0.7; b2 = np.clip(1.2 - np.hypot((xr - 0.02) / 0.20, (yr + 0.80) / 0.035), 0, 1) ** 0.8
    for k in range(13):                                          # nível da água: 12 = cheio, 0 = seco
        z = -1.05 + 2.1 * k / 12; ond = z + 0.012 * np.sin(x * 9); dentro = (r < 0.955); ag = dentro * (1 - sm(y, ond - 0.006, ond + 0.006)); lin_ = dentro * np.exp(-((y - ond) / 0.016) ** 2) * (0 < k < 12); a = 0.05 * dentro + 0.21 * ag + 0.10 * ag * sm(r, 0.55, 0.95) + 0.85 * lin_ * 0.8; cor = np.ones((n, n, 3), np.float32) * hexa("#6FD0F8"); w = np.clip(br * 0.95 + b2 * 0.7 + aro * 0.55 + lin_, 0, 1)[..., None]; cor = cor * (1 - w) + 255 * w; a = np.clip(a + 0.92 * br + 0.6 * b2 + 0.42 * aro + 0.9 * tinta, 0, 1); w = tinta[..., None]; cor = cor * (1 - w) + hexa("#1E3F88") * w; salva(f"aquario{k:02d}", rgba(cor, a * (r < 0.999)))
    a = np.clip(0.10 * (r < 0.95) + 0.85 * br + 0.5 * b2 + 0.35 * aro, 0, 1); salva("lente", rgba(np.ones((n, n, 3), np.float32) * hexa("#E8FBFF"), a * (r < 0.97)))
    H, W = 680, 460; Y, X = np.mgrid[0:H, 0:W].astype(np.float32); X, Y = (X - W / 2) / (W / 2), 1 - Y / H; larg = 0.76 + 0.17 * Y; r = np.abs(X) / larg; dn = (r < 1) & (Y > 0.03) & (Y < 0.965); ag = dn & (Y < 0.80) & (Y > 0.07); su = (X / 0.86) ** 2 + ((Y - 0.80) / 0.032) ** 2; bo = (X / 0.93) ** 2 + ((Y - 0.955) / 0.032) ** 2          # copo d'água
    ti = ((r > 0.945) & dn) | ((Y < 0.055) & (Y > 0.03) & (r < 1)) | ((bo < 1) & (bo > 0.70)); hi = (np.exp(-((X + 0.55) / 0.065) ** 2) + 0.55 * np.exp(-((X - 0.60) / 0.035) ** 2)) * sm(Y, 0.12, 0.2) * (1 - sm(Y, 0.86, 0.93)) * dn; cor = np.ones((H, W, 3), np.float32) * hexa("#DDF7FF"); cor[ag] = hexa("#7FD3FF"); cor[su < 1] = hexa("#D9F6FF"); w = np.clip(hi, 0, 1)[..., None]; cor = cor * (1 - w) + 255 * w; cor[ti] = hexa("#1E3F88")
    salva("copo", rgba(cor, np.clip(0.10 * dn + 0.30 * ag + 0.45 * (su < 1) + 0.80 * hi + 0.95 * ti, 0, 1)))
    H, W = 760, 520; Y, X = np.mgrid[0:H, 0:W].astype(np.float32); X, Y = (X - W / 2) / (W / 2), 1 - Y / H * 1.0; larg = 0.94 * (1 - 0.0 * Y); dn = (np.abs(X) < larg) & (Y > 0.02) & (Y < 0.98); bd = sm(np.abs(X), 0.84, 0.90) * dn; ti = ((np.abs(X) > 0.905) & dn) | ((Y < 0.035) & (Y > 0.02) & (np.abs(X) < larg)); hi = np.exp(-((X + 0.62) / 0.07) ** 2) * sm(Y, 0.12, 0.2) * (1 - sm(Y, 0.80, 0.9)); cor = np.ones((H, W, 3), np.float32) * hexa("#CFF6FF"); w = np.clip(hi + bd * 0.4, 0, 1)[..., None]; cor = cor * (1 - w) + 255 * w; cor[ti] = hexa("#1E3F88"); salva("pote", rgba(cor, np.clip(0.13 * dn + 0.75 * hi + 0.30 * bd + 0.9 * ti, 0, 1)))
    Y0 = 0.52; topo = np.hypot(X / larg, np.maximum(0, (Y - Y0) / 0.46)); dn = (topo < 1) & (Y > 0.02); bd = sm(topo, 0.86, 0.94) * dn; ti = (topo > 0.955) & dn; hi = np.exp(-((X + 0.60 - 0.25 * np.maximum(0, Y - Y0)) / 0.06) ** 2) * sm(Y, 0.15, 0.25) * (1 - sm(Y, 0.70, 0.8)); cor = np.ones((H, W, 3), np.float32) * hexa("#CFF6FF"); w = np.clip(hi + bd * 0.4, 0, 1)[..., None]; cor = cor * (1 - w) + 255 * w; cor[ti] = hexa("#1E3F88"); salva("cupula", rgba(cor, np.clip(0.11 * dn + 0.75 * hi + 0.30 * bd + 0.9 * ti, 0, 1)))
    g = random.Random(8)
    for q in range(1, 4):                                        # rachaduras: 1 pequena, 2 média, 3 no vidro inteiro
        o = Image.new("RGBA", (n * 2, n * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(o); c = (n * 1.28, n * 0.78)
        for i in range((5, 8, 12)[q - 1]):
            a = i * 2 * math.pi / (5, 8, 12)[q - 1] + g.uniform(-.2, .2); L = [c]; p = c; tam = (0.16, 0.42, 0.95)[q - 1] * n
            for j in range(4):
                a += g.uniform(-.45, .45); p = (p[0] + math.cos(a) * tam / 4 * g.uniform(.7, 1.3), p[1] + math.sin(a) * tam / 4 * g.uniform(.7, 1.3)); L.append(p)
            for w, cc in ((15, (30, 63, 136, 255)), (7, (255, 255, 255, 255))):
                d.line(L, fill=cc, width=w, joint="curve")
        r_ = Image.new("L", o.size, 0); ImageDraw.Draw(r_).ellipse((40, 40, 2 * n - 40, 2 * n - 40), fill=255); o.putalpha(ImageChops.multiply(o.getchannel("A"), r_)); salva(f"racha{q}", o.resize((n, n), Image.LANCZOS))


@fig
def folego():
    """a bolha dourada do fôlego, com um ventinho dentro"""
    n = 512; x, y = grade(n); r = np.hypot(x, y); aro = sm(r, 0.66, 0.90) * (1 - sm(r, 0.93, 0.965)); tinta = sm(r, 0.92, 0.94) * (1 - sm(r, 0.985, 1.0)); br = np.clip(1.25 - np.hypot((x + 0.40) / 0.22, (y - 0.46) / 0.15), 0, 1) ** 0.7; b2 = np.clip(1.2 - np.hypot((x - 0.46) / 0.10, (y + 0.46) / 0.08), 0, 1); t = np.arctan2(y, x); esp = np.exp(-((((t + r * 7.5) % (2 * np.pi)) - np.pi) / 0.55) ** 2) * sm(r, 0.06, 0.2) * (1 - sm(r, 0.55, 0.72)); cor = np.ones((n, n, 3), np.float32) * hexa("#FFD23A"); w = np.clip(0.9 * aro, 0, 1)[..., None]; cor = cor * (1 - w) + hexa("#FFA51E") * w; w = np.clip(br + b2 + 0.85 * esp, 0, 1)[..., None]; cor = cor * (1 - w) + 255 * w; w = tinta[..., None]; cor = cor * (1 - w) + hexa("#9A4A0E") * w; salva("folego", rgba(cor, np.clip(0.62 * (r < 0.95) + 0.3 * aro + 0.9 * br + 0.8 * b2 + 0.5 * esp + 0.95 * tinta, 0, 1)))
    a = 0.55 * np.exp(-((r - 0.55) / 0.10) ** 2) * (np.cos(t * 2 + r * 6) > -0.2); salva("redemoinho", rgba(np.ones((n, n, 3), np.float32) * 255, a))


@fig
def soltos():
    for n in ("comenta", "inscrever", "inscrito", "coracao", "exclama", "interroga", "gota", "riso1", "riso2", "riso3", "foto_amigo", "foto_cao"):
        f = os.path.join(F8.D, n + ".png"); shutil.copy(f if os.path.exists(f) else os.path.join(R, "assets", "figuras", n + ".png"), os.path.join(D, n + ".png"))
    o = Image.new("RGBA", (420, 420), (0, 0, 0, 0)); d = ImageDraw.Draw(o); d.polygon([(210, 20), (390, 220), (280, 220), (280, 400), (140, 400), (140, 220), (30, 220)], fill=TINTA); d.polygon([(210, 48), (352, 206), (264, 206), (264, 384), (156, 384), (156, 206), (68, 206)], fill="#FFE45C"); salva("seta", o)
    n = 512; x, y = grade(n); r = np.hypot(x, y); a = sm(1 - r, 0.0, 0.06); cor = np.ones((n, n, 3), np.float32) * hexa("#FFF2A8"); w = sm(r, 0.55, 1.0)[..., None]; cor = cor * (1 - w) + hexa("#FFB03A") * w; salva("sol", rgba(cor, a)); salva("fogos", rgba(np.ones((n, n, 3), np.float32) * 255, np.exp(-((((np.arctan2(y, x) / (2 * np.pi) * 18) % 1) - 0.5) / 0.13) ** 2) * sm(r, 0.10, 0.4) * (1 - sm(r, 0.80, 1.0))))
    salva("likes", letras("8 LIKES!", 210, "#8FD8FF", "#2F8FFF", 16, 15, solta=10)); salva("multa", letras("MULTA!", 150, "#FF9A8A", "#E0364A", 13, 12, ang=-7)); salva("interrogas", letras("? ? ?", 170, "#FFE45C", "#FF9A2E", 14, 12, solta=14)); salva("pode", letras("PODE!", 170, "#8FF3B0", "#2FB573", 14, 13, ang=6)); salva("dezoito", letras("18.000", 260, "#FFE45C", "#FF9A2E", 18, 16)); salva("fim_", letras("FIM", 260, "#FFFFFF", "#D8F6FF", 18, 16))


@fig
def extras():
    """números de contar, frio, placas da piscininha, risquinhos de vento e letra O"""
    for i, (c, c2) in enumerate((("#FFE45C", "#FF9A2E"), ("#8FF3B0", "#2FB573"), ("#FF9AD0", "#E0468A"))):
        salva(f"n{i + 1}", letras(str(i + 1), 260, c, c2, 17, 15, ang=(-6, 4, -4)[i]))
    salva("brrr", letras("BRRR!", 190, "#E8FBFF", "#7FC8FF", 15, 14, ang=-4, solta=12)); salva("nao1", letras("NÃO!", 190, "#FF8A7A", "#E0364A", 15, 14, ang=5)); salva("nao2", letras("NÃO.", 190, "#FF8A7A", "#E0364A", 15, 14, ang=-6)); salva("mm", letras("NHAC!", 170, "#8FF3B0", "#2FB573", 14, 13, ang=6)); salva("pong", letras("POIN!", 190, "#FFE45C", "#FF8A2E", 15, 14, ang=6)); salva("crec2", letras("CRRRAC!", 190, "#FFFFFF", "#9FE0FF", 15, 14, ang=-5, solta=10)); salva("bam", letras("BAM!", 200, "#FFE45C", "#FF8A2E", 15, 14, ang=6)); salva("letraO", letras("O", 330, "#FFE45C", "#FF9A2E", 17, 16))
    for n, l1, l2, c in (("raso", "RASO", "10 cm", "#2F8FE8"), ("fundao", "FUNDO", "15 cm", "#E0364A")):
        o = Image.new("RGBA", (620, 400), (0, 0, 0, 0)); d = ImageDraw.Draw(o); d.rounded_rectangle((0, 0, 619, 399), 60, fill=TINTA); d.rounded_rectangle((16, 16, 603, 383), 46, fill="#FFFDF6"); d.rounded_rectangle((16, 16, 603, 196), 46, fill=c); d.rectangle((16, 120, 603, 196), fill=c); d.text((310, 106), l1, font=fonte(140), fill="#FFFFFF", anchor="mm"); d.text((310, 290), l2, font=fonte(120), fill=TINTA, anchor="mm"); salva(n, o)

    o = Image.new("RGBA", (980, 600), (0, 0, 0, 0)); d = ImageDraw.Draw(o); d.rounded_rectangle((0, 0, 979, 599), 60, fill=TINTA); d.rounded_rectangle((18, 18, 961, 581), 46, fill="#E0483F"); d.rounded_rectangle((56, 56, 923, 543), 30, fill="#FFF6E2")
    for tx, y in (("PROIBIDO", 200), ("CAIR", 404)):
        d.text((490, y), tx, font=fonte(188), fill="#D9333A", anchor="mm")
    salva("placa_cair", o)
    o = Image.new("RGBA", (1320, 660), (0, 0, 0, 0)); d = ImageDraw.Draw(o); d.rounded_rectangle((0, 0, 1319, 659), 74, fill="#2F8A4C"); d.rounded_rectangle((8, 4, 1311, 640), 70, fill="#46B368"); d.rounded_rectangle((62, 58, 1257, 598), 48, fill="#D9C9A6"); d.rounded_rectangle((66, 66, 1253, 598), 46, fill="#FFF3DC")          # a placa nova (capítulo do fim, no pôr do sol)
    for tx, y in (("PODE", 226), ("PULAR!", 436)):
        d.text((666, y + 8), tx, font=fonte(196), fill="#2A6E40", anchor="mm"); d.text((660, y), tx, font=fonte(196), fill="#3E9C5C", anchor="mm")
    salva("placa_pode", o)
    o = Image.new("RGBA", (760, 560), (0, 0, 0, 0)); d = ImageDraw.Draw(o); d.line([(380, 0), (356, 60), (380, 118)], fill=TINTA, width=30); d.line([(380, 4), (358, 60), (380, 112)], fill="#E0483F", width=14)     # etiqueta de papel com barbante
    d.rounded_rectangle((0, 84, 759, 559), 74, fill=TINTA); d.rounded_rectangle((20, 104, 739, 539), 56, fill="#FFF4D8"); d.ellipse((346, 116, 414, 184), fill=TINTA); d.ellipse((360, 130, 400, 170), fill="#E0483F")
    d.text((380, 236), "OBJETO", font=fonte(112), fill="#5A3BC4", anchor="mm"); d.text((380, 362), "3.000.001", font=fonte(132), fill="#E8402F", anchor="mm"); d.text((380, 472), "SEM DONO", font=fonte(76, 600), fill="#8A6A3A", anchor="mm"); salva("etiqueta", o)
    o = Image.new("RGBA", (980, 600), (0, 0, 0, 0)); d = ImageDraw.Draw(o); d.rounded_rectangle((0, 0, 979, 599), 60, fill=TINTA); d.rounded_rectangle((18, 18, 961, 581), 46, fill="#2FB573"); d.rounded_rectangle((56, 56, 923, 543), 30, fill="#FFF6E2")     # placa que o polvo deixa no balcão
    d.text((490, 210), "JÁ VOLTO", font=fonte(170), fill="#2A9A60", anchor="mm"); d.text((490, 398), "fui ver um amigo", font=fonte(92, 600), fill="#5A3BC4", anchor="mm"); salva("placa_volto", o)
    g = np.random.default_rng(5); o = Image.new("RGBA", (900, 640), (0, 0, 0, 0)); d = ImageDraw.Draw(o); d.rounded_rectangle((4, 4, 895, 635), 26, fill="#FFF1C9", outline="#D9B878", width=6)      # a carta vista de costas
    for _ in range(9):
        x, y, r = g.uniform(60, 840), g.uniform(60, 580), g.uniform(30, 90); d.ellipse((x - r, y - r * .7, x + r, y + r * .7), outline="#F3DDA6", width=5)
    d.line([(10, 214), (890, 226)], fill="#E6CB92", width=6); d.line([(10, 428), (890, 418)], fill="#E6CB92", width=6); salva("carta_verso", o)

@fig
def prontas():
    """imagens tiradas do próprio 3D (porta do navio, olho na fechadura, cara de peixe): cópias prontas em assets/figuras"""
    for n in ("olho_porta0", "olho_porta1", "olho_porta2", "olho_porta3", "porta", "rosto_peixe"):
        if not os.path.exists(os.path.join(D, n + ".png")):
            shutil.copy(os.path.join(R, "assets", "figuras", n + ".png"), os.path.join(D, n + ".png"))


if __name__ == "__main__":
    for n in sys.argv[1:] or list(FEITAS):
        FEITAS[n](); print(n)
