"""EP07 · parte A: abertura, picada, poderes e uniforme."""
import math
import skia
from rig import P_fill, P_line, aranha, filled, rrect_path, ellipse_path, SPECS, HEROI
from scene import W, H, FONT
from seqs.ep7_base import *
from seqs.ep7_base import _raios, _G, _lascas
from seqs.ep6_a import _titulo
from seqs.inscreva import inscreva, _faiscas


def aranha_brilha(cv, x, y, u, t, k=1.0):
    _G(cv, x, y, 0.36 * u * k, "#7CFF6B", 190)
    cv.save(); cv.translate(x, y); cv.rotate(180 + math.sin(t * 9) * 6); aranha(cv, 0, 0, 0.0165 * u * k, "#2B7A3A"); cv.restore()
    for sx in (-1, 1):
        cv.drawCircle(x + sx * 0.022 * u * k, y + 0.045 * u * k, 0.021 * u * k, P_fill("#FFFFFF")); cv.drawCircle(x + sx * 0.02 * u * k, y + 0.048 * u * k, 0.011 * u * k, P_fill("#321A38"))


def build_voo(k=1.0):
    c = Heroi("ep7_00_voo", "cidade_q", "Super Tião", k, ceu="dia"); S, u = c.S, c.u; S.keep_feet = False; S.fade_in = 0.3; c.nuvens(); c.vento()
    T = c.tiao(-4.4, 1, 2, "joy", heroi=True, scale=1.35); c.pose_voo(T, -1, 0); T.pose(-1, 0, y=c.fl - 2.0 * u, tilt=66); c.roteiro("voo", [], (0, 9)); c.espera(0.35)
    c.plano(0, -1.2, 2.3, 9.4, ate=3.2, xm2=0.8); a, b = c.diz(cam=None); T.face(0.9, "grin"); S.sfx(0.05, "whoosh_up", 0.6)
    c.voa(T, 0, b * 0.55, 0.0, 2.8, 70); c.voa(T, b * 0.55, b * 0.45 + 0.4, 4.2, 1.8, 80)
    a, b = c.diz(cam=None); c.plano(a - 0.1, -0.6, 2.62, 6.6, ate=b + 0.3, zoom=0.92)          # paira e mostra a força
    T.pose(a - 0.1, 0, x=c.x(-3.9), y=c.fl - 3.3 * u, tilt=60, vento=0.9); c.voa(T, a - 0.05, 0.7, -0.6, 1.75, 0, ls=-60, le=-80, rs=60, re=80, lt=-6, lk=20, rt=10, rk=34, reach=1.0); T.face(a + 0.6, "smug"); T.look(a + 0.6, gx=0, gy=0)
    c.flutua(T, a + 0.75, b + 0.3, 1.78); S.sfx(a, "whoosh_down", 0.45); m = b - 0.95; T.pose(m, 0.2, "back", rs=112, re=6, ls=-112, le=-6); T.face(m, "grin"); S.sfx(m, "stretch", 0.25)
    for i in range(3):
        T.pose(m + 0.25 + i * 0.3, 0.13, re=36, le=-36); T.pose(m + 0.4 + i * 0.3, 0.13, re=6, le=-6)
    a, b = c.diz(cam=None); n = b - 1.9; T.look(n, gx=-0.2, gy=-0.5)

    def bicho(cv, t):
        _raios(cv, t, 0, 0, "#FFFFFF", 34, 12); y = -30 - 260 * math.exp(-5 * max(0, t - n)); cv.drawLine(0, -400, 0, y, P_line(4, "#FFFFFF")); aranha_brilha(cv, 0, y, 900, t)
    c.balao(n, b + 0.6, bicho, x=1390, y=420, r=280, cor="#3FA96B"); S.sfx(n, "pop", 0.6); c.flutua(T, a, b + 0.5, 1.78)
    return c.fecha_cena(0.35, abre=False)


GALHO = (-1.62, 2.62)          # onde a bola ficou presa (metros)


def _parque(sid, titulo, k):
    c = Heroi(sid, "parquinho", titulo, k); return c


