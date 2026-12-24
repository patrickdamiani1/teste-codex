"""Prévia curta. EP06 · "E se você encontrasse o Papai Noel no dia do Natal?" """
import math
import skia
from rig import P_fill, P_line, C
from scene import Seq
from seqs.ep4_base import Noite
from natal import Treno, neve, lua, saco, presente, brilho, M

LARX, LARD = -1.75, 0.92      # centro e profundidade da lareira


def _janela_neve(c):
    """neve caindo do lado de fora da janela da sala"""
    k = c.st.ppm_at(1.55); x, y = c.st.at(0.35, 1.66, 1.55); r = skia.Rect.MakeXYWH(x - 0.36 * k, y - 0.42 * k, 0.72 * k, 0.72 * k)

    def draw(cv, t):
        cv.save(); cv.clipRect(r, doAntiAlias=True)
        for i in range(26):
            a = (i * 0.618) % 1; b = ((i * 0.381) % 1 + t * (0.13 + 0.05 * (i % 3))) % 1
            cv.drawCircle(r.left() + (a + 0.02 * math.sin(t * 1.5 + i)) * r.width(), r.top() + b * r.height(), (0.008 + 0.004 * (i % 3)) * k, P_fill("#FFFFFF", 235))
        cv.restore()
    c.S.custom(draw, z=-5)


def _fuligem(c, t0, x, y, r=0.8):
    def draw(cv, t):
        d = (t - t0) / 1.1
        if 0 <= d < 1:
            for i in range(16):
                a = i * 2.4; q = (1 - (1 - d) ** 3) * r * (0.5 + (i * 7 % 10) / 18)
                cv.drawCircle(x + math.cos(a) * q * c.u, y + math.sin(a) * q * 0.55 * c.u - 0.2 * d * c.u, (0.1 + 0.1 * d + 0.02 * (i % 4)) * c.u, P_fill("#8A7F8C", int(190 * (1 - d))))
    c.S.custom(draw, z=1.9)


def chegada(k=1.0):
    """1. a vila com neve; o trenó cruza o céu"""
    c = Noite("ep6p_1_vila", "vila_neve", 8, "Noite de Natal", k); S, u = c.S, c.u
    lua(c, 2.6, 4.1, 0.42); neve(S, 150, 14)
    c.S.keep_feet = False
    a, b = 0.35, 0
    a, b = c.fala("narr", "E se você encontrasse o Papai Noel no dia do Natal?")
    D = b + 0.45

    def onde(t):
        v = t / D
        return c.x(-7.2 + 11.6 * v), c.fl - (3.0 + 0.45 * math.sin(v * 2.6)) * u, -7 * math.cos(v * 2.6)
    Treno(c, onde, gente=(("noel", 0.1),), z=-20, scale=0.6)
    S.sfx(0.3, "guizos", 0.55); S.sfx(1.6, "guizos", 0.4)
    c.S.cut(0, c.x(-0.9), c.fl - 2.15 * u, 9.6 * u); c.S.move(0.05, D - 0.1, c.x(0.1), c.fl - 2.15 * u, 9.0 * u, ease="lin")
    c.t = b
    c.S.end(0.45); return S


