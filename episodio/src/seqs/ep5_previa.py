"""Prévia curta. EP05 · "E se a sua avó estivesse te treinando há 10 anos sem você saber?" · do nascimento aos 10 anos."""
import skia
from rig import P_fill, P_line, C
from scene import FONT, W
from seqs.ep2_base import Cena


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


def nasceu(k=1.0):
    """1. recém-nascido, na casa de madeira da avó"""
    c = Cena("ep5p_1_nasceu", "casa_avo", 2, "Recém-nascido", k)
    S, u = c.S, c.u
    V = c.ator("vo", -0.72, 1, 1.0, cara="happy", rs=16, re=16)
    V.look(0, gx=0.6, gy=0.6, head=8)
    S.prop("cushion", c.x(0.66), c.fl - 0.06 * u, z=0.9, scale=1.25, sy=0.5)
    N = c.ator("tiao_bebe", 0.66, -1, 1.1, cara="happy", y=c.fl - 0.02 * u, legs="sit", outfit="pajama", lt=-4, lk=-8, rt=-10, rk=-10, rs=35, re=40, ls=30, le=30)
    N.look(0, gx=0.5, gy=-0.6, head=-5)
    P = S.prop("chupeta", c.x(-0.4), c.fl - 0.5 * u, z=1.6, scale=1.5); P.attach(-1, V, "r", blend=0)
    c.cam(0.0, 4.3, t=0, zoom=0.86)
    idade(c, "RECÉM-NASCIDO", 0.3)
    c.t = 0.15
    a, b = c.n("E se a sua avó estivesse te treinando há dez anos, sem você saber?")
    for i in range(5):
        N.pose(0.6 + i * 0.8, 0.35, rs=60, ls=55); N.pose(1.0 + i * 0.8, 0.35, rs=30, ls=30)
    c.t = b + 0.02
    a, b = c.fala("vo", "Nasceu! Então vamos começar o treino.")
    V.jump(a, h=0.12); V.face(a, "grin")
    V.face(a + 1.0, "determined"); V.pose(a + 1.0, 0.3, "back", rs=70, re=60)
    N.pose(b - 0.45, 0.16, "out", rs=100, re=6, head_rot=0)
    N.look(b - 0.45, gx=0.9, gy=0.0)
    h = arremessa(c, P, b - 0.4, V, N)
    N.face(h, "joy"); S.sfx(h + 0.06, "plim", 0.6); N.pose(h + 0.05, 0.2, "back", rs=130, re=6)
    V.face(h + 0.1, "surprised"); V.face(h + 0.55, "grin")
    c.t = h + 0.85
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


def inscritos(k=1.0):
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
    return c.fim(0.0)


def escola(k=1.0):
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


# prévia curta (25 s): bebê, reflexo e a piada dos inscritos; corrida, força e escola ficam para o episódio
CENAS = [nasceu, reflexo, inscritos]
