"""Capítulo 0 · Abertura: "Caiu pra cima" + cartela de título."""
import math
import skia
from scene import Seq, FONT, W, H, C
from rig import P_fill, P_line


def build(k=1.0):
    S = Seq("c0_abertura", "quarto", 0, "Abertura", k=k, music=None)
    st = S.set
    ceil = st.ceil_y
    # ---------------------------------------------------------------- elenco e objetos
    T = S.actor("tiao", x=648, y=1240, facing=-1, lean=-90, legs="hidden", outfit="pajama", feet="bare",
                lid=1.0, mouth="neutral", rs=25, re=60, ls=10, le=40, hand_r="open")
    T.auto_blink = False
    T.z = 1
    pillow = S.prop("pillow", 960, 1300, z=0.5)
    blanket = S.prop("blanket", 590, 1268, z=2, bump=0.0, w=1.75, h=0.3)
    clock = S.prop("clock", 1068, 1290, z=2.5, ring=1.0)
    sock = S.prop("sock", 1010, st.floor_y - 12, rot=80, z=2.2)
    S.prop("fan", *st.a("fan"), z=0.2, ang=0.0).key(0, 60, "lin", ang=60 * 140)
    S.sfx(0.0, "alarm", 1.0)

    # ---------------------------------------------------------------- 0: close no despertador
    S.cut(0.0, 1000, 1210, 700)
    t = 0.15
    T.pose(t, 0.3, "out", rs=120, re=30, reach=1.2)            # antecipação: braço sobe
    T.pose(t + 0.38, 0.14, "in", rs=200, re=0, reach=1.55)     # tapa (braço estica, desenho animado)
    t_slap = t + 0.52
    S.sfx(t_slap, "slap", 0.9)
    T.pose(t_slap + 0.05, 0.4, "out", rs=150, re=20, reach=1.0)
    hit = clock.release(t_slap, vx=20, vy=-650, spin=420, land_rot=180)
    # ---------------------------------------------------------------- 1: plano geral
    S.cut(t_slap + 0.45, st.W / 2, st.H / 2 - 20, st.W * 0.92)
    t = hit + 0.5
    T.pose(t, 0.12, lid=0.0)                                    # abre os olhos
    T.look(t + 0.15, gx=0.3, gy=-1.0)
    T.face(t + 0.2, "annoyed")
    t += 0.9
    # pula da cama: antecipação curta e salta pro chão, já de pé (corpo inteiro)
    T.pose(t, 0.14, "out", lean=-100)
    th = t + 0.14
    T.pose(th, 0, legs="stand", y=st.floor_y, x=760, lean=0, lift=st.ppm * 0.55, squash=1.08,
           rs=60, re=30, ls=60, le=30)
    T.z = 3
    T.pose(th, 0.5, "sine", x=1120)
    T.pose(th, 0.5, "in", lift=0.0)
    T.pose(th + 0.5, 0.07, "out", squash=0.86)
    T.pose(th + 0.57, 0.25, "back", squash=1.0, rs=10, re=20, ls=10, le=20)
    S.sfx(th + 0.5, "thud", 0.5)
    T.auto_blink = True
    blanket.key(th, 0.3, bump=0.0)
    T.turn(th + 0.62, -1.0)
    T.look(th + 0.8, gx=0.2, gy=-1, head=-16)
    t += 1.3
    # plano médio: olha o relógio tocando no teto
    S.frame(t, T, 1500, dy=-150)
    T.face(t, "annoyed")
    # pega o travesseiro
    t += 0.4
    T.pose(t, 0.35, "io", lean=32, rs=70, re=10)
    T.look(t, gx=0.8, gy=0.6, head=10)
    pillow.attach(t + 0.32, T, "r", dx=10, dy=10, blend=0.15)
    T.pose(t + 0.35, 0.45, "io", lean=0)
    T.arms(t + 0.4, "hold_high", 0.4)
    T.look(t + 0.5, gx=0.2, gy=-1, head=-12)
    t += 1.1
    # cobre os ouvidos: para isso, solta o travesseiro
    T.face(t, "grit")
    T.arms(t, "ears", 0.25)
    S.hush(t - 0.3, 0.8)
    px, py = pillow.pos(t)
    cx, cy = clock.pos(hit + 0.1)
    flight = math.sqrt(2 * (py - (ceil + 60)) / (9.8 * 0.62 * st.ppm))
    p_hit = pillow.release(t, vx=(cx - 150 - px) / flight, vy=0, spin=60, land_rot=8)
    clock.key(p_hit, 0, ring=0.0)
    S.sfx(p_hit, "alarm_stop", 1.0)
    T.look(t + 0.2, gx=0.3, gy=-1, head=-18)
    T.face(t + 0.25, "surprised")
    pillow.z = 0.7
    # ---------------------------------------------------------------- 2: narração
    S.t = p_hit + 0.5
    # no corte, ele já saiu da cama: de pé no chão, corpo inteiro (nada de "sem perna")
    tc = S.t - 0.2
    S.cut(tc, st.W / 2, st.H / 2 - 40, st.W * 0.95)
    T.arms(S.t, "relax", 0.5)
    T.face(S.t + 0.5, "neutral")
    t0, t1 = S.say("narrador", "Esse é o Tião.", gap=0.15)
    T.look(t0 + 0.4, gx=0.5, gy=0.1, head=0)
    S.frame(t1 - 0.1, (cx + 20, ceil + 120), 1000)
    t_teto = t1
    t0, t1 = S.say("narrador", "Aquilo no teto é o despertador dele.", gap=0.25)
    t0, t1 = S.say("narrador", "E aquilo... era o travesseiro.", gap=0.5)
    S.move(t_teto, t1 - 0.65 - t_teto, cx - 60, ceil + 125, 860, ease="lin")   # zoom lento: plano nunca parado
    S.frame(t1 - 0.6, T, 1250, dy=-60)
    T.face(t1 - 0.4, "worried")
    T.look(t1 - 0.4, gx=-0.4, gy=-0.6, head=-6)
    # ---------------------------------------------------------------- 3: a meia, de propósito
    t = S.t + 0.2
    T.look(t, gx=0.6, gy=0.8, head=8)
    T.pose(t + 0.1, 0.4, "io", lean=22, rs=55, re=5)
    sock.attach(t + 0.45, T, "r", dx=0, dy=14, rot=10, blend=0.15)
    T.pose(t + 0.55, 0.45, "io", lean=0, rs=60, re=70)
    T.look(t + 0.7, gx=0.9, gy=0.0, head=4)
    T.face(t + 0.7, "determined")
    t += 1.8
    S.frame(t - 0.1, T, 900, dx=120, dy=40)
    T.pose(t, 0.1, hand_r="open")
    S.hush(t - 0.4, 0.7)
    s_hit = sock.release(t, vy=-120, spin=-200, land_rot=170)
    T.look(t + 0.12, gx=0.6, gy=-1, head=-14, lean=-4)
    T.face(t + 0.15, "bored")
    S.t = t + 0.9
    S.frame(S.t, (st.W / 2 - 300, st.H / 2 - 120), 2300)
    t0, t1 = S.say("narrador", "Desde hoje de manhã, tudo que o Tião solta...", gap=0.35)
    S.frame(t1 - 0.2, T, 760, dy=-30)
    T.look(t1 - 0.1, gx=0.0, gy=0.0, head=0, lean=0, turn=0.6)
    t0, t1 = S.say("narrador", "cai pra cima.", gap=0.25)
    T.face(t1, "shout")
    T.arms(t1 - 0.1, "shrug", 0.25, ease="back")
    T.anticip(t1 - 0.15)
    t0, t1 = S.say("tiao", "Mas por quê?!", gap=0.4)
    T.face(t1 + 0.1, "sad")
    T.arms(t1 + 0.1, "relax", 0.6)
    S.frame(t1 + 0.1, (st.W / 2, st.H / 2 + 50), st.W * 0.9)
    t0, t1 = S.say("narrador", "Ninguém sabe. Mas a pergunta mais importante é outra.", gap=0.3)
    T.look(t0 + 1.2, gx=0.2, gy=-1, head=-15)
    T.walk(t0 + 0.4, 2150, speed=1.0)
    # câmera sobe devagar até o teto
    S.move(t1 - 0.4, 3.2, cx - 200, ceil + 250, 1400, ease="sine")
    S.t += 0.3
    t0, t1 = S.say("narrador", "E se tudo que você soltasse... caísse pra cima?", gap=0.6)
    S.hush(t1 - 0.1, 0.5)
    S.end(0.3)
    return S


