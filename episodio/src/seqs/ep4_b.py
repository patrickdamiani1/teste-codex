"""EP04 · capítulos 4 a 7: o ouvido de cachorro, a fuga, a busca, o Seu Nilo, a virada das luzes e o recado."""
import math
import os
import random
import skia
from scene import W, H
from rig import C, P_fill, P_line
from seqs.ep2_a import _texto
from seqs.ep3_previa import passos
from seqs.ep4_base import Noite, CORES, luz, _mais
from seqs.ep4_a import turma, caixa, bola
from seqs.inscreva import inscreva
import props as PR


# --------------------------------------------------- de onde vem o som (balões na tela)
def _relogio(cv, t):
    cv.drawCircle(0, -20, 120, P_line(22)); cv.drawCircle(0, -20, 120, P_fill("#FFF3D6"))
    for i in range(12):
        a = i * math.pi / 6; cv.drawCircle(math.sin(a) * 98, -20 - math.cos(a) * 98, 6, P_fill("#321A38"))
    s = math.floor(t * 2) * math.pi / 30 * 5
    cv.drawLine(0, -20, 0, -85, P_line(13)); cv.drawLine(0, -20, 46, 8, P_line(13))
    cv.drawLine(0, -20, math.sin(s) * 88, -20 - math.cos(s) * 88, P_line(6, "#E2453C")); cv.drawCircle(0, -20, 11, P_fill("#E2453C"))


def _torneira(cv, t):
    p = skia.Path(); p.moveTo(-190, -70); p.lineTo(10, -70); p.quadTo(62, -70, 62, -10); p.lineTo(62, 14)
    cv.drawPath(p, P_line(66)); cv.drawPath(p, P_line(44, "#B9C4D6")); cv.drawLine(-50, -150, 30, -150, P_line(34)); cv.drawLine(-50, -150, 30, -150, P_line(18, "#E2453C")); cv.drawLine(-10, -140, -10, -100, P_line(22))
    d = (t * 1.5) % 1; y = 45 + 150 * d * d
    q = skia.Path(); q.moveTo(62, y - 26); q.cubicTo(84, y + 6, 78, y + 24, 62, y + 24); q.cubicTo(46, y + 24, 40, y + 6, 62, y - 26)
    cv.drawPath(q, P_line(9)); cv.drawPath(q, P_fill("#6FC3F2"))


def _farofa(cv, t):
    """a Dona Cida provando a farofa escondida"""
    from rig import Rig
    from scene import DEFAULT_POSE, FACES, ARMS
    R = _farofa.__dict__.setdefault("rig", Rig("cida", 300))
    m = 0.5 + 0.5 * math.sin(t * 13)
    p = dict(DEFAULT_POSE); p.update({k: v for k, v in ARMS["mouth"].items()}); p.update(FACES["smug"])
    p.update(x=0, y=385, talk=0.35 * m, vowel="u", gaze_x=math.sin(t * 2.2), tempo=t)
    R.draw(cv, p)
    cv.drawOval(skia.Rect.MakeXYWH(-150, 120, 300, 60), P_line(14)); cv.drawOval(skia.Rect.MakeXYWH(-150, 120, 300, 60), P_fill("#3E8FD0"))
    cv.drawOval(skia.Rect.MakeXYWH(-120, 92, 240, 62), P_line(12)); cv.drawOval(skia.Rect.MakeXYWH(-120, 92, 240, 62), P_fill("#F2C464"))


def _quarto(c):
    """quarto do Tião à noite, com o abajur aceso"""
    f = os.path.join(os.path.dirname(__file__), "../../assets/sets/quarto_tiao_janela_noite.png")
    img = []

    def janela(cv, t):
        if not img:
            img.append(skia.Image.open(f))
        cv.drawImage(img[0], 1000, 480, skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear))
    c.S.custom(janela, z=-18)
    c.noite_na_foto(0.6, ((1.32, 0.95, 0.4, 1.9),))


