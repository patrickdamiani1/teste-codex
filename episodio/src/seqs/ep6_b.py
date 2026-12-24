"""EP06 · a fábrica, o treino e a viagem."""
import math
import skia
from scene import W, H
from rig import C, P_fill, P_line, filled, rrect_path, OUT
from seqs.ep6_base import Natal, Ceu, biscoito, caixa, radio, notas, LARX, LARD
from seqs.ep6_fabrica import saco_com_gente, _solto
from natal import Treno, neve, lua, saco, presente, brilho, M


def build_fabrica(k=1.0):
    c = Natal("ep6_09_fabrica", "fabrica_natal", "A fábrica", k); S, u = c.S, c.u; S.fade_in = 0.3
    N = c.ator("noel", -4.4, 1, 0.9, cara="happy", ls=-62, le=-8, hand_l="grip"); c.curativo(N); A = c.ator("duende", 1.0, -1, 1.0, cara="happy"); B = c.ator("duenda", 1.95, -1, 1.05, cara="happy")
    T = _solto(S, c.tiao(-1.0, 1, 1.3, "worried", y=c.fl + 0.62 * u)); T.kname = "no saco"; F = c.tiao(-1.0, 1, 1.3, "joy", visible=0.0)
    c.roteiro("fabrica", [N, A, B, F], (0.0, 6.6)); c.cam(0.1, 6.6, t=0, zoom=0.94); c._corte = 0
    a, b = c.diz(cam=None, reage=False); f = N.walk(0.6, c.x(0.0), 4.4 / (b - 0.6)); c.manca(N, 0.7, f)
    sx = lambda t: min(c.x(-1.0), S._actor_pose(N, t)["x"] - 1.2 * u) if t < f + 0.2 else c.x(-1.0)
    esp, q = [1e9], [1e9]; dt = T.rig.draw

    def segue(cv, p, **kw):
        p["x"] = sx(segue.t); p["walk"] = 0.0; dt(cv, p, **kw)
    segue.t = 0.0; T.rig.draw = segue; S.custom(lambda cv, t: setattr(segue, "t", t), z=-70)
    saco_com_gente(S, u, lambda t: (sx(t), c.fl + 0.0 * u, 2.0 * math.sin(t * 11) * (1.0 if t < f or esp[0] - 0.1 < t < esp[0] + 0.4 else 0.25), 1.0 if t < q[0] else max(0.35, 1 - (t - q[0]) * 2.6)), [T], z=1.15)
    A.pose(b - 0.6, 0.3, rs=140, re=10); A.jump(b - 0.5, h=0.12); B.jump(b - 0.3, h=0.12)
    N.pose(b, 0.3, ls=-10, le=10, hand_l="open")
    a, b = c.diz(cam=(0.1, 5.8), cara="joy", gesto="cheer"); N.face(a, "happy"); A.arms(b, "relax", 0.3)
    a, b = c.diz(cam=(-0.2, 5.2), cara="happy", gesto="shrug"); N.look(a, gx=0.6, gy=0.2)
    esp[0] = b + 0.05; S.sfx(esp[0] - 0.05, "fof", 0.7); S.sfx(esp[0], "pop", 0.4); N.face(esp[0] + 0.1, "surprised"); A.look(esp[0], gx=0.9, gy=0.2)
    c.t = b + 0.5; a, b = c.diz(cam=None, cara="shock", gesto="point"); T.pose(b - 0.5, 0.25, "back", y=c.fl - 0.16 * u); T.look(b - 0.3, gx=0.8, gy=0); S.sfx(b - 0.5, "pop", 0.6); T.face(b - 0.4, "grin")
    a, b = c.diz(cam=None, cara="shock", gesto="panic"); B.jump(a, h=0.18); N.face(a + 0.4, "shock"); N.turn(a + 0.3, -1); A.jump(a + 0.3, h=0.14)
    p = b - 0.05; q[0] = p; T.pose(p, 0, visible=0.0); F.pose(p, 0, visible=1.0); F.pose(-1, 0, y=c.fl - 0.35 * u); F.pose(p, 0.18, "out", y=c.fl - 0.75 * u); F.pose(p + 0.18, 0.2, "in", y=c.fl)
    F.pose(p, 0.15, "out", rs=140, ls=-140, re=10, le=-10); S.sfx(p, "whoosh_up", 0.5); S.sfx(p + 0.38, "fof", 0.7); c.t = p + 0.5
    a, b = c.diz(cam=None, cara="joy", gesto=None, reage=False); F.look(a + 0.1, gx=0.6, gy=-0.7, head=-6); F.pose(a + 0.7, 0.3, "back", rs=70, ls=-70, re=30, le=-30); F.arms(b + 0.2, "relax", 0.3); F.look(b + 0.3, gx=0.5, gy=0, head=0)
    a, b = c.diz(cam=(-0.5, 4.6), cara="annoyed", gesto="point_up"); F.face(a, "worried")
    a, b = c.diz(cam=(-0.6, 4.4), cara="smug", gesto="shrug"); F.face(b - 0.6, "grin"); N.face(b, "bored")
    B.walk(b, c.x(0.9), 1.6); A.walk(b, c.x(1.75), 1.6, face=False); N.walk(b, c.x(2.9), 1.7); N.turn(b + 1.75, -1)
    a, b = c.diz(cam=(0.9, 5.8), cara="surprised", gesto="point_up", reage=False); B.look(a + 0.4, gx=0.6, gy=-0.6, head=-8); F.face(a, "happy"); N.face(a + 0.6, "happy")
    a, b = c.diz(cam=(0.4, 4.7), cara="sad", gesto="ears", reage=False); F.look(a + 0.5, gx=0.7, gy=0.2); F.face(a + 1.0, "surprised")
    a, b = c.diz(cam=(0.0, 4.3), cara="annoyed", gesto="point"); A.face(a + 1.0, "surprised")
    a, b = c.diz(cam=(0.7, 4.7), cara="smug", gesto="fists", reage=False); A.arms(b + 0.1, "relax", 0.3); B.face(b, "joy"); F.face(b + 0.1, "joy")
    return c.fecha_cena(0.8)


