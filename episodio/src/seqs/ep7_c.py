"""EP07 · parte C: a derrota, os socos com os inscritos, o filhote e o final."""
import math, random
import skia
from rig import C, P_fill, P_line, OUT, filled, rrect_path, ellipse_path
from scene import W, H
from seqs.ep7_base import *
from seqs.ep7_base import _raios, _G, _lascas
from seqs.ep7_previa import _inscritos
from seqs.ep7_a import _sofa, _senta, mesa
from seqs.ep4_base import _mais
from seqs.inscreva import inscreva
from seqs.ep6_c import _texto


def _destruida(c, menos=()):
    for i, p in c.predios.items():
        p.caido = i not in menos


def _apoio(T, t, c, xm, zm, dur=0.25):
    T.pose(t, dur, "out", x=c.x(xm), y=c.fl - zm * c.u, tilt=8, rs=60, re=70, ls=-20, le=80, lt=-8, rt=14, rk=40, lk=24, reach=1.0, lean=0); T.pose(t, 0, hand_l="fist", hand_r="fist")


def build_peteleco(k=1.0):
    c = Heroi("ep7_15_peteleco", "cidade_q", "O peteleco", k, ceu="dia"); S, u = c.S, c.u; S.fade_in = 0.2; S.keep_feet = False; c.nuvens(); _destruida(c, (5,))
    Mo = c.monstro(2.9, 5.0, vira=-1.0); Mo.look(0, gx=0.7, gy=0); T = c.tiao(-6.4, 1, 2, "determined", heroi=True, scale=1.25); c.pose_voo(T, -1, 0); T.pose(-1, 0, y=c.fl - 3.0 * u, tilt=70); c.roteiro("peteleco", [T], (0, 9)); c.el["monstro"] = Mo
    c.plano(0, 0.35, 2.72, 11.3, ate=5, zoom=0.98); come(c, Mo, c.predios[5], 0.1, -0.3, 3.6, 0.9, lado="e"); c.voa(T, 0.5, 0.8, -1.7, 2.2, 8); _apoio(T, 1.2, c, -1.7, 2.2); S.sfx(0.6, "whoosh_up", 0.5); c.flutua(T, 1.5, 30, 2.2); c.t = 1.45
    a, b = c.diz(cam=None, cara="shout", gesto=None, reage=False); T.pose(a, 0.2, rs=92, re=0); T.pose(a, 0, hand_r="point"); T.pose(b, 0.25, rs=60, re=70)
    Mo.turn(b - 0.3, -1); a, b = c.diz(cam=None, reage=False); Mo.look(a, gx=-0.9, gy=-0.4); Mo.look(a + 1.0, gx=-0.9, gy=0.9); Mo.pose(a, 0.5, inclina=-4)
    a, b = c.diz(cam=None, cara="shout", gesto=None, reage=False); c.plano(a - 0.1, -1.75, 2.95, 5.8, ate=b + 0.2, zoom=0.95); T.pose(b - 1.0, 0.25, "back", ls=-60, le=-85, rs=60, re=85); T.look(b - 1.0, gx=0, gy=0); T.face(b - 0.9, "grin")
    a, b = c.diz(cam=None, reage=False); c.plano(a - 0.1, 0.35, 2.72, 11.3, ate=b + 3, zoom=0.98); T.look(a, gx=0.6, gy=-0.4); T.face(a + 0.7, "annoyed"); Mo.pose(b - 0.8, 0.3, inclina=0)
    a, b = c.diz(cam=None, cara="shout", gesto=None, reage=False); g = b; xi, yi = Mo.get("x", 0) - 1.3 * u, c.fl - 2.75 * u
    for a_ in ("y",):
        tr = T.tracks[a_]; j = sum(q < g - 0.4 for q in tr.t); tr.t, tr.v, tr.e = tr.t[:j], tr.v[:j], tr.e[:j]
    T.pose(g - 0.35, 0.17, "out", x=c.x(-2.0), y=c.fl - 2.2 * u, tilt=-14, rs=-60, re=110); T.pose(g - 0.15, 0.15, "in", x=xi - 1.35 * u, y=c.fl - 2.0 * u, tilt=26, rs=116, re=0, reach=1.25, ls=-30, le=60)
    S.sfx(g, "clank", 0.5); S.sfx(g, "thud", 0.4); c.tremor(g, 0.2, 0.03); T.face(g + 0.02, "shock")
    for i in range(10):                                  # vibra que nem sino
        T.pose(g + 0.05 + i * 0.045, 0.045, "lin", x=xi - (1.35 + (0.06 if i % 2 else 0)) * u, tilt=26 + (5 if i % 2 else -5))
    r = g + 0.55; T.pose(r, 0.3, "out", x=c.x(-1.6), y=c.fl - 2.2 * u, tilt=0, rs=40, re=125, ls=40, le=80, reach=1.0); c.flutua(T, r + 0.3, r + 12, 2.2, 0.06); c.t = r + 0.05
    a, b = c.diz(cam=None, cara="worried", gesto=None, reage=False); inch = lambda t: T.rig.hand_world(S._actor_pose(T, t), "r")

    def mao(cv, t):                                      # mão inchada pulsando
        if r < t < pete[0]:
            x, y = inch(t); R = (0.13 + 0.025 * math.sin(t * 14)) * u; cv.drawCircle(x, y, R + 0.03 * u, P_fill("#321A38")); cv.drawCircle(x, y, R, P_fill("#F0705E")); cv.drawCircle(x - R * 0.3, y - R * 0.35, R * 0.25, P_fill("#FFFFFF", 170))
    pete = [1e9]; S.custom(mao, z=2.1)
    i = 0; t = a
    while t < b:
        T.pose(t, 0.1, "lin", re=125 if i % 2 else 100); t += 0.11; i += 1
    a, b = c.diz(cam=None, reage=False); Mo.pose(a, 0.3, feliz=1.0); T.face(b - 0.6, "scared"); p = b + 0.35; pete[0] = p; Mo.pose(b - 0.5, 0.5, "io", braco_e=-62, cot_e=-60); Mo.pose(p - 0.07, 0.07, "in", braco_e=-88, cot_e=8)
    tr = T.tracks["y"]; j = sum(q < p for q in tr.t); tr.t, tr.v, tr.e = tr.t[:j], tr.v[:j], tr.e[:j]
    S.sfx(p, "toim", 0.6); S.sfx(p, "slap", 0.5); S.sfx(p + 0.05, "whoosh_up", 0.6); T.face(p, "shock"); T.pose(p, 0.9, "out", x=c.x(-5.0), y=c.fl - 5.0 * u, scale=0.12, tilt=-1080, ls=150, rs=200, le=20, re=-20); T.pose(p + 0.9, 0, visible=0.0); Mo.pose(p + 0.5, 0.4, braco_e=-22, cot_e=-40)

    def brilha(cv, t):
        d = t - p - 0.9
        if 0 <= d < 0.7:
            estrela(cv, c.x(-5.0), c.fl - 5.0 * u, 0.32 * u * math.sin(math.pi * d / 0.7), "#FFFFFF", d * 4)
    S.custom(brilha, z=3); S.sfx(p + 0.95, "pop", 0.3); c.t = p + 1.0; a, b = c.diz(cam=None, reage=False); Mo.look(a + 0.4, gx=-0.8, gy=-0.6)
    return c.fecha_cena(0.6, abre=False)