# ============================================================ capítulo 4
def build_orelhas(k=1.0):
    c = Noite("ep4_11_orelhas", "quarto_tiao", 2, "Ouvido de cachorro", k, ceu=False)
    S, u = c.S, c.u; S.fade_in = 0.4
    _quarto(c)
    T = c.ator("tiao", 0.2, 1, 1.0, cara="neutral")
    J = c.bicho("joaozinho", -3.9, 1, 1.4, "normal", abana=0.4)
    c.roteiro("orelhas", [T, J], (0.0, 5.0)); c.cam(0.1, 4.2, t=0, zoom=0.92); c._corte = 99
    T.arms(0.2, "think", 0.3)
    c.espera(0.5)
    a, b = c.diz(cam=None, gesto=None, cara="annoyed")
    T.arms(b, "relax", 0.3); nasce = b + 0.25; c.ondas(T, nasce, 1.8); S.sfx(nasce + 0.1, "plim", 0.5)
    T.face(nasce, "shock"); T.jump(nasce, h=0.12); c.t = nasce + 0.8
    a, b = c.diz(cam=(0.2, 3.6), gesto=None, cara="surprised"); T.arms(a, "panic", 0.25); T.arms(b - 0.6, "relax", 0.4)
    c.diz(cam=None)
    # três sons de casa, altos demais
    for som, fn, nota in (("tok", _relogio, 0.5), ("drip", _torneira, 0.62), ("tink", _farofa, 0.0)):
        c.cam(-0.2, 4.0, t=c.t - 0.1); t0 = c.t
        if som == "drip":
            S.sfx(t0, "splash", 0.35)
        n = 0
        while n < 9:
            S.sfx(t0 + n * (nota or 0.3), som, 0.6 if nota else 0.22); n += 1
        c.ondas(T, t0, 1.5); T.look(t0, gx=0.9, gy=-0.3, head=7)
        a, b = c.diz(cam=None, gesto="ears" if som != "drip" else "shrug", cara="surprised")
        c.balao(b + 0.05, b + 0.05 + 3.6, fn); S.sfx(b + 0.05, "pop", 0.4)
        T.look(b + 0.2, gx=1.0, gy=-0.4)
        a, b = c.diz(cam=None); c.t = max(c.t, b + 0.5)
    J.pose(-1, 0, x=c.x(-3.4)); f = J.walk(c.t - 0.8, c.x(-1.0), 1.7)
    c.cam(-0.4, 4.2, t=c.t - 0.05); T.turn(c.t + 0.4, -1); T.look(c.t + 0.4, gx=0.6, gy=0.5, head=5)
    J.pose(f + 0.05, 0.3, senta=1.0)
    a, b = c.diz(cam=None, cara="deboche", reage=False); T.face(a + 1.2, "shock")
    a, b = c.diz(cam=None, cara="shock", gesto="point"); T.pose(a, 0.1, gaze_x=0.6, gaze_y=0.5)
    a, b = c.diz(cam=(-0.8, 3.2), cara="normal")
    return c.fecha_cena(0.7)


def build_estouro(k=1.0):
    c = Noite("ep4_12_estouro", "quarto_tiao", 6, "Mais alto que o mundo", k, ceu=False)
    S, u = c.S, c.u
    _quarto(c)
    T = c.ator("tiao", 0.35, -1, 1.0, cara="grin")
    J = c.bicho("joaozinho", -0.95, 1, 1.4, "normal", senta=1.0)
    c.roteiro("estouro", [T, J], (-0.2, 4.4), "serio"); c.cam(-0.2, 4.4, t=0, zoom=0.94)
    S.sfx(0, "crowd_murmur", 0.25)
    c.diz(cam=None, cara="joy", gesto="cheer")
    J.pose(c.t - 0.3, 0.2, orelha=0.9, senta=0.0); J.face(c.t - 0.3, "surpreso")
    c.diz(cam=(-0.6, 3.2), cara="medo")
    c.diz(cam=(0.0, 4.2), cara="neutral", gesto=None)
    a, b = c.diz(cam=(-0.6, 3.0), cara="medo"); S.sfx(b - 0.1, "rojao", 0.5)
    t = b + 1.0; S.sfx(t, "fogo1", 1.0); S.sfx(t + 0.05, "boom", 0.6)
    c.cam(-0.2, 3.9, t=t - 0.35); c.tremor(t, 1.1, 0.07); c.clarear(t); c.ondas(T, t, 2.4, "#FF7A5C")
    T.face(t, "shock"); T.arms(t, "ears", 0.12); T.pose(t, 0.12, squash=0.9); T.pose(t + 0.3, 0.3, squash=1.0)
    J.pula(t, 0.2, 0.35); J.pose(t + 0.3, 0.25, abaixa=1.0, treme=1.0, orelha=-1.0, rabo=-1.0); J.face(t, "medo")
    c.t = t + 1.3
    a, b = c.diz(cam=None, cara="scared", gesto=None, reage=False)
    c.baixa(T, a + 0.1, "joelhos", 0.5); S.sfx(b + 0.1, "fogo2", 0.6); c.tremor(b + 0.1, 0.5); c.clarear(b + 0.1, "#9FD0FF")
    c.t = max(c.t, b + 1.0)
    c.diz(cam=(-0.2, 4.2), reage=False)
    T.arms(c.t - 0.1, "relax", 0.4); T.pose(c.t, 0.4, rs=60, re=75)
    a, b = c.diz(cam=(0.1, 3.4), cara="worried", gesto=None)
    a, b = c.diz(cam=(-0.6, 3.2), cara="triste"); J.pose(a, 0.5, treme=0.35)
    a, b = c.diz(cam=(-0.1, 3.7), cara="sad", gesto=None); T.pose(b - 1.4, 0.4, gaze_y=0.9, head_rot=9)
    a, b = c.diz(cam=(-0.6, 3.0), cara="normal"); J.pose(a, 0.6, abaixa=0.0, treme=0.0, senta=1.0, orelha=-0.2, rabo=0.0)
    a, b = c.diz(cam=(-0.2, 3.6), cara="sad", gesto=None); T.pose(a, 0.5, "io", rs=62, re=4, gaze_y=0.5); J.pose(b, 0.5, abana=0.4)
    return c.fecha_cena(0.8)


