"""EP02 · capítulos 0 a 3: a mão, o desenho da Lara, o espelho, o medo e a casa limpa."""
import math
import skia
from scene import W, H, FONT
from rig import P_fill, C
from seqs.inscreva import inscreva
from seqs.ep2_base import Cena
from seqs.ep2_previa import garrafas

CAD = -1.3          # onde fica a poltrona


# ============================================================ capítulo 0
def build(k=1.0):
    c = Cena("ep2_00_mao", "casa_antes", 0, "Essa mão não é minha", k)
    S, u = c.S, c.u
    garrafas(S)
    c.desenho()
    R = c.ator("roberto", CAD - 0.05, voz="tiao", y=c.fl + 0.29 * u, legs="sit", lid=1.0, head_rot=16, ls=10, le=50, rs=14, re=52)
    R.auto_blink = False
    c.cam(1.4, 3.6, zoom=1.0, dx=0.35)
    c.espera(0.6)
    c.n("Essa é a casa do Roberto.", 0.2)
    c.cam(0.5, 6.2, zoom=0.93, dx=-0.3)
    c.n("As garrafas no chão são dele. O medo aqui dentro... também veio dele.", 0.2)
    c.cam(CAD + 0.1, 3.9, zoom=0.9)
    t0, t1 = c.n("Mas hoje, quem acordou no corpo do Roberto... foi o Tião.", 0.0)
    R.pose(t0 + 1.6, 0.25, lid=0.0, head_rot=0)
    R.face(t0 + 1.8, "surprised")
    R.auto_blink = True
    t = c.t - 0.2
    R.pose(t, 0.4, "io", rs=78, re=62)
    R.look(t + 0.15, gx=0.7, gy=-0.1, head=4)
    R.face(t + 0.4, "shock")
    c.t = t + 0.7
    t0, t1 = c.fala("tiao", "Por que a minha mão é desse tamanho?!", 0.1)
    R.pose(t0 + 0.9, 0.3, "io", ls=70, le=58)
    # levanta, tropeça e pula até bater a cabeça
    c.cam(CAD + 0.7, 4.9, zoom=1.0)
    t = c.t
    R.pose(t, 0, legs="stand", x=c.x(CAD + 0.5))
    R.pose(t, 0.3, "back", y=c.fl)
    R.arms(t + 0.05, "relax", 0.3)
    R.face(t + 0.2, "worried")
    g = S.prop("bottle", c.x(CAD + 1.0), c.fl - 0.02 * u, rot=90, z=3.2, cor=1)
    c.anda(R, t + 0.5, CAD + 0.95, speed=0.9)
    S.sfx(t + 0.95, "tink", 0.8)
    g.move(t + 0.95, 0.9, c.x(CAD + 2.4), c.fl + 0.03 * u, rot=810, ease="out")
    c.susto(R, t + 0.95, 0.15)
    R.face(t + 0.95, "shock")
    tl = R.jump(t + 1.05, h=0.8, up=0.26, down=0.3)
    S.sfx(t + 1.43, "tok", 1.0)
    S.hush(t + 1.4, 0.6)
    R.arms(tl + 0.1, "relax", 0.3)
    R.pose(tl + 0.15, 0.3, rs=150, re=70)
    R.face(tl, "grit")
    c.t = tl + 0.35
    R.look(c.t, gx=0.2, gy=-1, head=-10)
    c.fala("tiao", "Ai! E por que o teto é tão perto?", 0.1)
    R.face(c.t - 0.3, "worried")
    c.cam(CAD + 0.95, 4.2, zoom=0.93)
    R.arms(c.t, "relax", 0.3)
    R.look(c.t, gx=0.3, gy=0.7, head=6)
    c.n("Onze anos de idade. Um metro e oitenta e cinco de altura.", 0.2)
    c.cam(0.2, 6.2, zoom=0.9, dx=-0.3)
    R.look(c.t, gx=0.1, gy=0, head=0)
    c.n("E se você entrasse no corpo de um pai violento?", 0.2)
    return c.fim(0.2, 0.4)


