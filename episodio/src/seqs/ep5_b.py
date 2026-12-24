"""EP05 · dos 8 anos ao final: força, inscritos, escola, o caderninho, o segredo e a prova."""
import math
import skia
from scene import FONT, W, H
from rig import C, P_fill, P_line, filled
import props as PR
from seqs.ep2_a import _texto
from seqs.ep2_base import ALT
from seqs.ep5_base import Treino, boneco
from seqs.ep5_a import livros
from seqs.inscreva import inscreva
from seqs import ep5_previa as PV


def segura_barra(c, T, B, x, t0, t1, alt=0.6):
    """tremidinha do esforço enquanto ele segura a barra"""
    t = t0
    while t < t1:
        d = 4 if int(t / 0.09) % 2 else -4
        B.move(t, 0.08, c.x(x) + d * 0.5, c.fl - alt * c.u + d, ease="lin"); t += 0.09


def build_forca(k=1.0):
    c = Treino("ep5_10_forca", "academia_avo", 2, "8 anos", k)
    S, u = c.S, c.u
    T = c.tiao(8, 0.55, -1, 1.2, "grit", rs=20, re=8, ls=-20, le=-8, hand_l="grip", hand_r="grip")
    V = c.ator("vo", -1.15, 1, 1.0, cara="smug", rs=16, re=16)
    B = S.prop("barra", c.x(0.55), c.fl - 0.33 * u, z=1.4, feira=1)
    c.roteiro("forca", [T, V], (-0.2, 4.8)); c.cam(-0.2, 4.8, t=0, zoom=0.92); c._corte = 0; c.idade("8 ANOS", 0.3)
    a, b = c.diz(cam=None, reage=False)
    for t in (a + 0.5, a + 1.5):                 # duas tentativas
        T.pose(t, 0.25, squash=0.92); B.move(t + 0.25, 0.25, c.x(0.55), c.fl - 0.4 * u); B.move(t + 0.55, 0.12, c.x(0.55), c.fl - 0.33 * u, ease="in"); T.pose(t + 0.6, 0.2, squash=1.0); S.sfx(t + 0.2, "stretch", 0.35); S.sfx(t + 0.66, "clank", 0.35)
    g = max(b - 0.4, a + 2.5); T.pose(g, 0.5, "io", rs=42, re=50, ls=-42, le=-50, squash=1.0); B.move(g + 0.05, 0.5, c.x(0.55), c.fl - 0.6 * u); S.sfx(g, "stretch", 0.45); S.sfx(g + 0.5, "clank", 0.4); c.t = g + 0.5
    ini = c.t
    a, b = c.diz(cam=(0.1, 4.6), cara="worried", gesto=None); c.diz(cam=(-0.35, 4.7), cara="grin", gesto="shrug")
    c.diz(cam=(0.4, 4.2), cara="bored", gesto=None); a, b = c.diz(cam=(-0.35, 4.7), cara="smug", gesto="point_up")
    a, b = c.diz(cam=(0.55, 3.8), cara="annoyed", gesto=None); T.look(a, gx=0.1, gy=0.9)
    a, b = c.diz(cam=(-0.2, 4.8), cara="grin", gesto="offer"); V.arms(b - 0.6, "cheer", 0.25)
    g = b - 0.3; segura_barra(c, T, B, 0.55, ini, g - 0.05)
    T.pose(g, 0.5, "back", rs=158, re=14, ls=-158, le=-14); B.move(g, 0.5, c.x(0.55), c.fl - 1.48 * u, ease="back"); T.face(g, "grit"); S.sfx(g, "whoosh_up", 0.5); S.sfx(g + 0.45, "plim", 0.5); T.face(g + 0.5, "grin"); c.t = g + 0.6
    a, b = c.diz(cam=(0.0, 5.2), reage=False); c.nota(a + 0.2, b + 0.9, "Ano 8", "Força"); V.arms(a, "relax", 0.3); V.face(a + 0.3, "joy")
    return c.fecha_cena(1.0)


def build_inscritos(k=1.0):
    def mais(c, T, V):
        S = c.S
        c.roteiro("inscritos", [T, V], (0.28, 5.4), pula=4); c._corte = c.t; c.espera(0.15)
        T.pose(c.t, 0.05, x=c.x(1.12))
        a, b = c.diz(cam=None, cara="annoyed", gesto=None, reage=False); V.face(a + 0.3, "smug"); V.arms(a, "relax", 0.3)
        a, b = c.diz(cam=(0.1, 5.2), cara="shock", gesto="shrug", reage=False); V.face(b - 0.7, "grin")
        a, b = c.diz(cam=(0.28, 5.4), reage=False); V.arms(a, "relax", 0.3); V.look(a, gx=0, gy=0, turn=-0.3); T.look(a + 0.5, gx=0, gy=0); T.face(a + 0.5, "worried")
        V.pose(b - 0.7, 0.15, lid=1.0); V.pose(b - 0.4, 0.15, lid=0.0); T.face(b - 1.2, "grin")
        return c.fecha_cena(0.6)
    return PV.inscritos(k, mais)


def build_descanso(k=1.0):
    c = Treino("ep5_12_descanso", "pista_avo", 7, "Regra número um", k)
    S, u = c.S, c.u; S.fade_in = 0.4
    c.luz("#FFB98A", z=-20, chaves=((0, 0.75),)); c.luz("#FFE0C4", z=40, chaves=((0, 0.35),))
    T = c.tiao(8, 0.15, -1, 1.4, "sad"); V = c.ator("vo", -2.6, 1, 1.1, cara="worried"); c.senta(T, -1, 0.01); T.look(0, gx=0.3, gy=0.9, head=10)
    c.roteiro("descanso", [T, V], (-0.3, 5.0), "serio"); c.cam(-0.3, 5.0, t=0, zoom=0.92); c._corte = 0
    a, b = c.diz(cam=None, reage=False); f = V.walk(a + 0.8, c.x(-0.85), 0.8)
    a, b = c.diz(cam=(-0.2, 4.5), cara="sad", gesto=None, reage=False); T.look(a, gx=0.4, gy=0.8, head=8); T.pose(b - 1.2, 0.8, lagrima=0.8); c.t = max(c.t, f)
    g = c.t; c.senta(V, g, 0.6); V.face(g, "happy"); c.t += 0.35
    a, b = c.diz(cam=(-0.35, 4.0), cara="happy", gesto="offer"); T.look(a + 0.6, gx=0.7, gy=0, head=0)
    c.diz(cam=(0.1, 3.4), cara="sad", gesto=None); c.diz(cam=(-0.6, 3.4), cara="happy", gesto="offer"); a, b = c.diz(cam=(0.1, 3.4), cara="worried", gesto="shrug"); T.pose(b - 0.6, 0.6, lagrima=0.25); T.face(b - 0.2, "surprised")
    a, b = c.diz(cam=(-0.35, 4.0), cara="happy", gesto="offer"); T.pose(b - 1.8, 0.8, lagrima=0.0); T.face(b - 1.5, "happy")
    c.diz(cam=(0.0, 3.6), cara="surprised", gesto=None); a, b = c.diz(cam=(-0.5, 3.6), cara="grin", gesto="point"); T.face(b - 0.5, "joy"); V.face(b, "joy")
    a, b = c.diz(cam=(-0.3, 5.0), reage=False); V.pose(a + 0.3, 0.4, rs=78, re=10, hand_r="open"); V.pose(a + 1.0, 0.8, "sine", lean=5); T.pose(a + 1.0, 0.8, "sine", lean=5)
    c.nota(b - 1.9, b + 1.4, "A mais importante", "Levantar")
    c.espera(0.1); T.pose(b - 0.6, 0.45, "io", y=c.fl, lt=0, lk=0, rt=0, rk=0); T.arms(b - 0.1, "fists", 0.25); T.face(b - 0.3, "determined")
    return c.fecha_cena(1.6, 0.4)