def chamine(k=1.0):
    """2. duas pernas na chaminé; o Tião puxa e o Papai Noel cai"""
    c = Noite("ep6p_2_chamine", "sala_natal", 8, "Entalado", k, ceu=False); S, u = c.S, c.u
    _janela_neve(c)
    T = c.ator("tiao", 0.95, -1, 1.4, cara="surprised", pencil=0.0)
    kk = c.st.ppm_at(LARD) / u; px, py = c.st.at(LARX, 0, LARD)
    N = c.ator("noel", 0, 1, 0.5, cara="worried", scale=kk); N.pose(-1, 0, x=px, y=py - 0.3 * u, ls=170, rs=170, le=5, re=5); N.kname = "pernas"
    x0, y0 = c.st.at(LARX - 0.565, 1.085, LARD); x1, y1 = c.st.at(LARX + 0.565, 0.0, LARD)
    c.cam(-0.55, 4.9, t=0, zoom=0.95)
    S.sfx(0.0, "fof", 0.7); _fuligem(c, 0.02, px, py - 0.3 * u, 0.5)
    c.t = 0.25
    a, b = c.fala("noel", "Ho, ho, ho! Acho que eu entalei!")
    t = 0.0
    while t < b + 1.6:                        # as pernas balançam
        i = int(round(t / 0.2)); N.pose(t, 0.18, "sine", lt=(24 if i % 2 else -20), rt=(-20 if i % 2 else 24), lk=(30 if i % 2 else 4), rk=(4 if i % 2 else 30)); t += 0.2
    T.walk(0.5, c.x(-0.55), 1.3); T.look(0.3, gx=0.6, gy=0.0)
    c.t = b + 0.02
    a, b = c.fala("tiao", "Papai Noel?!")
    T.face(a, "shock"); T.jump(a, h=0.14)
    # puxa pelas botas
    p = b - 0.05
    T.pose(p, 0.25, "io", x=c.x(-0.95), rs=80, re=4, ls=86, le=2, lean=6, hand_l="grip", hand_r="grip"); T.face(p, "grit")
    for i in range(2):
        T.pose(p + 0.3 + i * 0.3, 0.14, "out", lean=-14); T.pose(p + 0.45 + i * 0.3, 0.12, lean=-2); S.sfx(p + 0.3 + i * 0.3, "stretch", 0.3)
    q = p + 1.0
    N.pose(q, 0, visible=0.0); des = N.rig.draw
    S.sfx(q, "pop", 0.8); S.sfx(q + 0.32, "boom", 0.5); _fuligem(c, q, px, py - 0.35 * u); c.tremor(q + 0.32, 0.4, 0.025)

    def recorta(cv, p_, **kw):
        cv.save(); cv.clipRect(skia.Rect.MakeLTRB(x0, y0, x1, y1), doAntiAlias=True); des(cv, p_, **dict(kw, shadow_y=None)); cv.restore()
    N.rig.draw = recorta
    # cai sentado no tapete
    F = c.ator("noel", -1.2, 1, 1.2, cara="shock", visible=0.0, scale=0.98); F.kname = "noel"
    F.pose(q, 0, visible=1.0); y_s = c.fl + c.desce("noel", "senta")
    F.pose(q, 0, y=c.fl - 0.35 * u, lt=60, lk=0, rt=70, rk=0, ls=-120, rs=120); F.pose(q + 0.02, 0.3, "in", y=y_s, x=c.x(-0.95), lt=86, lk=4, rt=90, rk=4)
    F.pose(q + 0.32, 0.08, "out", squash=0.86); F.pose(q + 0.4, 0.3, "back", squash=1.0, ls=-25, le=10, rs=25, re=10); F.face(q + 0.5, "grin")
    T.pose(q, 0.35, "out", x=c.x(0.75), rs=100, ls=-100, re=20, le=-20, lean=-10); T.pose(q + 0.38, 0.3, "back", lean=0, rs=30, ls=-30, re=20, le=-10); T.face(q, "shock"); T.face(q + 0.55, "joy"); T.pose(q, 0, hand_l="open", hand_r="open")
    S.sfx(q + 0.5, "guizos", 0.35)
    c.t = q + 0.85
    c._fecha(c.t); S.end(0.0); return S


def enfeite(k=1.0):
    """3. a Dona Cida aparece com o chinelo; o Papai Noel finge que é enfeite"""
    c = Noite("ep6p_3_enfeite", "sala_natal", 8, "Só um enfeite", k, ceu=False); S, u = c.S, c.u
    _janela_neve(c)
    N = c.ator("noel", 0.95, -1, 1.0, cara="shock"); T = c.ator("tiao", 0.0, -1, 1.3, cara="shock", pencil=0.0)
    D = c.ator("cida", -3.6, 1, 1.4, cara="annoyed", rs=150, re=20, hand_r="grip")
    K = S.prop("chinelo", c.x(-3.4), c.fl, z=1.45, scale=1.1); K.attach(-1, D, "r", dy=-0.05 * u, blend=0)
    c.cam(-0.55, 5.4, t=0, zoom=0.96)
    D.walk(0.0, c.x(-1.75), 1.7); c.t = 0.15
    a, b = c.fala("cida", "Que barulho é esse?")
    N.pose(a + 0.35, 0.12, "out", ls=-95, le=-80, rs=95, re=80, hand_l="open", hand_r="open"); N.face(a + 0.35, "grin"); N.auto_blink = False; N.look(a + 0.4, gx=0, gy=0)
    S.sfx(a + 0.4, "toim", 0.4)
    T.pose(a + 0.5, 0.2, "back", ls=-30, le=-10, rs=30, re=10)
    c.t = b + 0.05
    a, b = c.fala("tiao", "É só um enfeite, tia!")
    T.face(a, "grin"); T.pose(a + 0.1, 0.25, "back", ls=-95, le=-6)
    D.look(a + 0.4, gx=0.7, gy=0.0, head=6); D.face(a + 0.7, "smug"); D.pose(b - 0.2, 0.3, rs=30, re=20)
    N.pose(b - 0.35, 0.1, lid=1.0, eyes="open"); N.pose(b - 0.15, 0.1, lid=0.0); S.sfx(b - 0.3, "tik", 0.5)
    c.t = b + 0.25
    c._fecha(c.t); S.end(0.0); return S