def build_bola(k=1.0):
    c = _parque("ep7_01_bola", "A bola na árvore", k); S, u = c.S, c.u; S.fade_in = 0.3; S.keep_feet = False
    T = c.tiao(-2.5, 1, 1.4); D = c.ator("davi", -0.35, -1, 1.2, cara="worried"); L = c.ator("lara", 0.95, -1, 1.1, cara="happy")
    c.bola([(-1, *GALHO)], z=0.6)
    c.roteiro("bola", [T, D, L], (-0.4, 5.6)); c.plano(0, -0.6, 1.62, 6.6, ate=4.4, zoom=0.95); c.espera(0.5)
    a, b = c.diz(cam=None, cara="worried", gesto="point_up"); D.look(a, gx=0.4, gy=-0.8, head=-10); T.look(a + 0.6, gx=0.3, gy=-0.8, head=-10)
    a, b = c.diz(cam=None, cara="determined", gesto="fists"); T.walk(b - 0.2, c.x(-1.75), 1.5)
    q0 = c.t; a, b = c.diz(cam=None, cara="grit", gesto=None); c.plano(a - 0.3, -0.6, 1.52, 6.2, ate=b + 0.2, zoom=0.98)     # pulinhos
    t = a - 0.1
    while t < b - 0.1:
        T.pose(t, 0.12, "out", rs=176, re=2, reach=1.2); T.jump(t, h=0.24); S.sfx(t + 0.12, "stretch", 0.18); t += 0.72
    T.pose(b + 0.2, 0.2, reach=1.0); T.arms(b + 0.2, "relax", 0.3)
    a, b = c.diz(cam=(-0.4, 5.4), cara="smug", gesto="offer"); T.turn(a, 1)
    a, b = c.diz(cam=(-0.4, 5.2), cara="smug", gesto="shrug"); T.look(b - 0.4, gx=0, gy=0)
    a, b = c.diz(cam=(-0.4, 5.0), cara="sad", gesto=None); D.look(a, gx=0, gy=0.7, head=8); L.look(a + 0.4, gx=0.6, gy=0.2); T.face(a, "sad")
    a, b = c.diz(cam=(-0.4, 5.2), cara="worried", gesto=None); T.look(a, gx=0.4, gy=-0.6, head=-8); T.pose(a + 0.2, 0.3, rs=40, re=125); T.face(b - 0.7, "happy")
    a, b = c.diz(cam=None); c.plano(a - 0.1, -1.5, 2.62, 3.4, ate=b + 0.5, zoom=0.82); [q.pose(a - 0.1, 0, visible=0.0) for q in (T, D, L)]
    xs, ys = c.x(-2.35), c.fl - 2.75 * u

    def bicho(cv, t):
        if t > a - 0.2:
            d = min(1, (t - a + 0.2) / 1.4); y = ys + (1 - (1 - d) ** 3) * 0.5 * u; x = xs + math.sin(t * 3) * 0.03 * u; cv.drawLine(x, y - 5 * u, x, y, P_line(0.012 * u, "#FFFFFF")); aranha_brilha(cv, x, y, u, t, 1.5)
    S.custom(bicho, z=2); S.sfx(a + 0.2, "whistle", 0.12)
    return c.fecha_cena(0.6)


def build_picada(k=1.0):
    c = _parque("ep7_02_picada", "A picada", k); S, u = c.S, c.u; X = -0.7
    T = c.tiao(X, 1, 1.4, "happy"); D = c.ator("davi", 0.55, -1, 1.2, cara="surprised"); L = c.ator("lara", 1.5, -1, 1.1, cara="surprised"); c.bola([(-1, *GALHO)], z=0.6)
    T.pose(0.0, 0.35, rs=74, re=26, hand_r="point"); T.look(0.1, gx=0.5, gy=-0.5); T.face(0.1, "surprised"); PIC = 1.25
    xd, yd = T.rig.hand_world(S._actor_pose(T, 0.9), "r"); xd += 0.08 * u; yd -= 0.09 * u

    def bicho(cv, t):
        if t > PIC + 0.9:
            return
        d = min(1, t / 1.0); y = yd - (1 - d) ** 3 * 1.7 * u - (max(0, t - PIC - 0.12) ** 2 * 6 * u); x = xd + math.sin(t * 5) * 0.02 * u
        cv.drawLine(x, y - 6 * u, x, y, P_line(0.012 * u, "#FFFFFF", a=230)); aranha_brilha(cv, x, y, u, t)
    S.custom(bicho, z=1.6); S.custom(lambda cv, t: _faiscas(cv, xd, yd, t - PIC, 0.13 * u, 8, 3), z=1.7)
    c.roteiro("picada", [T, D, L], (0.2, 5.0)); c.cam(X + 0.35, 3.5, t=0); c.t = PIC; S.sfx(PIC, "pop", 0.8)
    a, b = c.diz(cam=None, cara="shock", gesto=None); T.jump(PIC + 0.02, h=0.16); T.pose(PIC + 0.02, 0.12, "out", rs=120, re=40, ls=-60, le=-20); T.pose(PIC, 0, hand_r="open"); D.startle(PIC + 0.1); L.startle(PIC + 0.15)
    T.pose(b - 0.6, 0.25, rs=40, re=95, ls=6, le=14); T.look(b - 0.6, gx=0.3, gy=0.5)
    a, b = c.diz(cam=(0.0, 4.9), cara="worried", gesto=None); T.look(a, gx=0.7, gy=0)
    a, b = c.diz(cam=(X, 3.9), cara="surprised", gesto=None); T.face(a + 0.9, "joy"); i = 0; t = a + 0.9
    while t < b + 0.3:                                   # cócega no corpo inteiro
        T.pose(t, 0.09, "lin", lean=6 if i % 2 else -6, ls=30 if i % 2 else 70, le=95, rs=70 if i % 2 else 30, re=95, squash=0.97 if i % 2 else 1.03); t += 0.1; i += 1
    T.pose(t, 0.25, lean=0, squash=1.0, rs=74, re=26, ls=6, le=14); T.pose(t, 0, hand_r="point"); g = t

    def dedo(cv, tt):
        if tt > g:
            x, y = T.rig.hand_world(S._actor_pose(T, tt), "r"); f = min(1, (tt - g) / 0.4); r = (0.3 + 0.05 * math.sin(tt * 7)) * u * f; _G(cv, x + 0.05 * u, y - 0.03 * u, r, "#7CFF6B", 235); cv.drawCircle(x + 0.05 * u, y - 0.03 * u, 0.05 * u * f, P_fill("#F2FFE8", 230))
    S.custom(dedo, z=1.6)
    a, b = c.diz(cam=(0.4, 5.2), cara="shock", gesto="point"); T.look(a + 0.3, gx=0.5, gy=0.1); D.pose(a, 0.2, gaze_x=0.7)
    a, b = c.diz(cam=(X + 0.2, 3.9), cara="smug", gesto=None); T.look(b - 0.5, gx=0, gy=0)
    a, b = c.diz(cam=None); T.look(a, gx=0.5, gy=0.1); T.face(a, "surprised"); c.plano(a - 0.1, 0.35, 1.0, 4.7, ate=b + 0.3, zoom=0.92); S.sfx(a + 0.2, "sting_up", 0.3)
    return c.fecha_cena(0.45)


