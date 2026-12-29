"""Capítulo 4 · "O que sobe, puxa" (praça de dia, feira)."""
import math
import skia
from scene import Seq
from rig import P_line, P_fill
import props as PR
from seqs.c3_rua import tied_purse, sit_y

AW = (960.0, 2330.0)        # centro do toldo, em cima das estacas
AW_UNDER = 2400.0           # face de baixo do toldo
STAR_OFF = (300.0, 250.0)   # estrela pendurada no gancho, relativa ao toldo
TREE_K = 0.42               # escala aparente na ponta da árvore (lá no fundo)
TIP = (1600.0, 1462.0)      # ponta da árvore


def star_hook(S, awning, star, z, until=None):
    """Barbante do gancho do toldo até a estrela."""
    until = until if until is not None else {"t1": 1e9}

    def fn(c, t):
        if t >= until["t1"] or awning.get("visible", t) < 0.5 or star.get("visible", t) < 0.5:
            return
        ax, ay = awning.pos(t)
        sx, sy = star.pos(t)
        k = awning.get("scale", t)
        R = 0.3 * S.set.ppm * star.get("scale", t)
        hx, hy = sx - STAR_OFF[0] * k + STAR_OFF[0] * k, ay + 70 * k
        c.drawLine(hx, hy, sx, sy - R * 0.95, P_line(max(1.5, 3 * k), "#321A38"))
        c.drawCircle(hx, hy, 6 * k, P_line(max(1.5, 3 * k), "#8C8592"))
    return S.custom(fn, z=z)


def tree_tether(S, awning, t0, z):
    """A bainha do toldo enganchada na ponta da árvore."""
    def fn(c, t):
        if t < t0:
            return
        ax, ay = awning.pos(t)
        k = awning.get("scale", t)
        hx, hy = ax + 0.9 * S.set.ppm * k, ay + 80 * k
        p = skia.Path()
        p.moveTo(hx, hy)
        p.quadTo((hx + TIP[0]) / 2 + 20, (hy + TIP[1]) / 2 + 30, TIP[0] + 4, TIP[1] - 10)
        c.drawPath(p, P_line(5, "#321A38"))
        c.drawPath(p, P_line(2.5, "#F08A78"))
    return S.custom(fn, z=z)


def tree_spike(S, z=-9.5):
    """A haste da ponta da árvore (no render ela fica fina demais para ler)."""
    def fn(c, t):
        c.drawLine(1600, 1572, 1600, TIP[1], P_line(11, "#321A38"))
        c.drawLine(1600, 1572, 1600, TIP[1] + 2, P_line(6, "#C9C3C8"))
    return S.custom(fn, z=z)


def follow(items, t, dur, ax0, ay0, ax1, ay1, k1, arc=0.0, ease="io"):
    """Leva props grudados junto com o toldo (mesma curva, escala junto)."""
    for p in items:
        x, y = p.pos(t)
        k0 = p.get("scale", t)
        ox, oy = (x - ax0) / k0, (y - ay0) / k0
        p.move(t, dur, ax1 + ox * k1, ay1 + oy * k1, ease=ease, arc=arc)
        p.key(t, dur, ease, scale=k1)