def build_amigos(k=1.0):
    c = Treino("ep5_13_amigos", "parquinho", 3, "9 anos", k)
    S, u = c.S, c.u
    T = c.tiao(9, 0.15, 1, 1.2, "happy"); D = c.ator("davi", -2.0, 1, 1.4, cara="happy", scale=0.97); L = c.ator("lara", 1.3, -1, 1.0, cara="happy", scale=0.97)
    c.roteiro("amigos", [T, D, L], (-0.2, 5.6)); c.cam(-0.2, 5.6, t=0, zoom=0.94); c._corte = 0; c.idade("9 ANOS", 0.3)
    B = S.prop("ball", c.x(-1.75), c.fl - 0.1 * u, z=1.7, scale=0.95)
    a, b = c.diz(cam=None, reage=False); T.arms(a + 0.6, "offer", 0.3); T.look(a, gx=0.7, gy=0); L.look(a, gx=0.7, gy=0); T.arms(b - 0.5, "relax", 0.3)
    for i in range(4):
        B.move(a + 0.4 + i * 0.7, 0.35, c.x(-1.75), c.fl - 0.55 * u, ease="out"); B.move(a + 0.75 + i * 0.7, 0.33, c.x(-1.75), c.fl - 0.1 * u, ease="in"); S.sfx(a + 0.4 + i * 0.7, "tok", 0.3)
    c.t = max(c.t, a + 3.3)
    t = c.t; D.pose(t - 0.2, 0.15, rt=-40, rk=30, lean=-6); D.pose(t, 0.1, "out", rt=62, rk=0, lean=8); D.pose(t + 0.35, 0.3, rt=0, rk=0, lean=0); S.sfx(t + 0.05, "slap", 0.6); S.sfx(t + 0.1, "whoosh_up", 0.5)
    T.pose(t + 0.45, 0.14, "out", ls=-88, le=-12)
    p = PV.mao(T, t + 0.75, "l"); B.move(t + 0.05, 0.62, p[0], p[1], rot=600, ease="lin", arc=0.5 * u); f = t + 0.67; B.attach(f, T, "l", blend=0); S.sfx(f, "slap", 0.7); S.sfx(f + 0.05, "plim", 0.4)
    c.t = t + 0.02; a, b = c.diz(cam=None, cara="shock", gesto="ears", reage=False); L.face(a + 0.3, "shock"); D.face(max(f, b), "shock"); L.arms(f, "mouth", 0.2); c.t = max(b, f) + 0.35
    a, b = c.diz(cam=(-0.1, 4.6), cara="happy", gesto=None, reage=False); T.look(a + 0.5, gx=-0.7, gy=0.2); B.attach(b, T, "r", blend=0.2); T.pose(b, 0.25, ls=0, le=10, rs=55, re=40)
    c.diz(cam=(0.7, 4.0), cara="shock", gesto="point"); a, b = c.diz(cam=(0.1, 4.0), cara="bored", gesto=None); T.arms(a, "offer", 0.2)
    f = D.walk(c.t - 0.3, c.x(-1.05), 1.8); a, b = c.diz(cam=(-0.4, 4.4), cara="shock", gesto="panic")
    c.diz(cam=(0.7, 4.0), cara="surprised", gesto="offer"); a, b = c.diz(cam=(0.1, 4.6), cara="happy", gesto=None)
    a, b = c.diz(cam=(-0.5, 4.4), cara="shock", gesto=None); T.turn(a, -1); c.diz(cam=None, cara="surprised", gesto=None)
    a, b = c.diz(cam=(0.7, 4.0), cara="happy", gesto="shrug"); T.turn(a, 1); a, b = c.diz(cam=(0.1, 4.2), cara="worried", gesto=None); D.face(b - 0.5, "worried"); L.face(b - 0.5, "worried")
    a, b = c.diz(cam=(0.0, 5.6), reage=False); T.face(a + 0.3, "surprised"); T.look(a + 0.6, gx=0.2, gy=-0.7, head=-6)
    S.move(b - 1.6, 1.8, c.x(0.15), c.fl - 0.8 * u, 3.9 * u); S.sfx(b - 0.7, "ding", 0.4); T.arms(b - 1.4, "think", 0.4); B.key(b - 1.4, 0, visible=0.0)
    return c.fecha_cena(0.8)


def build_recreio(k=1.0):
    """o armário velho começa a se soltar"""
    c = Treino("ep5_14_recreio", "corredor_escola", 7, "10 anos", k)
    S, u = c.S, c.u; S.fade_in = 0.3
    A = S.prop("armario", c.x(-1.25), c.fl + 0.01 * u, z=0.6, col="#E2574C")
    D = c.ator("davi", 0.28, -1, 1.1, cara="happy"); L = c.ator("lara", 1.15, -1, 1.0, cara="happy")
    c.roteiro("escola", [D, L], (0.1, 5.4)); c.cam(0.1, 5.4, t=0, zoom=0.92); c._corte = 99; c.idade("10 ANOS", 0.4)
    c.diz(cam=None, reage=False); D.arms(0.6, "offer", 0.3); L.arms(1.4, "shrug", 0.3); D.arms(2.2, "relax", 0.3); L.arms(2.4, "relax", 0.3); D.pose(0.3, 0.2, facing=1.0); D.pose(c.t, 0.2, facing=-1.0)
    a, b = c.diz(cam=None, reage=False)
    S.move(a + 1.0, b - a - 0.6, c.x(-0.9), c.fl - 0.95 * u, 3.7 * u)
    for i, (d, r) in enumerate(((1.6, 3), (2.1, 0), (2.7, 5), (3.2, 2))):
        A.move(a + d, 0.3, c.x(-1.25), c.fl + 0.01 * u, rot=r); S.sfx(a + d, "creak", 0.35 + 0.08 * i)
    S.sfx(b - 0.8, "tink", 0.6); S.hush(b, 0.5)
    c.S.items_falas = list(c._falas); c._falas = iter(())
    return c.fecha_cena(0.35)


def build_escola(k=1.0):
    def mais(c, T, D, L, V):
        S, u = c.S, c.u
        c.roteiro("escola", [T, D, L, V], (0.3, 5.4), pula=5); c._corte = c.t; c.espera(0.1)
        T.arms(c.t, "relax", 0.3)
        c.diz(cam=(0.4, 4.6), cara="shock", gesto="point"); a, b = c.diz(cam=(0.0, 4.4), cara="shock", gesto="cheer")
        a, b = c.diz(cam=(-0.2, 4.2), cara="surprised", gesto="shrug"); T.look(b - 1.4, gx=0.1, gy=0.9, head=8)
        a, b = c.diz(cam=(0.0, 4.4), cara="happy", gesto="offer"); T.look(a, gx=0.7, gy=0.2, head=0); T.face(b - 0.5, "happy")
        c.t = b + 0.1; V.key(b, 0, visible=1.0); V.pose(b, 0, x=c.x(2.35)); V.pose(b, 0.01, ls=35, le=90, rs=16, re=16)
        K = S.prop("caderno", 0, 0, z=0.9, visible=0.0, scale=1.25); K.attach(-1, V, "l", dy=-0.03 * u, blend=0); K.key(b, 0, visible=1.0)
        L.pose(b, 0, x=c.x(0.95)); c.cam(0.85, 5.1, zoom=0.95, t=b + 0.02)
        a, b = c.diz(cam=None, gesto=None, cara="smug", reage=False); V.face(b - 0.7, "grin"); V.pose(b - 0.7, 0.25, "back", rs=35, re=115, hand_r="fist"); S.sfx(b - 0.1, "sting_up", 0.4); c.t = b + 0.35; c._corte = 0
        a, b = c.diz(cam=(0.9, 5.2), cara="surprised", gesto="point", reage=False); L.turn(a - 0.05, 1); D.turn(a + 0.3, 1); T.look(a + 0.5, gx=0.8, gy=0); V.face(b - 0.5, "shock"); V.pose(b - 0.5, 0.2, ls=-20, le=-60)
        K.key(b - 0.3, 0, visible=0.0)
        a, b = c.diz(cam=(0.7, 5.2), cara="shock", gesto=None, reage=False); L.arms(a, "relax", 0.3)
        c.diz(cam=(1.7, 4.0), cara="grin", gesto="shrug"); c.diz(cam=(0.4, 5.0), cara="annoyed", gesto="offer")
        a, b = c.diz(cam=(1.3, 4.8), cara="grin", gesto="point_up", reage=False); V.turn(b - 0.55, 1); V.pose(b - 0.4, 0.1, lean=10); f = V.walk(b - 0.35, c.x(4.6), 3.6, face=False); S.sfx(b - 0.35, "whoosh_up", 0.5); S.sfx(b - 0.3, "patter", 0.5); c.t = b + 0.5
        for q in (T, D, L):
            q.face(b, "surprised")
        a, b = c.diz(cam=(0.0, 5.2), reage=False); T.face(a + 0.4, "worried"); T.turn(a, 1); T.look(a + 1.2, gx=0.1, gy=0.8, head=8); T.arms(a + 1.0, "offer", 0.4, re=50)
        for d, n in ((0.3, "slap"), (1.4, "whoosh_up"), (2.4, "clank")):
            S.sfx(a + d, n, 0.4)
        return c.fecha_cena(0.8)
    return PV.escola(k, mais)


