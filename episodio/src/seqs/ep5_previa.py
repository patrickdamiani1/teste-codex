"""Prévia curta. EP05 · "E se a sua avó estivesse te treinando há 10 anos sem você saber?" · do nascimento aos 10 anos."""
import math
import skia
from rig import P_fill, P_line, C, bebe_colo, filled, capsule, ellipse_path
from scene import FONT, W
from seqs.ep5_base import Treino as Cena


def idade(c, texto, t0=0.1, fim=1e9):
    """plaquinha com a idade dele, no alto da tela"""
    f = skia.Font(FONT, 64)
    lw = f.measureText(texto) + 96

    def draw(cv, t):
        u = max(0.0, min(1.0, (t - t0) / 0.28))
        if u <= 0 or t > fim:
            return
        e = 1 + 2.2 * (u - 1) ** 3 + 1.2 * (u - 1) ** 2
        cv.save(); cv.translate(W - 70 - lw / 2, 105); cv.scale(e, e)
        r = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-lw / 2, -54, lw, 108), 54, 54)
        cv.drawRRect(r, P_fill("#FFC94A")); cv.drawRRect(r, P_line(8, "#321A38"))
        cv.drawString(texto, -lw / 2 + 48, 23, f, P_fill("#321A38"))
        cv.restore()
    c.S.custom(draw, screen=True)
    c.S.sfx(t0, "pop", 0.45)


def mao(a, t, lado="r"):
    return a.rig.hand_world(a.snapshot(t), lado)


def arremessa(c, obj, t, de, para, lado="r", dur=0.38, arco=0.22):
    """a avó joga e o Tião agarra; devolve o instante da pegada"""
    de.pose(t - 0.22, 0.2, "io", rs=-55, re=-20); de.pose(t - 0.02, 0.12, "out", rs=92, re=4)
    x, y = mao(para, t + dur, lado)
    obj.move(t + 0.04, dur - 0.04, x, y, rot=360, ease="lin", arc=arco * c.u)
    obj.attach(t + dur, para, lado, blend=0.0)
    c.S.sfx(t, "whoosh_up", 0.4); c.S.sfx(t + dur, "slap", 0.55)
    de.pose(t + 0.3, 0.3, rs=16, re=16)
    return t + dur


class Colo:
    """o Tião recém-nascido no colo de alguém: passa de um para o outro, balança e mexe a mãozinha"""

    def __init__(self, c, dono, z=1.6, cara="neutral", dx=11):
        self.dx, self.frente = dx, []         # frente: quando o braço da frente passa por cima do bebê
        self.c, self.donos, self.bal = c, [(-9.0, dono)], []
        self.a = c.ator("tiao_bebe", 0, 1, z, cara=cara, visible=0.0)
        self.a.kname = "bebe"; self.braco = None
        c.S.custom(self.draw, z=z)

    def passa(self, t, dono):
        self.donos.append((t, dono))

    def lugar(self, q, t):
        p = q.snapshot(t); f = 1 if p["facing"] >= 0 else -1; s = q.rig.s; m = s["height_m"] / 100 * self.c.u
        M = q.rig.matrices(p)[1]; pt = M.mapXY(self.dx, s["sh_y"] + 13)
        return pt.x(), pt.y(), f, m

    def onde(self, t):
        d = [(t0, q) for t0, q in self.donos if t0 <= t]
        x, y, f, _ = self.lugar(d[-1][1], t)
        if len(d) > 1 and t < d[-1][0] + 0.8:
            x0, y0, f0, _ = self.lugar(d[-2][1], t); k = (t - d[-1][0]) / 0.8; k = k * k * (3 - 2 * k)
            x, y, f = x0 + (x - x0) * k, y0 + (y - y0) * k - 0.015 * self.c.u * 4 * k * (1 - k), f0 + (f - f0) * k
        return x, y, f

    def draw(self, cv, t):
        x, y, f = self.onde(t); u = self.c.u
        b = sum(1 for t0, t1 in self.bal if t0 <= t < t1)
        x += b * 0.045 * u * math.sin(t * 3.6); g = -66 * f + b * 7 * math.sin(t * 3.6)
        p = self.a.snapshot(t); p = dict(p, legs="hidden")
        alvo = self.braco(t) if self.braco else None
        k = 0.7 / 100 * u
        if alvo is None:
            r = math.radians(g); alvo = (x + k * 17 * math.cos(r) + 0.01 * u * math.sin(t * 5), y - 0.05 * u + 0.015 * u * math.sin(t * 4))
        bebe_colo(cv, self.a.rig, x, y, g, k, p, braco=alvo)
        d = [q for t0, q in self.donos if t0 + 0.7 <= t][-1]               # o braço de quem segura passa por cima da manta
        m = d.rig.s["height_m"] / 100 * u
        cv.save(); cv.translate(x + 0.02 * u * f, y + 0.1 * u); cv.scale(m, m)
        filled(cv, ellipse_path(0, 0, 5.4, 4.2), d.rig.s["skin"], 1, outline=2.0, band=False); cv.restore()
        if not any(t0 <= t < t1 for t0, t1 in self.frente):
            return
        pd = d.snapshot(t); M = d.rig.matrices(pd)
        cv.save(); cv.concat(M[1]); d.rig._arm(cv, pd, "r", M[4], ()); cv.restore()


