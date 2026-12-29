"""EP02 · capítulos 6 e 7, a mensagem final, os créditos e a cena pós-créditos."""
import math, random
import skia
from scene import W, H
from rig import P_fill, C
import props as PR
from seqs.ep2_base import Cena, ESP
from seqs.ep2_a import _texto


# ============================================================ capítulo 6
def build_sol(k=1.0):
    c = Cena("ep2_12_sol", "casa_depois", 6, "O pôr do sol", k)
    S, u = c.S, c.u
    c.desenho()
    c.luz("#FFD6AE", chaves=((0, 0.75), (40, 1.0)))
    E = c.espelho("sad")
    R = c.ator("roberto", -0.25, voz="tiao", cara="neutral")
    c.cam(0.2, 6.0, zoom=0.9)
    c.espera(0.9)
    c.fala("tiao", "O sol tá indo embora. Daqui a pouco o corpo é seu.", 0.2)
    c.cam(1.1, 3.5, zoom=0.9)
    c.fala("roberto", "Fica. Você é melhor do que eu.", 0.1)
    c.cam(0.65, 4.2)
    R.arms(c.t, "shrug", 0.3); R.face(c.t, "surprised")
    c.fala("tiao", "Eu tenho onze anos! E tenho prova de matemática amanhã.", 0.1)
    R.arms(c.t - 0.2, "relax", 0.3); R.face(c.t, "happy")
    c.cam(1.1, 3.5)
    E.look(c.t, gx=0.2, gy=0.7, head=8)
    c.fala("roberto", "Eu não sei fazer isso que você fez.", 0.1)
    c.cam(0.65, 4.1)
    t0, t1 = c.fala("tiao", "Eu limpei o chão, fiz pão ruim e não gritei. Só isso.", 0.3)
    R.arms(t0 + 0.4, "offer", 0.3); R.arms(t1, "relax", 0.4)
    c.cam(1.15, 3.4, zoom=0.88)
    E.look(c.t, gx=0.7, gy=0, head=0); E.face(c.t, "worried")
    c.fala("roberto", "E se eu beber de novo?", 0.3)
    c.cam(0.65, 4.0, zoom=0.9)
    c.fala("tiao", "Então não faz sozinho. Pede ajuda. Gente grande também pode pedir.", 0.4)
    # as duas mãos no vidro
    t = c.t
    c.cam(0.95, 3.7, zoom=0.86)
    E.pose(t, 0.8, rs=66, re=-4, lean=2)
    c.anda(R, t + 0.5, 0.62, speed=0.6)
    R.pose(t + 1.5, 0.7, rs=66, re=-2)
    E.look(t + 0.6, gx=0.7, gy=0); R.look(t + 1.0, gx=0.7, gy=0)
    S.sfx(t + 2.2, "tik", 0.4)
    c.t = t + 2.4
    E.face(c.t, "happy")
    c.fala("roberto", "Obrigado, moleque.", 0.2)
    c.fala("tiao", "Não me agradece. Cuida deles.", 0.7)
    t = c.t
    c.clarao(t, 1.0, "#FFE9A8")
    S.sfx(t - 0.4, "plim", 1.0); S.sfx(t - 0.1, "ding", 0.6)
    S.hush(t, 2)
    c.t = t + 0.02
    return c.fim(0.0)