def _texto(cv, txt, y, size, cor, a=1.0, contorno=0):
    f = skia.Font(FONT, size)
    f.setEmbolden(size > 60)
    w = f.measureText(txt)
    if contorno:
        o = skia.Paint(AntiAlias=True, Color=C("#321A38", int(255 * a)), StrokeWidth=contorno)
        o.setStyle(skia.Paint.kStroke_Style); o.setStrokeJoin(skia.Paint.kRound_Join)
        cv.drawString(txt, W / 2 - w / 2, y, f, o)
    cv.drawString(txt, W / 2 - w / 2, y, f, P_fill(cor, int(255 * a)))


def build_titulo(k=1.0):
    c = Cena("ep2_01_titulo", "casa_antes", 0, "Título", k)
    S = c.S
    c.cam(0.2, 6.6, zoom=0.92)
    linhas = [("E SE VOCÊ ENTRASSE", 116, "#FBF8F3"), ("NO CORPO DE UM", 116, "#FBF8F3"), ("PAI VIOLENTO?", 190, "#FFC94A")]

    def draw(cv, t):
        cv.drawColor(C("#1E1230", 175))
        y = 370
        for i, (s, z, cor) in enumerate(linhas):
            d = t - 0.35 - i * 0.55
            if d > 0:
                e = 1 + 0.35 * math.exp(-9 * d) * math.cos(16 * d)
                cv.save(); cv.translate(W / 2, y); cv.scale(e, e); cv.translate(-W / 2, -y)
                _texto(cv, s, y, z, cor, min(1, d / 0.12), 20)
                cv.restore()
            y += 150 if i == 0 else 205
        _texto(cv, "um episódio sobre medo, coragem e mudança", 880, 44, "#FBF8F3", min(1.0, max(0.0, (t - 2.3) / 0.5)))
    S.custom(draw, screen=True)
    for i in range(3):
        S.sfx(0.35 + i * 0.55, "fof" if i < 2 else "thud", 0.7)
    S.t = 5.2
    c.fim(0.0, 0.4)
    S.fade_in = 0.3
    return S


# ============================================================ capítulo 1
def build_vila(k=1.0):
    c = Cena("ep2_02_vila", "vila", 1, "O desenho da Lara", k)
    S, u = c.S, c.u
    L = c.ator("lara", -3.9, z=1.2, cara="neutral")
    T = c.ator("tiao", -4.9, z=1.4, cara="happy")
    d = S.prop("family_drawing", c.x(-3.6), c.fl - 0.6 * u, z=1.6, scale=0.62)
    d.attach(0, L, "r", dx=0.1 * u, dy=-0.04 * u, blend=0)
    L.pose(0, 0.01, rs=52, re=40)
    c.anda(L, 0, 0.35, speed=1.25)
    c.anda(T, 0, -0.85, speed=1.25)
    c.cam(0, 7.0, zoom=0.9)
    c.espera(0.6)
    c.n("Tudo começou ontem, na saída da escola.", 0.1)
    c.t = max(c.t, 3.6)
    L.turn(c.t - 0.3, -1)
    c.cam(-0.25, 3.7)
    T.arms(c.t, "offer", 0.3)
    T.face(c.t, "grin")
    t0, t1 = c.fala("tiao", "Lara, seu desenho ficou muito bom! Por que seu pai tá de costas?", 0.15)
    T.face(t0 + 2.4, "neutral"); T.arms(t0 + 2.4, "relax", 0.3)
    L.look(t0 + 1.0, gx=0.4, gy=0.6, head=6)
    L.face(t0 + 2.6, "sad")
    c.cam(0.1, 2.9)
    c.fala("lara", "Porque de costas ele não tá bravo.", 0.7)
    T.face(c.t - 0.8, "worried")
    c.cam(-0.3, 3.5)
    c.fala("tiao", "Ele fica muito bravo?", 0.15)
    c.cam(0.1, 2.9, zoom=0.88)
    t0, t1 = c.fala("lara", "Quando ele bebe, ele grita. Quebra as coisas. A gente se esconde no quarto.", 0.3)
    L.look(t0 + 2.0, gx=0.1, gy=0.8, head=10)
    T.face(t0 + 2.0, "sad")
    L.look(c.t - 0.3, gx=0.6, gy=0.1, head=0)
    c.cam(-0.25, 3.6)
    c.fala("lara", "Não conta pra ninguém, tá?", 0.15)
    # ela entrega o desenho e vai embora
    t = c.t
    T.arms(t, "reach", 0.3, ls=10, le=10, rs=60, re=20)
    d.attach(t + 0.35, T, "r", dx=0.05 * u, dy=-0.05 * u, blend=0.25)
    T.pose(t + 0.6, 0.4, rs=48, re=45)
    L.arms(t + 0.4, "relax", 0.3)
    c.anda(L, t + 0.7, 4.2, speed=1.2)
    c.espera(1.7)
    c.cam(-0.7, 4.2, zoom=0.9)
    T.look(c.t - 0.3, gx=0.5, gy=0.7, head=8)
    t0, t1 = c.fala("tiao", "Se eu fosse o pai dela, só por um dia...", 0.1)
    # estrela cadente atrás dele
    e = S.prop("star", c.x(-3.4), c.fl - 2.95 * u, z=-0.5, scale=0.42, glow=1.0)
    e.key(0, 0, visible=0.0); e.key(t1 - 0.7, 0, visible=1.0)
    c.cam(-0.2, 6.9, zoom=0.98, t=t1 - 0.9)
    e.move(t1 - 0.7, 1.5, c.x(2.4), c.fl - 2.35 * u, rot=300, ease="lin")
    S.sfx(t1 - 0.6, "plim", 0.8)
    e.key(t1 + 0.7, 0.1, alpha=0.0)
    c.t = t1 + 1.1
    T.look(c.t, gx=0.1, gy=0, head=0)
    c.n("Cuidado com o que você fala perto de uma estrela.", 0.3)
    return c.fim(0.2, 0.5)