def alcanca(q, t, x, y):
    """ombro e cotovelo da mão da frente para ela chegar em (x, y)"""
    p = dict(q.snapshot(t)); melhor = (1e9, 0, 0)
    for rs in range(-60, 130, 4):
        for re in range(0, 160, 4):
            p["rs"], p["re"] = rs, re; hx, hy = q.rig.hand_world(p, "r"); d = math.hypot(hx - x, hy - y)
            melhor = min(melhor, (d, rs, re))
    return dict(rs=melhor[1], re=melhor[2])


def nasceu(k=1.0, mais=None):
    """1. nasce o Tião: do colo da mãe para o colo da avó"""
    c = Cena("ep5p_1_nasceu", "maternidade", 7, "Recém-nascido", k)
    S, u = c.S, c.u
    colo = dict(ls=30, le=62, rs=34, re=58)
    M = c.sentado("mae", 0.62, -1, 1.0, cara="happy", **colo)
    V = c.ator("vo", -0.95, 1, 1.1, cara="happy", rs=16, re=16)
    B = Colo(c, M); B.a.pose(-1, 0, lid=1.0); B.a.auto_blink = False
    M.look(0, gx=0.1, gy=0.9, head=10); V.look(0, gx=0.7, gy=0.4, head=5)
    B.bal.append((0, 5.2))
    c.cam(-0.1, 4.3, t=0, zoom=0.86)
    idade(c, "RECÉM-NASCIDO", 0.3)
    c.t = 0.15
    a, b = c.n("E se a sua avó estivesse te treinando há dez anos, sem você saber?")
    V.walk(1.6, c.x(-0.42), speed=0.5)
    c.t = b + 0.05
    a, b = c.fala("mae", "Olha, mãe. Esse é o Tião.")
    M.look(a, gx=0.8, gy=-0.3, head=-3); M.face(a, "grin")
    V.pose(a + 0.7, 0.4, **colo)
    B.passa(b - 0.25, V); M.pose(b + 0.25, 0.5, rs=16, re=30, ls=0, le=14)
    M.look(b + 0.3, gx=0.7, gy=0.0, head=0); V.look(b, gx=0.3, gy=0.9, head=10); V.face(b, "grin")
    c.t = b + 0.6
    a, b = c.fala("vo", "Oi, meu amor. Vem aqui com a sua vó.")
    B.a.pose(a + 0.5, 0.25, lid=0.0); B.a.face(a + 0.6, "happy"); B.a.look(a + 0.6, gx=0.5, gy=-0.5)
    B.bal.append((a + 0.3, 99))
    c.t = b + 0.15
    if mais:
        return mais(c, M, V, B)
    return c.fim(0.0)


