"""EP03 · capítulos 5 a 8: o mundo parado, o abraço, a despedida, a volta, créditos e pós-créditos."""
import math, random
import skia
import props as PR
from scene import W, H
from rig import P_fill, P_line, C
from seqs.ep2_base import Cena
from seqs.ep2_a import _texto
from seqs.ep3_previa import tiao, aperta, silencio, passos, pombos, INF
from seqs.ep3_a import loc, mao, clique, flores, noite

ROXO = (0.86, 0.90, 1.12)


# ============================================================ capítulo 5
def build_sozinho(k=1.0):
    c = Cena("ep3_10_sozinho", "parquinho", 5, "Todo o tempo do mundo", k)
    S, u = c.S, c.u
    S.fade_in = 0.4
    S.para_tempo(-1.0, INF)
    pombos(c, ((-2.2, 2.8, 2.0, 0.25), (1.2, 3.1, 3.0, 0.22)))
    D = c.ator("davi", 1.9, -1, 1.2, cara="joy", ls=100, rs=120, re=10, lift=0.14 * u, lt=25, lk=35)
    T, R = tiao(c, -4.3, 1, cara="joy", rs=30, re=50, hand_r="grip")
    c.cam(0, 7.0, zoom=0.94)
    f = T.walk(0.1, c.x(-1.2), speed=2.6); passos(c, 0.1, f)
    c.espera(0.4)
    t0, t1 = c.n("No começo, foi a melhor ideia do mundo.", 0.0)
    T.jump(f + 0.1, h=0.35); T.jump(f + 0.95, h=0.3)
    c.t = max(c.t, f + 1.0)
    c.cam(-0.9, 4.4)
    T.pose(c.t, 0.25, "back", rs=138, re=2, ls=-120, le=-10)
    t0, t1 = c.fala("tiao", "O parquinho é só meu! Não tem fila!", 0.0)
    T.jump(t0 + 1.0, h=0.3)
    c.cam(0, 7.0, zoom=0.94, t=c.t)
    T.pose(c.t, 0.3, rs=30, re=50, ls=5, le=15)
    t0, t1 = c.n("Não tinha escola. Não tinha hora de dormir. Não tinha fim.", 0.2)
    a = T.walk(t0 + 0.2, c.x(0.9), speed=2.6); T.jump(a, h=0.3)
    b = T.walk(a + 0.8, c.x(-2.0), speed=2.6); passos(c, t0 + 0.2, b)
    c.t = max(c.t, b + 0.1)
    c.cam(-1.4, 4.2)
    T.turn(c.t, -1); T.arms(c.t, "relax", 0.2); T.pose(c.t + 0.1, 0.3, rs=62, re=118, ls=60, le=116); T.pose(c.t, 0.2, lid=1.0); T.auto_blink = False
    t0, t1 = c.fala("tiao", "Oito, nove, dez! Lá vou eu!", -0.1)
    T.pose(t1 - 0.8, 0.3, rs=30, re=50, ls=5, le=15, lid=0.0); T.turn(t1 - 0.7, 1); T.face(t1 - 0.6, "grin"); T.auto_blink = True
    c.cam(0.2, 6.8)
    S.hush(c.t - 0.2, 30)
    T.look(c.t, gx=0.9, gy=-0.1)
    t0, t1 = c.n("Mas ninguém tinha se escondido.", 0.1)
    T.face(t0 + 1.0, "neutral")
    f = T.walk(t0 + 1.3, c.x(1.05), speed=1.7); passos(c, t0 + 1.3, f)
    c.t = max(c.t, f)
    c.cam(1.5, 4.0)
    T.face(c.t, "grin"); T.pose(c.t, 0.25, ls=95, le=0); T.pose(c.t, 0, hand_l="point")
    t0, t1 = c.fala("tiao", "Achei você, Davi! Agora é a sua vez. Davi?", 0.5)
    T.pose(t1 - 0.7, 0.4, ls=5, le=15); T.face(t1 - 0.5, "worried")
    c.cam(1.2, 5.0, zoom=1.25)
    T.face(c.t + 0.6, "sad"); T.look(c.t + 0.6, gx=0.3, gy=0.8, head=8)
    c.n("É difícil brincar com quem não sai do lugar.", 0.7)
    silencio(c, t0 - 3, c.t)
    return c.fim(0.2, 0.5)


def build_show(k=1.0):
    c = Cena("ep3_10b_show", "vila", 7, "Respeitável público", k)
    S, u = c.S, c.u
    S.fade_in = 0.4
    S.para_tempo(-1.0, INF)
    pombos(c, ((-2.7, 2.7, 2.0, 0.3), (1.0, 3.0, 3.0, 0.25)))
    S.prop("cartaz", c.x(2.5), c.fl - 0.05 * u, z=0.6, pronto=1.0, scale=0.92)
    L = c.ator("lara", 1.35, 1, 1.2, cara="sad", ls=8, le=16, rs=20, re=30); L.look(-1, gx=0.6, gy=-0.2)
    H_ = c.ator("roberto", -2.75, 1, 1.0, cara="happy", ls=30, rs=-24, lt=22, rt=-20, rk=18)
    T, R = tiao(c, -0.8, 1, cara="grin", rs=30, re=50, hand_r="grip")
    c.cam(-0.6, 5.6, zoom=0.92)
    c.espera(0.5)
    T.arms(0.4, "relax", 0.2); T.pose(0.5, 0.3, "back", rs=138, re=2, ls=-120, le=-10)
    t0, t1 = c.fala("tiao", "Respeitável público! Com vocês, o incrível Tião!", 0.0)
    T.pose(t1 - 0.7, 0.35, "io", lean=26, rs=30, re=60, ls=-40, le=-10); T.pose(t1 + 0.2, 0.35, lean=0, rs=30, re=50, ls=5, le=15)
    S.hush(c.t, 6.0)
    c.cam(-0.6, 6.6, zoom=0.95)
    t0, t1 = c.n("Ele contou a melhor piada que sabia. Só faltou alguém pra rir.", 0.4)
    T.pose(t0 + 0.4, 0.3, rs=70, re=60); T.pose(t0 + 1.2, 0.3, rs=30, re=50, ls=60, le=60); T.pose(t0 + 2.0, 0.3, ls=5, le=15); T.face(t0 + 1.8, "joy")
    S.ri(T, t0 + 2.0, "tiao", 0.3)
    T.face(t1 - 0.2, "worried"); T.look(t1, gx=-0.8, gy=0)
    c.cam(1.2, 5.0)
    f = T.walk(c.t - 0.2, c.x(0.45), speed=1.3); passos(c, c.t - 0.2, f)
    c.t = f + 0.1
    T.face(c.t, "sad"); T.look(c.t, gx=0.8, gy=-0.3, head=-4)
    c.fala("tiao", "Lara... vamos pintar outro cartaz? Dessa vez, com você.", 0.7)
    c.cam(1.3, 4.6, zoom=0.86)
    T.look(c.t + 0.8, gx=0.3, gy=0.8, head=8)
    c.n("Ela não respondeu. Ela nem sabia que ele tinha perguntado.", 0.8)
    silencio(c, 0.0, c.t)
    return c.fim(0.2, 0.5)