def ajuda(k=1.0):
    """4. o pé machucado e o convite"""
    c = Noite("ep6p_4_ajuda", "sala_natal", 8, "Me ajuda?", k, ceu=False); S, u = c.S, c.u
    _janela_neve(c)
    N = c.sentado("noel", 0.05, 1, 1.0, cara="worried", ls=30, le=30, rs=50, re=30); T = c.ator("tiao", 1.3, -1, 1.2, cara="worried", pencil=0.0)
    S.custom(lambda cv, t: (cv.save(), cv.translate(c.x(-1.05), c.fl), cv.scale(M * u, M * u), saco(cv, 0, 0), cv.restore()), z=0.8)

    def faixa(cv, t):                         # curativo no pé
        P = N.snapshot(t); A = N.rig.leg_points(P, "r")[2]; q = N.rig.matrices(P)[0].mapXY(*A); m = 0.017 * u
        cv.save(); cv.translate(q.x(), q.y()); cv.scale(m, m)
        for r_, w in ((P_line(8.6), 0), (P_line(5, "#FFFDF5"), 0)):
            cv.drawLine(-1, -5, 9, -4, r_)
        cv.drawLine(2, -6.5, 3, -2.8, P_line(1.3, "#E2433C")); cv.drawLine(0.6, -4.4, 4.6, -4.8, P_line(1.3, "#E2433C")); cv.restore()
    S.custom(faixa, z=1.01)
    c.cam(0.3, 4.5, t=0, zoom=0.93); c.t = 0.08
    a, b = c.fala("noel", "Machuquei o pé. Você me ajuda a entregar os presentes?")
    N.look(a, gx=0.4, gy=0.8, head=6); m = a + (b - a) * 0.36
    N.look(m, gx=0.6, gy=0.0, head=0); N.face(m, "happy"); N.pose(m, 0.3, rs=75, re=15)
    T.face(m + 0.6, "surprised"); T.face(b - 0.35, "joy"); T.jump(b - 0.35, h=0.2); T.pose(b - 0.35, 0.2, "back", rs=140, re=10, ls=-140, le=-10)
    T.pose(b - 0.05, 0, gorro=1.0); S.sfx(b - 0.05, "pop", 0.6); S.sfx(b, "plim", 0.5)
    c.t = b + 0.5
    c._fecha(c.t); S.end(0.0); return S


