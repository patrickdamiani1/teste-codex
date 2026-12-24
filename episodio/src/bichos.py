"""EP04 · os bichos: cachorros, gata, passarinho e tartaruga, de corpo inteiro e com a boca sincronizada com a fala.

Mesma linguagem dos personagens humanos: contorno roxo, sombra de um lado, olhos grandes.
Tudo em centímetros, com a origem no chão e o bicho virado para a direita.
"""
import math, random
import skia
from anim import Animated, clamp, lerp
from rig import P_fill, P_line, filled, ellipse_path, rrect_path, shade, C

OUT, INN, ESC = 1.5, 0.95, "#321A38"

BICHOS = {
    # escala, perna, comprimento, raios (anca, peito, cabeça), cores
    "joaozinho": dict(tipo="cao", k=1.15, perna=17, comp=27, rq=10, rp=11, rc=14, pelo="#DE9A4A", claro="#FBE6C6", orelha="#A9622F",
                      coleira="#E2453C", medalha="#FFD34F", rabo=21, orelhas="caidas"),
    "pipoca": dict(tipo="cao", k=0.92, perna=12, comp=20, rq=10, rp=11, rc=13.5, pelo="#FFF6EC", claro="#FFFFFF", orelha="#F1DCD0",
                   coleira="#F07BA6", medalha="#FFD34F", rabo=12, orelhas="pompom", laco="#F07BA6"),
    "trovao": dict(tipo="cao", k=1.62, perna=19, comp=30, rq=11, rp=13.5, rc=13.5, pelo="#8A5E4E", claro="#EBC9A4", orelha="#5E3C38",
                   coleira="#3E8FD0", medalha="#FBF8F3", rabo=17, orelhas="grandes"),
    "sardinha": dict(tipo="gato", k=1.02, perna=14, comp=25, rq=8.5, rp=8.5, rc=12.5, pelo="#9A93B8", claro="#F4F0FA", orelha="#F0A8B8",
                     coleira="#3FB8AC", medalha="#FFD34F", rabo=30, orelhas="pontudas", listras="#6F688F"),
}
RASCUNHO = dict(x=0.0, y=0.0, facing=1.0, lift=0.0, rot=0.0, senta=0.0, abaixa=0.0, rabo=0.75, abana=0.0, orelha=0.0,
                hx=0.0, hy=0.0, head_rot=0.0, gaze_x=0.3, gaze_y=0.0, lid=0.0, eyes="open", brow=0.0, brow_ang=0.0,
                mouth="smile", treme=0.0, lagrima=0.0, casco=0.0, voa=0.0, visible=1.0)
CARAS = {
    "feliz": dict(eyes="open", brow=0.3, brow_ang=-4, mouth="smile"),
    "alegre": dict(eyes="happy", brow=0.5, brow_ang=-4, mouth="grin"),
    "normal": dict(eyes="open", brow=0.0, brow_ang=0, mouth="fecha"),
    "deboche": dict(eyes="open", brow=-0.2, brow_ang=6, mouth="smile"),
    "surpreso": dict(eyes="open", brow=1.0, brow_ang=-6, mouth="o"),
    "medo": dict(eyes="small", brow=1.0, brow_ang=-20, mouth="treme"),
    "triste": dict(eyes="open", brow=0.6, brow_ang=-22, mouth="triste"),
}


def _dois(ax, ay, fx, fy, L, lado):
    """joelho de uma perna de duas partes iguais, dobrando para 'lado'"""
    dx, dy = fx - ax, fy - ay
    d = max(1e-3, min(math.hypot(dx, dy), 2 * L * 0.999))
    h = math.sqrt(max(0.0, L * L - d * d / 4))
    return ax + dx / 2 + lado * h * dy / d, ay + dy / 2 - lado * h * dx / d


def _tubo(c, pts, w, cor, curva=False):
    p = skia.Path(); p.moveTo(*pts[0])
    if curva:
        p.cubicTo(*pts[1], *pts[2], *pts[3])
    else:
        for q in pts[1:]:
            p.lineTo(*q)
    c.drawPath(p, P_line(w + 2 * OUT)); c.drawPath(p, P_line(w, shade(cor)))
    q = skia.Path(p); q.offset(-w * 0.12, -w * 0.08); c.drawPath(q, P_line(w * 0.74, cor))