def build_doutora(k=1.0):
    c = Natal("ep6_10_doutora", "fabrica_natal", "Repouso", k); S, u = c.S, c.u
    N = c.sentado("noel", -0.9, 1, 1.0, cara="happy", ls=20, le=30, rs=30, re=30); c.curativo(N); B = c.ator("duenda", 0.55, -1, 1.2, cara="determined"); A = c.ator("duende", 1.6, -1, 1.1, cara="worried"); T = c.tiao(2.5, -1, 1.0, "worried")
    c.roteiro("doutora", [N, B, A, T], (0.7, 6.2)); c.cam(0.6, 6.0, t=0, zoom=0.94); c._corte = 0; c.espera(0.25)
    a, b = c.diz(cam=None, cara="determined", gesto="offer"); c.diz(cam=(-0.6, 4.2), cara="smug", gesto="shrug")
    a, b = c.diz(cam=(0.0, 4.2), cara="neutral", gesto=None); B.walk(a - 0.5, c.x(0.2), 1.2); B.pose(a + 0.1, 0.3, lean=12, rs=55, re=5)
    a, b = c.diz(cam=None, cara="grit", gesto=None); N.look(a, gx=0.1, gy=-0.6); N.pose(a + 0.1, 0.2, squash=1.03); N.face(a + 0.7, "smug")
    a, b = c.diz(cam=None, cara="smug", gesto=None); B.pose(b - 0.25, 0.12, rs=66, re=2, lean=16); B.pose(b + 0.1, 0.3, rs=20, re=20, lean=0)
    a, b = c.diz(cam=(-0.4, 4.4), cara="shout", gesto="panic", reage=False); S.sfx(a - 0.1, "toim", 0.4)
    for i in range(5):
        N.pose(a + i * 0.24, 0.1, "out", lift=0.06 * u); N.pose(a + 0.12 + i * 0.24, 0.1, "in", lift=0)
    T.face(a, "shock"); A.face(a, "shock"); B.walk(b - 0.2, c.x(0.55), 1.2, face=False)
    a, b = c.diz(cam=(0.0, 4.6), cara="annoyed", gesto="point_up"); N.face(a + 0.5, "sad"); N.arms(a, "relax", 0.3)
    a, b = c.diz(cam=(1.0, 5.2), cara="worried", gesto="offer"); T.face(a + 0.6, "sad")
    a, b = c.diz(cam=None, cara="sad", gesto="reach_up", reage=False); B.jump(a + 1.0, h=0.2); B.jump(b - 0.6, h=0.2); B.arms(b + 0.2, "relax", 0.3)
    a, b = c.diz(cam=(-0.8, 3.9), cara="sad", gesto=None, reage=False); N.look(a, gx=0.3, gy=0.7, head=8)
    a, b = c.diz(cam=(0.7, 6.0), reage=False); m = b - 1.5
    for q, d in ((B, 0.0), (A, 0.25), (N, 0.5)):
        q.look(m + d, gx=0.85, gy=0, head=0); q.face(m + d + 0.1, "smug")
        if q is not N:
            q.turn(m + d, 1)
    S.sfx(m, "tik", 0.4); S.sfx(m + 0.25, "tik", 0.4); S.sfx(m + 0.5, "tik", 0.4); T.look(m + 0.9, gx=-0.8, gy=0); T.look(m + 1.4, gx=0.8, gy=0)
    a, b = c.diz(cam=(1.6, 4.4), cara="worried", gesto=None, reage=False); T.pose(a + 0.3, 0.2, squash=0.95); T.look(a, gx=0.6, gy=0)
    return c.fecha_cena(0.7)


