"""EP06 · da vila até a chegada na fábrica."""
import math
import skia
from scene import W, H, Actor
from rig import C, P_fill, P_line, filled, rrect_path
from seqs.ep2_a import _texto
from seqs.ep6_base import Natal, Ceu, biscoito, LARX, LARD
from seqs.ep6_fabrica import saco_com_gente, _solto
from seqs.inscreva import inscreva
from natal import Treno, neve, lua, saco, presente, M


def _titulo(S, linhas, sub=None, y0=215):
    def draw(cv, t):
        y = y0
        for i, (s, z, cor) in enumerate(linhas):
            d = t - 0.5 - i * 0.6
            if d > 0:
                e = 1 + 0.35 * math.exp(-9 * d) * math.cos(16 * d)
                cv.save(); cv.translate(W / 2, y); cv.scale(e, e); cv.translate(-W / 2, -y); _texto(cv, s, y, z, cor, min(1, d / 0.12), 20); cv.restore()
            y += 185
        if sub:
            _texto(cv, sub, y0 + 185 * len(linhas) - 85, 46, "#FBF8F3", min(1.0, max(0.0, (t - 2.2) / 0.5)), 10)
    S.custom(draw, screen=True)


def build_vila(k=1.0):
    c = Natal("ep6_00_vila", "vila_neve", "Noite de Natal", k, ceu=True); S, u = c.S, c.u; S.fade_in = 0.5; S.keep_feet = False
    lua(c, 2.6, 4.1, 0.42); neve(S, 150, 14); c.roteiro("vila", [], (0, 9))
    a, b = c.diz(cam=None); D = b + 0.3
    v = lambda t: t / D
    Treno(c, lambda t: (c.x(-7.4 + 12.6 * v(t)), c.fl - (3.0 + 0.45 * math.sin(v(t) * 2.6)) * u, -7 * math.cos(v(t) * 2.6)), gente=(("noel", 0.1),), z=-20, scale=0.6)
    S.cut(0, c.x(-0.9), c.fl - 2.15 * u, 9.6 * u); S.move(0.05, b - 0.1, c.x(0.1), c.fl - 2.15 * u, 9.0 * u, ease="lin")
    a, b = c.diz(cam=None); S.cut(a - 0.1, c.x(-3.4), c.fl - 1.35 * u, 5.6 * u); S.move(a, b - a + 0.2, c.x(-0.6), c.fl - 1.35 * u, 5.6 * u, ease="io")
    a, b = c.diz(cam=None); S.cut(a - 0.1, c.x(2.7), c.fl - 1.9 * u, 7.2 * u); S.move(a, b - a + 0.6, c.x(2.7), c.fl - 1.5 * u, 4.4 * u, ease="io")
    c._cam = None
    return c.fecha_cena(0.35, abre=False)