def build_espelho(k=1.0):
    c = Cena("ep2_03_espelho", "casa_antes", 1, "O espelho", k)
    S, u = c.S, c.u
    garrafas(S)
    c.desenho()
    E = c.espelho("neutral")
    R = c.ator("roberto", -1.9, voz="tiao", cara="worried")
    c.cam(0.2, 5.6, zoom=0.88, dx=0.3)
    c.anda(R, 0.3, -0.25, speed=0.8)
    c.t = 2.9
    # o reflexo não imita: cruza os braços
    R.arms(2.4, "offer", 0.4, rs=150, re=-10)
    R.pose(2.9, 0.3, rs=165); R.pose(3.2, 0.3, rs=145)
    E.arms(2.9, "relax", 0.3)
    c.cam(0.75, 4.1, t=2.6)
    E.pose(3.3, 0.4, ls=-30, le=78, rs=-40, re=84)
    E.face(3.3, "annoyed")
    c.t = 4.1
    S.hush(3.6, 0.6)
    E.face(4.1, "shout"); E.pose(4.1, 0.15, lean=8)
    t0, t1 = c.fala("roberto", "Ei! Sai do meu corpo!", -0.25)
    R.startle(t0 + 0.25); c.susto(R, t0 + 0.25, 0.15)
    E.pose(t1, 0.3, lean=0); E.face(t1, "annoyed")
    c.fala("tiao", "Aaah! O espelho fala!", 0.0)
    R.arms(c.t - 0.2, "relax", 0.3); R.face(c.t, "worried")
    c.cam(1.1, 3.3)
    c.fala("roberto", "Quem é você, moleque?", 0.0)
    c.cam(0.6, 4.2)
    R.arms(c.t, "shrug", 0.3)
    c.fala("tiao", "Tião. Da sala da Lara. E eu também não queria estar aqui!", -0.1)
    E.face(c.t, "shout"); E.pose(c.t, 0.15, lean=8)
    c.fala("roberto", "Então me devolve!", -0.2)
    R.face(c.t, "shock"); c.susto(R, c.t, 0.2)
    c.fala("tiao", "Eu não sei como!", 0.1)
    E.pose(c.t - 0.2, 0.3, lean=0); E.face(c.t, "annoyed")
    R.arms(c.t, "relax", 0.4); R.face(c.t, "worried")
    c.cam(0.3, 5.8, zoom=0.9)
    c.n("A regra era simples. O Tião mandava no corpo até o pôr do sol.", 0.05)
    c.cam(1.2, 3.6, zoom=0.88)
    # o Roberto tenta sair e não consegue
    t = c.t
    E.pose(t + 0.2, 0.3, ls=95, le=0, rs=98, re=0, lean=6)
    E.pose(t + 0.9, 0.15, lean=9); E.pose(t + 1.1, 0.2, lean=5); E.pose(t + 1.4, 0.15, lean=9); E.pose(t + 1.6, 0.2, lean=4)
    S.sfx(t + 0.95, "tok", 0.4); S.sfx(t + 1.45, "tok", 0.4)
    c.n("E o Roberto, preso no espelho, só podia fazer uma coisa que ele nunca fazia.", 0.1)
    E.arms(c.t - 0.2, "relax", 0.5); E.pose(c.t - 0.1, 0.4, lean=0); E.face(c.t, "worried")
    c.n("Olhar... e escutar.", 0.3)
    return c.fim(0.2)


