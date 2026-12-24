"""EP05 · do nascimento aos 7 anos."""
import math
import skia
from scene import W, H
from rig import C, P_fill, P_line, filled, capsule, ellipse_path
from seqs.ep2_a import _texto
from seqs.ep5_base import Treino, boneco
from seqs.inscreva import inscreva
from seqs import ep5_previa as PV


def build_nasceu(k=1.0):
    def mais(c, M, V, B):
        S = c.S; S.fade_in = 0.4
        c.roteiro("nasceu", [M, V], (-0.1, 4.6), "terno", pula=3); c._corte = c.t
        a, b = c.diz(cam=(-0.2, 4.2), reage=False)
        V.pose(a + 1.0, 0.8, "sine", lean=3); V.pose(a + 1.9, 0.8, "sine", lean=-3); V.pose(b - 0.6, 0.6, "sine", lean=0)
        V.face(a + 0.5, "happy"); V.pose(b - 1.5, 1.2, lagrima=0.6)
        a, b = c.diz(cam=(-0.1, 4.3), gesto="offer", cara="happy", reage=False); V.look(a + 0.4, gx=0.7, gy=0.1, head=0); M.look(a, gx=0.8, gy=-0.2)
        a, b = c.diz(cam=None, gesto=None, cara="surprised", reage=False); V.face(a + 0.7, "grin"); V.look(b - 0.6, gx=0.3, gy=0.9, head=9)
        M.face(a + 0.8, "grin")
        return c.fecha_cena(0.7, 0.3, abre=False)
    return PV.nasceu(k, mais)


def build_carinho(k=1.0):
    def mais(c, V, B):
        S, u = c.S, c.u
        c.roteiro("carinho", [V], (0.0, 4.0), "terno", pula=2); c._corte = c.t
        for i in range(9):
            V.pose(c.t + i * 0.8, 0.8, "sine", lean=3 if i % 2 else -3)
        c.diz(cam=None)
        a, b = c.diz(cam=(0.0, 4.0), gesto=None, reage=False, gap=0.25); V.look(a, gx=0.3, gy=0.9, head=9)
        c.espera(0.3)
        a, b = c.diz(cam=(0.3, 3.9), reage=False)
        K = S.prop("caderno", c.x(0.7), c.fl - 0.3 * u, z=2.0, scale=1.5, visible=0.0)
        t = a + 1.9; V.pose(t - 0.5, 0.3, rs=20, re=10); K.attach(-1, V, "r", dy=-0.08 * u, blend=0); K.key(t, 0, visible=1.0)
        V.pose(t, 0.4, "back", rs=72, re=66, hand_r="grip"); V.face(t, "smug"); V.look(t + 0.2, gx=0.0, gy=0.0, head=0); S.sfx(t + 0.1, "plim", 0.5)
        V.look(b - 0.5, gx=0.7, gy=-0.1)
        return c.fecha_cena(0.7, abre=False)
    return PV.carinho(k, mais)


def build_titulo(k=1.0):
    c = Treino("ep5_02_titulo", "ringue_avo", 0, "Título", k)
    S = c.S; c.cam(0.0, 5.6, zoom=0.92, t=0)
    S.custom(lambda cv, t: cv.drawRect(skia.Rect.MakeWH(c.st.W, c.st.H), P_fill("#1E1230", 130)), z=0.5)
    V = c.ator("vo", -1.75, 1, 3, cara="determined", ls=30, le=110, rs=35, re=105, hand_l="luva_azul", hand_r="luva_azul")
    T = c.tiao(10, 1.75, -1, 3, "determined", ls=30, le=110, rs=35, re=105, hand_l="luva", hand_r="luva")
    for i in range(7):
        t = 0.3 + i * 0.62
        for q, d in ((V, 0.0), (T, 0.31)):
            q.pose(t + d, 0.09, "out", rs=88, re=4, lean=8); q.pose(t + d + 0.12, 0.2, rs=35, re=105, lean=0)
            S.sfx(t + d, "fof", 0.22)
    linhas = [("TREINADO PELA", 104, "#FBF8F3"), ("MINHA AVÓ", 190, "#FFC94A")]

    def draw(cv, t):
        y = 215
        for i, (s, z, cor) in enumerate(linhas):
            d = t - 0.5 - i * 0.6
            if d > 0:
                e = 1 + 0.35 * math.exp(-9 * d) * math.cos(16 * d)
                cv.save(); cv.translate(W / 2, y); cv.scale(e, e); cv.translate(-W / 2, -y); _texto(cv, s, y, z, cor, min(1, d / 0.12), 20); cv.restore()
            y += 185
        _texto(cv, "dez anos, e ele nem percebeu", 490, 46, "#FBF8F3", min(1.0, max(0.0, (t - 2.2) / 0.5)), 8)
    S.custom(draw, screen=True); S.sfx(0.5, "slap", 0.7); S.sfx(1.1, "boom", 0.7); S.sfx(2.2, "ding", 0.6)
    S.t = 4.6; c.fim(0.0, 0.4)
    return S


