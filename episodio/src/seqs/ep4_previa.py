"""EP04 · "E se você fosse um cachorro na virada do ano?" · prévia: a turma do quintal, a festa, o susto e o abraço."""
import skia
from rig import P_fill, P_line
from seqs.ep4_base import Noite, CORES
import props as PR


def quintal(k=1.0):
    """1. o Joãozinho e o Tião no quintal"""
    c = Noite("ep4p_1_quintal", "quintal", 2, "Oi!", k)
    T = c.ator("tiao", -0.62, 1, 1.0, cara="happy", ls=5, le=15, rs=58, re=6)
    T.look(0, gx=0.8, gy=0.6, head=9)
    J = c.bicho("joaozinho", 0.2, 1, 0.9, "feliz", senta=1.0, abana=0.8, gaze_x=-0.6, gaze_y=-0.5)
    J.pose(0, 0, facing=-1.0)
    c.cam(0.0, 3.9, t=0, zoom=0.86)
    for i in range(4):                       # carinho na cabeça
        T.pose(0.2 + i * 0.5, 0.25, rs=62); T.pose(0.45 + i * 0.5, 0.25, rs=55)
        J.pose(0.2 + i * 0.5, 0.25, head_rot=-5); J.pose(0.45 + i * 0.5, 0.25, head_rot=3)
    c.t = 0.4
    a, b = c.n("E se você fosse um cachorro, na noite da virada?")
    J.pose(b - 0.1, 0.25, senta=0.0, facing=1.0, gaze_x=0.2, gaze_y=0.0, abana=1.0, head_rot=0)
    J.face(b, "alegre")
    T.pose(b - 0.3, 0.3, "io", rs=12, re=14)
    J.key(b - 0.1, 0.35, "io", x=c.x(0.5))
    c.t = b + 0.25
    J.pula(b + 0.1, 0.16, 0.36)
    a, b2 = c.fala("joaozinho", "Oi! Eu sou o Joãozinho!")
    J.face(a + 0.5, "feliz")
    T.face(a, "grin")
    c.t = b2 + 0.35
    return c.fim(0.0)


def turma(k=1.0):
    """2. a turma do quintal"""
    c = Noite("ep4p_2_turma", "quintal", 2, "A turma", k)
    P = c.bicho("pipoca", -1.75, 1, 1.4, senta=1.0, abana=1.0)
    V = c.bicho("trovao", -0.85, 1, 1.0, "normal", abana=0.6)
    J = c.bicho("joaozinho", 0.42, 1, 1.5, senta=1.0, abana=0.8, gaze_x=0.6, gaze_y=-0.5)
    L = c.bicho("lenta", 1.5, -1, 1.6, "normal", scale=1.15)
    Z = c.bicho("zebico", 1.52, -1, 1.7, y=c.fl - 0.325 * c.u, scale=0.9); Z.sombra = False
    gx, gy = c.st.at(2.18, 1.36, 1.1)
    S = c.bicho("sardinha", 0, -1, 0.5, "deboche", y=gy, scale=0.95, senta=1.0, abana=0.25); S.sombra = False
    S.pose(-1, 0, x=gx)
    c.cam(0.35, 5.5, t=0, zoom=0.93)
    c.t = 0.3
    a, b = c.fala("sardinha", "Aproveita, Joãozinho. Hoje é a noite do barulho.")
    J.face(b - 0.7, "surpreso"); J.pose(b - 0.7, 0.2, orelha=1.0)
    V.face(b - 0.1, "surpreso"); V.pose(b - 0.1, 0.2, orelha=0.6, rabo=0.1, abana=0.0)
    c.t = b + 0.12
    a, b = c.fala("trovao", "Barulho? Que barulho?")
    V.face(a + 0.6, "medo"); V.pose(a + 0.5, 0.4, rabo=-1.0, orelha=-0.6, treme=0.6)
    P.pose(b - 0.1, 0.2, senta=0.0)
    c.t = b + 0.1
    a, b = c.fala("pipoca", "Os fogos, Trovão! Os fogos!")
    P.pula(a, 0.12, 0.35); P.face(a, "surpreso"); P.pula(a + 0.9, 0.12, 0.35)
    V.pose(b - 0.7, 0.35, abaixa=1.0)
    J.pose(b - 0.6, 0.3, facing=-1.0); J.face(b - 0.5, "triste")
    c.t = b + 0.12
    a, b = c.fala("lenta", "Eu já estou em casa.")
    Z.pose(a, 0.2, gaze_y=0.8)
    L.pose(b - 0.05, 0.3, "in", casco=1.0)
    Z.pose(b - 0.05, 0.3, y=c.fl - 0.27 * c.u)
    c.S.sfx(b + 0.15, "tok", 0.8)
    Z.face(b + 0.1, "surpreso")
    c.t = b + 0.75
    return c.fim(0.0)