def build_quebrou(k=1.0):
    c = Cena("ep3_11_quebrou", "praca_fonte", 7, "E o tempo não voltou", k)
    S, u = c.S, c.u
    S.fade_in = 0.4
    S.tom_parado = ROXO
    S.para_tempo(-1.0, INF)
    M = c.ator("luciana", 2.1, -1, 1.3, cara="happy", ls=-22, rs=24, re=25, lt=22, rt=-20, rk=18)
    S.prop("balloon", 0, 0, z=1.25, scale=1.7, col="#7CC48A").attach(-1.0, M, "r", blend=0.0)
    pombos(c, ((-1.6, 2.3, 1.0, 0.2), (-0.6, 2.8, 2.0, 0.2), (1.1, 2.5, 1.5, -0.2)))
    T, R = tiao(c, -0.6, 1, cara="happy", rs=58, re=72, hand_r="grip")
    c.cam(0.2, 6.6, zoom=0.86, dx=-0.1)
    T.look(0, gx=0.5, gy=0.3, head=5)
    c.t = 0.5
    a, b = c.n("Só que, um dia, ele apertou de novo. E o tempo não voltou.", 0.2)

    def tenta(q):
        R.key(q, 0.05, aperta=1.0, glow=0.6); R.key(q + 0.13, 0.1, aperta=0.0, glow=0.0)
        T.pose(q, 0.06, rs=54); T.pose(q + 0.1, 0.12, rs=58); S.sfx(q, "tok", 0.7)
    for q in (a + 1.7, a + 2.5, a + 3.1, a + 3.5, a + 3.8):
        tenta(q)
    T.face(a + 2.3, "surprised"); T.face(a + 3.2, "worried")
    c.cam(-0.5, 3.4, zoom=0.88)
    T.face(c.t, "scared")
    t0, t1 = c.fala("tiao", "Anda! Funciona! Por favor!", 0.1)
    for i in range(7):
        T.pose(t0 + i * 0.22, 0.2, "sine", rs=58 + (16 if i % 2 else -6))
        if i % 2:
            tenta(t0 + i * 0.22)
    c.cam(0.0, 7.0, zoom=1.0)
    T.pose(c.t - 0.2, 0.3, rs=30, re=50); T.look(c.t, gx=-0.8, gy=-0.3); T.turn(c.t + 0.1, -1)
    T.face(c.t, "shout"); T.pose(c.t + 0.1, 0.3, ls=70, le=110)
    c.fala("tiao", "Ei! Alguém me escuta?", 0.5)
    T.turn(c.t - 0.5, 1); T.pose(c.t - 0.3, 0.4, ls=5, le=15); T.face(c.t - 0.3, "worried"); T.look(c.t - 0.2, gx=0.7, gy=-0.4)
    c.n("Nem o vento respondeu.", 0.5)
    # o relógio da igreja
    t = c.t
    c._fecha(t - 0.12); c._cam = None
    S.cut(t - 0.12, 2235, 560, 1500); S.move(t + 0.3, 5.5, 2235, 440, 900, ease="lin")
    c.n("O relógio da igreja marcava três horas. E podia marcar três horas pra sempre.", 0.7)
    silencio(c, 0.0, c.t)
    return c.fim(0.2, 0.5)


