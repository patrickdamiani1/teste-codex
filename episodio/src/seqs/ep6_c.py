"""EP06 · o último presente, a manhã de Natal e o recado."""
import math
import skia
from scene import W, H, FONT
from rig import C, P_fill, P_line, filled, rrect_path, ellipse_path, capsule, OUT, INN
from seqs.ep2_a import _texto
from seqs.ep6_base import Natal, Ceu, caixa, radio, notas, sininho, biscoito, LARX, LARD
from seqs.ep6_fabrica import _solto
from seqs.inscreva import inscreva
from natal import Treno, neve, lua, saco, presente, brilho, laco, M

GRANDE = caixa(44, 36, "#8E6BD0", "#FFC94A")


def etiqueta(cv, t):
    """a caixa grande, com a etiqueta do Tião"""
    GRANDE(cv, t); cv.save(); cv.translate(-12, -11); cv.rotate(-7); filled(cv, rrect_path(-9, -5, 9, 5, 1.5), "#FFFDF5", 1, outline=INN + 0.6, band=False)
    f = skia.Font(FONT, 7); f.setEmbolden(True); w = f.measureText("Tião"); cv.drawString("Tião", -w / 2, 2.4, f, P_fill("#321A38")); cv.restore()


def _troca(S, i, ini=-1e9, fim=1e9):
    """o objeto i só aparece entre ini e fim"""
    it = S.items[i]; f = it.fn; it.fn = lambda cv, t: f(cv, t) if ini <= t < fim else None


SEGURA = dict(rs=58, re=22, ls=68, le=10, hand_l="grip", hand_r="grip")


def build_carta(k=1.0):
    c = Natal("ep6_20_carta", "telhado_neve", "O último presente", k, ceu=True); S, u = c.S, c.u; neve(S, 140, 10, 7); lua(c, -0.2, 3.7, 0.45); S.suave = (0, 1e9); S.keep_feet = False
    R = Treno(c, lambda t: (c.x(-2.0), c.fl + 0.06 * u, 0), gente=(("noel", 0.1),), z=0.9, scale=0.95, correndo=0.0, renas=0, cheio=0.0); N = R.g["noel"]; N.face(-1, "happy")
    T = c.tiao(0.75, -1, 1.3, "happy", gorro=1.0); c.no_chao(lambda cv, t: saco(cv, 0, 0, 0.0), 1.65, z=1.2)
    c.roteiro("carta", [T], (-0.4, 5.6), "terno"); c.el["noel"] = N; c._corte = 1e9; c._cam = None

    def plano(t, x, l, alt, ate):
        S.cut(max(0, t), c.x(x), c.fl - alt * u, l * u); S.move(max(0, t) + 0.05, ate - max(0, t) - 0.1, c.x(x), c.fl - alt * u, l * 0.95 * u, ease="lin")
    c.espera(0.25); a, b = c.diz(cam=None, cara="happy", gesto=None, reage=False); T.look(a, gx=0.7, gy=0.1)
    a, b = c.diz(cam=None, cara="happy", gesto=None, reage=False); m = a + 1.0; T.turn(a, 1); T.pose(a + 0.2, 0.4, lean=22, rs=50, re=5, ls=55, le=5); c.na_mao(T, etiqueta, m, 1e9, lado="2", dy=0.30); S.sfx(m, "pop", 0.4); T.pose(m + 0.1, 0.35, "back", lean=0, **SEGURA); T.face(m + 0.4, "surprised"); T.turn(m + 0.5, -1)
    a, b = c.diz(cam=None, cara="happy", gesto=None, reage=False); plano(0, -0.5, 6.9, 1.6, a - 0.1); plano(a - 0.1, -0.55, 6.5, 1.48, b + 9)
    a, b = c.diz(cam=None, cara="worried", gesto=None, reage=False); T.look(a + 0.4, gx=0.5, gy=0.7, head=8); N.face(b - 0.8, "surprised")
    a, b = c.diz(cam=None, cara="surprised", gesto=None, reage=False); T.look(a, gx=0.7, gy=0, head=0); m = a + (b - a) * 0.35; N.face(m, "sad"); N.look(m, gx=0.3, gy=0.6, head=6)
    c.diz(cam=None, cara="worried", gesto=None, reage=False); a, b = c.diz(cam=None, cara="sad", gesto=None, reage=False); N.look(a, gx=0.8, gy=-0.6, head=-5); T.face(a + 0.4, "sad")
    a, b = c.diz(cam=None, reage=False); plano(a - 0.1, 1.25, 4.0, 0.95, b + 4); T.look(a + 0.2, gx=0.4, gy=0.8, head=10); T.pose(a + 1.4, 0.3, squash=0.97)
    a, b = c.diz(cam=None, reage=False); T.pose(a, 1.0, lagrima=0.35); T.pose(b - 0.6, 0.12, lid=1.0); T.pose(b, 0.2, lid=0.0); T.face(b, "determined"); T.look(b, gx=0.7, gy=0, head=0); T.pose(b + 0.2, 0.4, lagrima=0.0)
    return c.fecha_cena(0.9, abre=False)


