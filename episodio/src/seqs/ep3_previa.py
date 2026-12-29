"""EP03 · "E se você pudesse PARAR o tempo?" · prévia: seis lugares, o tempo parando e o Tião andando sozinho."""
from seqs.ep2_base import Cena

INF = 1e9


def tiao(c, x, facing=1, z=2.0, cara="neutral", mao="r", **pose):
    """o Tião nunca para; o relógio vai na mão dele"""
    T = c.ator("tiao", x, facing, z, cara=cara, **pose)
    T.livre = True
    R = c.S.prop("relogio", 0, 0, z=z + 0.02, scale=1.25, hora=20.0, glow=0.0, aperta=0.0)
    R.livre = True
    R.attach(-1.0, T, mao, dy=0.02 * c.u, blend=0.0)
    return T, R


def aperta(c, R, t):
    R.key(t, 0.06, "out", aperta=1.0); R.key(t + 0.2, 0.1, "io", aperta=0.0)
    R.key(t, 0.12, "out", glow=1.0); R.key(t + 0.5, 0.8, "io", glow=0.25)


def silencio(c, t0, t1):
    c.S.hush(t0, max(0.1, t1 - t0))
    t = t0 + 0.3
    while t < t1:
        c.S.sfx(t, "vazio", 0.45)
        t += 6.5


def passos(c, t0, t1):
    t = t0 + 0.2
    while t < t1:
        c.S.sfx(t, "step", 0.35)
        t += 0.33


def pombos(c, lista, t0=0.0):
    for x, y, d, vx in lista:
        px, py = c.st.at(x, y, d)
        q = c.S.prop("pigeon", px, py, z=-0.5, depth=d, fly=1.0, sx=1.0 if vx > 0 else -1.0)
        q.move(t0, 12.0, px + vx * 12 * c.u, py - 0.6 * c.u, ease="lin")


def quarto(k=1.0):
    """1. o quarto do Tião: o relógio"""
    c = Cena("ep3p_1_quarto", "quarto_tiao", 2, "O relógio", k)
    T, R = tiao(c, 0.0, 1, cara="surprised", rs=58, re=72, ls=20, le=60, hand_r="grip")
    T.look(0, gx=0.6, gy=0.25, head=5)
    c.cam(0.25, 5.6, zoom=0.72, t=0)
    R.key(0.3, 1.2, "sine", glow=1.0); R.key(1.6, 1.0, "sine", glow=0.45)
    R.key(0, 4.5, "lin", hora=200.0)
    for i in range(6):
        c.S.sfx(0.3 + i * 0.5, "tik", 0.5)
    c.t = 0.7
    a, b = c.n("E se você pudesse parar o tempo?")
    T.face(b - 0.5, "grin")
    c.t = b + 0.45
    return c.fim(0.0)


def parque(k=1.0, mais=False):
    """2. o parquinho: a bola, o clique e o mundo parado"""
    c = Cena("ep3p_2_parque", "parquinho", 2, "O clique", k)
    S, u = c.S, c.u
    T, R = tiao(c, -1.05, 1, cara="happy", rs=58, re=72, hand_r="grip")
    T.look(0, gx=0.5, gy=0.3, head=5)
    B = c.ator("bia", 2.05, -1, 1.4, cara="shout")
    B.arms(0.1, "point", 0.25)
    D = c.ator("davi", 2.85, -1, 1.2, cara="joy", ls=150, le=20, rs=160, re=20)
    pombos(c, ((-2.4, 2.9, 2.0, 0.25), (0.4, 3.2, 3.0, 0.22)))
    c.cam(0.7, 6.4, t=0, zoom=0.9)
    c.t = 0.25
    a, b = c.fala("bia", "Tião! Olha a bola!")
    hx, hy = T.rig.head_world(T.snapshot(b))
    bola = S.prop("ball", c.x(4.6), c.st.at(0, 1.75)[1], z=2.2, scale=1.35)
    v0, voo = b - 0.35, 1.5
    bola.move(v0, voo, hx - 0.1 * u, hy, rot=-540, ease="lin", arc=0.3 * u)
    S.sfx(v0, "whoosh_up", 0.4)
    T.look(b - 0.25, gx=1.0, gy=-0.2, head=-6)
    T.face(b - 0.2, "shock")
    T.pose(b - 0.15, 0.2, "out", lean=-7, ls=-95, le=-30)
    D.jump(v0 + 0.5, h=0.45)
    # Para!
    t = v0 + voo * 0.80
    c.t = t - 0.32
    S.say("tiao", "Para!", at=t - 0.32)
    T.pose(t - 0.35, 0.2, "out", rs=96, re=28)
    p = T.snapshot(t); m = T.rig.hand_world(p, "r")
    aperta(c, R, t)
    S.sfx(t, "para_tempo", 0.9)
    S.para_tempo(t, INF, m)
    T.pose(t + 0.05, 0.1, lid=1.0); T.pose(t + 1.5, 0.15, lid=0.0)
    c.cam(0.35, 6.9, t=t + 0.8, zoom=0.86)
    c.t = t + 1.0
    a, b = c.n("Um clique. E o mundo inteiro parou.")
    T.face(t + 1.6, "surprised")
    T.pose(t + 1.7, 0.5, "io", lean=0, ls=5, le=15, rs=30, re=60)
    T.look(t + 2.0, gx=0.9, gy=0.0, head=0)
    # ele cutuca a bola
    xb = (bola.pos(t)[0] - c.x(0)) / u
    c.cam(xb - 0.42, 3.0, t=b + 0.05, zoom=0.95)
    T.walk(b - 0.7, c.x(xb - 0.5), speed=1.3)
    T.pose(b + 0.1, 0.3, "io", ls=128, le=0); T.pose(b + 0.1, 0, hand_l="point")
    T.look(b, gx=0.8, gy=-0.1)
    S.sfx(b + 0.5, "tink", 0.6)
    T.face(b + 0.45, "grin")
    c.t = b + 0.55
    a, b2 = c.fala("tiao", "Caramba... parou mesmo!")
    c.t = b2 + 0.4
    if mais:                      # no episódio, a abertura continua
        T.pose(c.t - 0.2, 0.4, ls=5, le=15, rs=58, re=72); T.look(c.t, gx=0.5, gy=0.3, head=5)
        c.n("Esse é o Tião. Onze anos de idade, e o tempo inteiro na palma da mão.", 0.1)
        c.cam(0.2, 6.8, zoom=0.92)
        T.face(c.t + 1.0, "worried")
        c.n("Mas essa história não começa com um relógio. Ela começa com uma despedida.", 0.5)
    silencio(c, t - 0.02, c.t)
    return c.fim(0.0)


