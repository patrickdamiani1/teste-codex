"""EP04 · abertura e capítulos 1 a 3: a turma, a caixa do Seu Nilo, o plano, o teste e a estrela."""
import math
import skia
from scene import W, H
from rig import C, P_fill, P_line
from seqs.ep2_a import _texto
from seqs.ep3_previa import passos
from seqs.ep4_base import Noite, CORES, luz, _mais
from seqs.inscreva import inscreva
import props as PR


def bola(c, x, z=2.0):
    return c.S.prop("ball", c.x(x), c.fl - 0.09 * c.u, z=z, scale=0.8)


def turma(c, clima="feliz", J=True, Z=True, **pj):
    """os bichos nos lugares de sempre"""
    P = c.bicho("pipoca", -1.75, 1, 1.4, clima, senta=1.0, abana=0.8)
    V = c.bicho("trovao", -0.85, 1, 1.0, clima, abana=0.4)
    L = c.bicho("lenta", 1.5, -1, 1.6, "normal", scale=1.15)
    G = c.no_telhado(senta=1.0, abana=0.25)
    r = [P, V, L, G]
    if Z:
        B = c.bicho("zebico", 1.52, -1, 1.7, y=c.fl - 0.325 * c.u, scale=0.9); B.sombra = False
        r.append(B)
    if J:
        r.append(c.bicho("joaozinho", 0.42, 1, 1.5, clima, **{**dict(senta=1.0, abana=0.7), **pj}))
    return r


def caixa(c, x, aberta=0.0, z=1.45, fecha=None):
    """a caixa enorme de fogos do Seu Nilo; fecha: instante em que a tampa desce"""
    u = c.u

    def draw(cv, t):
        X, Y, w, h = c.x(x), c.fl + 0.03 * u, 0.5 * u, 0.52 * u
        ab = aberta if fecha is None or t < fecha[0] else max(0.0, aberta * (1 - (t - fecha[0]) / 0.4))
        cv.drawOval(skia.Rect.MakeXYWH(X - w * 1.1, Y - 0.05 * u, w * 2.2, 0.11 * u), P_fill("#321A38", 70))
        if ab > 0.05:
            for i, cor in enumerate(("#FFD34F", "#3E8FD0", "#F07BA6", "#6FCF97", "#FF9F5A")):
                x0 = X - w * 0.78 + i * w * 0.36; H0 = (0.26 + 0.07 * (i % 2)) * u * ab
                r = skia.Rect.MakeXYWH(x0, Y - h - H0, 0.1 * u, H0 + 0.1 * u)
                cv.drawRect(r, P_line(0.034 * u)); cv.drawRect(r, P_fill(cor))
                p = skia.Path(); p.moveTo(x0 - 0.02 * u, Y - h - H0); p.lineTo(x0 + 0.05 * u, Y - h - H0 - 0.11 * u); p.lineTo(x0 + 0.12 * u, Y - h - H0); p.close()
                cv.drawPath(p, P_line(0.034 * u)); cv.drawPath(p, P_fill("#E2453C"))
        r = skia.Rect.MakeLTRB(X - w, Y - h, X + w, Y)
        cv.drawRect(r, P_line(0.05 * u)); cv.drawRect(r, P_fill("#C2453F"))
        cv.drawRect(skia.Rect.MakeLTRB(X + w * 0.45, Y - h, X + w, Y), P_fill("#A23338"))
        cv.drawRect(skia.Rect.MakeLTRB(X - w, Y - h * 0.62, X + w, Y - h * 0.3), P_fill("#FFD34F"))
        st = skia.Path()
        for k in range(10):
            a = -math.pi / 2 + k * math.pi / 5; q = (0.115 if k % 2 == 0 else 0.05) * u
            (st.lineTo if k else st.moveTo)(X + math.cos(a) * q, Y - h * 0.46 + math.sin(a) * q)
        st.close(); cv.drawPath(st, P_line(0.03 * u)); cv.drawPath(st, P_fill("#FBF8F3"))
        if ab < 0.95:
            m = skia.Rect.MakeLTRB(X - w * 1.06, Y - h - 0.09 * u - ab * 0.5 * u, X + w * 1.06, Y - h + 0.02 * u - ab * 0.5 * u)
            al = int(255 * (1 - ab)); cv.drawRect(m, P_line(0.045 * u, a=al)); cv.drawRect(m, P_fill("#D8574F", al))
    c.S.custom(draw, z=z)