def _corpo(a, ra, b, rb):
    """casca que envolve dois círculos"""
    p = ellipse_path(a[0], a[1], ra, ra)
    p = skia.Op(p, ellipse_path(b[0], b[1], rb, rb), skia.kUnion_PathOp)
    d = math.hypot(b[0] - a[0], b[1] - a[1])
    if d > abs(ra - rb):
        t = math.atan2(b[1] - a[1], b[0] - a[0]); k = math.acos((ra - rb) / d)
        q = skia.Path()
        for i, (o, r, s) in enumerate(((a, ra, 1), (b, rb, 1), (b, rb, -1), (a, ra, -1))):
            (q.lineTo if i else q.moveTo)(o[0] + r * math.cos(t + s * k), o[1] + r * math.sin(t + s * k))
        q.close(); p = skia.Op(p, q, skia.kUnion_PathOp)
    return p


def _olhos(c, p, cx, cy, sep, rx, ry, pelo, sobr=ESC):
    lid = clamp(p["lid"])
    for sx in (-1, 1):
        x = cx + sx * sep; ex = rx * (0.88 if sx < 0 else 1.0)
        if p["eyes"] == "happy" or lid > 0.95:
            q = skia.Path(); up = -1 if p["eyes"] == "happy" else 0.6
            q.moveTo(x - ex, cy + (ry * 0.2 if up < 0 else 0)); q.quadTo(x, cy + up * ry, x + ex, cy + (ry * 0.2 if up < 0 else 0))
            c.drawPath(q, P_line(INN + 0.6))
        else:
            e = ellipse_path(x, cy, ex, ry)
            c.drawPath(e, P_fill("#FFFDF8")); c.save(); c.clipPath(e, doAntiAlias=True)
            r = rx * (0.68 if p["eyes"] != "small" else 0.36)
            px, py = x + p["gaze_x"] * ex * 0.42, cy + p["gaze_y"] * ry * 0.42
            c.drawCircle(px, py, r, P_fill(ESC)); c.drawCircle(px - r * 0.35, py - r * 0.4, r * 0.33, P_fill("#FFFFFF"))
            if lid > 0.02:
                c.drawRect(skia.Rect.MakeLTRB(x - ex - 1, cy - ry - 1, x + ex + 1, cy - ry + 2 * ry * lid), P_fill(shade(pelo, 0.12)))
            c.restore(); c.drawPath(e, P_line(INN))
        c.save(); c.translate(x, cy - ry - 2.0 - p["brow"] * 1.7); c.rotate(-p["brow_ang"] * sx)
        c.drawLine(-ex * 0.7, 0, ex * 0.7, 0, P_line(1.35, sobr)); c.restore()


def _boca(c, p, x, y, w):
    talk, m = clamp(p.get("talk", 0.0)), p["mouth"]
    if talk > 0.07 or m in ("o", "grin"):
        t = max(talk, {"o": 0.5, "grin": 0.45}.get(m, 0))
        ww = w * ({"a": 1.0, "e": 1.1, "o": 0.7}.get(p.get("vowel", "a"), 1.0) if m != "o" or talk > 0.07 else 0.55)
        h = w * (0.35 + 1.15 * t)
        q = skia.Path(); q.moveTo(x - ww, y); q.quadTo(x, y + 1.0, x + ww, y)
        q.cubicTo(x + ww * 0.95, y + h * 1.15, x - ww * 0.95, y + h * 1.15, x - ww, y); q.close()
        c.drawPath(q, P_fill("#5A2436")); c.save(); c.clipPath(q, doAntiAlias=True)
        c.drawOval(skia.Rect.MakeLTRB(x - ww * 0.62, y + h * 0.42, x + ww * 0.62, y + h * 1.3), P_fill("#EE7F8C")); c.restore()
        c.drawPath(q, P_line(INN + 0.15)); return
    q = skia.Path()
    if m == "treme":
        q.moveTo(x - w, y + 1.4)
        for i in range(4):
            q.quadTo(x - w + (i + 0.5) * w / 2, y + (2.8 if i % 2 else 0.0), x - w + (i + 1) * w / 2, y + 1.4)
    elif m == "triste":
        q.moveTo(x - w * 0.8, y + 2.6); q.quadTo(x, y - 0.6, x + w * 0.8, y + 2.6)
    else:
        b = 2.8 if m == "smile" else 1.4
        q.moveTo(x - w, y - 0.2); q.quadTo(x - w * 0.5, y + b, x, y); q.quadTo(x + w * 0.5, y + b, x + w, y - 0.2)
    c.drawPath(q, P_line(INN + 0.15))