def build_terraco(k=1.0):
    c = Heroi("ep7_16_terraco", "terraco", "Só um menino", k, ceu="ocaso"); S, u = c.S, c.u; S.fade_in = 0.4; S.keep_feet = False
    T = c.tiao(0.3, -1, 1.4, "sad", heroi=True); c.baixa(T, -1, "senta", 0.01); T.pose(-1, 0, ls=30, le=30, rs=30, re=30, vento=0.6, head_rot=8); T.look(0, gx=0.2, gy=0.7); B = c.ator("bia", -4.4, 1, 1.1, cara="worried"); c.roteiro("terraco", [T, B], (-0.3, 5.0), "terno")
    c.plano(0, 0.0, 1.2, 4.9, ate=3, zoom=0.94); c.espera(0.9); f = B.walk(0.5, c.x(-0.95), 2.4); a, b = c.diz(cam=None, cara="worried", gesto=None); B.arms(a + 1.0, "offer", 0.3); B.arms(b + 0.2, "relax", 0.3)
    a, b = c.diz(cam=None, cara="sad", gesto=None); c.plano(a - 0.1, -0.2, 1.1, 4.5, ate=b + 0.2, zoom=0.92); T.pose(a + 0.2, 0.3, rs=60, re=60); T.pose(b - 1.6, 0.3, rs=30, re=30); T.pose(a + 1.0, 0.1, lagrima=1.0); T.look(b - 1.5, gx=0.4, gy=0.4)
    a, b = c.diz(cam=(-0.3, 4.5), cara="happy", gesto=None); c.baixa(B, a - 0.6, "senta", 0.5); B.pose(a - 0.6, 0.4, ls=20, le=30, rs=40, re=30); T.look(a + 0.5, gx=0.5, gy=-0.3); a, b = c.diz(cam=(-0.3, 4.4), cara="worried", gesto=None); T.pose(a, 0.3, lagrima=0.0)
    a, b = c.diz(cam=(-0.3, 4.3), cara="happy", gesto=None); B.pose(a + 1.5, 0.3, rs=95, re=10); T.face(b - 1.5, "surprised"); T.pose(b - 1.5, 0.3, head_rot=0); B.pose(b + 0.1, 0.3, rs=40, re=30); a, b = c.diz(cam=(-0.3, 4.3), cara="happy", gesto=None); a, b = c.diz(cam=(-0.3, 4.3), cara="happy", gesto=None); T.face(b - 0.8, "happy")
    a, b = c.diz(cam=(-0.3, 4.5), cara="worried", gesto=None); T.look(a, gx=0.2, gy=0.4); T.pose(a + 0.6, 0.3, rs=60, re=70); T.pose(b, 0.3, rs=30, re=30)
    a, b = c.diz(cam=(-0.3, 4.7), cara="happy", gesto=None); lv = b - 1.6                                  # levantam e olham lá embaixo
    c.baixa(B, lv, "pe", 0.4); c.baixa(T, lv + 0.1, "pe", 0.4); T.turn(lv + 0.4, 1); B.arms(lv + 0.5, "point", 0.3, rs=62); T.look(lv + 0.7, gx=0.6, gy=0.7); T.arms(lv + 0.2, "relax", 0.3)
    D = c.ator("davi", 0, 1, 1, cara="joy", visible=0.0); L = c.ator("lara", 0, -1, 1, cara="joy", visible=0.0)
    n = c.t - 0.15; fecha = [1e9]

    def rua(cv, t):                                      # os amigos vistos lá de cima
        if not n <= t < fecha[0]:
            return
        q = 1 - math.exp(-10 * (t - n)) * math.cos(13 * (t - n)); r = 260; cv.save(); cv.translate(1580, 330); cv.scale(q * 0.95, q * 0.95); p = skia.Path(); p.addCircle(0, 0, r); cv.drawPath(p, P_line(34, "#FFFFFF")); cv.drawPath(p, P_line(16)); cv.clipPath(p, doAntiAlias=True)
        cv.drawRect(skia.Rect.MakeLTRB(-300, -300, 300, 90), P_fill("#A9C3E8")); cv.drawRect(skia.Rect.MakeLTRB(-300, 90, 300, 300), P_fill("#6E6A86")); cv.drawRect(skia.Rect.MakeLTRB(-300, 84, 300, 104), P_fill("#E9E1EE"))
        for i in range(5):
            cv.drawRect(skia.Rect.MakeXYWH(-270 + i * 115, -190 + 50 * (i % 2), 90, 290), P_fill(("#F2A65A", "#7FC8A9", "#E9796B", "#FFD071", "#B99BDD")[i]))
        for a_, x, m in ((D, -95, 0), (L, 95, 1)):
            po = S._actor_pose(a_, t); po["visible"] = 1.0; po["x"], po["y"], po["scale"] = x, 205 - abs(math.sin(t * 6 + m)) * 22, 230 / u; po["ls"], po["le"], po["rs"], po["re"] = 160, 20, 200, -20; a_.rig.draw(cv, po, shadow_y=None)
        cv.restore()
    S.custom(rua, screen=True, z=5); S.sfx(n, "pop", 0.4); a, b = c.diz(cam=None, gesto=None, reage=False); T.face(a, "surprised"); a, b = c.diz(cam=None, gesto=None, reage=False); T.face(a, "happy"); fecha[0] = b + 0.15; B.arms(b, "relax", 0.3)
    a, b = c.diz(cam=(-0.3, 4.6), cara="grin", gesto=None); m = b - 1.5; B.turn(m, 1); B.look(m, gx=0, gy=0); B.pose(m, 0.3, rs=52, re=30); B.pose(m, 0, hand_r="point"); T.look(m + 0.3, gx=0, gy=0); T.face(m + 0.3, "surprised"); B.arms(b + 0.2, "relax", 0.3)
    a, b = c.diz(cam=None, cara="surprised", gesto=None, reage=False); c.plano(a - 0.1, -0.3, 1.2, 4.9, ate=b + 0.1, zoom=0.96); T.face(b - 1.9, "grin"); T.arms(b - 1.8, "fists", 0.25); T.pose(b - 1.8, 0.4, vento=0.9); B.face(b - 1.5, "joy"); T.look(b - 1.0, gx=0, gy=0); v = b + 0.1; T.pose(v - 0.1, 0.12, squash=0.75); c.pose_voo(T, v + 0.02, 0.15); c.plano(v - 0.05, 0.0, 2.3, 7.4); T.pose(v + 0.02, 0.7, "in", x=c.x(3.2), y=c.fl - 5.2 * u, tilt=30, squash=1.0); S.sfx(v, "whoosh_up", 0.8); c.poeira(v, c.x(0.3), c.fl, 0.7); B.look(v + 0.2, gx=0.5, gy=-0.8); B.arms(v + 0.2, "cheer", 0.3)
    return c.fecha_cena(0.75, abre=False)