def build_davi(k=1.0):
    c = Natal("ep6_21_davi", "quarto_davi_natal", "A casa do Davi", k); S, u = c.S, c.u; c.neve_na_janela(-0.2, 0.7); S.suave = (0, 1e9)
    T = c.tiao(-4.3, 1, 1.4, "happy", gorro=1.0); T.pose(-1, 0, **SEGURA); c.na_mao(T, etiqueta, lado="2", dy=0.30); g = len(S.items) - 1; D = c.ator("davi", 1.35, -1, 1.2, cara="happy", lid=0.6); c.luz("#8E98E0", z=45, chaves=((0, 0.42), (6, 0.42), (9, 0.14)))
    c.roteiro("davi", [T, D], (-0.1, 5.8), "terno"); c.cam(-0.1, 6.2, t=0, zoom=0.93); c._corte = 0
    a, b = c.diz(cam=None, reage=False); f = T.walk(0.1, c.x(-0.75), 1.35); D.arms(a, "think", 0.2, rs=40, re=140); D.arms(b - 0.3, "relax", 0.3); D.pose(b, 0.3, lid=0.0); c.t = max(c.t, f)
    a, b = c.diz(cam=(0.4, 4.6), cara="surprised", gesto=None); T.face(a, "shock"); D.jump(a, h=0.1)
    a, b = c.diz(cam=(-0.3, 4.4), cara="happy", gesto=None); a, b = c.diz(cam=(0.8, 4.2), cara="sad", gesto=None); D.look(a, gx=0.4, gy=0.7, head=8); D.pose(a, 1.0, lagrima=0.4); T.face(a + 0.6, "sad")
    a, b = c.diz(cam=(-0.1, 4.6), cara="happy", gesto=None); D.look(a, gx=0.6, gy=-0.1, head=0); da = b - 0.3; T.walk(a + 0.2, c.x(-0.1), 1.0); T.pose(da, 0.25, rs=45, ls=52, lean=8); _troca(S, g, fim=da + 0.35)
    c.no_chao(etiqueta_nada, 0.62, t0=da + 0.35, z=1.25); S.items[-1].fn = (lambda f0: lambda cv, t: f0(cv, t) if t >= da + 0.35 else None)(_chao(c, 0.62)); S.sfx(da + 0.4, "tok", 0.4); T.pose(da + 0.5, 0.3, lean=0); T.arms(da + 0.5, "relax", 0.3); D.face(da + 0.3, "joy"); D.pose(da, 0.5, lagrima=0.0); D.jump(da + 0.5, h=0.16); D.arms(da + 0.5, "cheer", 0.25); D.arms(da + 1.5, "relax", 0.3)
    c.t = da + 1.3; a, b = c.diz(cam=(0.4, 4.8), cara="worried", gesto="offer"); T.face(a + 0.6, "surprised")
    a, b = c.diz(cam=(-0.1, 4.0), cara="happy", gesto=None); T.look(a, gx=0.2, gy=-0.3); T.face(b - 0.8, "joy")
    a, b = c.diz(cam=(0.6, 4.6), cara="joy", gesto="cheer"); D.jump(a, h=0.14); T.arms(b, "relax", 0.3)
    a, b = c.diz(cam=(-0.1, 5.4), cara="happy", gesto=None); T.arms(a, "cheer", 0.3, rs=140, re=25, ls=4, le=18); T.arms(b, "relax", 0.3); T.walk(b + 0.1, c.x(-3.0), 1.4); D.arms(b, "point_up", 0.3, hand_r="open")
    return c.fecha_cena(0.8)


def etiqueta_nada(cv, t):
    pass


def _chao(c, x):
    def d(cv, t):
        cv.save(); cv.translate(c.x(x), c.fl); cv.scale(M * c.u, M * c.u); etiqueta(cv, t); cv.restore()
    return d