def tubo(c, x, t0, t1, z=1.46):
    """um rojão só, no chão, com o pavio aceso até t1"""
    u = c.u

    def draw(cv, t):
        X, Y = c.x(x), c.fl + 0.02 * u
        r = skia.Rect.MakeXYWH(X - 0.05 * u, Y - 0.36 * u, 0.1 * u, 0.36 * u)
        cv.drawRect(r, P_line(0.036 * u)); cv.drawRect(r, P_fill("#E2574C")); cv.drawRect(skia.Rect.MakeXYWH(X - 0.05 * u, Y - 0.26 * u, 0.1 * u, 0.08 * u), P_fill("#FFD34F"))
        if t0 <= t < t1:
            for i in range(7):
                a = t * 40 + i * 0.9; q = (0.03 + 0.05 * abs(math.sin(t * 31 + i * 2))) * u
                cv.drawCircle(X + math.cos(a) * q, Y - 0.4 * u + math.sin(a) * q, 0.013 * u, _mais("#FFE08A", 255))
            luz(cv, X, Y - 0.4 * u, 0.4 * u, "#FFC060", 160)
    c.S.custom(draw, z=z)


# ============================================================ abertura
def build(k=1.0):
    c = Noite("ep4_00_pergunta", "quintal", 0, "E se você fosse um cachorro?", k)
    S = c.S; S.fade_in = 0.4
    T = c.ator("tiao", -0.62, 1, 1.0, cara="happy", ls=5, le=15, rs=58, re=6)
    T.look(0, gx=0.8, gy=0.6, head=9)
    J = c.bicho("joaozinho", 0.2, 1, 0.9, "feliz", senta=1.0, abana=0.8, gaze_x=-0.6, gaze_y=-0.5)
    J.pose(0, 0, facing=-1.0)
    c.roteiro("pergunta", [T, J], (0.1, 4.6)); c.cam(0.0, 3.9, t=0, zoom=0.86); c._corte = 3
    for i in range(5):
        T.pose(0.2 + i * 0.5, 0.25, rs=62); T.pose(0.45 + i * 0.5, 0.25, rs=55)
        J.pose(0.2 + i * 0.5, 0.25, head_rot=-5); J.pose(0.45 + i * 0.5, 0.25, head_rot=3)
    c.espera(0.4)
    a, b = c.diz(cam=None)
    T.pose(b - 0.2, 0.3, rs=12, re=14); J.pose(b - 0.1, 0.25, senta=0.0, facing=1.0, abana=1.0, gaze_x=0.2, gaze_y=0.0)
    J.key(b - 0.1, 0.35, "io", x=c.x(0.5))
    a, b = c.diz(cam=None, reage=False); J.pula(a, 0.16, 0.36); T.face(a, "grin")
    # corre em volta, atrás da bolinha
    B = bola(c, -0.2); B.move(b + 0.2, 1.1, c.x(2.6), c.fl - 0.09 * c.u, rot=720, arc=0.5 * c.u); T.arms(b, "point", 0.25); T.arms(b + 0.8, "relax", 0.3)
    a, b = c.diz(reage=False)
    f = J.walk(a + 0.3, c.x(2.4), 2.0); S.sfx(a + 0.3, "whoosh_up", 0.4)
    B.move(f, 1.3, c.x(0.62), c.fl - 0.09 * c.u, rot=0); J.walk(f + 0.05, c.x(0.85), 1.6)
    J.pose(b - 0.4, 0.3, senta=1.0)
    a, b = c.diz(cara="alegre"); J.pose(a, 0.2, facing=-1.0)
    T.arms(a + 0.3, "fists", 0.25); T.face(a + 0.2, "joy")
    a, b = c.diz(cam=(0.2, 4.4))
    J.pose(b - 0.8, 0.3, facing=1.0)
    c.espera(0.3); S.sfx(c.t, "fogo_longe1", 0.9); c.fogo(c.t, 1.9, 2.9, CORES[1], 0.35, None)
    J.face(c.t + 0.1, "surpreso"); J.pose(c.t + 0.1, 0.15, orelha=0.8, abana=0.0, rabo=-0.2)
    c.espera(0.5); c._corte = -9
    a, b = c.diz(cara="triste", larg=2.6)
    J.pose(a, 0.5, orelha=-0.7, rabo=-0.8)
    return c.fecha_cena(0.5)


