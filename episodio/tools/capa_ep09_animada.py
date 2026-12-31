"""Capa animada do EP09: pinta o fundo do mar como desenho animado, põe os bonecos na cena, a bolha dourada (o fôlego) e as letras com luz em volta.

  python blender/capa_ep09_animada.py PASTA 2560 2          (as figuras, com o contorno preto)
  python tools/capa_ep09_animada.py PASTA SAIDA             (esta parte: SAIDA.png e SAIDA.jpg em 1920 x 1080, com menos de 2 MB)

Mesmo estilo aprovado na capa do EP08 (tools/capa_ep08_animada.py, de onde vêm o pincel, as letras e o jeito de colar os bonecos).
"""
import json, math, os, sys
import cv2, numpy as np, skia
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from capa_ep08_animada import A, Tela, bola_, caminho, cola, espanto, duvida, letras, limpa, mole, passo, rgb, sr, tinta, uni
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); CAM = ((0.35, -9.3, 2.35), (0.10, -3.0, 2.95), 66)       # a mesma câmera de blender/capa_ep09_animada.py
SOL = (150.0, -120.0)                                             # de onde vêm os raios (medidas de 1280 x 720)


def agua(W, H):
    """azul forte, claro perto do sol, raios de luz descendo e a superfície brilhando em cima"""
    X, Y = np.meshgrid((np.arange(W) + 0.5) * 1280 / W, (np.arange(H) + 0.5) * 1280 / W); X, Y = X.astype(np.float32), Y.astype(np.float32); y = np.clip(Y / 430, 0, 1)[..., None]; im = rgb("#0E63DF") + (rgb("#19B7F2") - rgb("#0E63DF")) * y
    d = np.hypot((X - SOL[0]) / 1.35, Y - SOL[1]); im = im + (rgb("#46DDF8") - im) * (0.85 * passo(-d, -760, -230))[..., None]; im = im + (rgb("#D9FCFF") - im) * (0.92 * passo(-d, -400, -120))[..., None]; im = im + (rgb("#0A3CB4") - im) * (0.62 * passo(X, 700, 1300) * passo(-Y, -330, -40))[..., None]
    T = Tela(W, H)
    for a, l, f in ((22, 2.6, 0.5), (31, 4.2, 0.8), (40, 2.2, 0.6), (48, 5.4, 1.0), (59, 3.0, 0.7), (69, 5.8, 1.0), (81, 3.2, 0.8), (93, 5.0, 0.8), (106, 3.0, 0.6)):
        p = [SOL] + [(SOL[0] + 1500 * math.cos(math.radians(a + e)), SOL[1] + 1500 * math.sin(math.radians(a + e))) for e in (-l / 2, l / 2)]; T.c.drawPath(caminho(p), tinta("#E6FFFF", 0.42 * f, 0, 2.4))
    r = T.pega(); a = r[..., 3] * passo(-d, -1050, -200); im = im + (rgb("#E6FFFF") - im) * a[..., None]
    v = np.load(os.path.join(RAIZ, "build", "ep9", "agua.npy")).astype(np.float32) / 255; h = np.clip(150 - Y, 0, None); q = 620 / np.maximum(262 - Y, 30); u = lambda e, m: cv2.remap(np.tile(v[..., 3], (2, 2)), np.mod((X - 640) * q * 0.0052 * e * 100 + m, 512).astype(np.float32), np.mod(q * 64 * e + m, 512).astype(np.float32), cv2.INTER_LINEAR); s = np.maximum(u(1.0, 30) * 0.9, u(1.7, 210) * 0.7) * passo(h, 40, 150); im = im + (rgb("#F4FFFF") - im) * (0.34 * mole(s.astype(np.float32), 0.9 * W / 1280))[..., None]
    return np.clip(im, 0, 1).astype(np.float32)