def build_um_ano(k=1.0):
    def mais(c, V, T):
        c.roteiro("um_ano", [V, T], (0.0, 4.2), pula=3); c._corte = c.t
        V.arms(c.t - 0.3, "relax", 0.3); c.espera(0.1)
        a, b = c.diz(cam=(0.35, 3.8), reage=False); T.face(a + 0.4, "happy"); T.face(b - 1.0, "joy"); V.look(a, gx=0.7, gy=0.5)
        a, b = c.diz(cam=None, cara="smug", gesto="shrug", reage=False)
        K = c.S.prop("caderno", 0, 0, z=1.6, scale=1.4, visible=0.0); K.attach(-1, V, "l", dy=-0.05 * c.u, blend=0); K.key(b, 0, visible=1.0)
        V.pose(b, 0.3, ls=45, le=70, rs=50, re=70, hand_l="grip", hand_r="grip"); V.look(b + 0.2, gx=0.3, gy=0.8, head=8)
        a, b = c.diz(cam=(0.0, 4.4), reage=False); c.nota(a + 0.7, b + 0.9, "Ano 1", "Reflexo")
        for i in range(5):
            V.pose(a + 0.6 + i * 0.22, 0.1, rs=55 if i % 2 else 48)
        return c.fecha_cena(1.0, abre=False)
    return PV.um_ano(k, mais)


def build_mae(k=1.0):
    c = Treino("ep5_04_mae", "casa_avo", 2, "A mãe desconfia", k)
    S, u = c.S, c.u
    M = c.ator("mae", 0.75, -1, 1.2, cara="worried"); V = c.ator("vo", -0.6, 1, 1.0, cara="grin")
    T = c.ator("tiao_um", -1.75, 1, 1.5, cara="happy", voz="bebê"); c.senta(T, -1, 0.01)
    # o saco de pancada disfarçado de almofada, com laço
    ang = [0.0]

    def saco(cv, t):
        cv.save(); cv.translate(c.x(2.15), c.fl - 2.5 * u); cv.rotate(2.5 * math.sin(t * 1.8))
        cv.drawLine(0, 0, 0, 1.0 * u, P_line(0.05 * u)); cv.drawLine(0, 0, 0, 1.0 * u, P_line(0.022 * u, "#C9C3C8"))
        r = skia.Rect.MakeLTRB(-0.24 * u, 1.0 * u, 0.24 * u, 2.05 * u); p = skia.Path(); p.addRoundRect(r, 0.12 * u, 0.12 * u); filled(cv, p, "#F4A7B9", 1, outline=0.05 * u)
        cv.save(); cv.clipPath(p, doAntiAlias=True)
        for i in range(4):
            for j in range(3):
                cv.drawCircle((-0.16 + 0.16 * j + 0.08 * (i % 2)) * u, (1.15 + 0.26 * i) * u, 0.035 * u, P_fill("#FFF6DC"))
        cv.restore()
        for sx in (-1, 1):
            q = skia.Path(); q.moveTo(0, 1.02 * u); q.lineTo(sx * 0.2 * u, 0.9 * u); q.lineTo(sx * 0.2 * u, 1.13 * u); q.close(); cv.drawPath(q, P_line(0.045 * u)); cv.drawPath(q, P_fill("#E2433C"))
        cv.restore()
    S.custom(saco, z=0.9)
    c.roteiro("mae_desconfia", [M, V], (0.2, 5.4)); c.cam(0.2, 5.4, t=0, zoom=0.93); c._corte = 0
    c.espera(0.4)
    a, b = c.diz(cam=None, cara="worried", gesto="offer")
    a, b = c.diz(cam=(-0.5, 3.6), cara="surprised", gesto=None); V.face(a + 0.9, "smug"); V.arms(a + 1.2, "shrug", 0.3); V.look(a + 0.9, gx=-0.7, gy=-0.4); V.arms(b, "relax", 0.3)
    a, b = c.diz(cam=(-0.1, 5.0), cara="annoyed", gesto="point_up"); V.look(a + 0.5, gx=0.2, gy=-0.9)
    a, b = c.diz(cam=(-0.5, 3.6), cara="grin", gesto="shrug")
    a, b = c.diz(cam=(1.0, 4.6), cara="annoyed", gesto=None); M.turn(a - 0.1, 1); M.arms(a, "point", 0.25); M.arms(b + 0.1, "relax", 0.3); M.turn(b + 0.1, -1)
    a, b = c.diz(cam=(-0.5, 3.7), cara="smug", gesto="offer"); V.face(b - 0.7, "grin")
    a, b = c.diz(cam=(0.1, 5.4), reage=False); M.face(a, "worried"); M.look(a + 1.3, gx=0.8, gy=0.7, head=5); T.face(a + 1.6, "joy")
    for i in range(5):
        T.pose(a + 1.7 + i * 0.3, 0.14, "out", lift=0.05 * u); T.pose(a + 1.85 + i * 0.3, 0.14, "in", lift=0)
    M.face(a + 2.4, "happy"); V.face(a + 2.4, "joy")
    return c.fecha_cena(0.7)