def build_despedida(k=1.0):
    c = Natal("ep6_22_despedida", "vila_neve", "Feliz Natal", k, ceu=True); S, u = c.S, c.u; neve(S, 140, 10, 7); lua(c, 3.0, 4.6, 0.45); S.suave = (0, 1e9)
    N = c.ator("noel", -0.95, 1, 1.0, cara="happy"); c.curativo(N); T = c.tiao(0.75, -1, 1.2, "happy", gorro=1.0); c.no_chao(lambda cv, t: saco(cv, 0, 0, 0.0), 1.95, z=0.9)
    c.roteiro("despedida", [N, T], (0.0, 5.2), "terno"); c.cam(0.2, 5.0, t=0, zoom=0.94); c._corte = 0; c.espera(0.3)
    a, b = c.diz(cam=None, cara="surprised", gesto="offer"); a, b = c.diz(cam=(0.4, 4.4), cara="happy", gesto="shrug"); N.face(a + 0.8, "surprised")
    c.diz(cam=None, cara="worried", gesto=None); a, b = c.diz(cam=(0.4, 4.2), cara="happy", gesto=None); m = a + (b - a) * 0.4; T.face(m, "sad"); T.look(m, gx=0.4, gy=0.7, head=8); T.pose(m, 1.0, lagrima=0.5); T.face(b - 0.9, "happy"); T.look(b - 0.9, gx=0.5, gy=0, head=0)
    a, b = c.diz(cam=(0.3, 5.2), reage=False); T.turn(a, 1); T.look(a + 0.1, gx=0.4, gy=0.8, head=10); T.face(a, "sad"); N.look(a, gx=0.7, gy=0.2); N.face(a, "sad")
    a, b = c.diz(cam=(-0.4, 4.4), cara="happy", gesto="offer"); T.turn(a + 0.3, -1); T.look(a + 0.4, gx=0.6, gy=-0.1, head=0); T.face(a + 1.2, "surprised"); T.pose(b, 0.8, lagrima=0.0)
    a, b = c.diz(cam=(0.0, 4.8), cara="smug", gesto=None); N.pose(a - 0.2, 0.25, ls=-50, le=-30); q = a + 0.35; N.pose(q, 0.35, "back", rs=72, re=18); T.face(q + 0.3, "surprised")
    pega = b + 0.35

    def caixinha(cv, t):
        if t < q:
            return
        quem, lado = (N, "r") if t < pega else (T, "r")
        x, y = quem.rig.hand_world(S._actor_pose(quem, t), lado); f = 1 if quem is N else -1; e = min(1.0, (t - q) / 0.3)
        brilho(cv, x + 0.06 * f * u, y - 0.14 * u, 0.62 * u, t, e); cv.save(); cv.translate(x + 0.06 * f * u, y + 0.02 * u); cv.scale(M * u * e, M * u * e); presente(cv, 0, 0, 21, 17, "#3E7FD0", "#FFC94A"); cv.restore()
    S.custom(caixinha, z=1.3); S.sfx(q, "plim", 0.55); T.walk(b - 0.3, c.x(0.25), 1.2); T.pose(b, 0.35, rs=72, re=18, hand_r="grip"); N.arms(pega + 0.1, "relax", 0.4); T.face(pega, "joy"); c.t = pega + 0.4
    a, b = c.diz(cam=None, cara="joy", gesto=None); T.jump(a + 0.4, h=0.16); N.arms(a, "offer", 0.3, rs=130, re=20); N.arms(b, "relax", 0.3)
    a, b = c.diz(cam=(0.1, 4.6), cara="happy", gesto=None); N.look(b - 0.4, gx=0.6, gy=0)
    # ele parte: o trenó sobe e passa na frente da lua
    t0 = b + 0.7; c.cam(0.6, 8.2, t=t0 - 0.1, zoom=0.98); c._corte = 99; N.pose(t0 - 0.1, 0, visible=0.0); T.pose(t0 - 0.1, 0, x=c.x(-0.4), facing=1); T.look(t0, gx=0.6, gy=-0.8, head=-10); T.face(t0, "happy")
    T.pose(t0 + 0.6, 0.3, ls=-150, le=-15); T.pose(t0 + 1.0, 0.2, ls=-130, le=-30); T.pose(t0 + 1.3, 0.2, ls=-155, le=-10); T.pose(t0 + 1.6, 0.2, ls=-130, le=-30); T.pose(t0 + 1.9, 0.2, ls=-155, le=-10); it0 = len(S.items)
    cur = [q_ for q_ in S.items if getattr(q_, "z", 0) == 1.01 and hasattr(q_, "fn")][-1]; g1 = cur.fn; cur.fn = lambda cv, t: g1(cv, t) if t < t0 - 0.1 else None
    Treno(c, lambda t: (c.x(-6.5 + 3.6 * (t - t0)), c.fl - (2.05 + 0.3 * (t - t0)) * u, -7), gente=(("noel", 0.1),), z=-20, scale=0.55, cheio=0.0); _troca(S, it0, ini=t0 - 0.1); S.sfx(t0 + 0.2, "whoosh_up", 0.45); c.t = t0 + 3.0
    return c.fecha_cena(0.2, 0.5)