def sala(k=1.0):
    """3. a sala da Dona Cida: o bolo salvo"""
    c = Cena("ep3p_3_sala", "sala_cida", 2, "O bolo", k)
    S, u = c.S, c.u
    C = c.ator("cida", 0.35, 1, 1.4, cara="shock", tilt=15, ls=88, le=8, rs=98, re=4, lt=-28, rt=16, rk=30)
    bx, by = c.st.at(1.5, 1.05)
    bolo = S.prop("bolo", bx, by, z=2.3, rot=24, scale=1.35)
    bolo.livre = True
    T, R = tiao(c, 4.7, -1, cara="happy", mao="l", ls=25, le=50, hand_l="grip")
    c.cam(0.95, 6.0, t=0, zoom=0.9)
    f = T.walk(0.0, c.x(2.25), speed=2.2)
    passos(c, 0, f)
    T.look(f - 0.3, gx=0.8, gy=-0.1)
    T.pose(f, 0.35, "io", rs=78, re=14)
    T.arms(f, "give", 0.35, ls=30, le=55, hand_l="grip", rs=72, re=20)
    bolo.attach(f + 0.35, T, "r", dy=-0.16 * u, dx=0.03 * u, rot=0, blend=0.3)
    S.sfx(f + 0.4, "pop", 0.6)
    T.face(f + 0.5, "grin")
    T.look(f + 0.6, gx=0.3, gy=0.0)
    # solta o tempo
    t1 = f + 1.35
    aperta(c, R, t1)
    S.para_tempo(-1.0, t1, T.rig.hand_world(T.snapshot(t1), "l"))
    S.sfx(t1, "plim", 0.7)
    silencio(c, 0.0, t1)
    # daqui pra frente o tempo da Dona Cida é t - t1
    C.pose(0.1, 0.35, "back", tilt=0, lt=0, rt=0, rk=0, ls=30, le=70, rs=35, re=75)
    C.face(0.4, "surprised")
    C.look(0.35, gx=0.2, gy=0.7, head=8)
    C.look(1.1, gx=0.9, gy=0.2, head=0)
    c.t = t1 + 0.55
    a, b = c.fala("cida", "Ué! Cadê o meu bolo?")
    T.face(a + 0.2, "joy")
    c.t = b + 0.35
    return c.fim(0.0)