def build(k=1.0):
    S = Seq("c4_feira", "praca_dia", 4, "O que sobe, puxa", k=k)
    st = S.set
    fl = st.floor_y
    u = st.ppm
    tree = S.layer("tree", (1600, 2938), z=-10)
    tree_spike(S)
    S.custom(lambda c, t: c.drawOval(skia.Rect.MakeXYWH(1450, 2925, 300, 30), P_fill("#321A38", 40)), z=-11)

    awning = S.prop("awning", AW[0], AW[1], z=2.5)
    star = S.prop("star", AW[0] + STAR_OFF[0], AW[1] + STAR_OFF[1], z=2.45, R=0.3, glow=0.0)
    star_hook(S, awning, star, z=2.44)
    cash = S.prop("cashbox", 1260, 2912 - 28, z=0.5)
    obag = S.prop("orange_bag", 1060, 2912 - 56, z=0.5)
    melon = S.prop("watermelon", 1520, fl - 88, z=0.6)

    C = S.actor("cida", x=1640, facing=1)
    C.z = 1.0
    C.face(0, "happy")
    T = S.actor("tiao", x=3500, facing=-1)
    T.z = 1.2
    T.arms(0, "rest", 0.01, ls=30, le=-10, hand_l="fist")
    purse = S.prop("purse", 0, 0, z=1.3)
    tied0 = tied_purse(S, T, purse, -1.0)

    # ---------------------------------------------------------------- 4.1 chegada
    S.cut(0, 1600, 2420, 3200)
    S.sfx(0.2, "crowd_murmur", 0.35)
    star.key(0.5, 1.2, "sine", glow=1.0)
    tw = T.walk(0.4, 2150, speed=1.2)
    S.t = 0.6
    S.say("narrador", "A feira. A barraca da Dona Cida. E lá, pendurada no toldo...", gap=0.2)
    S.cut(S.t - 0.2, AW[0] + STAR_OFF[0], AW[1] + STAR_OFF[1], 900)
    S.sfx(S.t, "sting_up", 0.4)
    S.say("narrador", "a estrela.", gap=0.6)
    S.t = max(S.t, tw + 0.3)
    t = S.t
    S.cut(t, 1900, 2780, 1500)
    T.look(t, gx=-0.6, gy=-0.6, head=-10)
    T.face(t + 0.1, "joy")
    C.face(t, "grin")
    C.arms(t + 0.2, "point_up", 0.3, rs=140)
    C.turn(t + 0.1, -1)
    _, t1 = S.say("cida", "Bonita, né? Hoje à noite ela vai lá pra cima, com você.", gap=0.2, at=t + 0.3)
    S.t = t1 + 0.3
    C.turn(S.t - 0.5, 1)
    C.arms(S.t - 0.4, "relax", 0.3)
    T.look(S.t - 0.4, gx=-0.9, gy=0.0, head=0)
    T.face(S.t - 0.3, "happy")
    S.say("tiao", "Uma dúzia de laranja, por favor.", gap=0.15)
    S.say("cida", "Uma dúzia: cinco reais.", gap=0.3)

    # ---------------------------------------------------------------- a moeda
    t = S.t
    S.cut(t, 1900, 2820, 1200)
    # puxa a carteira pelo barbante, tira uma moeda
    T.arms(t, "hold", 0.3)
    T.look(t, gx=0.0, gy=-0.8, head=-6)
    purse.key(t + 0.35, 0, visible=1.0)
    purse.place(t + 0.34, *T.rig.hand_world(T.snapshot(t + 0.34), "l"))
    purse.attach(t + 0.35, T, "l", dy=-4, blend=0.0)
    tied0.rng["t1"] = t + 0.35
    coin = S.prop("coin", 0, 0, z=1.4, visible=0.0)
    coin.key(t + 0.9, 0, visible=1.0)
    coin.attach(t + 0.9, T, "r", dy=-6, blend=0)
    S.sfx(t + 0.9, "tink", 0.3)
    T.look(t + 0.6, gx=0.3, gy=0.8, head=8)
    T.face(t + 0.8, "determined")
    S.t = t + 1.9
    # devolve a carteira ao barbante
    T.arms(S.t, "give", 0.3, ls=30, le=-10, hand_l="fist")
    tied_purse(S, T, purse, S.t + 0.1)
    # põe a moeda na mão dela
    t = S.t + 0.3
    C.arms(t, "offer", 0.3, rs=62, re=20)
    C.face(t, "happy")
    cx, cy = C.rig.hand_world(C.snapshot(t + 0.5), "r")
    coin.move(t + 0.3, 0.35, cx + 6, cy - 14, ease="io")
    T.pose(t + 0.3, 0.3, lean=10)
    S.cut(t + 0.3, (cx + 2000) / 2, cy - 60, 900)
    tr = t + 0.9
    T.pose(tr, 0.05, hand_r="open")
    S.hush(tr - 0.5, 0.8)
    coin.release(tr + 0.05, vy=-40, g=0.3, spin=300, stop_y=None, whoosh=False)
    S.sfx(tr + 0.05, "whoosh_up", 0.2)
    # ela pega no ar, rápida como um gato
    tc = tr + 0.45
    C.pose(tc - 0.1, 0.12, "out", rs=150, re=10, hand_r="grip")
    coin.attach(tc, C, "r", dy=-6, blend=0.04)
    S.sfx(tc, "slap", 0.5)
    C.face(tc, "smug")
    C.look(tc, gx=0.0, gy=-0.6, head=-6)
    T.face(tc + 0.1, "shock")
    T.pose(tc, 0.3, lean=0)
    S.t = tc + 0.5
    S.cut(S.t, 1700, 2620, 1000)
    C.look(S.t, gx=0.8, gy=0.0, head=0)
    S.say("cida", "Rá! Quarenta anos de feira, meu filho.", gap=0.25)
    # joga a moeda no caixa: ela pula de volta e sobe
    t = S.t
    C.turn(t, -1)
    C.pose(t + 0.2, 0.25, rs=110, re=30)
    C.pose(t + 0.45, 0.15, "out", rs=60, re=10)
    S.cut(t, 1350, 2620, 1300)
    coin.move(t + 0.55, 0.45, 1260, 2912 - 50, rot=0, ease="in", arc=120)
    S.sfx(t + 1.0, "clank", 0.5)
    ch = coin.release(t + 1.02, vx=20, vy=-300, g=0.62, spin=500,
                      stop_y=AW_UNDER + PR.HALF_H["coin"] * u, sfx=False)
    S.sfx(ch, "plim", 0.6)
    S.move(t + 1.0, 0.6, 1300, 2500, 1300)
    C.look(t + 1.1, gx=0.0, gy=-1.0, head=-14)
    C.face(t + 1.1, "surprised")
    C.blink(ch + 0.6)
    C.blink(ch + 0.9)
    C.face(ch + 0.7, "bored")
    S.t = ch + 1.4
    # entrega as laranjas
    t = S.t
    S.cut(t, 1850, 2800, 1500)
    C.look(t, gx=-0.4, gy=0.6, head=6)
    C.pose(t, 0.35, lean=25, rs=60, re=10)
    obag.attach(t + 0.35, C, "r", dy=60, blend=0.15)
    C.pose(t + 0.5, 0.4, lean=0, rs=70, re=15)
    C.turn(t + 0.6, 1)
    C.face(t + 0.6, "happy")
    T.arms(t + 0.9, "hold", 0.3, ls=30, le=-10, hand_l="fist")
    obag.attach(t + 1.2, T, "r", dy=55, blend=0.2)
    C.arms(t + 1.3, "relax", 0.3)
    T.arms(t + 1.4, "hug", 0.3, ls=30, le=-10, hand_l="fist")
    obag.attach(t + 1.4, T, "r", dx=-30, dy=30, blend=0.3)
    T.face(t + 1.5, "grit")
    S.t = t + 2.0
    S.say("narrador", "Ele segurou firme. Muito firme.", gap=0.3)

    # ---------------------------------------------------------------- 4.2 a melancia
    t = S.t
    S.cut(t, 1750, 2750, 1300)
    C.face(t, "grin")
    _, t1 = S.say("cida", "Agora segura essa melancia um minutinho pra mim.", gap=0.2, at=t)
    C.turn(t + 0.3, -1)
    C.pose(t + 0.6, 0.35, lean=45, ls=60, le=30, rs=60, re=30, hand_l="grip", hand_r="grip")
    melon.attach(t + 1.0, C, "r", dx=-40, dy=-30, blend=0.2)
    C.pose(t + 1.2, 0.5, lean=-5, ls=45, le=70, rs=40, re=75)
    C.face(t + 1.2, "grit")
    S.sfx(t + 1.1, "creak", 0.2)
    C.turn(t + 1.8, 1)
    S.t = max(t1 + 0.2, t + 2.2)
    t = S.t
    T.walk(t, 1980, speed=1.0)
    C.arms(t + 0.5, "give", 0.3, rs=60, re=30)
    melon.attach(t + 0.9, T, "r", dx=-70, dy=-40, blend=0.25)
    T.arms(t + 0.9, "hug", 0.3, ls=30, le=-10, hand_l="fist")
    C.arms(t + 1.2, "relax", 0.3)
    S.sfx(t + 1.0, "thud", 0.4)
    # cambaleia
    S.cut(t + 1.0, 2000, 2700, 1100)
    T.face(t + 1.1, "grit")
    for i in range(5):
        tt = t + 1.1 + i * 0.45
        T.pose(tt, 0.22, "io", lean=-12 if i % 2 else 10, squash=0.95, x=1980 + (14 if i % 2 else -14))
        T.pose(tt + 0.22, 0.22, "io", lean=0, squash=1.0)
        S.sfx(tt + 0.2, "step", 0.25)
    S.t = t + 3.5
    S.say("tiao", "Tá... tá tudo sob controle.", gap=0.3)

    # o apito: FIIIIII
    t = S.t
    S.cut(t, 1640, 2600, 900)
    C.turn(t, -1)
    C.look(t + 0.1, gx=-0.8, gy=0.0, head=0)
    C.arms(t + 0.2, "mouth", 0.3, rs=40, re=125)
    C.face(t + 0.4, "determined")
    S.hush(t + 0.3, 1.8)
    tw = t + 0.9
    C.pose(tw, 0.1, squash=1.04)
    C.key(tw, 0.05, mouth="o")
    S.sfx(tw, "whistle", 0.9)
    C.pose(tw + 1.0, 0.2, squash=1.0)
    S.cut(tw + 0.15, 2000, 2650, 1200)
    T.startle(tw + 0.12)
    T.arms(tw + 0.12, "panic", 0.1)
    T.pose(tw + 0.12, 0.08, hand_r="open", hand_l="open")
    T.face(tw + 0.12, "shock")
    T.jump(tw + 0.12, 0.3, up=0.2, down=0.2)
    # solta TUDO: sobem devagar
    tr = tw + 0.22
    mh = melon.release(tr, vy=-25, g=0.018, spin=20, stop_y=None, whoosh=False)
    obag.release(tr + 0.02, vx=-35, vy=-40, g=0.09, spin=-30, stop_y=None, whoosh=False)
    S.sfx(tr, "whoosh_up", 0.3)
    S.t = tw + 1.4
    # silêncio... sobem
    S.cut(S.t, 2000, 2500, 1300)
    T.look(S.t, gx=0.0, gy=-1.0, head=-16)
    T.face(S.t, "worried")
    C.look(S.t, gx=0.6, gy=-0.8, head=-10)
    C.turn(S.t, 1)
    C.arms(S.t, "relax", 0.2)
    C.face(S.t + 0.2, "shock")
    S.t += 1.6
    # Dona Cida agarra a melancia e é levantada
    t = S.t
    S.say("cida", "Deixa comigo!", gap=0.1, at=t)
    C.face(t, "determined")
    mx, my = melon.pos(t + 0.6)
    C.anticip(t + 0.2, 0.85, 0.12)
    C.key(t + 0.32, 0.3, "out", x=mx - 20, lift=max(0.0, min(0.5 * u, fl - (my + 0.95 * u))))
    C.arms(t + 0.32, "hug", 0.2)
    melon.attach(t + 0.62, C, "r", dx=-45, dy=-30, blend=0.05)
    S.sfx(t + 0.62, "fof", 0.5)
    # sobe com os pés pedalando
    tl = t + 0.65
    lift0 = C.get("lift", tl)
    C.key(tl, 1.8, "sine", lift=lift0 + 0.45 * u)
    for i in range(10):
        C.pose(tl + i * 0.18, 0.09, tilt=6 if i % 2 else -6, squash=1.02 if i % 2 else 0.98)
    S.move(tl, 1.8, mx, 2350, 1500, ease="sine")
    S.t = tl + 0.8
    S.say("cida", "Tiãããão!", gap=0.1)
    # Tião agarra os tornozelos
    t = S.t
    T.walk(t, mx + 30, speed=2.0)
    T.arms(t + 0.25, "up", 0.2)
    T.face(t + 0.3, "grit")
    T.key(t + 0.5, 0.4, "out", lift=0.12 * u)
    T.key(t + 0.9, 0.35, "back", lift=0.0)
    C.key(t + 0.5, 0.4, "io", lift=lift0 + 0.38 * u)
    T.pose(t + 1.0, 0.2, squash=0.92, lean=-8)
    S.sfx(t + 1.0, "thud", 0.4)
    S.cut(t + 0.5, mx, 2450, 1500)
    S.t = t + 1.5

    # ---------------------------------------------------------------- 4.3 A VIRADA
    t = S.t
    t_v = t
    t0, t1 = S.say("narrador", "E foi aí que o Tião descobriu uma coisa que ele não tinha previsto.", gap=0.3)
    S.cut(t0, mx, 2600, 1900)
    obag_t = t0 + 0.5
    # as laranjas chegam no toldo (foram puxadas pela moeda)
    obh_x, obh_y = obag.pos(obag_t)
    obag.move(obag_t, 2.2, 1380, AW_UNDER + PR.HALF_H["orange_bag"] * u, rot=170, ease="io", arc=60)
    S.sfx(obag_t + 2.2, "fof", 0.4)
    awning.key(obag_t + 2.2, 0.5, "back", bulge=0.25)
    S.cut(t1 - 1.2, 1100, 2550, 1500)
    t0, t1 = S.say("narrador", "O que ele solta não só sobe. Puxa.", gap=0.4)
    S.cut(t0, mx, 2450, 1100)
    t0, t1 = S.say("narrador", "E quanto mais coisa junta, mais forte puxa.", gap=0.3)
    S.cut(t0, 1250, 2500, 1600)
    t = t_v
    # a briga continua durante a narração
    for i in range(int((S.t - t) / 0.5)):
        tt = t + i * 0.5
        C.pose(tt, 0.25, tilt=5 if i % 2 else -5, lift=lift0 + (0.36 + 0.04 * (i % 2)) * u)
        T.pose(tt, 0.25, lean=-10 if i % 2 else -4, x=mx + 30 + (8 if i % 2 else -8))
    # Dona Cida solta e cai em cima dele: PUF
    t = S.t
    S.cut(t, mx, 2650, 1700)
    C.face(t, "shock")
    C.arms(t + 0.05, "panic", 0.1)
    C.key(t + 0.05, 0.3, "in", lift=0.0, x=mx + 10, tilt=0)
    S.sfx(t + 0.35, "thud", 0.9)
    S.sfx(t + 0.35, "fof", 0.6)
    T.key(t + 0.33, 0.06, "out", squash=0.62, lean=0)
    T.key(t + 0.39, 0, legs="sit", y=sit_y(S, "tiao", fl), squash=0.7)
    T.key(t + 0.6, 0.4, "back", squash=1.0)
    C.key(t + 0.35, 0, legs="sit", y=sit_y(S, "cida", fl - 0.2 * u))
    C.key(t + 0.35, 0.08, "out", squash=0.85)
    C.key(t + 0.43, 0.3, "back", squash=1.0)
    T.face(t + 0.4, "scared")
    T.arms(t + 0.4, "rest", 0.3, ls=30, le=-10, hand_l="fist")
    C.arms(t + 0.5, "relax", 0.3)
    # a melancia sobe e gruda no toldo, junto com a moeda
    mx2, my2 = melon.pos(t + 0.05)
    melon.release(t + 0.05, vy=-80, g=0.12, spin=30, stop_y=None, whoosh=False)
    tm = t + 0.9
    melon.move(tm, 1.8, 900, AW_UNDER + PR.HALF_H["watermelon"] * u, rot=180, ease="io", arc=90)
    S.cut(tm + 0.3, 1000, 2550, 1700)
    S.sfx(tm + 1.8, "thud", 0.6)
    awning.key(tm + 1.8, 0.6, "back", bulge=0.75)
    S.sfx(tm + 1.9, "creak", 0.5)
    S.t = tm + 2.6
    # "Dona Cida... o seu toldo..."
    t = S.t
    S.cut(t, mx - 100, 2900, 1300)
    T.look(t, gx=-0.5, gy=-0.8, head=-12)
    C.look(t + 0.2, gx=0.5, gy=0.3, head=4)
    C.face(t + 0.2, "annoyed")
    _, t1 = S.say("tiao", "Dona Cida... o seu toldo...", gap=0.3, at=t + 0.3)
    S.t = t1 + 0.2
    C.look(S.t, gx=-0.6, gy=-1.0, head=-14)
    C.face(S.t + 0.1, "shock")
    # as cordas arrebentam: o toldo sobe com tudo, levando a estrela
    t = S.t + 0.4
    S.cut(t - 0.3, 1000, 2400, 1700)
    S.hush(t - 0.3, 0.7)
    S.sfx(t, "creak", 0.6)
    S.sfx(t + 0.5, "twang", 0.6)
    S.sfx(t + 0.8, "twang", 0.6)
    awning.key(t, 0.3, "io", bulge=0.9)
    for i in range(4):
        awning.key(t + 0.1 * i, 0.05, rot=(-2 if i % 2 else 2))
    tl = t + 0.9
    stuck = [coin, obag, melon, star]
    dur = 4.2
    ax1, ay1 = TIP[0] - STAR_OFF[0] * TREE_K, TIP[1] - 70 - STAR_OFF[1] * TREE_K - 6
    follow(stuck, tl, dur, AW[0], AW[1], ax1, ay1, TREE_K, arc=380, ease="io")
    awning.move(tl, dur, ax1, ay1, rot=0, ease="io", arc=380)
    awning.key(tl, dur, "io", scale=TREE_K, bulge=0.6)
    S.sfx(tl, "whoosh_up", 0.7)
    S.move(tl, dur, 1560, 1700, 2000, ease="io")
    S.sfx(tl + dur, "fof", 0.5)
    tree_tether(S, awning, tl + dur - 0.05, z=2.43)
    # balança na ponta
    for i in range(4):
        awning.key(tl + dur + i * 0.35, 0.35, "sine", rot=(4 - i) * (1 if i % 2 else -1))
    S.t = tl + dur + 0.3
    S.cut(S.t, TIP[0], TIP[1] - 40, 1000)
    C.key(S.t, 0, legs="stand", y=fl, x=1720, facing=1)
    T.key(S.t, 0, legs="stand", y=fl, x=2080, facing=-1)
    S.t += 1.0
    t = S.t
    S.cut(t, 1600, 2700, 1600)
    C.face(t, "shock")
    C.look(t, gx=0.0, gy=-1.0, head=-16)
    T.look(t, gx=0.0, gy=-1.0, head=-16)
    T.face(t, "scared")
    C.arms(t + 0.2, "panic", 0.2)
    _, t1 = S.say("cida", "A estrela!", gap=0.4, at=t + 0.3)
    S.t = t1 + 0.5
    S.cut(S.t, 1600, 2400, 3200)
    S.move(S.t + 2.0, 5.0, 1600, 1550, 1500, ease="io")
    S.say("narrador", "A festa era às oito. E a estrela estava presa lá em cima, num toldo de feira, onde ninguém alcançava.", gap=0.6)
    S.end(0.6)
    S.fade_out = 0.6
    return S