# ============================================================ capítulo 5
def build_portao(k=1.0):
    c = Noite("ep4_13_portao", "quintal", 6, "O portão aberto", k)
    S, u = c.S, c.u
    P = c.bicho("pipoca", -1.75, 1, 1.4, "medo"); V = c.bicho("trovao", -1.0, 1, 1.0, "medo", orelha=-0.6, rabo=-0.4)
    L = c.bicho("lenta", 1.55, -1, 1.6, "normal", scale=1.15); G = c.no_telhado(senta=1.0, abana=0.2)
    Z = c.bicho("zebico", 1.57, -1, 1.7, y=c.fl - 0.325 * u, scale=0.9); Z.sombra = False
    T = c.ator("tiao", -2.45, 1, 1.2, cara="worried")
    J = c.bicho("joaozinho", 0.42, -1, 1.5, "normal", orelha=-0.2)
    c.roteiro("portao", [P, V, L, G, Z, T, J], (0.1, 6.4), "serio"); c.cam(0.1, 6.4, t=0, zoom=0.94); c._corte = 99
    a, b = c.diz(cam=None)
    t = b + 0.35; c.fogo(t, 0.4, 2.75, CORES[1], 0.95, "fogo1", 1.0); S.sfx(t, "boom", 0.6); c.tremor(t, 0.9, 0.07)
    for q in (P, V, J, G):
        q.pula(t, 0.22, 0.4); q.face(t, "medo"); q.pose(t, 0.1, orelha=-1.0, rabo=-0.8, treme=0.8)
    T.face(t, "shock"); T.arms(t, "ears", 0.12); L.pose(t, 0.12, "in", casco=1.0); Z.pose(t, 0.12, y=c.fl - 0.27 * u)
    c.t = t + 0.9
    a, b = c.diz(cam=None, cara="medo", reage=False)
    J.walk(a + 0.5, c.x(3.9), 2.3); S.sfx(a + 0.6, "whoosh_up", 0.5); J.pose(a + 2.4, 0, visible=0.0)
    T.arms(b, "reach", 0.2); c.t = max(c.t, a + 1.2)
    a, b = c.diz(cam=(-0.6, 5.2), cara="shout", gesto=None); f = T.walk(a, c.x(0.5), 2.2); passos(c, a, f); T.arms(b, "relax", 0.3)
    S.sfx(b + 0.1, "creak", 0.6)
    a, b = c.diz(cam=(0.6, 6.0)); c.t = max(c.t, f + 0.1)
    for q in (P, V, G):
        q.pose(a, 0.4, treme=0.0, orelha=-0.2, rabo=0.1)
    L.pose(a + 1, 0.4, casco=0.0); Z.pose(a + 1, 0.4, y=c.fl - 0.325 * u)
    T.turn(c.t - 0.05, -1)
    a, b = c.diz(cam=(-0.7, 4.0), cara="surpreso", reage=False); P.pula(a, 0.12, 0.3)
    a, b = c.diz(cam=(-0.5, 4.2), cara="shock", gesto=None); T.pose(a, 0.1, gaze_x=0.7, gaze_y=0.6)
    a, b = c.diz(cam=(1.8, 5.0), cara="normal"); T.turn(a + 0.3, 1); T.face(b - 0.4, "worried")
    a, b = c.diz(cam=(0.9, 5.4), cara="normal"); Z.pose(a, 0.1, voa=1.0, facing=1.0); Z.key(a + 0.3, 1.5, "in", x=c.x(4.4), y=c.fl - 2.8 * u); S.sfx(a + 0.3, "whoosh_up", 0.4)
    a, b = c.diz(cam=(0.0, 5.6), cara="alegre", reage=False); P.walk(a + 0.3, c.x(4.2), 2.6)
    a, b = c.diz(cam=(-0.5, 3.8), cara="medo"); V.pose(a, 0.4, abaixa=0.4); V.pose(b - 1.0, 0.4, abaixa=0.0, orelha=0.3, rabo=0.4); V.face(b - 1.0, "normal")
    a, b = c.diz(cam=(0.7, 6.0), cara="alegre")
    T.arms(a, "point", 0.3); T.arms(a + 0.5, "relax", 0.2); T.walk(a + 0.4, c.x(4.2), 2.2); passos(c, a + 0.4, a + 2.2); V.walk(a + 0.9, c.x(4.3), 1.9)
    L.pose(a + 0.5, 0.2, facing=1.0); L.walk(a + 0.8, c.x(2.4), 0.13)
    a, b = c.diz(cam=(0.9, 5.4))
    return c.fecha_cena(0.7, 0.5)