def build_tia(k=1.0):
    c = Cena("ep3_12_tia", "sala_cida", 7, "A frase do avô", k)
    S, u = c.S, c.u
    S.fade_in = 0.5
    S.tom_parado = ROXO
    S.para_tempo(-1.0, INF)
    A = c.ator("cida", 0.75, -1, 1.2, cara="happy", ls=22, le=66, rs=48, re=58)
    p = S.prop("copo", 0, 0, z=1.45, cheio=1.0, scale=1.2); p.attach(-1, A, "r", dy=-0.04 * u, blend=0)
    T, R = tiao(c, -4.3, 1, cara="sad", rs=8, re=25, hand_r="grip")
    c.cam(-0.6, 6.4, zoom=0.9)
    f = T.walk(0.3, c.x(-0.55), speed=1.25); passos(c, 0.3, f)
    c.t = f + 0.3
    c.cam(0.0, 4.2)
    T.look(c.t - 0.3, gx=0.8, gy=-0.4, head=-6)
    c.fala("tiao", "Tia... eu quebrei o tempo.", 0.6)
    c.cam(-0.4, 3.2, zoom=0.88)
    T.look(c.t, gx=0.3, gy=0.6, head=6)
    c.fala("tiao", "Eu fiz uma coisa muito errada. Pode brigar comigo.", 0.4)
    T.look(c.t - 0.2, gx=0.8, gy=-0.5, head=-6)
    c.cam(0.35, 3.7, zoom=0.9)
    c.n("A Dona Cida sempre tinha uma resposta. Naquele dia, não tinha.", 0.4)
    c.cam(0.0, 4.2)
    T.face(c.t - 0.2, "sad"); T.pose(c.t, 0.4, ls=62, le=20); 
    c.fala("tiao", "Briga comigo, tia. Por favor.", 0.5)
    # senta no chão, encostado nela
    t = c.t
    T.pose(t, 0.4, ls=8, le=20)
    c.baixa(T, t + 0.2, "senta", 0.7); T.pose(t + 0.2, 0.7, rs=48, re=80); T.look(t + 0.5, gx=0.5, gy=0.5, head=9)
    S.sfx(t + 0.8, "fof", 0.4)
    c.cam(-0.1, 4.6, zoom=0.82)
    c.t = t + 1.1
    t0, t1 = c.n("Foi aí que ele virou o relógio. Atrás, com a letra do avô, tinha uma frase.", 0.2)
    R.key(t0 + 0.9, 0.2, "in", sx=0.05); R.key(t0 + 1.1, 0.2, "out", sx=1.0); S.sfx(t0 + 1.0, "tink", 0.5)
    T.face(t0 + 1.4, "surprised")
    # as costas do relógio, bem de perto
    ta = t1 + 0.1
    c.t = ta + 0.9
    t2, t3 = c.fala("tiao", "O tempo não se guarda. O tempo se vive.", 0.9)
    tb = c.t

    def verso(cv, t):
        if not ta <= t < tb:
            return
        a = min(1.0, (t - ta) / 0.35)
        cv.drawColor(C("#241A3A"))
        g = skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial((W / 2, 560), 900, [C("#5A4A86"), C("#241A3A")])); cv.drawPaint(g)
        cv.save(); cv.translate(W / 2, 585); z = (0.92 + 0.08 * a) * (1 + 0.012 * (t - ta)); cv.scale(z, z)
        cv.drawCircle(0, -505, 62, P_line(52)); cv.drawCircle(0, -505, 62, P_line(30, "#FFC94A"))
        r = skia.Rect.MakeLTRB(-60, -470, 60, -390); cv.drawRect(r, P_fill("#D9964A")); cv.drawRect(r, P_line(12))
        cv.drawCircle(0, 0, 420, P_fill("#FFC94A")); cv.drawCircle(0, 0, 420, P_line(14))
        cv.save(); q = skia.Path(); q.addCircle(0, 0, 413); cv.clipPath(q, doAntiAlias=True)
        cv.drawCircle(-60, -60, 440, P_line(70, "#FFDD85")); cv.restore()
        cv.drawCircle(0, 0, 352, P_line(5, "#C98A2E"))
        f = skia.Font(skia.Typeface("DejaVu Serif", skia.FontStyle.Italic()), 62)
        for i, s in enumerate(("O tempo", "não se guarda.", "O tempo", "se vive.")):
            v = min(1.0, max(0.0, (t - t2 - (0.0, 0.3, 1.5, 1.9)[i] + 0.5) / 0.4))
            w = f.measureText(s)
            y = -118 + i * 88 + (18 if i > 1 else 0)
            cv.drawString(s, -w / 2, y + 2, f, P_fill("#FFE9B0", int(200 * v))); cv.drawString(s, -w / 2, y, f, P_fill("#7A4A18", int(255 * v)))
        cv.restore()
    S.custom(verso, screen=True)
    c.cam(-0.2, 3.6, zoom=0.88, t=tb - 0.05)
    T.look(tb, gx=0.4, gy=-0.6, head=-6); T.face(tb, "sad")
    c.n("O avô também já tinha tentado segurar alguém.", 0.6)
    t = c.t
    c.cam(-0.2, 5.4, zoom=0.95)
    T.face(t, "determined"); c.baixa(T, t + 0.1, "pe", 0.4); T.pose(t + 0.1, 0.4, rs=20, re=40); T.look(t + 0.2, gx=0.8, gy=0, head=0)
    f = T.walk(t + 0.6, c.x(-4.4), speed=2.6); passos(c, t + 0.6, f)
    c.t = t + 2.0
    silencio(c, 0.0, c.t)
    return c.fim(0.1, 0.5)