def build_reflexo(k=1.0):
    c = Treino("ep5_05_reflexo", "ringue_avo", 4, "3 anos", k)
    S, u = c.S, c.u
    V = c.ator("vo", -1.0, 1, 1.0, cara="determined", rs=16, re=16, ls=30, le=95, hand_l="luva_azul")
    T = c.tiao(3, 0.95, -1, 1.1, "determined", rs=45, re=70, ls=40, le=70)
    c.roteiro("reflexo", [V, T], (0.0, 4.5)); c.cam(0.0, 4.5, t=0, zoom=0.92); c._corte = 0
    c.idade("3 ANOS", 0.3)
    bs = [S.prop("bolinha", 0, 0, z=1.6, visible=0.0) for _ in range(9)]
    for q in bs:
        q.attach(-1, V, "r", blend=0)

    def lanca(i, t, lado, **p):
        bs[i].key(t - 0.35, 0, visible=1.0); T.pose(t + 0.05, 0.14, "out", **p); f = c.joga(V, T, bs[i], t, lado, 0.34); T.face(f, "grin")
        bs[i].key(f + 0.45, 0, visible=0.0); return f
    a, b = c.diz(cam=None, reage=False)
    for i, (d, l, p) in enumerate(((0.9, "r", dict(rs=100, re=6)), (1.7, "l", dict(ls=58, le=8)), (2.5, "r", dict(rs=70, re=20)), (3.3, "l", dict(ls=110, le=8)))):
        if a + d < b + 0.3:
            lanca(i, a + d, l, **p); n = i
    c.t = max(c.t, a + 3.9)
    a, b = c.diz(cam=None, gesto=None, reage=False); f = lanca(5, a + 0.5, "r", rs=100, re=6)
    c.t = max(b, f)
    a, b = c.diz(cam=None, cara="grin", gesto=None, reage=False); T.pose(a, 0.2, "back", rs=118, re=6, ls=-118, le=-6)
    a, b = c.diz(cam=(0.0, 4.6), cara="smug", gesto=None, reage=False); T.turn(b - 0.3, 1); T.pose(b - 0.2, 0.2, rs=20, re=20, ls=-6, le=12); T.face(b, "happy"); T.look(b, gx=0.6, gy=-0.4)
    c.espera(0.25); T.pose(c.t + 0.05, 0.16, "out", ls=-62, le=-20)     # pega de costas
    bs[6].key(c.t - 0.3, 0, visible=1.0); f = c.joga(V, T, bs[6], c.t, "l", 0.36); S.sfx(f, "plim", 0.5); T.face(f, "grin"); V.face(f, "shock"); c.t = f + 0.5
    T.turn(c.t - 0.1, -1); T.pose(c.t, 0.2, ls=30, le=30); V.face(c.t, "happy"); bs[6].key(c.t - 0.1, 0, visible=0.0)
    a, b = c.diz(cam=(0.85, 3.0), cara="worried", gesto="offer")
    c.diz(cam=(-0.9, 3.4), cara="smug", gesto="shrug"); a, b = c.diz(cam=(0.1, 4.4), cara="joy", gesto="cheer"); T.jump(a, h=0.18)
    a, b = c.diz(cam=(0.0, 4.6), reage=False); V.pose(b - 0.9, 0.3, rs=30, re=135); V.face(b - 1.0, "grin"); V.look(b - 0.9, gx=0, gy=0)
    return c.fecha_cena(0.5)