def build_ceu(k=1.0):
    c = Noite("ep4_01_ceu", "quintal", 6, "O céu caindo", k)
    S, u = c.S, c.u
    P, V, L, G, Z, J = turma(c, "medo", senta=0.0, abana=0.0, rabo=-1.0, orelha=-1.0, treme=0.8)
    for q in (P, V):
        q.pose(-1, 0, rabo=-0.8, orelha=-1.0, treme=0.8, senta=0.0, abana=0.0)
    V.pose(-1, 0, abaixa=1.0); L.pose(-1, 0, casco=1.0); Z.pose(-1, 0, y=c.fl - 0.27 * u)
    G.pose(-1, 0, senta=0.0, abaixa=0.6, rabo=1.0, orelha=-1.0, treme=0.5); G.face(-1, "medo"); J.pose(-1, 0, facing=-1.0)
    c.roteiro("ceu", [P, V, Z, J], (0.2, 6.0), "medo"); c.cam(0.2, 6.0, t=0, zoom=0.95); c._corte = 99
    for i, (d, x, s, v) in enumerate(((0.05, 0.6, "fogo1", 0.95), (1.3, -0.9, "fogo2", 0.6), (2.3, 1.6, "fogo3", 0.6), (3.6, 0.2, "fogo1", 0.6), (4.6, 1.2, "fogo2", 0.5))):
        c.fogo(d, x, 2.75, CORES[(i * 2 + 1) % 6], 0.55, s, v)
    for q in (P, J, G):
        q.pula(0.05, 0.16, 0.35)
    c.tremor(0.06, 0.5)
    c.espera(0.45)
    a, b = c.diz(cam=None, reage=False); Z.pose(a, 0.15, voa=1.0); Z.key(a + 0.1, 2.0, "in", x=c.x(-3.8), y=c.fl - 2.7 * u)
    P.walk(a + 0.3, c.x(-3.9), 2.4)
    a, b = c.diz(cam=None, reage=False); J.walk(a, c.x(-0.1), 1.6); J.walk(a + 0.55, c.x(0.8), 1.8); f = J.walk(b - 0.2, c.x(1.25), 2.0)
    t1 = max(f, b) + 0.15
    for q in (J, Z, L, G, P):
        q.pose(t1, 0, visible=0.0)
    D = c.dentro_casinha(t1); c.t = t1 + 0.5
    c.perto(1.78, 0.62, 2.7, t=t1); S.sfx(t1, "choro1", 0.4)
    a, b = c.diz(cam=None)
    S.move(t1 + 0.4, 9.0, c.x(1.74), c.fl - 0.46 * u, 1.7 * u, ease="lin")
    t, i = t1 + 1.6, 0
    while t < b + 6.5:
        c.fogo(t, 0.6 + i % 3, 3.2, CORES[(i * 2) % 6], 0.5, ("fogo_longe1", "fogo_longe2")[i % 2], 0.6)
        D.pula(t, 0.03, 0.2); D.pose(t, 0.08, lid=1.0); D.pose(t + 0.35, 0.15, lid=0.0); t += 1.7; i += 1
    c.diz(cam=None)
    return c.fecha_cena(0.4, 0.4)


def build_titulo(k=1.0):
    c = Noite("ep4_02_titulo", "quintal", 0, "Título", k)
    S, u = c.S, c.u
    c.cam(0.2, 5.6, zoom=0.92, t=0)
    c.S.custom(lambda cv, t: cv.drawRect(skia.Rect.MakeWH(c.st.W, c.st.H), P_fill("#1E1230", 120)), z=2)
    J = c.bicho("joaozinho", 0.2, 1, 3, "feliz", senta=1.0, abana=1.0, scale=1.45)
    J.face(2.2, "surpreso"); J.pose(2.2, 0.2, orelha=0.9, gaze_y=-0.8, abana=0.0)
    for i, (d, x) in enumerate(((0.5, -1.7), (1.1, 1.9), (2.2, 0.2))):
        c.fogo(d, x, 2.75, CORES[i * 2], 0.7, None)
    linhas = [("E SE VOCÊ FOSSE", 112, "#FBF8F3"), ("UM CACHORRO?", 200, "#FFC94A")]

    def draw(cv, t):
        y = 210
        for i, (s, z, cor) in enumerate(linhas):
            d = t - 0.5 - i * 0.6
            if d > 0:
                e = 1 + 0.35 * math.exp(-9 * d) * math.cos(16 * d)
                cv.save(); cv.translate(W / 2, y); cv.scale(e, e); cv.translate(-W / 2, -y)
                _texto(cv, s, y, z, cor, min(1, d / 0.12), 20); cv.restore()
            y += 200
        _texto(cv, "um episódio sobre a noite da virada", 500, 46, "#FBF8F3", min(1.0, max(0.0, (t - 2.4) / 0.5)), 8)
    S.custom(draw, screen=True)
    S.sfx(0.5, "fof", 0.7); S.sfx(1.1, "thud", 0.7); S.sfx(1.2, "fogo_longe1", 0.6); S.sfx(2.2, "fogo_longe2", 0.7)
    S.t = 5.0
    c.fim(0.0, 0.4)
    return S