def carinho(k=1.0, mais=None):
    """2. em casa: aperta o dedinho da avó, ganha a chupeta e dorme no balanço"""
    c = Cena("ep5p_2_carinho", "casa_avo", 7, "Só carinho", k)
    S, u = c.S, c.u
    V = c.ator("vo", -0.1, 1, 1.0, cara="happy", ls=30, le=62, rs=48, re=92, hand_r="point")
    V.look(0, gx=0.4, gy=0.8, head=9)
    B = Colo(c, V, z=0.99 + 0.6, cara="happy", dx=17); B.a.look(0, gx=0.6, gy=-0.4)
    c.cam(0.0, 4.0, t=0, zoom=0.97)
    t1 = [99.0]

    def dedo(t):                              # ponta do dedo da avó
        x, y = V.rig.hand_world(V.snapshot(t), "r")
        return x + 0.035 * u, y - 0.045 * u + 0.01 * u * max(0.0, math.sin(t * 7))
    B.braco = lambda t: dedo(t) if t < t1[0] else None
    V.pose(-1, 0, rs=66, re=78)

    def dedinhos(cv, t):
        if t < t1[0]:
            x, y = dedo(t); q = 0.7 / 100 * u
            cv.save(); cv.scale(q, q)
            for i in range(3):                # os dedinhos fecham em volta do dedo dela
                k = (i - 1) * 0.02 * u
                capsule(cv, [((x - 0.022 * u) / q, (y + k) / q), ((x + 0.022 * u) / q, (y + k) / q)], 2.8, "#F6CDB3", 1, outline=1.5)
            cv.restore()
    S.custom(dedinhos, z=1.62)
    c.t = 0.2
    a, b = c.fala("vo", "Nossa! Que mãozinha forte!")
    V.face(a, "surprised"); V.face(a + 0.7, "grin"); S.sfx(a + 0.1, "pop", 0.35); B.a.face(a + 0.2, "joy")
    t1[0] = b + 0.05
    # a mão dela desce, pega a chupeta e leva até a boca dele
    V.pose(b + 0.05, 0.3, rs=30, re=20); V.pose(b + 0.3, 0, hand_r="open"); B.frente.append((b + 0.34, b + 1.3))
    tc = b + 0.34                             # a chupeta de frente: na mão dela, depois na boca dele

    def boca(t):
        x, y, f = B.onde(t); g = math.radians(-66 * f + 7 * math.sin(t * 3.6) * bool([1 for q in B.bal if q[0] <= t < q[1]]))
        rr = B.a.rig.s["head_r"]; lx, ly = 0.28 * 0.42 * 1.1 * rr, B.a.rig.s["head_cy"] + 0.52 * rr + 26; k0 = 0.7 / 100 * u
        return x + k0 * (math.cos(g) * lx - math.sin(g) * ly), y + k0 * (math.sin(g) * lx + math.cos(g) * ly), math.degrees(g)
    bx, by, _ = boca(b + 1.0)
    V.pose(b + 0.4, 0.5, **alcanca(V, b + 1.0, bx + 0.06 * u, by + 0.02 * u)); V.pose(b + 1.15, 0.4, rs=34, re=58)

    def chupeta(cv, t):
        if t < tc:
            return
        hx, hy = V.rig.hand_world(V.snapshot(t), "r"); mx, my, g = boca(t)
        k = max(0.0, min(1.0, (t - tc - 0.5) / 0.14)); x, y = hx + (mx - hx) * k, hy + (my - hy) * k
        q = 0.7 / 100 * u
        cv.save(); cv.translate(x, y); cv.rotate(g); cv.scale(q, q)
        filled(cv, ellipse_path(0, 0, 7.4, 4.6), "#3E8FD0", 1, outline=1.9, band=False)
        cv.drawCircle(0, 3.4, 3.6, P_line(3.4)); cv.drawCircle(0, 3.4, 3.6, P_line(1.7, "#FFC94A"))
        cv.restore()
    S.custom(chupeta, z=1.63)
    S.sfx(b + 1.0, "pop", 0.4); B.a.face(b + 1.05, "happy")
    c.t = b + 0.45
    a, b = c.n("No começo, era só carinho.")
    B.a.auto_blink = False; B.a.pose(a + 1.1, 0.5, lid=1.0); V.face(a, "happy")
    V.pose(a, 0.8, "sine", lean=3); V.pose(a + 0.8, 0.8, "sine", lean=-3)
    c.t = b + 0.3
    if mais:
        return mais(c, V, B)
    return c.fim(0.0)