def cortina(c, x, w, abre, z=1.7):
    u = c.u

    def draw(cv, t):
        k = 1.0 if t < abre else max(0.32, 1 - (t - abre) / 0.35 * 0.68)
        x0 = c.x(x) - w * u / 2; L = w * u * k; y0, y1 = c.fl - 2.25 * u, c.fl - 0.02 * u + 0.05 * u
        p = skia.Path(); p.moveTo(x0, y0); n = 7
        p.lineTo(x0 + L, y0); p.lineTo(x0 + L, y1)
        for i in range(n, 0, -1):
            p.quadTo(x0 + L * (i - 0.5) / n, y1 + 0.06 * u, x0 + L * (i - 1) / n, y1)
        p.close(); cv.drawPath(p, P_line(0.05 * u)); cv.drawPath(p, P_fill("#E2574C"))
        for i in range(n):
            if i % 2:
                cv.drawRect(skia.Rect.MakeLTRB(x0 + L * i / n, y0, x0 + L * (i + 1) / n, y1), P_fill("#FFF0D8"))
            cv.drawLine(x0 + L * i / n, y0, x0 + L * i / n, y1, P_line(0.012 * u, "#A53A34"))
        cv.drawLine(x0 - 0.12 * u, y0, x0 + w * u + 0.12 * u, y0, P_line(0.075 * u)); cv.drawLine(x0 - 0.12 * u, y0, x0 + w * u + 0.12 * u, y0, P_line(0.045 * u, "#7A4526"))
    c.S.custom(draw, z=z)


def build_esconde(k=1.0):
    c = Treino("ep5_06_esconde", "casa_avo", 1, "4 anos", k)
    S, u = c.S, c.u
    T = c.tiao(4, -0.35, 1, 1.9, "happy"); B = c.bia(4, -2.05, 1, 1.2, "smug")
    # a avó atrás da poltrona: só aparece o que passa por cima do encosto
    kk = c.st.ppm_at(1.55) / u; ox, oy = c.st.at(1.55, 0.0, 1.55)
    V = c.ator("vo", 0, -1, 0.2, cara="smug", scale=kk); V.pose(-2, 0, x=ox, y=oy + 0.30 * u); des = V.rig.draw
    px0, py0 = c.st.at(1.055, 1.375, 1.2); px1, py1 = c.st.at(2.045, 0.0, 1.2)
    fora = skia.Path(); fora.addRect(skia.Rect.MakeWH(c.st.W, c.st.H)); r = skia.Path(); r.addRoundRect(skia.Rect.MakeLTRB(px0, py0, px1, py1 + u), 0.13 * u, 0.13 * u)
    vis = skia.Op(fora, r, skia.kDifference_PathOp)

    def so_em_cima(cv, p, shadow_y=None, held=None):
        cv.save(); cv.clipPath(vis, doAntiAlias=True); des(cv, p, None, held); cv.restore()
    V.rig.draw = so_em_cima
    abre = [1e9]
    c.roteiro("esconde", [T, B, V], (-0.1, 6.0)); c.cam(0.0, 5.7, t=0, zoom=0.95); c._corte = 99
    c.idade("4 ANOS", 0.3); inscreva(S, 0.9)
    T.arms(0, "ears", 0.01, rs=140, ls=140); T.pose(0, 0, lid=1.0)
    a, b = c.diz(cam=None, reage=False); T.pose(a + 1.8, 0.2, lid=0.0); T.arms(a + 1.8, "relax", 0.3); T.turn(a + 2.4, -1); T.turn(a + 3.2, 1)
    a, b = c.diz(cam=None, cara="surprised", gesto=None, reage=False)
    a, b = c.diz(cam=None, gesto=None, reage=False); T.pose(b - 0.8, 0.2, lid=1.0); S.sfx(a, "tik", 0.3); S.sfx(b, "pop", 0.35)
    T.arms(b - 0.4, "think", 0.3); c.t = max(b + 0.3, 11.4)
    T.pose(c.t, 0.1, lid=0.0); T.turn(c.t, -1)
    a, b = c.diz(cam=(-1.0, 4.7), cara="grin", gesto="point", reage=False); f = T.walk(b - 0.2, c.x(-1.15), 1.6)
    abre[0] = f + 0.1; cortina(c, -2.1, 0.95, abre[0]); S.sfx(f + 0.1, "zip", 0.5); T.face(f + 0.3, "shock"); T.arms(f, "relax", 0.2); B.arms(f + 0.4, "offer", 0.3); c.t = f + 0.45
    c.diz(cam=None, cara="grin", gesto=None, reage=False)
    a, b = c.diz(cam=(0.2, 5.4), gesto=None, reage=False); T.turn(a + 0.2, 1); T.face(a + 0.5, "worried"); T.pose(b, 0.2, lid=1.0); B.look(a, gx=0.7)
    c.espera(0.5); S.sfx(c.t, "creak", 0.7); S.sfx(c.t + 0.25, "tok", 0.7); V.pose(c.t, 0.15, lift=0.05 * u); V.pose(c.t + 0.3, 0.2, lift=0); V.face(c.t, "shock"); c.t += 0.6; T.pose(c.t, 0.1, lid=0)
    a, b = c.diz(cam=(0.4, 4.9), cara="grin", gesto=None, reage=False); T.walk(a + 0.8, c.x(0.62), 1.7); T.arms(b - 1.2, "point", 0.25); V.pose(b - 0.5, 0.3, "back", lift=0.6 * u); V.face(b - 0.5, "surprised")
    a, b = c.diz(cam=(1.1, 3.9), cara="annoyed", gesto=None, reage=False); T.face(a, "joy"); T.arms(a, "cheer", 0.2); T.jump(a + 0.2, h=0.15); T.arms(b, "relax", 0.3)
    a, b = c.diz(cam=(0.2, 5.4), reage=False); c.nota(a + 0.3, b + 0.9, "Ano 4", "Ouvido"); V.face(b - 1.2, "grin"); V.pose(b - 0.8, 0.3, lean=5)
    return c.fecha_cena(1.0)