# ============================================================ capítulo 1
def build_turma(k=1.0):
    c = Noite("ep4_03_turma", "quintal", 1, "A turma do quintal", k, ceu="tarde")
    S, u = c.S, c.u; S.fade_in = 0.5
    P, V, L, G, Z, J = turma(c)
    fora = c.x(-4.3)
    Z.pose(-1, 0, x=fora, y=c.fl - 2.2 * u, voa=1.0, facing=1.0)
    c.roteiro("turma", [P, V, L, G, Z, J], (0.1, 6.0)); c.cam(0.1, 6.4, t=0, zoom=0.9)
    c.espera(0.5)
    c.diz(cam=None)
    a, b = c.diz(larg=5.0); G.pose(a, 0.3, abana=0.6)
    a, b = c.diz(cara="surpreso"); V.pose(a + 0.5, 0.4, rabo=-0.6, orelha=-0.5, abana=0.0)
    a, b = c.diz(); P.pose(a, 0.15, senta=0.0); P.pula(a + 0.9, 0.12, 0.35); V.face(b - 0.4, "medo"); V.pose(b - 0.4, 0.4, abaixa=1.0, treme=0.6)
    c.diz(cam=(-0.8, 3.6), reage=False)
    a, b = c.diz(cara="normal", reage=False); V.pose(a, 0.3, abaixa=0.0, treme=0.0, orelha=0.2, rabo=0.3)
    a, b = c.diz(cam=(-1.5, 2.9)); P.pose(a, 0.3, head_rot=-6); P.face(a, "deboche"); P.pose(b, 0.2, head_rot=0)
    a, b = c.diz(cara="normal"); P.pula(b - 0.5, 0.14, 0.3)
    c.diz(cara="deboche", larg=5.0)
    a, b = c.diz(cam=(1.9, 5.0)); G.pose(a + 1.0, 0.3, lid=0.6); G.pose(b, 0.2, lid=0.0)
    a, b = c.diz(cam=(0.0, 6.0), cara="surpreso", reage=False)
    Z.key(a, 1.5, "io", x=c.x(1.0), y=c.fl - 1.9 * u); S.sfx(a, "whoosh_up", 0.4)
    Z.key(a + 1.6, 0.8, "io", x=c.x(1.52), y=c.fl - 0.325 * u); Z.pose(a + 2.4, 0.1, voa=0.0, facing=-1.0); S.sfx(a + 2.4, "tok", 0.6)
    for q in (P, V, J):
        q.pose(a + 0.3, 0.3, gaze_y=-0.7, gaze_x=0.4); q.pose(b, 0.3, gaze_y=0.0)
    c.t = max(c.t, a + 2.7)
    c.diz()
    a, b = c.diz(cara="alegre"); J.pose(a, 0.2, senta=0.0, abana=1.0)
    a, b = c.diz(cam=(0.1, 5.8), cara="surpreso")
    for q in (P, V, J):
        q.face(b - 0.5, "surpreso"); q.pose(b - 0.5, 0.2, orelha=0.8, abana=0.0)

    a, b = c.diz(cam=(1.2, 3.4))
    L.pose(b - 0.05, 0.3, "in", casco=1.0); Z.pose(b - 0.05, 0.3, y=c.fl - 0.27 * u); Z.face(b, "surpreso"); S.sfx(b + 0.2, "tok", 0.8)
    a, b = c.diz(cam=None); L.pose(b - 0.3, 0.4, casco=0.0); Z.pose(b - 0.3, 0.4, y=c.fl - 0.325 * u)
    return c.fecha_cena(0.6)


