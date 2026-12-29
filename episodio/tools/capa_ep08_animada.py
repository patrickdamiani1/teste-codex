"""Capa animada do EP08: pinta a rua como desenho animado, põe os bonecos na cena e escreve as letras com luz em volta.

  python blender/capa_ep08_animada.py PASTA 2560 2          (as figuras, com o contorno preto)
  python tools/capa_ep08_animada.py PASTA SAIDA             (esta parte: SAIDA.png e SAIDA.jpg em 1920 x 1080, com menos de 2 MB)

Precisa de numpy, cv2 e skia. Estilo aprovado para as capas: contorno preto grosso, cor forte, sombra marcada, brilho, céu com raios de sol e letra branca inclinada com borda colorida.
"""
import json, math, os, sys
import cv2, numpy as np, skia
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); FONTE = os.path.join(RAIZ, "assets", "fonts", "OpenSans_800ExtraBold_Italic.ttf")
CAM = ((6.6, -2.7, 0.75), (-4.0, 0.95, 1.90), 72)              # a mesma câmera de blender/capa_ep08_animada.py
A = lambda *x: np.array(x, float); uni = lambda v: v / np.linalg.norm(v)
passo = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)).astype(np.float32)
sr = lambda x: np.where(x <= 0.0031308, x * 12.92, 1.055 * np.maximum(x, 1e-9) ** (1 / 2.4) - 0.055).astype(np.float32)
rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255
mole = lambda x, s: cv2.GaussianBlur(x, (0, 0), s) if s > 0.2 else x
bola_ = lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (n, n))
G = np.random.default_rng(8)


# ---------------------------------------------------------------- pincel (skia)
class Tela:
    """folha transparente em medidas de 1280 x 720, na resolução que for"""
    def __init__(s, W, H):
        s.W, s.H = W, H; s.s = skia.Surface(W, H); s.c = s.s.getCanvas(); s.c.clear(0); s.c.scale(W / 1280, W / 1280)

    def pega(s):
        a = s.s.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kUnpremul_AlphaType).astype(np.float32) / 255; return a


def tinta(cor, a=1.0, larg=0, mancha=0):
    r, g, b = (int(cor[i:i + 2], 16) for i in (1, 3, 5)); p = skia.Paint(AntiAlias=True, Color=skia.Color(r, g, b, int(round(a * 255))))
    if larg:
        p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(larg); p.setStrokeJoin(skia.Paint.kRound_Join); p.setStrokeCap(skia.Paint.kRound_Cap)
    if mancha:
        p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, mancha))
    return p


def caminho(pts, fecha=True, liso=False):
    p = skia.Path(); pts = [tuple(map(float, q)) for q in pts]
    if not liso:
        p.moveTo(*pts[0]); [p.lineTo(*q) for q in pts[1:]]
        if fecha:
            p.close()
        return p
    n = len(pts); m = lambda a, b: ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
    if fecha:
        p.moveTo(*m(pts[-1], pts[0])); [p.quadTo(*pts[i], *m(pts[i], pts[(i + 1) % n])) for i in range(n)]; p.close()
    else:
        p.moveTo(*pts[0]); [p.quadTo(*pts[i], *m(pts[i], pts[i + 1])) for i in range(1, n - 2)]; p.quadTo(*pts[-2], *pts[-1])
    return p


def junta(bolas):
    b = skia.OpBuilder()
    for x, y, rx, ry in bolas:
        q = skia.Path(); q.addOval(skia.Rect.MakeLTRB(x - rx, y - ry, x + rx, y + ry)); b.add(q, skia.kUnion_PathOp)
    return b.resolve()