def _bilhete(c, t0, t1):
    """o bilhete na tela"""
    def draw(cv, t):
        if not t0 <= t < t1:
            return
        d = t - t0; k = (1 - math.exp(-10 * d) * math.cos(13 * d)) if t < t1 - 0.18 else (t1 - t) / 0.18
        cv.save(); cv.translate(W / 2, 142); cv.rotate(-2); cv.scale(k * 0.8, k * 0.8); r = skia.Rect.MakeLTRB(-520, -150, 520, 150)
        cv.drawRoundRect(r, 26, 26, P_line(22)); cv.drawRoundRect(r, 26, 26, P_fill("#FFF8E6")); cv.drawRoundRect(skia.Rect.MakeLTRB(-496, -126, 496, 126), 16, 16, P_line(5, "#E2433C"))
        f = skia.Font(FONT, 78); f.setEmbolden(True)
        for i, s in enumerate(("Para o meu", "melhor ajudante")):
            cv.drawString(s, -f.measureText(s) / 2, -20 + i * 92, f, P_fill("#321A38" if i == 0 else "#D9332E"))
        cv.restore()
    c.S.custom(draw, screen=True)


def build_manha(k=1.0):
    c = Natal("ep6_23_manha", "sala_natal_manha", "A manhã de Natal", k); S, u = c.S, c.u; S.fade_in = 0.5; c.neve_na_janela()
    T = c.tiao(-0.75, 1, 1.3, "happy", gorro=1.0, lid=1.0); c.baixa(T, -1, "senta", 0.01); B = c.ator("bia", 3.9, -1, 1.2, cara="joy", scale=0.9); D = c.ator("cida", 4.8, -1, 1.1, cara="happy")
    c.roteiro("manha", [T, B, D], (0.2, 5.8)); c.cam(0.1, 5.8, t=0, zoom=0.94); c._corte = 0; f = B.walk(0.1, c.x(0.3), 2.2); c.espera(0.5)
    a, b = c.diz(cam=None, cara="joy", gesto=None); B.pose(max(a, f), 0.25, rs=70, re=5); B.jump(a + 1.1, h=0.14); T.pose(b - 0.5, 0.15, lid=0.0); T.face(b - 0.5, "surprised"); c.baixa(T, b - 0.2, "pe", 0.5); B.arms(b, "relax", 0.3); D.walk(b - 1.4, c.x(1.55), 1.8)
    a, b = c.diz(cam=(0.5, 5.6), cara="happy", gesto="point", reage=False); D.turn(a, 1); m = a + (b - a) * 0.68; D.turn(m, -1); D.face(m, "worried"); D.arms(m, "think", 0.3); D.arms(b, "relax", 0.3); B.face(m + 0.3, "surprised")
    c.diz(cam=(-0.5, 4.0), cara="happy", gesto="shrug"); a, b = c.diz(cam=(0.6, 5.0), cara="surprised", gesto="offer")
    a, b = c.diz(cam=(-0.5, 4.2), cara="joy", gesto=None); T.arms(a, "cheer", 0.25); T.jump(a, h=0.16); m = a + (b - a) * 0.5; T.pose(m, 0.25, rs=88, re=0, ls=-88, le=0, hand_l="open", hand_r="open"); T.pose(m + 0.25, 0.2, lean=9); T.pose(m + 0.5, 0.2, lean=-9); T.pose(m + 0.8, 0.2, lean=0); T.arms(b, "relax", 0.3); B.face(m, "smug")
    a, b = c.diz(cam=(0.6, 5.0), cara="smug", gesto="shrug"); T.face(a + 1.0, "sad")
    a, b = c.diz(cam=(-0.1, 4.0), cara="surprised", gesto="point"); T.look(b - 0.6, gx=0.3, gy=0.7, head=6); T.face(b - 0.4, "surprised")
    cx = b + 0.05; c.na_mao(T, caixa(21, 17, "#3E7FD0", "#FFC94A"), cx, 1e9); g = len(S.items) - 1; T.pose(cx - 0.1, 0.25, rs=62, re=25, hand_r="grip"); S.sfx(cx, "pop", 0.4)
    a, b = c.diz(cam=(-0.4, 4.0), cara="joy", gesto=None); T.jump(a, h=0.14); ab = b + 0.3; _troca(S, g, fim=ab)

    def abre(cv, t):
        if t < ab:
            return
        x, y = T.rig.hand_world(S._actor_pose(T, t), "r"); brilho(cv, x + 0.05 * u, y + 0.1 * u, 0.62 * u, t, min(1, (t - ab) / 0.3) * 0.9); d = t - ab
        cv.save(); cv.translate(x + 0.03 * u, y - 0.03 * u); cv.scale(M * u * 1.15, M * u * 1.15); sininho(cv, 20 * math.exp(-1.3 * d) * math.sin(8 * d)); cv.restore()
    S.custom(abre, z=T.z + 0.03); S.sfx(ab, "sininho", 0.55); c.t = ab + 0.5; T.pose(ab, 0.3, rs=95, re=20)
    a, b = c.diz(cam=(-0.2, 4.0), cara="surprised", gesto=None)
    a, b = c.diz(cam=(-0.1, 4.9), cara="happy", gesto=None, reage=False); T.look(a, gx=0.4, gy=0.4); _bilhete(c, a - 0.15, b + 0.9); S.sfx(a - 0.15, "pop", 0.4); c.t = b + 1.1; T.look(b + 0.8, gx=0.5, gy=0)
    a, b = c.diz(cam=(0.5, 5.0), cara="surprised", gesto=None); a, b = c.diz(cam=(-0.4, 3.9), cara="smug", gesto=None); T.look(a, gx=0, gy=0)
    a, b = c.diz(cam=(0.5, 5.0), cara="shock", gesto=None); D.pose(a + 0.9, 0.3, rs=50, re=20, ls=-50, le=-20); T.face(b - 0.5, "joy"); B.face(b - 0.5, "shock"); D.arms(b, "relax", 0.3)
    return c.fecha_cena(0.8)