def voando(k=1.0):
    """5. por cima da cidade nevada"""
    c = Noite("ep6p_5_voando", "ceu_neve", 8, "Voando", k); S, u = c.S, c.u
    lua(c, -1.9, 3.55, 0.42); S.keep_feet = False

    def nuvens(cv, t):
        for x, z, r, v in ((3.5, 2.7, 0.32, 1.5), (7.5, 3.6, 0.4, 1.9), (0.5, 3.9, 0.28, 1.2)):
            X = c.x((x - v * t + 7) % 14 - 7); Y = c.fl - z * u
            for dx, q in ((-0.9, 0.7), (0, 1.0), (0.95, 0.75), (0.4, 0.8)):
                cv.drawOval(skia.Rect.MakeXYWH(X + (dx - q) * r * u, Y - q * r * u * 0.7, 2 * q * r * u, 1.4 * q * r * u), P_fill("#C9D3F5", 215))
    S.custom(nuvens, z=-30)

    def onde(t):
        return c.x(-1.25 + 0.14 * t) , c.fl - (0.78 + 0.13 * math.sin(t * 2.4)) * u, -4 + 4 * math.sin(t * 2.4 + 1.2)
    R = Treno(c, onde, gente=(("noel", 0.42), ("tiao", -0.36)), z=1.0, scale=0.95); N, T = R.g["noel"], R.g["tiao"]
    T.pose(-1, 0, gorro=1.0); N.face(-1, "grin"); T.face(-1, "surprised")
    N.pose(-1, 0, rs=62, re=30, ls=30, le=60, hand_r="fist"); T.pose(-1, 0, rs=70, re=10, ls=-20, le=10)
    S.sfx(0.0, "whoosh_up", 0.6); S.sfx(0.2, "guizos", 0.45); S.sfx(1.9, "guizos", 0.4)
    c.t = 0.3
    a, b = c.fala("noel", "Segura firme, meu filho!")
    c.t = b + 0.05
    a, b = c.fala("tiao", "A gente tá voando!")
    T.face(a - 0.1, "joy"); T.pose(a - 0.1, 0.2, "back", rs=150, re=12, ls=-150, le=-12); S.sfx(b, "whoosh_down", 0.4)
    neve(S, 150, -420, 4)
    S.cut(0, c.x(0.15), c.fl - 1.95 * u, 7.0 * u); S.move(0.05, b + 0.3, c.x(0.4), c.fl - 2.0 * u, 6.5 * u, ease="lin")
    c.t = b + 0.4; S.end(0.0); return S


def presente_final(k=1.0):
    """6. o saco vazio... e a última caixinha"""
    c = Noite("ep6p_6_presente", "vila_neve", 9, "A última caixinha", k); S, u = c.S, c.u
    neve(S, 140, 10, 7); lua(c, 3.0, 4.6, 0.45)
    N = c.ator("noel", -0.95, 1, 1.0, cara="sad"); T = c.ator("tiao", 0.75, 1, 1.2, cara="sad", pencil=0.0, gorro=1.0); T.look(0, gx=0.2, gy=0.9, head=12)
    S.custom(lambda cv, t: (cv.save(), cv.translate(c.x(1.75), c.fl), cv.scale(M * u, M * u), saco(cv, 0, 0, 0.0), cv.restore()), z=0.9)
    c.cam(0.3, 5.2, t=0, zoom=0.94); c.t = 0.15
    a, b = c.fala("narr", "Mas, no fim, não sobrou nenhum presente pra ele.")
    N.look(a, gx=0.7, gy=0.2); q = b + 0.05
    N.face(q - 0.4, "smug"); N.pose(q - 0.4, 0.3, ls=-50, le=-30); N.pose(q, 0.35, "back", rs=72, re=18); T.turn(q + 0.1, -1); T.look(q + 0.15, gx=0.5, gy=0.1, head=0); T.face(q + 0.25, "surprised")

    def caixa(cv, t):
        if t < q:
            return
        x, y = N.rig.hand_world(S._actor_pose(N, t), "r"); e = min(1.0, (t - q) / 0.3)
        brilho(cv, x + 0.06 * u, y - 0.14 * u, 0.62 * u, t, e)
        cv.save(); cv.translate(x + 0.06 * u, y + 0.02 * u); cv.scale(M * u * e, M * u * e); presente(cv, 0, 0, 21, 17, "#3E7FD0", "#FFC94A"); cv.restore()
    S.custom(caixa, z=1.3); S.sfx(q, "plim", 0.7); S.sfx(q + 0.1, "guizos", 0.4)
    c.t = q + 0.3
    a, b = c.fala("noel", "Feliz Natal, Tião!")
    N.face(a, "joy"); T.face(a + 0.35, "joy"); T.jump(a + 0.4, h=0.16); T.pose(a + 0.4, 0.25, "back", rs=130, re=10, ls=-130, le=-10)
    c.t = b + 0.75
    c._fecha(c.t); S.end(0.0); S.fade_out = 0.4; return S


CENAS = [chegada, chamine, enfeite, ajuda, voando, presente_final]