CORES_L = ("#E2574C", "#3E7FD0", "#FFC94A", "#3FB8AC", "#8A5BC0", "#F08AA0")


def livros(c, T, cai=(), some=1e9, n=5):
    """pilha de livros na cabeça; cai: instantes em que ela despenca e volta"""
    u = c.u

    def draw(cv, t):
        if t >= some:
            return
        p = c.S._actor_pose(T, t); x, y = T.rig.head_world(p); R = T.rig.head_radius_px(p); f = 1 if p["facing"] >= 0 else -1
        q = [t - z for z in cai if 0 <= t - z < 0.95]
        for i in range(n):
            w, h = (0.21 - 0.012 * (i % 3)) * u, 0.062 * u; bx = x + (0.012 * (i % 2) + 0.008 * i * math.sin(t * 5)) * u; by = y - R * 1.0 - h * (i + 0.5); rot = 1.5 * math.sin(t * 5 + i)
            if q:
                d = q[0]; vx = (-1 if i % 2 else 1) * (0.35 + 0.16 * i); bx += vx * d * u; by = min(c.fl - 0.03 * u, by + (-0.9 * d + 5.2 * d * d) * u); rot += 260 * d * (1 if i % 2 else -1) * (by < c.fl - 0.04 * u)
            cv.save(); cv.translate(bx, by); cv.rotate(rot)
            r = skia.Rect.MakeLTRB(-w, -h / 2, w, h / 2); cv.drawRoundRect(r, 6, 6, P_line(0.036 * u)); cv.drawRoundRect(r, 6, 6, P_fill(CORES_L[i % 6]))
            cv.drawRect(skia.Rect.MakeLTRB(w * 0.72, -h / 2 + 3, w - 2, h / 2 - 3), P_fill("#FFF8E6")); cv.restore()
    c.S.custom(draw, z=T.z + 0.02)
    for z in cai:
        for j in range(3):
            c.S.sfx(z + 0.42 + j * 0.07, "tok", 0.4)