def build_socos(k=1.0):
    c = Heroi("ep7_17_socos", "cidade_q", "A cada soco", k, ceu="dia"); S, u = c.S, c.u; S.fade_in = 0.2; S.keep_feet = False; c.nuvens(); _destruida(c)
    XM = 2.5; Mo = c.monstro(XM, 5.0); xi, yi = c.x(XM) - 1.32 * u, c.fl - 2.75 * u; XT, YT = c.x(XM - 3.15), c.fl - 1.95 * u; PL = (0.45, 2.62, 10.7)
    T = c.tiao(-6.0, 1, 2, "determined", heroi=True, scale=1.25); c.pose_voo(T, -1, 0); T.pose(-1, 0, y=c.fl - 3.6 * u, tilt=74); c.roteiro("socos", [T], (0, 9)); c.el["monstro"] = Mo; H_ = []; par = [0.0]
    c.plano(0, *PL); T.pose(0.1, 0.8, "sine", x=XT, y=YT, tilt=20); S.sfx(0.1, "whoosh_down", 0.6)

    def base(t, d=0.2):
        T.pose(t, d, "out", x=XT, y=YT, tilt=8, rs=60, re=70, ls=-20, le=80, lt=-8, rt=14, rk=40, lk=24, reach=1.0, lean=0); T.pose(t, 0, hand_l="fist", hand_r="fist")

    def paira(t0, t1):
        i = 0
        while t0 < t1 - 0.05:
            d = min(0.5, t1 - t0); T.pose(t0, d, "sine", y=YT + (0.1 if i % 2 else -0.06) * u); t0 += d; i += 1

    def soco(t, forte=1.0, rec=0.2):
        n = len(H_); yy = (0.35, -0.3, 0.05)[n % 3] * u if n else 0
        T.pose(t - 0.26, 0.13, "out", x=XT - 0.15 * u, y=YT - yy, tilt=-14, rs=-60, re=110, ls=50, le=60, lean=0); T.pose(t - 0.12, 0.12, "in", x=xi - 1.35 * u, y=YT - yy + 0.18 * u, tilt=26, rs=116, re=0, reach=1.25, ls=-30, le=60)
        T.pose(t + 0.07, rec, "out", x=XT, y=YT, tilt=8, rs=60, re=70, reach=1.0); T.face(t - 0.26, "grit"); T.face(t + 0.1, "shout" if n % 2 else "grin")
        H_.append(t); Mo.socos.append(t); _lascas(c, t, xi + 0.1 * u, yi - yy, n + 1, 9 if forte >= 1 else 6); S.sfx(t, "thud", 0.5); S.sfx(t, "boom", 0.16 * forte); S.sfx(t + 0.05, "pop", 0.45); S.sfx(t - 0.14, "whoosh_up", 0.28); c.tremor(t, 0.2, 0.06 * forte)
    c.t = 0.55; a, b = c.diz(cam=None, reage=False); base(0.9, 0.3); paira(1.2, b)
    a, b = c.diz(cam=None, cara="determined", gesto=None, reage=False); paira(a, b); T.pose(a, 0.2, rs=60, re=100)
    c.t += 0.05; a, b = c.diz(cam=None, cara="grin", gesto=None, reage=False); ent = a + 1.3; paira(a, b); T.look(a + 1.2, gx=0, gy=0); T.look(b - 0.1, gx=0.7, gy=-0.1); S.sfx(ent, "pop", 0.6); c.t = b + 0.1
    for q in range(3):
        a, b2 = S.say(*next(c._falas), gap=0); soco(b2); c.t = b2 + 0.2
    a, b = c.diz(cam=None, reage=False); Mo.pose(a, 0.2, braco_e=-100, cot_e=-60, braco_d=100, cot_d=60); Mo.pose(b, 0.3, braco_e=-22, cot_e=-40, braco_d=24, cot_d=20); paira(a, b)
    c.t = b + 0.15; a, b = c.diz(cam=None, cara="joy", gesto=None, reage=False); T.look(a, gx=0, gy=0); T.pose(a, 0.2, rs=140, re=20); paira(a, b); T.look(b, gx=0.7, gy=-0.1); t = b + 0.35
    for i in range(6):                                   # sequência rápida
        soco(t, 0.8 if i < 5 else 1.4, 0.1); t += 0.27
    c.t = t + 0.1; a, b = c.diz(cam=None, reage=False); Mo.pose(a, 0.3, triste=1.0); paira(a, b)
    a, b = c.diz(cam=None, cara="grin", gesto=None, reage=False); g = b + 0.1; paira(a, g - 0.2); T.pose(g - 0.15, 0.12, rs=96, re=0, ls=88, le=0); peito = lambda t: (Mo.get("x", t) - 0.1 * u, c.fl - 2.6 * u)      # teia no monstro
    c.teia(T, g, g + 0.9, peito); c.teia(T, g + 0.05, g + 0.95, lambda t: (Mo.get("x", t) - 0.1 * u, c.fl - 2.3 * u), lado="l"); Mo.pose(g + 0.16, 0.2, "out", teia=1.0, braco_e=-6, cot_e=-10, braco_d=8, cot_d=10); S.sfx(g + 0.3, "stretch", 0.35)
    c.t = g + 0.75; a, b = c.diz(cam=None, reage=False); i = 0; t = a
    while t < b + 0.3:
        Mo.pose(t, 0.14, "sine", inclina=6 if i % 2 else -6); t += 0.15; i += 1
    Mo.pose(t, 0.2, inclina=0); base(g + 1.0); paira(g + 1.2, t); t += 0.25
    for i in range(5):
        soco(t, 0.9 if i < 4 else 1.7, 0.1); t += 0.29
    Mo.pose(H_[-1] + 0.12, 0, tonto=1.0); _inscritos(S, H_, entra=ent)
    # a torcida
    C_ = c.ator("cida", -2.1, 1, 1.3, cara="joy", visible=0.0); B = c.ator("bia", -3.1, 1, 1.25, cara="joy", visible=0.0); c.el["cida"] = C_; c.t = t + 0.15; a, b = c.diz(cam=None, cara="shout", gesto=None, reage=False); m = b - 1.5
    for q in (C_, B):
        q.pose(a - 0.1, 0, visible=1.0); q.arms(a, "cheer", 0.2); q.jump(a + 0.2, h=0.14); q.jump(a + 0.9, h=0.14)
    T.turn(a, -1); T.face(a + 0.6, "worried"); paira(a, b); T.look(a, gx=0.5, gy=0.4)
    c.plano(a - 0.1, 0.3, 2.68, 11.0); C_.pose(a - 0.1, 0, x=c.x(-1.7)); B.pose(a - 0.1, 0, x=c.x(-0.75)); C_.face(m, "surprised"); C_.face(m + 0.6, "smug")
    T.pose(a - 0.1, 0.4, "io", x=c.x(XM - 2.7), y=c.fl - 2.6 * u); YT = c.fl - 2.6 * u
    c.t = b + 0.2; e = c.t; T.pose(e, 0.35, "io", tilt=0, rs=72, re=0, ls=-40, le=-85, lt=-4, lk=10, rt=10, rk=24); T.pose(e, 0, hand_r="point"); a, b = c.diz(cam=None, cara="joy", gesto=None, reage=False); T.look(e, gx=0, gy=0)

    def seta(cv, t):
        d = t - a - 0.25
        if d > 0:
            k_ = 1 - math.exp(-9 * d); x = 690 + abs(math.sin(t * 7)) * 34; q = skia.Path(); q.moveTo(x, 940); q.lineTo(x + 70, 885); q.lineTo(x + 70, 918); q.lineTo(x + 170 * k_, 918); q.lineTo(x + 170 * k_, 962); q.lineTo(x + 70, 962); q.lineTo(x + 70, 995); q.close(); cv.drawPath(q, P_line(22, "#FFFFFF")); cv.drawPath(q, P_line(11)); cv.drawPath(q, P_fill("#FFC42E"))
    S.custom(seta, z=6, screen=True); S.sfx(a + 0.25, "pop", 0.5); C_.pose(a - 0.15, 0, visible=0.0); B.pose(a - 0.15, 0, visible=0.0); c.plano(a - 0.15, *PL)
    return c.fecha_cena(0.9, abre=False)