def build_sala(k=1.0):
    c = Treino("ep5_16_sala", "escola", 2, "O assunto da escola", k)
    S, u = c.S, c.u
    T = c.tiao(10, 0.1, 1, 1.0, "worried"); D = c.ator("davi", -1.35, 1, 1.4, cara="grin"); L = c.ator("lara", 1.6, -1, 1.5, cara="happy")
    c.roteiro("sala", [T, D, L], (0.1, 5.6)); c.cam(0.1, 5.6, t=0, zoom=0.94); c._corte = 0
    y0 = [(-1.0, 0.0)]                      # altura da mesa ao longo do tempo
    from anim import Track
    alt = Track(0.0); mx = Track(0.0)

    def mesa(cv, t):
        X, Y = c.x(0.78 + mx.at(t)), c.fl + 0.05 * u - alt.at(t) * u
        cv.save(); cv.translate(X, Y); cv.rotate(-3 * min(1, alt.at(t) * 3))
        for sx in (-0.42, 0.42):
            r = skia.Rect.MakeLTRB((sx - 0.03) * u, -0.6 * u, (sx + 0.03) * u, 0); cv.drawRect(r, P_line(0.045 * u)); cv.drawRect(r, P_fill("#5B5367"))
        r = skia.Rect.MakeLTRB(-0.55 * u, -0.7 * u, 0.55 * u, -0.59 * u); cv.drawRoundRect(r, 8, 8, P_line(0.05 * u)); cv.drawRoundRect(r, 8, 8, P_fill("#D9A066"))
        r = skia.Rect.MakeLTRB(-0.42 * u, -0.59 * u, 0.42 * u, -0.42 * u); cv.drawRect(r, P_line(0.045 * u)); cv.drawRect(r, P_fill("#B9834C"))
        cv.restore()
    S.custom(mesa, z=1.2)
    c.diz(cam=None); a, b = c.diz(cam=(-0.6, 4.4), gesto="cheer"); D.jump(a, h=0.15); T.look(a, gx=-0.7, gy=0.2)
    c.diz(cam=(0.9, 4.2), cara="surprised", gesto="offer"); c.diz(cam=(0.1, 4.6), cara="happy", gesto="shrug"); a, b = c.diz(cam=None, cara="determined", gesto="point")
    a, b = c.diz(cam=(0.4, 5.2), cara="happy", gesto=None, reage=False); T.look(a, gx=0.7, gy=0.4); T.pose(a + 0.5, 0.25, rs=62, re=20, hand_r="grip")
    g = a + 0.95; T.pose(g, 0.45, rs=88, re=6); alt.add(g, 0.0, "lin"); alt.add(g + 0.45, 0.34, "back"); S.sfx(g, "whoosh_up", 0.5); D.face(g + 0.3, "shock"); L.face(g + 0.3, "shock"); T.face(g + 0.4, "grin"); c.t = max(b, g + 0.6)
    a, b = c.diz(cam=(0.6, 5.0), cara="shock", gesto="panic", reage=False)
    a, b = c.diz(cam=(0.3, 5.0), cara="happy", gesto=None, reage=False); g = b - 0.6; T.pose(g, 0.4, rs=62, re=20); alt.add(g, 0.34, "lin"); alt.add(g + 0.4, 0.0, "in"); S.sfx(g + 0.4, "thud", 0.5); T.arms(g + 0.6, "relax", 0.3)
    a, b = c.diz(cam=(0.9, 4.4), cara="worried", gesto="shrug", reage=False); T.face(b - 0.6, "surprised"); T.look(b - 0.6, gx=0, gy=0)
    a, b = c.diz(cam=(0.1, 4.8), reage=False); T.arms(a + 0.5, "think", 0.4); T.look(a + 0.6, gx=0.2, gy=-0.8, head=-6); T.face(a + 0.5, "worried")
    return c.fecha_cena(0.8, 0.3)


def ideia(cv, tipo, u):
    """desenho dentro do balão de pensamento"""
    cv.save()
    if tipo == "bolinha":
        cv.scale(2.4, 2.4); PR.bolinha(cv, u, {})
    elif tipo == "livro":
        for i in range(4):
            cv.save(); cv.translate((i % 2) * 14, 60 - i * 46); r = skia.Rect.MakeLTRB(-105, -19, 105, 19); cv.drawRoundRect(r, 6, 6, P_line(12)); cv.drawRoundRect(r, 6, 6, P_fill(("#E2574C", "#3E7FD0", "#FFC94A", "#3FB8AC")[i])); cv.restore()
    elif tipo == "chinelo":
        cv.scale(1.9, 1.9); cv.translate(0, u * 0.16); PR.chinelo(cv, u, {})
    else:
        cv.scale(0.42, 0.42); PR.barra(cv, u, {"feira": 1, "kg": 100.0, "font": FONT})
    cv.restore()


def build_suspeita(k=1.0):
    c = Treino("ep5_17_suspeita", "quarto_tiao", 7, "Tem alguma coisa errada", k)
    S, u = c.S, c.u; S.fade_in = 0.4
    c.luz("#6F78C8", z=-20, chaves=((0, 0.8),)); c.luz("#C3C6F2", z=40, chaves=((0, 0.3),))
    T = c.tiao(10, -0.35, 1, 1.2, "worried", outfit="pajama"); B = c.bia(10, 2.75, -1, 1.0, "bored", visible=0.0)
    c.roteiro("suspeita", [T, B], (0.0, 5.2), "serio"); c.cam(0.0, 5.0, t=0, zoom=0.94); c._corte = 0
    a, b = c.diz(cam=None, reage=False); T.arms(a + 0.4, "think", 0.4)
    a, b = c.diz(cam=(0.0, 4.6), gesto=None, reage=False); T.look(a, gx=0.6, gy=-0.7, head=-6); d = (b - a) / 4
    for i, n in enumerate(("bolinha", "livro", "chinelo", "barra")):
        c.balao(a + i * d, a + (i + 1) * d, lambda cv, t, n=n: ideia(cv, n, u), x=1480, y=330, r=225, cor="#FFF1CF"); S.sfx(a + i * d, "pop", 0.4)
    T.arms(b, "relax", 0.3); B.key(b - 0.5, 0, visible=1.0); f = B.walk(b - 0.5, c.x(1.1), 2.0); c.t = max(b, f - 0.4)
    c.diz(cam=(0.35, 4.6), cara="worried", gesto="offer"); a, b = c.diz(cam=(0.6, 4.2), cara="bored", gesto="shrug"); T.face(b - 0.4, "shock")
    c.diz(cam=(0.35, 4.4), cara="shock", gesto="point"); a, b = c.diz(cam=(0.6, 4.2), cara="smug", gesto="think"); T.face(b - 1.0, "surprised")
    c.diz(cam=(0.35, 4.4), cara="worried", gesto="shrug"); a, b = c.diz(cam=(0.6, 4.2), cara="smug", gesto="offer"); T.look(b - 0.3, gx=0, gy=0); T.face(b - 0.3, "shock"); S.sfx(b + 0.1, "sting_up", 0.45)
    return c.fecha_cena(1.1)


PAG = (("Ano 1", "Reflexo", 1), ("Ano 3", "Reflexo, sem olhar", 3), ("Ano 5", "Equilíbrio", 5), ("Ano 6", "Velocidade", 6), ("Ano 7", "Bater na almofada", 7), ("Ano 8", "Força (a feira)", 8))