def build_espera(k=1.0):
    c = Natal("ep6_01_espera", "sala_natal", "A espera", k); S, u = c.S, c.u; c.neve_na_janela()
    c.mesinha(-0.62, z=0.6)
    T = c.tiao(0.1, 1, 1.4, "happy"); B = c.ator("bia", 1.35, -1, 1.2, cara="annoyed", scale=0.9); D = c.ator("cida", 3.9, -1, 1.1, cara="happy", visible=0.0)
    c.roteiro("espera", [T, B, D], (0.3, 5.6)); c.cam(0.4, 5.4, t=0, zoom=0.93); c._corte = 0; c.espera(0.3)
    a, b = c.diz(cam=None, cara="annoyed", gesto="offer"); T.face(a + 0.5, "worried")
    a, b = c.diz(cam=(0.2, 3.9), cara="happy", gesto="shrug"); T.face(b - 0.8, "grin")
    D.pose(b - 0.6, 0, visible=1.0); D.walk(b - 0.6, c.x(2.45), 1.6)
    a, b = c.diz(cam=(1.1, 5.4), cara="annoyed", gesto="point_up"); T.face(a, "worried")
    a, b = c.diz(cam=(0.2, 3.9), cara="worried", gesto="think")
    a, b = c.diz(cam=(1.2, 5.4), cara="grin", gesto="shrug"); B.face(a + 0.5, "smug"); D.arms(b - 0.9, "relax", 0.3); T.face(b - 0.6, "bored")
    B.turn(b, 1); B.walk(b + 0.1, c.x(4.3), 1.6); D.turn(b + 0.1, 1); D.walk(b + 0.2, c.x(4.6), 1.6)
    a, b = c.diz(cam=(-0.1, 4.6), reage=False)
    luz = c.luz("#7E88D8", z=45, chaves=((0, 0.0), (a + 0.3, 0.0), (a + 1.2, 0.55)))
    T.turn(a + 0.2, -1); T.look(a + 0.4, gx=0.8, gy=0.5, head=6); T.face(a + 0.5, "happy"); T.arms(a + 0.7, "offer", 0.3); T.arms(a + 2.0, "relax", 0.3)
    T.turn(b - 1.6, 1); T.arms(b - 1.5, "cheer", 0.25, rs=140, re=30, ls=-120, le=-60); T.pose(b - 1.5, 0.2, lid=1.0); T.pose(b - 0.7, 0.1, lid=0.0); T.look(b - 0.6, gx=-0.9, gy=0); T.face(b - 0.6, "smug"); T.arms(b - 0.5, "relax", 0.25)
    return c.fecha_cena(0.7)


def build_titulo(k=1.0):
    c = Natal("ep6_02_titulo", "telhado_neve", "Título", k, ceu=True); S, u = c.S, c.u; S.keep_feet = False
    neve(S, 150, 14, 3); lua(c, -1.75, 2.75, 0.42)
    c.S.cut(0, c.x(1.3), c.fl - 2.80 * u, 7.4 * u); S.move(0.05, 4.5, c.x(1.4), c.fl - 2.76 * u, 7.1 * u, ease="lin")
    x, y = c.st.at(2.3, 1.66, 1.0); N = _solto(S, c.ator("noel", 0, -1, 1.0, cara="worried", scale=0.92)); N.pose(-1, 0, x=x, y=y + 0.62 * u, ls=-130, rs=130, le=-20, re=20)
    for i in range(12):
        t = 0.3 + i * 0.36; N.pose(t, 0.3, "sine", ls=-150 if i % 2 else -100, rs=100 if i % 2 else 150, y=y + (0.62 if i % 2 else 0.55) * u, lean=6 if i % 2 else -6)
    N.face(2.4, "grit")

    def draw(cv, t):
        cv.save(); cv.clipRect(skia.Rect.MakeLTRB(0, 0, c.st.W, y), doAntiAlias=True); N.rig.draw(cv, S._actor_pose(N, t), shadow_y=None); cv.restore()
    S.custom(draw, z=0.5)
    _titulo(S, [("O AJUDANTE DO", 104, "#FBF8F3"), ("PAPAI NOEL", 190, "#FFC94A")], "especial de Natal"); S.sfx(0.5, "slap", 0.6); S.sfx(1.1, "boom", 0.7)
    S.t = 4.6; c._cam = None; c.fim(0.0, 0.3); return S


