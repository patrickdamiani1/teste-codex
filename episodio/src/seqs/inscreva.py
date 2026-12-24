"""O Tião pequenininho no canto da tela: corre, bate no joinha e no botão de se inscrever.

Uso, em qualquer cena:  inscreva(S, t0)   # dura uns 10 s, no canto de baixo, à direita
"""
import math, random
import skia
from scene import Actor, FONT, W, H, clamp
from rig import P_fill, P_line, C, SPECS

CHAO = 1046
ALTURA = 262           # altura do Tião, em pixels
LX, LY = 1590, 962     # joinha
BX, BY, BW, BH = 1712, 984, 330, 88   # botão


def _mola(t):
    """0 -> 1 com um pulinho no fim"""
    return 0.0 if t <= 0 else 1 - math.exp(-9 * t) * math.cos(16 * t)


def _joinha(cv, cor, sombra, punho):
    p = skia.Path()
    p.moveTo(-22, -4)
    p.cubicTo(-6, -14, 4, -30, 5, -52); p.cubicTo(6, -68, 30, -66, 31, -44); p.cubicTo(31, -32, 27, -22, 24, -13)
    p.lineTo(50, -13); p.cubicTo(68, -12, 69, 8, 57, 12); p.cubicTo(66, 18, 63, 32, 52, 34)
    p.cubicTo(57, 42, 52, 52, 42, 53); p.cubicTo(42, 60, 36, 64, 26, 64); p.lineTo(2, 64)
    p.cubicTo(-8, 64, -14, 58, -22, 56); p.close()
    m = skia.Path(); m.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-54, -10, -28, 64), 8, 8))
    for q in (p, m):
        cv.drawPath(q, P_line(20, "#FFFFFF"))
    for q, k in ((p, cor), (m, punho)):
        cv.drawPath(q, P_line(10)); cv.drawPath(q, P_fill(k))
    cv.save(); cv.clipPath(p, doAntiAlias=True)
    cv.drawRect(skia.Rect.MakeLTRB(-30, 40, 80, 80), P_fill(sombra)); cv.restore()
    for y in (12, 34):
        cv.drawLine(36, y, 54, y, P_line(5))


def _faiscas(cv, x, y, d, r=74, n=9, seed=1):
    if not 0 <= d < 0.5:
        return
    k, rnd = d / 0.5, random.Random(seed)
    for i in range(n):
        a = i / n * 2 * math.pi + rnd.uniform(-0.2, 0.2)
        r0, r1 = r * (0.75 + 0.75 * k), r * (0.95 + 0.95 * k ** 0.6)
        p = P_line(9 * (1 - k) + 1, "#FFC94A" if i % 2 else "#FFFFFF")
        cv.drawLine(x + math.cos(a) * r0, y + math.sin(a) * r0, x + math.cos(a) * r1, y + math.sin(a) * r1, p)


def _sino(cv, d):
    cv.save(); cv.rotate(24 * math.exp(-1.6 * d) * math.sin(20 * d))
    p = skia.Path(); p.moveTo(-24, 16); p.cubicTo(-14, 6, -18, -26, 0, -28); p.cubicTo(18, -26, 14, 6, 24, 16); p.close()
    cv.drawCircle(0, 19, 7, P_line(5)); cv.drawCircle(0, 19, 7, P_fill("#FFC94A"))
    cv.drawPath(p, P_line(9)); cv.drawPath(p, P_fill("#FFC94A")); cv.restore()


def _botao(cv, apertado, d):
    r = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-BW / 2, -BH / 2, BW / 2, BH / 2), BH / 2, BH / 2)
    q = skia.Path(); q.addRRect(r)
    cv.drawPath(q, P_line(20, "#FFFFFF")); cv.drawPath(q, P_line(10)); cv.drawPath(q, P_fill("#E6E1EA" if apertado else "#E8303A"))
    txt, cor = ("Inscrito", "#321A38") if apertado else ("Inscrever-se", "#FFFFFF")
    f = skia.Font(FONT, 46); f.setEmbolden(True)
    w, dx = f.measureText(txt), 26 if apertado else 0
    cv.drawString(txt, -w / 2 + dx, 16, f, P_fill(cor))
    if apertado:
        cv.save(); cv.translate(-w / 2 - 22, 0); cv.scale(0.95, 0.95); _sino(cv, d); cv.restore()