# ============================================================ capítulo 2
def build_medo(k=1.0):
    c = Cena("ep2_04_medo", "casa_antes", 2, "Todo mundo em silêncio", k)
    S, u = c.S, c.u
    garrafas(S)
    c.desenho()
    E = c.espelho("annoyed", ls=-30, le=78, rs=-40, re=84)
    R = c.ator("roberto", -1.4, voz="tiao", z=1.4, cara="neutral")
    M = c.ator("luciana", 4.4, -1, 1.3, cara="scared")
    L = c.ator("lara", 4.4, -1, 1.2, cara="scared", ls=20, le=60, rs=28, re=85)
    D = c.ator("davi", 4.0, -1, 1.1, cara="neutral")
    dn = S.prop("dino", 0, 0, z=1.15, sx=-1.0)
    dn.attach(0, D, "l", dx=0.05 * u, dy=-0.03 * u, blend=0)
    D.pose(0, 0.01, ls=30, le=75)
    # o Davi aparece e congela
    c.cam(0.5, 6.2, zoom=1.0)
    S.sfx(0.1, "creak", 0.6)
    c.anda(D, 0.2, 1.7, speed=0.95)
    c.t = 2.7
    D.face(2.75, "scared"); D.pose(2.75, 0.1, squash=0.92); D.pose(2.9, 0.3, squash=1)
    R.look(2.2, gx=0.8, gy=0.4, head=5); R.face(2.6, "grin")
    R.arms(2.7, "point_up", 0.3, hand_r="open", rs=140, re=15)
    c.t = 2.9
    S.hush(2.7, 0.8)
    t0, t1 = c.fala("tiao", "Oi! Bom dia!", -0.1)
    c.anda(L, t0 - 0.6, 1.75, speed=2.0)
    D.pose(t0 + 0.5, 0.45, "out", x=c.x(2.3))
    c.treme(D, t0 + 1.0, t0 + 6.0, 2.5)
    L.pose(t1 + 0.5, 0.25, rs=70, re=10)
    R.arms(t1 + 0.1, "relax", 0.4); R.face(t1 + 0.3, "worried")
    c.cam(1.85, 3.0, zoom=0.92)
    c.fala("lara", "A gente já tá indo pro quarto, pai. A gente não fez barulho.", 0.1)
    c.cam(-0.6, 4.0)
    R.arms(c.t, "offer", 0.3)
    c.fala("tiao", "Mas... eu só falei bom dia.", -0.1)
    # a mãe entra e fica na frente
    t = c.t
    c.cam(0.9, 5.4, zoom=0.88, dx=0.4, t=t)
    M.pose(t, 0.01, x=c.x(3.9))
    c.anda(M, t + 0.05, 1.15, speed=2.6)
    S.sfx(t + 0.1, "patter", 0.6)
    M.pose(t + 1.0, 0.25, ls=-35, le=-10, rs=62, re=8)
    R.arms(t + 0.4, "relax", 0.3)
    c.t = t + 1.35
    c.fala("luciana", "Roberto, por favor. Hoje não.", 0.1)
    c.treme(D, c.t, c.t + 1.6, 2.2)
    # um passo pra frente, um passo pra trás
    c.cam(0.35, 6.4)
    t0, t1 = c.n("O Tião deu um passo pra frente. E a família inteira deu um passo pra trás.", 0.05)
    c.anda(R, t0 + 0.6, -0.8, speed=0.8)
    m = t0 + (t1 - t0) * 0.56
    for a, dd, dx in ((M, 0.0, 1.55), (L, 0.06, 2.2), (D, 0.12, 2.72)):
        a.pose(m + dd, 0.45, "out", x=c.x(dx), lean=-7)
    R.look(m + 0.5, gx=0.3, gy=0.4, head=6)
    R.face(m + 0.5, "sad")
    c.cam(2.05, 3.7, zoom=0.86)
    c.treme(D, c.t, c.t + 5.0, 2.5); c.treme(L, c.t + 2, c.t + 4.5, 1.5)
    L.face(c.t + 1.6, "worried")
    for a in (M, L, D):
        a.look(c.t + 3.2, gx=0.2, gy=0.9, head=8)
    c.n("O Davi tremia. A Lara segurava a respiração. Ninguém olhava nos olhos dele.", 0.15)
    c.cam(-0.7, 4.1, zoom=0.88)
    R.pose(c.t, 0.5, rs=60, re=60, ls=52, le=58)
    R.look(c.t, gx=0.3, gy=0.8, head=12)
    c.n("Foi aí que o Tião entendeu o tamanho daquele corpo.", 0.15)
    # esconde as mãos atrás das costas e fala baixo
    R.pose(c.t - 0.1, 0.5, rs=-34, re=20, ls=-30, le=18)
    R.look(c.t, gx=0.6, gy=0.3, head=5)
    t0, t1 = c.fala("tiao", "Desculpa. Eu vou ficar aqui, tá? Bem longe.", 0.1)
    R.pose(t0 + 0.9, 1.4, "sine", x=c.x(-1.4))
    # saem sem dar as costas
    c.cam(0.4, 6.4, zoom=0.95)
    t = c.t
    for a, dd, dx in ((D, 0.0, 4.6), (L, 0.15, 4.5), (M, 0.45, 4.4)):
        a.pose(t + dd, 2.2, "sine", x=c.x(dx), lean=-4)
    S.sfx(t + 2.3, "door", 0.5)
    c.anda(R, t + 2.3, -0.25, speed=0.9)
    R.arms(t + 2.3, "relax", 0.4)
    E.look(t + 1.0, gx=0.3, gy=0.1)
    c.t = t + 3.9
    # conversa com o espelho
    c.cam(0.7, 4.2)
    R.face(c.t, "sad")
    c.fala("tiao", "Eles têm medo de você.", 0.0)
    c.cam(1.1, 3.3)
    c.fala("roberto", "Medo nada. Isso é respeito.", 0.0)
    c.cam(0.7, 4.2)
    R.face(c.t, "annoyed"); R.arms(c.t, "offer", 0.3)
    c.fala("tiao", "Respeito não se esconde atrás da irmã.", 0.9)
    E.face(c.t - 0.9, "surprised"); E.arms(c.t - 0.9, "relax", 0.5); R.arms(c.t - 0.6, "relax", 0.4)
    c.cam(1.1, 3.3)
    E.face(c.t, "sad"); E.look(c.t, gx=-0.4, gy=0.6, head=8)
    c.fala("roberto", "...É a bebida. Não sou eu.", 0.1)
    c.cam(0.7, 4.1, zoom=0.88)
    c.fala("tiao", "A garrafa não grita sozinha.", 0.4)
    E.look(c.t - 0.4, gx=0.2, gy=0.9, head=12)
    c.n("O Roberto não respondeu. Pela primeira vez, faltou grito.", 0.4)
    return c.fim(0.2, 0.4)