def _quadrupede(c, p, s, t, fase, amp):
    L, comp, rq, rp, r = s["perna"], s["comp"], s["rq"], s["rp"], s["rc"]
    gato = s["tipo"] == "gato"
    se, ab = clamp(p["senta"]), clamp(p["abaixa"])
    mist = lambda pe, st, bx: lerp(lerp(pe, st, se), bx, ab)
    bob = abs(math.sin(fase)) * 1.6 * amp
    Q = [-comp / 2 + mist(0, 4, 0), -mist(L + rq * 0.55, rq + 0.5, rq - 0.5) - bob]
    P = [comp / 2 + mist(0, -4.5, 1), -mist(L + rp * 0.55, L + rp * 0.95, rp - 1.5) - bob]
    # rabo: 1 = em pé, 0 = caído, -1 = entre as pernas
    a = math.radians(lerp(-62, 62, (p["rabo"] + 1) / 2) + p["abana"] * 24 * math.sin(t * 17)); T = s["rabo"]
    rx, ry = Q[0] - rq * 0.72, Q[1] - rq * 0.35
    if p["rabo"] > -0.45:
        d = (-math.cos(a), -math.sin(a)); g = 0.55 if p["rabo"] > 0 else 0.2
        n = (d[1], -d[0])
        pts = [(rx, ry), (rx + d[0] * T * 0.4, ry + d[1] * T * 0.35), (rx + d[0] * T * 0.95 + n[0] * T * 0.1, ry + d[1] * T * 0.8), (rx + d[0] * T * 0.8 - n[0] * T * g * 0.8, ry + d[1] * T * 1.1)]
    else:
        pts = [(rx + 2, ry + 3), (rx - 4, ry + rq), (rx, -2.5), (min(P[0], rx + T * 0.75), -2.5)]
    _tubo(c, pts, 3.4 if gato else 4.6, s["pelo"], True)
    if s["orelhas"] == "pompom":
        filled(c, _nuvem(pts[3][0], pts[3][1], 5.2), s["pelo"], 1, OUT)
    # pernas: (âncora, pé de pé/sentado/abaixado, fase, dobra)
    def perna(o, rr, x0, xs, xb, f, dobra, cor):
        ax, ay = o[0] + x0 * 0.3, o[1] + rr * 0.35
        passo = math.sin(fase + f) * 8.5 * amp
        fx = o[0] + mist(x0, xs, xb) + passo * (1 - se) * (1 - ab)
        fy = -2.6 - max(0.0, math.cos(fase + f)) * 5 * amp
        w = 5.6 if not gato else 4.6
        L1 = max(0.525 * (L + rr * 0.2 - 2.6), rr * 0.42)
        jx, jy = _dois(ax, ay, fx, fy, L1, dobra)
        _tubo(c, [(ax, ay), (jx, min(jy, -2.6)), (fx, fy)], w, cor)
        filled(c, rrect_path(fx - 3.4, fy - 2.4, fx + 5.4, fy + 2.6, 2.4), s["claro"], 1, OUT * 0.8, band=False)
    esc = shade(s["pelo"], 0.2)
    perna(Q, rq, 3, 9, 7, math.pi * 0.5, -1, esc); perna(P, rp, 4, 5, 11, math.pi * 1.5, 1, esc)
    hx = P[0] + mist(rp * 0.7, rp * 0.45, rp * 1.0) + p["hx"]
    hy = P[1] - mist(rp * 0.5 + r * 1.05, rp * 0.45 + r * 1.12, r * 0.5) + p["hy"]
    N0, N1 = (P[0] - rp * 0.02, P[1] - rp * 0.2), (hx - r * 0.12, hy + r * 0.55)
    pesc = _corpo(N0, rp * 0.78, N1, r * 0.52)
    corpo = skia.Op(_corpo(Q, rq, P, rp), pesc, skia.kUnion_PathOp)
    filled(c, corpo, s["pelo"], 1, 0)
    c.save(); c.clipPath(corpo, doAntiAlias=True)
    c.drawPath(_corpo((Q[0], Q[1] + rq * 0.95), rq * 0.55, (P[0] + rp * 0.55, P[1] + rp * 0.55), rp * 0.72), P_fill(s["claro"]))
    if s.get("listras"):
        for i in range(4):
            u = (i + 0.4) / 4; x, y = lerp(Q[0] - 3, P[0] - 4, u), lerp(Q[1], P[1], u)
            c.drawLine(x, y - rq * 1.3, x + 1.5, y - rq * 0.25, P_line(2.4, s["listras"]))
    c.restore(); c.drawPath(corpo, P_line(OUT))
    if se > 0.4 or ab > 0.4:                      # coxa dobrada
        filled(c, ellipse_path(Q[0] + 3, Q[1] + rq * 0.25, rq * 0.78, rq * 0.7), s["pelo"], 1, OUT * 0.8)
        filled(c, rrect_path(Q[0] + 3, -4.6, Q[0] + 15, 0, 2.3), s["claro"], 1, OUT * 0.8, band=False)
    else:
        perna(Q, rq, -1, 5, 3, math.pi * 1.5, -1, s["pelo"])
    perna(P, rp, 0, 1, 7, math.pi * 0.5, 1, s["pelo"])
    # coleira
    u = 0.66 if ab < 0.5 else 0.75
    mx, my = lerp(N0[0], N1[0], u), lerp(N0[1], N1[1], u)
    an = math.degrees(math.atan2(N1[1] - N0[1], N1[0] - N0[0])) + 90
    c.save(); c.clipPath(pesc, doAntiAlias=True); c.translate(mx, my); c.rotate(an)
    c.drawLine(-r, 0, r, 0, P_line(5.4)); c.drawLine(-r, 0, r, 0, P_line(3.4, s["coleira"])); c.restore()
    c.drawPath(pesc, P_line(0.01))
    filled(c, ellipse_path(mx + r * 0.42, my + 5.0, 2.9, 2.9), s["medalha"], 1, OUT * 0.7, band=False)
    # cabeça
    c.save(); c.translate(hx, hy + r * 0.5); c.rotate(p["head_rot"]); c.translate(0, -r * 0.5)
    _cabeca(c, p, s, r, gato)
    c.restore()
    return hx, hy


