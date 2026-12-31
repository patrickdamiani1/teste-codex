"""Capa animada do EP09: pinta o fundo do mar como desenho animado, põe os bonecos na cena e escreve a frase com borda azul e luz em volta.

  python blender/capa_ep09_animada.py PASTA 2560 2          (as figuras, com o contorno preto)
  python tools/capa_ep09_animada.py PASTA SAIDA             (esta parte: SAIDA.png e SAIDA.jpg em 1920 x 1080, com menos de 2 MB)

Você sentado no fundo do mar, de boa no celular, e o melhor amigo vindo nadando para salvar você. Mesmo estilo aprovado na capa do EP08
(tools/capa_ep08_animada.py, de onde vêm o pincel, as letras e o jeito de colar os bonecos).
"""
import json, math, os, sys
import cv2, numpy as np, skia
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from capa_ep08_animada import FONTE, A, Tela, bola_, caminho, cola, espanto, limpa, mole, passo, rgb, sr, tinta, uni
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); CAM = ((-1.6, -9.0, 1.1), (1.4, 0.0, 3.0), 70)       # a mesma câmera de blender/capa_ep09_animada.py
SOL = (520.0, -130.0)                                             # de onde vêm os raios (medidas de 1280 x 720)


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


def sem_poste(q, k):
    """tira o píer de madeira lá do fundo, que apareceria saindo da cabeça dele"""
    c = q["cor"]; m = (c[..., 0] > c[..., 1] * 1.25) & (c[..., 1] > c[..., 2] * 1.15); m[int(352 * k):] = False; m[:, int(345 * k):] = False; q["solido"] = np.where(cv2.dilate(m.astype(np.uint8), bola_(int(round(3 * k)) | 1)) > 0, 0, q["solido"]).astype(np.float32); return q


def limpa_areia(c, k, desde=575):
    """apaga os pontinhos e conchinhas de longe, que viram só um borrão preto na areia"""
    e = (c.max(2) < 0.50).astype(np.uint8); e[:int(desde * k)] = 0; n, r, st, _ = cv2.connectedComponentsWithStats(cv2.dilate(e, bola_(3)), connectivity=8); m = np.isin(r, [i for i in range(1, n) if st[i, 4] < 420 * k * k and max(st[i, 2], st[i, 3]) < 46 * k]).astype(np.uint8); m = cv2.dilate(m, bola_(int(round(5 * k)) | 1))
    b = (np.clip(c, 0, 1) * 255 + 0.5).astype(np.uint8); b = cv2.inpaint(b, m, 3 * k, cv2.INPAINT_TELEA).astype(np.float32) / 255; w = mole(m.astype(np.float32), 0.8 * k)[..., None]; return c * (1 - w) + b * w


def estrela(c, x, y, r, gira, cor="#FF7A2E", claro="#FFB35C", escuro="#D9431E"):
    """estrela-do-mar deitada na areia"""
    P = []
    for i in range(10):
        a = math.radians(36 * i - 90 + gira); e = r if i % 2 == 0 else r * 0.47; P.append((x + e * math.cos(a), y + e * math.sin(a) * 0.62))
    q = caminho(P); s = skia.Path(); s.addPath(q, r * 0.05, r * 0.16); c.drawPath(s, tinta("#4A55B8", 0.40, r * 0.36)); c.drawPath(s, tinta("#4A55B8", 0.40)); c.drawPath(q, tinta("#0B0712", 1, r * 0.46)); c.drawPath(q, tinta(cor, 1, r * 0.26)); c.drawPath(q, tinta(cor)); c.save(); c.clipPath(q)
    for i in range(5):
        a = math.radians(72 * i - 90 + gira); f = A(math.cos(a), math.sin(a) * 0.62); n = A(-f[1], f[0]); c.drawPath(caminho([A(x, y) + n * r * 0.30, A(x, y) + f * r * 1.1 + n * r * 0.10, A(x, y) + f * r * 1.1 + n * r * 0.6, A(x, y) + n * r]), tinta(escuro, 0.55))
    c.restore()
    for i in range(5):
        a = math.radians(72 * i - 90 + gira)
        for j, e in enumerate((0.30, 0.56, 0.80)):
            c.drawOval(skia.Rect.MakeXYWH(x + r * e * math.cos(a) - r * (0.085 - 0.018 * j), y + r * e * math.sin(a) * 0.62 - r * (0.060 - 0.012 * j), 2 * r * (0.085 - 0.018 * j), 2 * r * (0.060 - 0.012 * j)), tinta(claro))