def festa(k=1.0):
    """3. a festa na vila"""
    c = Noite("ep4p_3_festa", "vila_festa", 4, "Feliz ano novo!", k)
    S, u = c.S, c.u
    N = c.ator("nilo", 1.75, -1, 1.4, cara="grin")
    T = c.ator("tiao", -0.55, 1, 1.5, cara="happy")
    B = c.ator("bia", -1.35, 1, 1.2, cara="happy")
    A = c.ator("cida", 0.35, 1, 1.2, cara="happy")
    La = c.ator("lara", -2.25, 1, 1.3, cara="grin")
    Lu = c.ator("luciana", -3.05, 1, 1.1, cara="happy")
    c.branco(B, A, La, Lu, N)
    # caixa de fogos do Seu Nilo
    def caixa(cv, t):
        x, y = c.x(1.15), c.fl
        for i, cor in enumerate(("#E2574C", "#FFD34F", "#3E8FD0")):
            r = skia.Rect.MakeXYWH(x + (i - 1.5) * 0.13 * u, y - 0.36 * u, 0.12 * u, 0.36 * u)
            cv.drawRect(r, P_fill(cor)); cv.drawRect(r, P_line(PR.lw(u)))
    S.custom(caixa, z=1.45)
    c.cam(0.0, 7.0, t=0, zoom=1.0)
    c.t = 0.25
    a, b = c.fala("nilo", "Vai começar o show!")
    N.pose(a, 0.3, "back", rs=60, re=10, hand_r="point")
    for q in (T, La):
        q.look(a + 0.3, gx=0.9, gy=0.0)
    c.t = b + 0.1
    a, b = c.n("Três! Dois! Um!")
    for q, d in ((T, 0), (B, 0.05), (A, 0.1), (La, 0.02), (Lu, 0.08)):
        q.pose(a + d, 0.3, "back", rs=140, re=12); q.face(a, "grin")
    S.sfx(b - 0.25, "rojao", 0.5)
    c.t = b + 0.05
    t0 = c.t
    c.fogo(t0, -1.95, 3.2, "#FFD34F", 0.55, "fogo1", 0.4)
    a, b = c.fala("tiao", "Feliz ano novo!")
    for i, (d, x, z, s) in enumerate(((0.35, 1.75, 3.25, "fogo_povo"), (0.8, 0.0, 3.3, "fogo2"), (1.3, -2.9, 3.3, "fogo3"), (1.7, 2.8, 3.2, None), (2.1, -1.0, 3.25, "faiscas"), (2.5, 0.9, 3.3, "fogo1"))):
        c.fogo(t0 + d, x, z, CORES[(i + 1) % 6], 0.55, s, 0.38 if d < 1.6 else 0.55)
    for i, q in enumerate((T, B, A, La, Lu, N)):
        q.pose(t0 + i * 0.03, 0.2, "back", ls=-138, le=-10, rs=142, re=10); q.face(t0, "joy")
        for j in range(3):
            q.jump(t0 + 0.05 * i + j * 0.75, h=0.16 if q is A else 0.26)
    S.sfx(t0 + 0.1, "crowd_cheer", 0.28)
    c.t = max(b, t0 + 2.3) + 0.5
    return c.fim(0.0)