# ======================================================================= tentativas da tarde
def snagged(S, z=2.5, lit=False):
    """Toldo enganchado na ponta da árvore, com moeda, laranjas, melancia e a estrela."""
    u = S.set.ppm
    k = TREE_K
    ax, ay = TIP[0] - STAR_OFF[0] * k, TIP[1] - 70 - STAR_OFF[1] * k - 6
    aw = S.prop("awning", ax, ay, z=z, scale=k, bulge=0.6)
    items = {
        "coin": S.prop("coin", ax + (1262 - AW[0]) * k, ay + (AW_UNDER + 10 - AW[1]) * k, z=z - 0.02, scale=k),
        "obag": S.prop("orange_bag", ax + (1380 - AW[0]) * k, ay + (AW_UNDER + 60 - AW[1]) * k, rot=170, z=z - 0.02, scale=k),
        "melon": S.prop("watermelon", ax + (900 - AW[0]) * k, ay + (AW_UNDER + 88 - AW[1]) * k, rot=180, z=z - 0.02, scale=k),
    }
    star = S.prop("star", TIP[0], ay + STAR_OFF[1] * k, z=z - 0.05, scale=k, R=0.3, glow=0.6 if lit else 0.0)
    star_hook(S, aw, star, z=z - 0.06)
    tree_tether(S, aw, -1, z=z - 0.07)
    return aw, star, items