def build_titulo(k=1.0):
    c = Heroi("ep7_03_titulo", "ceu_cidade", "Título", k, ceu="dia"); S, u = c.S, c.u; S.keep_feet = False; c.nuvens(0.5, lista=((-5.5, 4.4, 0.6), (0.5, 5.2, 0.7), (5.0, 3.7, 0.5)))
    c.vento(z=0.4, zmin=1.6, zmax=5.5); T = c.tiao(-6.5, 1, 1, "joy", heroi=True, scale=1.5); c.pose_voo(T, -1, 0); T.pose(-1, 0, y=c.fl - 1.0 * u, tilt=60)
    c.voa(T, 0.1, 2.0, -0.6, 1.9, 74); c.voa(T, 2.1, 2.6, 5.4, 2.6, 66); T.face(1.0, "grin")
    c.S.cut(0, c.x(0), c.fl - 3.1 * u, 10.5 * u); S.move(0.05, 4.5, c.x(0.3), c.fl - 3.1 * u, 10.1 * u, ease="lin")
    _titulo(S, [("E SE VOCÊ FOSSE UM", 104, "#FBF8F3"), ("SUPER-HERÓI?", 190, "#FFC94A")]); S.sfx(0.1, "whoosh_up", 0.4); S.sfx(0.5, "slap", 0.6); S.sfx(1.1, "boom", 0.6)
    S.t = 4.6; c._cam = None; c.fim(0.0, 0.3); return S


def build_teto(k=1.0):
    c = Heroi("ep7_04_teto", "quarto_tiao", "Acordou no teto", k); S, u = c.S, c.u; S.fade_in = 0.4; S.keep_feet = False
    alto = c.st.ceil_y; X = 0.15; T = c.tiao(X, 1, 1.4, "neutral", outfit="pajama"); T.pose(-1, 0, y=alto + 0.02 * u, tilt=180, lid=1.0, ls=6, rs=-4, le=10, re=10); T.auto_blink = False
    B = c.ator("bia", -4.2, 1, 1.1, cara="happy"); c.roteiro("teto", [T, B], (0, 6))
    A = 1.38; c.plano(0, -2.35, 1.15, 3.2); T.pose(-1, 0, visible=0.0); T.pose(1.0, 0, visible=1.0); S.move(1.0, 1.9, c.x(-0.4), c.fl - A * u, 5.5 * u, ease="io"); c.espera(0.4); a, b = c.diz(cam=None)       # da cama vazia até ele no teto

    def zzz(cv, t):
        f = skia.Font(FONT, 0.24 * u); f.setEmbolden(True)
        if t < fim_sono[0]:
            for i in range(3):
                d = (t * 0.5 + i / 3) % 1; cv.save(); cv.translate(c.x(X + 0.5 + 0.25 * d), alto + (1.25 - 0.55 * d) * u); cv.scale(0.5 + 0.6 * d, 0.5 + 0.6 * d); q = int(255 * math.sin(math.pi * d)); cv.drawString("z", 0, 0, f, P_line(0.05 * u, a=q)); cv.drawString("z", 0, 0, f, P_fill("#FFFFFF", q)); cv.restore()
    fim_sono = [99]; S.custom(zzz, z=2)
    a, b = c.diz(cam=None, cara="shout", gesto=None, reage=False); c.plano(a - 0.15, -0.9, A, 5.6, ate=b, zoom=0.98); B.walk(a - 0.1, c.x(-1.35), 1.9); S.sfx(a - 0.1, "door", 0.3); w = b - 1.0; B.look(w, gx=0.7, gy=0.3); B.look(b - 0.4, gx=-0.7, gy=0)
    fim_sono[0] = a + 1.0; T.pose(a + 1.0, 0.15, lid=0.0); T.auto_blink = True
    a, b = c.diz(cam=None, cara="happy", gesto=None, reage=False); c.plano(a - 0.1, -0.4, A, 5.5); T.look(a, gx=-0.4, gy=-0.4); T.pose(a, 0.2, rs=30, re=20); B.look(a + 0.35, gx=0.4, gy=-0.9, head=-14); B.startle(a + 0.5)
    a, b = c.diz(cam=None, cara="shock", gesto="point_up", reage=False)
    a, b = c.diz(cam=None, cara="worried", gesto=None, reage=False); T.pose(a, 0.3, ls=-40, le=-70, rs=40, re=70)
    a, b = c.diz(cam=None, cara="annoyed", gesto="point", reage=False); B.pose(a, 0.2, head_rot=-10)
    a, b = c.diz(cam=None, cara="grit", gesto=None, reage=False); i = 0; t = a
    while t < b + 0.2:
        T.pose(t, 0.12, squash=1.1 if i % 2 else 0.97, lt=10 if i % 2 else 0, lk=16 if i % 2 else 0, ls=80, le=30, rs=80, re=30); S.sfx(t, "stretch", 0.16); t += 0.24; i += 1
    a, b = c.diz(cam=None, cara="shout", gesto="fists", reage=False); T.pose(a + 0.3, b - a, "io", squash=1.24); S.sfx(a + 0.3, "stretch", 0.35)
    q = b + 0.05; T.pose(q, 0.42, "in", y=c.fl, tilt=0.0, squash=1.0, ls=150, le=20, rs=200, re=-20, lt=0, lk=0); T.face(q, "shock"); S.sfx(q, "pop", 0.6); S.sfx(q + 0.05, "whoosh_down", 0.5); h = q + 0.42; S.sfx(h, "boom", 0.45); c.tremor(h, 0.5, 0.04); c.poeira(h, c.x(X), c.fl, 0.7)
    T.pose(h, 0.07, "out", squash=0.55); T.pose(h + 0.35, 0.3, "back", squash=1.0); B.startle(h); B.look(h + 0.4, gx=0.6, gy=0.1, head=0); c.t = h + 0.55
    a, b = c.diz(cam=(-0.5, 4.6), cara="happy", gesto=None); T.arms(h + 0.4, "relax", 0.3); T.pose(a, 0, facing=-1); T.face(b - 0.45, "worried")
    a, b = c.diz(cam=(-0.6, 4.4), cara="surprised", gesto="offer"); T.look(a + 1.0, gx=0.2, gy=0.6); T.face(a + 1.4, "surprised")
    a, b = c.diz(cam=(-0.5, 4.8), cara="grin", gesto=None); T.walk(a, c.x(-0.75), 1.8); s = b - 0.55                   # levanta a Bia
    T.pose(s, 0.35, "back", rs=172, re=4, ls=160, le=10); T.pose(s, 0, hand_r="open"); B.pose(s, 0.35, "back", x=c.x(-1.65), y=c.fl - 1.55 * u, tilt=86, ls=100, le=30, rs=80, re=-25, lt=24, lk=30, rt=-14, rk=34); B.face(s, "shock"); S.sfx(s, "whoosh_up", 0.4); B.z = 1.35
    c.plano(s - 0.1, -0.7, 1.38, 5.4); a, b = c.diz(cam=None, cara="shout", gesto=None, reage=False)
    for i in range(int((b - a) / 0.2) + 2):
        B.pose(a + i * 0.2, 0.18, "sine", lt=30 if i % 2 else -16, rt=-16 if i % 2 else 30, y=c.fl - (1.59 if i % 2 else 1.51) * u, ls=130 if i % 2 else 80, rs=70 if i % 2 else 120)
    T.face(a, "joy"); T.look(a, gx=0, gy=0)
    return c.fecha_cena(0.45, abre=False)