def nuvem(c, x, y, w, g, risco="#2A62C4", topo="#FFFFFF", meio="#D9ECFF", baixo="#9CC8F5", grosso=1.6):
    """nuvem de desenho: um monte de bolas juntas, com sombra embaixo e curvinhas por dentro"""
    n = int(5 + w / 26); u = np.linspace(-1, 1, n); h = w * 0.26; B = []
    for i, v in enumerate(u):
        r = h * (0.36 + 0.62 * (1 - v * v) ** 0.8) * g.uniform(0.82, 1.16); B.append((x + v * w * 0.42, y - r * 0.62, r, r * 0.95))
        if abs(v) < 0.62:
            r2 = r * g.uniform(0.55, 0.8); B.append((x + v * w * 0.34 + g.uniform(-6, 6), y - r * 1.28, r2, r2))
    p = junta(B); fundo = skia.Path(); fundo.addRect(skia.Rect.MakeLTRB(x - w, y - h * 4, x + w, y + h * 0.10)); p = skia.Op(p, fundo, skia.kIntersect_PathOp)
    c.drawPath(p, tinta(risco, 0.95, grosso * 2)); c.save(); c.clipPath(p, True); c.drawPaint(tinta(baixo))
    for dx, dy, cor in ((-0.02, -0.10, meio), (-0.05, -0.20, topo)):
        c.save(); c.translate(dx * w * 0.6, dy * h * 1.5); c.drawPath(p, tinta(cor)); c.restore()
    for bx, by, r, _ in B[::2]:                                    # curvinhas
        a0 = g.uniform(195, 235); q = skia.Path(); q.addArc(skia.Rect.MakeLTRB(bx - r * 0.8, by - r * 0.62, bx + r * 0.8, by + r * 0.98), a0, g.uniform(55, 90)); c.drawPath(q, tinta(risco, 0.30, grosso * 0.75))
    c.restore()


def ceu(W, H):
    """azul forte em cima, claro no horizonte, raios de sol saindo do canto e muitas nuvens"""
    y = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]; c0, c1, c2 = rgb("#0A47C9"), rgb("#1F86F2"), rgb("#8FDCFF"); f = np.where(y < 0.34, c0 + (c1 - c0) * (y / 0.34), c1 + (c2 - c1) * np.clip((y - 0.34) / 0.36, 0, 1)); im = np.repeat(f, W, 1).astype(np.float32); T = Tela(W, H); c = T.c; o = (-40.0, -70.0)
    for a, l in ((6, 3.2), (13, 2.0), (19, 4.6), (28, 2.4), (35, 5.2), (45, 2.6), (53, 4.4), (64, 2.8), (73, 5.0)):
        p = [o] + [(o[0] + 1500 * math.cos(math.radians(a + d)), o[1] + 1500 * math.sin(math.radians(a + d))) for d in (-l / 2, l / 2)]; c.drawPath(caminho(p), tinta("#FFF2A8", 0.34, 0, 2.2))
    r = T.pega(); X, Y = np.meshgrid(np.arange(W) * 1280 / W, np.arange(H) * 1280 / W); d = np.hypot(X - o[0], Y - o[1]).astype(np.float32); a = r[..., 3] * passo(-d, -1050, -150); im += (rgb("#FFF2A8") - im) * a[..., None]; b = 0.85 * passo(-d, -430, -40); im += (rgb("#FFF6C4") - im) * b[..., None]
    T = Tela(W, H); g = np.random.default_rng(5)
    for x, y, w in ((66, 330, 130), (190, 352, 92), (300, 318, 150), (560, 330, 120), (640, 296, 96), (-10, 252, 170), (120, 214, 118), (285, 236, 150), (610, 212, 170), (500, 262, 90), (735, 252, 110), (40, 150, 120), (520, 150, 110), (760, 150, 150), (900, 96, 120), (1180, 60, 150)):
        nuvem(T.c, x, y, w, g, grosso=0.7 + w / 200)
    n = T.pega(); return im + (n[..., :3] - im) * n[..., 3:]