def recife(q, W, H, ag):
    """pinta as pedras, os corais e a areia: cor pura mais forte, duas sombras de cor, a rede de luz da água e riscos pretos"""
    k = W / 1280; o = A(*CAM[0]); f = uni(A(*CAM[1]) - o); r = uni(np.cross(f, (0, 0, 1))); u = np.cross(r, f); foc = W / 2 / math.tan(math.radians(CAM[2] / 2)); X, Y = np.meshgrid(np.arange(W) + 0.5 - W / 2, np.arange(H) + 0.5 - H / 2); d = f[None, None] + r * (X / foc)[..., None] - u * (Y / foc)[..., None]; d /= np.linalg.norm(d, axis=-1, keepdims=True)
    lon, sol, n, cor = q["longe"], q["solido"], q["relevo"], q["cor"].copy(); n = n / np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-6); P = (o + d * lon[..., None]).astype(np.float32); x, y, z = P[..., 0], P[..., 1], P[..., 2]; perto = 1 - passo(lon, 6, 26)
    g = np.random.default_rng(8); tex = mole(g.random((1024, 1024), np.float32), 2.0); tex = np.tile(tex, (2, 2)); tex = (tex - tex.mean()) / tex.std(); am = lambda a, b, e: cv2.remap(tex, (np.mod(a * e, 1000) + 4).astype(np.float32), (np.mod(b * e, 1000) + 4).astype(np.float32), cv2.INTER_LINEAR)
    v = np.load(os.path.join(RAIZ, "build", "ep9", "agua.npy")).astype(np.float32)[..., 3] / 255; v = np.tile(v, (2, 2)); rede = lambda e, m: cv2.remap(v, np.mod((x + 0.13 * z) * e * 512 + m, 512).astype(np.float32), np.mod((y + 0.36 * z) * e * 512 + m, 512).astype(np.float32), cv2.INTER_LINEAR)
    areia = (n[..., 2] > 0.85) & (cor[..., 0] > cor[..., 2] * 1.15) & (cor.min(2) > 0.30) & (z < 0.6)
    L = q["luz"].mean(2); L = np.where(sol > 0.5, L, 0.8).astype(np.float32); L = mole(cv2.bilateralFilter(L, 0, 0.16, 3.2 * k), 1.1 * k); cl, me = passo(L, 0.40, 0.45), passo(L, 0.17, 0.21)
    s = np.zeros((H, W), np.float32); a = am(x + z * 0.4, y + z, 9.0); b = am(x + z * 0.3, y + z * 0.8, 42); s += ~areia * (0.10 * passo(a, 0.75, 0.9) - 0.12 * passo(-a, 0.8, 0.95)) * perto; s += areia * (0.09 * passo(a, 0.6, 0.75) - 0.10 * passo(-a, 0.8, 0.95) + perto * (0.12 * passo(b, 1.8, 2.0) - 0.20 * passo(-b, 1.8, 2.0)))
    lu = np.maximum(rede(0.16, 40), rede(0.23, 300) * 0.55) * passo(n[..., 2], 0.05, 0.55) * cl * (0.35 + 0.65 * perto); s += lu * np.where(areia, 0.62, 0.40)
    m = cor.mean(2, keepdims=True); cor = np.clip(m + (cor - m) * 1.45, 0, 1.2); so = cor ** 1.22 * A(0.52, 0.58, 0.92); de = cor ** 1.45 * A(0.28, 0.34, 0.74); c = de + (so - de) * me[..., None]; c = c + (cor * 1.06 - c) * cl[..., None]; c = c * (1 + np.where(s[..., None] < 0, s[..., None], 0)) + np.maximum(s, 0)[..., None] * (1.05 - np.minimum(c, 1.05)) * 0.9; c = sr(np.clip(c, 0, 1))
    neb = 0.60 * (1 - np.exp(-np.maximum(lon - 11.0, 0) / 20)); fu = rgb("#1C9BEE"); c = c + (fu - c) * neb[..., None]          # o que está longe fica azulado

    def dif(v_):
        return np.maximum(np.abs(np.roll(v_, -1, 0) - np.roll(v_, 1, 0)), np.abs(np.roll(v_, -1, 1) - np.roll(v_, 1, 1)))
    dl = np.zeros((H, W), np.float32)
    for e in (0, 1):
        D_ = np.roll(P, -1, e) - np.roll(P, 1, e); dl = np.maximum(dl, np.minimum(np.abs((D_ * np.roll(n, -1, e)).sum(-1)), np.abs((D_ * np.roll(n, 1, e)).sum(-1))) / np.maximum(lon, 0.3))
    ri = np.maximum.reduce([passo(dl, 0.006, 0.014), 0.80 * passo(dif(n).max(2), 0.55, 0.95), 0.45 * passo(dif(sr(np.clip(q["cor"], 0, 1))).max(2), 0.12, 0.26)]); ri = np.maximum(ri * (sol > 0.5), passo(dif(sol), 0.15, 0.5)); dens = mole(ri.astype(np.float32), 3.5 * k); ri = ri * (1 - 0.70 * passo(dens, 0.30, 0.52)); ri[:2] = ri[-2:] = 0; ri[:, :2] = ri[:, -2:] = 0
    fino = max(1, int(round(1.1 * k)) | 1); grosso = max(1, int(round(2.3 * k)) | 1); ri = ri.astype(np.float32); w = passo(lon, 7.5, 15); ri = cv2.dilate(ri, bola_(grosso)) * (1 - w) + cv2.dilate(ri, bola_(fino)) * w; ri = np.clip(mole(ri, 0.42 * k) * 1.25, 0, 1); pr = rgb("#0B0712") + (rgb("#0D4DA8") - rgb("#0B0712")) * (0.90 * passo(lon, 9, 24))[..., None]; c = c + (pr - c) * (ri * (1 - 0.35 * passo(lon, 12, 28)))[..., None]
    be = passo(dif(sol), 0.15, 0.5).astype(np.float32); be[:3] = be[-3:] = 0; be[:, :3] = be[:, -3:] = 0; al = mole(np.maximum(sol, cv2.dilate(be, bola_(fino)) * 0.9).astype(np.float32), 0.45 * k); return np.clip(c, 0, 1).astype(np.float32), al, dict(P=P, areia=areia)