def build_chamine(k=1.0):
    c = Natal("ep6_03_chamine", "sala_natal", "Entalado", k); S, u = c.S, c.u; c.neve_na_janela(); c.mesinha(-0.62 + 1.0, z=0.6)
    T = c.tiao(3.0, -1, 1.4, "bored", visible=1.0); px, py, kk = c.boca()
    luz = c.luz("#7E88D8", z=45, chaves=((0, 0.45), (3.0, 0.45), (6.0, 0.12)))
    P = c.ator("noel", 0, 1, 0.5, cara="worried", scale=kk); P.kname = "pernas"; P.pose(-1, 0, x=px, y=py - 1.6 * u, ls=170, rs=170, le=5, re=5)
    x0, y0 = c.st.at(LARX - 0.565, 1.085, LARD); x1, y1 = c.st.at(LARX + 0.565, 0.0, LARD)
    c.roteiro("chamine", [T], (0.3, 6.0)); c.cam(0.6, 6.0, t=0, zoom=0.93); c._corte = 0
    a, b = c.diz(cam=None, reage=False); S.sfx(b - 1.6, "boom", 0.8); c.tremor(b - 1.6, 0.7, 0.03); T.face(b - 1.5, "shock"); T.jump(b - 1.5, h=0.12)
    q0 = b - 0.5; P.pose(q0, 0.35, "in", y=py - 0.3 * u); S.sfx(q0, "whoosh_down", 0.4); S.sfx(q0 + 0.33, "fof", 0.8); c.fuligem(q0 + 0.33, px, py - 0.3 * u, 0.6)
    f = T.walk(b + 0.3, c.x(0.0), 1.5); T.look(b, gx=0.8, gy=0)
    c.t = q0 + 0.75; a, b = c.diz(cam=(-0.6, 4.9), reage=False)
    a, b = c.diz(cam=None, cara="shock", gesto=None); T.jump(a, h=0.14)
    a, b = c.diz(cam=None); T.walk(a + 0.6, c.x(-0.95), 1.4); puxa = b
    T.face(b - 0.3, "grit"); T.pose(b - 0.1, 0.25, rs=80, re=4, ls=86, le=2, lean=6, hand_l="grip", hand_r="grip")
    a, b = c.diz(cam=(-1.1, 4.3), cara="grit", gesto=None)
    a, b = c.diz(cam=None); T.face(a + 0.5, "annoyed"); T.look(b - 0.5, gx=0, gy=0); T.look(b + 0.3, gx=0.8)
    a, b = c.diz(cam=(-0.8, 4.9), cara="determined", gesto=None)
    for t in [puxa + 0.6 + i * 0.55 for i in range(int((a - puxa) / 0.55))] + [a + (b - a) * z for z in (0.1, 0.32, 0.55)]:
        T.pose(t, 0.16, "out", lean=-14); T.pose(t + 0.2, 0.18, lean=0); S.sfx(t, "stretch", 0.22)
    q = b - 0.1; t = q0 + 0.4; i = 0
    while t < q:                                   # as pernas balançam
        P.pose(t, 0.18, "sine", lt=(24 if i % 2 else -20), rt=(-20 if i % 2 else 24), lk=(30 if i % 2 else 4), rk=(4 if i % 2 else 30)); t += 0.2; i += 1
    P.pose(q, 0, visible=0.0); des = P.rig.draw; S.sfx(q, "pop", 0.8); S.sfx(q + 0.32, "boom", 0.6); c.fuligem(q, px, py - 0.35 * u); c.tremor(q + 0.32, 0.5, 0.03)

    def recorta(cv, p_, **kw):
        cv.save(); cv.clipRect(skia.Rect.MakeLTRB(x0, y0, x1, y1), doAntiAlias=True); des(cv, p_, **dict(kw, shadow_y=None)); cv.restore()
    P.rig.draw = recorta
    F = c.ator("noel", -1.05, 1, 1.2, cara="shock", visible=0.0, scale=0.98); F.pose(q, 0, visible=1.0); ys = c.fl + c.desce("noel", "senta")
    F.pose(-1, 0, y=c.fl - 0.35 * u, lt=78, lk=0, rt=88, rk=0, ls=-120, rs=120); F.pose(q + 0.02, 0.3, "in", y=ys, lt=86, lk=4, rt=90, rk=4)
    F.pose(q + 0.32, 0.08, "out", squash=0.86); F.pose(q + 0.4, 0.3, "back", squash=1.0, ls=-70, le=-15, rs=70, re=25); F.face(q + 0.6, "grin")
    T.pose(q, 0.35, "out", x=c.x(0.95), rs=100, ls=-100, re=20, le=-20, lean=-10); T.pose(q + 0.38, 0.3, "back", lean=0, rs=30, ls=-30, re=20, le=-10); T.face(q, "shock"); T.face(q + 0.65, "joy"); T.pose(q, 0, hand_l="open", hand_r="open")
    c.cam(-0.1, 5.2, t=q - 0.02); c.t = q + 1.3
    return c.fecha_cena(0.0)