# ---------------------------------------------------------------- a rua
def rua(q, W, H, ceu_):
    """pinta o cenário: cor pura mais forte, duas sombras de cor, textura de desenho e riscos pretos"""
    k = W / 1280; o = A(*CAM[0]); f = uni(A(*CAM[1]) - o); r = uni(np.cross(f, (0, 0, 1))); u = np.cross(r, f); foc = W / 2 / math.tan(math.radians(CAM[2] / 2)); X, Y = np.meshgrid(np.arange(W) + 0.5 - W / 2, np.arange(H) + 0.5 - H / 2); d = f[None, None] + r * (X / foc)[..., None] - u * (Y / foc)[..., None]; d /= np.linalg.norm(d, axis=-1, keepdims=True)
    lon, sol, n, cor = q["longe"], q["solido"], q["relevo"], q["cor"].copy(); n = n / np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-6); P = (o + d * lon[..., None]).astype(np.float32); x, y, z = P[..., 0], P[..., 1], P[..., 2]
    tex = mole(G.random((1024, 1024), np.float32), 2.0); tex = np.tile(tex, (2, 2)); tex = (tex - tex.mean()) / tex.std(); am = lambda a, b, e: cv2.remap(tex, (np.mod(a * e, 1000) + 4).astype(np.float32), (np.mod(b * e, 1000) + 4).astype(np.float32), cv2.INTER_LINEAR)
    longe = lon > 26; nuv = longe & (cor.min(2) > 0.75) & (z > 5); chao = (n[..., 2] > 0.9) & (z < 0.35) & ~longe; asf = chao & (cor[..., 2] < 0.32) & (cor[..., 1] < 0.26) & (np.abs(cor[..., 0] - cor[..., 1]) < 0.08); calc = chao & (cor.min(2) > 0.32); verde = (cor[..., 1] > cor[..., 0] * 1.25) & (cor[..., 1] > cor[..., 2] * 1.35) & (sol > 0.5); perto = 1 - passo(lon, 5, 22)
    # luz: clara, sombra e sombra funda, com a beirada mexida nas folhas
    L = q["luz"].mean(2); L = np.where(sol > 0.5, L, 0.8).astype(np.float32); L = mole(cv2.bilateralFilter(L, 0, 0.16, 3.2 * k), 1.1 * k); L = L + np.where(verde & ~chao, am(x + y * 0.7, z, 34) * 0.045, 0); cl, me = passo(L, 0.405, 0.445), passo(L, 0.17, 0.205); nl = (n @ uni(A(-0.35, -0.70, 0.62))).astype(np.float32) + np.where(verde, am(x, z + y, 5) * 0.07, 0); cl, me = np.where(longe, passo(nl, 0.18, 0.24), cl), np.where(longe, 1, me)
    # textura de desenho
    s = np.zeros((H, W), np.float32); a = am(x, y, 7.5); b = am(x, y, 30); s += asf * (0.10 * passo(a, 0.7, 0.85) - 0.10 * passo(-a, 0.75, 0.9) + perto * (0.22 * passo(b, 1.9, 2.1) - 0.20 * passo(-b, 1.9, 2.1))); racha = passo(-np.abs(am(x + 0.03 * a, y, 9)), -0.030, -0.012) * passo(am(x + 7, y + 3, 2.6), 0.55, 0.75) * perto; s -= asf * racha * 0.75; s += calc * (0.07 * passo(a, 0.8, 0.95) - 0.08 * passo(-a, 0.9, 1.05)); s += (chao & verde) * (0.16 * passo(am(x * 1.0, y * 0.35, 60), 0.6, 0.8) - 0.18 * passo(-am(x * 1.0, y * 0.35, 60), 0.6, 0.8)) * (0.3 + 0.7 * perto)
    par = (n[..., 1] < -0.93) & (np.abs(y - np.median(y[(n[..., 1] < -0.97) & (z > 1.2) & (z < 3.5) & (lon < 14)])) < 0.12) & (z > 0.55) & ~longe & ~(cor.min(2) > 0.62); m = np.mod(z, 0.34) / 0.34; e = np.clip(0.016 * lon / 5, 0.014, 0.05) / 0.34; s += par * (-0.34 * passo(-m, -e * 1.3, -e * 0.7) + 0.13 * passo(m, 1 - e * 2.4, 1 - e * 1.6)) * (1 - passo(lon, 12, 24)); s += par * 0.05 * passo(am(x, z * 3, 5), 0.6, 0.8)
    vid = (n[..., 1] < -0.9) & (cor[..., 1] > cor[..., 0] * 1.05) & (cor[..., 2] > cor[..., 0] * 1.0) & ~par & (z > 0.7) & (lon < 15); lu = np.mod(x + z * 0.8, 1.15); s += vid * 0.55 * (passo(lu, 0.20, 0.22) * passo(-lu, -0.40, -0.38) + passo(lu, 0.47, 0.49) * passo(-lu, -0.55, -0.53)) * 0.8
    v = cor.mean(2, keepdims=True); cor = np.clip(v + (cor - v) * 1.22, 0, 1.2); so = cor ** 1.22 * A(0.60, 0.56, 0.86); de = cor ** 1.45 * A(0.36, 0.32, 0.62); c = de + (so - de) * me[..., None]; c = c + (cor * 1.05 - c) * cl[..., None]; c = c * (1 + np.where(s[..., None] < 0, s[..., None], 0)) + np.maximum(s, 0)[..., None] * (1.05 - np.minimum(c, 1.05)) * 0.9; c = sr(np.clip(c, 0, 1))
    c[longe] += (rgb("#8FDCFF") - c[longe]) * 0.16                 # morro um pouco azulado
    # riscos pretos: onde muda a peça, a quina ou a cor
    def dif(v):
        return np.maximum(np.abs(np.roll(v, -1, 0) - np.roll(v, 1, 0)), np.abs(np.roll(v, -1, 1) - np.roll(v, 1, 1)))
    dl = np.zeros((H, W), np.float32)
    for e in (0, 1):
        D_ = np.roll(P, -1, e) - np.roll(P, 1, e); dl = np.maximum(dl, np.minimum(np.abs((D_ * np.roll(n, -1, e)).sum(-1)), np.abs((D_ * np.roll(n, 1, e)).sum(-1))) / np.maximum(lon, 0.3))
    ri = np.maximum.reduce([passo(dl, 0.006, 0.014), 0.85 * passo(dif(n).max(2), 0.42, 0.80) * ~(verde & ~chao), 0.55 * passo(dif(sr(np.clip(q["cor"], 0, 1))).max(2), 0.10, 0.24)]); ri[nuv] = 0; borda = passo(dif(sol), 0.15, 0.5) * ~nuv; laje = calc & (y > -1.04) & (y < 1.62) & (np.abs(z) < 0.012); ri[laje] *= 0.12; ri = np.maximum(ri * (sol > 0.5), borda); gr = lambda v: np.maximum(np.abs(np.roll(v, -1, 1) - np.roll(v, 1, 1)), np.abs(np.roll(v, -1, 0) - np.roll(v, 1, 0))) / 2 + 1e-5; jx, jy = np.mod(x + 26 + 26 / 49, 52 / 49) - 26 / 49, y - 0.2; junta_ = np.maximum(passo(-np.abs(jx) / gr(x), -0.85 * k - 0.6, -0.85 * k + 0.6) * (gr(x) < 0.2), passo(-np.abs(jy) / gr(y), -0.85 * k - 0.6, -0.85 * k + 0.6)) * laje; junta_[:3] = junta_[-3:] = 0; junta_[:, :3] = junta_[:, -3:] = 0; dens = mole(ri.astype(np.float32), 3.5 * k); ri = ri * (1 - 0.80 * passo(dens, 0.30, 0.52) * passo(lon, 6, 9)); ri = np.maximum(ri, 0); ri[:2] = ri[-2:] = 0; ri[:, :2] = ri[:, -2:] = 0; w = max(1, int(round(1.5 * k)) | 1); ri = mole(cv2.dilate(ri.astype(np.float32), bola_(w)), 0.42 * k) * 1.25; ri = np.maximum(np.clip(ri, 0, 1), junta_ * (1 - 0.65 * passo(lon, 4.5, 10))) * (1 - 0.62 * passo(lon, 7, 24)); c = c * (1 - ri[..., None]) + rgb("#0D0A18") * ri[..., None]
    # quina iluminada do lado do sol
    al = np.where((sol > 0.5) & ~nuv, 1, 0).astype(np.float32); al = mole(al, 0.5 * k); return c, al, dict(P=P, chao=chao)