def build_equilibrio(k=1.0):
    c = Treino("ep5_07_equilibrio", "casa_avo", 3, "5 anos", k)
    S, u = c.S, c.u
    V = c.ator("vo", 0.75, -1, 1.0, cara="smug"); T = c.tiao(5, -1.45, 1, 1.5, "happy"); B = c.bia(5, 2.1, -1, 0.9, "happy", visible=0.0)
    c.roteiro("equilibrio", [V, T, B], (-0.2, 5.2)); c.cam(-0.2, 5.2, t=0, zoom=0.94); c._corte = 0
    c.idade("5 ANOS", 0.3)
    c.diz(cam=None); a, b = c.diz(cam=None, gesto="point")
    mostra = b + 0.05
    a, b = c.diz(cam=(-1.0, 3.8), cara="worried", gesto="shrug"); c.diz(cam=(0.4, 3.7), cara="smug", gesto="shrug")
    cai = []; ini = c.t; S.sfx(ini, "tok", 0.5)
    T.pose(ini, 0.3, ls=-82, le=-4, rs=82, re=4)
    a, b = c.diz(cam=(-1.0, 3.8), cara="scared", gesto=None); T.look(a, gx=0.2, gy=-0.9)
    a, b = c.diz(cam=(-0.4, 5.0), gesto="offer", cara="happy", reage=False); T.look(a + 0.8, gx=0.7, gy=0, head=0); T.face(a + 1, "determined")
    T.walk(a + 1.2, c.x(-0.9), 0.35)
    a, b = c.diz(cam=(-0.5, 4.8), reage=False)
    for i in range(3):                       # tombos em sequência
        z = a + 0.2 + i * 0.95; cai.append(z); T.face(z, "shock"); T.pose(z, 0.12, "out", tilt=7 if i % 2 else -7); T.pose(z + 0.3, 0.3, tilt=0); T.face(z + 0.6, "determined"); V.face(z, "worried"); V.face(z + 0.5, "happy")
    c.t = max(b, cai[-1] + 1.3); f = T.walk(cai[-1] + 1.0, c.x(0.1), 0.75); c.t = max(c.t, f)
    fim = [1e9]
    a, b = c.diz(cam=(0.1, 4.6), cara="joy", gesto=None); T.jump(b - 0.8, h=0.1); S.sfx(a, "plim", 0.6); V.face(a, "joy"); V.arms(a, "cheer", 0.25); V.arms(b, "relax", 0.3)
    a, b = c.diz(cam=(0.5, 3.9), cara="smug", gesto="point"); T.face(b - 0.8, "shock"); V.face(b - 0.7, "grin")
    livros(c, T, cai, 1e9); L0 = S.items[-1]; dr = L0.fn if hasattr(L0, "fn") else None
    if dr:
        L0.fn = lambda cv, t: dr(cv, t) if t >= ini else None
    B.key(b, 0, visible=1.0); B.pose(b, 0, x=c.x(2.75)); f = B.walk(b, c.x(1.85), 1.6); V.turn(f - 0.3, 1); c.t = f
    a, b = c.diz(cam=(0.95, 4.4), cara="smug", gesto="offer", reage=False)
    a, b = c.diz(cam=None, cara="shock", gesto=None, reage=False); V.face(a + 0.8, "grin"); V.arms(a + 0.8, "shrug", 0.3); V.arms(b, "relax", 0.3)
    a, b = c.diz(cam=(0.95, 4.6), reage=False); B.look(a, gx=0, gy=0); B.face(b - 1.4, "smug"); B.arms(b - 1.4, "think", 0.3); c.nota(b - 1.2, b + 1.2, "Ano 5", "Equilíbrio")
    return c.fecha_cena(1.3)