def _pilha(c, x, t0=-1e9, seed=4, n=26, alt=2.6, z=0.6):
    """o monstro desmontado: pedras que caem e formam um monte"""
    r = random.Random(seed); u = c.u; P = []
    for i in range(n):
        s = r.uniform(0.28, 0.62); fx = r.gauss(0, 0.85); P.append((r.uniform(-1.1, 1.1), r.uniform(0.6, 4.6), fx, max(0.12, 0.62 - abs(fx) * 0.4) * r.random() + s * 0.35, s, r.uniform(-400, 400), r.uniform(0.75, 1.15), rocha(0, 0, s * 0.62, s * 0.5, seed * 50 + i)[0], ("#8E86A6", "#A79FBE", "#7C7496")[i % 3]))
    P.sort(key=lambda p: -p[3])

    def draw(cv, t):
        d = t - t0
        if d < 0:
            return
        for x0, z0, fx, fz, s, w, dur, f, cor in P:
            q = min(1, d / dur); X = x + x0 + (fx - x0) * q; Z = z0 + (fz - z0) * q ** 2 + 1.9 * 4 * q * (1 - q) * 0.45; cv.save(); cv.translate(c.x(X), c.fl - Z * u); cv.rotate(w * q); cv.scale(u, u); cv.drawPath(f, P_line(0.05)); cv.drawPath(f, P_fill(cor)); cv.drawCircle(-s * 0.18, -s * 0.18, s * 0.1, P_fill("#FFFFFF", 70)); cv.restore()
    c.S.custom(draw, z=z)