def susto(k=1.0):
    """4. o mesmo barulho, do lado de lá da cerca"""
    c = Noite("ep4p_4_susto", "quintal", 7, "Do lado de cá", k)
    S, u = c.S, c.u
    P = c.bicho("pipoca", -1.75, 1, 1.4, "medo", rabo=-0.4, orelha=-1.0, treme=0.6)
    V = c.bicho("trovao", -0.85, 1, 1.0, "medo", abaixa=1.0, rabo=-1.0, orelha=-1.0, treme=1.0)
    J = c.bicho("joaozinho", 0.42, -1, 1.5, "medo", rabo=-1.0, orelha=-1.0, treme=0.8)
    L = c.bicho("lenta", 1.5, -1, 1.45, "normal", scale=1.15, casco=1.0)
    Z = c.bicho("zebico", 1.52, -1, 1.7, "surpreso", y=c.fl - 0.27 * u, scale=0.9); Z.sombra = False
    gx, gy = c.st.at(2.18, 1.36, 1.1)
    G = c.bicho("sardinha", 0, -1, 0.5, "medo", y=gy, scale=0.95, abaixa=0.6, rabo=1.0, orelha=-1.0, treme=0.5); G.sombra = False
    G.pose(-1, 0, x=gx)
    c.cam(0.2, 6.0, t=0, zoom=0.95)
    for i, (d, x, s, v) in enumerate(((0.05, 0.6, "fogo1", 1.0), (1.0, -0.9, "fogo2", 0.9), (1.75, 1.6, "fogo3", 0.9), (2.7, 0.2, "fogo1", 0.9), (3.5, 1.2, "fogo2", 0.8))):
        c.fogo(d, x, 2.75, CORES[(i * 2 + 1) % 6], 0.55, s, v)
    for q in (P, J):
        q.pula(0.05, 0.16, 0.35)
    # o Zé Bico foge
    c.t = 0.3
    a, b = c.fala("zebico", "Salve-se quem puder!")
    Z.pose(a, 0.15, voa=1.0)
    Z.key(a, 2.0, "in", x=c.x(-3.6), y=c.fl - 2.6 * u)
    G.pula(a + 0.5, 0.2, 0.3)
    f = P.walk(a + 0.4, c.x(-3.9), 2.6)
    c.t = b + 0.1
    a, b = c.fala("joaozinho", "Socorro! O céu está caindo!")
    J.walk(a - 0.3, c.x(-0.05), 1.6); J.walk(a + 0.45, c.x(0.75), 1.8); J.walk(b - 0.35, c.x(1.25), 2.0)
    J.pose(b + 0.05, 0.12, visible=1.0)
    # dentro da casinha
    t1 = b + 0.2
    J.pose(t1, 0, visible=0.0); G.pose(t1, 0, visible=0.0); Z.pose(t1, 0, visible=0.0); L.pose(t1, 0, visible=0.0)
    ox, oy = c.st.at(2.15, 0.02, 1.55); kk = c.st.ppm_at(1.55) / u
    D = c.bicho("joaozinho", 0, -1, 0.4, "medo", y=oy - 0.02 * u, scale=0.86 * kk, abaixa=1.0, rabo=-1.0, orelha=-1.0, treme=1.0, lagrima=0.0, visible=0.0)
    D.sombra = False
    D.pose(-1, 0, x=ox + 0.16 * u); D.pose(t1, 0, visible=1.0)
    x0, y0 = c.st.at(2.15 - 0.325, 0.72, 1.55); x1, y1 = c.st.at(2.15 + 0.325, 0.0, 1.55)
    des = D.draw
    def draw(cv, t):
        cv.save(); cv.clipRect(skia.Rect.MakeLTRB(x0, y0, x1, y1 + 3), doAntiAlias=True); des(cv, t); cv.restore()
    D.draw = draw
    c.t = t1 + 0.75
    c.perto(1.78, 0.62, 2.7, t=t1)
    a, b = c.n("Pra você, é uma festa. Pra ele, que escuta muito mais do que a gente, é um susto atrás do outro.")
    S.move(t1 + 0.7, b - t1, c.x(1.74), c.fl - 0.46 * u, 1.75 * u, ease="lin")
    S.sfx(t1, "choro1", 0.35)   # aqui é só medo; o choro fica para o consolo do Tião
    t = t1 + 2.0; i = 0
    while t < b:
        c.fogo(t, 0.6 + i, 3.2, CORES[(i * 2) % 6], 0.5, ("fogo_longe1", "fogo_longe2")[i % 2], 0.8)
        D.pula(t, 0.03, 0.2); D.pose(t, 0.08, lid=1.0); D.pose(t + 0.35, 0.15, lid=0.0)
        t += 1.45; i += 1
    c.t = b + 0.4
    return c.fim(0.0)