def build_treino(k=1.0):
    c = Natal("ep6_11_treino", "fabrica_natal", "O ajudante", k); S, u = c.S, c.u
    N = c.sentado("noel", -1.6, 1, 1.0, cara="happy", ls=20, le=30, rs=30, re=30); c.curativo(N); T = c.tiao(0.1, -1, 1.3, "surprised"); A = c.ator("duende", 1.25, -1, 1.2, cara="happy"); B = c.ator("duenda", 2.2, -1, 1.1, cara="happy")
    c.roteiro("treino", [N, T, A, B], (0.3, 6.4)); c.cam(-0.4, 5.0, t=0, zoom=0.94); c._corte = 0; c.espera(0.2)
    c.diz(cam=None, cara="happy", gesto="offer"); a, b = c.diz(cam=(-0.2, 4.2), cara="joy", gesto="cheer"); T.jump(a, h=0.2); T.jump(a + 0.9, h=0.2); T.turn(b, 1)
    # 1. embrulho
    a, b = c.diz(cam=(0.6, 4.4), cara="determined", gesto="point_up", reage=False); c.na_mao(A, caixa(22, 18, "#E2433C", "#FFF3C8"), b - 0.6, b + 6.5, lado="l", dy=0.1); A.pose(b - 0.7, 0.3, ls=70, le=20, hand_l="grip"); T.look(a, gx=0.7, gy=0)
    a, b = c.diz(cam=(0.1, 4.0), cara="determined", gesto=None, reage=False); m = a + (b - a) * 0.42
    for i in range(6):
        t = a + 0.05 + i * (m - a) / 6; T.pose(t, 0.1, rs=70 if i % 2 else 45, re=70 if i % 2 else 110, ls=45 if i % 2 else 70, le=110 if i % 2 else 70); S.sfx(t, "rip" if i % 3 == 0 else "fof", 0.22)
    c.na_mao(T, caixa(27, 24, "#3FA06A", "#FFC94A"), m - 0.1, b + 1.2, lado="r", dy=0.15, dx=0.03); T.pose(m, 0.25, rs=75, re=25, ls=-20, le=20); T.face(m + 0.1, "worried"); T.look(m + 0.1, gx=0.7, gy=0.5, head=6); A.face(m + 0.4, "surprised"); B.face(m + 0.4, "grin")
    T.pose(b - 0.3, 0.1, rs=95, re=10); T.pose(b - 0.15, 0.1, rs=70, re=30); T.pose(b, 0.1, rs=95, re=10); T.arms(b + 1.0, "relax", 0.2); T.face(b + 0.7, "grin"); T.look(b + 0.6, gx=0.5, gy=0, head=0)
    # 2. pé de pluma
    a, b = c.diz(cam=(0.4, 5.0), cara="smug", gesto="shrug", reage=False); c.t = b + 0.2; T.turn(b - 0.3, -1); T.face(b, "determined"); x = 0.1; t = b + 0.1
    for i in range(4):
        x -= 0.2; T.pose(t, 0.42, "io", x=c.x(x), lift=0.10 * u, squash=1.04, ls=-60, rs=60, le=-20, re=20); T.pose(t + 0.42, 0.1, "in", lift=0, squash=0.94); S.sfx(t + 0.5, "thud", 0.75); c.tremor(t + 0.5, 0.2, 0.02); t += 0.62
        for q in (A, B):
            q.pose(t - 0.1, 0.07, "out", lift=0.05 * u); q.pose(t, 0.09, "in", lift=0)
    c.t = t + 0.1; A.face(c.t - 0.8, "shock"); T.arms(c.t, "relax", 0.3); T.pose(c.t, 0.2, squash=1)
    a, b = c.diz(cam=(0.9, 5.2), cara="annoyed", gesto="offer"); T.turn(a, 1); T.face(a + 0.4, "worried"); T.turn(b + 0.2, -1)
    # 3. a risada
    a, b = c.diz(cam=(-1.1, 4.4), cara="happy", gesto="point_up"); r = b - 1.4; N.pose(r, 0.2, ls=30, le=95, rs=30, re=95); N.face(r, "joy")
    for i in range(3):
        N.pose(r + i * 0.4, 0.1, squash=0.95); N.pose(r + 0.15 + i * 0.4, 0.2, squash=1.0)
    a, b = c.diz(cam=(-0.8, 4.4), cara="determined", gesto=None); T.pose(a, 0.2, ls=30, le=95, rs=30, re=95); T.pose(b, 0.3, ls=4, le=18, rs=-4, re=18); T.face(b, "worried")
    a, b = c.diz(cam=None, cara="happy", gesto=None); r = b - 1.4; N.pose(r, 0.2, ls=30, le=95, rs=30, re=95); N.face(r, "joy")
    for i in range(3):
        N.pose(r + i * 0.4, 0.1, squash=0.94); N.pose(r + 0.15 + i * 0.4, 0.2, squash=1.0)
    a, b = c.diz(cam=(-0.4, 4.0), cara="sad", gesto=None); T.look(a, gx=0.2, gy=0.8, head=9); T.pose(a, 0.3, ls=20, le=80, rs=20, re=80); T.arms(b, "relax", 0.3); T.look(b, gx=0.6, gy=0, head=0)
    a, b = c.diz(cam=(-1.0, 4.2), cara="smug", gesto="offer"); c.na_mao(N, lambda cv, t: biscoito(cv, 0, -4, 6.5), a + 0.3, b + 0.3); T.face(b - 0.4, "joy"); N.arms(b + 0.3, "relax", 0.3)
    B.walk(b, c.x(0.45), 1.8); A.walk(b, c.x(1.5), 1.2, face=False); T.turn(b + 0.4, 1)
    a, b = c.diz(cam=(0.1, 4.8), cara="joy", gesto=None, reage=False); B.pose(a + 0.3, 0.3, rs=130, re=5); B.jump(a + 0.5, h=0.32); p = a + 0.85; T.pose(p, 0, gorro=1.0); S.sfx(p, "pop", 0.6); S.sfx(p + 0.1, "plim", 0.5); B.arms(p + 0.4, "relax", 0.3); T.pose(p, 0.12, squash=0.93); T.pose(p + 0.12, 0.2, "back", squash=1); T.face(p + 0.1, "joy"); T.arms(p + 0.5, "cheer", 0.3)
    a, b = c.diz(cam=(0.0, 6.2), reage=False); T.arms(a, "relax", 0.3); T.pose(b - 1.6, 0.25, rs=40, re=130, ls=20, le=80); T.face(b - 1.6, "determined"); A.face(a, "joy"); A.arms(b - 1.5, "cheer", 0.3); B.arms(b - 1.3, "cheer", 0.3); A.jump(b - 1.3, h=0.15); B.jump(b - 1.1, h=0.15)
    return c.fecha_cena(0.6)