def pagina(c, t0, t1, marcos):
    """o caderninho aberto na tela inteira; marcos: instante em que cada linha é lida"""
    def draw(cv, t):
        if not t0 <= t < t1:
            return
        k = min(1.0, (t - t0) / 0.3); k = 1 - (1 - k) ** 3
        cv.drawRect(skia.Rect.MakeWH(W, H), P_fill("#8A5230")); cv.drawRect(skia.Rect.MakeWH(W, H), P_fill("#1E1230", 40))
        cv.save(); cv.translate(W / 2, H / 2 + 900 * (1 - k)); cv.rotate(-1.5)
        r = skia.Rect.MakeLTRB(-830, -480, 830, 480); cv.drawRoundRect(r, 30, 30, P_line(26)); cv.drawRoundRect(r, 30, 30, P_fill("#E2433C"))
        for sx in (-1, 1):
            q = skia.Rect.MakeLTRB(-796 if sx < 0 else 8, -450, -8 if sx < 0 else 796, 450); cv.drawRoundRect(q, 16, 16, P_fill("#FFF8E6"))
            for y in range(-330, 440, 78):
                cv.drawLine(q.left() + 24, y, q.right() - 24, y, P_line(3, "#CFE2EE"))
        f = skia.Font(FONT, 66); f.setEmbolden(True); cv.drawString("Treino secreto do Tião", -765, -365, f, P_fill("#E2433C")) if f.measureText("Treino secreto do Tião") < 740 else None
        f = skia.Font(FONT, 58); f.setEmbolden(True); w = f.measureText("Treino secreto do Tião")
        if w >= 700:
            f = skia.Font(FONT, 58 * 700 / w); f.setEmbolden(True)
        if skia.Font(FONT, 66).measureText("Treino secreto do Tião") >= 740:
            cv.drawString("Treino secreto do Tião", -765, -365, f, P_fill("#E2433C"))
        atual = None
        for i, (ano, txt, id_) in enumerate(PAG):
            if t < marcos[i]:
                continue
            atual = i; y = -262 + i * 117; vivo = i == max(j for j in range(6) if t >= marcos[j])
            if vivo:
                cv.drawRoundRect(skia.Rect.MakeLTRB(-780, y - 62, -24, y + 42), 14, 14, P_fill("#FFE48A"))
            f = skia.Font(FONT, 54); f.setEmbolden(True); cv.drawString(ano, -760, y + 6, f, P_fill("#3E7FD0"))
            f = skia.Font(FONT, 54); n = int((t - marcos[i]) * 26); z = 54
            while skia.Font(FONT, z).measureText(txt) > 510:
                z -= 2
            cv.drawString(txt[:n], -560, y + 6, skia.Font(FONT, z), P_fill("#321A38"))
        if atual is not None:
            _, _, id_ = PAG[atual]; d = t - marcos[atual]; e = 1 - math.exp(-9 * d) * math.cos(14 * d); u = c.u
            cv.save(); cv.translate(405, 330); cv.scale(max(0.01, e), max(0.01, e))
            cv.drawOval(skia.Rect.MakeLTRB(-190, -24, 190, 30), P_fill("#E9D9B8"))
            alt = {1: 330, 3: 400, 5: 470, 6: 520, 7: 540, 8: 480}[id_]
            chave = "tiao_um" if id_ == 1 else "tiao"
            if id_ == 7:
                boneco(cv, chave, -40, 0, alt, "grit", "fists", rs=88, re=4, hand_l="luva", hand_r="luva", lean=8)
            elif id_ == 6:
                boneco(cv, chave, 0, 0, alt, "determined", "rest", lean=14, rs=30, re=95, ls=-40, le=95, walk=1.2)
                for j in range(4):
                    cv.drawLine(-330, -120 - j * 90, -200 - 20 * (j % 2), -120 - j * 90, P_line(12, "#3E7FD0"))
            elif id_ == 5:
                boneco(cv, chave, 0, 0, alt, "happy", "rest", ls=-82, le=-4, rs=82, re=4)
                for j in range(4):
                    r = skia.Rect.MakeLTRB(-80, -alt - 34 - j * 34, 80, -alt - 4 - j * 34); cv.drawRoundRect(r, 5, 5, P_line(9)); cv.drawRoundRect(r, 5, 5, P_fill(("#E2574C", "#3E7FD0", "#FFC94A", "#3FB8AC")[j]))
            elif id_ == 8:
                boneco(cv, chave, 0, 0, alt, "grit", "rest", rs=158, re=14, ls=-158, le=-14, hand_l="grip", hand_r="grip")
                cv.save(); cv.translate(0, -alt - 95); cv.scale(0.95, 0.95); PR.barra(cv, 330, {"feira": 1, "kg": 100.0, "font": FONT}); cv.restore()
            else:
                boneco(cv, chave, 0, 0, alt, "joy", "rest", rs=110, re=6)
                cv.save(); cv.translate(alt * 0.42, -alt * 0.62); cv.scale(1.5, 1.5); (PR.ball if id_ == 1 else PR.bolinha)(cv, 330, {}); cv.restore()
            cv.restore()
        for i in range(9):
            cv.drawCircle(0, -400 + i * 100, 13, P_line(9)); cv.drawCircle(0, -400 + i * 100, 13, P_fill("#FBF8F3"))
        cv.restore()
    c.S.custom(draw, screen=True); c.S.sfx(t0, "zip", 0.4)
    for m in marcos:
        c.S.sfx(m, "pop", 0.35)


def build_caderno(k=1.0):
    c = Treino("ep5_18_caderno", "casa_avo", 7, "O caderninho", k)
    S, u = c.S, c.u
    T = c.tiao(10, -1.6, 1, 1.2, "worried"); V = c.ator("vo", 3.6, -1, 1.0, cara="happy", visible=0.0)
    c.roteiro("caderno", [T, V], (0.0, 5.0), "serio"); c.cam(-0.1, 5.2, t=0, zoom=0.93); c._corte = 0
    a, b = c.diz(cam=None, reage=False); f = T.walk(a + 0.1, c.x(0.75), 1.1)
    K = S.prop("caderno", 0, 0, z=1.5, scale=1.45, visible=0.0); K.attach(-1, T, "r", dy=-0.04 * u, blend=0)
    T.pose(f, 0.3, rs=60, re=10, lean=8); S.sfx(f + 0.2, "fof", 0.4); K.key(f + 0.35, 0, visible=1.0); T.pose(f + 0.4, 0.35, rs=48, re=88, ls=40, le=88, hand_l="grip", hand_r="grip", lean=0); T.look(f + 0.6, gx=0.4, gy=0.7, head=8); S.sfx(f + 0.4, "plim", 0.4); c.t = max(c.t, f + 0.9)
    a, b = c.diz(cam=(0.7, 3.6), cara="surprised", gesto=None, reage=False); t0 = b + 0.05; marcos = []
    c.t = t0 + 0.3; ls = []
    for i in range(4):
        ls.append(c.diz(cam=None, gesto=None, reage=False))
    (a0, b0), (a1, b1), (a2, b2), (a3, b3) = ls
    pagina(c, t0, b3 + 0.1, [a0, a0 + (b0 - a0) * 0.42, a1, a1 + (b1 - a1) * 0.52, a2, a3])
    c.t = b3 + 0.1; c._corte = 0
    a, b = c.diz(cam=(0.75, 3.4), cara="shock", gesto=None, reage=False); T.look(a, gx=0, gy=0, head=0); T.jump(a, h=0.08)
    a, b = c.diz(cam=(0.75, 3.8), reage=False); T.face(a, "sad"); T.look(a + 0.4, gx=0.4, gy=0.7, head=8); S.sfx(b, "door", 0.35)
    V.key(b - 0.3, 0, visible=1.0); f = V.walk(b - 0.3, c.x(2.0), 1.7)
    X = S.prop("copo", 0, 0, z=1.3, scale=1.2); X.attach(-1, V, "r", blend=0); V.pose(-1, 0, rs=62, re=40, hand_r="grip")
    a, b = c.diz(cam=(1.1, 4.4), cara="happy", gesto=None, reage=False); T.look(a, gx=0.7, gy=0, head=0); c.t = max(c.t, f)
    a, b = c.diz(cam=None, cara="annoyed", gesto=None, reage=False); T.pose(a + 0.5, 0.3, rs=80, re=30); V.face(a + 0.9, "shock")
    a, b = c.diz(cam=(1.3, 4.2), cara="smug", gesto=None, reage=False); V.look(a, gx=-0.6, gy=-0.6)
    a, b = c.diz(cam=(1.1, 4.0), cara="annoyed", gesto=None, reage=False); V.face(b - 0.3, "sad"); V.look(b, gx=0.7, gy=0.2, head=5)
    a, b = c.diz(cam=(1.2, 4.0), cara="happy", gesto=None, reage=False); T.face(b - 0.8, "worried"); T.pose(b - 0.8, 0.3, rs=48, re=88)
    return c.fecha_cena(0.8, 0.3)