# ============================================================ capítulo 6
def build_pode_ir(k=1.0):
    c = Cena("ep3_13_pode_ir", "quarto_bia", 7, "Pode ir", k)
    S, u = c.S, c.u
    S.fade_in = 0.4
    S.tom_parado = ROXO
    mala = S.prop("mala", c.x(2.25), c.fl + 0.02 * u, z=1.2); S.prop("teddy", c.x(2.25), c.fl - 0.85 * u, z=1.25, scale=1.15)
    B = c.ator("bia", 0.55, -1, 1.4, cara="grin", ls=62, le=12, rs=70, re=8)
    T, R = tiao(c, -4.0, 1, cara="worried", mao="l", ls=12, le=30, hand_l="grip")
    c.cam(-0.5, 6.0, t=0, zoom=0.88)
    f = T.walk(0.0, c.x(-1.2), speed=2.0); passos(c, 0, f)
    c.t = 1.1
    a, b = c.fala("tiao", "Bia? Bia, fala comigo!", 0.4)
    T.look(a, gx=0.8, gy=-0.6, head=-9)
    c.t = max(c.t, f + 0.2)
    c.cam(-0.15, 4.4, zoom=0.88)
    c.n("Ela ainda estava lá, de braços abertos. Esperando.", 0.3)
    c.cam(-0.3, 4.6, zoom=0.9)
    T.face(c.t - 0.2, "sad")
    t0, t1 = c.n("Dessa vez, ele deu os três passos.", 0.1)
    for i in range(3):
        T.pose(t0 + 0.5 + i * 0.75, 0.5, "sine", x=c.x(-1.2 + (i + 1) * 0.393)); S.sfx(t0 + 0.95 + i * 0.75, "step", 0.7)
    g = t0 + 2.75
    T.pose(g, 0.5, "io", rs=80, re=10, ls=62, le=20, lean=5); T.pose(g + 0.3, 0.4, "io", head_rot=9, lid=1.0); T.auto_blink = False
    S.sfx(g + 0.4, "fof", 0.5)
    c.t = max(c.t, g + 1.2)
    c.cam(0.1, 3.7, zoom=0.92)
    c.n("Mas o abraço veio pela metade.", 0.5)
    c.n("Porque quem está parado não abraça de volta.", 1.0)
    # a conversa
    c.cam(0.1, 4.4, zoom=0.88)
    T.pose(c.t - 0.3, 0.3, lid=0.0, head_rot=-6); T.auto_blink = True; T.look(c.t - 0.2, gx=0.6, gy=-0.7)
    c.fala("tiao", "Eu parei tudo pra você não ir embora.", 0.5)
    T.look(c.t - 0.3, gx=0.3, gy=0.5, head=6)
    c.fala("tiao", "E você foi embora do mesmo jeito.", 0.7)
    c.cam(0.0, 3.2, zoom=0.88)
    c.fala("tiao", "Eu fiquei com medo de você me esquecer.", 0.7)
    c.cam(0.1, 4.4, zoom=0.86)
    T.look(c.t - 0.3, gx=0.6, gy=-0.7, head=-7)
    c.fala("tiao", "Mas eu não quero você assim. Eu quero você rindo. Mesmo que seja longe.", 0.6)
    T.face(c.t - 0.2, "happy"); T.pose(c.t - 0.2, 0.3, brow=0.5, brow_ang=-17)
    c.fala("tiao", "Pode ir, Bia. Eu deixo.", 0.5)
    # solta o relógio
    t = c.t
    c.cam(0.1, 3.4, zoom=0.9)
    t0, t1 = c.n("E ele soltou o relógio.", 0.0)
    q = t0 + 1.0
    T.pose(q - 0.05, 0.1, ls=50, le=20); T.pose(q - 0.05, 0, hand_l="open"); T.pose(q + 0.3, 0.4, ls=62, le=26)
    fx, fy = c.x(-0.42), c.fl - 0.06 * u
    T.pose(q + 0.4, 0.4, head_rot=9, lid=1.0); T.auto_blink = False
    R.move(q, 0.42, fx, fy, rot=70, ease="in"); R.move(q + 0.42, 0.2, fx - 0.12 * u, fy, rot=96, arc=0.1 * u, ease="lin")
    S.sfx(q + 0.42, "clank", 0.8); S.sfx(q + 0.62, "tink", 0.4)
    t1 = max(t1, q + 1.4) + 1.6
    for i, d in enumerate((-1.5, -0.75)):
        S.sfx(t1 + d, "tik", 1.0); R.key(t1 + d, 0.08, hora=30.0 * (i + 1)); R.key(t1 + d, 0.1, glow=0.8); R.key(t1 + d + 0.2, 0.3, glow=0.2)
    silencio(c, 0.0, t1)
    S.para_tempo(-1.0, t1, (fx, fy)); S.sfx(t1, "plim", 0.9); S.sfx(t1 + 0.05, "sting_up", 0.5)
    R.key(t1, 0.2, glow=1.0); R.key(t1 + 1.0, 1.0, glow=0.0); R.key(t1, 40, "lin", hora=1500.0)
    g = lambda x: loc(c, x)
    # agora ela abraça de volta
    B.pose(0.12, 0.45, "back", rs=44, re=44, ls=40, le=48, lean=6); B.face(0.1, "joy")
    S.sfx(t1 + 0.4, "fof", 0.6)
    T.face(t1 + 0.45, "surprised"); T.pose(t1 + 0.45, 0.15, lid=0.0); T.face(t1 + 1.2, "joy")
    c.cam(0.1, 4.2, t=t1 + 0.9, zoom=0.84)
    c.t = t1 + 1.7
    c.fala("bia", "Nossa! Que abraço forte!", 0.1)
    c.fala("tiao", "Não solta ainda.", 0.2)
    c.fala("bia", "Eu não ia soltar.", 0.2)
    c.cam(0.1, 4.8, zoom=0.86)
    f = max(S.ri(B, c.t - 0.2, "luciana", 0.75), S.ri(T, c.t + 0.3, "tiao", 0.7))
    c.t = f + 0.1
    B.pose(g(c.t - 0.3), 0.4, lean=0, rs=52, re=30, ls=30, le=30); T.pose(c.t - 0.3, 0.4, lean=0, head_rot=-7, x=c.x(-0.2), rs=30, re=40, ls=10, le=20)
    B.look(g(c.t), gx=0.6, gy=0.5, head=8); B.face(g(c.t), "worried"); T.look(c.t, gx=0.6, gy=-0.7); T.face(c.t, "happy")
    c.fala("bia", "Você tá chorando?", 0.1)
    c.cam(-0.2, 3.2)
    T.face(c.t, "joy")
    c.fala("tiao", "Tô. Mas é de um jeito bom.", 0.4)
    # as três horas que faltavam
    t = c.t
    c.cam(0.0, 5.6, zoom=0.88)
    T.pose(t - 0.12, 0, x=c.x(-0.55)); R.key(t - 0.12, 0, visible=0.0)
    for a, z in ((T, t), (B, g(t))):
        a.arms(z - 0.12, "relax", 0.01); a.look(z, gx=0.7, gy=0, head=0); a.face(z, "happy")
    c.baixa(T, t - 0.12, "senta", 0.01); c.baixa(B, g(t) - 0.12, "senta", 0.01)
    T.pose(t - 0.1, 0.01, ls=20, le=48, rs=26, re=56); B.pose(g(t) - 0.1, 0.01, ls=20, le=48, rs=26, re=56)
    tr = c.luz("#FFC98A", chaves=((0, 0.0), (t, 0.0), (t + 24, 0.75)))
    t0, t1 = c.n("Ainda faltavam três horas. E eles não desperdiçaram nem um minuto.", 0.1)
    B.pose(g(t0 + 0.6), 0.4, rs=120, re=20); T.face(t0 + 1.0, "joy"); S.ri(T, t0 + 1.2, "tiao", 0.35); B.pose(g(t0 + 2.4), 0.4, rs=26, re=56)
    T.pose(t0 + 2.8, 0.3, ls=-100, le=-20, rs=110, re=10); B.face(g(t0 + 3.0), "joy"); S.ri(B, t0 + 3.3, "luciana", 0.35)
    T.pose(t0 + 4.4, 0.4, ls=20, le=48, rs=26, re=56)
    c.cam(0.0, 4.0)
    B.face(g(c.t), "grin"); B.pose(g(c.t + 0.6), 0.4, rs=150, re=10); B.pose(g(c.t + 2.4), 0.4, rs=26, re=56)
    c.fala("bia", "Lembra da semana em que tudo caía pra cima?", 0.0)
    T.face(c.t, "joy"); T.pose(c.t + 0.3, 0.25, ls=-120, le=-10, rs=138, re=2); T.pose(c.t + 2.6, 0.4, ls=20, le=48, rs=26, re=56)
    c.fala("tiao", "Lembro! A geladeira inteira foi parar no teto!", -0.2)
    c.t = max(S.ri(B, c.t, "luciana", 0.7), S.ri(T, c.t + 0.3, "tiao", 0.6)) + 0.1
    c.cam(0.3, 3.8, zoom=0.88)
    B.face(g(c.t), "happy"); T.face(c.t, "happy")
    c.fala("bia", "Me liga no domingo? Toda semana, às três da tarde.", 0.1)
    c.fala("tiao", "Combinado. Três da tarde agora é nossa.", 0.4)
    c.cam(0.0, 5.6, zoom=0.88)
    c.n("Passou rápido. O tempo bom sempre passa rápido.", 0.7)
    return c.fim(0.2, 0.6)