def build_biscoitos(k=1.0):
    c = Natal("ep6_04_biscoitos", "sala_natal", "Trezentos biscoitos", k); S, u = c.S, c.u; c.neve_na_janela()
    N = c.ator("noel", -0.75, 1, 1.2, cara="happy", scale=0.98); c.baixa(N, -1, "senta", 0.01); T = c.tiao(1.0, -1, 1.3, "joy")
    c.roteiro("biscoitos", [N, T], (0.2, 5.4)); c.cam(0.1, 5.2, t=0, zoom=0.94); c._corte = 0; c.espera(0.15)
    a, b = c.diz(cam=None, cara="joy", gesto="cheer"); T.jump(a, h=0.16)
    a, b = c.diz(cam=(-0.5, 4.4), cara="grin", gesto="shrug"); c.baixa(N, a + 0.6, "pe", 0.5); S.sfx(a + 0.6, "fof", 0.4)
    N.pose(b - 1.0, 0.25, ls=30, le=95, rs=30, re=95); S.sfx(b - 0.8, "toim", 0.3); N.pose(b - 0.8, 0.12, squash=0.95); N.pose(b - 0.6, 0.2, "back", squash=1.0); N.arms(b + 0.1, "relax", 0.3)
    c.diz(cam=(0.7, 3.9), cara="surprised", gesto="offer")
    # mesinha do lado do Noel: ele come enquanto explica
    come = []; c.mesinha(-1.75, z=0.9, some=come)
    a, b = c.diz(cam=(-0.8, 4.4), cara="smug", gesto=None); N.turn(a + 0.1, -1); N.pose(a + 0.4, 0.3, rs=62, re=10, hand_r="grip"); come.append(a + 0.75)
    c.na_mao(N, lambda cv, t: biscoito(cv, 0, -3, 6), a + 0.75, b + 0.1); N.pose(a + 0.95, 0.3, rs=40, re=70); N.turn(a + 1.1, 1); N.pose(b - 0.1, 0.25, rs=38, re=128); S.sfx(b + 0.15, "rip", 0.2); N.arms(b + 0.35, "relax", 0.3)
    c.diz(cam=None, cara="surprised", gesto="think")
    a, b = c.diz(cam=(-0.5, 4.0), cara="happy", gesto=None); N.look(a, gx=0.2, gy=-0.9, head=-5); N.look(b, gx=0.6, gy=0, head=0)
    a, b = c.diz(cam=(0.9, 3.7), cara="shock", gesto="panic"); T.jump(a, h=0.14)
    a, b = c.diz(cam=(-0.8, 4.4), cara="joy", gesto=None); N.turn(a, -1); N.pose(a + 0.1, 0.25, rs=62, re=10, hand_r="grip"); come.append(a + 0.4); c.na_mao(N, lambda cv, t: biscoito(cv, 0, -3, 6), a + 0.4, b - 0.7)
    N.pose(a + 0.55, 0.25, rs=38, re=128); N.turn(a + 0.8, 1); S.sfx(b - 0.7, "rip", 0.2); N.arms(b - 0.4, "relax", 0.3)
    D = c.ator("cida", -4.2, 1, 1.4, cara="annoyed", rs=150, re=20, hand_r="grip", visible=0.0); K = S.prop("chinelo", c.x(-4), c.fl, z=1.45, scale=1.1, visible=0.0); K.attach(-1, D, "r", dy=-0.05 * u, blend=0)
    a, b = c.diz(cam=(-0.8, 6.4), reage=False); D.pose(a + 0.3, 0, visible=1.0); K.key(a + 0.3, 0, visible=1.0); f = D.walk(b - 2.0, c.x(-2.9), 0.8)
    for i in range(4):
        S.sfx(b - 1.9 + i * 0.4, "step", 0.5)
    N.look(b - 1.3, gx=-0.9, gy=0, head=-4); N.face(b - 1.2, "shock"); T.face(b - 1.0, "shock"); T.look(b - 1.0, gx=0.9, gy=0)
    return c.fecha_cena(0.2)