def um_ano(k=1.0, mais=None):
    """3. um aninho: começa o treino. Primeiro ele erra, depois se adapta"""
    c = Cena("ep5p_3_um_ano", "ringue_avo", 2, "1 ano", k)
    S, u = c.S, c.u
    V = c.ator("vo", -1.0, 1, 1.0, cara="happy", rs=16, re=16)
    T = c.ator("tiao_um", 0.85, -1, 1.1, cara="happy", rs=30, re=30, ls=-30, le=-20)
    c.cam(0.0, 4.2, t=0, zoom=0.86)
    idade(c, "1 ANO", 0.9)
    for i in range(6):
        T.pose(0.2 + i * 0.35, 0.3, "sine", tilt=4 if i % 2 else -4)
    b1, b2, b3 = (S.prop("ball", c.x(-0.7), c.fl, z=1.6, scale=0.62, visible=0.0) for _ in range(3))
    for q in (b1, b2, b3):
        q.attach(-1, V, "r", blend=0)
    c.t = 0.1
    a, b = c.n("Mas quando ele fez um ano, o treino começou.")
    V.face(b - 0.9, "determined"); b1.key(b - 0.9, 0, visible=1.0); V.pose(b - 0.9, 0.3, "back", rs=70, re=60)

    def joga(q, t, xy, arco=0.25):
        V.pose(t - 0.2, 0.18, rs=-50, re=-20); V.pose(t - 0.02, 0.12, "out", rs=88, re=4); V.pose(t + 0.35, 0.3, rs=16, re=16)
        q.move(t, 0.42, xy[0], xy[1], rot=-300, ease="lin", arc=arco * u); S.sfx(t, "whoosh_up", 0.35)
        return t + 0.42
    c.t = b + 0.1
    a, b = c.fala("vo", "Pega, Tião!")
    T.pose(a, 0.1, tilt=0)
    # 1ª: bate de leve na testa e ele cai sentado
    hx, hy = T.rig.head_world(T.snapshot(a + 0.3))
    h = joga(b1, a + 0.35, (hx - 0.16 * u, hy - 0.05 * u))
    b1.move(h, 0.5, c.x(0.1), c.fl - 0.07 * u, rot=200, ease="in", arc=0.3 * u); S.sfx(h, "fof", 0.7)
    T.face(h, "surprised"); T.pose(h, 0.12, "out", tilt=12)
    sd = (21 - 6) * 0.76 / 100 * u
    T.pose(h + 0.12, 0.22, "in", tilt=0, y=c.fl + sd, lt=84, lk=6, rt=84, rk=6); S.sfx(h + 0.32, "thud", 0.35)
    T.pose(h + 0.34, 0.1, squash=0.92); T.pose(h + 0.44, 0.2, "back", squash=1.0); V.face(h + 0.05, "worried")
    # 2ª: quase
    b2.key(h + 0.5, 0, visible=1.0); V.face(h + 0.75, "happy")
    t = h + 0.95; T.pose(t - 0.1, 0.2, "out", rs=95, re=6, ls=80, le=6); T.look(t - 0.2, gx=0.8, gy=-0.3)
    p = joga(b2, t, mao(T, t + 0.4)); S.sfx(p, "tok", 0.4)
    b2.move(p, 0.45, c.x(0.3), c.fl - 0.07 * u, rot=250, ease="in", arc=0.35 * u); T.face(p, "surprised"); T.face(p + 0.35, "determined")
    # 3ª: pegou!
    b3.key(p + 0.35, 0, visible=1.0); V.face(p + 0.3, "determined")
    t = p + 0.75; T.pose(t, 0.2, "out", rs=88, re=10, ls=84, le=10)
    p = joga(b3, t, mao(T, t + 0.4)); b3.attach(p, T, "r", blend=0); S.sfx(p, "slap", 0.5); S.sfx(p + 0.06, "plim", 0.6)
    T.face(p + 0.03, "joy"); V.face(p, "surprised")
    for i in range(3):
        T.pose(p + 0.1 + i * 0.3, 0.13, "out", lift=0.05 * u); T.pose(p + 0.24 + i * 0.3, 0.13, "in", lift=0)
    c.t = p + 0.3
    a, b = c.fala("vo", "Isso, meu filho!")
    V.face(a, "joy"); V.jump(a, h=0.16); V.pose(a, 0.25, "back", rs=150, re=10, ls=-150, le=-10)
    c.t = b + 0.5
    if mais:
        return mais(c, V, T)
    return c.fim(0.0)