def build_sozinho(k=1.0):
    """o Roberto de volta, sem mágica"""
    c = Cena("ep2_13_sozinho", "casa_depois", 6, "Só ele", k)
    S, u = c.S, c.u
    c.desenho()
    c.luz("#FFCFB4", chaves=((0, 0.9), (25, 1.0)))
    c.espelho(vazio=True)
    R = c.ator("roberto", 0.62, cara="surprised", rs=66, re=-2)
    M = c.ator("luciana", 4.5, -1, 1.2, cara="neutral")
    c.clarao(0.0, 1.1, "#FFE9A8")
    c.cam(0.6, 4.4, zoom=0.92)
    R.look(0, gx=0.7, gy=0)
    R.arms(1.0, "relax", 0.6)
    c.espera(1.3)
    R.pose(c.t, 0.6, rs=56, re=62, ls=48, le=60); R.look(c.t, gx=0.4, gy=0.8, head=10); R.face(c.t, "worried")
    t0, t1 = c.n("O Tião foi embora. E o Roberto ficou sozinho com as próprias mãos.", 0.3)
    # as mãos tremem
    t = t0 + 1.4
    while t < c.t + 0.4:
        R.pose(t, 0.05, "lin", rs=57.6, ls=46.5); R.pose(t + 0.06, 0.05, "lin", rs=54.6, ls=49.5)
        t += 0.12
    S.hush(c.t - 0.3, 6.0)
    c.cam(0.0, 6.4, zoom=0.9)
    R.arms(c.t + 0.5, "relax", 0.5); R.look(c.t + 0.4, gx=-0.4, gy=0.7, head=6)
    c.n("Agora não tinha mágica nenhuma. Só ele.", 0.7)
    # o telefone
    t = c.t
    f = S.prop("phone", 0, 0, z=1.6)
    f.key(0, 0, visible=0.0); f.key(t + 0.25, 0, visible=1.0)
    f.attach(0, R, "r", dy=-0.02 * u, blend=0)
    R.pose(t, 0.4, rs=40, re=70, hand_r="grip"); R.look(t + 0.2, gx=0.4, gy=0.6, head=8)
    for i in range(3):
        S.sfx(t + 0.6 + i * 0.25, "tik", 0.5)
    R.pose(t + 1.6, 0.4, rs=36, re=128); R.look(t + 1.6, gx=0.2, gy=0.3, head=4); R.face(t + 1.6, "sad")
    c.t = t + 1.5
    c.cam(0.4, 4.4, zoom=0.84, dx=0.1)
    c.espera(0.7)
    c.anda(M, c.t + 1.0, 2.65, speed=1.0)
    t0, t1 = c.fala("roberto", "Alô? Eu... eu preciso de ajuda pra parar de beber. E pra parar de machucar a minha família.", 0.5)
    c.cam(1.5, 4.7, zoom=0.9)
    t = c.t
    R.arms(t, "relax", 0.4); f.key(t + 0.3, 0.2, alpha=0.0)
    R.look(t + 0.2, gx=0.8, gy=0.1, head=0); R.face(t + 0.3, "surprised")
    M.look(t, gx=0.6, gy=0)
    c.t = t + 1.0
    R.face(c.t, "sad")
    c.fala("roberto", "Eu não vou te pedir pra esquecer. Eu vou dormir na casa do meu irmão. E vou me tratar.", 0.1)
    c.fala("roberto", "Você e as crianças ficam aqui. Em paz.", 0.9)
    R.look(c.t - 0.5, gx=0.4, gy=0.8, head=10)
    M.look(c.t - 0.8, gx=0.3, gy=0.6, head=6)
    c.cam(1.95, 3.7, zoom=0.86)
    c.espera(1.0)
    M.look(c.t, gx=0.6, gy=0, head=0); M.face(c.t, "neutral")
    c.fala("luciana", "Isso é um começo.", 0.5)
    c.cam(0.4, 6.3, zoom=0.92)
    R.face(c.t, "neutral"); R.look(c.t, gx=0.7, gy=0, head=0)
    c.n("Não foi um final feliz. Foi melhor. Foi um começo de verdade.", 0.6)
    return c.fim(0.3, 0.8)