def dusk(S, t0, dur, frm=0.0, to=1.0):
    """Tinta de entardecer sobre a tela (0 = dia, 1 = fim de tarde)."""
    def level(t):
        if t <= t0:
            return frm
        if t >= t0 + dur:
            return to
        x = (t - t0) / dur
        x = x * x * (3 - 2 * x)
        return frm + (to - frm) * x

    def fn(c, t):
        v = level(t)
        if v <= 0.01:
            return
        p = skia.Paint(Color=skia.Color4f(1.0, 0.62, 0.45, 0.28 * v))
        p.setBlendMode(skia.BlendMode.kMultiply)
        c.drawPaint(p)
        p2 = skia.Paint(Color=skia.Color4f(0.55, 0.35, 0.62, 0.22 * v * v))
        p2.setBlendMode(skia.BlendMode.kMultiply)
        c.drawPaint(p2)
    return S.custom(fn, screen=True)


def build_tarde(k=1.0):
    S = Seq("c4_tarde", "praca_dia", 4, "Tentaram de tudo", k=k)
    st = S.set
    fl = st.floor_y
    u = st.ppm
    S.layer("tree", (1600, 2938), z=-10)
    tree_spike(S)
    aw, star, items = snagged(S)
    C = S.actor("cida", x=1250, facing=1)
    C.z = 1.0
    T = S.actor("tiao", x=1900, facing=-1)
    T.z = 1.2
    T.arms(0, "rest", 0.01, ls=30, le=-10, hand_l="fist")
    purse = S.prop("purse", 0, 0, z=1.3)
    tied_purse(S, T, purse, -1.0)

    S.cut(0, 1600, 1700, 1800)
    S.move(0.3, 3.0, 1600, 2500, 3200, ease="io")
    S.t = 0.5
    S.say("narrador", "Durante a tarde inteira, eles tentaram de tudo.", gap=0.4)

    # ------------------------------------------------ 1. a escada
    t = S.t
    TB = 2938.0
    kd = 168.0 / u
    lad = S.prop("ladder", 1600, TB, z=0.9, h=3.0, depth=u / 168.0 * st.D - st.D, visible=0.0)
    lad.key(t, 0, visible=1.0)
    C.key(t, 0, x=1600, y=TB - 2.5 * 168.0, scale=kd, legs="stand")
    C.arms(t, "reach_up", 0.01, ls=150, le=10)
    C.face(t, "grit")
    T.key(t, 0, x=1850)
    T.look(t, gx=-0.4, gy=-1.0, head=-14)
    T.face(t, "worried")
    S.cut(t, 1600, 2450, 1600)
    for i in range(4):
        C.pose(t + 0.2 + i * 0.35, 0.17, rs=172 + (8 if i % 2 else -8), squash=1.04 if i % 2 else 1.0)
        lad.key(t + 0.2 + i * 0.35, 0.17, rot=(1.5 if i % 2 else -1.5))
    S.sfx(t + 0.3, "creak", 0.5)
    S.t = t + 0.6
    S.say("narrador", "A escada da Dona Cida: três metros.", gap=0.3)
    S.cut(S.t, 1600, 2500, 1500)
    S.move(S.t + 0.2, 1.8, 1600, 1700, 1500, ease="io")
    t_topo = S.t + 2.0
    S.say("narrador", "A árvore: doze.", gap=0.3)
    S.sfx(S.t - 0.6, "toim", 0.4)
    S.t += 0.6
    S.move(t_topo, max(0.5, S.t + 2.0 - t_topo), 1600, 1660, 1300, ease="lin")   # zoom lento no toldo

    # ------------------------------------------------ 2. o tênis
    t = S.t
    lad.key(t, 0, visible=0.0)
    C.key(t, 0, x=1300, y=fl, scale=1.0)
    C.arms(t, "relax", 0.01)
    C.face(t, "bored")
    C.look(t, gx=0.0, gy=-1.0, head=-12)
    S.cut(t, 1850, 2900, 1300)
    T.face(t, "determined")
    T.look(t, gx=0.3, gy=0.8, head=10)
    T.pose(t + 0.2, 0.35, lean=40, rs=60, re=10)
    shoe = S.prop("sneaker", 0, 0, z=1.4, visible=0.0)
    shoe.key(t + 0.55, 0, visible=1.0)
    shoe.attach(t + 0.55, T, "r", dy=-6, blend=0)
    T.key(t + 0.55, 0, feet="sock")
    T.pose(t + 0.7, 0.35, lean=0, rs=140, re=60)
    T.look(t + 0.8, gx=-0.3, gy=-1.0, head=-14)
    tt = t + 1.4
    T.pose(tt, 0.12, "out", rs=205, re=-10, lean=-10)
    T.pose(tt + 0.08, 0.05, hand_r="open")
    shoe.release(tt + 0.1, vx=-120, vy=-900, spin=-700, stop_y=None)
    S.move(tt + 0.1, 0.9, 1750, 1900, 1300, ease="out")
    S.t = tt + 1.1
    S.cut(S.t, 1600, 1500, 1100)
    S.t += 0.4
    S.say("narrador", "O tênis do Tião passou direto. E continua subindo até hoje.", gap=0.3)
    S.cut(S.t - 1.5, 1870, 2950, 1300)   # corpo inteiro, de meia
    T.look(S.t - 1.4, gx=0.0, gy=0.9, head=12)
    T.face(S.t - 1.3, "sad")
    S.t += 0.3

    # ------------------------------------------------ 2b. a escada de novo (agora no chão da praça)
    t = S.t
    T.face(t, "neutral")
    T.key(t, 0, feet="sock")
    T.look(t, gx=0.8, gy=0.0, head=0)
    C.key(t, 0, x=1500)
    C.turn(t, 1)
    C.face(t, "determined")
    C.look(t, gx=0.5, gy=-0.6, head=-6)
    lad2 = S.prop("ladder", 2035, fl, z=1.1, h=3.0, visible=0.0)
    lad2.key(t, 0, visible=1.0)
    T.key(t, 0, x=1900)
    T.turn(t, 1)
    T.arms(t, "reach", 0.01, rs=95, re=0, ls=30, le=-10, hand_l="fist")
    S.cut(t, 1850, 2550, 1700)
    S.say("cida", "Segura firme, Tião, que agora eu subo.", gap=0.2, at=t + 0.2)
    # coceira no nariz
    tt = t + 2.6
    T.face(tt, "worried")
    T.key(tt, 0.2, lid=0.5)
    S.frame(tt, T, 950, dx=60)
    T.pose(tt + 0.5, 0.25, rs=150, re=150, hand_r="open")
    S.sfx(tt + 0.55, "whoosh_up", 0.25)
    lad2.release(tt + 0.55, vy=-30, spin=0, stop_y=None)
    T.key(tt + 0.7, 0.2, lid=0.0)
    S.cut(tt + 1.2, 1850, 2300, 2400)
    S.move(tt + 1.3, 1.5, 1850, 1500, 2400, ease="io")
    T.look(tt + 1.4, gx=0.2, gy=-1.0, head=-16)
    T.face(tt + 1.4, "shock")
    T.pose(tt + 1.4, 0.3, rs=40, re=10)
    C.look(tt + 1.5, gx=0.2, gy=-1.0, head=-16)
    C.face(tt + 1.5, "shock")
    S.t = tt + 3.0
    S.cut(S.t, 1600, 2650, 1300)
    S.say("cida", "...Minha escada.", gap=0.4)
    S.say("narrador", "Era a única escada da feira.", gap=0.5)

    # ------------------------------------------------ 3. a laranja da Dona Cida
    t = S.t
    S.cut(t, 1350, 2700, 1300)
    T.pose(t, 0.3, lean=0, head_rot=0)
    T.look(t, gx=-0.8, gy=0.0, head=0)
    T.face(t, "neutral")
    orng = S.prop("orange", 0, 0, z=1.3)
    orng.attach(0, C, "r", dy=-4, blend=0)
    C.turn(t, 1)
    C.face(t, "determined")
    C.look(t, gx=0.2, gy=-1.0, head=-12)
    S.say("cida", "Deixa comigo. Quarenta anos de feira.", gap=0.1, at=t + 0.1)
    C.pose(t + 1.6, 0.3, rs=-20, re=40, lean=8)
    tt = t + 2.2
    C.pose(tt, 0.12, "out", rs=190, re=-10, lean=-6)
    C.pose(tt + 0.08, 0.05, hand_r="open")
    hx, hy = C.rig.hand_world(C.snapshot(tt + 0.1), "r")
    # ela é quem solta: sobe, para e cai de volta, na cabeça dela
    orng.place(tt + 0.1, hx, hy)
    ttop = 0.85
    orng.move(tt + 0.1, ttop, hx + 20, hy - 1100, rot=200, ease="out")
    S.sfx(tt + 0.1, "whoosh_up", 0.3)
    hdx, hdy = C.rig.head_world(C.snapshot(tt + 2.0))
    hr = C.rig.head_radius_px(C.snapshot(tt + 2.0))
    tb = tt + 0.1 + ttop
    orng.move(tb + 0.15, 0.75, hdx, hdy - hr * 1.2, rot=420, ease="in")
    S.sfx(tb + 0.9, "toim", 0.8)
    orng.move(tb + 0.9, 0.5, hdx + 260, fl - 0.05 * u, rot=700, ease="out", arc=180)
    S.sfx(tb + 1.4, "tok", 0.3)
    S.move(tt + 0.1, 0.8, 1350, 2300, 1300, ease="out")
    S.move(tb + 0.1, 0.7, 1350, 2700, 1300, ease="in")
    C.look(tt + 0.5, gx=0.2, gy=-1.0, head=-16)
    C.face(tb + 0.9, "shock")
    C.key(tb + 0.9, 0.06, "out", squash=0.9)
    C.key(tb + 0.96, 0.3, "back", squash=1.0)
    C.key(tb + 0.95, 0.1, lid=0.6)
    S.t = tb + 1.3
    S.say("cida", "Ai.", gap=0.3)
    S.cut(S.t, 1620, 2700, 1500)
    T.face(S.t, "grin")
    T.arms(S.t, "fists", 0.2, ls=30, le=-10, hand_l="fist")
    S.say("narrador", "A laranja da Dona Cida desceu. Do jeito normal. Na cabeça dela.", gap=0.4)
    T.face(S.t - 1.2, "neutral")
    T.arms(S.t - 1.2, "rest", 0.3, ls=30, le=-10, hand_l="fist")
    C.key(S.t - 1.5, 0.3, lid=0.0)

    # ------------------------------------------------ 4. os bombeiros
    t = S.t
    S.cut(t, 1450, 2750, 1150)
    cph = S.prop("phone", 0, 0, z=1.9, visible=0.0)
    cph.key(t + 0.3, 0, visible=1.0)
    cph.attach(t + 0.3, C, "r", dy=6, blend=0)
    C.arms(t + 0.2, "phone", 0.3)
    C.look(t + 0.2, gx=0.5, gy=-0.2, head=0)
    C.face(t + 0.4, "neutral")
    S.sfx(t + 0.5, "tok", 0.2)
    S.t = t + 0.9
    S.say("cida", "Alô? Bombeiros? Tem uma estrela presa na árvore da praça.", gap=0.9)
    C.look(S.t - 0.7, gx=0.2, gy=-1.0, head=-10)
    C.face(S.t - 0.5, "annoyed")
    S.cut(S.t - 0.3, 1330, 2620, 850)
    S.say("cida", "Não, moço. Não é um gato.", gap=0.6)
    S.sfx(S.t - 0.4, "tok", 0.25)
    C.arms(S.t - 0.4, "relax", 0.3)
    cph.key(S.t - 0.2, 0, visible=0.0)
    t = S.t
    S.cut(t, 1600, 2700, 1500)
    C.turn(t, 1)
    C.look(t + 0.1, gx=0.8, gy=0.0, head=0)
    T.look(t + 0.1, gx=-0.8, gy=0.0, head=0)
    S.say("cida", "Eles só sobem pra buscar gato.", gap=0.6, at=t + 0.3)
    S.t = max(S.t, t + 2.4)
    T.face(S.t - 0.8, "sad")

    # ------------------------------------------------ a tarde vai embora
    t = S.t
    dusk(S, t, 6.0)
    S.cut(t, 1600, 2300, 3200)
    T.walk(t + 0.3, 2100, speed=0.8)
    T.face(t + 0.5, "sad")
    T.look(t + 0.5, gx=0.0, gy=-0.9, head=-10)
    C.face(t + 0.4, "sad")
    S.t = t + 0.8
    S.say("narrador", "E a tarde foi embora.", gap=0.6)
    t = S.t
    S.cut(t, 1700, 2800, 1300)
    C.walk(t, 1720, speed=1.0)
    C.turn(t + 1.4, 1)
    C.face(t + 1.2, "happy")
    C.arms(t + 1.6, "offer", 0.3, rs=60)
    _, t1 = S.say("cida", "Vai pra casa, Tião. Às oito a gente dá um jeito.", gap=0.3, at=t + 1.5)
    T.turn(t + 1.0, -1)
    T.look(t + 1.2, gx=-0.8, gy=0.0, head=0)
    S.t = t1 + 0.4
    T.face(S.t, "sad")
    T.turn(S.t + 0.2, 1)
    T.walk(S.t + 0.4, 3600, speed=0.8)
    S.cut(S.t + 0.4, 1600, 2400, 3200)
    S.t += 4.0
    S.end(0.5)
    S.fade_out = 0.8
    return S