def inscreva(S, t0, gorro=False, heroi=False):
    """gorro=True: versão de Natal, com gorrinho do Papai Noel e soco de mão fechada
    heroi=True: versão super-herói, de uniforme e capa, também com soco"""
    punho = gorro or heroi
    escala = ALTURA / SPECS["tiao"]["height_m"] / S.set.ppm
    a = Actor(S, "tiao", x=W + 160, y=CHAO, facing=-1, scale=escala)
    if gorro:
        a.pose(-1, 0, gorro=1.0)
    if heroi:
        a.pose(-1, 0, heroi=1.0, vento=0.5, pencil=0.0)
    a.kname = "tiao do canto"      # não mexe a boca com as falas da cena
    T = lambda d: t0 + d
    # entra correndo, passa do joinha, freia e volta
    a.face(T(0), "determined"); a.pose(T(0.5), 0.95, "out", x=LX - 200, lean=0)
    a.pose(T(0.5), 0.1, lean=12); a.pose(T(1.15), 0.2, lean=-12); a.face(T(1.2), "surprised"); a.pose(T(1.5), 0.25, lean=0)
    a.turn(T(1.6), 1); a.face(T(1.7), "smug"); a.look(T(1.7), gx=0.7, gy=0.1)
    a.pose(T(1.95), 0.45, x=LX - 128)
    # tapa no joinha
    a.pose(T(2.5), 0.3, "out", rs=150, re=30, lean=-8, squash=0.94, hand_r="fist" if punho else "open"); a.face(T(2.5), "determined")
    a.pose(T(2.95), 0.1, "in", rs=84, re=4, lean=10, squash=1.03)
    TAPA = T(3.03)
    a.face(TAPA, "joy"); a.pose(TAPA + 0.35, 0.3, rs=16, re=14, lean=0, squash=1.0)
    a.jump(TAPA + 0.75, h=0.14, up=0.18, down=0.17); a.arms(TAPA + 0.75, "relax", 0.2, ls=-118, le=-32, rs=118, re=32); a.arms(TAPA + 1.35, "relax", 0.25)
    # o botão de se inscrever
    BOT = T(4.95)
    a.face(BOT, "surprised"); a.look(BOT, gx=0.7, gy=0.2); a.pose(BOT, 0.3, x=BX - BW / 2 - 78)
    a.face(BOT + 0.45, "determined")
    a.pose(BOT + 0.6, 0.32, "out", rs=158, re=24, lean=-10, squash=0.93, **({"hand_r": "fist"} if punho else {})); a.pose(BOT + 1.05, 0.1, "in", rs=78, re=2, lean=14, squash=1.04)
    CLIC = BOT + 1.13
    a.face(CLIC, "joy"); a.pose(CLIC + 0.35, 0.3, rs=16, re=14, lean=0, squash=1.0)
    a.arms(CLIC + 0.7, "relax", 0.2, ls=-118, le=-32, rs=118, re=32)
    a.jump(CLIC + 0.7, h=0.16, up=0.18, down=0.17); a.jump(CLIC + 1.4, h=0.16, up=0.18, down=0.17)
    # tchau: sai correndo por trás do botão
    SAI = CLIC + 2.3
    a.arms(SAI, "relax", 0.2); a.face(SAI, "happy"); a.pose(SAI + 0.1, 0.8, "in", x=W + 180, lean=10)
    FIM = SAI + 1.2

    for t, n, g in ((0.05, "pop", 0.5), (0.65, "step", 0.35), (0.85, "step", 0.35), (1.05, "step", 0.3)):
        S.sfx(T(t), n, g)
    S.sfx(TAPA, "slap", 0.55); S.sfx(TAPA + 0.05, "plim", 0.5)
    S.sfx(BOT, "pop", 0.5); S.sfx(CLIC, "slap", 0.45); S.sfx(CLIC + 0.08, "ding", 0.6)
    S.sfx(FIM - 0.35, "pop", 0.35)

    area = skia.Rect.MakeLTRB(1240, 620, W, H)
    borda = skia.Paint(ImageFilter=skia.ImageFilters.Dilate(5, 5), ColorFilter=skia.ColorFilters.Blend(skia.ColorWHITE, skia.BlendMode.kSrcIn))

    def tiao(cv, t):
        p = S._actor_pose(a, t)
        for tinta in (borda, None):          # contorno branco, tipo adesivo, e depois ele
            if tinta is not None:
                cv.saveLayer(area, tinta)
            a.rig.draw(cv, p, shadow_y=None)
            if tinta is not None:
                cv.restore()

    def draw(cv, t):
        if not t0 <= t <= FIM + 0.1:
            return
        atras = t >= SAI
        if atras:
            tiao(cv, t)
        # joinha
        k = _mola(t - t0) * clamp((BOT - 0.05 - t) / 0.18)
        if k > 0.01:
            d = t - TAPA
            y, r = LY, 0.0
            if d > 0:
                u = clamp(d / 0.62)
                y -= 105 * 4 * u * (1 - u); r = 360 * u
                if d > 0.62:
                    k *= 1 + 0.12 * math.exp(-9 * (d - 0.62)) * math.cos(22 * (d - 0.62))
            cv.save(); cv.translate(LX, y); cv.rotate(r); cv.scale(k, k)
            _joinha(cv, *(("#3D8BF2", "#2C6BD0", "#1F4FA6") if d > 0 else ("#FFFFFF", "#D9D3E2", "#CFC8DB")))
            cv.restore()
            _faiscas(cv, LX, LY, d)
        # botão
        k = _mola(t - BOT) * clamp((FIM - t) / 0.2)
        if k > 0.01:
            d = t - CLIC
            if d > 0:
                k *= 1 - 0.14 * math.exp(-9 * d) * math.cos(18 * d)
            cv.save(); cv.translate(BX, BY); cv.scale(k, k); _botao(cv, d > 0, max(0, d)); cv.restore()
            _faiscas(cv, BX - BW / 2 + 20, BY, d, r=70, seed=4)
        if not atras:
            tiao(cv, t)
    S.custom(draw, screen=True)
    return FIM