def _nuvem(x, y, r):
    q = ellipse_path(x, y, r * 0.8, r * 0.8)
    for i in range(7):
        a = i * math.tau / 7
        q = skia.Op(q, ellipse_path(x + math.cos(a) * r * 0.6, y + math.sin(a) * r * 0.6, r * 0.45, r * 0.45), skia.kUnion_PathOp)
    return q


def _cabeca(c, p, s, r, gato):
    fx, ore, o = r * 0.2, p["orelha"], s["orelhas"]          # orelha: 1 em pé/atenta, -1 colada para trás
    def orelha(sx):
        c.save(); c.translate(fx * 0.4 + sx * r * (0.68 if o == 'pontudas' else 0.86), -r * (0.62 if o == 'pontudas' else 0.52))
        if o == "pontudas":
            c.scale(sx, 1); c.rotate(-12 + max(0, -ore) * 62)
            q = skia.Path(); q.moveTo(-r * 0.4, r * 0.25); q.lineTo(r * 0.12, -r * 0.85); q.lineTo(r * 0.42, r * 0.4); q.close()
            filled(c, q, s["pelo"], 1, OUT); q2 = skia.Path(q); q2.transform(skia.Matrix.Scale(0.52, 0.52)); c.drawPath(q2, P_fill(s["orelha"]))
        elif o == "pompom":
            filled(c, _nuvem(sx * r * 0.45, r * (0.55 - 0.3 * ore), r * 0.55), s["orelha"], 1, OUT)
        else:
            g = 1.35 if o == "grandes" else 1.0
            c.scale(sx, 1); c.rotate(-28 * max(0, ore) - 4 + 12 * max(0, -ore)); c.scale(1 - 0.18 * max(0, -ore), 1)
            q = skia.Path(); q.moveTo(-r * 0.25, -r * 0.12)
            q.cubicTo(r * 0.35, -r * 0.5, r * 0.85, -r * 0.05 * g, r * 0.72, r * 0.75 * g)
            q.cubicTo(r * 0.62, r * 1.0 * g, r * 0.3, r * 0.92 * g, r * 0.2, r * 0.45); q.close()
            filled(c, q, s["orelha"], 1, OUT)
        c.restore()
    if o == "pontudas":
        orelha(-1); orelha(1)
    cab = ellipse_path(0, 0, r * 1.02, r * 0.94)
    filled(c, cab, s["pelo"], 1, 0)
    c.save(); c.clipPath(cab, doAntiAlias=True)
    if s.get("listras"):
        for k in (-1, 0, 1):
            c.drawLine(fx + k * r * 0.24, -r * 1.0, fx + k * r * 0.2, -r * 0.62, P_line(1.9, s["listras"]))
    elif o == "caidas":                            # malha clara na testa
        c.drawPath(ellipse_path(fx * 1.2, -r * 0.75, r * 0.2, r * 0.75), P_fill(s["claro"]))
    c.restore(); c.drawPath(cab, P_line(OUT))
    foc = ellipse_path(fx * 1.5, r * 0.4, r * (0.5 if gato else 0.62), r * (0.34 if gato else 0.45))
    c.drawPath(foc, P_fill(s["claro"])); c.drawPath(foc, P_line(INN * 0.7, shade(s["claro"], 0.35)))
    for sx in (-1, 1):
        c.drawOval(skia.Rect.MakeXYWH(fx + sx * r * 0.66 - r * 0.15, r * 0.1, r * 0.3, r * 0.17), P_fill("#F09A8C", 110))
    _olhos(c, p, fx, -r * 0.16, r * 0.4, r * 0.25, r * 0.31, s["pelo"])
    nx, ny = fx * 1.75, r * (0.2 if gato else 0.14)
    _boca(c, p, nx, r * 0.45, r * 0.3)
    n = ellipse_path(nx, ny, r * (0.1 if gato else 0.19), r * (0.075 if gato else 0.135))
    c.drawPath(n, P_fill("#E98A9C" if gato else ESC)); c.drawLine(nx, ny, nx, r * 0.44, P_line(INN * 0.8))
    if gato:
        for sx in (-1, 1):
            for k in (-1, 1):
                c.drawLine(nx + sx * r * 0.42, r * 0.36 + k * 1.0, nx + sx * r * 1.05, r * 0.32 + k * 2.6, P_line(INN * 0.55))
    else:
        c.drawCircle(nx - r * 0.06, ny - r * 0.05, r * 0.045, P_fill("#FFFFFF"))
        orelha(-1); orelha(1)
    if s.get("laco"):
        for sx in (-1, 1):
            q = skia.Path(); q.moveTo(0, -r * 0.95); q.lineTo(sx * r * 0.42, -r * 1.25); q.lineTo(sx * r * 0.42, -r * 0.72); q.close()
            filled(c, q, s["laco"], 1, OUT * 0.8, band=False)
        filled(c, ellipse_path(0, -r * 0.96, r * 0.12, r * 0.12), s["laco"], 1, OUT * 0.7, band=False)
    if p["lagrima"] > 0.02:
        for sx in (-1, 1):
            y = r * 0.15 + p["lagrima"] * r * 0.35
            c.drawPath(ellipse_path(fx + sx * r * 0.5, y, r * 0.075, r * 0.12), P_fill("#7CCBF0")); c.drawPath(ellipse_path(fx + sx * r * 0.5, y, r * 0.075, r * 0.12), P_line(0.5))