def morros(W, H, c, base):
    """serras azuis e arvorezinhas lá no fundo"""
    T = Tela(W, H); g = np.random.default_rng(11)
    for cor, som, h, y0, fr in (("#5AA6EE", "#4A93E0", 74, base, 1.0), ("#3F86D6", "#3577C6", 46, base + 4, 1.9)):
        x = np.linspace(-20, 700, 90); y = y0 - h * (0.55 + 0.28 * np.sin(x / 74 * fr + 1.3) + 0.17 * np.sin(x / 31 * fr + 0.4) + 0.08 * np.sin(x / 11)); p = caminho([(-20, y0 + 60), *zip(x, y), (700, y0 + 60)]); T.c.drawPath(p, tinta(cor)); T.c.save(); T.c.clipPath(p, True)
        for i in range(2, 88, 3):
            T.c.drawPath(caminho([(x[i], y[i]), (x[i] + 5, y[i] + h * 0.5), (x[i] + 20, y[i] + h * 0.8), (x[i] + 26, y[i] + h * 0.35)], liso=True), tinta(som))
        T.c.restore(); T.c.drawPath(caminho([*zip(x, y)], False), tinta("#1D4F9E", 0.85, 1.3))
    m = T.pega(); return c + (m[..., :3] - c) * m[..., 3:]


