"""EP07 · parte B: primeiros salvamentos, a chegada do monstro e o resgate."""
import math
import skia
from rig import P_fill, P_line
from seqs.ep7_base import *
from seqs.ep7_base import _raios, _G, _lascas


def build_ajuda(k=1.0):
    c = Heroi("ep7_08_ajuda", "parquinho", "O primeiro dia de herói", k); S, u = c.S, c.u; S.fade_in = 0.3; S.keep_feet = False
    G = (-1.62, 2.62); D = c.ator("davi", -0.2, -1, 1.2, cara="sad"); L = c.ator("lara", 0.8, -1, 1.1, cara="happy"); T = c.tiao(-4.6, 1, 1.4, "grin", heroi=True)
    pega = [1e9]; mao = lambda t: T.rig.hand_world(S._actor_pose(T, t), "r"); dada = [1e9]; md = lambda t: (lambda l, r: ((l[0] + r[0]) / 2, (l[1] + r[1]) / 2))(D.rig.hand_world(S._actor_pose(D, t), "l"), D.rig.hand_world(S._actor_pose(D, t), "r"))

    def bola(cv, t):
        x, y = c.x(G[0]), c.fl - G[1] * u
        if t > pega[0]:
            q = min(1, (t - pega[0]) / 0.35); hx, hy = mao(t); x, y = x + (hx + 0.1 * u - x) * q, y + (hy - 0.12 * u - y) * q
        if t > dada[0]:
            q = min(1, (t - dada[0]) / 0.3); hx, hy = mao(dada[0]); hx += 0.1 * u; hy -= 0.12 * u; dx, dy = md(t); x, y = hx + (dx - hx) * q, hy + (dy - hy) * q
        desenha_bola(cv, x, y, 0.17 * u, t * 0 + (t - pega[0]) * 300 if pega[0] < t < pega[0] + 0.35 else 0)
    S.custom(bola, z=1.55); c.roteiro("ajuda", [T, D, L], (-0.4, 6.0)); c.plano(0, -0.8, 1.62, 6.6, ate=5, zoom=0.96); c.espera(0.3)
    a, b = c.diz(cam=None); T.pose(-1, 0, y=c.fl - 2.6 * u); c.pose_voo(T, -1, 0); c.voa(T, a + 0.3, 1.0, -1.75, 1.4, 40); f = c.pousa(T, a + 1.3, -1.35, 0.35); T.pose(f + 0.3, 0.3, ls=-60, le=-85, rs=60, re=85); T.face(f + 0.3, "smug"); S.sfx(a + 0.3, "whoosh_down", 0.5); D.startle(f)
    c.t = max(c.t, f + 0.3); a, b = c.diz(cam=(-0.3, 5.2), cara="joy", gesto="point"); L.face(a + 0.4, "surprised"); D.jump(a, h=0.14)
    a, b = c.diz(cam=None, cara="smug", gesto=None); c.plano(a - 0.1, -0.8, 1.62, 6.4, ate=b + 0.5); g = b - 0.35; T.turn(a + 0.3, 1); T.pose(g - 0.3, 0.2, rs=150, re=0, ls=-10, le=20); T.look(g - 0.4, gx=0.1, gy=-0.8, head=-8)
    c.teia(T, g, g + 0.55, lambda t: (c.x(G[0]), c.fl - G[1] * u) if t < g + 0.3 else (lambda h: (h[0] + (c.x(G[0]) - h[0]) * max(0, 1 - (t - g - 0.3) / 0.35), h[1] + (c.fl - G[1] * u - h[1]) * max(0, 1 - (t - g - 0.3) / 0.35)))(mao(t))); pega[0] = g + 0.3; S.sfx(g + 0.62, "pop", 0.4); T.look(g + 0.7, gx=0.6, gy=0.1, head=0); T.pose(g + 0.75, 0.3, rs=80, re=10)
    dada[0] = g + 1.15; D.pose(g + 0.9, 0.25, rs=70, re=20, ls=70, le=20); D.pose(g + 0.9, 0, hand_l="grip", hand_r="grip"); S.sfx(g + 1.4, "fof", 0.4); c.t = g + 1.45
    a, b = c.diz(cam=(-0.3, 5.0), cara="joy", gesto=None); D.jump(a, h=0.16); T.pose(a, 0.3, ls=-60, le=-85, rs=60, re=85)
    a, b = c.diz(cam=(-0.2, 5.0), cara="smug", gesto="think"); T.face(b - 0.6, "worried"); a, b = c.diz(cam=(-0.5, 4.8), cara="worried", gesto="shrug"); T.look(b - 1.0, gx=0, gy=0); T.face(b - 0.9, "smug")
    a, b = c.diz(cam=(-0.2, 5.0), cara="smug", gesto="point"); a, b = c.diz(cam=None, cara="worried", gesto=None); c.plano(a - 0.1, -0.8, 1.62, 6.6)
    v = b - 0.35; T.turn(v - 0.4, 1); T.pose(v - 0.2, 0.2, squash=0.7); c.pose_voo(T, v, 0.2); T.pose(v, 0.75, "in", x=c.x(3.0), y=c.fl - 3.9 * u, tilt=48, squash=1.0); T.pose(v + 0.76, 0, visible=0.0); S.sfx(v, "whoosh_up", 0.7); D.turn(v + 0.4, 1); L.turn(v + 0.3, 1); D.look(v + 0.5, gx=0.5, gy=-0.7); L.look(v + 0.4, gx=0.5, gy=-0.7)
    h = v + 1.15; S.sfx(h, "boom", 0.45); S.sfx(h + 0.05, "creak", 0.3); c.tremor(h, 0.5, 0.05); D.startle(h); L.startle(h); c.poeira(h, c.x(2.5), c.fl - 2.4 * u, 0.7, cor="#8FD68A", z=0.3)
    c.t = h + 0.5; a, b = c.diz(cam=None, reage=False); L.face(b - 0.3, "smug"); L.look(b - 0.2, gx=0, gy=0)
    return c.fecha_cena(0.7)