def build_corrida(k=1.0):
    c = Treino("ep5_08_corrida", "pista_avo", 4, "6 anos", k)
    S, u = c.S, c.u
    V = c.ator("vo", 0.9, -1, 1.0, cara="happy"); T = c.tiao(6, -0.6, 1, 1.6, "happy")
    c.roteiro("corrida", [V, T], (0.0, 5.6)); c.cam(0.0, 5.6, t=0, zoom=0.93); c._corte = 0
    c.idade("6 ANOS", 0.3); trechos = []

    def corre(t, x0, x1, v=9):
        T.pose(t - 0.03, 0.02, facing=1.0 if x1 > x0 else -1.0, lean=14); f = T.walk(t, c.x(x1), speed=v, face=False); S.sfx(t, "whoosh_up", 0.4); S.sfx(t, "patter", 0.35); trechos.append((t, x0, x1, v)); q = t
        while q < f:
            T.pose(q, 0.07, rs=-45, re=95, ls=45, le=95); T.pose(q + 0.08, 0.07, rs=45, ls=-45); q += 0.16
        T.pose(f, 0.2, lean=0, rs=10, re=20, ls=-6, le=12); V.look(t + 0.1, gx=0.8 if x1 < 0.9 else -0.8); return f

    def poeira(cv, t):
        for t0, x0, x1, vel in trechos:
            v = vel * 0.8 * (1 if x1 > x0 else -1); dur = abs(x1 - x0) / abs(v)
            for j in range(int(dur / 0.02)):
                d = t - t0 - j * 0.02
                if 0 <= d < 0.55:
                    q = d / 0.55; g = (j * 37 % 11) / 11
                    cv.drawCircle(c.x(x0 + v * j * 0.02), c.fl - (0.02 + (0.08 + 0.16 * g) * q) * u, (0.04 + (0.07 + 0.09 * g) * q) * u, P_fill("#FFE6CF", int(150 * (1 - q))))
    S.custom(poeira, z=1.5)
    c.diz(cam=None); c.diz(cam=(0.1, 4.6), gesto="point"); a, b = c.diz(cam=(0.1, 4.4), cara="bored", gesto="offer"); V.pose(b, 0.2, rs=45, re=125); V.face(b, "surprised"); V.pose(b + 0.5, 0.3, rs=10, re=14); c.espera(0.6)
    a, b = c.diz(cam=(0.0, 5.8), cara="shout", gesto="point", reage=False); f = corre(a + 1.5, -0.6, -4.2)
    c.t = max(b, f) - 0.2; T.pose(f + 0.05, 0, facing=1.0)
    H1 = S.prop("chinelo", 0, 0, z=1.7, visible=0.0, scale=1.2); H1.attach(-1, T, "r", blend=0); H1.key(f + 0.05, 0, visible=1.0)
    a, b = c.diz(cam=None, cara="shout", gesto=None, reage=False); f = corre(b - 0.3, -4.2, 0.1); T.pose(f, 0.25, rs=70, re=20, hand_r="grip"); c.t = f + 0.1
    c.diz(cam=(0.4, 4.2), cara="grin", gesto=None); c.diz(cam=None, cara="smug", gesto="think"); c.diz(cam=(0.3, 4.0), cara="annoyed", gesto=None)
    a, b = c.diz(cam=(0.0, 5.8), cara="grin", gesto="point", reage=False); f = corre(b - 0.4, 0.1, -4.2); H1.key(f, 0, visible=0.0); c.t = max(b, f)
    # monta a pilha de coisas que ele traz: pão, jornal... e o carteiro
    a, b = c.diz(cam=(0.0, 5.8), reage=False); itens = ("chinelo", "pao", "book"); x = -4.2; t = a
    for i, it in enumerate(itens):
        q = S.prop(it, 0, 0, z=1.7, visible=0.0, scale=1.1); q.attach(-1, T, "r", blend=0); t = a + 0.15 + i * 0.95
        q.key(t, 0, visible=1.0); f = corre(t, -4.2, 0.1, 14); q.attach(f + 0.02, V, "r", blend=0.08); q.key(f + 0.4, 0, visible=0.0); V.arms(f - 0.1, "offer", 0.12); V.face(f, "joy")
        corre(f + 0.1, 0.1, -4.2, 14)
    N = c.ator("davi", -4.6, 1, 1.5, cara="shock", scale=1.35, voz="carteiro", ls=150, le=40, rs=205, re=-35); N.rig.s = dict(N.rig.s, top="#3E7FD0", bottom="#FFC94A", hair="#8A5230")
    t = a + 0.15 + 3 * 0.95; T.pose(t - 0.05, 0.02, rs=80, re=5); f = corre(t, -4.2, -0.05, 9); T.pose(t, 0.1, rs=80, re=5)
    N.pose(t, f - t, "sine", x=c.x(-0.75)); c.t = max(c.t, f + 0.2); T.face(f, "grin"); V.face(f, "shock"); S.sfx(f, "toim", 0.5); T.turn(f + 0.1, 1)
    a, b = c.diz(cam=(0.0, 5.4), reage=False); c.nota(a + 0.3, b + 0.9, "Ano 6", "Velocidade"); V.face(a + 0.2, "joy"); N.face(a + 1, "worried"); N.arms(a + 0.5, "shrug", 0.4)
    return c.fecha_cena(1.0)