# ---------------------------------------------------------------- bonecos na cena
def cola(im, fig, k, halo=0.0, brilho=0.0):
    """põe a figura por cima, com uma linha clara fina em volta do contorno preto (como na arte de referência)"""
    a = fig[..., 3]
    if halo:
        h = mole(cv2.dilate(a, bola_(int(round(halo * 2 * k)) | 1)), 0.45 * k); g = mole(cv2.dilate(a, bola_(int(round(halo * 3 * k)) | 1)), 6 * k) * brilho; g = g * (1 - h); im = im + (rgb("#FFFBE6") - im) * np.clip(g, 0, 1)[..., None]; im = im + (rgb("#FFFDF2") - im) * (h * 0.96)[..., None]
    return im * (1 - a[..., None]) + fig[..., :3] * a[..., None]


def limpa(fig, k):
    """apaga pontinhos pretos soltos (pontas de riscos escondidas na dobra do braço)"""
    e = ((fig[..., :3].max(2) < 0.30) & (fig[..., 3] > 0.99)).astype(np.uint8); n, r, st, _ = cv2.connectedComponentsWithStats(e, connectivity=8); some = np.isin(r, [i for i in range(1, n) if st[i, 4] < 26 * k * k and max(st[i, 2], st[i, 3]) < 9 * k]).astype(np.uint8)
    if not some.any():
        return fig
    b = (np.clip(fig[..., :3], 0, 1) * 255 + 0.5).astype(np.uint8); b = cv2.inpaint(b, cv2.dilate(some, bola_(int(round(2.5 * k)) | 1)), 4 * k, cv2.INPAINT_TELEA).astype(np.float32) / 255; m = mole(cv2.dilate(some, bola_(int(round(2.5 * k)) | 1)).astype(np.float32), 0.6)[..., None]; return np.dstack([fig[..., :3] * (1 - m) + b * m, fig[..., 3]]).astype(np.float32)


def desmancha(fig, pt, k, bloco=11.5, semente=4):
    """a mão vai virando quadradinhos: some por blocos, cada vez mais perto da ponta dos dedos"""
    H, W = fig.shape[:2]; X, Y = np.meshgrid(np.arange(W) / k, np.arange(H) / k); p, f = A(*pt["pulso"][:2]), A(*pt["dedos"][:2]); v = f - p; t = ((X - p[0]) * v[0] + (Y - p[1]) * v[1]) / (v @ v); l = np.abs((X - p[0]) * v[1] - (Y - p[1]) * v[0]) / np.linalg.norm(v); an = math.radians(-14); bx, by = np.floor((X * math.cos(an) - Y * math.sin(an)) / bloco).astype(int), np.floor((X * math.sin(an) + Y * math.cos(an)) / bloco).astype(int); s = np.random.default_rng(semente).random((400, 400)); tc = cv2.blur(t.astype(np.float32), (int(bloco * k), int(bloco * k)))
    some = (l < 95) & (t > 0.10) & (s[by % 400, bx % 400] < passo(tc, 0.30, 1.25) * 1.15); fica = ((fig[..., 3] > 0.5) & ~some).astype(np.uint8); fica = cv2.morphologyEx(fica, cv2.MORPH_OPEN, bola_(int(round(9 * k)) | 1)); some |= (l < 95) & (t > 0.10) & (fica == 0) & (tc > 0.55); a = fig[..., 3] * (1 - mole(some.astype(np.float32), 0.35 * k)); b = cv2.dilate(some.astype(np.float32), bola_(int(round(4.4 * k)) | 1)); b = mole(b, 0.4 * k) * (fig[..., 3] > 0.5); c = fig[..., :3] * (1 - b[..., None]) + rgb("#0B0712") * b[..., None]; return np.dstack([c, a]).astype(np.float32)