def build_enfeite(k=1.0):
    c = Natal("ep6_05_enfeite", "sala_natal", "Só um enfeite", k); S, u = c.S, c.u; c.neve_na_janela()
    N = c.ator("noel", 0.95, -1, 1.0, cara="shock"); T = c.tiao(0.0, -1, 1.3, "shock"); D = c.ator("cida", -3.6, 1, 1.4, cara="annoyed", rs=150, re=20, hand_r="grip")
    K = S.prop("chinelo", c.x(-3.4), c.fl, z=1.45, scale=1.1); K.attach(-1, D, "r", dy=-0.05 * u, blend=0)
    c.roteiro("enfeite", [T, D], (-0.4, 5.6)); c.cam(-0.55, 5.4, t=0, zoom=0.96); c._corte = 0; D.walk(0.0, c.x(-1.75), 1.7); c.t = 0.15
    a, b = c.diz(cam=None, cara="annoyed", gesto=None, reage=False)
    N.pose(a + 0.35, 0.12, "out", ls=-95, le=-80, rs=95, re=80, hand_l="open", hand_r="open"); N.face(a + 0.35, "grin"); N.auto_blink = False; N.look(a + 0.4, gx=0, gy=0); S.sfx(a + 0.4, "toim", 0.4)
    T.pose(a + 0.5, 0.2, "back", ls=-30, le=-10, rs=30, re=10)
    a, b = c.diz(cam=None, cara="grin", gesto=None, reage=False); T.pose(a + 0.1, 0.25, "back", ls=-95, le=-6); D.look(a + 0.4, gx=0.7, gy=0.0, head=6); D.pose(b - 0.2, 0.3, rs=30, re=20); T.arms(b, "relax", 0.3)
    a, b = c.diz(cam=(-1.3, 4.0), cara="surprised", gesto=None, reage=False); D.look(a, gx=0.7, gy=-0.6, head=-8)
    a, b = c.diz(cam=(0.2, 4.2), cara="grin", gesto="shrug", reage=False)
    # chega bem perto do "enfeite"
    D.look(b, gx=0.7, gy=-0.2, head=0); D.walk(b + 0.05, c.x(-0.85), 1.3)
    a, b = c.diz(cam=(0.2, 4.8), cara="annoyed", gesto=None, reage=False)

    def suor(cv, t):
        if t < a - 0.6:
            return
        x, y = N.rig.head_world(S._actor_pose(N, t))
        for i, sx in enumerate((-0.24, 0.27, -0.3)):
            d = ((t - a) * 0.8 + i * 0.37) % 1; r = 0.032 * u
            q = skia.Path(); X = x + sx * u; Y = y + (-0.15 + 0.5 * d) * u; q.moveTo(X, Y - 2 * r); q.cubicTo(X + r * 1.5, Y, X + r, Y + r * 1.2, X, Y + r * 1.2); q.cubicTo(X - r, Y + r * 1.2, X - r * 1.5, Y, X, Y - 2 * r)
            cv.drawPath(q, P_line(0.022 * u)); cv.drawPath(q, P_fill("#8FD8F5"))
    S.custom(suor, z=1.05)
    a, b = c.diz(cam=(0.3, 4.2), cara="grin", gesto="offer", reage=False)
    a, b = c.diz(cam=(0.0, 4.8), cara="bored", gesto=None, reage=False); D.arms(a + 0.6, "think", 0.3); N.face(a + 1.0, "sad")
    c.el["noel"] = N; a, b = c.diz(cam=None, cara="shock", gesto=None, reage=False); N.look(a, gx=0.6, gy=0); N.look(b, gx=0, gy=0); N.face(b + 0.05, "grin"); D.arms(b, "relax", 0.2)
    a, b = c.diz(cam=None, cara="shock", gesto=None, reage=False); D.look(a, gx=0.7, gy=0); T.face(a + 0.2, "shock"); D.pose(a, 0.2, rs=150, re=20)
    a, b = c.diz(cam=(0.0, 4.8), cara="worried", gesto=None, reage=False); T.pose(a + 0.7, 0.2, rs=-40, re=60, ls=40, le=100); T.face(a + 0.8, "grin"); D.pose(b, 0.3, rs=20, re=20)
    a, b = c.diz(cam=(-0.5, 5.4), cara="bored", gesto=None, reage=False); D.turn(b - 0.6, -1); f = D.walk(b - 0.4, c.x(-4.4), 1.7); T.arms(a, "relax", 0.3)
    N.face(f - 0.3, "worried"); N.arms(f - 0.3, "relax", 0.3); N.auto_blink = True; T.face(f - 0.3, "happy"); N.pose(f - 0.3, 0.3, squash=0.95); N.pose(f, 0.3, squash=1); c.t = f
    return c.fecha_cena(0.1)