def build_busca(k=1.0):
    c = Noite("ep4_14_busca", "parquinho", 4, "A busca", k, ceu=False)
    S, u = c.S, c.u
    c.noite_na_foto(0.9, ())
    # céu de noite por cima do azul do dia: estrelas
    r = random.Random(4); E = [(r.random() * c.st.W, r.random() * c.st.H * 0.2, r.uniform(1, 2.6), r.uniform(0, 6)) for _ in range(50)]
    S.custom(lambda cv, t: [cv.drawCircle(x, y, q, P_fill("#FFF6DC", int(130 + 90 * math.sin(t * 2 + f)))) for x, y, q, f in E], z=-18)
    T = c.ator("tiao", -4.0, 1, 1.2, cara="worried")
    B = c.ator("bia", 3.9, -1, 1.0, cara="worried"); c.branco(B)
    P = c.bicho("pipoca", -3.9, 1, 1.5, "normal"); V = c.bicho("trovao", -4.6, 1, 0.9, "normal")
    Z = c.bicho("zebico", 4.3, -1, 1.7, "surpreso", y=c.fl - 2.6 * u, scale=0.9, voa=1.0); Z.sombra = False
    S.sfx(0, "crowd_murmur", 0.3)
    c.roteiro("busca", [T, B, P, V, Z], (-0.1, 6.0), "serio"); c.cam(-0.4, 6.0, t=0, zoom=0.94); c._corte = 99
    f = T.walk(0, c.x(-0.7), 1.9); passos(c, 0, f); V.walk(0.3, c.x(-2.1), 1.6); g = P.walk(0.2, c.x(1.2), 2.4); P.walk(g + 0.5, c.x(-2.6), 2.0)
    c.espera(1.3)
    a, b = c.diz(cam=None, cara="shout", gesto=None); T.arms(a, "mouth", 0.25); T.arms(b, "relax", 0.3)
    B.walk(a + 0.2, c.x(0.5), 1.8); c.t = max(c.t, a + 1.6)
    c.diz(cam=(-0.1, 4.6), cara="surprised", gesto="shrug")
    a, b = c.diz(cam=(-0.2, 4.0), cara="worried", gesto="panic")
    a, b = c.diz(cam=(0.0, 4.2), cara="worried", gesto="think")
    a, b = c.diz(cam=(-0.4, 3.7), cara="determined", gesto="fists")
    a = c.t; Z.key(a - 0.4, 1.4, "io", x=c.x(1.5), y=c.fl - 1.75 * u)
    c.diz(cam=(0.1, 6.0), cara="surpreso"); T.look(a, gx=0.8, gy=-0.6, head=-8)
    a, b = c.diz(cam=(-1.5, 4.0), cara="alegre"); V.pose(a, 0.2, hy=3); V.pula(a, 0.1, 0.3); V.pose(a + 1.5, 0.3, hy=5, gaze_y=0.9); V.face(a + 1.6, "triste")
    c.diz(cam=(0.0, 4.4), cara="worried", gesto="offer")
    a, b = c.diz(cam=(-0.5, 3.6), cara="determined", gesto="point_up"); c.ondas(T, b - 0.6, 1.4)
    return c.fecha_cena(0.6)


def build_achou(k=1.0):
    c = Noite("ep4_15_achou", "praca_fonte", 7, "Bem baixinho", k, ceu=False)
    S, u = c.S, c.u; S.fade_in = 0.4
    c.noite_na_foto(0.92, ((-2.98, 2.45, 1.6, 1.0), (2.98, 2.45, 1.6, 1.0), (0.05, 1.0, 1.4, 0.55)), "#3D62E0")
    T = c.ator("tiao", -2.4, 1, 1.0, cara="worried")
    # ele está atrás do banco, à direita da fonte
    J = c.bicho("joaozinho", 1.55, -1, 1.1, "triste", abaixa=1.0, rabo=-1.0, orelha=-1.0, treme=0.7, gaze_y=0.6)
    c.roteiro("achou", [T, J], (0.0, 6.2), "serio"); c._corte = 99
    c.cam(-2.0, 4.0, t=0, zoom=0.93)
    T.pose(0.3, 0.4, lid=1.0); T.auto_blink = False; T.arms(0.3, "relax", 0.3)
    c.espera(0.4)
    a, b = c.diz(cam=None); t0 = c.t
    c.ondas(T, t0, 5.0, "#8FE0FF"); S.sfx(t0 + 0.3, "crowd_murmur", 0.4); S.sfx(t0 + 1.6, "vazio", 0.3); S.sfx(t0 + 3.0, "splash", 0.25); S.sfx(t0 + 3.4, "drip", 0.4)
    c.diz(cam=None)
    S.hush(c.t, 2.5); S.sfx(c.t, "choro1", 0.75); S.sfx(c.t + 1.6, "choro3", 0.6)
    c.espera(1.2)
    a, b = c.diz(cam=(0.2, 6.6)); T.pose(b - 1.2, 0.15, lid=0.0); T.face(b - 1.2, "surprised"); T.look(b - 1.2, gx=0.9, gy=0.2)
    f = T.walk(b - 0.3, c.x(0.62), 1.7); passos(c, b - 0.3, f); c.t = max(c.t, f - 0.4)
    a, b = c.diz(cam=(1.0, 4.2), cara="worried", gesto=None, reage=False)
    J.pose(a + 0.4, 0.4, gaze_x=0.6, gaze_y=-0.6, orelha=-0.5); c.baixa(T, max(f, b), "joelhos", 0.5); c.t = max(f, b) + 0.7
    a, b = c.diz(cam=(1.35, 2.7), cara="triste", reage=False); J.pose(a - 0.2, 0.6, lagrima=1.0); S.sfx(b, "choro2", 0.4); c.t = b + 0.7
    # o abraço: agora sim ele chora, no colo de quem veio buscar
    J.walk(c.t - 0.4, c.x(1.2), 0.8); T.pose(c.t, 0.5, "io", rs=68, re=26, ls=48, le=36, lean=8)
    a, b = c.diz(cam=(1.0, 3.2), cara="sad", gesto=None, reage=False); J.pose(a, 1.2, treme=0.2)
    a, b = c.diz(cam=(1.2, 2.6), cara="triste", reage=False)
    S.sfx(b, "choro4", 0.3); T.pose(c.t, 0.8, lagrima=1.0)
    a, b = c.diz(cam=(0.95, 3.0), cara="sad", gesto=None, reage=False)
    c.diz(cam=(1.2, 2.6), cara="triste", reage=False)
    a, b = c.diz(cam=(0.95, 3.2), cara="sad", gesto=None, reage=False); T.pose(a, 1.5, lagrima=0.25); T.look(b - 1.5, gx=-0.5, gy=-0.6, head=-5)
    a, b = c.diz(cam=(1.2, 2.7), cara="triste", reage=False); J.pose(a, 0.8, lagrima=0.5)
    a, b = c.diz(cam=(0.95, 3.2), cara="determined", gesto=None, reage=False); T.pose(a - 0.3, 0.4, lagrima=0.0); T.look(a, gx=0.6, gy=0.4, head=3); J.pose(b - 0.6, 0.5, orelha=0.0, rabo=0.2)
    J.face(b - 0.4, "normal"); J.pose(b - 0.4, 0.6, lagrima=0.0, abana=0.4)
    return c.fecha_cena(0.8)