def build_voo(k=1.0):
    c = Ceu("ep6_12_voo", "Segura firme", k); S, N, T = c.S, c.N, c.T; S.fade_in = 0.25
    c.roteiro("voo", [N, T], (0.2, 6.9)); c._corte = 1e9; S.sfx(0, "whoosh_up", 0.7); c.solavancos.append((0.0, 1.8, -0.6, -14)); c.plano(0); T.face(0, "shock"); T.pose(0, 0, rs=60, re=20); c.espera(0.35)
    a, b = c.diz(cam=None, cara="grin", gesto=None)
    a, b = c.diz(cam=None, cara="joy", gesto=None); T.pose(a - 0.05, 0.2, "back", rs=150, re=12, ls=-150, le=-12); S.sfx(b, "whoosh_down", 0.35)
    a, b = c.diz(cam=None, cara="surprised", gesto=None, reage=False); c.plano(a - 0.1, 0.1, 6.0, 1.45, ate=b); T.arms(a, "point", 0.3, rs=62); T.look(a, gx=0.7, gy=0.8, head=8); T.face(b - 1.2, "joy"); T.look(b, gx=0.5, gy=0, head=0); T.arms(b, "relax", 0.3, rs=30, re=30)
    a, b = c.diz(cam=None, cara="smug", gesto=None); c.plano(a - 0.1, 0.15, 6.2, 1.8); N.look(a, gx=-0.8, gy=0)
    a, b = c.diz(cam=None, cara="surprised", gesto=None); T.pose(a, 0.3, rs=40, re=100, ls=-10)
    a, b = c.diz(cam=None, cara="happy", gesto=None); N.look(b, gx=0.7, gy=0.1); T.pose(b, 0.3, rs=80, re=12); T.face(b, "determined")
    a, b = c.diz(cam=None, cara="happy", gesto=None, reage=False); c.solavancos.append((b - 0.2, 2.4, 0.0, -26)); c.solavancos.append((b - 0.2, 2.6, 0.55, 0)); S.sfx(b - 0.2, "whoosh_up", 0.7)
    a, b = c.diz(cam=None, cara="shock", gesto=None, reage=False); c.plano(a - 0.1, 0.2, 7.2, 2.2); N.pose(a, 0.2, ls=-120, le=-20); T.face(a, "scared"); T.pose(a, 0.2, rs=150, ls=-140); N.pose(b + 0.6, 0.3, ls=30, le=60)
    a, b = c.diz(cam=None, cara="worried", gesto=None); T.pose(a, 0.3, rs=80, re=12, ls=-10, le=10); m = a + (b - a) * 0.6; T.face(m, "grin"); N.face(m, "happy")
    a, b = c.diz(cam=None, reage=False); c.plano(a - 0.1, 0.2, 6.6, 1.9, ate=b); T.face(b - 0.8, "worried"); N.face(b - 0.8, "surprised"); N.look(b - 0.8, gx=0.8, gy=-0.4); T.look(b - 0.8, gx=0.8, gy=-0.4)

    def chega(cv, t):
        q = max(0.0, min(1.0, (t - (b - 1.8)) / 2.4)); cv.drawColor(C("#DCE6FA", int(190 * q)))
    S.custom(chega, screen=True); neve(S, 260, -900, 11, 2.0); it = S.screen_items[-1]; d0 = it.fn; it.fn = lambda cv, t: d0(cv, t) if t > b - 1.8 else None
    S.sfx(b - 1.8, "whoosh_down", 0.6); c._cam = None
    return c.fecha_cena(0.6, abre=False)