# ============================================================ capítulo 7
def build_onibus(k=1.0):
    c = Cena("ep3_14_onibus", "praca_fonte", 5, "Seis horas", k)
    S, u = c.S, c.u
    S.fade_in = 0.5
    OX = 1.75

    def seis(cv, t):                # o relógio da igreja, agora às seis
        cv.drawRect(skia.Rect.MakeLTRB(2222, 428, 2278, 484), P_fill("#ffdba3"))
        for y0, y1, w in ((432, 484, 10), (468, 512, 12)):
            cv.drawRect(skia.Rect.MakeLTRB(2236 - w / 2, y0, 2236 + w / 2, y1), P_fill("#56302f"))
    S.custom(seis, z=-25)
    fundo = S.prop("onibus_fundo", c.x(OX), c.fl - 0.03 * u, z=0.3)
    bus = S.prop("onibus", c.x(OX), c.fl - 0.03 * u, z=0.6, porta=1.0, roda=0.0)
    pombos(c, ((-2.6, 2.6, 2.0, 0.25), (-0.6, 3.1, 3.0, 0.22)))
    for f in flores(c, -2.9):
        f.z = 0.25
    A = c.ator("cida", -2.0, 1, 1.2, cara="worried", ls=20, le=60, rs=26, re=70)
    D = c.ator("davi", -2.75, 1, 1.3, cara="joy")
    bal = S.prop("balloon", 0, 0, z=1.25, scale=1.7, col="#E8434A"); bal.attach(-1, D, "l", blend=0); D.pose(-1, 0, ls=40, le=60)
    T = c.ator("tiao", -1.15, 1, 1.6, cara="happy")
    R = S.prop("relogio", 0, 0, z=1.9, scale=1.25, hora=20.0, glow=0.0, aperta=0.0, visible=0.0); R.attach(-1, T, "r", dy=0.02 * u, blend=0)
    B = c.ator("bia", 0.05, -1, 1.4, cara="happy")
    mala = S.prop("mala", c.x(0.55), c.fl + 0.02 * u, z=1.3)
    c.cam(0, 7.0, zoom=0.94)
    c.espera(0.6)
    c.n("Quase seis da tarde, na praça da fonte.", 0.1)
    c.cam(-1.0, 4.6)
    A.pose(c.t, 0.3, rs=78, re=20)
    c.fala("cida", "Pegou o casaco? Pegou o lanche? Pegou juízo?", 0.0)
    A.arms(c.t, "relax", 0.4)
    B.face(c.t, "grin")
    c.fala("bia", "Peguei tudo, tia. Até demais!", 0.0)
    c.cam(-2.0, 4.0)
    D.jump(c.t + 0.1, h=0.2); A.look(c.t, gx=-0.7, gy=0.4)
    c.fala("davi", "Traz um presente pra mim!", 0.1)
    A.look(c.t, gx=0.6, gy=0.0); A.face(c.t, "happy")
    c.cam(-2.5, 3.6, zoom=0.88)
    c.n("O balão do Davi tinha voltado a ser vermelho. A flor e a planta também tinham voltado.", 0.2)
    # o presente
    t = c.t
    c.cam(-0.55, 3.6, zoom=0.92)
    T.pose(t, 0.35, rs=8, re=70); R.key(t + 0.4, 0, visible=1.0); T.pose(t + 0.4, 0, hand_r="grip"); T.pose(t + 0.45, 0.4, rs=82, re=10)
    S.sfx(t + 0.45, "plim", 0.6); R.key(t + 0.45, 0.3, glow=0.9); R.key(t + 1.4, 1, glow=0.2)
    T.look(t + 0.4, gx=0.7, gy=-0.6, head=-6)
    B.look(t + 0.5, gx=0.6, gy=0.6, head=8); B.face(t + 0.6, "surprised")
    c.t = t + 0.9
    c.fala("tiao", "Toma. É pra você.", 0.1)
    c.fala("bia", "O relógio do vovô?", 0.1)
    t = c.t
    B.pose(t - 0.2, 0.35, rs=52, re=20); B.pose(t + 0.1, 0, hand_r="grip"); R.attach(t + 0.15, B, "r", dy=0.02 * u, blend=0.25)
    B.pose(t + 0.4, 0.4, rs=50, re=78); T.pose(t + 0.5, 0.4, rs=10, re=20)
    t0, t1 = c.fala("tiao", "É pra você lembrar de voltar. Só não aperta o botão.", 0.0)
    B.face(t0 + 1.2, "happy"); T.arms(t1 - 1.3, "point", 0.25); T.face(t1 - 1.2, "determined")
    B.face(c.t - 0.2, "surprised")
    c.fala("bia", "Por quê?", 0.1)
    T.arms(c.t - 0.2, "shrug", 0.3); T.face(c.t - 0.1, "smug")
    c.fala("tiao", "É uma longa história.", 0.3)
    T.arms(c.t - 0.2, "relax", 0.3)
    # o sino: seis badaladas
    t = c.t
    c._fecha(t - 0.12); c._cam = None
    S.cut(t - 0.12, 2235, 500, 1300); S.move(t + 0.2, 2.2, 2235, 460, 1050, ease="lin")
    for i in range(6):
        S.sfx(t + 0.1 + i * 0.75, "ding", 0.8)
    c.t = t + 2.6
    c.cam(-0.5, 4.0)
    B.pose(c.t - 0.3, 0, rs=12, re=30); R.key(c.t - 0.2, 0, visible=0.0)
    B.pose(c.t + 0.2, 0.6, "io", x=c.x(-0.28)); B.pose(c.t + 0.6, 0.4, rs=44, re=44, ls=40, le=48, lean=6); B.face(c.t + 0.6, "joy")
    T.pose(c.t + 0.5, 0.4, rs=80, re=10, ls=62, le=20, lean=4); T.face(c.t + 0.6, "joy"); S.sfx(c.t + 0.8, "fof", 0.5)
    c.t += 1.4
    c.fala("bia", "Tchau, Tião. Eu te amo, viu?", 0.2)
    B.pose(c.t - 0.2, 0.4, lean=0, rs=10, re=16, ls=8, le=16); T.pose(c.t - 0.2, 0.4, lean=0, rs=10, re=16, ls=8, le=16); B.face(c.t - 0.1, "happy")
    T.look(c.t, gx=0.7, gy=-0.6, head=-5); T.face(c.t, "happy")
    t0, t1 = c.fala("tiao", "Eu também te amo. Agora vai, senão você perde o ônibus!", 0.0)
    T.arms(t1 - 1.6, "point", 0.25)
    # embarca
    t = c.t
    c.cam(0.2, 6.8, zoom=0.98, t=t - 0.3)
    T.arms(t, "relax", 0.3)
    m = c.anda(B, t - 0.2, 0.5, speed=1.4); passos(c, t - 0.2, m)
    mala.move(m - 0.1, 0.4, c.x(0.56), c.fl - 0.2 * u); mala.key(m + 0.2, 0.15, alpha=0.0)
    B.pose(m, 0.35, lift=0.3 * u); B.pose(m + 0.3, 0.2, alpha=1.0); B.pose(m + 0.42, 0, visible=0.0)
    bus.key(m + 0.6, 0.5, porta=0.0); S.sfx(m + 0.6, "door", 0.7)
    J = c.ator("bia", 1.05, -1, 0.45, cara="happy", legs="hidden", y=c.fl - 0.12 * u, visible=0.0, shadow=0.0)
    J.pose(m + 1.1, 0, visible=1.0); J.pose(m + 1.1, 0.7, x=c.x(2.05)); J.turn(m + 1.1, 1, 0.01); J.turn(m + 1.9, -1)
    # parte
    v = m + 2.6
    S.sfx(v - 0.5, "pour", 0.35); S.sfx(v, "whoosh_down", 0.4)
    d = 6.0 * u
    for q in (fundo, bus):
        x, y = q.pos(v); q.move(v, 3.4, x + d, y, ease="in")
    J.pose(v, 3.4, "in", x=J.get("x", v) + d)
    bus.key(v, 3.4, "in", roda=760.0)
    for a, z in ((J, 0.0), (T, 0.1), (D, 0.3), (A, 0.2)):       # tchau com a mão
        for i in range(12):
            a.pose(m + 1.9 + z + i * 0.3, 0.28, "sine", **{"rs": 150 + (16 if i % 2 else -16), "re": 10})
    T.walk(v + 0.4, c.x(-0.2), speed=0.8)
    c.t = v + 3.3
    for a in (T, D, A):
        a.arms(c.t, "relax", 0.6)
    D.pose(c.t, 0.5, ls=40, le=60)
    c.anda(A, c.t - 0.4, -0.95, speed=1.0)
    c.cam(-0.6, 5.2, zoom=0.86)
    T.look(c.t, gx=0.9, gy=-0.1); T.face(c.t, "sad"); T.face(c.t + 1.0, "happy")
    c.t += 0.9
    A.look(c.t - 0.2, gx=0.7, gy=0.5, head=5)
    c.fala("cida", "Você queria que o tempo parasse agora?", 0.5)
    c.cam(-0.35, 3.4, zoom=0.88)
    T.look(c.t - 0.2, gx=0.7, gy=-0.3, head=-4)
    c.fala("tiao", "Não, tia. Eu quero que ele ande. Que é pra ela voltar.", 0.9)
    return c.fim(0.2, 0.7)