def sepia(c, faixas):
    """lembrança: a cena fica com cor de foto antiga"""
    def draw(cv, t):
        for t0, t1 in faixas:
            if t0 <= t < t1:
                k = min(1.0, (t - t0) / 0.25, (t1 - t) / 0.2); p = P_fill("#FFD9A0", int(255 * 0.75 * k)); p.setBlendMode(skia.BlendMode.kMultiply); cv.drawRect(skia.Rect.MakeWH(W, H), p)
                b = skia.Paint(Shader=skia.GradientShader.MakeRadial(skia.Point(W / 2, H / 2), 1150, [C("#FFF6E0", 0), C("#FFF6E0", 0), C("#FFF6E0", int(235 * k))], [0, 0.62, 1])); cv.drawRect(skia.Rect.MakeWH(W, H), b)
    c.S.custom(draw, screen=True)


def build_segredo(k=1.0):
    c = Treino("ep5_19_segredo", "ringue_avo", 5, "O segredo da Vó Zefa", k)
    S, u = c.S, c.u; S.fade_in = 0.3
    V = c.sentado("vo", -0.75, 1, 1.0, cara="happy"); T = c.sentado("tiao", 0.75, -1, 1.1, cara="worried", pencil=0.0)
    bancos = [i for i in S.items if getattr(i, "kind", "") == "banco"]
    Z = c.ator("zefa", -0.75, 1, 1.0, cara="determined", visible=0.0, ls=30, le=110, rs=35, re=105, hand_l="luva", hand_r="luva")
    P = c.ator("zefa", 1.0, -1, 1.0, cara="determined", visible=0.0, ls=30, le=110, rs=35, re=105, hand_l="luva_azul", hand_r="luva_azul", voz="rival"); P.rig.s = dict(P.rig.s, top="#3E7FD0", bottom="#FBF8F3", hair="#E8B04A", skin="#C98A5E")
    z = c.ator("zefa", -1.35, 1, 1.0, cara="scared", visible=0.0, scale=0.72, voz="zefinha", ls=20, le=100, rs=25, re=110); z.rig.s = dict(z.rig.s, top="#FFC94A", bottom="#E2433C")
    M = c.ator("lara", 1.05, -1, 1.1, cara="sad", visible=0.0, scale=0.86, voz="amiga", lagrima=0.9); M.rig.s = dict(M.rig.s, top="#6DB56F", hair="#2E2230", skin="#B97A52"); c.senta(M, -1, 0.01)
    faixas = []

    def corte(t, mostra, some):
        for q in mostra:
            q.key(t, 0, visible=1.0)
        for q in some:
            q.key(t, 0, visible=0.0)
    sepia(c, faixas)
    c.roteiro("segredo", [V, T], (0.0, 4.4), "terno"); c.cam(0.0, 4.4, t=0, zoom=0.93); c._corte = 0
    a, b = c.diz(cam=None, gesto="offer"); V.face(b - 0.7, "determined"); V.arms(b - 0.7, "fists", 0.3); T.face(b, "surprised"); S.sfx(b, "ding", 0.5)
    c.diz(cam=(0.6, 3.6), cara="shock", gesto=None)
    # lembrança 1: a campeã
    t0 = c.t + 0.05; corte(t0, [Z, P], [V, T] + bancos); c.cam(0.25, 4.9, t=t0, zoom=0.93); S.sfx(t0, "ding", 0.7); c.t = t0 + 0.1
    a, b = c.diz(cam=None, gesto=None, reage=False); t = t0 + 0.5; i = 0
    while t < b - 1.5:
        q, p = (Z, P) if i % 3 != 1 else (P, Z)
        q.pose(t, 0.08, "out", rs=88, re=4, lean=10); q.pose(t + 0.14, 0.2, rs=35, re=105, lean=0); p.pose(t + 0.06, 0.12, "out", lean=-14); p.pose(t + 0.24, 0.2, lean=0); S.sfx(t, "fof", 0.4); t += 0.42; i += 1
    g = max(t, b - 1.3); Z.pose(g, 0.09, "out", rs=96, re=2, lean=14); S.sfx(g + 0.05, "slap", 0.8); S.sfx(g + 0.05, "boom", 0.4); P.face(g + 0.05, "shock"); P.pose(g + 0.08, 0.5, "out", x=c.x(1.5), lean=-16); Z.arms(g + 0.45, "cheer", 0.25, hand_l="luva", hand_r="luva"); Z.pose(g + 0.45, 0.2, lean=0); Z.face(g + 0.45, "grin"); S.sfx(g + 0.5, "crowd_cheer", 0.6)
    t1 = max(b, g + 1.5); faixas.append((t0, t1)); corte(t1, [V, T] + bancos, [Z, P]); c.cam(0.1, 4.4, t=t1, zoom=0.95); c.t = t1 + 0.05
    V.arms(t1, "relax", 0.01); V.face(t1, "smug"); c.diz(cam=None, cara="shock", gesto="point_up"); c.diz(cam=(-0.5, 3.6), cara="smug", gesto="shrug")
    a, b = c.diz(cam=(0.5, 3.6), cara="worried", gesto="offer"); V.face(b - 0.6, "sad")
    # lembrança 2: a amiga que precisou de ajuda
    c.clima = "serio"; t0 = c.t + 0.1; corte(t0, [z, M], [V, T] + bancos); c.cam(-0.1, 4.4, t=t0, zoom=0.9); S.sfx(t0, "sting_sad", 0.35); c.t = t0 + 0.15; M.look(t0, gx=0.5, gy=0.8, head=10)
    c.diz(cam=None, gesto=None, reage=False); a, b = c.diz(cam=None, gesto=None, reage=False)
    z.pose(a + 0.8, 0.5, x=c.x(-1.15)); z.pose(a + 1.8, 0.4, x=c.x(-1.4)); c.treme(z, a + 2.2, b, 2.0); z.pose(b - 1.5, 1.0, lagrima=0.7); z.face(b - 1.5, "sad")
    t1 = b + 0.3; faixas.append((t0, t1)); corte(t1, [V, T] + bancos, [z, M]); c.t = t1; V.pose(t1, 0, lagrima=0.45); V.arms(t1, "relax", 0.01); T.face(t1, "sad"); T.arms(t1, "relax", 0.01)
    a, b = c.diz(cam=(-0.2, 3.9), cara="sad", gesto="offer"); V.face(b - 1.0, "happy"); V.pose(b - 0.8, 0.8, lagrima=0.0)
    c.clima = "terno"; c.diz(cam=(0.5, 3.6), cara="worried", gesto="offer"); a, b = c.diz(cam=(-0.2, 3.9), cara="happy", gesto="shrug"); T.face(b - 0.8, "happy")
    # as lembranças dele passam em balões
    a, b = c.diz(cam=(0.4, 4.2), reage=False); T.look(a, gx=0.2, gy=-0.7, head=-6); T.face(b - 1.6, "grin")
    for i, n in enumerate(("bolinha", "livro", "chinelo")):
        t = a + 0.7 + i * 0.85; c.balao(t, t + 0.85, lambda cv, tt, n=n: ideia(cv, n, u), x=1560, y=270, r=200, cor="#FFF1CF"); S.sfx(t, "pop", 0.35)
    T.look(b, gx=0.7, gy=0, head=0)
    c.diz(cam=(0.5, 3.6), cara="grin", gesto="fists"); a, b = c.diz(cam=(0.0, 4.2), cara="annoyed", gesto="point_up"); T.face(a + 0.3, "shock")
    a, b = c.diz(cam=(0.0, 3.9), cara="happy", gesto=None); T.face(a, "neutral"); V.pose(a + 0.2, 0.5, rs=74, re=8, hand_r="open"); V.pose(b, 0.3, "sine", lean=6); T.face(b - 0.9, "happy"); S.sfx(b - 0.2, "plim", 0.4)
    return c.fecha_cena(1.3, 0.4)