SX, SD = -0.75, 0.95


def _sofa(c):
    """o sofá solto do chão; devolve (camada, coloca(ator), sobe(t, dur, m))"""
    S, u = c.S, c.u; L = S.layer("sofa", c.st.at(SX, 0, SD), z=0.5); k = c.st.ppm_at(SD) / u
    return L, k


def _senta(c, a, k, dx=0.05):
    s = SPECS[a.rig.key]; x, y = c.st.at(SX + dx, 0.56, 0.75); m = s["height_m"] / 100 * u_(c) * k
    a.pose(-2, 0, scale=k); return x, y - s["hip_y"] * m


def u_(c):
    return c.u


def build_sofa(k=1.0):
    c = Heroi("ep7_05_sofa", "sala_heroi", "O sofá voador", k); S, u = c.S, c.u; S.keep_feet = False
    L, ks = _sofa(c); C = c.ator("cida", 0.35, -1, 1.2, cara="happy"); T = c.tiao(-3.3, 1, 1.4); B = c.ator("bia", -4.2, 1, 1.1, cara="happy")
    mesa(c, 1.25, 0.9); 
    c.roteiro("sofa", [T, B, C], (-0.6, 6.4)); c.cam(-0.6, 6.4, t=0, zoom=0.95); c._corte = 0; T.walk(0.2, c.x(-1.35), 1.5); B.walk(0.1, c.x(-2.35), 1.5); c.espera(0.5)
    a, b = c.diz(cam=None, cara="joy", gesto="offer"); a, b = c.diz(cam=None, cara="grin", gesto=None); p = T.walk(a + 0.3, c.x(0.62), 2.2); C.pose(a, 0.6, x=c.x(-0.25)); C.z = 1.1
    qx = p + 0.1
    a, b = c.diz(cam=(-0.4, 5.6), cara="worried", gesto="offer"); C.turn(a, 1); T.pose(max(qx, a), 0.3, rs=62, re=20); T.pose(max(qx, a) + 0.2, 0, hand_r="grip"); pega = max(qx, a) + 0.25
    a, b = c.diz(cam=None, cara="shock", gesto=None); cr = a - 0.05; S.sfx(cr, "clank", 0.5); S.sfx(cr + 0.03, "tink", 0.4)

    def xic(cv, t):
        if t < cr:
            if t < pega:
                x, y = c.x(1.12), c.fl - 0.66 * u
            else:
                x, y = T.rig.hand_world(S._actor_pose(T, t), "r"); y += 0.08 * u
            cv.save(); cv.translate(x, y); cv.scale(M * u * 1.1, M * u * 1.1); xicara(cv); cv.restore()
        elif t < cr + 0.9:
            x, y = T.rig.hand_world(S._actor_pose(T, cr), "r"); d = t - cr
            for i in range(9):
                a_ = i * 0.7 + 0.3; X = x + math.cos(a_) * d * (0.6 + 0.2 * (i % 3)) * u; Y = min(c.fl + 0.05 * u, y - (1.4 + 0.4 * (i % 3)) * d * u * 0.8 + 4.4 * d * d * u); cv.save(); cv.translate(X, Y); cv.rotate(d * 500 + i * 40); q = skia.Path(); q.moveTo(-0.05 * u, 0); q.lineTo(0.05 * u, -0.03 * u); q.lineTo(0.02 * u, 0.05 * u); q.close(); cv.drawPath(q, P_line(0.025 * u)); cv.drawPath(q, P_fill("#FBF8F3" if i % 3 else "#F08FA6")); cv.restore()
    S.custom(xic, z=1.6); T.look(a + 0.2, gx=0, gy=0)
    a, b = c.diz(cam=(-0.4, 5.6), cara="annoyed", gesto="point"); T.face(a, "worried")
    a, b = c.diz(cam=(-0.9, 6.0), cara="smug", gesto="offer"); C.turn(a, -1); xs, ys = _senta(c, C, 1.0); C.walk(a + 0.9, c.x(-0.7), 1.3)
    s0 = b + 0.1; C.pose(s0, 0.35, "io", x=xs, y=c.assento("cida", 0.56) - (c.fl - c.st.at(0, 0.56, 0.75)[1] - 0.56 * u), facing=1, lt=76, lk=70, rt=80, rk=74, scale=0.92); C.z = 0.7; S.sfx(s0 + 0.3, "fof", 0.5); c.t = s0 + 0.5
    a, b = c.diz(cam=(-0.75, 5.0), cara="happy", gesto=None); T.turn(a - 0.4, -1); 
    T.walk(a - 0.5, c.x(0.62), 1.6) if abs(T.get("x", a) - c.x(0.62)) > 5 else None; T.turn(a, -1); up = b - 1.75
    T.pose(up - 0.35, 0.3, squash=0.86, rs=60, re=10); T.pose(up, 0.8, "io", squash=1.0, rs=118, re=18); T.pose(up - 0.3, 0, hand_r="open"); T.face(up, "joy"); S.sfx(up, "whoosh_up", 0.35); ALTO = 0.72 * u
    L.anim.key(up, 0.8, "io", dy=-ALTO); y0 = C.get("y", up); C.pose(up, 0.8, "io", y=y0 - ALTO); C.face(up + 0.5, "surprised"); C.look(up + 0.6, gx=0.2, gy=0.8); B.face(up + 0.3, "shock"); B.pose(up + 0.3, 0.25, ls=165, le=75, rs=158, re=80)
    c.plano(up - 0.2, -0.75, 1.32, 5.4, ate=b + 0.6)
    a, b = c.diz(cam=None, cara="grin", gesto=None, reage=False); C.look(a + 0.3, gx=0.7, gy=0.6)
    a, b = c.diz(cam=None, cara="shock", gesto=None, reage=False); C.pose(a, 0.2, ls=150, le=40, rs=205, re=-35); dn = b - 0.35
    L.anim.key(dn, 0.35, "in", dy=0.0); C.pose(dn, 0.35, "in", y=y0); T.arms(dn, "relax", 0.3); hh = dn + 0.35; S.sfx(hh, "boom", 0.4); c.tremor(hh, 0.4, 0.03); c.poeira(hh, c.st.at(SX, 0, SD)[0], c.st.at(SX, 0, SD)[1], 1.0, z=0.6); B.arms(hh, "relax", 0.3); C.arms(hh + 0.2, "relax", 0.3)
    a, b = c.diz(cam=(-0.8, 5.6), cara="annoyed", gesto=None); T.face(a, "smug"); T.look(a, gx=-0.6, gy=-0.5); T.pose(a, 0.3, ls=-30, le=-60, rs=20, re=20)
    a, b = c.diz(cam=None, cara="grin", gesto="shrug"); a, b = c.diz(cam=(-0.8, 5.2), cara="annoyed", gesto="think"); a, b = c.diz(cam=(-0.8, 5.8), cara="determined", gesto="point"); T.face(b - 0.7, "worried"); B.turn(b - 0.3, -1); B.walk(b, c.x(-4.6), 2.2); T.walk(b + 0.05, c.x(-4.0), 2.6)
    return c.fecha_cena(0.55)