# ============================================================ capítulo 8
def build_andou(k=1.0):
    c = Cena("ep3_15_andou", "quarto_tiao", 3, "O tempo andou", k)
    S, u = c.S, c.u
    S.fade_in = 0.4
    dias = [(0, 0.0)]
    for i in range(4):
        t = 1.0 + i * 1.5
        dias += [(t, 0.0), (t + 0.5, 0.85), (t + 1.0, 0.85), (t + 1.45, 0.0)]
    c.luz("#7F8ED6", chaves=dias)
    S.prop("teddy", c.x(-2.6), c.fl - 0.78 * u, z=0.5, scale=1.15)
    T = c.ator("tiao", -0.3, 1, 1.5, cara="neutral")
    fone = S.prop("phone", 0, 0, z=1.7, visible=0.0); fone.attach(-1, T, "r", blend=0)
    c.cam(0.1, 6.0, zoom=0.86)
    c.espera(0.4)
    t0, t1 = c.n("E o tempo andou. Veio a segunda. Veio o frio. Veio a saudade, um pouquinho por dia.", 0.1)
    c.anda(T, t0 + 0.6, 1.3, speed=0.9); T.face(t0 + 2.0, "worried"); c.anda(T, t0 + 2.6, -1.2, speed=0.9); T.look(t0 + 5.2, gx=0.6, gy=0.5, head=6); T.face(t0 + 5.0, "sad")
    c.t = max(c.t, 7.0)
    t = c.t
    S.sfx(t, "ding", 0.6); S.sfx(t + 0.35, "ding", 0.5)
    fone.key(t + 0.5, 0, visible=1.0); T.arms(t + 0.4, "phone", 0.3); T.face(t + 0.3, "joy"); T.turn(t + 0.3, 1)
    c.cam(-1.0, 3.8, zoom=0.9)
    c.t = t + 1.0
    T.look(c.t, gx=0.3, gy=0, head=0)
    t0, t1 = c.fala("tiao", "Bia! Eu tirei dez na prova!", 0.0)
    T.jump(t0 + 0.5, h=0.2)
    t0, t1 = c.fala("bia", "Dez? Quem é você, e o que fez com o meu irmão?", -0.2)
    T.face(t0 + 0.5, "grin")
    c.t = S.ri(T, c.t, "tiao", 0.8) + 0.1
    return c.fim(0.2, 0.4)