POSTE = (0.42, 3.05)


def build_gata(k=1.0):
    c = Heroi("ep7_09_gata", "cidade_q", "A cidade inteira", k, ceu="dia"); S, u = c.S, c.u; S.fade_in = 0.3; S.keep_feet = False; c.nuvens()
    px, py = c.st.at(*POSTE_M, 3.05); N = c.ator("nilo", 0.95, -1, 1.1, cara="worried"); T = c.tiao(-4.2, 1, 1.4, "grin", heroi=True)
    G = c.bicho("sardinha", 0, -1, 0.9, "medo", y=py, treme=0.7); G.pose(-2, 0, x=px); G.sombra = False
    c.roteiro("gata", [T, N], (0, 6)); c.el["sardinha"] = G; c.plano(0, 0.1, 1.95, 7.6, ate=4, zoom=0.98); c.espera(0.35); T.pose(-1, 0, y=c.fl - 3.4 * u); c.pose_voo(T, -1, 0)
    a, b = c.diz(cam=None, cara="worried", gesto="reach", reage=False); N.look(a, gx=0.4, gy=-0.9, head=-12)
    a, b = c.diz(cam=None, cara="smug", gesto=None, reage=False); c.voa(T, a - 0.3, 0.9, -1.0, 2.0, 0, ls=-10, le=-30, rs=95, re=10, lt=-6, lk=20, rt=8, rk=30, reach=1.0); T.look(a + 0.7, gx=0.4, gy=0.1); N.look(a + 0.4, gx=0.6, gy=-0.5); m = a + 1.5; T.face(m, "worried"); T.face(b - 0.3, "smug")
    c.flutua(T, a + 0.7, b + 0.1, 2.0); g = b + 0.15; T.pose(g - 0.2, 0.15, rs=118, re=0); peg = g + 0.35; cam = lambda t: (G.get("x", t), G.get("y", t) - 0.25 * u); c.teia(T, g, g + 0.85, cam, splash=0.3)
    G.pose(peg, 0.5, "io", x=c.x(-0.45), y=c.fl - 2.0 * u); G.face(peg, "surpreso"); T.pose(g + 0.95, 0, tilt=0); c.pousa(T, g + 0.95, -0.35, 0.5); G.pose(g + 0.95, 0.5, "in", x=c.x(0.15), y=c.fl); G.pose(g + 1.5, 0.2, treme=0.0); G.face(g + 1.5, "alegre"); T.arms(g + 1.6, "relax", 0.3); N.look(g + 1.5, gx=0.5, gy=0.6); N.face(g + 1.2, "joy")
    c.t = g + 1.7; a, b = c.diz(cam=(0.2, 4.9), cara="joy", gesto="offer"); G.walk(a + 0.5, c.x(0.45), 0.8)
    # o carro sem freio
    a, b = c.diz(cam=None, reage=False); c.plano(a - 0.1, 0.1, 1.95, 7.6, ate=b + 0.4, zoom=0.97)
    for q in (N, G):
        q.pose(a - 0.1, 0, visible=0.0)
    T.pose(a - 0.1, 0, x=c.x(2.3), facing=-1); T.face(a, "determined"); g = a + 1.15; par = g + 0.75; T.pose(g - 0.3, 0.2, rs=88, re=0, ls=80, le=5); T.pose(g, 0, hand_r="grip", hand_l="grip"); T.pose(g + 0.2, 0.2, lean=-14, rt=-20, lt=12); T.face(g + 0.2, "grit")
    X = lambda t, a=a, g=g, par=par: -4.9 + 3.6 * min(1, (t - a) / (g + 0.1 - a)) + 1.7 * (1 - (1 - min(1, max(0, (t - g - 0.1) / (par - g)))) ** 2)
    fora = [1e9]

    def auto(cv, t, a=a, par=par):
        if a - 0.1 <= t < fora[0]:
            cv.save(); cv.translate(c.x(X(t)), c.fl); cv.scale(M * u * 1.35, M * u * 1.35); cv.rotate(-3 * math.sin(min(1, max(0, (t - par) / 0.35)) * math.pi)); carro(cv, "#F28A3C", X(t) * 260); cv.restore()
    S.custom(auto, z=1.2); c.teia(T, g, b + 6, lambda t: (c.x(X(t)) + 0.88 * u, c.fl - 0.45 * u), splash=0.22); S.sfx(a + 0.2, "whoosh_up", 0.3); S.sfx(g + 0.25, "creak", 0.35); S.sfx(par, "fof", 0.5)
    for i in range(5):
        c.poeira(g + 0.2 + i * 0.12, c.x(X(g + 0.2 + i * 0.12) + 0.5), c.fl, 0.3, 4, 0.6, z=1.3, seed=i); T.pose(g + 0.3 + i * 0.12, 0.1, "lin", x=c.x(2.3 + 0.05 * i))
    fio = S.items[-7:]; T.pose(par + 0.1, 0.3, lean=0, rt=0, lt=0); c.t = max(c.t, par + 0.2)
    a, b = c.diz(cam=(1.0, 5.6), cara="happy", gesto=None, reage=False); T.pose(a, 0.3, rs=60, re=20); T.look(b - 0.6, gx=0, gy=0); T.face(b - 0.6, "smug")
    # jornais
    a, b = c.diz(cam=None, reage=False); c.plano(a - 0.1, 0.0, 2.4, 9.2, ate=b + 0.4, zoom=0.97); fora[0] = a - 0.1
    for q in S.items:
        if hasattr(q, "fn") and q.z == T.z + 0.05:
            f0 = q.fn; q.fn = (lambda f: lambda cv, t: f(cv, t) if t < fora[0] else None)(f0)
    N.pose(a - 0.1, 0, visible=1.0, x=c.x(2.1), facing=-1); G.pose(a - 0.1, 0, visible=1.0, x=c.x(2.9), facing=-1); J = [N]
    for q, x, d in (("cida", -2.9, 1), ("davi", -1.7, 1), ("lara", 1.0, -1)):
        w = c.ator(q, x, d, 1.1, cara="joy", visible=0.0); w.pose(a - 0.1, 0, visible=1.0); J.append(w)
    for i, w in enumerate(J):
        w.arms(a + 0.1 * i, "cheer", 0.3); w.face(a, "joy"); w.look(a, gx=0.3, gy=-0.8, head=-8)
        for j in range(4):
            w.jump(a + 0.3 + j * 0.75 + 0.1 * i, h=0.13)
    c.pose_voo(T, a - 0.1, 0); T.pose(a - 0.1, 0, x=c.x(-5.6), y=c.fl - 3.2 * u, tilt=70, facing=1, lean=0); T.face(a, "joy"); c.voa(T, a, b - a + 0.3, 5.7, 3.9, 74); S.sfx(a, "whoosh_up", 0.5); S.sfx(a + 0.4, "crowd_cheer", 0.35)
    # a montanha
    a, b = c.diz(cam=None, reage=False); n = a - 0.1

    def montanha(cv, t):
        if t < n:
            return
        from scene import W, H
        d = t - n; tr = math.sin(t * 55) * 7 * (d > 1.6); cv.save(); cv.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Shader=skia.GradientShader.MakeLinear([skia.Point(0, 0), skia.Point(0, H)], [C("#4A4C9E"), C("#B06FA8"), C("#F6A67C")], [0, 0.6, 1])))
        z = 1 + 0.05 * d; cv.translate(W / 2 + tr, H); cv.scale(z, z)
        for pts, cor, luzc in ((((-1300, 0), (-760, -520), (-300, 0)), "#6A5E98", "#7F73AE"), (((300, 0), (820, -470), (1300, 0)), "#6A5E98", "#7F73AE"), (((-720, 0), (-130, -820), (90, -760), (760, 0)), "#554A80", "#6C5F9A")):
            q = skia.Path(); q.moveTo(*pts[0]); [q.lineTo(*p) for p in pts[1:]]; q.close(); cv.drawPath(q, P_line(16)); cv.drawPath(q, P_fill(cor)); q2 = skia.Path(); q2.moveTo(*pts[0]); q2.lineTo(*pts[1]); q2.lineTo(pts[1][0] + 60, pts[1][1] * 0.45); q2.lineTo(pts[1][0] - 60, 0); q2.close(); cv.drawPath(q2, P_fill(luzc))
        g = skia.Path(); g.moveTo(-270, 0); g.cubicTo(-270, -330, 270, -330, 270, 0); g.close(); cv.drawPath(g, P_line(16)); cv.drawPath(g, P_fill("#1E1636")); ab = min(1, max(0, (t - b + 1.1) / 0.25))
        pis = 0 if (t - b + 0.45) % 9 < 0.14 else 1
        for sx in (-1, 1):
            cv.save(); cv.translate(sx * 78, -130); cv.scale(1, max(0.02, ab * pis)); cv.drawOval(skia.Rect.MakeLTRB(-46, -40, 46, 40), P_fill("#FFB13B")); cv.drawOval(skia.Rect.MakeLTRB(-24, -20, 10, 26), P_fill("#321A38")); cv.restore()
            if ab > 0:
                cv.drawLine(sx * 78 - 50 * -sx * -1, -130 - 52, sx * 78 - 40 * sx, -130 - 30, P_line(12, "#0F0A22"))
        cv.restore()
        for i in range(12):
            y = (i * 97 + d * (260 + 40 * (i % 4))) % (H + 100) - 50; x = 300 + (i * 353) % 1320; r = 12 + 5 * (i % 4)
            if d > 1.6:
                cv.drawCircle(x, y, r + 5, P_fill("#321A38")); cv.drawCircle(x, y, r, P_fill("#8E86A6"))
    S.custom(montanha, z=9, screen=True); S.sfx(n + 1.6, "desaba", 0.4); S.sfx(b - 1.1, "rugido", 0.25); S.sfx(n + 0.2, "whoosh_down", 0.3)
    return c.fecha_cena(0.7, abre=False)