def bolha(c, x, y, r, a=1.0):
    """bolha de ar de desenho: contorno azul, miolo quase transparente e dois brilhos"""
    q = skia.Path(); q.addCircle(x, y, r); c.drawPath(q, tinta("#0B2C7A", 0.95 * a, max(1.6, r * 0.20))); c.drawPath(q, tinta("#BDF4FF", 0.34 * a)); c.drawPath(q, tinta("#EFFFFF", 0.95 * a, max(0.8, r * 0.10))); p = skia.Path(); p.addArc(skia.Rect.MakeLTRB(x - r * 0.68, y - r * 0.68, x + r * 0.68, y + r * 0.68), 185, 75); c.drawPath(p, tinta("#FFFFFF", a, max(0.9, r * 0.17))); c.drawCircle(x + r * 0.38, y + r * 0.40, r * 0.13, tinta("#FFFFFF", 0.9 * a))


def folego(T, x, y, r):
    """o fôlego perdido: bolha dourada com um redemoinho de ar dentro e luz em volta"""
    c = T.c
    for q, a, m in ((2.5, 0.55, 34), (1.8, 0.65, 18), (1.35, 0.75, 8)):
        c.drawCircle(x, y, r * q, tinta("#FFD84A", a, 0, m))
    for i in range(12):                                           # raiozinhos
        a = math.radians(30 * i + 8); f = A(math.cos(a), math.sin(a)); n = A(-f[1], f[0]); l = r * (1.92 if i % 2 else 1.62); c.drawPath(caminho([A(x, y) + f * r * 1.28 - n * r * 0.055, A(x, y) + f * l, A(x, y) + f * r * 1.28 + n * r * 0.055]), tinta("#FFF6B8", 0.95))
    p = skia.Path(); p.addCircle(x, y, r); c.drawPath(p, tinta("#FFFDF2", 1, r * 0.30)); c.drawPath(p, tinta("#0B0712", 1, r * 0.20)); g = skia.GradientShader.MakeRadial(center=(x - r * 0.30, y - r * 0.36), radius=r * 1.5, colors=[skia.ColorSetRGB(255, 250, 196), skia.ColorSetRGB(255, 214, 58), skia.ColorSetRGB(255, 160, 20), skia.ColorSetRGB(214, 98, 6)], positions=[0.0, 0.36, 0.72, 1.0]); m = skia.Paint(AntiAlias=True, Shader=g); c.drawPath(p, m)
    c.save(); c.clipPath(p, True); q = skia.Path(); n = 70
    for i in range(n):                                            # redemoinho
        u = i / (n - 1); a = math.radians(-30 + 520 * u); e = r * (0.70 - 0.60 * u); w = (x + r * 0.04 + e * math.cos(a), y + r * 0.08 + e * 0.92 * math.sin(a)); q.moveTo(*w) if i == 0 else q.lineTo(*w)
    c.drawPath(q, tinta("#B85A00", 0.55, r * 0.17)); c.save(); c.translate(-r * 0.03, -r * 0.04); c.drawPath(q, tinta("#FFFFFF", 0.95, r * 0.105)); c.restore(); c.restore()
    b = skia.Path(); b.addArc(skia.Rect.MakeLTRB(x - r * 0.80, y - r * 0.80, x + r * 0.80, y + r * 0.80), 195, 62); c.drawPath(b, tinta("#FFFFFF", 1, r * 0.13)); c.drawCircle(x + r * 0.50, y + r * 0.56, r * 0.09, tinta("#FFFFFF", 0.95))