def build_title(k=1.0):
    """Cartela: as letras do título caem de baixo pra cima e grudam no teto."""
    S = Seq("c0_titulo", "quarto", 0, "Título", k=k)
    st = S.set
    S.cut(0, 1500, st.ceil_y + 260, 1500)
    words = ["TUDO", "QUE", "O", "TIÃO", "SOLTA", "CAI", "PRA", "CIMA"]
    lines = [words[:4], words[4:]]
    font = skia.Font(FONT, 120)
    font.setEmbolden(True)
    letters = []
    for li, ws in enumerate(lines):
        text = " ".join(ws)
        widths = [font.measureText(ch) for ch in text]
        total = sum(widths)
        x = W / 2 - total / 2
        for i, ch in enumerate(text):
            if ch != " ":
                letters.append((ch, x, 200 + li * 150, len(letters)))
            x += widths[i]
    S.sfx(0.1, "whoosh_up", 0.6)

    def draw(canvas, t):
        canvas.drawColor(C("#321A38", 70))
        for ch, x, y, i in letters:
            t0 = 0.25 + i * 0.07
            if t < t0:
                yy = H + 150
            else:
                d = t - t0
                travel = H + 150 - y
                dur = 0.42
                if d < dur:
                    u = d / dur
                    yy = H + 150 - travel * u * u
                    sq = 0
                else:
                    yy = y
                    dh = d - dur
                    sq = math.exp(-9 * dh) * math.cos(20 * dh) * 0.25
                canvas.save()
                canvas.translate(x + 40, yy - 40)
                if d >= dur:
                    canvas.scale(1 + sq * 0.5, 1 - sq)
                canvas.rotate((i % 3 - 1) * 4)
                col = "#FFC94A" if i >= 12 else ("#F08A78" if i % 2 == 0 else "#3FB8AC")
                pth = font.getPath(font.textToGlyphs(ch)[0]) if False else None
                outline = skia.Paint(AntiAlias=True, Color=C("#321A38"), StrokeWidth=16)
                outline.setStyle(skia.Paint.kStroke_Style)
                outline.setStrokeJoin(skia.Paint.kRound_Join)
                canvas.drawString(ch, -40, 40, font, outline)
                canvas.drawString(ch, -40, 40, font, P_fill(col))
                canvas.restore()
            if t0 + 0.42 - 0.02 < t < t0 + 0.42 + 0.02:
                pass
        if t > 2.6:
            a = min(1.0, (t - 2.6) / 0.4)
            f2 = skia.Font(FONT, 46)
            txt = "um episódio sobre a gravidade ao contrário"
            w = f2.measureText(txt)
            canvas.drawString(txt, W / 2 - w / 2, 560, f2, P_fill("#FBF8F3", int(255 * a)))

    for ch, x, y, i in letters:
        S.sfx(0.25 + i * 0.07 + 0.42, "tik", 0.35)
    S.custom(draw, screen=True)
    S.t = 4.6
    S.end(0.0)
    S.fade_out = 0.35
    return S