def build_cartaz2(k=1.0):
    c = Cena("ep3_15b_cartaz2", "escola", 3, "A tarde inteira", k)
    S, u = c.S, c.u
    q = S.prop("cartaz", c.x(0.1), c.fl - 0.02 * u, z=0.8, pronto=0.25)
    T = c.ator("tiao", -0.95, 1, 1.5, cara="grin"); L = c.ator("lara", 1.15, -1, 1.4, cara="grin")
    for a, lado, d in ((T, "r", 0.0), (L, "r", 0.35)):
        p = S.prop("pencil", 0, 0, z=1.7, scale=1.8); p.attach(-1, a, lado, dy=-0.03 * u, blend=0)
        for i in range(22):
            a.pose(d + i * 0.4, 0.38, "sine", rs=98 + (18 if i % 2 else -16), re=0)
    q.key(0.3, 9.0, "lin", pronto=1.0)
    c.luz("#FFD9A0", chaves=((0, 0.0), (9, 0.7)))
    c.cam(0.1, 6.0, zoom=0.92)
    c.espera(0.4)
    c.n("Teve cartaz novo, também. Esse levou a tarde inteira.", 0.0)
    c.cam(0.1, 4.6)
    L.face(c.t, "surprised")
    c.fala("lara", "Tião! Você borrou o sol!", -0.2)
    T.face(c.t, "smug")
    c.fala("tiao", "Não fui eu! Foi a sua manga!", -0.2)
    t = c.t
    for a in (T, L):
        a.face(t, "joy"); a.arms(max(t, 9.3), "relax", 0.3)
    f = max(S.ri(L, t, "lara", 0.8), S.ri(T, t + 0.3, "tiao", 0.7))
    c.cam(0.1, 6.0, zoom=0.9)
    c.t = f - 0.4
    c.n("Ficou todo torto. Foi o melhor cartaz do mundo.", 0.6)
    return c.fim(0.2, 0.4)


def build_volta(k=1.0):
    c = Cena("ep3_16_volta", "sala_cida", 5, "Um, dois, três", k)
    S, u = c.S, c.u
    S.fade_in = 0.4
    S.prop("planta", c.x(-2.5), c.fl + 0.02 * u, z=0.6, scale=1.15)
    T = c.ator("tiao", -1.35, -1, 1.5, cara="neutral")
    A = c.ator("cida", -2.6, 1, 1.2, cara="happy", ls=22, le=66, rs=28, re=70)
    B = c.ator("bia", 4.5, -1, 1.4, cara="grin")
    mala = S.prop("mala", c.x(4.9), c.fl + 0.02 * u, z=1.3)
    c.cam(-0.4, 6.6, zoom=0.94)
    c.espera(0.5)
    c.n("Até que, numa tarde qualquer, a porta abriu.", 0.0)
    t = c.t - 0.3
    S.sfx(t, "door", 0.8)
    f = c.anda(B, t + 0.2, 1.15, speed=1.8); mala.move(t + 0.4, f - t - 0.4 + 0.1, c.x(1.75), c.fl + 0.02 * u, ease="sine"); passos(c, t + 0.2, f)
    T.face(t + 0.2, "surprised"); T.turn(t + 0.5, 1); A.face(t + 0.3, "surprised"); A.face(t + 1.2, "joy")
    c.t = f - 0.1
    c.cam(-0.3, 6.2)
    B.arms(f, "relax", 0.2); B.pose(f, 0.4, "back", ls=62, le=12, rs=70, re=8)
    c.fala("bia", "Cheguei!", -0.2)
    T.face(c.t - 0.2, "joy"); T.jump(c.t - 0.2, h=0.25)
    c.fala("tiao", "Bia!", 0.0)
    # três passos
    t0, t1 = c.n("Um. Dois. Três.", 0.0)
    p = max(0.55, (t1 - t0) / 3)
    for i in range(3):
        T.pose(t0 + i * p, p * 0.8, "sine", x=c.x(-1.35 + (i + 1) * 0.65)); S.sfx(t0 + i * p + p * 0.7, "step", 0.8)
    h = t0 + 3 * p - 0.1
    T.pose(h - 0.2, 0.35, rs=80, re=10, ls=62, le=20, lean=5); T.pose(h, 0.3, head_rot=8)
    B.pose(h + 0.05, 0.35, "back", rs=44, re=44, ls=40, le=48, lean=6); B.face(h, "joy")
    S.sfx(h + 0.1, "fof", 0.7); S.sfx(h + 0.2, "plim", 0.7)
    c.t = max(S.ri(B, h + 0.5, "luciana", 0.7), S.ri(T, h + 0.8, "tiao", 0.7)) - 0.4
    A.arms(h + 0.3, "cheer", 0.3)
    c.cam(0.7, 4.0, zoom=0.9)
    c.n("Você não pode parar o tempo. Ninguém pode.", 0.3)
    A.arms(c.t - 0.5, "relax", 0.3)
    c.cam(0.4, 5.6, zoom=0.72, dx=0.3)
    c.anda(A, c.t - 0.3, -0.45, speed=0.9); A.pose(c.t + 2.0, 0.5, rs=74, re=10, ls=60, le=20)
    c.n("Mas você pode dar os três passos, enquanto o abraço ainda abraça de volta.", 1.6)
    return c.fim(0.4, 0.9)