def build_golpe(k=1.0):
    c = Heroi("ep7_18_golpe", "cidade_q", "O super soco", k, ceu="dia"); S, u = c.S, c.u; S.keep_feet = False; c.nuvens(); _destruida(c)
    XM = 1.6; Mo = c.monstro(XM, 5.0, tonto=1.0, rach=9.0); T = c.tiao(-1.6, 1, 2, "determined", heroi=True, scale=1.25); T.pose(-1, 0, y=c.fl - 2.4 * u); _apoio(T, -1, c, -1.6, 2.4, 0.01); c.roteiro("golpe", [T], (0, 9)); c.el["monstro"] = Mo
    c.plano(0, 0.0, 2.7, 10.9); c.pose_voo(T, 0.25, 0.15); T.pose(0.25, 0.75, "in", x=c.x(-0.4), y=c.fl - 6.3 * u, tilt=12); S.sfx(0.25, "whoosh_up", 0.8); c.t = 1.05
    R0 = [1.0, 1e9]

    def fundo(cv, t):                                    # raios de herói no alto
        if R0[0] <= t < R0[1]:
            _raios(cv, t, c.x(-0.4), c.fl - 6.3 * u, "#FFE27A", 90)
    S.custom(fundo, z=-20)
    a, b = c.diz(cam=None, cara="determined", gesto=None, reage=False); c.plano(a - 0.1, -0.35, 6.25, 5.2, ate=b, zoom=0.9); R0[0] = a - 0.1; T.pose(a - 0.12, 0, x=c.x(-0.4), y=c.fl - 5.4 * u, tilt=0); T.pose(a - 0.1, 0.3, "back", rs=152, re=6, ls=-40, le=-60, reach=1.75, lt=-8, lk=20, rt=10, rk=40, vento=0.95); T.look(a, gx=0, gy=0); i = 0; t = a
    while t < b:
        T.pose(t, 0.45, "sine", y=c.fl - (5.45 if i % 2 else 5.35) * u); t += 0.45; i += 1

    def punho(cv, tt, a=a):                                   # o punho brilhando
        if a < tt < imp + 0.02:
            x, y = T.rig.hand_world(S._actor_pose(T, tt), "r"); q = min(1, (tt - a) / 1.0); _G(cv, x, y, (0.35 + 0.35 * q + 0.05 * math.sin(tt * 20)) * u, "#FFE27A", 240); cv.drawCircle(x, y, 0.1 * u * q, P_fill("#FFFFFF", 235))
    imp = 1e9; S.custom(punho, z=2.1)
    a2, b2 = c.diz(cam=None, cara="shout", gesto=None, reage=False); d0 = b2 - 0.5; R0[1] = d0; c.plano(d0, 0.0, 2.9, 11.6); T.pose(d0, 0.75, "in", x=c.x(XM - 2.05), y=c.fl - 2.6 * u, tilt=60, rs=116, re=0, reach=1.25); imp = d0 + 0.75; S.sfx(d0, "whoosh_down", 0.8); Mo.look(d0 - 0.2, gx=-0.5, gy=-0.8)
    tr = T.tracks["y"]; j = [q for q in range(len(tr.t)) if not (d0 < tr.t[q] < imp)]; tr.t, tr.v, tr.e = [tr.t[q] for q in j], [tr.v[q] for q in j], [tr.e[q] for q in j]
    S.hush(imp, 0.5); S.sfx(imp, "boom", 0.6); S.sfx(imp, "thud", 0.6); c.tremor(imp, 0.9, 0.1); Mo.socos.append(imp); _lascas(c, imp, c.x(XM - 0.9), c.fl - 2.75 * u, 77, 14); T.pose(imp + 0.1, 0.6, "out", x=c.x(XM - 3.6), y=c.fl - 2.6 * u, tilt=0, rs=60, re=70, reach=1.0)

    def clarao(cv, t):
        d = t - imp
        if 0 <= d < 0.55:
            cv.drawCircle(c.x(XM - 0.9), c.fl - 2.75 * u, (0.4 + 9 * d) * u, P_fill("#FFFFFF", int(225 * (1 - d / 0.55))))
    S.custom(clarao, z=3); Mo.pose(imp, 0, tonto=0.0, boca=0.3); c.t = imp + 0.85; a, b = c.diz(cam=None, reage=False); Mo.look(a, gx=0, gy=0); Mo.pose(a, 0.3, triste=1.0); q = b + 0.15
    for i in range(12):                                  # treme antes de desmontar
        Mo.pose(b - 0.6 + i * 0.06, 0.06, "lin", inclina=2.5 if i % 2 else -2.5)
    Mo.pose(q, 0, visible=0.0); _pilha(c, XM, q); S.sfx(q, "desaba", 0.7); S.sfx(q + 0.5, "clank", 0.2); c.tremor(q + 0.1, 0.9, 0.06)
    for i in range(6):
        c.poeira(q + i * 0.14, c.x(XM + (-1.0, 0.8, 0.0, -0.6, 1.2, 0.2)[i]), c.fl - (2.4 - 0.4 * i) * u, 1.3, 9, 1.6, seed=i)
    T.face(q, "surprised"); c.t = q + 0.9; a, b = c.diz(cam=None, reage=False); c.pousa(T, a + 0.4, -1.5, 0.5); T.face(a + 1.2, "joy"); T.arms(a + 1.3, "cheer", 0.3); T.jump(a + 1.5, h=0.2); T.jump(a + 2.2, h=0.2); S.sfx(a + 1.2, "crowd_cheer", 0.35)
    return c.fecha_cena(0.6, abre=False)