def _mesa(c, x, z=0.6):
    """mesa do almoço de Natal"""
    def d(cv, t):
        for sx in (-62, 62):
            cv.drawLine(sx, -44, sx, 0, P_line(10)); cv.drawLine(sx, -44, sx, 0, P_line(5.5, "#8A5230"))
        q = skia.Path(); q.moveTo(-74, -48); q.lineTo(74, -48); q.lineTo(76, -26)
        for i in range(8):
            q.quadTo(76 - 19 * i - 9.5, -20, 76 - 19 * (i + 1), -26)
        q.close(); filled(cv, q, "#FBF8F3", 1)
        for i in range(7):
            cv.drawCircle(-57 + i * 19, -34, 3, P_fill(("#E2433C", "#3FA06A")[i % 2]))
        filled(cv, ellipse_path(0, -49, 27, 5), "#C9D3E0", 1, outline=OUT - 0.6, band=False); filled(cv, ellipse_path(0, -59, 20, 12), "#D98A3F", 1)
        for sx in (-1, 1):
            capsule(cv, [(sx * 16, -57), (sx * 25, -64)], 7, "#D98A3F", 1); filled(cv, ellipse_path(sx * 28, -66.5, 3.6, 3.6), "#FFFDF5", 1, outline=OUT - 1, band=False)
        filled(cv, ellipse_path(-47, -51, 15, 5), "#4F8FD0", 1, outline=OUT - 0.6, band=False)
        for i in range(5):
            filled(cv, ellipse_path(-57 + i * 5, -56 - 2.5 * (i % 2), 4.2, 4), ("#E2433C", "#FFC94A", "#58B98A", "#8E6BD0", "#FF8F5A")[i], 1, outline=INN + 0.4, band=False)
        filled(cv, rrect_path(36, -66, 60, -49, 3), "#7A4526", 1); cv.drawRoundRect(skia.Rect.MakeLTRB(36, -67, 60, -61), 3, 3, P_fill("#FFFDF5")); filled(cv, ellipse_path(48, -69, 3, 3), "#E2433C", 1, outline=INN + 0.4, band=False)
    c.no_chao(d, x, z=z)