# ============================================================ capítulo 6
def _vila(c, tz=1.5):
    N = c.ator("nilo", 1.85, -1, 1.4, cara="grin")
    A = c.ator("lara", -1.75, 1, 1.3, cara="happy"); D = c.ator("davi", -0.35, 1, 1.6, cara="happy")
    U = c.ator("luciana", -2.6, 1, 1.0, cara="happy"); Q = c.ator("cida", 2.75, -1, 1.2, cara="happy")
    c.branco(N, A, D, U)
    return N, A, D, U, Q


def build_nilo(k=1.0):
    c = Noite("ep4_16_nilo", "vila_festa", 3, "Cinco minutos", k)
    S, u = c.S, c.u
    N, A, D, U, Q = _vila(c)
    T = c.ator("tiao", -4.2, 1, 1.5, cara="determined")
    B = c.ator("bia", -2.75, 1, 1.15, cara="worried", visible=0.0); c.branco(B)
    J = c.bicho("joaozinho", -2.15, -1, 1.2, "medo", abaixa=1.0, treme=0.8, orelha=-1.0, rabo=-1.0, visible=0.0)
    quando = [1e9]; caixa(c, 1.1, 1.0, fecha=quando)
    c.roteiro("nilo", [N, A, D, U, Q, T], (0.0, 6.8), "serio"); c.cam(0.1, 6.8, t=0, zoom=0.94); c._corte = 99
    S.sfx(0, "crowd_murmur", 0.35); c.espera(0.3)
    a, b = c.diz(cam=None, cara="grin", gesto="cheer")
    f = T.walk(b - 0.5, c.x(0.38), 2.4); passos(c, b - 0.5, f)
    a, b = c.diz(cam=None, cara="shout", gesto=None); c.t = max(c.t, f + 0.1); T.arms(b, "reach", 0.2); T.arms(f + 0.8, "relax", 0.3)
    a, b = c.diz(cam=(1.0, 4.2), cara="surprised", gesto="point")
    a, b = c.diz(cam=(0.8, 4.0), cara="determined", gesto=None); T.arms(a + 1.0, "ears", 0.25); T.arms(b - 0.3, "relax", 0.3)
    a, b = c.diz(cam=(1.0, 4.2), cara="happy", gesto="shrug")
    a, b = c.diz(cam=(0.8, 3.9), cara="sad", gesto="offer"); N.face(b - 1.5, "worried")
    c.diz(cam=(-0.2, 4.4), cara="worried", gesto=None)
    a, b = c.diz(cam=(0.6, 4.4), cara="sad", gesto="shrug")
    c.diz(cam=(2.0, 4.4), cara="worried", gesto="offer")
    a, b = c.diz(cam=(-1.4, 4.2), cara="sad", gesto=None); A.arms(a + 1.2, "ears", 0.3); A.arms(b + 0.2, "relax", 0.3)
    a, b = c.diz(cam=(1.0, 4.4), cara="worried", gesto="offer")
    # do outro lado da praça, a Bia com o Joãozinho
    a = c.t; B.pose(a - 0.2, 0, visible=1.0); J.pose(a - 0.2, 0, visible=1.0); c.baixa(B, a - 0.2, "joelhos", 0.01); B.pose(a, 0.1, rs=66, re=12)
    [q.pose(a - 0.12, 0, visible=0.0) for q in (U, A, D)]
    a, b = c.diz(cam=(-2.2, 3.2)); t1 = b + 0.3
    B.pose(t1, 0, visible=0.0); J.pose(t1, 0, visible=0.0); [q.pose(t1, 0, visible=1.0) for q in (U, A, D)]
    c.t = t1 + 0.1; N.face(t1, "sad"); N.look(t1, gx=0.2, gy=0.6, head=8); S.hush(t1, 1.5)
    a, b = c.diz(cam=(1.3, 4.0), cara="sad", gesto=None)
    a, b = c.diz(cam=None, cara="sad", gesto=None); N.pose(a, 1.0, lagrima=0.6)
    S.move(a, 6, c.x(1.45), c.fl - 0.95 * u, 3.7 * u, ease="lin")
    a, b = c.diz(cam=None, cara="sad", gesto=None); N.pose(a, 1.0, lagrima=1.0)
    a, b = c.diz(cam=(0.8, 4.0), cara="sad", gesto=None); T.arms(a, "reach", 0.4); T.arms(b + 0.4, "relax", 0.3)
    a = c.t; quando[0] = a + 2.2; S.sfx(a + 2.55, "thud", 0.7)
    N.pose(a + 1.0, 0.5, lagrima=0.0); N.arms(a + 1.6, "give", 0.4); N.face(a + 2.6, "happy"); N.arms(a + 3.0, "relax", 0.4)
    for q in (T, A, D, U, Q):
        q.face(a + 2.7, "happy")
    c.diz(cam=(0.4, 6.0)); c.t = max(c.t, a + 3.2)
    return c.fecha_cena(0.5)