def espanto(c, x, y, r0, r1, angs, larg=13, cor="#FFD91F"):
    """tracinhos amarelos de susto em volta da cabeça"""
    for i, a in enumerate(angs):
        a = math.radians(a); f = A(math.cos(a), -math.sin(a)); n = A(-f[1], f[0]); e = (r1 - r0) * (1.0 if i % 2 == 0 else 0.72); p = [A(x, y) + f * r0 - n * larg * 0.28, A(x, y) + f * (r0 + e) - n * larg * 0.56, A(x, y) + f * (r0 + e * 1.02) + n * larg * 0.56, A(x, y) + f * r0 + n * larg * 0.28]; q = caminho(p); c.drawPath(q, tinta("#0B0712", 1, 7)); c.drawPath(q, tinta(cor, 1, 1.2)); c.drawPath(q, tinta(cor)); c.drawPath(caminho([p[0] + n * larg * 0.10, p[1] + n * larg * 0.26 - f * 3, p[1] + n * larg * 0.44 - f * 3, p[0] + n * larg * 0.20]), tinta("#FFF4A6"))


# ---------------------------------------------------------------- letras
def letras(T, txt, cx, cy, larg, gira, cor, escuro, brilho, borda=0.115, tam=None, junto=-0.012):
    """letra branca grossa e inclinada, com borda colorida, fio escuro por fora e luz em volta"""
    f = skia.Font(skia.Typeface.MakeFromFile(FONTE), 100); f.setEdging(skia.Font.Edging.kAntiAlias); ids = f.textToGlyphs(txt); w = f.getWidths(ids); t = tam or 100 * larg / (sum(w) + junto * 100 * (len(w) - 1)); f = skia.Font(skia.Typeface.MakeFromFile(FONTE), t); w = f.getWidths(ids); P = skia.Path(); x = 0.0
    for g, a in zip(ids, w):
        q = f.getPath(g)
        if q:
            P.addPath(q, x, 0)
        x += a + junto * t
    b = P.computeTightBounds(); P.offset(-b.centerX(), -b.centerY()); c = T.c; c.save(); c.translate(cx, cy); c.rotate(gira); e = borda * t
    c.save(); c.translate(0, t * 0.02); c.drawPath(P, tinta(brilho, 0.80, e * 3.4, t * 0.13)); c.drawPath(P, tinta(brilho, 0.75, e * 2.8, t * 0.05)); c.restore(); c.save(); c.translate(t * 0.022, t * 0.05); c.drawPath(P, tinta(escuro, 1, e * 2.75)); c.restore(); c.drawPath(P, tinta(escuro, 1, e * 2.75)); c.drawPath(P, tinta(cor, 1, e * 2.15)); c.save(); c.translate(t * 0.012, t * 0.03); c.drawPath(P, tinta(escuro, 0.55, e * 0.55)); c.drawPath(P, tinta(escuro, 0.55)); c.restore(); c.drawPath(P, tinta("#FFFFFF", 1, e * 0.42)); c.drawPath(P, tinta("#FFFFFF")); c.restore(); return t


def seta(T, pts, cor, escuro, brilho, larg=9.0, ponta=22):
    """seta branca curva com a mesma borda das letras"""
    c = T.c; p = caminho(pts, False, True) if len(pts) > 3 else caminho(pts, False); a, b = A(*pts[-2]), A(*pts[-1]); d = uni(b - a); n = A(-d[1], d[0]); q = caminho([b - d * ponta + n * ponta * 0.85, b + d * 2, b - d * ponta - n * ponta * 0.85], False)
    for cr, al, w, m in ((brilho, 0.75, larg * 3.2, 9), (escuro, 1, larg * 2.75, 0), (cor, 1, larg * 2.2, 0), ("#FFFFFF", 1, larg, 0)):
        c.drawPath(p, tinta(cr, al, w, m)); c.drawPath(q, tinta(cr, al, w, m))