def mesa(c, x, z=0.9):
    """mesinha do café"""
    def d(cv, t):
        for sx in (-22, 22):
            cv.drawLine(sx, -44, sx * 1.12, 0, P_line(8)); cv.drawLine(sx, -44, sx * 1.12, 0, P_line(4, "#8A5230"))
        filled(cv, rrect_path(-32, -50, 32, -43, 3), "#B9763F", 1); filled(cv, rrect_path(4, -68, 20, -50, 4), "#E2433C", 1); cv.drawLine(20, -62, 27, -66, P_line(5)); cv.drawLine(20, -62, 27, -66, P_line(2.4, "#E2433C"))
    c.no_chao(d, x, z=z)


def build_teste(k=1.0):
    c = Heroi("ep7_06_teste", "quintal", "O teste dos poderes", k, ceu="manha"); S, u = c.S, c.u; S.fade_in = 0.3; S.keep_feet = False; c.nuvens(0.2, lista=((-2.6, 4.3, 0.4), (1.6, 4.7, 0.5)), vai=10)
    X = 0.35; T = c.tiao(X, -1, 1.4); B = c.ator("bia", -1.35, 1, 1.1, cara="determined"); PX = 1.45; ped, pc = rocha(0, 0, 0.62, 0.5, 77); solta = [1e9]

    def pedra(cv, t):
        x, y = c.x(PX), c.fl - 0.4 * u; rot = 0
        if t > pg:
            hx, hy = T.rig.hand_world(S._actor_pose(T, min(t, solta[0])), "r"); q = min(1, (t - pg) / 0.4); x, y = x + (hx - x) * q, y + (hy - 0.5 * u - y) * q
            if t > solta[0]:
                d = t - solta[0]; x += 1.7 * d * u; y = min(c.fl - 0.4 * u, y - 0.6 * d * u + 3.4 * d * d * u)
        cv.save(); cv.translate(x, y); cv.rotate(math.sin(t * 3) * 3 if pg < t < solta[0] else 0); cv.scale(u, u); cv.drawPath(ped, P_line(0.05)); cv.drawPath(ped, P_fill("#8E86A6")); cv.save(); cv.clipPath(ped, doAntiAlias=True); cv.drawCircle(-0.2, -0.24, 0.42, P_fill("#A79FBE")); cv.restore(); cv.drawLine(0.15, -0.1, 0.3, 0.1, P_line(0.03)); cv.drawLine(0.3, 0.1, 0.2, 0.24, P_line(0.03)); cv.restore()
    pg = 1e9; c.roteiro("teste", [T, B], (0, 5.4)); inscreva(S, 0.3, heroi=True); c.cam(0.95, 6.5, t=0, zoom=0.98); c._corte = 0; c.espera(0.4)
    a, b = c.diz(cam=None, cara="determined", gesto="point"); T.look(b - 0.6, gx=-0.6, gy=0.2)
    pg_ = c.t + 0.15; a, b = c.diz(cam=None, cara="happy", gesto=None); T.turn(a, 1); pg = a + 0.45; T.pose(pg - 0.25, 0.25, rs=80, re=0); T.pose(pg, 0.4, "back", rs=172, re=4, reach=2.0); T.pose(pg - 0.2, 0, hand_r="point"); S.sfx(pg, "whoosh_up", 0.3); T.turn(pg + 0.5, -1)
    S.custom(pedra, z=1.5); c.plano(pg - 0.35, 0.95, 1.78, 6.9)
    a, b = c.diz(cam=None, cara="shock", gesto="ears"); a, b = c.diz(cam=None, cara="smug", gesto=None); i = 0; t = a + 0.4
    while t < b:
        T.pose(t, 0.12, ls=40, le=120 if i % 2 else 100); t += 0.14; i += 1
    T.pose(t, 0.2, ls=4, le=18); solta[0] = b + 0.35; T.pose(b + 0.2, 0.15, rs=190); T.pose(b + 0.6, 0.3, rs=-4, re=18, reach=1.0); T.pose(b + 0.5, 0, hand_r="open"); S.sfx(b + 1.0, "boom", 0.35); c.tremor(b + 1.0, 0.3, 0.03); T.look(b + 0.4, gx=-0.6, gy=0); c.t = b + 1.0
    a, b = c.diz(cam=(-0.5, 5.0), cara="determined", gesto="point_up"); a, b = c.diz(cam=(0.0, 5.0), cara="determined", gesto=None, reage=False); T.look(a, gx=0, gy=0)
    for i in range(3):
        T.pose(a + i * (b - a) / 4.2, 0.15, squash=0.9 - 0.06 * i); T.pose(a + i * (b - a) / 4.2 + 0.2, 0.15, squash=1.0)
    j = b - 0.12; T.pose(j - 0.15, 0.15, squash=0.6); T.pose(j, 0.5, "in", y=c.fl - 6.6 * u, squash=1.25, ls=-10, rs=10, le=0, re=0); S.sfx(j, "whoosh_up", 0.8); S.sfx(j, "toim", 0.4); c.poeira(j, c.x(X), c.fl, 0.8); T.pose(j + 0.6, 0, visible=0.0)
    B.look(j + 0.1, gx=0.4, gy=-0.9, head=-14); B.face(j, "shock"); c.t = j + 1.0
    a, b = c.diz(cam=(-0.6, 4.4), cara="worried", gesto="offer", reage=False)
    T.pose(b + 0.1, 0, visible=1.0, x=c.x(0.2), y=c.fl - 3.4 * u, squash=1.0, tilt=0); a, b = c.diz(cam=None, cara="joy", gesto=None, reage=False); c.plano(a - 0.15, 0.1, 3.75, 4.6, ate=a + 4); T.pose(a - 0.1, 0.3, ls=-70, le=-10, rs=70, re=10, lt=-14, lk=30, rt=16, rk=44)
    v0 = a; T.pose(a, 0, y=c.fl - 3.4 * u)
    for i in range(6):
        T.pose(a + i * 0.45, 0.45, "sine", tilt=8 if i % 2 else -8, ls=-95 if i % 2 else -55, rs=95 if i % 2 else 55)
    B.pose(a, 0.1, x=c.x(-1.2)); a, b = c.diz(cam=None, cara="shout", gesto="offer", reage=False); c.plano(a - 0.1, -0.6, 1.4, 5.4)
    a, b = c.diz(cam=None, cara="shock", gesto=None, reage=False); c.plano(a - 0.1, 0.1, 3.75, 4.2); f = b + 0.1; t = v0; i = 0
    while t < f - 0.5:                                   # paira enquanto conversa
        T.pose(t, 0.45, "sine", y=c.fl - (3.49 if i % 2 else 3.35) * u); t += 0.45; i += 1
    T.pose(f, 0.75, "in", y=c.fl - 0.02 * u, x=c.x(1.35), tilt=-170, ls=150, rs=200); S.sfx(f, "whoosh_down", 0.7); h = f + 0.75; c.plano(f + 0.1, 0.1, 1.5, 5.6); S.sfx(h, "boom", 0.6); S.sfx(h + 0.05, "clank", 0.3); c.tremor(h, 0.6, 0.06); c.poeira(h, c.x(1.35), c.fl, 1.4, 12, 1.4); c.poeira(h + 0.1, c.x(1.1), c.fl, 1.0, 9, 1.3, seed=4); B.startle(h)
    T.pose(h, 0, visible=0.0); T.pose(h + 0.75, 0, visible=1.0, tilt=0, y=c.fl, facing=-1, squash=0.7, ls=4, le=18, rs=-4, re=18, lt=0, lk=0, rt=0, rk=0); T.pose(h + 0.76, 0.3, "back", squash=1.0); c.estrelinhas(T, h + 0.75, h + 3.4); T.face(h + 0.75, "worried"); c.t = h + 1.1; B.look(h + 0.3, gx=0.7, gy=0.1, head=0)
    a, b = c.diz(cam=None, cara="smug", gesto=None); T.walk(b - 0.2, c.x(0.5), 1.5)
    # a teia
    a, b = c.diz(cam=(-0.2, 4.9), cara="surprised", gesto="point"); T.pose(a, 0.3, rs=60, re=60); T.look(a + 0.3, gx=0.3, gy=0.5); fio = b - 0.9; hx = lambda t: T.rig.hand_world(S._actor_pose(T, t), "r"); c.teia(T, fio, b + 0.5, lambda t: (hx(t)[0] - 0.25 * u, hx(t)[1] + 0.5 * u))
    a, b = c.diz(cam=None, cara="joy", gesto=None); T.pose(a, 0.2, rs=95, re=0); alvo = c.st.at(-0.15, 2.35, 3.0); tiro = a + 0.55; c.plano(a - 0.15, -0.3, 1.45, 5.4); T.pose(tiro - 0.1, 0.1, rs=128, re=0); c.teia(T, tiro, b + 0.9, alvo, splash=0.42); T.jump(tiro + 0.5, h=0.12)
    a, b = c.diz(cam=None, cara="worried", gesto="offer"); g = b - 0.2; peito = lambda t: (B.get("x", t), B.get("y", t) - 0.95 * u); T.pose(g - 0.15, 0.12, rs=88, re=0); T.face(g, "joy"); c.teia(T, g, g + 0.7, peito); c.grudado(g + 0.16, 1e9, peito, 0.42, 0.62, z=1.2); B.pose(g + 0.16, 0.1, "out", ls=2, le=6, rs=-2, re=6, lean=-6); B.pose(g + 0.3, 0.3, lean=0); B.face(g + 0.16, "annoyed"); T.face(g + 0.4, "shock"); solto = [0]
    c.t = g + 0.9; a, b = c.diz(cam=(-0.5, 4.6), cara="worried", gesto="shrug", reage=False); it = [q for q in S.items if getattr(q, "z", None) == 1.2 and hasattr(q, "fn")][-1]; f0 = it.fn; ate = b + 0.2; it.fn = lambda cv, t: f0(cv, t) if t < ate else None; S.sfx(ate, "rip", 0.4); B.arms(ate, "relax", 0.2)
    c.t = b + 0.45; a, b = c.diz(cam=(-0.4, 4.9), cara="grin", gesto="cheer"); a, b = c.diz(cam=(-0.4, 4.7), cara="surprised", gesto="think"); a, b = c.diz(cam=(-0.4, 4.9), cara="smug", gesto="point"); a, b = c.diz(cam=(-0.4, 4.7), cara="determined", gesto="fists"); a, b = c.diz(cam=(-0.4, 4.9), cara="smug", gesto=None); T.look(b - 0.6, gx=0, gy=0.8, head=8); T.face(b - 0.3, "surprised")
    return c.fecha_cena(0.7)