POSTE_M = (0.35, 3.14)


def build_cortina(k=1.0):
    c = Heroi("ep7_10_cortina", "sala_sem_cortina", "O barulho", k); S, u = c.S, c.u; S.fade_in = 0.3; L = S.layer("sofa", (0, 0), z=0.5)
    C = c.ator("cida", 0.75, -1, 1.2, cara="surprised"); T = c.tiao(-0.55, 1, 1.4); B = c.ator("bia", -1.65, 1, 1.1, cara="happy"); c.roteiro("cortina", [T, B, C], (-0.4, 6.0)); c.cam(-0.3, 6.0, t=0, zoom=0.95); c._corte = 0; c.espera(0.4)
    a, b = c.diz(cam=None, cara="joy", gesto="point_up"); T.face(a + 1.6, "worried"); B.look(a + 2.2, gx=0.7, gy=0.3)
    a, b = c.diz(cam=(-0.5, 4.9), cara="worried", gesto=None); T.look(a + 0.6, gx=0, gy=0); T.face(b - 0.6, "smug"); T.arms(b - 0.5, "shrug", 0.2); T.arms(b + 0.3, "relax", 0.3)
    a, b = c.diz(cam=(0.0, 5.0), cara="happy", gesto="think"); C.look(b - 1.2, gx=0.5, gy=-0.4); T.face(b - 0.7, "shock"); B.face(b - 0.7, "worried")
    a, b = c.diz(cam=(-0.5, 5.0), cara="worried", gesto="offer"); a, b = c.diz(cam=None, cara="annoyed", gesto="point"); c.plano(a - 0.1, -1.0, 1.45, 6.2, ate=b + 0.3, zoom=0.95); T.look(a, gx=-0.6, gy=-0.3); B.look(a + 0.2, gx=-0.6, gy=-0.3)
    p = c.t
    for i in range(7):                                   # passos do monstro lá longe
        t = p + 0.1 + i * 1.15
        if t < p + 6.9:
            S.sfx(t, "boom", 0.3 + 0.02 * i); c.tremor(t, 0.35, 0.035 + 0.004 * i)
            for q in (C, T, B):
                q.jump(t, h=0.05, up=0.08, down=0.08)
    c.t = p + 0.6; a, b = c.diz(cam=(-0.3, 5.6), cara="scared", gesto=None); a, b = c.diz(cam=(0.0, 5.2), cara="happy", gesto="shrug"); a, b = c.diz(cam=(-0.4, 5.2), cara="scared", gesto="offer")
    a, b = c.diz(cam=(-0.4, 4.9), cara="shock", gesto=None); T.pose(a, 0.2, lt=14, lk=20, rt=-14, rk=20, ls=20, le=60, rs=20, re=60); a, b = c.diz(cam=(0.0, 5.2), cara="annoyed", gesto="offer")
    a, b = c.diz(cam=None, cara="shout", gesto=None); c.plano(a - 0.1, -0.7, 1.45, 6.6); T.pose(a, 0.2, lt=0, lk=0, rt=0, rk=0); T.arms(a, "panic", 0.2); T.jump(a, h=0.12); T.turn(b - 0.6, -1); T.walk(b - 0.4, c.x(-4.8), 3.4); S.sfx(b - 0.3, "whoosh_up", 0.4); B.turn(b - 0.2, -1); B.walk(b, c.x(-5.0), 3.0); C.face(b, "surprised")
    return c.fecha_cena(0.8)