def build_caixa(k=1.0):
    c = Noite("ep4_04_caixa", "vila_festa", 2, "A caixa do Seu Nilo", k, ceu="tarde")
    S, u = c.S, c.u
    N = c.ator("nilo", 1.75, -1, 1.4, cara="grin")
    T = c.ator("tiao", -0.55, 1, 1.5, cara="happy")
    A = c.ator("lara", -1.35, 1, 1.3, cara="happy")
    D = c.ator("davi", 0.1, 1, 1.6, cara="happy")
    U = c.ator("luciana", -2.35, 1, 1.1, cara="happy")
    caixa(c, 0.98, 1.0)
    c.roteiro("caixa", [N, T, A, D, U], (-0.2, 6.6)); c.cam(-0.2, 6.8, t=0, zoom=0.92)
    c.espera(0.4); S.sfx(0.2, "crowd_murmur", 0.25)
    c.diz(cam=None)
    a, b = c.diz(gesto="offer"); T.jump(b - 0.5, h=0.2); D.jump(b - 0.3, h=0.22)
    c.diz(cara="joy", gesto="cheer")
    a, b = c.diz(gesto="point_up")
    c.diz(); a, b = c.diz(); D.jump(a, h=0.22)
    c.diz(cam=(-0.2, 6.4), cara="joy", gesto="cheer")
    t0 = c.t
    a, b = c.diz(cam=None)
    a, b = c.diz(cam=(-0.3, 6.6), cara="worried", gesto="shrug")
    a, b = c.diz(cam=None, cara="joy", gesto="shrug"); T.face(b, "smug")
    a, b = c.diz(cam=None)
    return c.fecha_cena(0.7)


# ============================================================ capítulo 2
def build_sala(k=1.0):
    c = Noite("ep4_05_sala", "sala_cida", 2, "O ano passado", k, ceu=False)
    S, u = c.S, c.u
    A = c.ator("cida", 1.05, -1, 1.2, cara="happy")
    T = c.ator("tiao", -0.15, 1, 1.4, cara="happy")
    B = c.ator("bia", -2.45, 1, 1.3, cara="happy")
    J = c.bicho("joaozinho", -1.3, 1, 1.6, "feliz", senta=1.0, abana=1.0)

    c.roteiro("sala", [A, T, B, J], (-0.2, 6.0)); c.cam(0.6, 7.0, t=0, zoom=0.97)
    inscreva(S, 0.35)     # Tião pequeno no canto direito; a câmera fica aberta até ele sair
    solta = [1e9]     # a toalha branca entre os dois
    def toalha(cv, t):
        x0, y0 = A.rig.hand_world(S._actor_pose(A, t), "r")
        if t > solta[0]:          # ele largou: a toalha fica dobrada na mão da tia
            q = skia.Path(); q.addRoundRect(skia.Rect.MakeXYWH(x0 - 0.13 * u, y0 - 0.03 * u, 0.26 * u, 0.42 * u), 0.04 * u, 0.04 * u)
            cv.drawPath(q, P_line(0.045 * u)); cv.drawPath(q, P_fill("#FBF8F3")); return
        x1, y1 = T.rig.hand_world(S._actor_pose(T, t), "r")
        q = skia.Path(); q.moveTo(x0, y0); q.quadTo((x0 + x1) / 2, max(y0, y1) + 0.22 * u, x1, y1); q.lineTo(x1, y1 + 0.42 * u)
        q.quadTo((x0 + x1) / 2, max(y0, y1) + 0.66 * u, x0, y0 + 0.42 * u); q.close()
        cv.drawPath(q, P_line(0.045 * u)); cv.drawPath(q, P_fill("#FBF8F3"))
    S.custom(toalha, z=1.5)
    for q in (A, T):
        q.pose(-1, 0, rs=62, re=14, hand_r="grip")
    c.espera(0.4)
    c.diz(cam=None, gesto=None)
    a, b = c.diz(cam=None, gesto=None, cara="joy"); T.jump(a + 0.4, h=0.12)
    f = B.walk(b - 0.4, c.x(-2.15), 0.7)
    a, b = c.diz(cam=None, cara="worried", gesto="offer")
    J.face(b - 0.3, "surpreso"); J.pose(b - 0.3, 0.2, orelha=0.7)
    a, b = c.diz(cam=(-0.5, 5.1), gesto=None, cara="neutral"); T.turn(a - 0.1, -1); solta[0] = a - 0.1; T.pose(a - 0.1, 0.2, rs=14, re=14)
    A.pose(a - 0.1, 0.2, rs=30, re=40)
    c.clima = "serio"
    c.diz(cam=None, cara="sad", gesto="offer"); J.pose(c.t - 0.5, 0.4, orelha=-0.5, abana=0.4)
    c.diz(cam=(1.25, 3.6), cara="sad", gesto=None)
    a, b = c.diz(cam=(-0.5, 5.0), cara="smug", gesto="shrug")
    J.face(b - 1.2, "triste"); J.pose(b - 1.2, 0.5, orelha=-1.0, abana=0.15)
    c.diz(cam=(-1.2, 3.4))
    a, b = c.diz(cam=None, cara="triste"); J.pose(a, 0.3, head_rot=10)
    a, b = c.diz(cam=None); J.pose(a + 1.0, 1.0, abana=0.0, rabo=-1.0); J.pose(b - 1.4, 0.4, gaze_y=0.7, hy=3)
    S.move(a, b - a, c.x(-1.22), c.fl - 0.72 * u, 2.95 * u, ease="lin")
    return c.fecha_cena(0.9)