def build_luzes(k=1.0):
    c = Noite("ep4_17_luzes", "vila_festa", 5, "A virada das luzes", k)
    S, u = c.S, c.u
    N, A, D, U, Q = _vila(c)
    T = c.ator("tiao", 0.5, 1, 1.5, cara="happy")
    B = c.ator("bia", 1.2, -1, 1.1, cara="happy"); c.branco(B); N.pose(-1, 0, x=c.x(2.15)); Q.pose(-1, 0, x=c.x(3.0))
    J = c.bicho("joaozinho", -3.8, 1, 1.9, "normal", orelha=-0.4, abana=0.2, senta=0.0)
    P = c.bicho("pipoca", -4.4, 1, 2.0, "normal"); V = c.bicho("trovao", -5.0, 1, 1.8, "normal"); G = c.bicho("sardinha", 4.2, -1, 1.9, "normal", abana=0.3)
    c.roteiro("luzes", [N, A, D, U, Q, T, B, J, P, V, G], (0.0, 6.8)); c.cam(0.0, 6.8, t=0, zoom=0.95)
    c.diz(cam=(-1.0, 4.6), cara="worried", gesto="shrug")
    a, b = c.diz(cam=(0.4, 4.4), cara="joy", gesto="point_up")
    c.diz(cam=(2.2, 4.2), cara="grin", gesto="cheer")
    a, b = c.diz(cam=(-1.9, 4.2), cara="grin", gesto=None)
    a, b = c.diz(cam=(0.4, 4.0), cara="happy", gesto=None); T.arms(a, "mouth", 0.3); T.arms(b, "relax", 0.3)
    # todo mundo com lanterna de papel
    t0 = c.t
    for i, q in enumerate((N, A, D, U, Q, T, B)):
        q.pose(t0 - 0.1, 0.4, rs=72, re=14, hand_r="grip"); c.lanterna(q, t0 + 0.12 * i, CORES[(0, 2, 3, 0, 4, 0, 2)[i]])
        S.sfx(t0 + 0.12 * i, "tink", 0.14)
    c.diz(cam=(0.0, 7.0), cara="happy", gesto=None)
    for q, x, d in ((J, -1.05, 0.0), (P, -1.95, 0.5), (V, -2.75, 0.3), (G, 2.6, 0.6)):
        f = q.walk(t0 + d, c.x(x), 1.1 if q is not G else 0.8); q.pose(f, 0.3, senta=1.0)
    c.t = max(c.t, t0 + 2.6)
    for _ in range(3):
        a, b = c.diz(cam=None, cara="happy", gesto=None, gap=0.25)
    S.hush(c.t - 0.4, 0.4); t1 = c.t; c.lanternas_no_ceu(t1, 20); S.sfx(t1, "plim", 0.6); S.sfx(t1 + 0.4, "ding", 0.4); S.sfx(t1 + 0.8, "sting_up", 0.4)
    c.clarear(t1, "#FFE2A0", 60, 1.4)
    a, b = c.diz(cam=(0.0, 7.0), cara="joy", gesto=None)
    for q in (N, A, D, U, Q, T, B):
        q.look(a + 0.3, gx=0.1, gy=-0.8, head=-9); q.face(a, "joy"); q.look(b + 5.5, gx=0, gy=0, head=0)
    c.t = b + 0.9
    a, b = c.diz(cam=(-0.1, 4.6), cara="happy", gesto=None)
    c.cam(0.0, 7.2, t=c.t - 0.1)
    for q in (J, P, V, G):
        q.pose(c.t, 0.5, gaze_y=-0.8, orelha=0.2, rabo=0.4, abana=0.5); q.face(c.t, "feliz")
    a, b = c.diz(cam=None)
    a, b = c.diz(cam=(-2.0, 4.0), cara="alegre"); V.pose(a, 0.2, senta=0.0, abana=1.0); V.pula(b - 0.6, 0.12, 0.35)
    a, b = c.diz(cam=(-1.7, 3.6), cara="alegre")
    a, b = c.diz(cam=(2.1, 4.0), cara="deboche")
    f = T.walk(c.t - 0.2, c.x(-0.45), 1.3); D.pose(c.t - 0.2, 0.6, x=c.x(0.3)); c.t = max(c.t, f)
    T.look(c.t, gx=0.4, gy=0.6, head=6); J.pose(c.t - 0.2, 0.3, gaze_x=0.6, gaze_y=-0.5)
    a, b = c.diz(cam=(-0.8, 3.6), cara="feliz", reage=False); T.turn(a - 0.2, -1)
    a, b = c.diz(cam=None, cara="happy", gesto=None, reage=False); J.pose(a, 0.4, abana=1.0); J.face(b - 0.6, "alegre")
    S.move(b - 0.4, 2.6, c.x(0.0), c.fl - 1.4 * u, 7.0 * u); c.t = b + 2.0
    return c.fecha_cena(0.4, 0.5)