# ======================================================================= em casa, ao entardecer
def build_casa(k=1.0):
    S = Seq("c4_casa", "sala", 4, "A porta aberta", k=k, music=5)
    st = S.set
    ce, fl = st.ceil_y, st.floor_y
    u = st.ppm
    import random
    dusk(S, -1, 0.1, 0.55, 0.55)
    # o museu do teto (continuidade com o capítulo 2)
    rng = random.Random(8)
    kinds = [("book", {"col": "#F08A78"}), ("cushion", {"col": "#FFC94A"}), ("teddy", {}), ("book", {"col": "#3FB8AC"}),
             ("sock", {}), ("cushion", {"col": "#F08A78"}), ("ball", {}), ("book", {"col": "#B5E0DA"}),
             ("sneaker", {}), ("teddy", {}), ("remote", {}), ("cushion", {"col": "#3FB8AC"})]
    museum = []
    for i, (kd, kw) in enumerate(kinds):
        x = 300 + i * 230 + rng.uniform(-40, 40)
        museum.append(S.prop(kd, x, ce + PR.HALF_H.get(kd, 0.1) * u, rot=180 + rng.uniform(-25, 25), z=0.3, **kw))
    DX, DY, DD = 2586, 1392, 1.37
    door = S.prop("door", DX, DY, z=-0.5, depth=DD, open=0.0, w=0.98, h=2.06, col="#3FB8AC")
    kd = st.ppm_at(DD) / st.ppm
    B = S.actor("bia", x=680, y=1517, facing=1)
    B.z = 0.9
    phone = S.prop("phone", 0, 0, z=1.9)
    phone.attach(0, B, "r", dy=6, blend=0)
    B.arms(0, "phone", 0.01)
    B.face(0, "bored")
    B.look(0, gx=0.4, gy=0.7, head=10)
    T = S.actor("tiao", x=DX, y=DY, scale=kd, facing=-1, visible=0.0)
    T.z = 1.0

    S.wide(0)
    S.t = 0.6
    # Tião chega
    t = S.t
    door.key(t, 0.35, "out", open=1.0)
    S.sfx(t, "door", 0.6)
    T.key(t + 0.3, 0, visible=1.0)
    T.face(t + 0.3, "sad")
    T.key(t + 0.5, 1.0, "io", x=2200, y=fl, scale=1.0)
    door.key(t + 1.6, 0.4, open=0.0)
    S.sfx(t + 1.9, "door", 0.4)
    B.look(t + 0.6, gx=0.8, gy=0.0, head=0)
    t = T.walk(t + 1.5, 1500, speed=0.8)
    S.cut(t - 0.5, 1250, 1100, 1700)
    S.t = t
    S.say("bia", "E aí? Colocou a estrela?", gap=0.3)
    T.look(S.t - 0.2, gx=-0.8, gy=0.0)
    _, t1 = S.say("tiao", "Tá presa num toldo de feira. No alto da árvore.", gap=0.6)
    S.cut(S.t - 3.0, 1500, 1000, 1000)
    S.cut(S.t - 0.3, 760, 1000, 1000)
    B.blink(S.t)
    B.face(S.t + 0.2, "neutral")
    S.say("bia", "Normal.", gap=0.5)
    # ele senta no sofá
    t = S.t
    S.cut(t, 1100, 1100, 1700)
    T.turn(t, -1)
    t2 = T.walk(t + 0.1, 1240, speed=0.8)
    T.anticip(t2, 0.9)
    T.key(t2 + 0.12, 0.35, "out", y=sit_y(S, "tiao", 1410), legs="sit")
    T.turn(t2 + 0.1, 1)
    S.sfx(t2 + 0.4, "fof", 0.4)
    T.look(t2 + 0.5, gx=0.0, gy=0.6, head=12)
    S.t = t2 + 1.0
    S.say("tiao", "Eu não vou.", gap=0.5)
    # Bia guarda o celular
    t = S.t
    B.arms(t, "relax", 0.3)
    phone.key(t + 0.3, 0, visible=0.0)
    B.look(t, gx=-0.8, gy=0.3, head=6)
    B.face(t + 0.2, "annoyed")
    S.cut(t, 1100, 1050, 1300)
    _, t1 = S.say("bia", "Vai sim. Tá escrito no cartaz: Estrela, Tião.", gap=0.3, at=t + 0.4)
    B.arms(t + 1.4, "point", 0.3, rs=95)
    S.t = t1 + 0.3
    S.say("bia", "E eu vou junto. Alguém tem que filmar.", gap=0.4)
    B.arms(S.t - 1.0, "relax", 0.3)
    T.look(S.t - 0.8, gx=0.8, gy=-0.1, head=0)
    T.face(S.t - 0.6, "happy")
    # levanta; Bia abre a porta pra arejar
    t = S.t
    T.anticip(t, 0.9)
    T.key(t + 0.12, 0.35, "out", y=fl, legs="stand")
    S.cut(t, 1900, 1050, 2400)
    tb = B.walk(t + 0.2, 2350, speed=1.2)
    T.walk(t + 0.6, 2050, speed=1.1)
    B.face(tb - 0.5, "annoyed")
    S.say("bia", "Credo, que abafado. Vou deixar a porta aberta pra arejar.", gap=0.2, at=tb - 0.6)
    door.key(tb + 0.6, 0.35, "out", open=1.0)
    S.sfx(tb + 0.6, "door", 0.6)
    B.pose(tb + 0.4, 0.3, rs=70, re=20)
    B.arms(tb + 1.0, "relax", 0.3)
    S.t = max(S.t, tb + 1.4)
    # saem pela porta (encolhem para a profundidade da porta)
    t = S.t
    for A, dt in ((B, 0.0), (T, 0.5)):
        A.walk(t + dt, DX, speed=1.2)
        A.key(t + dt + 0.4, 0.9, "io", y=DY, scale=kd)
        A.key(t + dt + 1.4, 0, visible=0.0)
    S.t = t + 2.4
    # a porta fica aberta. Uma brisa. As coisas do teto se mexem.
    t = S.t
    S.cut(t, 1600, 700, 2400)
    S.hush(t - 0.2, 2.0)
    S.sfx(t + 0.3, "whoosh_down", 0.25)
    for i, p in enumerate(museum):
        x0, y0 = p.pos(t)
        p.move(t + 0.5 + i * 0.05, 3.5, x0 + 60 + i * 12, y0, rot=180 + (8 if i % 2 else -8), ease="sine")
    S.move(t + 0.4, 4.0, 2300, 900, 1600, ease="io")
    S.t = t + 1.0
    S.say("narrador", "Detalhe importante: a porta ficou aberta.", gap=1.0)
    S.end(0.6)
    S.fade_out = 0.6
    return S