def build_fome(k=1.0):
    c = Heroi("ep7_11_fome", "cidade_q", "O monstro de pedra", k, ceu="dia"); S, u = c.S, c.u; S.fade_in = 0.3; S.keep_feet = False; c.nuvens()
    Mo = c.monstro(8.4, 5.0); N = c.ator("nilo", -0.9, 1, 1.4, cara="surprised"); D = c.ator("davi", -3.0, 1, 1.5, cara="surprised"); L = c.ator("lara", -2.1, 1, 1.45, cara="surprised"); C_ = c.ator("cida", -3.9, 1, 1.3, cara="surprised")
    P = c.predios; c.roteiro("fome", [N], (0, 9)); c.el["monstro"] = Mo; G = 11.6
    c.plano(0, 0.4, 2.72, G - 0.7); w = Mo.walk(0.0, c.x(2.7), 1.5); c.espera(0.5); a, b = c.diz(cam=None, reage=False)
    for q in (N, D, L, C_):
        q.look(0.4, gx=0.6, gy=-0.7, head=-8)
    c.t = max(c.t, w + 0.1); a, b = c.diz(cam=None, reage=False); Mo.ruge(a - 0.1, min(1.1, b - a), 0.3)
    for q in (N, D, L, C_):
        q.startle(a)
    a, b = c.diz(cam=None, cara="shout", gesto="panic", reage=False)
    for i, q in enumerate((N, C_, L, D)):
        q.face(a + 0.1, "scared"); q.arms(a + 0.2 + 0.1 * i, "panic", 0.2); q.walk(a + 0.5 + 0.15 * i, c.x(-8.0), 2.9)
    S.sfx(a + 0.4, "patter", 0.3); a, b = c.diz(cam=None, reage=False); c.plano(a - 0.1, 0.9, 2.72, G - 0.9, ate=b + 2, zoom=0.98)
    Mo.pose(a + 1.8, 0, olho_x=-0.6, olho_y=0.1); S.move(a, 0.1, c.x(0.9), c.fl - 2.72 * u, (G - 0.9) * u)
    # vira para o prédio vermelho e come
    f = Mo.walk(b - 0.9, c.x(0.15), 1.5); a, b = c.diz(cam=None, reage=False); c.plano(a - 0.1, -1.0, 2.72, G - 1.0); Mo.look(a, gx=0.8, gy=-0.4)
    e = come(c, Mo, P[2], max(b - 0.1, f), 0.75, 5.2, 1.0); e = come(c, Mo, P[2], e - 0.25, 0.3, 6.6, 1.0); c.t = e - 0.1; a, b = c.diz(cam=None, reage=False); Mo.pose(a, 0.2, feliz=1.0); P[2].desaba(b - 0.1)
    # menta
    c.t = b + 0.9; Mo.turn(b + 0.2, 1); f = Mo.walk(b + 0.4, c.x(1.75), 1.7); a, b = c.diz(cam=None, reage=False); c.plano(a - 0.1, 2.0, 2.72, G - 1.0); e = come(c, Mo, P[4], max(b, f), -0.85, 5.0, 1.0); e = come(c, Mo, P[4], e - 0.3, -0.2, 6.0, 0.9); P[4].desaba(e - 0.2)
    c.t = e + 0.55; Mo.turn(e + 0.3, -1); a, b = c.diz(cam=None, reage=False); c.plano(a - 0.1, 0.6, 2.72, G - 0.8, ate=b + 2, zoom=0.98); f = Mo.walk(a, c.x(2.45), 1.2); e = come(c, Mo, P[3], b, 0.1, 3.4, 1.05); P[3].desaba(e - 0.2)
    c.t = e + 0.4; a, b = c.diz(cam=None, reage=False); c.plano(a - 0.1, -0.3, 3.1, 13.4, ate=b + 0.7, zoom=0.95); P[1].desaba(a + 0.5, 0.3); P[5].desaba(a + 1.5, 0.3); Mo.ruge(b - 0.6, 1.0, 0.35)
    return c.fecha_cena(0.7, abre=False)