def _bemtevi(c, p, t):
    """Zé Bico: bem-te-vi de barriga amarela, faixa branca na cabeça"""
    v = clamp(p["voa"]); b = math.sin(t * 34) * v
    m = "#9A6A3E"
    q = skia.Path(); q.moveTo(-8, -12); q.lineTo(-23, -7 + 3 * b); q.lineTo(-21, -2 + 3 * b); q.lineTo(-6, -7); q.close(); filled(c, q, m, 1, OUT * 0.8, band=False)
    if v < 0.5:
        for x in (-1, 4):
            c.drawLine(x, -5, x + 0.5, 0, P_line(1.5, "#5B4A40")); c.drawLine(x - 1.5, -0.3, x + 3, -0.3, P_line(1.5, "#5B4A40"))
    corpo = ellipse_path(0, -12, 11.5, 9); filled(c, corpo, "#FFD23F", 1, OUT)
    def asa():
        c.save(); c.translate(-1, -15)
        q = skia.Path(); k = lerp(0.55, 0, v) + 1.15 * -b
        q.moveTo(5, 0); q.cubicTo(2, 10 * k, -10, 14 * k, -19, 11 * k); q.cubicTo(-14, 4 * k, -9, -1, -4, -2); q.close()
        filled(c, q, m, 1, OUT * 0.8, band=False); c.restore()
    asa()
    c.save(); c.translate(8, -23); c.rotate(p["head_rot"])
    cab = ellipse_path(0, 0, 9.5, 9); filled(c, cab, "#FBF8F3", 1, 0, band=False)
    c.save(); c.clipPath(cab, doAntiAlias=True)
    c.drawRect(skia.Rect.MakeLTRB(-12, -12, 12, -6.4), P_fill("#3A2E3C")); c.drawRect(skia.Rect.MakeLTRB(-12, -3.0, 12, 2.8), P_fill("#3A2E3C"))
    c.drawRect(skia.Rect.MakeLTRB(-12, 4.6, 12, 12), P_fill("#FFD23F")); c.restore(); c.drawPath(cab, P_line(OUT))
    op = clamp(p.get("talk", 0.0)) * 4.5 + (1.8 if p["mouth"] == "o" else 0)
    for dy, w, cor in ((op, 7, "#5A4A40"), (-op * 0.45, 9.5, "#3A2E3C")):
        q = skia.Path(); q.moveTo(8, 1 + (0 if dy > 0 else -1.4)); q.lineTo(8 + w, 1.6 + dy); q.lineTo(8, 3.6 + (0.6 if dy > 0 else -1.2)); q.close()
        c.drawPath(q, P_fill(cor)); c.drawPath(q, P_line(0.7))
    _olhos(c, p, 1.8, -1.0, 3.5, 2.9, 3.6, "#3A2E3C", "#FFFFFF" if False else ESC)
    c.restore()