def concha(c, x, y, r, gira, cor="#FF9CC4", claro="#FFD9EA", escuro="#E0609B"):
    """conchinha em leque"""
    q = skia.Path(); n = 7; B = [(math.radians(200 + 140 * i / n), math.radians(200 + 140 * (i + 1) / n)) for i in range(n)]; q.moveTo(0, r * 0.55)
    for i, (a, b) in enumerate(B):
        p0, p1 = A(math.cos(a), math.sin(a)) * r, A(math.cos(b), math.sin(b)) * r; q.lineTo(*p0) if i == 0 else None; m = (p0 + p1) / 2 * 1.24; q.quadTo(*m, *p1)
    q.close(); c.save(); c.translate(x, y); c.rotate(gira); c.scale(1, 0.80); s = skia.Path(); s.addPath(q, r * 0.06, r * 0.20); c.drawPath(s, tinta("#4A55B8", 0.40, r * 0.2)); c.drawPath(s, tinta("#4A55B8", 0.40)); c.drawPath(q, tinta("#0B0712", 1, r * 0.36)); c.drawPath(q, tinta(cor)); c.save(); c.clipPath(q); c.drawCircle(-r * 0.35, -r * 0.55, r * 0.62, tinta(claro, 0.85, 0, r * 0.05)); c.drawRect(skia.Rect.MakeLTRB(-r, r * 0.20, r, r), tinta(escuro, 0.5)); c.restore()
    for a, b in B[1:]:
        c.drawLine(0, r * 0.45, math.cos(a) * r * 0.98, math.sin(a) * r * 0.98, tinta(escuro, 1, r * 0.075))
    c.restore()


def bolhas(c, L):
    for x, y, r in L:
        bolha(c, x, y, r)


def monta(pasta, com_letras=True):
    q = dict(np.load(os.path.join(pasta, "fundo.npz"))); H, W = q["solido"].shape; k = W / 1280; pt = json.load(open(os.path.join(pasta, "pontos.json"))); F = {n: np.load(os.path.join(pasta, n + ".npz")) for n in ("peixes", "amigo", "ele")}
    q = sem_poste(q, k); im = agua(W, H); c, a, _ = recife(q, W, H, im); im = im * (1 - a[..., None]) + limpa_areia(c, k) * a[..., None]
    X, Y = np.meshgrid((np.arange(W) + 0.5) / k, (np.arange(H) + 0.5) / k); T = Tela(W, H)                    # luz do sol passando na frente das pedras
    for a0, l, f in ((58, 5.0, 0.7), (74, 3.4, 0.6), (92, 6.0, 0.8), (108, 4.0, 0.5), (124, 4.5, 0.6)):
        T.c.drawPath(caminho([SOL] + [(SOL[0] + 1500 * math.cos(math.radians(a0 + e)), SOL[1] + 1500 * math.sin(math.radians(a0 + e))) for e in (-l / 2, l / 2)]), tinta("#E6FFFF", 0.22 * f, 0, 5))
    r = T.pega(); r = r[..., 3] * passo(-np.hypot(X - SOL[0], Y - SOL[1]), -820, -240); im = im + (rgb("#E6FFFF") - im) * r[..., None]
    T = Tela(W, H); [T.c.drawOval(skia.Rect.MakeLTRB(*r), tinta("#000000")) for r in ((96, 640, 420, 694), (250, 664, 384, 704), (396, 640, 520, 680))]; b = np.maximum(F["ele"]["sombra"], T.pega()[..., 3]); b = mole(b, 0.8 * k)[..., None] * 0.55; im = im * (1 - b) + im * rgb("#4A55B8") * b      # a sombra dele na areia
    T = Tela(W, H); estrela(T.c, 590, 682, 27, 12); concha(T.c, 950, 692, 20, -14); im = cola(im, T.pega(), k)
    im = cola(im, F["peixes"]["im"], k, 1.0, 0.2)
    T = Tela(W, H); bolhas(T.c, ATRAS); im = cola(im, T.pega(), k)
    im = cola(im, limpa(F["amigo"]["im"], k), k, 2.0, 0.45); im = cola(im, limpa(F["ele"]["im"], k), k, 2.2, 0.55)
    T = Tela(W, H); enfeites(T, pt); im = cola(im, T.pega(), k)
    if com_letras:
        T = Tela(W, H); textos(T); im = cola(im, T.pega(), k)
    return np.clip(im, 0, 1).astype(np.float32)