def build_pessoas(k=1.0):
    c = Heroi("ep7_12_pessoas", "cidade_q", "Primeiro, as pessoas", k, ceu="dia"); S, u = c.S, c.u; S.keep_feet = False; c.nuvens()
    for i in (2, 3):
        c.predios[i].caido = True
    Mo = c.monstro(3.0, 5.0, z=0.4); Mo.look(0, gx=0.8, gy=-0.5); B = c.ator("bia", -4.2, 1, 1.2, cara="scared", scale=1.1); T = c.tiao(-2.1, 1, 1.4, "determined", heroi=True, scale=1.25); T.pose(-1, 0, y=c.fl - 4.6 * u, x=c.x(-5.2)); c.pose_voo(T, -1, 0); T.pose(-1, 0, tilt=100); f = c.pousa(T, 0.05, -1.9, 0.5)
    e = come(c, Mo, c.predios[4], 1.0, -0.7, 4.6, 0.9)
    c.roteiro("pessoas", [T, B], (0, 9)); c.plano(0, 0.1, 2.72, 11.4, ate=4, zoom=0.98); B.walk(0.0, c.x(-3.3), 2.0); c.t = 0.75
    a, b = c.diz(cam=None, cara="shock", gesto="point", reage=False); T.look(a, gx=0.6, gy=-0.6); a, b = c.diz(cam=(-2.3, 4.9), cara="determined", gesto="fists", reage=False); T.pose(b - 0.1, 0.2, squash=0.85)
    a, b = c.diz(cam=(-2.4, 4.9), cara="worried", gesto=None, reage=False); B.arms(a, "reach", 0.2); T.pose(a, 0.2, squash=1.0); T.arms(a, "relax", 0.3); T.turn(a + 0.4, -1); T.face(a + 0.5, "surprised"); B.arms(a + 1.2, "point_up", 0.3); T.turn(b - 0.5, 1); T.look(b - 0.4, gx=0.4, gy=-0.8, head=-10)
    a, b = c.diz(cam=(-2.3, 4.7), cara="determined", gesto=None, reage=False); T.turn(a, -1); T.look(a, gx=0.4, gy=-0.1, head=0); T.arms(a + 1.0, "point_up", 0.3); T.look(b - 1.5, gx=0, gy=0); v = b + 0.05; T.turn(v - 0.3, 1); c.plano(v - 0.25, 0.1, 2.72, 11.4); T.pose(v - 0.15, 0.15, squash=0.75); c.pose_voo(T, v, 0.15); T.pose(v, 0.8, "in", x=c.x(1.8), y=c.fl - 6.6 * u, tilt=30, squash=1.0); S.sfx(v, "whoosh_up", 0.8); c.poeira(v, c.x(-1.9), c.fl, 0.8); B.look(v + 0.2, gx=0.5, gy=-0.8, head=-10)
    return c.fecha_cena(0.55, abre=False)