def build_almofada(k=1.0):
    c = Treino("ep5_09_almofada", "ringue_avo", 6, "7 anos", k)
    S, u = c.S, c.u
    V = c.ator("vo", -1.35, 1, 1.0, cara="happy"); T = c.tiao(7, -0.1, 1, 1.5, "happy"); B = c.bia(7, 2.35, -1, 1.2, "happy", visible=0.0)
    soco = []; voa = [1e9]

    def saco(cv, t):
        X = c.x(0.95); a = 1.5 * math.sin(t * 1.8)
        for z in soco:
            if t >= z:
                a -= 22 * math.exp(-2.4 * (t - z)) * math.sin(7 * (t - z))
        d = t - voa[0]
        cv.save(); cv.translate(X, c.fl - 2.7 * u); cv.rotate(max(-34, min(34, a)))
        cv.drawLine(0, 0, 0, 1.45 * u, P_line(0.05 * u)); cv.drawLine(0, 0, 0, 1.45 * u, P_line(0.022 * u, "#C9C3C8"))
        if d > 0:
            cv.translate(1.2 * d * u, -1.6 * d * u); cv.rotate(200 * d)
        r = skia.Rect.MakeLTRB(-0.23 * u, 1.45 * u, 0.23 * u, 2.4 * u); p = skia.Path(); p.addRoundRect(r, 0.12 * u, 0.12 * u); filled(cv, p, "#F4A7B9", 1, outline=0.05 * u)
        for i in range(4):
            for j in range(2):
                cv.drawCircle((-0.09 + 0.17 * j + 0.05 * (i % 2)) * u, (1.6 + 0.23 * i) * u, 0.033 * u, P_fill("#FFF6DC"))
        for sx in (-1, 1):
            q = skia.Path(); q.moveTo(0, 1.47 * u); q.lineTo(sx * 0.18 * u, 1.36 * u); q.lineTo(sx * 0.18 * u, 1.58 * u); q.close(); cv.drawPath(q, P_line(0.045 * u)); cv.drawPath(q, P_fill("#E2433C"))
        cv.restore()
        for z in soco:                       # poeirinha
            e = t - z
            if 0 <= e < 0.6:
                for i in range(6):
                    an = i * 1.05 + z; cv.drawCircle(X - 0.1 * u + math.cos(an) * 0.5 * e * u, c.fl - 0.85 * u + math.sin(an) * 0.45 * e * u, (0.05 + 0.09 * e) * u, P_fill("#EADBC4", int(170 * (1 - e / 0.6))))
    S.custom(saco, z=1.2)

    def bate(t, lado="r", v=0.6):
        s = lado; T.pose(t - 0.12, 0.1, **{s + "s": -20, s + "e": 110}); T.pose(t - 0.02, 0.07, "out", lean=9, **{s + "s": 88, s + "e": 4}); T.pose(t + 0.1, 0.18, lean=0, **{s + "s": 35, s + "e": 105}); soco.append(t); S.sfx(t, "fof", v); S.sfx(t, "slap", v * 0.5)
    c.roteiro("almofada", [V, T, B], (-0.1, 5.0)); c.cam(-0.1, 5.0, t=0, zoom=0.94); c._corte = 0; c.idade("7 ANOS", 0.3)
    c.diz(cam=None); c.diz(cam=None, gesto="point"); a = c.t
    T.pose(a - 0.1, 0.25, "back", ls=30, le=110, rs=35, re=105, hand_l="luva", hand_r="luva"); S.sfx(a, "pop", 0.4)
    c.diz(cam=(-0.2, 3.9), cara="worried", gesto=None); c.diz(cam=None, cara="smug", gesto="shrug")
    a, b = c.diz(cam=(0.0, 4.4), gesto=None, reage=False); bate(b + 0.1, "r", 0.3); c.t = b + 0.5
    a, b = c.diz(cam=(-0.1, 4.8), cara="determined", gesto="fists", reage=False)
    T.face(a, "determined"); bate(a + 0.7, "r"); bate(a + 1.5, "l"); bate(b + 0.1, "r", 0.8); c.t = b + 0.4
    a, b = c.diz(cam=(0.0, 4.4), cara="bored", gesto=None, reage=False); T.turn(a, -1); T.turn(b, 1)
    a, b = c.diz(cam=(-0.1, 4.8), cara="smug", gesto=None, reage=False)
    t = b - 1.4; i = 0; T.face(t, "grit")
    while t < b + 1.5:
        bate(t, "lr"[i % 2], 0.7); t += 0.27; i += 1
    voa[0] = t; soco.append(t); bate(t, "r", 1.0); S.sfx(t, "boom", 0.6); S.sfx(t + 0.05, "whoosh_up", 0.6); c.t = t + 0.5; T.face(t + 0.1, "shock")
    B.key(c.t - 0.2, 0, visible=1.0); B.look(c.t, gx=-0.4, gy=-0.9); B.face(c.t, "shock"); V.look(t, gx=0.5, gy=-0.9); T.look(t + 0.1, gx=0.4, gy=-0.9)
    a, b = c.diz(cam=(0.3, 5.4), cara="shock", gesto="point_up", reage=False)
    a, b = c.diz(cam=(-0.7, 4.0), cara="grin", gesto="offer", reage=False); S.sfx(b + 0.1, "thud", 0.7)
    a, b = c.diz(cam=(0.1, 5.4), reage=False); c.nota(a + 0.6, b + 0.7, "Ano 7", "Coordenação"); T.arms(a, "cheer", 0.3); T.pose(a, 0.1, hand_l="luva", hand_r="luva"); T.face(a, "joy")
    return c.fecha_cena(0.9)