def build_nevasca(k=1.0):
    c = Ceu("ep6_13_nevasca", "A nevasca", k, vento=-900); S, N, T, R = c.S, c.N, c.T, c.R
    c.roteiro("nevasca", [N, T], (0.2, 6.9)); c._corte = 1e9; c.plano(0, ate=4); N.face(-1, "worried"); T.face(-1, "scared"); brilha = [1e9, 1e9, 1e9]; limpa = [1e9]; neve(S, 260, -1000, 11, 2.0); extra = S.screen_items[-1]
    R.nariz = lambda t: t > brilha[0]
    forca = lambda t: 0.0 if t < brilha[0] else 0.35 if t < brilha[1] else 0.65 if t < brilha[2] else 1.0

    def nevoa(cv, t):
        q = 1.0 - max(0.0, min(1.0, (t - limpa[0]) / 1.6)); cor = "#DCE6FA"; r = c.st.W
        g = forca(t); cv.drawRect(skia.Rect.MakeWH(c.st.W, c.st.H), P_fill(cor, int((178 - 60 * g) * q)))
        if g > 0:                                 # luz do nariz abrindo caminho
            x, y = R.ponto(t, 128 + 72 + 52, -81); e = g * (0.92 + 0.08 * math.sin(t * 7)); K = 2.3 * c.u * e
            cv.drawCircle(x, y, K, skia.Paint(AntiAlias=True, BlendMode=skia.BlendMode.kPlus, Shader=skia.GradientShader.MakeRadial(skia.Point(x, y), K, [C("#FF6A50", int(200 * e)), C("#FF6A50", int(70 * e)), C("#FF6A50", 0)], [0, 0.35, 1])))
            cv.drawCircle(x, y, 0.09 * c.u * (0.8 + 0.3 * e), P_fill("#FF4A3C"))
    S.custom(nevoa, z=20); d0 = extra.fn; extra.fn = lambda cv, t: d0(cv, t) if t < limpa[0] + 0.8 else None
    for i in range(7):
        c.solavancos.append((0.4 + i * 1.7, 0.9, 0.0, 8 if i % 2 else -8))
    S.sfx(0.1, "whoosh_up", 0.5); S.sfx(2.6, "whoosh_down", 0.5); c.espera(0.2)
    a, b = c.diz(cam=None, cara="worried", gesto=None); N.pose(a, 0.3, ls=60, le=95)
    a, b = c.diz(cam=None, cara="scared", gesto=None); a, b = c.diz(cam=None, cara="sad", gesto=None, reage=False); c.plano(a - 0.1, 0.1, 6.1, 1.75, ate=b + 1); N.pose(a, 0.3, ls=30, le=60); N.look(a, gx=0.2, gy=0.7, head=8)
    brilha[0] = b - 0.3; S.sfx(b - 0.3, "plim", 0.3)
    a, b = c.diz(cam=None, cara="surprised", gesto=None, reage=False); T.pose(a, 0.25, rs=88, re=0, hand_r="point"); T.look(a, gx=0.8, gy=0); N.look(a + 0.5, gx=0.8, gy=0, head=0); N.face(a + 0.6, "surprised")
    c.diz(cam=None, cara="happy", gesto=None)
    a, b = c.diz(cam=None, cara="joy", gesto=None, reage=False); c.plano(a - 0.1, 0.3, 6.6, 1.85); T.pose(a, 0.3, rs=130, re=30, ls=-130, le=-30, hand_r="open"); brilha[1] = b - 0.2; S.sfx(brilha[1], "ding", 0.4)
    c.diz(cam=None, cara="joy", gesto=None); a, b = c.diz(cam=None, cara="joy", gesto=None, reage=False); brilha[2] = a + (b - a) * 0.55; S.sfx(brilha[2], "ding", 0.45); limpa[0] = b + 0.1
    a, b = c.diz(cam=None, cara="smug", gesto=None); N.look(a, gx=-0.8, gy=0); T.face(a + 0.5, "grin"); T.pose(a, 0.3, rs=30, re=30, ls=-10, le=10)
    a, b = c.diz(cam=None, cara="joy", gesto=None, reage=False); c.plano(a - 0.1, 0.2, 7.0, 1.95); T.pose(a + 0.5, 0.25, rs=70, re=0, hand_r="point"); N.face(a + 0.6, "joy"); c.solavancos.append((b - 0.2, 1.6, -0.5, 12)); S.sfx(b, "whoosh_down", 0.5)
    c._cam = None
    return c.fecha_cena(0.6, abre=False)