def build_bebe(k=1.0):
    c = Heroi("ep7_19_bebe", "cidade_q", "O que sobrou do monstro", k, ceu="ocaso"); S, u = c.S, c.u; S.fade_in = 0.3; S.keep_feet = False; _destruida(c)
    XP = 1.5; _pilha(c, XP + 1.75, z=0.5, n=18); P = c.filhote(XP, 1.5, 1.2, triste=1.0, choro=1.0, visible=0.0); T = c.tiao(-0.7, 1, 1.4, "grin", heroi=True); D = c.ator("davi", -1.65, 1, 1.3, cara="joy"); B = c.ator("bia", -2.75, 1, 1.1, cara="joy"); C_ = c.ator("cida", -5.0, 1, 1.25, cara="happy")
    c.roteiro("bebe", [T, D, B, C_], (0, 6.4)); c.el["pedrinha"] = P; c.plano(0, -0.2, 1.8, 7.6); c.espera(0.3); D.arms(0, "cheer", 0.2); B.arms(0.1, "cheer", 0.2); D.jump(0.3, h=0.18); D.jump(1.0, h=0.18); B.jump(0.5, h=0.14)
    a, b = c.diz(cam=None, cara="joy", gesto=None); T.pose(a, 0.3, ls=-60, le=-85, rs=60, re=85); S.sfx(0.2, "crowd_cheer", 0.25)
    c.t = b + 0.5; ch = b + 0.2; P.pose(ch, 0, visible=1.0); P.pose(-1, 0, x=c.x(XP - 0.1)); S.sfx(ch, "tok", 0.4); S.sfx(ch + 0.15, "tok", 0.3)
    a, b = c.diz(cam=None, cara="surprised", gesto=None); T.arms(a, "relax", 0.3); T.arms(a + 0.3, "ears", 0.3); D.arms(a, "relax", 0.3); B.arms(a, "relax", 0.3); T.arms(b, "relax", 0.3); D.face(a + 0.6, "worried"); B.face(a + 0.6, "worried")
    a, b = c.diz(cam=(XP - 0.2, 4.4), cara="sad", gesto=None); a, b = c.diz(cam=(0.0, 6.8), cara="surprised", gesto="point", reage=False); T.walk(a + 0.3, c.x(0.0), 1.2); T.face(a, "surprised")
    a, b = c.diz(cam=(XP - 0.4, 4.4), cara="sad", gesto=None); P.pose(b - 0.5, 0.3, choro=0.5); a, b = c.diz(cam=(0.6, 4.9), cara="worried", gesto="shrug"); T.face(b - 0.4, "happy"); C_.pose(a - 0.3, 0, x=c.x(-3.9))
    f = C_.walk(b - 0.6, c.x(-0.15), 2.3); T.pose(b - 0.3, 0.6, x=c.x(-1.0)); D.pose(b - 0.3, 0.6, x=c.x(-1.95)); B.pose(b - 0.3, 0.6, x=c.x(-3.0)); c.na_mao(C_, prato, lado="2", dy=0.0); C_.pose(-1, 0, ls=62, le=20, rs=55, re=28); C_.pose(-1, 0, hand_l="grip", hand_r="grip"); C_.z = 1.42
    c.t = max(c.t, f - 0.4); a, b = c.diz(cam=(-0.2, 6.6), cara="joy", gesto=None); pg = b - 0.9; P.look(a, gx=-0.7, gy=0); P.pose(a, 0.4, choro=0.0, triste=0.3); P.pose(pg, 0.3, braco_e=-75, cot_e=-10); P.pose(pg + 0.4, 0.3, braco_e=-45, cot_e=165, boca=0.8); P.pose(pg + 0.8, 0.1, boca=0.0)

    def pq(cv, t):
        if pg + 0.3 < t < pg + 0.78:
            x, y = P.mao_xy(t); cv.save(); cv.translate(x, y); cv.scale(M * u * 1.2, M * u * 1.2); pao(cv, t); cv.restore()
    S.custom(pq, z=1.3)
    for i in range(3):
        S.sfx(pg + 0.8 + i * 0.18, "crunch", 0.15); P.pose(pg + 0.8 + i * 0.18, 0.08, boca=0.5); P.pose(pg + 0.89 + i * 0.18, 0.08, boca=0.0)
    c.t = max(c.t, pg + 1.35); a, b = c.diz(cam=(XP - 0.5, 4.6), cara="joy", gesto=None); P.pose(a, 0.3, braco_e=-22, cot_e=-40); P.jump(a, 0.15); P.jump(a + 0.6, 0.12); C_.face(a, "joy")
    a, b = c.diz(cam=(-0.2, 6.6), cara="smug", gesto="point"); a, b = c.diz(cam=(XP - 0.6, 4.8), cara="joy", gesto="cheer"); P.jump(a, 0.18)
    for i, q in enumerate((T, D, B)):
        q.face(b - 0.4, "joy")
    return c.fecha_cena(0.7)


def build_obra(k=1.0):
    c = Heroi("ep7_20_obra", "cidade_q", "Tijolo por tijolo", k, ceu="dia"); S, u = c.S, c.u; S.fade_in = 0.3; S.keep_feet = False; c.nuvens(1.2); _destruida(c)
    P = c.filhote(-2.6, 1.6, 1.2, feliz=1.0); T = c.tiao(0.3, 1, 1.4, "joy", heroi=True); N = c.ator("nilo", 2.3, -1, 1.1, cara="happy"); c.roteiro("obra", [T, N], (0, 9)); c.el["pedrinha"] = P
    c.plano(0, 0.2, 2.68, 10.8, ate=6, zoom=0.98); c.espera(0.3); a, b = c.diz(cam=None, reage=False)
    for j, i in enumerate((2, 4, 1, 5, 3)):              # prédio por prédio, a cidade volta
        t = a + 0.3 + j * 0.75; q = c.predios[i]; q.caido = False; q.queda = -99.0; q.volta = t; S.sfx(t, "whoosh_up", 0.35); S.sfx(t + 0.5, "thud", 0.45); c.poeira(t + 0.45, q.px, q.chao, 1.2, 9, 1.0, z=-40, seed=i); P.jump(t, 0.2); P.pose(t, 0.2, braco_e=-140, braco_d=140, cot_e=0, cot_d=0)
    c.voa(T, a, 0.9, -1.2, 2.6, 40); c.voa(T, a + 0.9, 1.2, 1.2, 3.4, 30); fim = a + 0.3 + 4 * 0.75 + 0.7; c.pousa(T, max(fim - 0.4, a + 2.2), 0.3, 0.5); P.arms(fim, "relax"); c.t = max(c.t, fim + 0.3)
    a, b = c.diz(cam=(0.9, 5.2), cara="joy", gesto="offer", reage=False); P.walk(a, c.x(-0.95), 1.6); T.turn(b, -1)
    a, b = c.diz(cam=(-0.2, 4.6), cara="happy", gesto=None); P.look(a, gx=0.5, gy=-0.3); a, b = c.diz(cam=None, cara="shout", gesto=None); T.arms(a, "fists", 0.15); a, b = c.diz(cam=None, cara="worried", gesto=None); a, b = c.diz(cam=None, cara="shout", gesto=None); a, b = c.diz(cam=None, cara="joy", gesto=None); T.arms(a, "relax", 0.3); T.face(a + 0.4, "joy"); P.jump(a, 0.12); P.jump(a + 0.5, 0.12)
    return c.fecha_cena(0.8)