def build_plano(k=1.0):
    c = Noite("ep4_06_plano", "quintal", 1, "O plano", k, ceu="anoitecer")
    S, u = c.S, c.u
    P, V, L, G, Z, J = turma(c, "normal", abana=0.0, orelha=-0.3)
    P.pose(-1, 0, senta=0.0); V.pose(-2, 0, x=c.x(-1.35)); P.pose(-2, 0, x=c.x(-2.3))
    c.roteiro("plano", [P, V, L, G, Z, J], (0.1, 6.0)); c.cam(0.1, 6.0, t=0, zoom=0.92)
    c.espera(0.3)
    a, b = c.diz(cam=None); f = P.walk(a, c.x(-0.4), 1.3); P.pose(f, 0.1, facing=-1.0); V.pose(a + 0.2, 0.3, head_rot=6)
    c.diz(cara="normal"); a, b = c.diz(cam=None); P.pose(a - 0.1, 0.15, facing=-1.0)
    a, b = c.diz(cara="normal"); P.pose(b - 0.2, 0.3, hy=3, lid=0.6); P.pose(b + 0.5, 0.2, hy=0, lid=0.0)
    a, b = c.diz(cara="deboche", larg=5.0); G.pose(a + 1.2, 0.3, hy=-3); G.pose(b, 0.3, hy=0)
    a, b = c.diz(cara="alegre"); Z.pose(a, 0.1, voa=1.0); Z.key(a, 0.4, "out", y=c.fl - 1.0 * u); Z.key(b, 0.5, "io", y=c.fl - 0.325 * u); Z.pose(b + 0.5, 0.1, voa=0.0)
    c.t = max(c.t, b + 0.6)
    c.diz(cara="normal", cam=(1.0, 3.6))
    c.clima = "serio"
    a, b = c.diz(cam=(0.4, 3.4), cara="triste"); J.pose(a, 0.3, orelha=-0.8)
    a, b = c.diz(cam=(0.1, 6.0), reage=False)
    for q in (P, V, Z, L):
        q.pose(a + 0.2, 0.5, gaze_y=0.8, hy=2); q.face(a + 0.2, "triste")
    a, b = c.diz(cam=(0.4, 3.4), cara="normal"); J.pose(a - 0.1, 0.3, senta=0.0, orelha=0.3, rabo=0.2)
    J.walk(b - 0.5, c.x(-1.2), 1.0)
    return c.fecha_cena(0.6)


def build_au(k=1.0):
    c = Noite("ep4_07_au", "quintal", 2, "Au, au", k)
    S, u = c.S, c.u
    T = c.ator("tiao", -0.95, 1, 1.0, cara="happy")
    J = c.bicho("joaozinho", 0.15, -1, 1.2, "triste", orelha=-0.4, rabo=0.0, gaze_y=-0.4)
    B = c.S.prop("ball", 0, 0, z=1.3, scale=0.8); B.attach(-1, T, "l", blend=0)
    c.roteiro("au", [T, J], (-0.4, 4.4), "serio"); c.cam(-0.4, 4.4, t=0, zoom=0.92)
    c.espera(0.3)
    c.diz(cam=(-0.1, 3.4)); c.diz(cam=(-0.4, 4.4))
    a, b = c.diz(cam=None, cara="surpreso", reage=False)
    for d in (0, 0.5, 0.95, 1.4):
        J.pula(a + d, 0.06, 0.2)
    c.clima = "alegre"
    a, b = c.diz(cara="grin", gesto=None)
    T.arms(b - 1.0, "point", 0.2); B.move(b - 0.85, 0.7, c.x(1.3), c.fl - 0.09 * u, rot=540, arc=0.6 * u)
    J.pose(b - 0.7, 0.2, gaze_x=-0.8); T.arms(b - 0.1, "relax", 0.3)
    a, b = c.diz(cam=(0.1, 4.2), cara="surpreso"); J.pose(a, 0.12, facing=1.0); J.pose(a + 0.9, 0.12, facing=-1.0)
    f = J.walk(b - 2.6, c.x(0.95), 1.6); J.walk(b - 1.1, c.x(0.2), 1.6)
    a, b = c.diz(cara="joy", gesto="cheer")
    c.clima = "serio"
    c.diz(cam=None, cara="surpreso")
    a, b = c.diz(cam=(-0.2, 4.6)); T.pose(a, 0.4, rs=52, re=8); J.pose(a + 0.4, 0.5, senta=1.0, orelha=-0.8, hy=2); J.face(a + 0.4, "triste")
    for i in range(3):
        T.pose(a + 0.6 + i * 0.6, 0.3, rs=60); T.pose(a + 0.9 + i * 0.6, 0.3, rs=52)
    return c.fecha_cena(0.6)