def build_queda(k=1.0):
    c = Heroi("ep7_13_queda", "ceu_cidade", "Um em cada braço", k, ceu="dia"); S, u = c.S, c.u; S.keep_feet = False; c.nuvens(0.5, lista=((-5.5, 4.6, 0.6), (0.5, 5.4, 0.7), (5.0, 4.0, 0.5)))
    D = c.ator("davi", 0.3, 1, 1.2, cara="shock", scale=1.25); L = c.ator("lara", 1.6, -1, 1.1, cara="shock", scale=1.25); T = c.tiao(-8.0, 1, 1.4, "determined", heroi=True, scale=1.25); c.pose_voo(T, -1, 0); T.pose(-1, 0, y=c.fl - 2.6 * u, tilt=74)
    c.roteiro("queda", [T, D, L], (0, 8)); PEG = [1e9]

    def riscos(cv, t):                                   # linhas de queda
        if t < PEG[0]:
            for i in range(14):
                q = (i * 0.37 + t * 1.5) % 1; x = c.x(-5.5 + (i * 0.83 % 1) * 11); y = c.fl - (0.2 + 7 * q) * u; cv.drawLine(x, y, x, y - 0.8 * u, P_line(0.03 * u, "#FFFFFF", a=int(170 * math.sin(math.pi * q))))
    S.custom(riscos, z=0.2)
    for q, x0, y0, s in ((D, 0.3, 5.2, 1), (L, 1.7, 5.6, -1)):
        q.pose(-1, 0, y=c.fl - (y0 + 1.6) * u, tilt=0); q.pose(0, 1.0, "out", y=c.fl - (y0 - 1.6) * u); q.pose(1.0, 3.4, "lin", y=c.fl - (y0 - 2.9) * u); i = 0; t = 0.0
        while t < 4.6:
            q.pose(t, 0.16, "sine", ls=150 if i % 2 else 100, le=20, rs=205 if i % 2 else 150, re=-20, lt=26 if i % 2 else -16, rt=-16 if i % 2 else 26, lk=20, rk=30, tilt=s * (14 if i % 2 else 4)); t += 0.16; i += 1
    c.plano(0, 0.6, 3.0, 8.4); c.espera(0.4); a, b = c.diz(cam=None, cara="shock", gesto=None, reage=False); a, b = c.diz(cam=None, cara="shout", gesto=None, reage=False); c.plano(0.9, 0.2, 2.9, 9.0)
    a, b = c.diz(cam=None, cara="grin", gesto=None, reage=False); c.voa(T, a - 0.75, 0.7, -2.6, 3.3, 20); T.pose(a - 0.1, 0.12, rs=100, re=0, ls=80, le=5, reach=1.1); S.sfx(a - 0.6, "whoosh_up", 0.6); g = a + 0.08; PEG[0] = g + 0.3
    pd = lambda t: (D.get("x", t), D.get("y", t) - 0.6 * u); pl = lambda t: (L.get("x", t), L.get("y", t) - 0.7 * u); fim = g + 1.35
    c.teia(T, g, fim, pd, splash=0.34); c.teia(T, g + 0.08, fim + 0.05, pl, lado="l", splash=0.38)
    for q in (D, L):                                     # param de cair e são puxados
        for n in list(q.tracks):
            tr = q.tracks[n]; j = [i for i, z in enumerate(tr.t) if z <= PEG[0]]
            v = q.get(n, PEG[0])
            tr.t, tr.v, tr.e = tr.t[:len(j)], tr.v[:len(j)], tr.e[:len(j)]
            if n in ("y", "tilt", "ls", "rs", "le", "re", "lt", "rt", "lk", "rk"):
                tr.add(PEG[0], v, "lin")
        q.face(PEG[0], "surprised")
    pux = g + 0.85; S.sfx(pux, "stretch", 0.35); T.pose(pux, 0.5, "io", x=c.x(-1.0), y=c.fl - 2.6 * u, tilt=0, lt=-8, lk=30, rt=10, rk=40, ls=-88, le=-14, rs=88, re=14, reach=1.0); T.look(pux, gx=0, gy=0)
    D.pose(pux, 0.5, "io", x=c.x(-0.02), y=c.fl - 2.72 * u, tilt=4, ls=70, le=20, rs=-10, re=20, lt=10, rt=-6, lk=30, rk=40, facing=-1); L.pose(pux, 0.5, "io", x=c.x(-2.05), y=c.fl - 2.62 * u, tilt=-4, ls=-10, le=10, rs=70, re=20, lt=10, rt=-6, lk=30, rk=40, facing=1)
    c.t = max(c.t, pux + 0.55); c.plano(pux + 0.35, -0.9, 3.35, 5.6, ate=pux + 4, zoom=0.95); fl = pux + 0.55; ts = fl; i = 0
    while ts < fl + 9:
        for q, zz in ((T, 2.6), (D, 2.72), (L, 2.62)):
            q.pose(ts, 0.5, "sine", y=c.fl - (zz + (0.06 if i % 2 else -0.05)) * u)
        ts += 0.5; i += 1
    a, b = c.diz(cam=None, cara="joy", gesto=None, reage=False); a, b = c.diz(cam=None, cara="determined", gesto=None, reage=False); D.pose(a + 0.8, 0.1, lid=1.0); L.pose(a + 0.8, 0.1, lid=1.0); D.pose(b - 0.4, 0.1, lid=0.0); D.look(b - 0.3, gx=0.3, gy=0.6)
    v = b + 0.05; c.plano(v - 0.1, 0.0, 2.9, 9.4); S.sfx(v, "whoosh_down", 0.7); c.vento(v, v + 9, z=0.9, zmin=1, zmax=5.5)
    for q in (T, D, L):                                  # voam juntos para um lugar seguro
        x = q.get("x", v); q.pose(v, 1.0, "io", x=x + 2.6 * u); q.pose(v + 1.0, 1.0, "io", x=x + 1.0 * u)
    T.pose(v, 0.3, vento=0.95); L.pose(v + 0.4, 0.1, lid=0.0); L.face(v, "scared"); D.face(v + 0.6, "joy"); c.t = v + 1.7
    a, b = c.diz(cam=None, cara="joy", gesto=None, reage=False); c.plano(a - 0.1, 0.1, 3.35, 5.6); L.face(a + 0.6, "worried"); T.face(a + 0.6, "joy")
    return c.fecha_cena(0.55, abre=False)