def _saquinho(c, T, t0=-1.0, t1=1e9):
    """o saco nas costas do Tião"""
    u = c.u

    def draw(cv, t):
        if not t0 <= t < t1:
            return
        p = c.S._actor_pose(T, t)
        if p.get("visible", 1) < 0.5:
            return
        x, y = T.rig.hand_world(p, "l"); f = 1 if p["facing"] >= 0 else -1; s = M * u * 0.92 * p["scale"]
        cv.save(); cv.translate(x - 0.16 * u * f, y + 0.60 * u * p["scale"]); cv.scale(s * f, s); saco(cv, 0, 0, 1.0); cv.restore()
    c.S.custom(draw, z=T.z - 0.02)


def build_nilo(k=1.0):
    c = Natal("ep6_14_nilo", "sala_nilo_natal", "A casa do seu Nilo", k); S, u = c.S, c.u; c.neve_na_janela(); S.suave = (24, 1e9)
    T = c.tiao(-1.7, 1, 1.4, "worried", gorro=1.0, visible=0.0); O = c.ator("nilo", 4.3, -1, 1.2, cara="annoyed")
    luz = c.luz("#7E88D8", z=45, chaves=((0, 0.5), (8.0, 0.5), (9.5, 0.12)))
    c.roteiro("nilo", [T, O], (-0.2, 6.2)); c.cam(-0.2, 6.2, t=0, zoom=0.92); c._corte = 0
    a, b = c.diz(cam=None, reage=False); f = c.sai_da_lareira(T, b - 1.3, -1.0); T.face(b - 0.9, "grin"); c.no_chao(lambda cv, t: saco(cv, 0, 0, 1.0), -2.35, t0=b - 0.6, z=1.2, k=0.92)
    c.t = max(f, b) + 0.1
    a, b = c.diz(cam=(-0.9, 4.2), cara="smug", gesto=None); T.pose(a - 0.1, 0.25, ls=-60, rs=60, le=-20, re=20); x = -1.0; t = a
    while t < b - 0.3:
        x += 0.16; T.pose(t, 0.34, "io", x=c.x(x), lift=0.07 * u); T.pose(t + 0.34, 0.08, "in", lift=0); S.sfx(t + 0.38, "tik", 0.2); t += 0.5
    f = O.walk(b - 0.4, c.x(1.95), 1.5); c.t = b + 0.6
    a, b = c.diz(cam=(0.5, 5.4), cara="annoyed", gesto="fists"); T.face(a, "shock"); T.startle(a); T.arms(a + 0.4, "relax", 0.3)
    x = x + 0.0
    a, b = c.diz(cam=(-0.2, 4.0), cara="worried", gesto="shrug")
    a, b = c.diz(cam=(1.3, 4.0), cara="annoyed", gesto=None); m = a + (b - a) * 0.35; O.face(m, "sad"); O.look(m, gx=-0.5, gy=0.5, head=5); T.face(m, "worried")
    a, b = c.diz(cam=(-0.2, 4.0), cara="grin", gesto="point", ); T.turn(a, -1); T.turn(b, 1); O.look(a, gx=0.6, gy=0, head=0); O.face(b, "surprised")
    # vai buscar o presente
    T.walk(b + 0.1, c.x(-1.6), 1.8); g = b + 0.85; T.turn(g + 0.1, 1); c.na_mao(T, caixa(30, 25, "#4F8FD0", "#FFC94A"), g, 1e9, lado="2", dy=0.13); pega = len(S.items) - 1; T.pose(g, 0.25, rs=62, re=20, ls=72, le=8, hand_l="grip", hand_r="grip"); T.walk(g + 0.25, c.x(0.55), 1.7); c.t = g + 1.6
    a, b = c.diz(cam=(0.8, 4.8), cara="worried", gesto="offer")
    a, b = c.diz(cam=None, cara="happy", gesto=None); da = b + 0.1
    it = S.items[pega]; fn = it.fn; it.fn = lambda cv, t: fn(cv, t) if t < da else None; T.arms(da + 0.1, "relax", 0.3)
    O.pose(da - 0.3, 0.3, rs=22, re=62, ls=28, le=58, hand_l="grip", hand_r="grip"); abre = da + 1.0; c.na_mao(O, caixa(30, 25, "#4F8FD0", "#FFC94A"), da, abre, lado="2", dy=0.13); c.na_mao(O, radio, abre, 1e9, lado="2", dy=0.10, k=1.05); S.sfx(da + 0.5, "rip", 0.4); S.sfx(abre, "plim", 0.4)
    c.t = abre + 0.3; a, b = c.diz(cam=(1.2, 4.2), cara="surprised", gesto=None, reage=False); O.look(a, gx=0.4, gy=0.7, head=8); m = a + (b - a) * 0.4; O.face(m, "sad", brow=0.6); O.pose(m, 1.5, lagrima=0.8)
    notas(c, lambda t: ((lambda h: (h[0] - 0.3 * u, h[1] - 0.3 * u))(O.rig.hand_world(S._actor_pose(O, t), "r"))), a + 0.4, 1e9)
    a, b = c.diz(cam=(0.8, 4.6), cara="worried", gesto=None); a, b = c.diz(cam=None, cara="sad", gesto=None); O.look(a, gx=-0.7, gy=0, head=-6); O.look(b, gx=0.6, gy=0.2, head=0)
    a, b = c.diz(cam=(0.2, 4.4), cara="happy", gesto="offer"); O.face(b - 1.0, "surprised"); O.pose(b - 0.5, 1.5, lagrima=0.3)
    c.diz(cam=(1.2, 4.0), cara="worried", gesto=None); a, b = c.diz(cam=(0.7, 4.8), cara="joy", gesto="point"); O.face(a + 0.5, "happy"); O.pose(a, 1.0, lagrima=0.0)
    a, b = c.diz(cam=(0.4, 5.6), reage=False); O.face(a, "joy"); T.face(a, "joy"); T.arms(a + 0.4, "offer", 0.3, rs=140, re=20); T.arms(a + 1.6, "relax", 0.3)
    return c.fecha_cena(0.5)