def build_pe(k=1.0):
    c = Natal("ep6_06_pe", "sala_natal", "O pé do Papai Noel", k); S, u = c.S, c.u; c.neve_na_janela()
    N = c.sentado("noel", -1.0, 1, 1.0, cara="sad", ls=30, le=30, rs=50, re=30); T = c.tiao(0.35, -1, 1.2, "happy"); N.look(0, gx=0.3, gy=0.5, head=6)
    c.no_chao(lambda cv, t: saco(cv, 0, 0, 0.0), -2.3, z=0.8)
    c.roteiro("pe", [N, T], (0.35, 6.4)); c.cam(0.55, 6.4, t=0, zoom=0.98); c._corte = 0; inscreva(S, 0.35, gorro=True)
    a, b = c.diz(cam=None, cara="sad", gesto=None)
    a, b = c.diz(cam=None, cara="happy", gesto="shrug"); T.look(b - 0.9, gx=0.7, gy=0.8, head=8); T.face(b - 0.9, "worried")
    a, b = c.diz(cam=None, cara="smug", gesto=None); N.look(a, gx=0.4, gy=0.8, head=6); m = a + (b - a) * 0.55; N.face(m, "grit"); N.pose(m, 0.12, "out", lift=0.05 * u); N.pose(m + 0.2, 0.2, lift=0); T.face(m, "shock"); N.face(b - 0.6, "worried"); c.t = max(b + 0.4, 10.4)
    # curativo
    T.walk(b, c.x(-0.05), 1.0); T.pose(c.t - 0.8, 0.3, lean=16, rs=50, re=10); c.curativo(N, c.t - 0.45); S.sfx(c.t - 0.45, "plim", 0.35); T.pose(c.t - 0.1, 0.3, lean=0, rs=10, re=20); T.walk(c.t, c.x(0.35), 1.2, face=False)
    a, b = c.diz(cam=(-0.2, 4.4), cara="happy", gesto="offer"); N.look(a, gx=0.6, gy=0, head=0); N.face(a + 0.3, "happy")
    a, b = c.diz(cam=(-0.7, 3.9), cara="worried", gesto="point_up")
    a, b = c.diz(cam=(0.35, 3.7), cara="joy", gesto="fists"); T.jump(a, h=0.18); T.jump(b - 0.8, h=0.14)
    c.diz(cam=(-0.8, 3.9), cara="annoyed", gesto="point_up"); a, b = c.diz(cam=(-0.3, 4.6), cara="smug", gesto=None)
    a, b = c.diz(cam=(0.35, 3.4), cara="smug", gesto=None); T.look(a, gx=0.2, gy=-0.6)
    a, b = c.diz(cam=None, reage=False); T.pose(a, 0.3, ls=-46, le=-40, hand_l="point"); T.face(b - 1.2, "grin"); T.look(b - 1.2, gx=0, gy=0)

    def dedos(cv, t):                             # os dedos cruzados, atrás das costas
        if t < b - 1.5:
            return
        x, y = T.rig.hand_world(S._actor_pose(T, t), "l"); e = min(1, (t - b + 1.5) / 0.25); R = 0.24 * u * e; X, Y = x + 0.42 * u, y - 0.12 * u
        cv.drawCircle(X, Y, R, P_line(0.05 * u)); cv.drawCircle(X, Y, R, P_line(0.03 * u, "#FFFFFF")); cv.drawCircle(X, Y, R, P_fill("#FFC94A"))
        for dx in (1, -1):
            for w_, cor in ((0.085, "#321A38"), (0.055, "#F6C9A4")):
                cv.drawLine(X - 0.05 * dx * u * e, Y + 0.02 * u, X + 0.06 * dx * u * e, Y - 0.15 * u * e, P_line(w_ * u * e, cor))
        for w_, cor in ((0.02, "#321A38"), (0.0, "#F6C9A4")):
            cv.drawRoundRect(skia.Rect.MakeLTRB(X - (0.09 + w_) * u * e, Y - w_ * u, X + (0.09 + w_) * u * e, Y + (0.13 + w_) * u * e), 0.05 * u, 0.05 * u, P_fill(cor))
    S.custom(dedos, z=1.5); S.sfx(b - 1.5, "pop", 0.4)
    return c.fecha_cena(0.7)