# ============================================================ capítulo 7
def build_manha(k=1.0):
    c = Noite("ep4_18_manha", "quintal", 1, "O primeiro dia do ano", k, ceu="manha")
    S, u = c.S, c.u; S.fade_in = 0.5
    T = c.ator("tiao", -3.4, 1, 1.0, cara="grin")
    J = c.bicho("joaozinho", 0.35, -1, 1.4, "feliz", senta=1.0, abana=0.8)
    P = c.bicho("pipoca", -1.95, 1, 1.45, "feliz", senta=1.0, abana=0.6); G = c.no_telhado("feliz", senta=1.0, abana=0.2)
    V = c.bicho("trovao", 1.45, -1, 0.9, "feliz", abaixa=1.0, abana=0.4, lid=1.0)
    N = c.ator("nilo", -4.3, 1, 1.1, cara="happy"); L = c.bicho("lenta", 4.3, -1, 1.8, "normal", scale=1.15)
    B = bola(c, -0.15)
    c.roteiro("manha", [T, J, N, L, P], (-0.4, 5.6)); c.cam(-0.3, 5.8, t=0, zoom=0.93); c._corte = 99
    f = T.walk(0.2, c.x(-0.75), 1.3); passos(c, 0.2, f)
    a, b = c.diz(cam=None); T.arms(b - 1.0, "up", 0.3); T.arms(b, "relax", 0.3); c.t = max(c.t, f)
    a, b = c.diz(cam=(-0.2, 4.0), cara="joy", gesto="cheer")
    a, b = c.diz(cam=None, cara="alegre"); J.pula(a, 0.1, 0.25); J.pula(a + 0.5, 0.1, 0.25); J.pose(a, 0.1, senta=0.0)
    a, b = c.diz(cam=(-0.2, 3.8)); T.face(a + 0.3, "happy")
    c.baixa(T, c.t - 0.2, "joelhos", 0.5); J.walk(c.t, c.x(-0.12), 0.9); T.pose(c.t + 0.3, 0.5, rs=64, re=20); c.t += 0.3
    B.move(c.t - 0.3, 0.6, c.x(0.75), c.fl - 0.09 * u, rot=200)
    a, b = c.diz(cam=(-0.3, 3.6), cara="happy", gesto=None, reage=False)
    # a deixa calma do episódio: o Tião pequenino bate no like e no inscrever-se
    f = N.walk(c.t - 1.0, c.x(-2.35), 1.5); passos(c, c.t - 1.0, f); c.t = max(c.t, f)
    N.pose(f, 0.4, rs=74, re=10, hand_r="grip")

    def osso(cv, t):
        x, y = N.rig.hand_world(S._actor_pose(N, t), "r")
        cv.save(); cv.translate(x, y); cv.rotate(-18)
        for pt in ("l", "f"):
            for sx in (-1, 1):
                for sy in (-1, 1):
                    cv.drawCircle(sx * 0.21 * u, sy * 0.05 * u, 0.062 * u, P_line(0.045 * u) if pt == "l" else P_fill("#FBF3E0"))
            q = skia.Rect.MakeLTRB(-0.2 * u, -0.045 * u, 0.2 * u, 0.045 * u)
            cv.drawRect(q, P_line(0.045 * u) if pt == "l" else P_fill("#FBF3E0"))
        cv.restore()
    S.custom(osso, z=2.2)
    a, b = c.diz(cam=(-1.3, 5.0), cara="grin", gesto=None); T.turn(a + 0.2, -1)
    for q in (J, P):
        q.pose(a + 0.8, 0.2, facing=-1.0, orelha=0.6, abana=1.0); q.face(a + 0.8, "alegre")
    t0 = c.t
    a, b = c.diz(cam=(0.6, 6.7)); c.t = max(c.t, t0 + 8.6)
    L.walk(c.t - 2.2, c.x(2.7), 0.7); c.t += 0.9
    a, b = c.diz(cam=(0.9, 5.4), cara="alegre", reage=False); T.turn(a, 1)
    for q in (T, N):
        q.face(b - 0.5, "joy")
    J.face(b - 0.5, "alegre"); J.pose(b - 0.5, 0.2, facing=1.0)
    return c.fecha_cena(1.0)