PX = -1.55          # pé da estante


def cena_estante(c, rot=0.0):
    return c.S.prop("estante", c.x(PX), c.fl + 0.01 * c.u, z=0.8, rot=rot)


def build_perigo(k=1.0):
    c = Treino("ep5_20_perigo", "academia_avo", 6, "A prova final", k)
    S, u = c.S, c.u
    A = cena_estante(c); V = c.ator("vo", PX + 0.72, -1, 1.0, cara="grin"); B = c.bia(10, 0.6, -1, 1.1, "happy"); T = c.tiao(10, 1.85, -1, 1.4, "happy")
    c.roteiro("perigo", [V, B, T], (0.0, 5.8)); c.cam(0.0, 5.8, t=0, zoom=0.95); c._corte = 0
    c.diz(cam=None, reage=False); a, b = c.diz(cam=(-0.6, 4.6), gesto="point_up"); V.arms(b, "relax", 0.3)
    tr = lambda t, r, d=0.3, v=0.4: (A.move(t, d, c.x(PX), c.fl + 0.01 * u, rot=r), S.sfx(t, "creak", v))
    V.pose(b - 0.6, 0.2, rs=92, re=2); S.sfx(b - 0.4, "tok", 0.5); tr(b - 0.4, 3); tr(b, 0); V.arms(b + 0.2, "relax", 0.3); V.turn(b + 0.2, 1); c.clima = "serio"
    a, b = c.diz(cam=(-0.3, 5.0), cara="worried", gesto="point"); tr(a + 0.8, 4); tr(a + 1.3, 1)
    a, b = c.diz(cam=(-0.8, 4.2), cara="smug", gesto="shrug", reage=False); tr(a + 0.6, 5); tr(a + 1.1, 2); B.face(a, "worried")
    a, b = c.diz(cam=(-0.3, 5.0), cara="shock", gesto="panic", reage=False); tr(a, 7, 0.5, 0.6); T.face(a, "shock")
    a, b = c.diz(cam=(0.0, 5.8), cara="shout", gesto="point", reage=False); V.look(a, gx=-0.7, gy=-0.7); V.face(a + 0.2, "shock"); V.turn(a + 0.1, -1); V.arms(a + 0.3, "panic", 0.2); A.move(a, b - a + 0.2, c.x(PX), c.fl + 0.01 * u, rot=12, ease="in"); S.sfx(a, "creak", 0.8); S.hush(b, 0.3)
    # tudo em câmera lenta: reflexo, velocidade, equilíbrio, força
    a, b = c.diz(cam=(-0.2, 5.6), reage=False); d = (b - a) / 4
    A.move(a, b - a - 0.2, c.x(PX), c.fl + 0.01 * u, rot=31, ease="in")
    H = S.prop("ball", c.x(PX + 0.1), c.fl - 1.7 * u, z=1.6, visible=0.0); H.key(a, 0, visible=0.0)
    T.pose(a, 0.12, lean=16); T.face(a, "determined"); T.look(a, gx=0.8, gy=0)
    peso = dict(ini=a + 0.05, pega=a + d * 0.85, fim=a + 2.0 * d)

    def halter(cv, t):                        # um pesinho voa da estante; ele agarra sem parar
        if not peso["ini"] <= t < peso["fim"]:
            return
        if t < peso["pega"]:
            q = (t - peso["ini"]) / (peso["pega"] - peso["ini"]); x1, y1 = PV.mao(T, peso["pega"], "l"); x0, y0 = c.x(PX + 0.1), c.fl - 1.65 * u; x, y, r = x0 + (x1 - x0) * q, y0 + (y1 - y0) * q - 4 * q * (1 - q) * 0.35 * u, 500 * q
        else:
            x, y = PV.mao(T, t, "l"); r = 90
        cv.save(); cv.translate(x, y); cv.rotate(r); cv.drawLine(-0.13 * u, 0, 0.13 * u, 0, P_line(0.06 * u)); cv.drawLine(-0.13 * u, 0, 0.13 * u, 0, P_line(0.03 * u, "#D9D3DC"))
        for sx in (-1, 1):
            q2 = skia.Rect.MakeXYWH(sx * 0.13 * u - 0.04 * u, -0.1 * u, 0.08 * u, 0.2 * u); cv.drawRoundRect(q2, 8, 8, P_line(0.045 * u)); cv.drawRoundRect(q2, 8, 8, P_fill("#FFC02E"))
        cv.restore()
    S.custom(halter, z=1.7)
    T.pose(peso["pega"] - 0.2, 0.18, "out", ls=72, le=6); S.sfx(peso["ini"], "whoosh_down", 0.5); S.sfx(peso["pega"], "slap", 0.7)
    v0 = a + d * 1.0; T.pose(v0, d * 0.9, "in", x=c.x(0.35)); S.sfx(v0, "whoosh_up", 0.8); S.sfx(v0, "patter", 0.5)
    for i in range(5):
        T.pose(v0 + i * d * 0.18, d * 0.18, "lin", walk=(i + 1) * 3.14)
    T.pose(v0 + d * 0.92, 0.05, walk=0.0); B.pose(v0, 0.3, "back", x=c.x(1.35)); B.arms(v0, "mouth", 0.2)
    e0 = a + 2 * d; T.pose(e0, 0.2, "out", rt=70, rk=60, ls=-82, le=-4, rs=86, re=4, lean=-10); T.pose(e0 + 0.3, d - 0.35, "sine", lean=8, x=c.x(PX + 1.1)); S.sfx(e0, "twang", 0.35); T.pose(a + 3 * d - 0.05, 0.1, rt=0, rk=0)
    V.pose(a + 2.3 * d, 0.45, "out", x=c.x(PX + 1.75), lean=10); T.z = 1.4
    f0 = a + 3 * d + 0.05; T.pose(f0, 0.2, "out", x=c.x(PX + 0.92), rs=112, re=10, ls=122, le=6, lean=6); T.face(f0, "grit"); S.sfx(b - 0.2, "boom", 0.9); S.sfx(b - 0.2, "clank", 0.8)
    T.pose(b - 0.2, 0.08, "out", squash=0.88); T.pose(b - 0.1, 0.3, "back", squash=0.96); A.move(b - 0.2, 0.1, c.x(PX), c.fl + 0.01 * u, rot=33); c.tremor(b - 0.18, 0.4)

    def rastro(cv, t):
        q = (t - v0) / (d * 0.95)
        if 0 < q < 1.5:
            x = T.get("x", min(t, v0 + d * 0.95)); al = int(170 * min(1, (1.5 - q) * 2))
            for j, h in enumerate((0.25, 0.5, 0.75, 1.0, 1.25)):
                cv.drawLine(x + (0.35 + 0.1 * (j % 2)) * u, c.fl - h * u, x + (1.0 + 0.2 * (j % 3)) * u * min(1, q * 2), c.fl - h * u, P_line(0.03 * u, "#FFFFFF", a=al))
    S.custom(rastro, z=1.3)
    letra(c, a, d, ("REFLEXO", "VELOCIDADE", "EQUILÍBRIO", "FORÇA"))
    c.t = b + 0.25; ini = c.t
    a, b = c.diz(cam=(-0.2, 5.0), cara="grit", gesto=None, reage=False)
    f = B.walk(b - 0.4, c.x(0.75), 2.2); B.arms(f - 0.1, "reach", 0.15); a, b = c.diz(cam=(0.0, 5.4), cara="worried", gesto=None, reage=False); c.t = max(c.t, f)
    V.walk(b - 0.4, c.x(1.75), 1.5, face=False); B.walk(b - 0.4, c.x(2.4), 1.5, face=False); V.arms(b - 0.3, "relax", 0.3); V.face(b, "scared"); B.arms(b + 0.5, "mouth", 0.3)
    a, b = c.diz(cam=(0.1, 5.8), cara="scared", gesto="reach", reage=False)
    a, b = c.diz(cam=(-0.85, 3.9), cara="grit", gesto=None, reage=False); T.face(b - 0.7, "grin"); V.face(b, "shock")
    a, b = c.diz(cam=(0.0, 5.8), reage=False); fim = b - 0.9
    c.treme(T, ini, fim - 0.05, 2.0)
    T.face(a, "grit"); T.pose(fim, 0.45, "out", x=c.x(PX + 0.75), rs=94, re=2, ls=98, le=2, lean=10); A.move(fim, 0.5, c.x(PX), c.fl + 0.01 * u, rot=0, ease="in"); S.sfx(fim, "whoosh_up", 0.6); S.sfx(fim + 0.5, "thud", 0.9); S.sfx(fim + 0.6, "sting_up", 0.5)
    for q in (V, B):
        q.face(fim + 0.6, "joy")
    B.arms(fim + 0.6, "cheer", 0.25); B.jump(fim + 0.7, h=0.2); T.arms(fim + 0.8, "relax", 0.4); T.pose(fim + 0.8, 0.3, lean=0); T.face(fim + 0.8, "happy"); T.turn(fim + 1.0, 1); c.t = fim + 1.3
    return c.fecha_cena(0.6)