# ======================================================================= a porta aberta, vista da rua
def build_saida(k=1.0):
    """As coisas do teto saem pela porta e o vento leva tudo para a praça."""
    import random
    S = Seq("c4_saida", "rua", 4, "O vento da tarde", k=k, music=5)
    st = S.set
    dusk(S, -1, 0.1, 0.6, 0.6)
    # vão da porta e marquise (medidos no cenário renderizado)
    X0, X1, Y0, Y1 = 2070.0, 2300.0, 1990.0, 2520.0
    MQ_Y, MQ_R = 1880.0, 2565.0
    kd = 0.64

    def door_open(c, t):
        c.drawRect(skia.Rect.MakeLTRB(X0, Y0, X1, Y1), P_fill("#4A3550"))
        c.drawRect(skia.Rect.MakeLTRB(X0, Y0 + 300, X1, Y1), P_fill("#6B4A5C"))
        # folha da porta aberta para dentro: uma faixa estreita encostada no batente
        leaf = skia.Rect.MakeLTRB(X0, Y0 - 4, X0 + 46, Y1 + 4)
        c.drawRect(leaf, P_fill("#3FB8AC"))
        c.drawRect(leaf, P_line(5, "#321A38"))
    S.custom(door_open, z=-4)
    S.custom(sky_clouds_dusk(st), z=-5)

    rnd = random.Random(5)
    kinds = [("clock", {}), ("pillow", {}), ("shirt", {}), ("sock", {}), ("remote", {}),
             ("cushion", {"col": "#3FB8AC"}), ("sneaker", {}), ("teddy", {}), ("book", {"col": "#F08A78"})]
    S.cut(0, 2250, 2150, 1500)
    S.t = 0.8
    S.sfx(0.3, "whoosh_down", 0.25)
    t0 = 1.0
    last = t0
    for i, (kd_, kw) in enumerate(kinds):
        ti = t0 + i * 0.75
        p = S.prop(kd_, (X0 + X1) / 2 + rnd.uniform(-50, 50), Y0 + 40, rot=180 + rnd.uniform(-20, 20),
                   z=1.0 + i * 0.01, scale=kd, visible=0.0)
        p.key(ti, 0, visible=1.0)
        # sai rente ao batente e bate na marquise
        p.move(ti, 0.35, p.pos(ti)[0] + 40, MQ_Y + PR.HALF_H.get(kd_, 0.1) * 400 * kd, rot=180, ease="out")
        S.sfx(ti + 0.35, "tok", 0.15)
        # o vento empurra por baixo da marquise até a beirada
        p.move(ti + 0.4, 1.1, MQ_R + 40, MQ_Y + PR.HALF_H.get(kd_, 0.1) * 400 * kd, rot=180 + rnd.uniform(-30, 30), ease="in")
        # e lá vai, para o céu, na direção da praça
        p.move(ti + 1.5, 3.6, -300 + rnd.uniform(-100, 200), 300 + rnd.uniform(-150, 250),
               rot=rnd.uniform(-200, 200), ease="in", arc=rnd.uniform(-250, -80))
        p.key(ti + 1.5, 3.6, "in", scale=kd * 0.7)
        S.sfx(ti + 1.5, "whoosh_up", 0.12)
        last = ti + 5.1
    S.say("narrador", "Pela porta aberta, uma coisa de cada vez...", gap=0.5, at=1.6)
    S.move(4.0, 3.0, 2350, 1900, 1700, ease="io")
    _, t1 = S.say("narrador", "...o vento da tarde levou tudo.", gap=0.3, at=6.0)
    S.cut(8.6, 1700, 1500, 3000)
    S.move(8.7, 4.5, 1300, 1000, 2600, ease="io")
    S.say("narrador", "Direto pra praça.", gap=0.3, at=10.6)
    S.t = 12.3
    S.end(0.4)
    S.fade_out = 0.6
    return S


def sky_clouds_dusk(st):
    from seqs.c2_cozinha import sky_clouds
    return sky_clouds(st, n=4, seed=9)