# ============================================================ capítulo 7
def build_seis(k=1.0):
    c = Cena("ep2_14_seis", "casa_depois", 7, "O desenho novo", k)
    S, u = c.S, c.u
    c.desenho()
    for x, z, s in ((-3.05, 1.0, 1.15), (1.55, 0.3, 1.25)):
        S.prop("planta", c.x(x), c.fl - 0.03 * u, z=z, scale=s)
    M = c.sentado("luciana", -1.3, 1, 1.2, cara="happy", ls=30, le=62, rs=36, re=64)
    M.look(0, gx=0.4, gy=0.7, head=8)
    liv = S.prop("book", 0, 0, z=1.6, scale=1.0, col="#4F8FC0")
    liv.attach(0, M, "r", dx=0.03 * u, dy=-0.05 * u, blend=0)
    from seqs.ep2_base import ALT
    L = c.ator("lara", -0.12, 1, 1.35, cara="happy", y=c.fl + c.desce("lara", "senta"), ls=30, le=50, rs=40, re=45, **ALT["senta"])
    D = c.ator("davi", 1.15, -1, 1.3, cara="joy", y=c.fl + c.desce("davi", "senta"), ls=30, le=50, rs=48, re=30, **ALT["senta"])
    q = S.prop("dino", c.x(0.62), c.fl - 0.14 * u, z=1.5, fita=1.0)
    for i in range(5):
        q.move(0.4 + i * 0.8, 0.35, c.x(0.62 + (0.1 if i % 2 else -0.02)), c.fl - 0.14 * u, arc=0.12 * u)
    R = c.ator("roberto", 4.5, -1, 1.4, cara="happy", shaved=1.0)
    p = S.prop("saco_pao", 0, 0, z=1.6)
    p.attach(0, R, "l", dy=-0.02 * u, blend=0)
    R.pose(0, 0.01, ls=30, le=70)
    S.fade_in = 0.7
    c.cam(0, 6.6, zoom=0.9)
    S.ri(D, 0.6, "davi_curta", 0.6)
    c.espera(1.0)
    c.n("Seis meses depois.", 0.7)
    c.cam(0.1, 5.2, zoom=0.92)
    c.n("O Roberto não bebe há cento e oitenta e dois dias. Ele conta um por um.", 0.1)
    c.n("Ele ainda mora no irmão. Visita quando a Luciana e as crianças querem.", 0.3)
    # campainha
    t = c.t
    S.sfx(t, "ding", 0.9); S.sfx(t + 0.35, "ding", 0.6)
    q.move(t, 0.3, c.x(0.75), c.fl - 0.14 * u)
    for a in (L, D, M):
        a.face(t + 0.2, "surprised")
    M.look(t + 0.2, gx=0.7, gy=0, head=0); D.turn(t + 0.3, 1); L.look(t + 0.2, gx=0.8, gy=-0.2)
    c.cam(0.6, 5.7, zoom=0.94)
    S.sfx(t + 0.8, "door", 0.5)
    c.anda(R, t + 0.7, 2.75, speed=1.1)
    c.t = t + 2.4
    R.look(c.t - 0.2, gx=0.7, gy=0.3, head=4); R.face(c.t, "worried")
    c.cam(1.9, 3.9)
    c.fala("roberto", "Posso entrar?", 0.1)
    # ela olha para as crianças; elas fazem que sim
    t = c.t
    c.cam(-0.1, 4.6, zoom=0.9)
    M.look(t, gx=0.7, gy=0.5, head=6); M.face(t, "neutral")
    L.turn(t + 0.2, -1); D.turn(t + 0.3, -1)
    for a in (L, D):
        a.face(t + 0.5, "happy")
        for i in range(3):
            a.pose(t + 0.7 + i * 0.36, 0.17, "io", head_rot=12); a.pose(t + 0.88 + i * 0.36, 0.17, "io", head_rot=0)
    c.t = t + 2.1
    M.look(c.t - 0.2, gx=0.7, gy=0, head=0); M.face(c.t, "happy")
    c.fala("luciana", "Pode.", 0.0)
    # o Davi corre e abraça
    t = c.t
    c.cam(1.6, 5.0, zoom=0.9)
    R.face(t, "joy")
    c.baixa(D, t, "pe", 0.25); D.turn(t, 1); D.face(t, "joy")
    c.baixa(R, t + 0.1, "joelhos", 0.4)
    p.move(t + 0.1, 0.4, c.x(3.2), c.fl - 0.15 * u, rot=0)
    c.anda(D, t + 0.3, 2.12, speed=2.0)
    R.pose(t + 0.3, 0.4, rs=46, re=0, ls=50, le=0)
    D.pose(t + 0.7, 0.3, rs=88, re=4, ls=84, le=4)
    R.pose(t + 1.0, 0.3, rs=14, re=34, ls=18, le=30)
    S.sfx(t + 1.0, "fof", 0.5)
    S.ri(D, t + 1.0, "davi", 0.8); S.ri(R, t + 1.5, "roberto", 0.6)
    c.baixa(L, t + 0.9, "pe", 0.4); L.arms(t + 0.9, "relax", 0.3)
    novo = S.prop("family_drawing", 0, 0, z=1.75, scale=0.62, novo=1.0)
    novo.key(0, 0, visible=0.0); novo.key(t + 1.4, 0, visible=1.0)
    novo.attach(t + 1.4, L, "r", dx=0.1 * u, dy=-0.04 * u, blend=0)
    L.pose(t + 1.3, 0.3, rs=54, re=38)
    L.turn(t + 1.2, 1)
    c.anda(L, t + 1.7, 1.12, speed=0.8)
    c.t = t + 3.6
    # o Davi abre espaço; a Lara entrega o desenho
    c.cam(1.9, 4.0)
    D.arms(c.t, "relax", 0.4); D.turn(c.t, -1); R.arms(c.t, "relax", 0.4)
    D.pose(c.t, 0.5, x=c.x(3.3)); D.turn(c.t + 0.6, -1)
    D.z = 1.2
    R.look(c.t, gx=0.7, gy=0.1)
    c.fala("lara", "Fiz outro desenho.", 0.1)
    t = c.t
    R.pose(t, 0.35, rs=66, re=6)
    c.anda(L, t, 1.62, speed=0.8)
    novo.attach(t + 0.45, R, "r", dx=0.1 * u, dy=-0.03 * u, blend=0.25)
    R.pose(t + 0.7, 0.4, rs=46, re=36); L.arms(t + 0.6, "relax", 0.4)
    R.look(t + 0.6, gx=0.5, gy=0.6, head=8); R.face(t + 0.9, "surprised")
    c.t = t + 1.5
    # o desenho em destaque
    t = c.t
    fig = {}

    def quadro(cv, tt):
        d = tt - (t - 0.12)
        if not 0 <= d < 2.9:
            return
        a = min(1, d / 0.25, (2.9 - d) / 0.25)
        cv.drawColor(C("#FFF1DC", int(255 * min(1, a))))
        cv.save(); cv.translate(W / 2, H / 2); e = (0.94 + 0.03 * d) * (0.9 + 0.1 * a); cv.scale(e, e); cv.rotate(-1.5)
        if a < 1:
            cv.saveLayerAlpha(None, int(255 * a))
        PR.DRAW["family_drawing"](cv, 1750, dict(novo=1.0))
        if a < 1:
            cv.restore()
        cv.restore()
    S.custom(quadro, screen=True)
    S.sfx(t, "plim", 0.7)
    c.espera(2.7)
    c.cam(1.9, 4.0)
    R.look(c.t, gx=0.7, gy=0.1, head=0); R.face(c.t, "happy")
    c.fala("roberto", "Eu tô de frente.", 0.2)
    c.fala("lara", "É. Agora dá pra desenhar.", 0.4)
    # abraço de todos
    t = c.t
    liv.key(t - 0.5, 0.2, alpha=0.0)
    c.cam(1.6, 5.2, zoom=0.9)
    novo.move(t, 0.4, c.x(3.0), c.fl - 0.02 * u, rot=4); novo.key(t + 0.2, 0.3, alpha=0.0)
    c.anda(L, t + 0.1, 2.08, speed=0.9); L.face(t + 0.4, "joy")
    R.pose(t + 0.2, 0.4, rs=48, re=0, ls=46, le=0); R.pose(t + 0.8, 0.4, rs=18, re=34, ls=24, le=30)
    L.pose(t + 0.5, 0.4, rs=54, re=6, ls=58, le=8)
    R.face(t + 0.8, "joy")
    D.pose(t + 0.3, 0.5, x=c.x(3.24)); D.arms(t + 0.5, "reach", 0.4, rs=80, re=10, ls=76, le=10); D.face(t, "joy")
    c.baixa(M, t + 0.4, "pe", 0.4); M.arms(t + 0.4, "relax", 0.3); M.pose(t + 0.4, 0.01, legs="stand")
    c.anda(M, t + 0.9, 1.42, speed=1.25)
    M.pose(t + 3.0, 0.5, rs=70, re=4, ls=62, le=8, lean=6); M.face(t + 2.6, "joy")
    S.sfx(t + 3.2, "plim", 0.7)
    S.ri(L, t + 1.5, "lara", 0.7); S.ri(D, t + 1.9, "davi_curta", 0.6); S.ri(M, t + 3.0, "luciana", 0.6)
    c.t = t + 4.2
    c.cam(1.7, 5.4, zoom=0.86)
    c.n("Você não pode entrar no corpo de ninguém pra mudar uma casa.", 0.3)
    c.n("Mas todo mundo pode entrar na própria vida... e mudar a si mesmo.", 0.9)
    return c.fim(0.4, 0.8)