def tira_mancha(fig, k, x, y, r):
    """apaga uma mancha preta solta perto de (x, y): a cor em volta fecha o buraco"""
    H, W = fig.shape[:2]; Y, X = np.ogrid[:H, :W]; m = ((np.hypot(X / k - x, Y / k - y) < r) & (fig[..., :3].max(2) < 0.42)).astype(np.uint8); m = cv2.dilate(m, bola_(int(round(4 * k)) | 1)); b = (np.clip(fig[..., :3], 0, 1) * 255 + 0.5).astype(np.uint8); b = cv2.inpaint(b, m, 5 * k, cv2.INPAINT_TELEA).astype(np.float32) / 255; w = mole(m.astype(np.float32), 1.2 * k)[..., None]; b = np.where(w > 0, mole(b, 2.0 * k), b); return np.dstack([fig[..., :3] * (1 - w) + b * w, fig[..., 3]]).astype(np.float32)


def brilhinho(c, x, y, r, cor="#FFF6B8"):
    p = []
    for i in range(8):
        a = math.radians(45 * i); e = r if i % 2 == 0 else r * 0.24; p.append((x + e * math.cos(a), y + e * math.sin(a)))
    c.drawPath(caminho(p), tinta("#0B0712", 1, r * 0.30)); c.drawPath(caminho(p), tinta(cor)); c.drawCircle(x, y, r * 0.22, tinta("#FFFFFF"))