def letra(c, a, d, palavras):
    """uma palavra por vez, grande, no alto"""
    def draw(cv, t):
        i = int((t - a) / d) if t >= a else -1
        if 0 <= i < len(palavras):
            q = (t - a) - i * d; e = 1 + 0.4 * math.exp(-10 * q) * math.cos(16 * q)
            cv.save(); cv.translate(W / 2, 170); cv.scale(e, e); cv.translate(-W / 2, -170); _texto(cv, palavras[i], 205, 130, "#FFC94A", min(1, q / 0.08), 20); cv.restore()
    c.S.custom(draw, screen=True)
    for i in range(len(palavras)):
        c.S.sfx(a + i * d, "ding", 0.35)


def build_abraco(k=1.0):
    c = Treino("ep5_21_abraco", "academia_avo", 7, "Era a vez dele", k)
    S, u = c.S, c.u
    cena_estante(c); T = c.tiao(10, -0.35, 1, 1.3, "happy"); V = c.ator("vo", 0.85, -1, 1.2, cara="worried"); B = c.bia(10, 2.2, -1, 0.9, "happy")
    c.roteiro("abraco", [T, V, B], (0.2, 4.8), "terno"); c.cam(0.2, 4.8, t=0, zoom=0.92); c._corte = 0
    V.walk(0.0, c.x(0.45), 1.2)
    a, b = c.diz(cam=None, cara="worried", gesto="reach"); c.diz(cam=(0.0, 3.8), cara="happy", gesto="shrug")
    a, b = c.diz(cam=(0.1, 3.8), cara="happy", gesto="offer"); V.pose(a + 1.5, 1.4, lagrima=0.8); T.face(b - 1.0, "happy"); T.look(b - 1.0, gx=0.6, gy=0)
    c.diz(cam=(0.0, 3.8), cara="surprised", gesto=None); a, b = c.diz(cam=(0.1, 3.8), cara="happy", gesto=None); T.face(b - 0.5, "grin")
    a, b = c.diz(cam=(0.05, 3.9), cara="happy", gesto=None); T.pose(a + 0.6, 0.8, lagrima=0.4)
    g = b - 0.5; T.pose(g, 0.5, x=c.x(-0.06)); T.arms(g, "hug", 0.4); V.arms(g, "hug", 0.4); V.pose(g, 0.5, x=c.x(0.3), lean=-4); T.face(g + 0.3, "joy"); V.face(g + 0.3, "joy"); c.t = b + 0.9; S.sfx(g + 0.4, "fof", 0.4)
    # ele pega a avó no colo
    a, b = c.diz(cam=(0.2, 4.8), reage=False); g = a + 2.0
    T.pose(g, 0.4, ls=66, le=-4, rs=48, re=4, hand_l="grip", hand_r="grip"); T.face(g, "grit"); V.face(g, "shock"); V.pose(g, 0.4, "back", x=c.x(0.5), y=c.fl - 0.1 * u, lean=-4, **{k_: v for k_, v in ALT["senta"].items() if k_ != "y"}); V.arms(g + 0.1, "cheer", 0.3); S.sfx(g, "whoosh_up", 0.5); S.sfx(g + 0.4, "plim", 0.5)
    V.turn(g - 0.05, 1, 0.1); T.face(g + 0.5, "grin"); V.face(g + 0.6, "joy"); T.pose(g + 0.5, 0.3, lagrima=0.0); V.pose(g + 0.5, 0.6, lagrima=0.0)
    for i in range(6):
        t = g + 0.7 + i * 0.6; T.pose(t, 0.6, "sine", lean=3 if i % 2 else -3)
    B.face(g + 0.4, "joy"); B.arms(g + 0.4, "cheer", 0.3); B.jump(g + 0.5, h=0.16)
    return c.fecha_cena(1.4, 0.4)