def abraco(k=1.0):
    """5. o Tião encontra o Joãozinho"""
    c = Noite("ep4p_5_abraco", "sala_noite", 7, "Eu estou aqui", k, ceu=False)
    S, u = c.S, c.u
    J = c.bicho("joaozinho", -1.15, 1, 1.5, "medo", abaixa=1.0, rabo=-1.0, orelha=-1.0, treme=1.0, gaze_y=0.4)
    T = c.ator("tiao", 2.6, -1, 1.4, cara="worried")
    c.cam(0.1, 6.0, t=0, zoom=0.92)
    c.t = 0.25
    a, b = c.fala("tiao", "Joãozinho? Cadê você?")
    f = T.walk(0.0, c.x(0.15), 1.25)
    for i in range(6):
        S.sfx(0.25 + i * 0.34, "step", 0.3)
    T.look(b - 0.3, gx=0.8, gy=0.7, head=10)
    J.pose(b - 0.4, 0.3, gaze_x=0.8, gaze_y=-0.5)
    f = max(f, b)
    T.face(f - 0.1, "sad")
    c.t = f + 0.1
    S.sfx(f - 0.6, "choro3", 0.5)
    c.cam(-0.55, 3.5, t=f, zoom=0.9)
    a, b = c.fala("joaozinho", "Tião... faz parar?")
    J.face(a, "triste"); J.pose(b - 0.5, 0.6, lagrima=1.0)
    c.baixa(T, a + 0.35, "joelhos", 0.55)
    T.walk(b - 0.35, c.x(-0.28), 0.8)
    T.pose(b - 0.1, 0.45, "io", rs=62, re=18, ls=50, le=25, lean=9)
    c.t = b + 0.35
    a, b = c.fala("tiao", "Calma, amigão. Eu estou aqui.")
    T.face(a, "happy")
    S.sfx(a - 0.45, "choro4", 0.35)
    J.pose(a + 0.6, 0.8, treme=0.25, orelha=-0.3)
    J.pose(b - 0.4, 0.6, hx=3.0, hy=-1.5, head_rot=-6); J.pose(b, 0.3, lid=1.0)
    for i in range(6):
        T.pose(a + 0.8 + i * 0.6, 0.3, rs=56); T.pose(a + 1.1 + i * 0.6, 0.3, rs=66)
    c.t = b + 0.25
    a, b = c.n("Ele não sabe que é festa. Ele só sabe que está com medo.")
    c.t = b + 1.0
    t, i = 0.5, 0
    while t < c.t - 0.8:
        c.janela(t, CORES[(i * 2 + 1) % 6], som=("fogo_longe1", "fogo_longe2")[i % 2], vol=0.7)
        t += 1.7; i += 1
    return c.fim(0.0, fade=0.8)


CENAS = (quintal, turma, festa, susto, abraco)