def reflexo(k=1.0):
    """2. três anos, no ringue: reflexo"""
    c = Cena("ep5p_2_reflexo", "ringue_avo", 2, "3 anos", k)
    S, u = c.S, c.u
    V = c.ator("vo", -1.0, 1, 1.0, cara="determined", rs=16, re=16, ls=30, le=95, hand_l="luva_azul")
    T = c.ator("tiao", 0.95, -1, 1.1, cara="determined", scale=0.62, voz="tiaozinho", pencil=0.0, rs=45, re=70, ls=40, le=70)
    c.cam(0.0, 4.4, t=0, zoom=0.88)
    idade(c, "3 ANOS")
    bs = [S.prop("bolinha", c.x(-0.7), c.fl, z=1.6) for _ in range(3)]
    ts = (0.5, 1.0, 1.55)
    for i, q in enumerate(bs):
        q.key(-1, 0, visible=1.0 if i == 0 else 0.0)
        if i:
            q.key(ts[i - 1] + 0.32, 0, visible=1.0)
        q.attach(-1, V, "r", blend=0)
    c.t = 0.1
    a, b = c.fala("vo", "Pega, Tião!")
    T.pose(0.62, 0.14, "out", rs=100, re=6)
    arremessa(c, bs[0], ts[0], V, T, "r", 0.34)
    T.pose(1.1, 0.14, "out", ls=58, le=8)
    arremessa(c, bs[1], ts[1], V, T, "l", 0.34)
    # a terceira passa por baixo: ele pula e ela quica nas cordas
    V.pose(ts[2] - 0.2, 0.18, rs=-55, re=-20); V.pose(ts[2] - 0.02, 0.12, "out", rs=80, re=4); V.pose(ts[2] + 0.3, 0.3, rs=16, re=16)
    T.jump(ts[2] - 0.08, h=0.42)
    bs[2].move(ts[2], 0.42, c.x(2.7), c.fl - 0.35 * u, rot=500, ease="lin", arc=-0.06 * u)
    bs[2].move(ts[2] + 0.42, 0.55, c.x(1.9), c.fl - 0.08 * u, rot=200, ease="in", arc=0.35 * u)
    S.sfx(ts[2], "whoosh_down", 0.45); S.sfx(ts[2] + 0.42, "toim", 0.4)
    c.t = ts[2] + 0.55
    a, b = c.fala("tiaozinho", "Peguei, vó!")
    T.face(a, "grin"); T.pose(a, 0.2, "back", rs=118, re=6, ls=-118, le=-6)
    V.face(a, "grin"); V.pose(a + 0.2, 0.3, rs=30, re=110, hand_r="fist")
    c.t = b + 0.1
    return c.fim(0.0)


def corrida(k=1.0):
    """3. seis anos, na pista: velocidade"""
    c = Cena("ep5p_3_corrida", "pista_avo", 4, "6 anos", k)
    S, u = c.S, c.u
    V = c.ator("vo", 0.55, -1, 1.0, cara="shout", rs=30, re=115, ls=8, le=10)
    T = c.ator("tiao", -3.4, 1, 1.6, cara="grit", scale=0.8, pencil=0.0, lean=14, rs=30, re=95, ls=-40, le=95, hand_l="luva", hand_r="luva")
    c.cam(0.0, 6.2, t=0, zoom=0.95)
    idade(c, "6 ANOS")
    trechos = ((0.15, -3.4, 3.7), (1.2, 3.7, -3.7), (2.15, -3.7, 1.75))
    for t0, x0, x1 in trechos:
        T.pose(t0 - 0.05, 0.01, facing=1.0 if x1 > x0 else -1.0)
        t1 = T.walk(t0, c.x(x1), speed=11, face=False)
        S.sfx(t0, "whoosh_up", 0.4); S.sfx(t0, "patter", 0.4)
        t = t0
        while t < t1:
            T.pose(t, 0.07, rs=-45, ls=45); T.pose(t + 0.08, 0.07, rs=45, ls=-45); t += 0.16
        m = (t0 + t1) / 2 + (0.1 if x1 < 3 else 0)
        V.pose(m, 0.1, "out", lean=9 if x1 > x0 else -9); V.pose(m + 0.14, 0.35, "back", lean=0)

    def poeira(cv, t):
        for t0, x0, x1 in trechos:
            v = 11 * 0.8 * (1 if x1 > x0 else -1); dur = abs(x1 - x0) / abs(v)
            for j in range(int(dur / 0.02)):
                d = t - t0 - j * 0.02
                if 0 <= d < 0.55:
                    q = d / 0.55
                    g = (j * 37 % 11) / 11
                    cv.drawCircle(c.x(x0 + v * j * 0.02), c.fl - (0.02 + (0.08 + 0.16 * g) * q) * u, (0.04 + (0.07 + 0.09 * g) * q) * u, P_fill("#FFE6CF", int(150 * (1 - q))))
    S.custom(poeira, z=1.5)
    c.t = 0.3
    a, b = c.fala("vo", "Mais rápido, Tião!")
    V.look(0.3, gx=0.0, gy=0.0)
    c.t = max(b, 2.15 + 0.62) + 0.35
    T.pose(2.78, 0.2, "back", lean=0, rs=30, re=105, ls=30, le=110); T.face(2.8, "grin")
    S.sfx(2.76, "stretch", 0.25); V.pose(2.5, 0.2, facing=1.0); V.face(2.6, "smug")
    return c.fim(0.0)


