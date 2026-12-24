"""Prévia do EP06, parte da fábrica: o Tião escondido no saco e os duendes."""
import math
import skia
from rig import P_fill, P_line, OUT, filled, rrect_path
from seqs.ep4_base import Noite
from natal import neve, lua, M

BOCA = 47          # altura da boca do saco, em unidades do desenho


def saco_com_gente(S, u, onde, quem, k=1.35, z=1.2):
    """saco aberto com alguém dentro: fundo, a pessoa (só o que passa da boca) e a frente do saco.
    onde(t) -> (x, y, giro, achata); quem = [atores desenhados pelo saco]"""
    def draw(cv, t):
        x, y, g, a = onde(t); m = M * u * k
        cv.save(); cv.translate(x, y); cv.rotate(g); cv.scale(m, m * a)
        filled(cv, rrect_path(-21, -BOCA - 7, 21, -BOCA + 4, 5), "#7E2530", 1, outline=OUT - 0.6, band=False)
        cv.restore()
        for q in quem:
            p = S._actor_pose(q, t)
            if p.get("visible", 1) < 0.5:
                continue
            cv.save(); cv.clipRect(skia.Rect.MakeLTRB(x - 5 * u, y - 9 * u, x + 5 * u, y - (BOCA - 2) * m * a), doAntiAlias=True); q.rig.draw(cv, p, shadow_y=None); cv.restore()
        cv.save(); cv.translate(x, y); cv.rotate(g); cv.scale(m, m * a)
        q = skia.Path(); q.moveTo(-18, -BOCA); q.cubicTo(-40, -38, -36, 1, -21, 1); q.lineTo(21, 1); q.cubicTo(36, 1, 40, -38, 18, -BOCA); q.close()
        filled(cv, q, "#C2453C", 1)
        filled(cv, rrect_path(-22, -BOCA - 2, 22, -BOCA + 6, 4), "#FBF8F3", 1, outline=OUT - 0.6, band=False)
        cv.restore()
    S.custom(draw, z=z)


def _solto(S, a):
    """tira o ator da lista: quem desenha é o saco"""
    S.items = [i for i in S.items if i is not a]
    return a


def escondido(k=1.0):
    """o Papai Noel leva o saco pela neve; o Tião espia lá de dentro"""
    c = Noite("ep6p_e_saco", "vila_neve", 8, "Escondido no saco", k); S, u = c.S, c.u
    neve(S, 140, 14, 9); lua(c, 2.6, 4.1, 0.42)
    D = 2.2; x0, x1 = -0.35, 1.05
    N = c.ator("noel", x0, 1, 1.0, cara="happy", ls=-62, le=-8, hand_l="grip"); N.walk(0.0, c.x(x1), (x1 - x0) / D)
    T = _solto(S, c.ator("tiao", x0 - 1.15, 1, 1.0, cara="smug", pencil=0.0))
    xs = lambda t: c.x(x0 - 1.2) + (S._actor_pose(N, t)["x"] - c.x(x0))
    fundo, alto = c.fl + 0.62 * u, c.fl - 0.12 * u
    T.pose(-1, 0, y=fundo); T.pose(0.2, 0.28, "back", y=alto); T.look(0.5, gx=0.9, gy=0); T.look(0.95, gx=-0.9, gy=0); T.face(1.2, "grin"); T.look(1.25, gx=0.5, gy=0)
    T.pose(1.6, 0.16, "in", y=fundo); S.sfx(0.2, "pop", 0.6); S.sfx(1.6, "fof", 0.6)
    N.look(1.6, gx=-0.9, gy=0.1, head=-4); N.face(1.65, "surprised"); S.sfx(0.0, "guizos", 0.35)
    des = T.rig.draw

    def segue(cv, p, **kw):
        p["x"] = segue.x; p["walk"] = 0.0; des(cv, p, **kw)
    T.rig.draw = segue

    def onde(t):
        segue.x = xs(t); return xs(t), c.fl + 0.02 * u, 2.0 * math.sin(t * 9), 1.0 + 0.015 * math.sin(t * 18)
    saco_com_gente(S, u, onde, [T], z=1.1)
    S.cut(0, c.x(-0.55), c.fl - 1.15 * u, 5.0 * u); S.move(0.02, D, c.x(0.4), c.fl - 1.15 * u, 4.8 * u, ease="lin")
    c.t = D; S.end(0.0); return S


def fabrica(k=1.0):
    """a fábrica do Papai Noel: os duendes acham o Tião"""
    c = Noite("ep6p_f_fabrica", "fabrica_natal", 8, "A fábrica", k, ceu=False); S, u = c.S, c.u
    A = c.ator("duende", -1.75, 1, 1.0, cara="happy"); B = c.ator("duenda", 1.2, -1, 1.0, cara="happy"); N = c.ator("noel", 2.35, -1, 0.9, cara="happy")
    T = _solto(S, c.ator("tiao", -0.35, 1, 1.3, cara="grin", pencil=0.0, y=c.fl + 0.62 * u)); F = c.ator("tiao", -0.35, 1, 1.3, cara="joy", pencil=0.0, visible=0.0)
    c.cam(0.3, 5.9, t=0, zoom=0.96)
    T.pose(0.3, 0.25, "back", y=c.fl - 0.18 * u); S.sfx(0.3, "pop", 0.8); T.look(0.35, gx=0, gy=0)
    c.t = 0.2
    a, b = c.fala("duende", "Tem um menino dentro do saco!")
    A.face(a, "shock"); A.jump(a, h=0.16); A.pose(a + 0.1, 0.2, "back", rs=92, re=4, ls=-60, le=-30)
    B.face(a + 0.35, "shock"); B.jump(a + 0.4, h=0.18); B.pose(a + 0.4, 0.2, "back", ls=-140, rs=140, le=-10, re=10)
    N.face(a + 0.6, "surprised"); N.pose(a + 0.6, 0.25, "back", ls=-40, le=-50, rs=40, re=50)
    T.look(a + 0.5, gx=-0.8, gy=0); T.look(a + 1.0, gx=0.8, gy=0)
    q = b - 0.05                                  # pula para fora do saco
    T.pose(q, 0, visible=0.0); F.pose(q, 0, visible=1.0); F.pose(-1, 0, y=c.fl - 0.35 * u); F.pose(q, 0.18, "out", y=c.fl - 0.75 * u); F.pose(q + 0.18, 0.2, "in", y=c.fl)
    F.pose(q, 0.15, "out", rs=140, ls=-140, re=10, le=-10); S.sfx(q, "whoosh_up", 0.5); S.sfx(q + 0.38, "fof", 0.7)
    saco_com_gente(S, u, lambda t: (c.x(-0.35), c.fl - 0.04 * u, 1.6 * math.sin(t * 16) * (t < 0.5), 1.0 if t < q else max(0.35, 1 - (t - q) * 2.6)), [T], z=1.15)
    c.t = b + 0.2
    a, b = c.fala("tiao", "Uau! A fábrica do Papai Noel!")
    F.look(a + 0.1, gx=0.6, gy=-0.7, head=-6); F.face(a, "joy"); F.pose(a + 0.7, 0.3, "back", rs=70, ls=-70, re=30, le=-30)
    A.face(a + 0.5, "joy"); B.face(a + 0.6, "joy"); N.face(a + 0.4, "joy"); A.pose(a + 0.5, 0.3, rs=30, ls=-30, re=10, le=-10); B.pose(a + 0.7, 0.3, rs=40, ls=-40)
    c.t = b + 0.15
    c._fecha(c.t); S.end(0.0); return S


CENAS = [escondido, fabrica]