def build_rua(k=1.0):
    c = Natal("ep6_15_rua", "telhado_neve", "Chaminé por chaminé", k, ceu=True); S, u = c.S, c.u; neve(S, 150, 14, 5); lua(c, -2.6, 3.9, 0.45)
    R = Treno(c, lambda t: (c.x(-3.05), c.fl + 0.04 * u, 0), gente=(("noel", 0.42),), z=0.9, scale=0.72, correndo=0.0); R.g["noel"].face(-1, "happy"); S.keep_feet = False
    T = c.tiao(0.2, 1, 1.3, "determined", gorro=1.0, ls=-50, le=-30, hand_l="grip"); _saquinho(c, T, t1=99)
    c.roteiro("entregas", [T], (0, 6), ate=1); S.cut(0, c.x(-0.3), c.fl - 2.1 * u, 8.8 * u); S.move(0.05, 4, c.x(-0.25), c.fl - 2.05 * u, 8.5 * u, ease="lin")
    a, b = c.diz(cam=None, reage=False); f = T.walk(0.5, c.x(1.75), 0.85); bx, by = c.st.at(2.3, 1.69, 0.9)
    j = max(f, b - 1.0); T.face(j - 0.2, "grin"); T.pose(j, 0.12, squash=0.85); T.pose(j + 0.12, 0.35, "out", y=by - 0.2 * u, x=bx, squash=1.05, rs=150, re=5); T.pose(j + 0.47, 0.32, "in", y=by + 1.9 * u); T.pose(j + 0.8, 0, visible=0.0); S.sfx(j + 0.1, "whoosh_up", 0.5); S.sfx(j + 0.75, "fof", 0.7); S.sfx(j + 0.8, "whoosh_down", 0.4)
    # depois do pulo ele some para dentro da chaminé
    des = T.rig.draw

    def some(cv, p, **kw):
        cv.save()
        if some.t >= j + 0.4:
            cv.clipRect(skia.Rect.MakeLTRB(0, 0, c.st.W, by), doAntiAlias=True); kw = dict(kw, shadow_y=None)
        des(cv, p, **kw); cv.restore()
    some.t = 0.0; T.rig.draw = some; S.custom(lambda cv, t: setattr(some, "t", t), z=-70)
    sq = [q for q in S.items if getattr(q, "z", 0) == T.z - 0.02][-1]; f0 = sq.fn; sq.fn = lambda cv, t: f0(cv, t) if t < j + 0.35 else None
    c.t = max(c.t, j + 0.8); c._cam = None
    return c.fecha_cena(0.1, abre=False)