def forca(k=1.0):
    """4. oito anos, na academia: força"""
    c = Cena("ep5p_4_forca", "academia_avo", 2, "8 anos", k)
    S, u = c.S, c.u
    T = c.ator("tiao", 0.55, -1, 1.2, cara="grit", scale=0.9, pencil=0.0, rs=20, re=8, ls=-20, le=-8, hand_l="grip", hand_r="grip")
    V = c.ator("vo", -1.15, 1, 1.0, cara="smug", rs=16, re=16)
    B = S.prop("barra", c.x(0.55), c.fl - 0.33 * u, z=1.4, feira=1)
    c.cam(-0.2, 4.5, t=0, zoom=0.88)
    idade(c, "8 ANOS")
    T.pose(0.15, 0.55, "io", rs=42, re=50, ls=-42, le=-50, squash=1.0); T.pose(0.0, 0.01, squash=0.93)
    B.move(0.18, 0.55, c.x(0.55), c.fl - 0.6 * u)
    S.sfx(0.15, "stretch", 0.4); S.sfx(0.7, "clank", 0.35)
    c.t = 0.35
    a, b = c.fala("tiao", "Vó, por que isso pesa tanto?")
    T.face(a + 0.1, "worried")
    fim = b
    c.t = b + 0.02
    a, b = c.fala("vo", "É só a feira, meu filho!")
    V.face(a, "grin"); V.pose(a, 0.3, "back", ls=-25, le=95, rs=25, re=85)
    T.look(a, gx=0.8, gy=0.1); T.face(a + 0.4, "bored")
    t = 0.8                                   # tremidinha do esforço
    while t < b:
        d = 5 if int(t / 0.09) % 2 else -5
        B.move(t, 0.08, c.x(0.55) + d * 0.5, c.fl - 0.6 * u + d, ease="lin"); t += 0.09
    c.t = b + 0.08
    return c.fim(0.0)


NOMES = ("Ana", "Pedro", "Júlia", "Lucas", "Bia")
KGS = (200, 300, 500, 800, 1000)