def build_almoco(k=1.0):
    c = Natal("ep6_24_almoco", "sala_natal_manha", "O almoço", k); S, u = c.S, c.u; c.neve_na_janela(); _mesa(c, -1.15, 0.6)
    T = c.tiao(-0.3, 1, 1.4, "happy", gorro=1.0); B = c.ator("bia", -2.35, 1, 0.9, cara="happy", scale=0.9); D = c.ator("cida", 0.85, 1, 1.2, cara="happy"); O = c.ator("nilo", 4.6, -1, 1.1, cara="worried", ls=28, le=58, rs=22, re=62, hand_l="grip", hand_r="grip"); V = c.ator("davi", 5.2, -1, 1.3, cara="joy", visible=0.0)
    c.na_mao(O, radio, lado="2", dy=0.10, k=1.05); notas(c, lambda t: ((lambda h: (h[0] - 0.3 * u, h[1] - 0.3 * u))(O.rig.hand_world(S._actor_pose(O, t), "r"))), 2.0, 1e9)
    c.roteiro("almoco", [T, B, D, O, V], (0.3, 6.6)); c.cam(0.5, 6.6, t=0, zoom=0.95); c._corte = 0; O.walk(0.0, c.x(2.35), 1.7); c.espera(0.7)
    a, b = c.diz(cam=None, cara="worried", gesto=None); T.look(a, gx=0.8, gy=0); T.face(a + 0.5, "joy"); T.jump(a + 0.6, h=0.14); a, b = c.diz(cam=(1.2, 5.6), cara="joy", gesto="offer"); O.face(a + 0.5, "joy")
    V.pose(b - 0.7, 0, visible=1.0); O.pose(b - 0.2, 0.5, "io", x=c.x(1.75)); D.pose(b - 0.2, 0.6, "io", x=c.x(0.55)); T.pose(b - 0.2, 0.5, "io", x=c.x(-0.45)); V.walk(b - 0.6, c.x(2.7), 2.4); V.pose(-1, 0, rs=58, re=22, ls=68, le=10, hand_l="grip", hand_r="grip"); c.na_mao(V, trem_brinquedo, lado="2", dy=0.05)
    a, b = c.diz(cam=(1.0, 6.4), cara="joy", gesto=None, reage=False); D.look(a, gx=0.7, gy=0.3); V.jump(a + 0.4, h=0.14)
    a, b = c.diz(cam=(0.3, 6.0), cara="joy", gesto="cheer", reage=False); T.jump(a, h=0.18); T.jump(a + 1.0, h=0.18)
    a, b = c.diz(cam=(0.3, 6.6), reage=False); T.arms(a, "relax", 0.3); O.face(a, "joy"); D.face(a, "joy"); B.face(a, "joy")
    # o sininho toca sozinho
    r = b + 0.5; giro = lambda t: 22 * math.sin((t - r) * 7) * math.exp(-0.5 * (t - r)) if t > r else 0.0

    def sino(cv, t):
        x, y = c.x(0.35 - 0.0), c.fl
        q = c.st.at(-1.62, 1.50, 1.0)
        if t > r:
            brilho(cv, q[0], q[1] + 0.1 * u, 0.5 * u, t, min(1, (t - r) / 0.3) * 0.9)
        cv.save(); cv.translate(q[0], q[1] - 0.02 * u); cv.scale(M * u * 0.95, M * u * 0.95); sininho(cv, giro(t)); cv.restore()
    S.custom(sino, z=0.2); S.sfx(r, "sininho", 0.6); S.sfx(r + 1.0, "sininho", 0.4); S.sfx(r + 2.2, "sininho", 0.3); c.t = r + 0.9
    a, b = c.diz(cam=(0.1, 5.8), cara="surprised", gesto="ears", reage=False); T.turn(a + 0.6, -1); T.look(a + 0.7, gx=0.5, gy=-0.4); T.arms(b, "relax", 0.3)
    a, b = c.diz(cam=(0.2, 5.8), cara="surprised", gesto="point_up", reage=False); w0 = a + 0.4; c.treno_na_janela(w0, 4.2); T.turn(a + 0.5, 1); T.look(a + 0.6, gx=0.3, gy=-0.8, head=-6); T.face(a + 0.8, "joy"); D.turn(a + 0.4, -1); D.look(a + 0.6, gx=0.5, gy=-0.6, head=-6); O.look(a + 0.6, gx=0.7, gy=-0.5); O.face(a + 0.7, "surprised"); V.look(a + 0.6, gx=0.6, gy=-0.6)
    a, b = c.diz(cam=None, cara="shock", gesto="ears", reage=False); D.jump(a, h=0.1); T.jump(b - 0.5, h=0.15); T.arms(b - 0.5, "cheer", 0.3); V.jump(b - 0.3, h=0.14)
    return c.fecha_cena(1.2)