def _entrega(sid, cenario, n, desenho, alvo=1.05, rindo=False, k=1.0):
    c = Natal(sid, cenario, "A rua inteira", k); S, u = c.S, c.u; c.neve_na_janela()
    T = c.tiao(-1.75, 1, 1.4, "grin", gorro=1.0, visible=0.0); c.roteiro("entregas", [T], (0, 5.4), pula=n, ate=n + 1); c.cam(-0.2, 5.6, t=0, zoom=0.93); c._corte = 0
    f = c.sai_da_lareira(T, 0.2, -0.4); c.t = f - 0.35; g = f - 0.2; T.pose(g, 0.25, rs=62, re=20, ls=72, le=8, hand_l="grip", hand_r="grip"); p = [1e9]
    c.na_mao(T, desenho, g, 1e9, lado="2", dy=0.13); it = S.items[-1]; fn = it.fn; it.fn = lambda cv, t: fn(cv, t) if t < p[0] else None
    a, b = c.diz(cam=None, cara="joy", gesto=None); f = T.walk(a + 0.1, c.x(alvo - 0.5), 1.3); p[0] = max(f, b) + 0.1; T.pose(p[0] - 0.2, 0.2, lean=14, rs=45, ls=50, re=5, le=5)
    ini = p[0]; c.no_chao(desenho, alvo, t0=1e9, z=1.2); q = S.items[-1]; u_ = c.u

    def chao(cv, t):
        if t >= ini:
            cv.save(); cv.translate(c.x(alvo), c.fl); cv.scale(M * u_, M * u_); desenho(cv, t); cv.restore()
    q.fn = chao; S.sfx(ini, "tok", 0.4); S.sfx(ini + 0.1, "plim", 0.35); T.pose(ini + 0.1, 0.25, "back", lean=0); T.arms(ini + 0.15, "cheer", 0.25); T.jump(ini + 0.2, h=0.14); c.t = ini + 0.8
    return c.fecha_cena(0.0)


def boneca(cv, t):
    presente(cv, 0, 0, 24, 30, "#F08AA0", "#FFF3C8")


def bola(cv, t):
    presente(cv, 0, 0, 30, 28, "#4F8FD0", "#FFC94A")


def trem(cv, t):
    presente(cv, 0, 0, 38, 20, "#E2433C", "#8FE0D6")


def build_amarela(k=1.0):
    return _entrega("ep6_16_amarela", "casa_amarela", 1, boneca, k=k)


def build_vermelha(k=1.0):
    return _entrega("ep6_17_vermelha", "casa_vermelha", 2, bola, k=k)


def build_verde(k=1.0):
    return _entrega("ep6_18_verde", "casa_verde", 3, trem, k=k)


def build_conta(k=1.0):
    c = Natal("ep6_19_conta", "telhado_neve", "Cinco biscoitos", k, ceu=True); S, u = c.S, c.u; neve(S, 150, 14, 6); lua(c, 3.6, 4.1, 0.45); S.keep_feet = False
    R = Treno(c, lambda t: (c.x(-2.0), c.fl + 0.06 * u, 0), gente=(("noel", 0.1),), z=0.9, scale=0.95, correndo=0.0, renas=0); N = R.g["noel"]; N.face(-1, "happy")
    T = c.tiao(0.95, -1, 1.3, "grin", gorro=1.0); c.roteiro("entregas", [T], (-0.4, 5.6), pula=4); c.el["noel"] = N; c._corte = 1e9
    S.cut(0, c.x(-0.7), c.fl - 1.32 * u, 5.8 * u); S.move(0.05, 7, c.x(-0.7), c.fl - 1.3 * u, 5.3 * u, ease="lin"); c._cam = None; c.espera(0.2)
    a, b = c.diz(cam=None, cara="joy", gesto=None, reage=False); m = a + (b - a) * 0.45; N.face(m, "smug"); N.pose(m, 0.3, rs=60, re=60)
    a, b = c.diz(cam=None, cara="worried", gesto=None, reage=False); T.arms(a, "think", 0.3); T.look(a, gx=0.3, gy=-0.6); T.look(a + (b - a) * 0.55, gx=0.7, gy=0); T.face(a + (b - a) * 0.6, "grin"); T.pose(b - 0.7, 0.25, ls=25, le=90, rs=25, re=90)
    a, b = c.diz(cam=None, cara="joy", gesto=None, reage=False); T.face(a + 0.5, "joy"); T.arms(a + 0.5, "cheer", 0.3); T.jump(a + 0.6, h=0.15)
    return c.fecha_cena(0.6, abre=False)