def build_creditos(k=1.0):
    c = Cena("ep3_17_creditos", "praca_fonte", 5, "Créditos", k)
    S = c.S
    S.bg_layer = False
    lin = [("E Se Você Pudesse Parar o Tempo?", 54, "#FFC94A"), ("", 24, None),
           ("Uma animação original", 34, "#FBF8F3"),
           ("Personagens: Tião, Bia, Dona Cida, Lara e Davi", 34, "#FBF8F3"),
           ("Cenários em Blender · Personagens em Skia · Montagem em FFmpeg", 30, "#B5E0DA"),
           ("Voz do criador do canal, gerada com IA · Música e efeitos originais", 30, "#B5E0DA"),
           ("Risadas: gravações reais de domínio público", 30, "#B5E0DA"), ("", 20, None),
           ("Nenhum bolo se perdeu nesta história.", 36, "#F08A78")]
    rnd = random.Random(5)
    ceu = [(rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(1.5, 3.5), rnd.uniform(0, 6.3)) for _ in range(120)]

    def draw(cv, t):
        cv.drawColor(C("#1B1530"))
        for x, y, r, ph in ceu:
            cv.drawCircle(x, y, r, P_fill("#FBF3D8", int(190 * (0.5 + 0.5 * math.sin(t * 1.5 + ph)))))
        for x, hh in ((230, t * 45), (W - 230, t * 45)):
            cv.save(); cv.translate(x, 300); cv.rotate(math.sin(t * 2) * 12)
            PR.DRAW["relogio"](cv, 1000, dict(hora=hh, glow=0.4)); cv.restore()
        _texto(cv, "FIM", 300 - 18 * math.exp(-4 * t) * math.cos(9 * t), 180, "#FFC94A", min(1.0, t / 0.8), 22)
        y = 440
        for i, (s, z, cor) in enumerate(lin):
            if cor:
                _texto(cv, s, y, z, cor, min(1.0, max(0.0, (t - 0.9 - i * 0.35) / 0.6)))
            y += z + 26
    S.custom(draw, screen=True)
    S.sfx(0.2, "plim", 0.5)
    S.t = 12.0
    S.end(0.0)
    S.fade_in, S.fade_out = 0.4, 0.8
    return S


def build_pos(k=1.0):
    c = Cena("ep3_18_pos", "escola", 2, "Só dessa vez", k)
    S, u = c.S, c.u
    S.fade_in = 0.5
    M = c.sentado("luciana", -2.1, 1, 1.0, cara="neutral", ls=40, le=50, rs=50, re=50)
    N = c.sentado("roberto", 2.6, -1, 1.0, cara="bored", ls=40, le=50, rs=40, re=60)
    B = c.ator("bia", 0.0, 1, 1.4, cara="worried", ls=30, le=60, rs=60, re=60); B.livre = True
    folha = S.prop("book", 0, 0, z=1.6, scale=1.3); folha.livre = True; folha.attach(-1, B, "l", dy=-0.02 * u, blend=0)
    R = S.prop("relogio", 0, 0, z=1.7, scale=1.25, hora=20.0, glow=0.0, aperta=0.0, visible=0.0); R.livre = True
    R.attach(-1, B, "r", dy=0.02 * u, blend=0)
    c.cam(0, 6.8, zoom=0.92)
    c.espera(0.6)
    c.n("Enquanto isso, na faculdade...", 0.1)
    c.cam(0.0, 4.2)
    B.look(c.t, gx=0.3, gy=0.6, head=8); B.face(c.t, "shock")
    t0, t1 = c.fala("bia", "Faltam cinco minutos pra acabar a prova? Eu não fiz nem a metade!", 0.3)
    B.look(t0 + 0.1, gx=0.5, gy=-0.8, head=-8); B.pose(t0 + 1.8, 0.25, "back", rs=140, re=8)
    t = c.t
    S.hush(t, 9.0)
    B.pose(t, 0.3, rs=8, re=70, ls=10, le=30); R.key(t + 0.4, 0, visible=1.0); B.pose(t + 0.4, 0, hand_r="grip"); B.pose(t + 0.45, 0.4, rs=50, re=78)
    B.look(t + 0.5, gx=0.6, gy=0.3, head=5); B.face(t + 0.6, "smug"); S.sfx(t + 0.5, "plim", 0.5); R.key(t + 0.5, 0.4, glow=0.9)
    c.t = t + 1.1
    c.cam(0.1, 3.4, zoom=0.92)
    B.look(c.t, gx=-0.8, gy=0.0)
    c.fala("bia", "Só dessa vez...", 0.0)
    t = c.t
    c.cam(0, 6.8, t=t - 0.3)
    S.para_tempo(t, INF, clique(c, B, R, t, gain=0.9))
    B.face(t + 0.5, "grin"); silencio(c, t, t + 6)
    c.t = t + 1.0
    c.n("Nunca diga a uma universitária para não apertar um botão.", 0.5)
    return c.fim(0.3, 0.6)