def _tartaruga(c, p, t, fase, amp):
    """Dona Lenta: jabuti de óculos; casco=1 esconde a cabeça e as pernas"""
    k = clamp(p["casco"]); v = "#8FBF6A"; d = 7.5 * k
    for x, f in ((-12, 0), (-5, 2.6), (7, 1.3), (14, 3.9)):
        filled(c, rrect_path(x - 3.4 + 2 * math.sin(fase + f) * amp, -12, x + 3.4 + 2 * math.sin(fase + f) * amp, -d, 3), shade(v, 0.15) if f in (2.6, 3.9) else v, 1, OUT, band=False) if k < 0.85 else None
    c.save(); c.translate(lerp(29, 10, k) + p["hx"], lerp(-24, -13, k) + p["hy"]); c.rotate(p["head_rot"])
    if k < 0.97:
        c.save(); c.scale(lerp(1, 0.55, k), lerp(1, 0.55, k))
        c.drawLine(-14, 11, -4, 3, P_line(9 + 2 * OUT)); c.drawLine(-14, 11, -4, 3, P_line(9, v))
        filled(c, ellipse_path(0, 0, 11, 10), v, 1, OUT)
        _olhos(c, p, 2.5, -1.5, 4.4, 3.0, 3.6, v)
        for sx in (-1, 1):
            c.drawCircle(2.5 + sx * 4.5, -1.3, 4.6, P_line(1.0, "#C2413B"))
        _boca(c, p, 3.6, 5.0, 3.4); c.restore()
    c.restore()
    c.save(); c.translate(0, 5 * k)
    casco = skia.Path(); casco.moveTo(-22, -6); casco.cubicTo(-22, -36, 21, -36, 22, -6); casco.quadTo(0, -1.5, -22, -6); casco.close()
    filled(c, casco, "#B5743F", 1, 0); c.save(); c.clipPath(casco, doAntiAlias=True)
    for x, y in ((-13, -14), (0, -19), (13, -14), (-6.5, -7), (6.5, -7), (-7, -28), (7, -28)):
        q = skia.Path()
        for i in range(6):
            a = math.pi / 6 + i * math.pi / 3; (q.lineTo if i else q.moveTo)(x + 6.4 * math.cos(a), y + 5.6 * math.sin(a))
        q.close(); c.drawPath(q, P_fill("#D9A05A")); c.drawPath(q, P_line(0.8, "#7A4A2A"))
    c.restore(); c.drawPath(casco, P_line(OUT))
    c.drawLine(-22, -6, 22, -6, P_line(3.2 + OUT)); c.drawLine(-22, -6, 22, -6, P_line(3.2, "#EBC98A")); c.restore()