def inscritos(k=1.0, mais=None):
    """5. a avó cochicha para quem está assistindo: cada inscrito é mais peso na barra"""
    c = Cena("ep5p_5_inscritos", "academia_avo", 2, "Cada inscrito pesa", k)
    S, u = c.S, c.u
    T = c.ator("tiao", 1.12, -1, 1.2, cara="worried", scale=0.9, pencil=0.0, rs=42, re=50, ls=-42, le=-50, hand_l="grip", hand_r="grip")
    V = c.ator("vo", -1.3, 1, 1.0, cara="smug", rs=62, re=108, ls=8, le=12)
    V.look(0, gx=0.0, gy=0.05, turn=-0.5)
    B = S.prop("barra", c.x(1.12), c.fl - 0.6 * u, z=1.4, feira=1, n=0.0, kg=100.0)
    c.cam(0.28, 5.4, t=0, zoom=0.97)
    idade(c, "8 ANOS", -1.0)
    ap = []                                   # instantes dos apertos
    bx = -0.62

    def botao(cv, t):
        d = min([t - q for q in ap if t >= q] or [9])
        f = 0.05 * u * max(0.0, 1 - d / 0.2)
        X, Y = c.x(bx), c.fl
        r = skia.Rect.MakeLTRB(X - 0.17 * u, Y - 0.52 * u, X + 0.17 * u, Y)
        cv.drawRoundRect(r, 12, 12, P_fill("#5B5367")); cv.drawRoundRect(r, 12, 12, P_line(0.022 * u))
        r = skia.Rect.MakeLTRB(X - 0.33 * u, Y - 0.68 * u + f, X + 0.33 * u, Y - 0.49 * u + f * 0.4)
        cv.drawRoundRect(r, 0.09 * u, 0.09 * u, P_fill("#E8303A")); cv.drawRoundRect(r, 0.09 * u, 0.09 * u, P_line(0.024 * u))
        ft = skia.Font(FONT, 0.095 * u); ft.setEmbolden(True); tx = "Inscrever-se"
        cv.drawString(tx, X - ft.measureText(tx) / 2, r.centerY() + 0.033 * u, ft, P_fill("#FFFFFF"))
        for i, q in enumerate(ap):            # nome de quem chegou, subindo
            e = t - q
            if 0 <= e < 1.1:
                a = int(255 * min(1, (1.1 - e) * 3)); ft = skia.Font(FONT, 0.13 * u); ft.setEmbolden(True)
                tx = "+1 " + NOMES[i % 5]; w = ft.measureText(tx) + 0.16 * u
                y = Y - (0.98 + 0.75 * e) * u; x = X + (0.06, -0.08, 0.12, -0.02, 0.05)[i % 5] * u
                r = skia.Rect.MakeXYWH(x - w / 2, y - 0.12 * u, w, 0.2 * u)
                cv.drawRoundRect(r, 0.1 * u, 0.1 * u, P_fill("#FFFDF5", a)); cv.drawRoundRect(r, 0.1 * u, 0.1 * u, P_line(0.018 * u, "#321A38", a=a))
                cv.drawString(tx, x - w / 2 + 0.08 * u, y + 0.03 * u, ft, P_fill("#E8303A", a))
    S.custom(botao, z=1.3)

    def aperta(t):
        i = len(ap); ap.append(t)
        V.pose(t - 0.14, 0.12, "in", rs=74, re=4, lean=4); V.pose(t + 0.05, 0.13, "out", rs=98, re=14, lean=0)
        S.sfx(t, "ding", 0.4); S.sfx(t + 0.04, "clank", 0.35)
        B.key(t, 0.01, n=float(i + 1), kg=float(KGS[i]))
        B.move(t, 0.12, c.x(1.12), c.fl - (0.6 - 0.035 * (i + 1)) * u, ease="out")
        T.pose(t, 0.12, "out", squash=1 - 0.035 * (i + 1)); T.face(t, "grit" if i < 3 else "shock")

    c.t = 0.05
    a, b = c.fala("vo", "Ei, você aí atrás da tela! A cada inscrito, ele pega mais peso!")
    V.pose(b - 0.25, 0.2, "back", rs=100, re=14); V.look(b - 0.2, gx=0.5, gy=0.4, turn=0.0)
    t0 = b + 0.1
    for q in (0.0, 0.42):
        aperta(t0 + q)
    c.t = t0 + 0.6
    a, b = c.fala("tiao", "Ei, vó! O que você tá fazendo?")
    T.look(a, gx=0.8, gy=0.1); aperta(a + 0.75); aperta(b - 0.1)
    c.t = b + 0.05
    a, b = c.fala("tiao", "Tá ficando muito pesado!")
    aperta(a + 0.8); T.face(a + 0.85, "shock")
    t = t0
    while t < b + 0.9:                        # tremedeira
        T.pose(t, 0.05, "lin", x=c.x(1.12) + (4 if int(t / 0.06) % 2 else -4)); t += 0.06
    c.t = b
    a, b = c.fala("vo", "Nada não, meu filho!")
    V.face(a, "joy"); V.pose(a, 0.2, "back", rs=25, re=85, ls=-25, le=95)
    c.t = b + 0.1
    if mais:
        return mais(c, T, V)
    return c.fim(0.0)