ATRAS = ((1246, 150, 8), (1262, 118, 11), (1230, 176, 5), (1252, 196, 6), (1186, 150, 6), (1204, 168, 9))      # as bolhas que o amigo deixa com os pés


def enfeites(T, pt):
    x, y = pt["cabeca"]; espanto(T.c, x, y, 134, 172, (52, 34, 16), 14)
    bolhas(T.c, ((x + 40, y - 146, 8), (x + 62, y - 172, 13), (x + 34, y - 190, 6), (x + 74, y - 206, 8), (x + 50, y - 224, 11), (x + 80, y - 238, 6)))          # respirando de boa
    x, y = pt["boca"]; bolhas(T.c, ((x - 104, y - 18, 7), (x - 122, y - 44, 11), (x - 108, y - 72, 6), (x - 128, y - 92, 8), (x - 114, y - 124, 13), (x - 136, y - 146, 6)))


LINHAS = (("RESPIRAR", 922, 352, 104), ("DEBAIXO", 922, 452, 104), ("D'ÁGUA????", 922, 560, 112))      # texto, centro x, centro y, tamanho da letra


def textos(T, linhas=None, gira=-3.5, borda=15.0, fora=5.0):
    """três linhas brancas inclinadas, com uma borda azul-escura só, fio azul-claro por fora e luz em volta"""
    P = skia.Path(); ox, oy = 922, 455
    for txt, cx, cy, tam in linhas or LINHAS:
        f = skia.Font(skia.Typeface.MakeFromFile(FONTE), tam); ids = f.textToGlyphs(txt); w = f.getWidths(ids); q = skia.Path(); x = 0.0
        for g, a in zip(ids, w):
            d = f.getPath(g)
            if d:
                q.addPath(d, x, 0)
            x += a - 0.012 * tam
        b = q.computeTightBounds(); h = f.getMetrics().fCapHeight; q.offset(cx - b.centerX() - ox, cy + h / 2 - oy); P.addPath(q, 0, 0)
    c = T.c; c.save(); c.translate(ox, oy); c.rotate(gira); e = 2 * borda
    c.drawPath(P, tinta("#29D3FF", 0.85, e + 26, 16)); c.drawPath(P, tinta("#29D3FF", 0.8, e + 16, 6)); c.drawPath(P, tinta("#7FE9FF", 1, e + 2 * fora)); c.save(); c.translate(1.5, 5); c.drawPath(P, tinta("#071247", 1, e)); c.restore(); c.drawPath(P, tinta("#0B1C66", 1, e))
    c.save(); c.translate(1.5, 4); c.drawPath(P, tinta("#050C33", 0.8, 6)); c.drawPath(P, tinta("#050C33", 0.8)); c.restore(); c.drawPath(P, tinta("#FFFFFF", 1, 4.5)); c.drawPath(P, tinta("#FFFFFF")); c.restore()


def grava(im, s, larg=1920):
    im = cv2.resize(im, (larg, larg * 9 // 16), interpolation=cv2.INTER_AREA) if im.shape[1] != larg else im; im = np.clip(im + (im - mole(im, 0.8)) * 0.35, 0, 1); b = (im[..., ::-1] * 255 + 0.5).astype(np.uint8); cv2.imwrite(s + ".png", b)
    for q in (95, 93, 90, 87, 84):                               # o YouTube aceita capa de até 2 MB
        cv2.imwrite(s + ".jpg", b, [1, q, 2, 1])
        if os.path.getsize(s + ".jpg") < 1_900_000:
            break
    print(s, b.shape, q, os.path.getsize(s + ".jpg"))


if __name__ == "__main__":                                      # PASTA SAIDA
    grava(monta(sys.argv[1]), sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 1920)