# ============================================================ capítulo 3
def build_teste(k=1.0):
    c = Noite("ep4_08_teste", "vila_festa", 2, "Só um pra testar", k)
    S, u = c.S, c.u
    N = c.ator("nilo", 1.95, -1, 1.4, cara="grin")
    T = c.ator("tiao", -0.55, 1, 1.5, cara="happy")
    A = c.ator("lara", -1.35, 1, 1.3, cara="happy")
    D = c.ator("davi", 0.15, 1, 1.6, cara="grin")
    U = c.ator("luciana", -2.35, 1, 1.1, cara="worried")
    c.branco(N, A, D, U)
    c.roteiro("teste", [N, T, A, D, U], (-0.1, 6.8)); c.cam(-0.1, 6.8, t=0, zoom=0.95); c._corte = 99
    c.espera(0.3)
    c.diz(cam=None, gesto="point_up")
    a, b = c.diz(cam=None, cara="joy", gesto="cheer"); D.jump(a, h=0.2); D.jump(a + 0.8, h=0.2)
    c.diz(cam=(-1.3, 4.6), cara="worried", gesto="shrug")
    a, b = c.diz(cam=(0.0, 6.9), cara="grin", gesto=None); N.arms(a, "give", 0.3)
    tubo(c, 1.3, a + 0.3, b + 0.55); S.sfx(b - 0.1, "faiscas", 0.35); S.sfx(b + 0.05, "rojao", 0.5)
    N.arms(b, "relax", 0.3); N.look(b + 0.2, gx=0.1, gy=-0.9, head=-12)
    t = b + 1.3; c.fogo(t, 0.3, 3.2, CORES[0], 0.8, "fogo1", 1.0); c.tremor(t, 0.4)
    for q in (T, A, D):
        q.look(b + 0.3, gx=0.3, gy=-0.9, head=-12); q.face(t, "joy"); q.arms(t, "cheer", 0.2); q.jump(t + 0.2, h=0.25); q.look(t + 1.6, gx=0.4, gy=0, head=0)
    U.face(t, "shock"); U.arms(t, "ears", 0.2); U.arms(t + 2.0, "relax", 0.4)
    S.sfx(t + 0.5, "crowd_cheer", 0.3)
    c.t = t + 1.3
    c.diz(cam=None, cara="joy", gesto=None)
    c.diz(cam=None)
    return c.fecha_cena(0.2)


def build_susto(k=1.0):
    c = Noite("ep4_09_susto", "quintal", 6, "Do lado de lá", k)
    S, u = c.S, c.u
    P, V, L, G, Z, J = turma(c, "normal", senta=1.0, abana=0.0)
    c.roteiro("susto", [P, V, J], (0.1, 6.0), "medo"); c.cam(0.1, 6.0, t=0, zoom=0.96); c._corte = 99
    t = 0.7; c.fogo(t, 0.5, 2.75, CORES[0], 0.7, "fogo1", 1.0); c.tremor(t, 0.7, 0.05)
    for q in (P, V, J, G):
        q.pula(t + 0.05, 0.22, 0.4); q.face(t, "medo"); q.pose(t, 0.15, senta=0.0, orelha=-1.0, rabo=-0.8, abana=0.0, treme=0.9)
    G.pose(t + 0.4, 0.3, abaixa=0.6, rabo=1.0); V.pose(t + 0.45, 0.3, abaixa=1.0); L.pose(t, 0.15, "in", casco=1.0)
    Z.pose(t, 0.1, voa=1.0); Z.key(t + 0.1, 1.4, "in", x=c.x(-3.9), y=c.fl - 2.7 * u); Z.face(t, "surpreso")
    J.walk(t + 0.5, c.x(-0.1), 1.8); J.walk(t + 1.1, c.x(0.7), 1.8)
    c.t = t + 1.3; c._corte = -9
    c.diz(cara="medo", reage=False)
    c.fogo(c.t, -0.6, 2.8, CORES[3], 0.5, "fogo2", 0.45)
    a, b = c.diz(cara="surpreso", reage=False); P.pula(a, 0.1, 0.3); P.face(a + 1.6, "medo"); P.walk(b - 0.7, c.x(-3.9), 2.2)
    a, b = c.diz(cam=(0.5, 3.6), cara="medo", reage=False); J.pose(a, 0.2, head_rot=8); f = J.walk(b - 0.4, c.x(1.3), 1.8)
    t1 = max(f, b) + 0.15
    for q in (J, L, G, Z, P):
        q.pose(t1, 0, visible=0.0)
    D = c.dentro_casinha(t1); c.t = t1 + 0.4
    c.perto(1.78, 0.62, 2.9, t=t1); S.sfx(t1 + 0.1, "choro3", 0.45)
    a, b = c.diz(cam=None); c.diz(cam=None); a, b2 = c.diz(cam=None)
    S.move(t1 + 0.5, b2 - t1, c.x(1.74), c.fl - 0.46 * u, 1.6 * u, ease="lin")
    t, i = t1 + 2.4, 0
    while t < b2 - 1:
        c.fogo(t, 0.6 + i % 3, 3.2, CORES[(i * 2) % 6], 0.5, ("fogo_longe1", "fogo_longe2")[i % 2], 0.55)
        D.pula(t, 0.03, 0.2); D.pose(t, 0.08, lid=1.0); D.pose(t + 0.35, 0.15, lid=0.0); t += 3.1; i += 1
    return c.fecha_cena(0.5)