def monta(pasta, com_letras=True):
    q = dict(np.load(os.path.join(pasta, "fundo.npz"))); H, W = q["solido"].shape; k = W / 1280; pt = json.load(open(os.path.join(pasta, "pontos.json"))); F = {n: np.load(os.path.join(pasta, n + ".npz"))["im"] for n in ("peixes", "polvo", "beto", "ele")}
    im = agua(W, H); c, a, _ = recife(q, W, H, im); im = im * (1 - a[..., None]) + c * a[..., None]
    X, Y = np.meshgrid((np.arange(W) + 0.5) / k, (np.arange(H) + 0.5) / k)                                   # luz do sol passando na frente das pedras, e o canto de baixo mais fechado
    T = Tela(W, H)
    for a0, l, f in ((40, 5.0, 0.7), (55, 3.4, 0.6), (74, 6.0, 0.8), (90, 4.0, 0.5)):
        T.c.drawPath(caminho([SOL] + [(SOL[0] + 1500 * math.cos(math.radians(a0 + e)), SOL[1] + 1500 * math.sin(math.radians(a0 + e))) for e in (-l / 2, l / 2)]), tinta("#E6FFFF", 0.22 * f, 0, 5))
    r = T.pega(); r = r[..., 3] * passo(-np.hypot(X - SOL[0], Y - SOL[1]), -820, -240); im = im + (rgb("#E6FFFF") - im) * r[..., None]
    T = Tela(W, H); g = np.random.default_rng(4)
    for x, y, r in ((30, 470, 9), (52, 430, 6), (120, 404, 7), (590, 200, 6), (604, 172, 9), (720, 470, 8), (738, 436, 5), (722, 404, 10), (1246, 330, 9), (1262, 296, 6), (180, 640, 7), (196, 612, 11), (1232, 180, 8)):
        bolha(T.c, x, y, r)
    im = cola(im, T.pega(), k)
    im = cola(im, limpa(F["peixes"], k), k, 1.2, 0.2); im = cola(im, limpa(tira_mancha(F["polvo"], k, 1093, 621, 21), k), k, 2.0, 0.40); im = cola(im, limpa(F["beto"], k), k, 1.7, 0.40)
    x, y = pt["ponta"][:2]; T = Tela(W, H); folego(T, x + 2, y - 52, 56); im = cola(im, T.pega(), k)
    im = cola(im, limpa(F["ele"], k), k, 2.2, 0.55); T = Tela(W, H); enfeites(T, pt); im = cola(im, T.pega(), k)
    if com_letras:
        T = Tela(W, H); textos(T); im = cola(im, T.pega(), k)
    return np.clip(im, 0, 1).astype(np.float32)


def enfeites(T, pt):
    x, y = pt["ponta"][:2]; brilhinho(T.c, x - 82, y - 116, 13); brilhinho(T.c, x + 88, y - 98, 16); brilhinho(T.c, x + 74, y + 6, 10)
    duvida(T.c, 428, 232, 64, 10); duvida(T.c, 474, 268, 42, 22)


FRASE = "TÔ RESPIRANDO?!"                                     # só um exemplo: a frase da capa quem decide é o dono do canal ("CADÊ MEU AR?" foi recusada)


def textos(T, frase=None):
    letras(T, frase or FRASE, 640, 98, 890, -2.0, "#F0212B", "#7E0A12", "#FF3B30")


def grava(im, s, larg=1920):
    im = cv2.resize(im, (larg, larg * 9 // 16), interpolation=cv2.INTER_AREA) if im.shape[1] != larg else im; im = np.clip(im + (im - mole(im, 0.8)) * 0.35, 0, 1); b = (im[..., ::-1] * 255 + 0.5).astype(np.uint8); cv2.imwrite(s + ".png", b)
    for q in (95, 93, 90, 87, 84):                               # o YouTube aceita capa de até 2 MB
        cv2.imwrite(s + ".jpg", b, [1, q, 2, 1])
        if os.path.getsize(s + ".jpg") < 1_900_000:
            break
    print(s, b.shape, q, os.path.getsize(s + ".jpg"))


if __name__ == "__main__":                                      # PASTA SAIDA [frase] [outra frase] ...   (com mais de uma frase, sai uma capa por frase: SAIDA_1, SAIDA_2...)
    im = monta(sys.argv[1], False); s = sys.argv[2]; Q = sys.argv[3:] or [FRASE]; H, W = im.shape[:2]
    for i, q in enumerate(Q):
        T = Tela(W, H); textos(T, q); grava(np.clip(cola(im.copy(), T.pega(), W / 1280), 0, 1).astype(np.float32), s if len(Q) == 1 else f"{s}_{i + 1}")