def cortina(cv, t):
    """cortina dobrada"""
    for i, cor in enumerate(("#F2B01E", "#FFC42E", "#FFD86B")):
        filled(cv, rrect_path(-20, -7 - i * 6, 20, 0 - i * 6, 3), cor, 1, outline=OUT - 0.8)


def meia(cv, t):
    cv.save(); cv.rotate(6 * math.sin(t * 3)); q = skia.Path(); q.moveTo(-6, -2); q.lineTo(-6, 17); q.cubicTo(-7, 27, 2, 28, 13, 27); q.cubicTo(20, 26, 19, 17, 12, 16); q.lineTo(6, 14); q.lineTo(6, -2); q.close(); filled(cv, q, "#3E9BE8", 1, outline=OUT - 0.8)
    for y in (4, 10):
        cv.drawLine(-5, y, 5, y, P_line(2.2, "#FFFDF5"))
    cv.drawRoundRect(skia.Rect.MakeLTRB(-7, -5, 7, 0), 2, 2, P_line(2.4)); cv.drawRoundRect(skia.Rect.MakeLTRB(-7, -5, 7, 0), 2, 2, P_fill("#FFFDF5")); cv.drawCircle(13, 22, 2.2, P_fill("#321A38")); cv.restore()


def build_meia(k=1.0):
    c = Heroi("ep7_21_meia", "sala_heroi", "A cortina voltou", k); S, u = c.S, c.u; S.fade_in = 0.4; S.layer("sofa", (0, 0), z=0.5)
    C_ = c.ator("cida", 0.8, -1, 1.2, cara="happy"); T = c.tiao(-0.6, 1, 1.4); B = c.ator("bia", -1.7, 1, 1.1, cara="happy"); c.roteiro("meia", [T, B, C_], (-0.4, 6.0)); c.cam(-0.3, 6.0, t=0, zoom=0.95); c._corte = 0; c.espera(0.4)
    a, b = c.diz(cam=None, cara="joy", gesto="offer"); C_.look(b - 0.8, gx=0.6, gy=-0.4); a, b = c.diz(cam=(-0.4, 5.0), cara="smug", gesto="shrug"); T.look(b - 0.7, gx=0, gy=0); a, b = c.diz(cam=(0.0, 5.2), cara="happy", gesto=None); C_.face(b - 0.9, "smug"); a, b = c.diz(cam=(-0.5, 5.2), cara="surprised", gesto="offer")
    a, b = c.diz(cam=(0.0, 5.0), cara="smug", gesto=None); C_.pose(a, 0.3, rs=78, re=30); C_.pose(a, 0, hand_r="grip"); c.na_mao(C_, meia, a + 0.2, 1e9, dy=0.05, k=1.15); S.sfx(a + 0.2, "pop", 0.5); T.face(a + 0.8, "shock"); T.look(a + 0.6, gx=0.7, gy=0); B.face(a + 0.9, "shock"); B.pose(a + 0.9, 0.3, ls=150, le=60, rs=150, re=60)
    a, b = c.diz(cam=(-0.4, 5.0), cara="worried", gesto="panic"); B.arms(a, "relax", 0.3); a, b = c.diz(cam=(0.0, 5.0), cara="happy", gesto=None); T.face(b - 1.0, "surprised"); a, b = c.diz(cam=(-0.4, 5.0), cara="worried", gesto=None); T.look(a, gx=0.5, gy=0.4)
    a, b = c.diz(cam=(0.0, 5.0), cara="joy", gesto=None); ab = a + 0.7; T.walk(ab, c.x(0.3), 1.6); T.arms(ab + 0.4, "hug", 0.3); T.face(ab + 0.4, "joy"); C_.pose(ab + 0.3, 0.4, ls=50, le=60); m = b - 1.6; T.face(m, "surprised"); T.arms(m, "relax", 0.3); T.look(m + 0.5, gx=0, gy=0); C_.face(m, "smug"); C_.pose(m, 0.3, ls=4, le=18); B.face(m, "joy"); T.face(m + 0.9, "worried")
    return c.fecha_cena(0.9)