def build_estrela(k=1.0):
    c = Noite("ep4_10_estrela", "quintal", 7, "A estrela", k)
    S, u = c.S, c.u
    T = c.ator("tiao", -2.3, 1, 1.0, cara="worried")
    D = c.dentro_casinha(-1, 1e9, "medo", gaze_x=0.6)
    c.roteiro("estrela", [T], (1.1, 4.6), "serio"); c.cam(0.3, 5.2, t=0, zoom=0.94); c._corte = 99
    f = T.walk(0.1, c.x(0.85), 1.5); passos(c, 0.1, f)
    c.espera(0.9)
    a, b = c.diz(cam=None, gesto=None); c.t = max(c.t, f + 0.1)
    c.baixa(T, c.t - 0.1, "joelhos", 0.5); T.look(c.t, gx=0.8, gy=0.5, head=8)
    a, b = c.diz(cam=(1.5, 3.4)); S.sfx(a + 0.5, "choro2", 0.35)
    a, b = c.diz(cam=None, gesto=None, cara="sad"); T.pose(a, 0.5, "io", rs=58, re=6)
    a, b = c.diz(cam=None, gesto=None, cara="sad"); T.look(b - 0.8, gx=0.2, gy=-0.8, head=-12)
    # estrela cadente no céu
    ts = c.t + 0.5

    def estrela(cv, t):
        d = (t - ts) / 1.5
        if 0 <= d < 1.25:
            x, y = c.x(-2.6 + 4.6 * d), c.fl - (4.1 - 1.0 * d) * u
            for i in range(26):
                cv.drawCircle(x - i * 0.035 * u, y - i * 0.0076 * u, (0.035 - 0.0012 * i) * u, _mais("#FFF1B8", 220 * (1 - i / 26) * min(1, (1.25 - d) * 5)))
            luz(cv, x, y, 0.45 * u, "#FFE9A0", 200 * min(1, (1.25 - d) * 5))
    S.custom(estrela, z=-50)
    c.perto(0.0, 3.2, 4.4, t=c.t - 0.1); S.sfx(ts, "plim", 0.6); S.sfx(ts + 0.6, "sting_up", 0.4)
    c.espera(0.3)
    a, b = c.diz(cam=None); c.t = max(c.t, ts + 1.8)
    # brilho cai no Tião
    c.cam(1.3, 3.8, t=c.t - 0.12); t2 = c.t

    def brilho(cv, t):
        d = t - t2
        if d > 0:
            for i in range(26):
                q = (d * 0.35 + i / 26) % 1; an = i * 2.4
                cv.drawCircle(c.x(0.85) + math.sin(an + d) * 0.45 * u, c.fl - (1.9 - 1.7 * q) * u, (0.012 + 0.012 * math.sin(t * 9 + i)) * u, _mais("#FFE9A0", 240 * math.sin(math.pi * q) * min(1, d * 2)))
    S.custom(brilho, z=5); S.sfx(t2 + 0.2, "ding", 0.35)
    T.look(t2, gx=0.0, gy=-0.4, head=-4); T.face(t2 + 0.6, "surprised")
    c.diz(cam=None)
    return c.fecha_cena(0.6, 0.5)