# ============================================================ capítulo 3
def build_limpa(k=1.0):
    c = Cena("ep2_05_limpa", "casa_antes", 3, "Operação casa limpa", k)
    S, u = c.S, c.u
    objs = garrafas(S)
    c.desenho()
    E = c.espelho("annoyed", ls=-30, le=78, rs=-40, re=84)
    R = c.ator("roberto", -0.3, voz="tiao", z=2.0, cara="determined")
    fx, fy = c.x(-2.55), c.fl - 1.95 * u
    foto = S.prop("foto", fx, fy, rot=14, z=-0.4)
    R.arms(0.2, "fists", 0.3)
    c.cam(0.2, 5.2)
    c.espera(0.4)
    c.fala("tiao", "Tá bom. Se eu tenho um dia, eu vou começar pelo chão.", 0.0)
    # montagem: vai até a esquerda e volta juntando tudo no saco
    c.cam(0, 6.9, zoom=0.97)
    t = c.t - 0.3
    saco = S.prop("trash_bag", c.x(-3.9), c.fl - 0.4 * u, z=2.1, scale=0.55)
    saco.attach(0, R, "l", dy=0.2 * u, blend=0)
    saco.key(0, 0, visible=0.0); saco.key(t, 0, visible=1.0)
    R.pose(t, 0.3, ls=12, le=30, rs=50, re=30)
    ta = c.anda(R, t, -2.9, speed=2.6)
    tb = c.anda(R, ta + 0.1, 2.75, speed=0.95)
    ini, dur = ta + 0.25, tb - ta - 0.3
    t0 = ta + 0.2
    c.t = t0
    c.n("Uma garrafa. Dez garrafas. Vinte e três.", 0.1)
    for i, (xm, g) in enumerate(objs):
        # instante em que ele passa por ela (a caminhada acelera e freia)
        q = min(1.0, max(0.0, (xm + 2.9) / 5.65))
        tt = ini + dur * math.acos(1 - 2 * q) / math.pi - 0.15
        xx = R.get("x", tt + 0.35)
        g.move(tt, 0.32, xx + 0.05 * u, c.fl - 0.62 * u, rot=360, arc=0.45 * u)
        g.key(tt + 0.32, 0, visible=0.0)
        S.sfx(tt + 0.3, "tink", 0.55)
        saco.key(tt + 0.3, 0.1, scale=0.55 + 0.035 * (i + 1))
    c.t = max(c.t, tb + 0.1)
    R.pose(c.t, 0.3, "back", squash=1.0)
    c.anda(R, c.t, 0.1, speed=1.7)
    c.t += 1.6
    c.cam(0.95, 4.2)
    R.turn(c.t - 0.2, 1); R.arms(c.t - 0.1, "relax", 0.3); R.face(c.t, "worried")
    c.fala("tiao", "Como você andava aqui sem tropeçar?", -0.1)
    E.look(c.t, gx=0.5, gy=0.2)
    c.fala("roberto", "Eu tropeçava.", 0.1)
    # abre a cortina: a casa clareia
    t = c.t
    c.cam(-0.6, 5.0, zoom=1.1)
    c.anda(R, t, -0.75, speed=1.6)
    R.pose(t + 0.9, 0.35, rs=150, re=10); R.pose(t + 1.35, 0.3, rs=95, re=0)
    S.sfx(t + 1.35, "zip", 0.7); S.sfx(t + 1.5, "plim", 0.7)
    c.troca_casa(t + 1.4, 1.2); E.clareia = t + 1.8
    R.arms(t + 2.2, "relax", 0.4); R.face(t + 1.6, "joy")
    saco.key(t + 1.4, 0.8, alpha=0.0)
    c.t = t + 3.2
    # a última garrafa, cheia, atrás da poltrona
    c.cam(-0.9, 4.6)
    t = c.t
    c.anda(R, t, -1.75, speed=1.2)
    g = S.prop("bottle", c.x(-2.0), c.fl - 0.16 * u, z=1.0, cor=1)
    g.key(0, 0, visible=0.0); g.key(t + 0.8, 0, visible=1.0)
    R.pose(t + 0.95, 0.3, lean=22, rs=30, re=5)
    g.attach(t + 1.3, R, "r", dy=-0.08 * u, blend=0.15)
    R.pose(t + 1.4, 0.4, lean=0, rs=95, re=40); R.face(t + 1.4, "surprised")
    c.t = t + 1.9
    c.cam(1.15, 3.8)
    E.face(c.t, "shock"); E.pose(c.t, 0.2, ls=95, le=0, rs=98, re=0, lean=8)
    c.fala("roberto", "Essa não! Essa tá cheia!", -0.2)
    # esvazia fora de quadro e volta
    t = c.t
    c.cam(-1.0, 4.9)
    c.anda(R, t, -4.3, speed=2.0)
    inscreva(S, t + 0.3)          # o Tião pequenininho pede o like e a inscrição
    S.sfx(t + 1.4, "pour", 0.8)
    R.turn(t + 2.2, 1)
    c.anda(R, t + 2.4, -1.5, speed=1.9)
    R.face(t + 2.4, "smug")
    c.t = t + 3.9
    c.fala("tiao", "Tava.", 0.2)
    E.arms(c.t - 0.3, "relax", 0.4); E.pose(c.t - 0.3, 0.4, lean=0); E.face(c.t, "sad")
    g.key(c.t + 0.3, 0.2, alpha=0.0)
    # o quadro torto cai
    t = c.t
    c.cam(-1.8, 4.2)
    c.anda(R, t, -2.0, speed=1.0, face=True)
    R.look(t + 0.5, gx=0.5, gy=-0.6, head=-8)
    R.pose(t + 0.6, 0.35, rs=140, re=10)
    foto.move(t + 0.95, 0.12, fx, fy, rot=0); foto.move(t + 1.35, 0.1, fx, fy, rot=30)
    foto.move(t + 1.55, 0.32, c.x(-2.45), c.fl - 0.95 * u, rot=70, ease="in")
    R.face(t + 1.5, "shock"); R.pose(t + 1.55, 0.25, rs=62, re=20, ls=60, le=25, lean=12)
    foto.attach(t + 1.87, R, "r", dx=0.12 * u, dy=-0.06 * u, blend=0.12)
    foto.z = 2.2
    S.sfx(t + 1.55, "whoosh_down", 0.5); S.sfx(t + 1.9, "slap", 0.6)
    R.pose(t + 2.0, 0.3, lean=0); R.face(t + 2.1, "grin")
    c.t = t + 2.2
    c.fala("tiao", "Peguei! Braço comprido serve pra alguma coisa.", 0.1)
    # a foto e o espelho
    t = c.t
    c.cam(0.2, 5.2)
    c.anda(R, t, -0.25, speed=1.3)
    R.pose(t + 0.2, 0.3, ls=8, le=12, rs=52, re=42)
    R.look(t + 1.0, gx=0.5, gy=0.6, head=8); R.face(t + 1.0, "surprised")
    c.t = t + 1.6
    c.cam(0.65, 4.2)
    c.fala("tiao", "Esse aqui é você?", 0.3)
    c.cam(1.1, 3.3)
    E.look(c.t - 0.2, gx=0.6, gy=0.3, head=5)
    c.fala("roberto", "...Era.", 0.3)
    c.cam(0.65, 4.1)
    R.look(c.t, gx=0.7, gy=0, head=0); R.face(c.t, "worried")
    c.fala("tiao", "O que aconteceu?", 0.2)
    c.cam(1.15, 3.2, zoom=0.88)
    t0, t1 = c.fala("roberto", "Perdi o emprego. Comecei a beber. Aí eu descontei em quem tava mais perto.", 0.2)
    E.look(t0 + 2.0, gx=0.1, gy=0.9, head=12)
    c.cam(0.65, 4.0)
    c.fala("tiao", "Em quem não tinha culpa.", 0.3)
    c.cam(1.15, 3.2)
    c.fala("roberto", "É. Em quem não tinha culpa.", 0.3)
    c.cam(0.3, 5.4)
    R.look(c.t, gx=0.4, gy=0.7, head=8)
    c.n("Explicar não é o mesmo que ter razão. E o Roberto sabia disso.", 0.4)
    return c.fim(0.2, 0.4)