def build_roupa(k=1.0):
    c = Heroi("ep7_07_roupa", "quarto_bia", "O desfile", k); S, u = c.S, c.u; S.fade_in = 0.3; S.keep_feet = False
    B = c.ator("bia", -1.6, 1, 1.1, cara="happy"); XE = 1.55; XP = 0.1
    T = c.tiao(XE, -1, 1.4, "grin"); T.rig.s = dict(T.rig.s, top="#6FAF4F", bottom="#F2A23C"); P = c.tiao(XE, -1, 1.4, "grin", outfit="pajama", visible=0.0); H_ = c.tiao(XE, -1, 1.4, "grin", heroi=True, visible=0.0)

    def pan(cv, t):
        p = S._actor_pose(T, t)
        if p.get("visible", 1) > 0.5:
            x, y = T.rig.head_world(p); R = T.rig.head_radius_px(p); cv.save(); cv.translate(x, y - 0.62 * R); cv.scale(R / 23, R / 23); cv.rotate(-6); panela(cv); cv.restore()
    S.custom(pan, z=1.42)

    def biombo(cv, t):                                   # biombo do camarim
        for i in range(3):
            x = -30 + i * 30; filled(cv, rrect_path(x - 15, -112 + 4 * (i % 2), x + 15, 0, 3), ("#8E6BD0", "#A98BE0")[i % 2], 1)
            for j in range(4):
                estrela(cv, x + (4 if j % 2 else -4), -96 + j * 26, 5, "#FFD34F", j)
    c.no_chao(biombo, XE + 0.45, z=1.45, k=1.17)
    c.roteiro("roupa", [T, B], (0, 5.4)); c.cam(0.0, 5.6, t=0, zoom=0.95); c._corte = 0; T.pose(-1, 0, x=c.x(XE + 0.45)); c.espera(0.3); a, b = c.diz(cam=None); B.look(a + 0.6, gx=0.7, gy=0)

    def entra(q, t):
        q.pose(t - 0.01, 0, visible=1.0, x=c.x(XE + 0.45)); f = q.walk(t, c.x(XP), 1.9); q.pose(f, 0.25, "back", ls=-60, le=-80, rs=60, re=80); S.sfx(t, "whoosh_up", 0.3); S.sfx(f, "pop", 0.4); return f

    def sai(q, t):
        q.arms(t, "relax", 0.2); f = q.walk(t, c.x(XE + 0.45), 2.6); q.pose(f, 0, visible=0.0); return f
    f = entra(T, b - 0.2); c.t = max(c.t, f + 0.1); a, b = c.diz(cam=None, cara="joy", gesto=None); a, b = c.diz(cam=(-0.8, 4.6), cara="annoyed", gesto="shrug"); T.face(b - 0.6, "sad"); f = sai(T, b)
    c.el["tiao"] = P; f = entra(P, f + 0.25); c.t = f + 0.1; a, b = c.diz(cam=(0, 5.4), cara="joy", gesto=None); a, b = c.diz(cam=None, cara="annoyed", gesto="offer"); a, b = c.diz(cam=(-0.3, 4.9), cara="smug", gesto="fists")
    a, b = c.diz(cam=(-0.5, 4.9), cara="grin", gesto="point_up"); B.pose(a + 1.6, 0.3, rs=60, re=100)
    a, b = c.diz(cam=(-0.3, 4.9), cara="surprised", gesto=None); P.pose(a, 0.25, ls=150, le=60, rs=150, re=60); P.arms(b, "relax", 0.3); a, b = c.diz(cam=(-0.5, 4.9), cara="joy", gesto="offer"); a, b = c.diz(cam=(-0.3, 4.9), cara="surprised", gesto="offer")
    a, b = c.diz(cam=(-0.5, 4.8), cara="smug", gesto=None); B.pose(b - 1.1, 0.3, rs=52, re=112); B.pose(b - 1.0, 0, hand_r="point"); B.look(b - 1.2, gx=0, gy=0); f = sai(P, b); B.arms(b + 0.1, "relax", 0.3)
    c.t = f + 0.1; a, b = c.diz(cam=None); c.cam(0.3, 5.4, t=a - 0.1); B.walk(a, c.x(XE - 0.15), 2.0); B.pose(b + 0.9, 0, facing=1)
    t = a + 1.2
    while t < b + 0.6:                                   # costurando atrás do biombo
        for i in range(2):
            c.poeira(t, c.x(XE + 0.45 + (i - 0.5) * 0.5), c.fl - 1.5 * u, 0.35, 5, 0.6, z=1.5, cor=("#FFC42E", "#FF8F7D", "#FFFFFF")[int(t * 4) % 3], seed=i)
        S.sfx(t, ("rip", "zip", "stretch")[int(t * 4) % 3], 0.22); t += 0.4
    B.walk(b + 0.5, c.x(-1.6), 2.2); B.turn(b + 1.9, 1); c.el["tiao"] = H_; f = entra(H_, b + 1.0); F = f + 0.1; H_.pose(F, 0.25, "back", rs=112, re=6, ls=-112, le=-6); H_.pose(F, 0, hand_r="fist", hand_l="fist"); H_.pose(F, 0.3, vento=0.9); H_.turn(F, 1); S.sfx(F, "boom", 0.25)
    S.custom(lambda cv, t: _raios(cv, t, c.x(XP), c.fl - 0.75 * u, "#FFF3B0", int(95 * min(1, max(0, (t - F) * 4)))) if F < t < fimr[0] else None, z=0.4); fimr = [1e9]
    c.t = F + 0.3; a, b = c.diz(cam=(-0.2, 4.9), cara="grin", gesto=None, reage=False); H_.look(a, gx=0, gy=0); a, b = c.diz(cam=(-0.6, 5.0), cara="joy", gesto="cheer"); fimr[0] = a - 0.12
    H_.turn(a, -1); q = b - 0.9; H_.pose(q, 0.25, "back", ls=20, le=60, rs=20, re=60, lt=14, lk=20, rt=-14, rk=20, lean=8, squash=0.93); H_.face(q, "grit"); c.t = b + 0.5; H_.look(q, gx=0, gy=0)
    a, b = c.diz(cam=(-0.5, 4.8), cara="annoyed", gesto="point"); H_.face(b - 0.8, "surprised"); H_.pose(b - 0.2, 0.3, ls=4, le=18, rs=-4, re=18, lt=0, lk=0, rt=0, rk=0, lean=0, squash=1.0)
    return c.fecha_cena(0.7)