def build_escondido(k=1.0):
    c = Natal("ep6_07_escondido", "vila_neve", "Escondido no saco", k, ceu=True); S, u = c.S, c.u; neve(S, 140, 14, 9); lua(c, 2.6, 4.1, 0.42)
    x0 = -3.2; N = c.ator("noel", x0, 1, 1.0, cara="happy", ls=-62, le=-8, hand_l="grip"); c.curativo(N)
    T = _solto(S, c.tiao(x0 - 1.15, 1, 1.0, "smug")); xs = lambda t: S._actor_pose(N, t)["x"] - 1.2 * u; fundo, alto = c.fl + 0.62 * u, c.fl - 0.12 * u; T.pose(-1, 0, y=fundo); des = T.rig.draw

    def segue(cv, p, **kw):
        p["x"] = segue.x; p["walk"] = 0.0; des(cv, p, **kw)
    T.rig.draw = segue
    mexe = [0.0, 0.0]

    def onde(t):
        segue.x = xs(t); m = 1.0 if mexe[0] < t < mexe[1] else 0.35; return xs(t), c.fl + 0.02 * u, 3.0 * m * math.sin(t * 11), 1.0 + 0.02 * m * math.sin(t * 18)
    saco_com_gente(S, u, onde, [T], z=1.1)
    c.roteiro("escondido", [N, T], (-1.6, 6.0)); c._corte = 99
    S.cut(0, c.x(-3.1), c.fl - 1.35 * u, 5.4 * u); c._cam = None
    a, b = c.diz(cam=None, reage=False); f = N.walk(0.0, c.x(-0.9), 2.3 / b); c.manca(N, 0.1, f); S.move(0.05, b, c.x(-1.3), c.fl - 1.35 * u, 5.2 * u, ease="lin")
    T.pose(b - 2.0, 0.28, "back", y=alto); S.sfx(b - 2.0, "pop", 0.5); T.look(b - 1.6, gx=0.9, gy=0); T.look(b - 1.0, gx=0.2, gy=0); T.face(b - 1.0, "grin"); T.pose(b - 0.25, 0.16, "in", y=fundo); S.sfx(b - 0.25, "fof", 0.4)
    a, b = c.diz(cam=None, cara="worried", gesto=None); N.look(a, gx=-0.8, gy=0.2, head=-4); mexe[:] = [a + 0.8, b]; N.pose(a + 1.0, 0.2, lean=10); N.pose(a + 1.5, 0.2, lean=0)
    # estica o pescoço para trás: "Miau!"
    a, b = c.diz(cam=None, cara="shock", gesto=None, reage=False); T.pose(a - 0.05, 0.2, "back", y=alto + 0.02 * u); T.face(a - 0.05, "worried"); T.pose(b + 0.02, 0.15, "in", y=fundo); N.face(a + 0.1, "surprised"); N.look(a, gx=0.4, gy=-0.4, head=4)
    a, b = c.diz(cam=None, cara="happy", gesto=None); N.look(b - 0.4, gx=0.6, gy=0, head=0)
    f = N.walk(b + 0.1, c.x(1.0), 0.9); c.manca(N, b + 0.2, f); S.move(b, f - b, c.x(0.5), c.fl - 1.35 * u, 5.4 * u, ease="io"); c.t = b + 1.4
    a, b = c.diz(cam=None, reage=False)
    # corte: o trenó parado, com o saco dentro
    S.cut(a + 0.2, c.x(0.6), c.fl - 1.7 * u, 6.6 * u); N.pose(a + 0.2, 0, visible=0.0)
    R = Treno(c, lambda t: (c.x(-0.7), c.fl + 0.06 * u, 0), gente=(("noel", 0.42),), z=1.3, scale=0.95, correndo=0.0); R.g["noel"].face(-1, "happy"); G = R.esconde(); G.face(-1, "smug")
    G.espia(a + 1.0); G.look(a + 1.3, gx=0.9, gy=0); G.look(a + 1.9, gx=0.2, gy=0); G.face(b - 0.8, "grin"); G.espia(b + 0.1, False, 0.16)
    ini = a + 0.2; it = [q for q in S.items if getattr(q, "fn", None) == R.draw][0]; it.fn = lambda cv, t: R.draw(cv, t) if t >= ini else None
    sc = [q for q in S.items if getattr(q, "z", 0) == 1.1 and hasattr(q, "fn")][-1]; g0 = sc.fn; sc.fn = lambda cv, t: g0(cv, t) if t < ini else None
    cur = [q for q in S.items if getattr(q, "z", 0) == 1.01 and hasattr(q, "fn")][-1]; g1 = cur.fn; cur.fn = lambda cv, t: g1(cv, t) if t < ini else None
    return c.fecha_cena(0.5, abre=False)