class Bicho(Animated):
    """bicho animado: mesma ideia do Actor (key, face, walk), com fala sincronizada"""

    def __init__(self, seq, quem, x, y, facing=1, z=1.0, scale=1.0, **p):
        super().__init__(**{**RASCUNHO, "x": x, "y": y, "facing": facing, **p})
        self.seq, self.kname, self.z, self.scale = seq, quem, z, scale
        self.s = BICHOS.get(quem, dict(tipo=quem, k=1.0))
        self.seed = sum(map(ord, quem)) % 17
        self.sombra = True

    def pose(self, t, dur=0.3, ease="io", **v):
        return self.key(t, dur, ease, **v)

    def face(self, t, nome, dur=0.15):
        v = dict(CARAS[nome]); txt = {k: v.pop(k) for k in ("eyes", "mouth")}
        self.key(t, 0, **txt); self.key(t, dur, **v)

    def walk(self, t, x, speed=1.2, face=True):
        x0 = self.get("x", t); d = abs(x - x0) / (speed * self.seq.set.ppm)
        if face and abs(x - x0) > 1:
            self.key(t, 0.12, facing=1 if x > x0 else -1)
        self.key(t, max(0.15, d), "sine" if d > 1.2 else "io", x=x)
        return t + max(0.15, d)

    def pula(self, t, h=0.25, dur=0.45):
        H = h * self.seq.set.ppm
        self.key(t, dur * 0.5, "out", lift=H); self.key(t + dur * 0.5, dur * 0.5, "in", lift=0.0)

    def draw(self, c, t):
        if self.get("visible", t) < 0.5:
            return
        p = self.snapshot(t); S = self.seq
        k = S.set.ppm / 100 * self.s["k"] * self.scale
        v = (self.get("x", t + 1 / 60) - self.get("x", t - 1 / 60)) * 30 / (k * 100)
        amp = clamp(abs(v) / 0.45); fase = p["x"] / (k * 14) if amp > 0.04 else 0.0
        amp = amp if amp > 0.04 else 0.0
        ph = (t + self.seed * 0.41) % (2.9 + self.seed * 0.07)
        if ph < 0.16:
            p["lid"] = max(p["lid"], math.sin(ph / 0.16 * math.pi))
        for ln in S.lines:
            if ln["who"] == self.kname and ln["t0"] <= t < ln["t1"]:
                op, vow = ln["line"].envelope(); i = int((t - ln["t0"]) * 100)
                if 0 <= i < len(op):
                    p["talk"], p["vowel"] = float(op[i]), str(vow[i]); p["head_rot"] += math.sin(t * 8) * 2.2 * float(op[i]); p["hy"] -= 0.8 * float(op[i])
                break
        if self.sombra:
            w = (24 if self.s["tipo"] in ("cao", "gato") else 20) * k * (1 - 0.3 * clamp(p["lift"] / S.set.ppm))
            c.drawOval(skia.Rect.MakeXYWH(p["x"] - w, p["y"] - w * 0.12, 2 * w, w * 0.26), P_fill(ESC, 70))
        c.save()
        c.translate(p["x"] + p["treme"] * 0.7 * k * math.sin(t * 71), p["y"] - p["lift"])
        f = p["facing"] if abs(p["facing"]) > 0.08 else 0.08
        c.scale(k * f, k * (1 + 0.008 * math.sin(t * 2.6 + self.seed))); c.rotate(p["rot"])
        p["hy"] += p["treme"] * 0.5 * math.sin(t * 83)
        ty = self.s["tipo"]
        if ty in ("cao", "gato"):
            _quadrupede(c, p, self.s, t, fase, amp)
        elif ty == "zebico":
            _bemtevi(c, p, t)
        else:
            _tartaruga(c, p, t, fase, amp)
        c.restore()