def escola(k=1.0, mais=None):
    """6. dez anos: ele salva o Davi na escola"""
    c = Cena("ep5p_6_escola", "corredor_escola", 6, "10 anos", k)
    S, u = c.S, c.u
    A = S.prop("armario", c.x(-1.25), c.fl + 0.01 * u, z=0.6, col="#E2574C")
    D = c.ator("davi", 0.28, -1, 1.1, cara="happy")
    L = c.ator("lara", 1.15, -1, 1.0, cara="happy")
    T = c.ator("tiao", 3.9, -1, 1.4, cara="happy")
    V = c.ator("vo", 2.95, -1, 0.8, cara="smug", visible=0.0, ls=35, le=90, rs=16, re=16)
    c.cam(0.1, 5.4, t=0, zoom=0.92)
    idade(c, "10 ANOS")
    A.move(0.0, 0.35, c.x(-1.25), c.fl + 0.01 * u, rot=7, ease="io")
    A.move(0.4, 0.8, c.x(-1.25), c.fl + 0.01 * u, rot=33, ease="in")
    S.sfx(0.05, "creak", 0.6)
    c.t = 0.1
    a, b = c.fala("lara", "Davi, cuidado!")
    L.face(a - 0.1, "shock"); c.susto(L, a)
    D.look(a + 0.3, gx=0.8, gy=-0.8); D.face(a + 0.4, "scared"); D.pose(a + 0.55, 0.2, "out", ls=165, le=60, rs=160, re=70, squash=0.9)
    T.face(a, "determined"); T.pose(a, 0.15, lean=14)
    T.pose(0.62, 0.62, "io", x=c.x(-0.36)); T.pose(1.0, 0.22, "out", rs=112, re=10, ls=122, le=6, lean=4)
    for i in range(4):
        T.pose(0.62 + i * 0.15, 0.15, "lin", walk=(i + 1) * 3.14)
    T.pose(1.24, 0.12, walk=0.0)
    S.sfx(0.62, "whoosh_up", 0.8); S.sfx(1.24, "boom", 0.6); S.sfx(1.24, "slap", 0.6)

    def rastro(cv, t):
        d = (t - 0.62) / 0.62
        if 0 < d < 1.5:
            x = T.get("x", min(t, 1.24)); al = int(170 * min(1, (1.5 - d) * 2))
            for j, h in enumerate((0.25, 0.5, 0.75, 1.0, 1.25)):
                cv.drawLine(x + (0.35 + 0.1 * (j % 2)) * u, c.fl - h * u, x + (1.15 + 0.2 * (j % 3)) * u * min(1, d * 2), c.fl - h * u, P_line(0.03 * u, "#FFFFFF", a=al))
    S.custom(rastro, z=1.3)
    T.pose(1.24, 0.08, "out", squash=0.9); T.pose(1.32, 0.25, "back", squash=1.0)
    c.t = max(b, 1.24) + 0.2
    D.pose(c.t - 0.2, 0.25, ls=-6, le=12, rs=14, re=14, squash=1.0); D.face(c.t - 0.2, "surprised"); L.face(c.t - 0.1, "surprised"); L.pose(c.t - 0.1, 0.3, ls=-6, le=12, rs=40, re=110)
    # empurra o armário de volta
    p = c.t - 0.05
    A.move(p, 0.4, c.x(-1.25), c.fl + 0.01 * u, rot=0, ease="in"); S.sfx(p + 0.4, "thud", 0.6)
    T.pose(p, 0.3, rs=92, re=2, ls=98, le=2, lean=8); T.pose(p + 0.5, 0.3, rs=16, re=14, ls=-6, le=12, lean=0)
    a, b = c.fala("davi", "Tião! Como você fez isso?")
    T.pose(b - 0.35, 0.18, facing=1.0)
    c.t = b
    a, b = c.fala("tiao", "Eu não sei!")
    T.face(a, "surprised"); T.pose(a, 0.25, "back", ls=-25, le=95, rs=25, re=85)
    if mais:
        return mais(c, T, D, L, V)
    # a avó espia da ponta do corredor, com o caderninho do treino
    c.t = b + 0.08
    V.key(b, 0, visible=1.0); V.pose(b, 0, x=c.x(2.35))
    K = S.prop("caderno", c.x(2.2), c.fl, z=0.9, visible=0.0, scale=1.25); K.attach(-1, V, "l", dy=-0.03 * u, blend=0); K.key(b, 0, visible=1.0)
    L.pose(b, 0, x=c.x(0.95))
    c.cam(0.85, 5.1, zoom=0.95, t=b + 0.02)
    a, b = c.fala("vo", "Dez anos de treino. Funcionou!")
    V.face(a, "smug"); V.face(b - 0.7, "grin"); V.pose(b - 0.7, 0.25, "back", rs=35, re=115, hand_r="fist")
    S.sfx(b - 0.1, "sting_up", 0.4)
    c.t = b + 0.5
    return c.fim(0.0)


# prévia 2: nasce, ganha carinho e só começa a treinar com 1 ano (as outras cenas ficam para o episódio)
CENAS = [nasceu, carinho, um_ano]