def build_subida(k=1.0):
    c = Ceu("ep6_08_subida", "Rumo à fábrica", k, gente=(("noel", 0.42),)); S, N = c.S, c.N; G = c.R.esconde(); G.face(-1, "smug")
    c.roteiro("subida", [N], (0.2, 6.9)); c.el["tiao"] = G; c._corte = 1e9; S.sfx(0, "whoosh_up", 0.6); c.solavancos.append((0.0, 1.6, -0.5, -12)); c.espera(0.5)
    a, b = c.diz(cam=None, cara="grin", gesto=None); N.pose(a, 0.2, rs=110, re=20); N.pose(b, 0.3, rs=62, re=30)
    a, b = c.diz(cam=None, cara="worried", gesto=None, reage=False); c.plano(0, ate=a - 0.1); c.plano(a - 0.1, 0.05, 6.0, 1.7, ate=b); N.look(a + 1.0, gx=-0.6, gy=0.3, head=-4)
    G.espia(b - 0.3); a, b = c.diz(cam=None, cara="grin", gesto=None, reage=False); G.espia(b + 0.05, False, 0.15)
    a, b = c.diz(cam=None, cara="smug", gesto=None, reage=False); m = a + (b - a) * 0.45; N.face(m, "surprised"); N.look(m, gx=-0.9, gy=0, head=-6)
    a, b = c.diz(cam=None, cara="worried", gesto=None, reage=False); G.espia(a - 0.08, True, 0.15); G.espia(b + 0.03, False, 0.15)
    a, b = c.diz(cam=None, cara="bored", gesto=None, reage=False); c.plano(a - 0.1, 0.2, 6.9, 1.95, ate=b + 0.6); N.look(a, gx=0.5, gy=0, head=0); N.face(b - 0.8, "happy"); G.espia(b - 0.9); G.face(b - 0.9, "grin")
    c._cam = None
    return c.fecha_cena(0.6, abre=False)