def build_recado(k=1.0):
    c = Heroi("ep7_22_recado", "cidade_q", "O recado", k, ceu="dia"); S, u = c.S, c.u; S.fade_in = 0.4; S.keep_feet = False; c.nuvens()
    T = c.tiao(0.0, 1, 1.4, "happy", heroi=True); B = c.ator("bia", -1.25, 1, 1.1, cara="happy"); D = c.ator("davi", 1.05, -1, 1.25, cara="happy"); L = c.ator("lara", 1.95, -1, 1.1, cara="happy"); C_ = c.ator("cida", -2.35, 1, 1.05, cara="happy"); P = c.filhote(3.15, 1.5, 1.0, feliz=0.6); T.pose(-1, 0, y=c.fl - 2.7 * u, x=c.x(-5.2)); c.pose_voo(T, -1, 0); T.pose(-1, 0, tilt=72)
    c.roteiro("recado", [T, B, D, L, C_], (0, 7.6)); c.el["pedrinha"] = P; c.plano(0, 0.3, 1.95, 7.9, ate=9, zoom=0.97); c.espera(0.5); a, b = c.diz(cam=None, reage=False); c.voa(T, a, 1.7, -1.0, 2.8, 60); c.pousa(T, a + 1.75, 0.0, 0.55)
    a, b = c.diz(cam=None, reage=False); T.arms(a + 0.8, "fists", 0.3); T.arms(b, "relax", 0.3)
    a, b = c.diz(cam=None, cara="grin", gesto=None, reage=False); c.plano(a - 0.1, 0.4, 1.8, 7.5, ate=b + 0.3, zoom=0.98); T.look(a, gx=0, gy=0); T.pose(a, 0.3, rs=62, re=20); T.pose(a, 0, hand_r="point"); T.arms(b - 2.0, "offer", 0.3); T.arms(b, "relax", 0.3); C_.pose(a - 0.1, 0, visible=1.0)
    a, b = c.diz(cam=None, cara="joy", gesto="cheer", reage=False); c.plano(a - 0.1, 0.3, 1.95, 7.9, ate=b + 6, zoom=0.97); D.jump(a, h=0.15); a, b = c.diz(cam=None, cara="joy", gesto="point_up", reage=False); a, b = c.diz(cam=None, cara="joy", gesto=None, reage=False); P.jump(a, 0.15); T.face(a + 0.5, "joy"); C_.face(a, "joy")
    a, b = c.diz(cam=None, cara="joy", gesto="offer", reage=False); T.look(a, gx=0, gy=0); c.plano(a - 0.1, 0.78, 2.15, 8.8); X = {C_: -3.05, B: -2.15, T: -1.05, D: -0.1, L: 0.75, P: 1.75}; inscreva(S, a + 0.1, heroi=True)          # Super Tião pequenininho bem no fim, sem tapar ninguém
    for i, (q, x) in enumerate(X.items()):
        q.pose(a - 0.1, 0, x=c.x(x)); q.face(a + 0.5, "joy"); q.arms(b - 1.2 + 0.1 * i, "cheer", 0.3)
        for j in range(5):
            q.jump(b - 1.0 + j * 1.3 + 0.12 * i, h=0.14)
    c.t = max(c.t, a + 10.6)
    return c.fecha_cena(0.4, 0.4, abre=False)


def build_creditos(k=1.0):
    c = Heroi("ep7_23_creditos", "sala_heroi", "Cena extra", k); S, u = c.S, c.u; S.fade_in = 0.4; S.keep_feet = False; L, _ = _sofa(c)
    C_ = c.ator("cida", 0, 1, 0.7, cara="happy"); xs, ys = _senta(c, C_, 0.92); C_.pose(-1, 0, x=xs, y=c.assento("cida", 0.56) - (c.fl - c.st.at(0, 0.56, 0.75)[1] - 0.56 * u), lt=76, lk=70, rt=80, rk=74); T = c.tiao(-4.6, 1, 1.4, "surprised"); y0 = C_.get("y", 0); c.roteiro("creditos", [C_, T], (-0.7, 5.6))
    PIC = 0.95; mao = lambda t: C_.rig.hand_world(S._actor_pose(C_, t), "r"); C_.pose(0, 0.3, rs=70, re=20)
    from seqs.ep7_a import aranha_brilha

    def bicho(cv, t):
        if t < PIC + 0.8:
            x, y = mao(0.6); y -= 0.08 * u + (1 - min(1, t / 0.8)) ** 3 * 1.8 * u + max(0, t - PIC - 0.1) ** 2 * 6 * u; cv.drawLine(x, y - 5 * u, x, y, P_line(0.012 * u, "#FFFFFF")); aranha_brilha(cv, x, y, u, t)
    S.custom(bicho, z=1.5); c.plano(0, -0.9, 1.42, 5.7); c.t = PIC; S.sfx(PIC, "pop", 0.7); a, b = c.diz(cam=None, cara="shock", gesto=None, reage=False); C_.pose(a, 0.15, rs=130, re=30, ls=-60, le=-20); C_.pose(b - 0.4, 0.3, rs=30, re=30, ls=20, le=20); T.walk(b - 0.7, c.x(-2.6), 2.4)
    a, b = c.diz(cam=None, cara="worried", gesto="offer", reage=False); C_.face(b - 0.3, "happy")
    a, b = c.diz(cam=None, cara="happy", gesto=None, reage=False); up = a + 0.7; A = 0.72 * u; L.anim.key(up, 1.8, "io", dy=-A); C_.pose(up, 1.8, "io", y=y0 - A); S.sfx(up, "whoosh_up", 0.35); C_.face(up + 1.0, "surprised"); C_.look(up + 1.0, gx=0.3, gy=0.7); T.face(up + 0.6, "shock"); T.pose(up + 0.6, 0.3, ls=150, le=60, rs=150, re=60); T.look(b - 0.6, gx=0, gy=0)
    S.sfx(b - 0.8, "toim", 0.3)
    i = 0; t = up + 1.8
    while t < b + 7:
        L.anim.key(t, 0.7, "sine", dy=-A + (0.05 if i % 2 else -0.03) * u); C_.pose(t, 0.7, "sine", y=y0 - A + (0.05 if i % 2 else -0.03) * u); t += 0.7; i += 1
    t0 = b + 0.7; LT = [("Você também é um herói!", 130, "#FFC94A", 440), ("Escrito, animado e narrado em casa, com a voz do canal", 42, "#FBF8F3", 550), ("Até o próximo “E se…”", 42, "#FBF8F3", 620)]

    def fim(cv, t):
        if t > t0:
            cv.drawColor(C("#1E1230", int(165 * min(1, (t - t0) / 0.4))))
            for i, (s, z, cor, y) in enumerate(LT):
                _texto(cv, s, y, z, cor, min(1.0, max(0.0, (t - t0 - 0.2 - 0.4 * i) / 0.4)), 12)
    S.custom(fim, screen=True); c.t = t0 + 4.2; c._cam = None
    return c.fecha_cena(0.0, 0.8, abre=False)