def build_final(k=1.0):
    c = Treino("ep5_22_final", "ringue_avo", 2, "A nova treinadora", k)
    S, u = c.S, c.u; S.fade_in = 0.3
    V = c.ator("vo", 0.0, -1, 1.0, cara="grin"); T = c.tiao(10, 1.2, -1, 1.1, "happy"); D = c.ator("davi", -1.15, 1, 1.4, cara="happy"); L = c.ator("lara", -2.05, 1, 1.3, cara="happy"); B = c.bia(10, 2.15, -1, 1.0, "happy")
    c.roteiro("final", [V, T, D, L, B], (0.0, 5.8)); c.cam(0.0, 5.8, t=0, zoom=0.95); c._corte = 0
    c.diz(cam=None, reage=False); c.diz(cam=(-0.45, 4.8), cara="grin", gesto="offer"); c.diz(cam=(-0.45, 4.8), cara="smug", gesto="think")
    a, b = c.diz(cam=(-0.45, 4.8), gesto="point", cara="grin")
    G = S.prop("orange_bag", c.x(-0.55), c.fl - 0.02 * u, z=1.6, scale=1.5, visible=0.0); G.key(a + 0.3, 0, visible=1.0); G.move(a + 0.3, 0.3, c.x(-0.72), c.fl - 0.2 * u, ease="in", arc=0.3 * u); S.sfx(a + 0.6, "boom", 0.5); c.tremor(a + 0.6, 0.25, 0.015)
    D.pose(b, 0.3, rs=40, re=6, ls=30, le=6, lean=12, squash=0.94); D.face(b, "grit")
    a, b = c.diz(cam=None, cara="grit", gesto=None, reage=False); t = a
    while t < b:
        G.move(t, 0.1, c.x(-0.72), c.fl - 0.24 * u); G.move(t + 0.12, 0.1, c.x(-0.72), c.fl - 0.2 * u); t += 0.3
    a, b = c.diz(cam=(-0.45, 4.8), cara="smug", gesto="shrug"); D.pose(a, 0.3, lean=0, squash=1.0, rs=10, re=10, ls=0, le=10); D.face(a + 0.5, "shock")
    cai = [c.t - 0.3]; livros(c, L, cai, c.t + 0.62); it = S.items[-1]; dr, t0 = it.fn, c.t - 1.3
    it.fn = lambda cv, t: dr(cv, t) if t >= t0 else None
    L.pose(t0 - 0.3, 0.3, ls=-82, le=-4, rs=82, re=4); L.face(cai[0], "shock"); L.arms(cai[0] + 0.5, "relax", 0.3); c.espera(0.3)
    c.diz(cam=(-0.45, 4.8), cara="worried", gesto=None, reage=False); c.diz(cam=(-0.45, 4.8), cara="smug", gesto=None); c.diz(cam=(-0.45, 4.8), cara="worried", gesto="shrug"); a, b = c.diz(cam=(-0.45, 4.8), cara="grin", gesto="offer"); L.face(b - 1.0, "joy")
    # a treinadora também treina
    q = S.prop("bolinha", 0, 0, z=1.7, visible=0.0); q.attach(-1, T, "r", blend=0)
    a, b = c.diz(cam=(0.0, 5.7), cara="grin", gesto=None, reage=False); T.pose(a, 0.3, rs=45, re=70); q.key(a + 0.3, 0, visible=1.0); V.turn(a, -1); V.look(a, gx=0, gy=0)
    t = b - 0.2; T.pose(t - 0.22, 0.2, rs=-55, re=-20); T.pose(t - 0.02, 0.12, "out", rs=92, re=4); T.pose(t + 0.3, 0.3, rs=14, re=14); V.pose(t + 0.08, 0.16, "out", ls=-88, le=-14)
    x, y = PV.mao(V, t + 0.42, "l"); q.move(t + 0.03, 0.35, x, y, rot=360, ease="lin", arc=0.2 * u); q.attach(t + 0.38, V, "l", blend=0); S.sfx(t, "whoosh_up", 0.4); S.sfx(t + 0.38, "slap", 0.6); S.sfx(t + 0.42, "plim", 0.5); c.t = t + 0.7
    for z in (D, L, B, T):
        z.face(t + 0.45, "shock")
    a, b = c.diz(cam=(0.0, 5.7), cara="smug", gesto=None, reage=False); T.face(a + 0.6, "joy"); T.arms(a + 0.6, "cheer", 0.3); D.face(a + 0.6, "joy"); L.face(a + 0.6, "joy"); V.pose(b, 0.3, ls=0, le=14); q.key(b + 0.1, 0, visible=0.0); T.arms(b, "relax", 0.3)
    c.diz(cam=(0.0, 5.7), cara="worried", gesto="offer"); V.turn(c.t - 0.2, 1)
    a, b = c.diz(cam=(0.0, 5.7), cara="smug", gesto="offer"); B.face(b - 0.6, "shock"); a, b = c.diz(cam=None, cara="joy", gesto="cheer"); B.jump(a, h=0.18)
    a, b = c.diz(cam=(0.0, 5.7), reage=False)

    def mais_um(cv, t):
        if t < a + 0.4:
            return
        d = t - a - 0.4; k = 1 - math.exp(-8 * d) * math.cos(12 * d); cv.save(); cv.translate(W / 2, 260); cv.rotate(-5); cv.scale(k, k)
        r = skia.Rect.MakeLTRB(-330, -150, 330, 150); cv.drawRoundRect(r, 22, 22, P_line(22)); cv.drawRoundRect(r, 22, 22, P_fill("#3FB8AC")); r = skia.Rect.MakeLTRB(-240, -92, 270, 92); cv.drawRoundRect(r, 14, 14, P_fill("#FFF8E6"))
        for i in range(6):
            cv.drawCircle(-302, -118 + i * 47, 10, P_line(7)); cv.drawCircle(-302, -118 + i * 47, 10, P_fill("#FBF8F3"))
        for s, y, z in (("Treino secreto", -14, 58), ("da Bia", 60, 66)):
            f = skia.Font(FONT, z); f.setEmbolden(True); cv.drawString(s, 15 - f.measureText(s) / 2, y, f, P_fill("#321A38"))
        cv.restore()
    S.custom(mais_um, screen=True); S.sfx(a + 0.4, "pop", 0.5); S.sfx(b - 0.3, "ding", 0.5); V.face(b - 0.5, "grin"); V.look(b - 0.5, gx=0, gy=0)
    return c.fecha_cena(1.0, 0.3)


def build_recado(k=1.0):
    c = Treino("ep5_23_recado", "casa_avo", 7, "O recado", k)
    S, u = c.S, c.u; S.fade_in = 0.4
    V = c.ator("vo", -0.95, 1, 1.0, cara="happy"); T = c.tiao(10, 0.1, -1, 1.1, "happy"); B = c.bia(10, -2.0, 1, 0.9, "happy")
    c.roteiro("recado", [V, T, B], (-0.3, 5.2), "terno"); c.cam(-0.1, 5.4, t=0, zoom=0.93); c._corte = 99
    for q in (V, T, B):
        q.look(0, gx=0, gy=0)
    c.espera(0.3); a, b = c.diz(cam=None, reage=False); T.pose(a + 1.0, 0.5, x=c.x(-0.25))
    a, b = c.diz(cam=(-0.4, 4.6), reage=False); V.arms(a + 0.4, "offer", 0.3); V.look(a, gx=0.7, gy=0.2); T.look(a, gx=0.7, gy=-0.1); V.arms(b, "relax", 0.3)
    a, b = c.diz(cam=(-0.4, 4.6), reage=False); g = a + 1.2; T.pose(g, 0.5, x=c.x(-0.42)); T.arms(g, "hug", 0.4); V.arms(g, "hug", 0.4); T.face(g + 0.3, "joy"); V.face(g + 0.3, "joy"); T.pose(b, 0.4, x=c.x(-0.1)); T.arms(b, "relax", 0.3); V.arms(b, "relax", 0.3); f = B.walk(g, c.x(-1.6), 0.8)
    q = S.prop("bolinha", 0, 0, z=1.7, visible=0.0); q.attach(-1, T, "r", blend=0)
    T.turn(b + 0.1, 1); T.look(b, gx=0, gy=0); q.key(b + 0.2, 0, visible=1.0)
    a, b = c.diz(cam=(-0.2, 5.0), cara="grin", gesto=None, reage=False); T.pose(a, 0.3, rs=45, re=80, hand_r="open"); V.face(a, "happy"); V.look(a, gx=0, gy=0)
    ini = c.t; inscreva(S, ini + 0.1)
    a, b = c.diz(cam=(0.35, 6.4), cara="smug", gesto="point", reage=False); q.key(ini, 0, visible=0.0); T.pose(ini, 0.3, rs=14, re=14)
    a, b = c.diz(cam=None, cara="shock", gesto="panic", reage=False); V.face(a + 0.5, "joy"); T.turn(a - 0.1, -1); B.face(a, "joy"); T.face(b + 0.3, "joy"); T.arms(b + 0.2, "relax", 0.3)
    c.t = max(b, ini + 10.2)
    for i in range(3):
        for j, z in enumerate((V, T, B)):
            z.jump(b + 0.8 + i * 1.0 + j * 0.12, h=0.12)
    for z in (V, T, B):
        z.arms(b + 0.9, "cheer", 0.3)
    return c.fecha_cena(0.6, 0.6)


def build_creditos(k=1.0):
    c = Treino("ep5_24_creditos", "pista_avo", 0, "Créditos", k)
    S, u = c.S, c.u; S.fade_in = 0.5
    c.cam(0.0, 6.4, zoom=0.93, t=0); S.custom(lambda cv, t: cv.drawRect(skia.Rect.MakeWH(c.st.W, c.st.H), P_fill("#1E1230", 120)), z=-5)
    V = c.ator("vo", 0.6, 1, 1.0, cara="joy"); T = c.tiao(10, -0.6, 1, 1.1, "joy"); B = c.bia(10, -1.7, 1, 1.0, "joy")
    for j, q in enumerate((T, V, B)):
        for i in range(32):
            t = i * 0.22 + j * 0.07; q.pose(t, 0.2, "lin", walk=(i + 1) * 3.14 / 2, rs=40 if i % 2 else -30, re=80, ls=-30 if i % 2 else 40, le=80)
    L = [("A melhor treinadora", 104, "#FFC94A", 230), ("é quem ama a gente.", 90, "#FBF8F3", 350), ("Escrito, animado e narrado em casa, com a voz do canal", 40, "#FBF8F3", 450)]
    S.custom(lambda cv, t: [_texto(cv, s, y, z, cor, min(1.0, max(0.0, (t - 0.5 - 0.6 * i) / 0.4)), 12) for i, (s, z, cor, y) in enumerate(L)], screen=True)
    S.t = 6.5; c.fim(0.0, 0.8)
    return S