# ---------------------------------------------------------------- a capa
def monta(pasta, com_letras=True, frase=True):
    q = dict(np.load(os.path.join(pasta, "fundo.npz"))); H, W = q["solido"].shape; k = W / 1280; pt = json.load(open(os.path.join(pasta, "pontos.json"))); F = {n: np.load(os.path.join(pasta, n + ".npz")) for n in ("amigo", "cao", "mae", "ele", "cubos", "choro")}
    im = ceu(W, H); im = morros(W, H, im, 492); c, a, _ = rua(q, W, H, im); im = im * (1 - a[..., None]) + c * a[..., None]
    b = np.maximum.reduce([F[n]["sombra"] for n in ("amigo", "cao", "mae", "ele")]); im = im * (1 - 0.62 * mole(b, 0.6 * k)[..., None]) + im * rgb("#5A4A9C") * 0.62 * mole(b, 0.6 * k)[..., None]
    im = cola(im, F["amigo"]["im"], k, 1.3, 0.25); im = cola(im, F["cao"]["im"], k, 1.3, 0.25)
    im = cola(im, limpa(F["mae"]["im"], k), k, 2.0, 0.45)
    im = cola(im, desmancha(limpa(F["ele"]["im"], k), pt, k), k, 2.2, 0.55); im = cola(im, F["cubos"]["im"], k, 1.4); im = cola(im, F["choro"]["im"], k, 1.4)
    T = Tela(W, H); enfeites(T, pt); im = cola(im, T.pega(), k)
    if com_letras:
        T = Tela(W, H); textos(T, frase); im = cola(im, T.pega(), k)
    return np.clip(im, 0, 1).astype(np.float32)


def duvida(c, x, y, t, gira, cor="#FFE23A"):
    """ponto de interrogação voando em cima da cabeça"""
    f = skia.Font(skia.Typeface.MakeFromFile(FONTE), t); g = f.textToGlyphs("?")[0]; P = f.getPath(g); b = P.computeTightBounds(); P.offset(-b.centerX(), -b.centerY()); c.save(); c.translate(x, y); c.rotate(gira); c.drawPath(P, tinta("#FFFDF2", 0.95, t * 0.30)); c.drawPath(P, tinta("#0B0712", 1, t * 0.22)); c.drawPath(P, tinta(cor, 1, t * 0.03)); c.drawPath(P, tinta(cor)); c.save(); c.clipPath(P, True); c.translate(t * 0.05, t * 0.07); c.restore(); c.restore()


def enfeites(T, pt):
    x, y = pt["mae"][:2]; espanto(T.c, x, y, 112, 150, (166, 148, 130), 14); espanto(T.c, x, y, 112, 150, (14, 32, 50), 14)
    x, y = pt["amigo"][:2]; duvida(T.c, x - 34, y - 92, 62, -14); duvida(T.c, x + 30, y - 100, 46, 12); x, y = pt["cao"][:2]; duvida(T.c, x + 70, y - 66, 52, 16)


def textos(T, frase=True):
    letras(T, "QUEM É VOCÊ?", 640, 96, 890, -2.0, "#F0212B", "#7E0A12", "#FF3B30")
    if frase:
        letras(T, "ELE ESTÁ", 158, 556, 236, -4, "#37C62B", "#0E5A12", "#5BFF3E"); letras(T, "SUMINDO!", 174, 624, 292, -4, "#37C62B", "#0E5A12", "#5BFF3E"); seta(T, [(112, 512), (82, 500), (64, 478), (58, 452), (64, 428)], "#37C62B", "#0E5A12", "#5BFF3E", 10.0, 19)


if __name__ == "__main__":
    im = monta(sys.argv[1]); s = sys.argv[2]; larg = int(sys.argv[3]) if len(sys.argv) > 3 else 1920; im = cv2.resize(im, (larg, larg * 9 // 16), interpolation=cv2.INTER_AREA) if im.shape[1] != larg else im; im = np.clip(im + (im - mole(im, 0.8)) * 0.35, 0, 1); b = (im[..., ::-1] * 255 + 0.5).astype(np.uint8); cv2.imwrite(s + ".png", b)
    for q in (95, 93, 90, 87, 84):                               # o YouTube aceita capa de até 2 MB
        cv2.imwrite(s + ".jpg", b, [1, q, 2, 1])
        if os.path.getsize(s + ".jpg") < 1_900_000:
            break
    print(s, b.shape, q, os.path.getsize(s + ".jpg"))