# ============================================================ mensagem final
def build_ajuda(k=1.0):
    c = Cena("ep2_15_ajuda", "casa_depois", 7, "Onde pedir ajuda", k)
    S = c.S
    c.cam(0, 6.8, zoom=0.94)
    S.fade_in = 0.5
    c.espera(0.8)
    c.n("Se alguém machuca você ou a sua família, a culpa não é sua. Conte pra um adulto de confiança.", 0.3)
    t2 = c.t
    c.n("Ligue cento e oitenta, ou disque cem. É de graça, e funciona o dia todo.", 1.6)
    lin = [(t2 - 0.1, "Ligue 180", "violência contra a mulher", "#FFC94A"),
           (t2 + 1.4, "Disque 100", "proteção de crianças e adolescentes", "#7FD8CC"),
           (t2 + 2.9, "190", "emergência", "#F59A8A")]

    def draw(cv, t):
        cv.drawColor(C("#2A1838", 205))
        a = lambda t0: min(1.0, max(0.0, (t - t0) / 0.5))
        _texto(cv, "A culpa não é sua.", 230, 92, "#FBF8F3", a(0.5))
        for i, (t0, num, desc, cor) in enumerate(lin):
            v = a(t0)
            y = 430 + i * 200
            _texto(cv, num, y + 12 * (1 - v), 104, cor, v)
            _texto(cv, desc, y + 60 + 12 * (1 - v), 42, "#FBF8F3", v)
    S.custom(draw, screen=True)
    for t0, *_ in lin:
        S.sfx(t0, "tink", 0.4)
    return c.fim(0.8, 0.6)