def build_recado(k=1.0):
    c = Noite("ep4_19_recado", "quintal", 7, "O recado", k)
    S, u = c.S, c.u; S.fade_in = 0.5
    T = c.ator("tiao", -0.75, 1, 1.0, cara="happy")
    J = c.bicho("joaozinho", 0.2, 1, 1.4, "normal", senta=1.0, abana=0.3)
    P = c.bicho("pipoca", -2.2, 1, 1.4, "normal", senta=1.0); V = c.bicho("trovao", 1.6, -1, 0.9, "normal"); G = c.no_telhado("normal", senta=1.0, abana=0.2)
    c.roteiro("recado", [T, J], (0.0, 5.8), "terno"); c.cam(0.0, 6.0, t=0, zoom=0.92); c._corte = 99
    c.espera(0.4)
    c.diz(cam=None); a, b = c.diz(cam=(0.2, 3.0)); J.face(a, "triste"); J.pose(a, 0.5, orelha=-0.6)
    a, b = c.diz(cam=(-0.2, 4.4)); J.face(b - 1.0, "feliz"); J.pose(b - 1.0, 0.3, orelha=0.2, abana=0.8); T.look(a, gx=0, gy=0)
    # as três dicas, com letreiro
    dicas = []
    a, b = c.diz(cam=(-0.2, 5.0)); dicas.append((a + 1.2, b, "Bicho dentro de casa, porta fechada"))
    a, b = c.diz(cam=None); dicas.append((a + 0.2, a + (b - a) * 0.55, "Coleira com nome e telefone")); dicas.append((a + (b - a) * 0.6, b + 0.4, "Fique pertinho dele"))
    T.pose(a + (b - a) * 0.6, 0.5, rs=60, re=8); T.look(a + (b - a) * 0.6, gx=0.7, gy=0.6, head=8); T.arms(b + 0.6, "relax", 0.3)

    def draw(cv, t):
        for i, (t0, t1, s) in enumerate(dicas):
            if t0 <= t < t1:
                k = min(1, (t - t0) / 0.2) * min(1, (t1 - t) / 0.15); f = skia.Font(PR_FONT, 60); w = f.measureText(s)
                r = skia.Rect.MakeXYWH(W / 2 - w / 2 - 110, 90 - 30 * (1 - k), w + 180, 112)
                cv.drawRoundRect(r, 56, 56, P_fill("#1E1230", int(225 * k)))
                cv.drawCircle(r.left() + 58, r.centerY(), 40, P_fill("#FFC94A", int(255 * k)))
                n = skia.Font(PR_FONT, 56); cv.drawString(str(i + 1), r.left() + 58 - n.measureText(str(i + 1)) / 2, r.centerY() + 20, n, P_fill("#1E1230", int(255 * k)))
                cv.drawString(s, r.left() + 122, r.centerY() + 21, f, P_fill("#FBF8F3", int(255 * k)))
    S.custom(draw, screen=True)
    for d in dicas:
        S.sfx(d[0], "pop", 0.4)
    T.look(c.t, gx=0, gy=0, head=0)
    c.diz(cam=(-0.5, 3.8), cara="happy", gesto="offer")
    a, b = c.diz(cam=(0.1, 3.2), cara="alegre", reage=False); J.pula(a, 0.12, 0.3); T.face(b - 0.3, "joy")
    a, b = c.diz(cam=(0.75, 7.0)); c.lanternas_no_ceu(a + 0.5, 12); inscreva(S, a + 0.1)      # Tião pequeno bem no fim; a câmera abre para ele não tapar ninguém
    for q, x in ((P, -2.35), (T, -1.45), (J, -0.55), (V, 0.6)):       # no corte, a turma chega para a esquerda
        q.pose(a, 0, x=c.x(x))
    T.arms(c.t, "cheer", 0.25); T.jump(c.t, h=0.2); J.pose(c.t, 0.1, senta=0.0, abana=1.0); J.pula(c.t + 0.1, 0.2, 0.4); S.sfx(c.t, "plim", 0.5)
    c.diz(cam=None, cara="joy", gesto=None); J.pula(c.t + 0.3, 0.16, 0.4); T.jump(c.t + 0.5, h=0.15); c.espera(1.6)
    return c.fecha_cena(1.4, 0.6)


def build_creditos(k=1.0):
    c = Noite("ep4_20_creditos", "quintal", 0, "Créditos", k)
    S, u = c.S, c.u; S.fade_in = 0.5
    c.cam(0.2, 6.0, zoom=0.93, t=0); c.lanternas_no_ceu(-3, 18)
    S.custom(lambda cv, t: cv.drawRect(skia.Rect.MakeWH(c.st.W, c.st.H), P_fill("#1E1230", 120)), z=-5)
    J = c.bicho("joaozinho", 0.0, 1, 1.4, "feliz", abaixa=1.0, lid=1.0, rabo=0.2, scale=1.1)
    P = c.bicho("pipoca", -0.95, 1, 1.5, "feliz", abaixa=1.0, lid=1.0); V = c.bicho("trovao", 1.2, -1, 1.0, "feliz", abaixa=1.0, lid=1.0)
    L = [("Virada sem fogos", 110, "#FFC94A", 250), ("é virada sem medo.", 90, "#FBF8F3", 370), ("Escrito, animado e narrado em casa, com a voz do canal", 40, "#FBF8F3", 480)]
    S.custom(lambda cv, t: [_texto(cv, s, y, z, cor, min(1.0, max(0.0, (t - 0.5 - 0.6 * i) / 0.4)), 12) for i, (s, z, cor, y) in enumerate(L)], screen=True)
    S.t = 7.0
    c.fim(0.0, 0.8)
    return S


from seqs.ep2_a import FONT as PR_FONT  # noqa: E402