def escola(k=1.0):
    """4. a escola: tempo de sobra"""
    c = Cena("ep3p_4_escola", "escola", 2, "Tempo de sobra", k)
    S = c.S
    L = c.ator("lara", 1.75, -1, 1.3, cara="joy", ls=150, le=10, rs=130, re=25, lift=0.16 * c.u, lt=30, lk=40)
    D = c.ator("davi", -1.95, 1, 1.3, cara="grin", rs=150, re=-20, ls=-30, le=-10, tilt=6)
    for x, y, r in ((-1.0, 1.75, -14), (0.35, 2.1, 8), (2.5, 1.95, -20)):
        px, py = c.st.at(x, y)
        q = S.prop("aviao", px, py, rot=r, z=1.5, scale=1.5, sx=1.0)
        q.move(0.0, 3.0, px + 2.6 * c.u, py - 0.3 * c.u, ease="lin")
    for x, y, r, kd in ((1.15, 0.8, 30, "book"), (-2.75, 1.3, -40, "pencil")):
        px, py = c.st.at(x, y)
        q = S.prop(kd, px, py + 0.35 * c.u, rot=r - 60, z=1.5, scale=1.5)
        q.move(0.0, 0.7, px, py, rot=r, ease="lin")
    T, R = tiao(c, -3.0, 1, cara="grin", rs=40, re=70, hand_r="grip")
    t0 = 0.75
    T.pose(t0 - 0.3, 0.2, "out", rs=80, re=40)
    aperta(c, R, t0)
    S.sfx(t0, "para_tempo", 0.7)
    S.para_tempo(t0, INF, T.rig.hand_world(T.snapshot(t0), "r"))
    c.cam(-0.15, 6.8, t=0, zoom=0.88)
    f = T.walk(t0 + 0.4, c.x(0.0), speed=2.3)
    passos(c, t0 + 0.4, f)
    T.pose(f, 0.25, "back", rs=138, re=2, ls=-120, le=-10)
    T.face(f, "joy")
    R.key(f, 0.3, glow=0.9)
    T.jump(f + 0.05, h=0.3)
    c.t = f + 0.15
    a, b = c.fala("tiao", "Eu tenho todo o tempo do mundo!")
    T.jump(b - 0.75, h=0.25)
    c.t = b + 0.3
    return c.fim(0.0)


def praca(k=1.0):
    """5. a praça: o relógio não obedece mais"""
    c = Cena("ep3p_5_praca", "praca_fonte", 7, "E o tempo não voltou", k)
    S = c.S
    S.tom_parado = (0.82, 0.90, 1.12)
    M = c.ator("luciana", 2.3, -1, 1.3, cara="happy", ls=-22, rs=24, re=25, lt=22, rt=-20, rk=18)
    M.walk(0.0, c.x(1.2), speed=0.45)
    bx, by = M.rig.hand_world(M.snapshot(0), "r")
    S.prop("balloon", bx, by, z=1.25, scale=1.7, rot=6).attach(-1.0, M, "r", blend=0.0)
    V = c.ator("davi", 2.95, -1, 1.2, cara="joy", ls=100, rs=120, re=10, lift=0.12 * c.u)
    pombos(c, ((-2.7, 2.3, 1.0, 0.2), (-1.5, 2.8, 2.0, 0.2), (0.9, 2.5, 1.5, -0.2)))
    T, R = tiao(c, -0.9, 1, cara="happy", rs=58, re=72, hand_r="grip")
    c.cam(0.3, 6.6, t=0, zoom=0.72, dx=-0.6)
    T.look(0, gx=0.5, gy=0.3, head=5)
    c.t = 0.3
    a, b = c.n("Só que, um dia, ele apertou de novo. E o tempo não voltou.")
    t0 = a + 1.55
    aperta(c, R, t0)
    S.sfx(t0, "para_tempo", 0.8)
    S.para_tempo(t0, INF, T.rig.hand_world(T.snapshot(t0), "r"))
    m = a + 2.45
    for i, q in enumerate((m, m + 0.6, m + 0.95, m + 1.25)):
        R.key(q, 0.05, aperta=1.0, glow=0.6); R.key(q + 0.13, 0.1, aperta=0.0, glow=0.0)
        T.pose(q, 0.06, rs=54); T.pose(q + 0.1, 0.12, rs=58)
        S.sfx(q, "tok", 0.7)
    T.face(m + 0.45, "worried")
    T.face(m + 1.5, "scared")
    T.look(b - 0.4, gx=0.9, gy=-0.1, head=0)
    c.t = b + 0.45
    silencio(c, t0, c.t)
    return c.fim(0.0)


def bia(k=1.0):
    """6. o quarto da Bia: o abraço que não volta"""
    c = Cena("ep3p_6_bia", "quarto_bia", 7, "O abraço", k)
    S, u = c.S, c.u
    S.tom_parado = (0.86, 0.90, 1.12)
    B = c.ator("bia", 0.55, -1, 1.4, cara="grin", ls=62, le=12, rs=70, re=8)
    T, R = tiao(c, -2.6, 1, cara="worried", mao="l", ls=12, le=30, hand_l="grip")
    S.para_tempo(-1.0, INF)
    c.cam(-0.7, 5.4, t=0, zoom=0.9)
    f = T.walk(0.0, c.x(-0.55), speed=1.15)
    passos(c, 0, f)
    c.t = 0.75
    a, b = c.fala("tiao", "Bia? Bia, fala comigo!")
    T.look(a, gx=0.8, gy=-0.6, head=-9)
    f = max(f, b - 0.2)
    T.face(b, "sad")
    c.cam(0.05, 4.5, t=b + 0.1, zoom=0.78)
    g = T.walk(b + 0.15, c.x(-0.02), speed=0.8)
    T.pose(g - 0.25, 0.5, "io", rs=80, re=10, ls=62, le=20, lean=5)
    T.pose(g, 0.4, "io", head_rot=9, lid=1.0)
    c.t = b + 0.75
    a, b = c.n("Porque quem está parado não abraça de volta.")
    c.t = b + 1.1
    return c.fim(0.0, fade=0.9)


CENAS = (quarto, parque, sala, escola, praca, bia)