# ============================================================ créditos e pós-créditos
def build_creditos(k=1.0):
    c = Cena("ep2_16_creditos", "casa_depois", 7, "Créditos", k)
    S = c.S
    S.bg_layer = False
    lin = [("E Se Você Entrasse no Corpo de um Pai Violento?", 54, "#FFC94A"), ("", 24, None),
           ("Uma animação original", 34, "#FBF8F3"),
           ("Personagens: Tião, Roberto, Luciana, Lara, Davi e Bia", 34, "#FBF8F3"),
           ("Cenários em Blender · Personagens em Skia · Montagem em FFmpeg", 30, "#B5E0DA"),
           ("Voz do criador do canal, gerada com IA · Música e efeitos originais", 30, "#B5E0DA"), ("", 24, None),
           ("O dinossauro passa bem.", 36, "#F08A78")]
    rnd = random.Random(2)
    ceu = [(rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(1.5, 3.5), rnd.uniform(0, 6.3)) for _ in range(120)]

    def draw(cv, t):
        cv.drawColor(C("#1B1530"))
        for x, y, r, ph in ceu:
            cv.drawCircle(x, y, r, P_fill("#FBF3D8", int(190 * (0.5 + 0.5 * math.sin(t * 1.5 + ph)))))
        cv.save(); cv.translate(-150 + t * 190, 1050 - abs(math.sin(t * 5)) * 30); cv.rotate(math.sin(t * 5) * 5)
        PR.DRAW["dino"](cv, 500, dict(fita=1.0)); cv.restore()
        a = min(1.0, t / 0.8)
        _texto(cv, "FIM", 300 - 18 * math.exp(-4 * t) * math.cos(9 * t), 180, "#FFC94A", a, 22)
        y = 430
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
    c = Cena("ep2_17_pos", "quarto", 8, "De volta", k)
    S, u = c.S, c.u
    cama = c.st.a("bed_top")
    T = c.ator("tiao", -1.55, 1, 1.0, cara="neutral", y=cama[1] + 28 * 1.35 / 100 * u - 0.02 * u, legs="sit", outfit="pajama", feet="bare", lid=1.0, head_rot=14,
               ls=20, le=40, rs=24, re=44)
    T.auto_blink = False
    B = c.ator("bia", 4.6, -1, 1.1, cara="bored")
    c.cam(-0.9, 4.4, zoom=0.88)
    S.fade_in = 0.6
    c.t = 1.2
    T.pose(1.1, 0.15, lid=0.0, head_rot=0); T.auto_blink = True; T.face(1.2, "surprised")
    T.pose(1.6, 0.35, rs=66, re=70, ls=58, le=72); T.look(1.7, gx=0.6, gy=0.1)
    c.t = 2.3
    T.face(2.3, "joy")
    t0, t1 = c.fala("tiao", "Minhas mãos! Pequenininhas! Que lindas!", 0.0)
    T.arms(t0 + 1.2, "cheer", 0.25)
    for i in range(3):
        T.pose(t0 + 1.4 + i * 0.35, 0.16, "out", lift=0.09 * u); T.pose(t0 + 1.57 + i * 0.35, 0.16, "in", lift=0)
    S.sfx(t1, "door", 0.6)
    c.anda(B, t1 - 0.3, 0.35, speed=2.2)
    c.t = t1 + 1.4
    c.cam(-0.4, 5.0)
    T.arms(c.t - 0.4, "relax", 0.3); T.look(c.t - 0.3, gx=0.8, gy=-0.3)
    B.arms(c.t, "offer", 0.3)
    c.fala("bia", "Você dormiu o dia inteiro. E falou \"múmia-ssauro\" dormindo.", 0.1)
    B.arms(c.t - 0.2, "relax", 0.3); T.face(c.t, "happy")
    c.fala("tiao", "Bia... obrigado por nunca gritar comigo.", 0.3)
    B.face(c.t - 0.5, "surprised")
    B.look(c.t - 0.2, gx=-0.3, gy=0.4)
    c.espera(0.4)
    # ela acha as migalhas
    S.hush(c.t - 0.2, 0.8)
    c.cam(0.0, 4.6, zoom=0.9)
    B.face(c.t, "shout"); B.arms(c.t, "fists", 0.15); B.pose(c.t, 0.15, lean=6)
    T.face(c.t + 0.2, "shock"); T.pose(c.t + 0.2, 0.15, squash=0.92)
    S.sfx(c.t, "sting_up", 0.5)
    c.fala("bia", "TIÃO, VOCÊ COMEU MEU PÃO?!", 0.6)
    T.pose(c.t - 0.4, 0.2, squash=1.0); T.face(c.t - 0.3, "smug")
    c.cam(-1.0, 4.0)
    c.fala("tiao", "...Quase nunca.", 0.7)
    return c.fim(0.3, 0.5)