def trem_brinquedo(cv, t):
    """trenzinho de brinquedo"""
    filled(cv, rrect_path(-22, -13, 22, -4, 3), "#E2433C", 1); filled(cv, rrect_path(-21, -29, -5, -12, 2), "#4F8FD0", 1); cv.drawRect(skia.Rect.MakeLTRB(-17, -25, -9, -18), P_fill("#FFF3C8")); filled(cv, rrect_path(8, -24, 14, -12, 1), "#FFC94A", 1, outline=OUT - 0.8)
    for x in (-14, 0, 14):
        filled(cv, ellipse_path(x, -2, 5, 5), "#4B4763", 1, outline=OUT - 0.8, band=False); cv.drawCircle(x, -2, 1.6, P_fill("#FFC94A"))


def build_recado(k=1.0):
    c = Natal("ep6_25_recado", "vila_neve", "O recado", k, ceu=True); S, u = c.S, c.u; S.fade_in = 0.4; neve(S, 150, 12, 12); lua(c, 2.6, 4.1, 0.42)
    T = c.tiao(-0.2, 1, 1.3, "happy", gorro=1.0); B = c.ator("bia", -1.45, 1, 1.1, cara="happy", scale=0.9); N = c.ator("noel", 1.35, -1, 1.0, cara="happy"); A = c.ator("duende", 2.55, -1, 1.2, cara="happy"); E = c.ator("duenda", -2.45, 1, 1.2, cara="happy")
    c.roteiro("recado", [T, N], (0.0, 6.6), "terno"); c.cam(0.0, 6.8, t=0, zoom=0.93); c._corte = 99; c.espera(0.4)
    c.diz(cam=None); a, b = c.diz(cam=(0.05, 6.5)); T.arms(a + 0.4, "offer", 0.3); T.arms(a + 1.8, "relax", 0.3); B.face(a + 1.5, "joy"); N.arms(a + 2.4, "hug", 0.3); N.arms(b, "relax", 0.3)
    a, b = c.diz(cam=(0.05, 6.9), reage=False); T.look(a, gx=0, gy=0); N.look(a, gx=0, gy=0); T.arms(b - 1.0, "point", 0.3, rs=70, re=25); N.face(b - 0.8, "joy")
    a, b = c.diz(cam=(0.05, 6.4), cara="grin", gesto="point_up", reage=False); N.face(b - 1.0, "surprised"); a, b = c.diz(cam=None, cara="smug", gesto="shrug", reage=False); c.na_mao(N, lambda cv, t: biscoito(cv, 0, -4, 6.5), b - 1.0, b + 0.5); T.face(b - 0.5, "joy")
    a, b = c.diz(cam=(1.0, 7.6), cara="joy", gesto="offer", reage=False); inscreva(S, a + 0.1, gorro=True)      # Tião pequeno bem no fim; a turma chega para a esquerda para ele não tapar ninguém
    for q, x in ((E, -2.4), (B, -1.65), (T, -0.75), (N, 0.45), (A, 1.35)):
        q.pose(a - 0.1, 0, x=c.x(x))
    a, b = c.diz(cam=None, cara="joy", gesto="offer", reage=False); N.pose(a, 0.3, rs=130, re=20)
    for i, q in enumerate((E, B, T, A)):
        q.face(a, "joy"); q.arms(a + 0.1 * i, "cheer", 0.3); q.jump(a + 0.2 + 0.12 * i, h=0.16); q.jump(a + 1.5 + 0.12 * i, h=0.14); q.jump(a + 3.0 + 0.12 * i, h=0.14)
    c.t = max(c.t, a - 0.1 + 8.2)
    return c.fecha_cena(0.4, 0.4)