def build_segura(k=1.0):
    c = Heroi("ep7_14_segura", "cidade_q", "O prédio do seu Nilo", k, ceu="dia"); S, u = c.S, c.u; S.fade_in = 0.25; S.keep_feet = False; c.nuvens(); P = c.predios
    P[2].caido = P[3].caido = P[5].caido = True; A = P[4]; A.mordidas = [(-1, -0.9, 6.1, 0.9), (-1, 0.9, 6.3, 0.8)]; px, py = A.px, A.chao; X0 = (px - c.x(0)) / u
    N = c.ator("nilo", X0 - 3.0, 1, 1.4, cara="scared"); T = c.tiao(-5.5, 1, 0.9, "determined", heroi=True, scale=0.9); T.z = -40; e = P[4].k * 1.55
    A.incl.add(0, 0, "lin"); A.incl.add(0.4, 0, "lin"); A.incl.add(2.8, -7, "in"); A.treme.append((0.3, 99)); S.sfx(0.4, "creak", 0.5); S.sfx(1.6, "creak", 0.45); S.sfx(0.5, "desaba", 0.2)
    c.roteiro("segura", [N, T], (0, 9)); c.plano(0, X0 - 1.3, 2.75, 10.6, ate=4, zoom=0.98); c.espera(0.3); a, b = c.diz(cam=None, cara="shock", gesto="panic", reage=False); N.look(a, gx=0.6, gy=-0.6, head=-8)
    # Tião entra voando e escora o prédio pelo lado
    bx = px - 1.72 * A.k; T.pose(-1, 0, y=c.fl - 3.6 * u); c.pose_voo(T, -1, 0); T.pose(-1, 0, tilt=80); g = max(b - 0.5, 2.4); T.z = 1.3; T.pose(-1, 0, scale=1.0); T.pose(g - 0.8, 0.8, "in", x=bx - 0.62 * u, y=c.fl - 1.62 * u, tilt=22); S.sfx(g - 0.7, "whoosh_up", 0.6); S.sfx(g, "thud", 0.6); c.tremor(g, 0.4, 0.05); T.pose(g - 0.05, 0.1, rs=95, re=0, ls=88, le=0, reach=1.15); T.pose(g, 0, hand_l="open", hand_r="open"); T.face(g, "grit"); c.poeira(g, bx, c.fl - 2.3 * u, 0.5)
    A.incl.t = [q for q in A.incl.t if q < g]; A.incl.v = A.incl.v[:len(A.incl.t)]; A.incl.e = A.incl.e[:len(A.incl.t)]; vi = -5.2; A.incl.add(g, vi, "in"); A.incl.add(g + 0.4, vi + 2.2, "out")
    c.t = max(c.t, g + 0.25); a, b = c.diz(cam=None, cara="grit", gesto=None, reage=False); r = N.walk(a + 0.9, c.x(X0 - 0.4), 2.2); N.arms(a + 0.8, "relax", 0.2); N.z = 0.5; N.pose(r, 0, visible=0.0); S.sfx(r, "door", 0.3)
    NV = c.ator("nilo", X0 - 0.35, -1, 1.2, voz="nilo", cara="worried", visible=0.0); c.el["nilo"] = NV
    # lá dentro, o seu Nilo chama a gata (balão)
    from bichos import Bicho as Bi
    gata = c.bicho("sardinha", 0, 1, 0.9, "feliz", visible=0.0); est = [1e9]

    def dentro(cv, t):
        cv.drawRect(skia.Rect.MakeLTRB(-300, 110, 300, 300), P_fill("#A9714A")); cv.drawRect(skia.Rect.MakeLTRB(-300, -300, 300, 110), P_fill("#F6D9A0")); cv.drawRoundRect(skia.Rect.MakeLTRB(-60, 40, 200, 130), 40, 40, P_line(9)); cv.drawRoundRect(skia.Rect.MakeLTRB(-60, 40, 200, 130), 40, 40, P_fill("#5FB7D4"))
        cv.save(); cv.translate(70, 92); q = 1 + 0.3 * max(0, math.sin((t - est[0]) * 2.0)) * (t > est[0]); kk = 225 / u; cv.scale(kk * 1.9 * q, kk * 1.9 / q ** 0.5); cv.translate(-gata.get("x", t), -c.fl); p = gata.tracks["visible"]; v0 = p.v[:]; p.v = [1.0] * len(p.v); gata.draw(cv, t); p.v = v0; cv.restore()
    a, b = c.diz(cam=None, cara="worried", gesto=None, reage=False); c.balao(a - 0.05, 1e9, lambda cv, t: dentro(cv, t), x=1560, y=300, r=215, cor="#F6D9A0"); it = S.screen_items[-1]; f0 = it.fn; fecha = [1e9]; it.fn = lambda cv, t: f0(cv, t) if t < fecha[0] else None; S.sfx(a, "pop", 0.4); gata.face(a, "deboche")
    i = 0; t = g + 0.5
    while t < a + 16:                                    # os braços tremendo de esforço
        T.pose(t, 0.08, "lin", x=bx - (0.62 + (0.02 if i % 2 else 0)) * u, lean=2 if i % 2 else 0); t += 0.09; i += 1
    a, b = c.diz(cam=None, cara="grit", gesto=None, reage=False); c.plano(a - 0.1, X0 - 1.9, 2.3, 7.6, ate=b + 7, zoom=0.93); A.incl.add(a, vi + 2.2, "lin"); A.incl.add(a + 1.0, vi + 1.0, "io"); T.pose(a, 1.0, "io", y=c.fl - 1.35 * u); S.sfx(a + 0.2, "creak", 0.3)
    a, b = c.diz(cam=None, gesto=None, reage=False); est[0] = b - 1.3; gata.face(b - 1.3, "alegre"); S.sfx(b - 1.2, "stretch", 0.3); a, b = c.diz(cam=None, cara="shout", gesto=None, reage=False); T.look(a, gx=0, gy=0); T.look(b, gx=0.6, gy=-0.1)
    fecha[0] = b + 0.1; NV.pose(b + 0.1, 0, visible=1.0); NV.z = 1.35; saiu = NV.walk(b + 0.15, c.x(X0 - 4.3), 2.7); NV.turn(saiu, 1); NV.pose(b, 0, ls=40, le=75, rs=35, re=80, hand_l="grip", hand_r="grip"); G2 = c.bicho("sardinha", 0, 1, 1.42, "alegre", visible=0.0); G2.sombra = False; G2.pose(b + 0.1, 0, visible=1.0)
    des = G2.draw

    def colo(cv, t):
        p = S._actor_pose(NV, t); x, y = NV.rig.hand_world(p, "r"); G2.tracks["x"].v = [x] * len(G2.tracks["x"].v); G2.tracks["y"].v = [y + 0.12 * u] * len(G2.tracks["y"].v); des(cv, t)
    G2.draw = colo; c.plano(b, X0 - 2.2, 2.75, 10.2); c.t = max(c.t, saiu - 0.2)
    a, b = c.diz(cam=None, cara="joy", gesto=None, reage=False); so = b + 0.15; A.incl.add(so, vi + 1.0, "lin"); T.pose(so - 0.05, 0, x=bx - 0.62 * u, lean=0); T.pose(so, 0.6, "io", x=bx - 2.0 * u, y=c.fl - 2.3 * u, tilt=0, ls=-20, le=-30, rs=30, re=30, reach=1.0); A.treme = [(0.3, so)]; A.desaba(so + 0.2); T.face(so + 0.4, "surprised"); NV.face(so + 0.4, "shock")
    c.t = so + 1.5; a, b = c.diz(cam=None, reage=False); T.face(a, "happy"); q = c.t - 0.45; c.pousa(T, a - 0.2, X0 - 2.5, 0.5); NV.face(a, "joy"); T.look(b - 1.3, gx=0.7, gy=-0.4); T.face(b - 1.3, "determined"); T.pose(b - 1.2, 0.3, ls=30, le=110, rs=35, re=105); T.pose(b - 1.2, 0, hand_l="fist", hand_r="fist"); S.sfx(b - 0.3, "rugido", 0.2)
    return c.fecha_cena(0.6, abre=False)