def build_creditos(k=1.0):
    c = Natal("ep6_26_creditos", "fabrica_natal", "Créditos", k); S, u = c.S, c.u; S.fade_in = 0.4
    A = c.ator("duende", 0.9, -1, 1.0, cara="happy"); B = c.ator("duenda", -0.5, -1, 1.1, cara="worried")
    # uma chaminé de tijolo na fábrica, com as pernas do Papai Noel
    fx = -2.15; topo = c.fl - 1.55 * u; N = _solto(S, c.ator("noel", fx, 1, 0.9, cara="worried")); N.pose(-1, 0, y=c.fl - 0.42 * u, ls=170, rs=170)
    for i in range(70):
        N.pose(i * 0.2, 0.18, "sine", lt=(24 if i % 2 else -20), rt=(-20 if i % 2 else 24), lk=(30 if i % 2 else 4), rk=(4 if i % 2 else 30))
    N.kname = "pernas"

    def lareira(cv, t):
        x = c.x(fx); cv.drawRect(skia.Rect.MakeLTRB(x - 0.66 * u, topo, x + 0.66 * u, c.fl), P_fill("#3A2030"))
        cv.save(); cv.clipRect(skia.Rect.MakeLTRB(x - 0.62 * u, topo + 0.28 * u, x + 0.62 * u, c.fl), doAntiAlias=True); N.rig.draw(cv, S._actor_pose(N, t), shadow_y=None); cv.restore()
        for r in (skia.Rect.MakeLTRB(x - 0.95 * u, c.fl - 2.9 * u, x + 0.95 * u, topo + 0.3 * u), skia.Rect.MakeLTRB(x - 0.95 * u, topo, x - 0.6 * u, c.fl + 0.02 * u), skia.Rect.MakeLTRB(x + 0.6 * u, topo, x + 0.95 * u, c.fl + 0.02 * u)):
            cv.drawRect(r, P_line(0.05 * u)); cv.drawRect(r, P_fill("#B5503C")); cv.save(); cv.clipRect(r); h = 0.2 * u; j = 0; y = r.top()
            while y < r.bottom():
                xx = r.left() - (0.2 * u if j % 2 else 0)
                while xx < r.right():
                    cv.drawRoundRect(skia.Rect.MakeXYWH(xx + 0.02 * u, y + 0.02 * u, 0.36 * u, h - 0.04 * u), 6, 6, P_fill(("#C25B45", "#CD6B52", "#BA5540")[(j + int(xx)) % 3])); xx += 0.4 * u
                y += h; j += 1
            cv.restore()
        p = skia.Rect.MakeLTRB(x - 1.05 * u, topo - 0.02 * u, x + 1.05 * u, topo + 0.14 * u); cv.drawRoundRect(p, 8, 8, P_line(0.05 * u)); cv.drawRoundRect(p, 8, 8, P_fill("#7A4526"))
    S.custom(lareira, z=0.5)
    c.roteiro("creditos", [A, B], (-0.4, 5.6)); c.el["noel"] = N; c._corte = 99; S.cut(0, c.x(-0.7), c.fl - 1.3 * u, 5.4 * u); c.espera(0.5)
    a, b = c.diz(cam=None, cara="worried", gesto=None, reage=False); B.turn(a, -1); B.arms(a, "point", 0.3); B.arms(b, "relax", 0.3); S.sfx(0.4, "thud", 0.5)
    a, b = c.diz(cam=None, gesto=None, reage=False); A.face(a, "shock"); B.face(a, "shock"); A.look(a, gx=0.7, gy=0); a, b = c.diz(cam=None, cara="joy", gesto="cheer", reage=False); A.jump(a, h=0.2); B.face(a, "joy"); B.jump(a + 0.3, h=0.15)
    t0 = b + 0.3; L = [("Feliz Natal!", 150, "#FFC94A", 430), ("Escrito, animado e narrado em casa, com a voz do canal", 42, "#FBF8F3", 540), ("Música: Jingle Bells (domínio público), arranjo próprio", 36, "#FBF8F3", 610)]

    def fim(cv, t):
        if t > t0:
            cv.drawColor(C("#1E1230", int(165 * min(1, (t - t0) / 0.4))))
            for i, (s, z, cor, y) in enumerate(L):
                _texto(cv, s, y, z, cor, min(1.0, max(0.0, (t - t0 - 0.2 - 0.4 * i) / 0.4)), 12)
    S.custom(fim, screen=True); c.t = t0 + 4.6; c._cam = None
    return c.fecha_cena(0.0, 0.8, abre=False)
