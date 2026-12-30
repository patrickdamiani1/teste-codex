"""Personagens 3D no estilo novo: volume de verdade, contorno roxo-escuro e sombra lilás suave.

Cada peça é uma grade de pontos (n anéis x m gomos) calculada aqui, quadro a quadro; o Blender só recebe os pontos prontos.
A luz é pintada pelo próprio material (não tem chuvisco e cada quadro sai em segundos).

Medidas do personagem em raios da cabeça (R = 1): olha para -Y, X para a direita de quem vê, Z para cima, chão em z = 0.
"""
import math
import bpy
import numpy as np

TINTA = "#1E0B50"
LINHA = 0.034                       # espessura do contorno (em raios da cabeça)
A = lambda *v: np.array(v, float)


def lin(h, k=1.0):
    if not isinstance(h, str):
        return np.asarray(h, float) * k
    h = h.lstrip("#"); c = np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]); return np.where(c > 0.04045, ((c + 0.055) / 1.055) ** 2.4, c / 12.92) * k


def mix(a, b, u):
    a, b = (lin(x) if isinstance(x, str) else np.asarray(x) for x in (a, b)); return a + (b - a) * u


def uni(v):
    v = np.asarray(v, float); return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


def passo(x, a, b):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def giro(yaw=0.0, pitch=0.0, roll=0.0):
    """matriz de rotação em graus: yaw gira para os lados, pitch levanta o queixo, roll tomba"""
    y, p, r = (math.radians(v) for v in (yaw, pitch, roll)); cy, sy, cp, sp, cr, sr = math.cos(y), math.sin(y), math.cos(p), math.sin(p), math.cos(r), math.sin(r)
    return A([cy, -sy, 0], [sy, cy, 0], [0, 0, 1]) @ A([1, 0, 0], [0, cp, sp], [0, -sp, cp]) @ A([cr, 0, sr], [0, 1, 0], [-sr, 0, cr])


# ---------------------------------------------------------------- formas
def fio(pts, n):
    """linha macia pelos pontos, com n amostras igualmente espaçadas"""
    p = np.asarray(pts, float)
    if len(p) == 2:
        return p[0] + (p[1] - p[0]) * np.linspace(0, 1, n)[:, None]
    q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); k = 14; t = np.linspace(0, 1, k, endpoint=False)[:, None]; o = []
    for i in range(1, len(q) - 2):
        a, b, c, d = q[i - 1], q[i], q[i + 1], q[i + 2]; o.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    o = np.vstack(o + [p[-1:]]); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(o, axis=0), axis=1))]); u = np.linspace(0, s[-1], n); return np.stack([np.interp(u, s, o[:, j]) for j in range(o.shape[1])], 1)


def eixos(C, up=None):
    """direção da linha e dois vetores de lado em cada ponto, sem torcer"""
    T = uni(np.gradient(C, axis=0)); n = len(C); N = np.zeros_like(C)
    if up is not None and np.ndim(up) == 2:
        up = fio(up, n) if len(up) != n else np.asarray(up, float)
        N = uni(up - (up * T).sum(1, keepdims=True) * T)
    else:
        u = A(0, -1, 0) if up is None else np.asarray(up, float)
        if abs(T[0] @ u) > 0.97:
            u = A(1, 0, 0)
        N[0] = uni(u - (u @ T[0]) * T[0])
        for i in range(1, n):
            v = N[i - 1] - (N[i - 1] @ T[i]) * T[i]; N[i] = v / max(np.linalg.norm(v), 1e-9)
    return T, N, np.cross(T, N)


class Tubo:
    """braço, dedo, cacho, traço de tinta: um tubo macio com as pontas redondas"""
    def __init__(s, pts, r, n=22, m=22, cap=6, up=None, achata=1.0, capr=1.0):
        s.C = fio(pts, n); r = np.atleast_1d(np.asarray(r, float)); s.R = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(r)), r) if len(r) > 1 else np.full(n, r[0])
        if len(r) > 2:
            s.R = np.convolve(np.pad(s.R, 2, "edge"), np.ones(5) / 5, "valid")
        s.T, s.N, s.B = eixos(s.C, up); s.ach = achata; th = np.linspace(0, 2 * np.pi, m, endpoint=False); s.c, s.s = np.cos(th), np.sin(th); C, R, N, B = s.C, s.R, s.N, s.B
        if cap:
            f = np.linspace(math.pi / 2, 0, cap, endpoint=False); sf, cf = np.sin(f)[:, None], np.cos(f)
            k0, k1 = capr if isinstance(capr, tuple) else (capr, capr); C = np.vstack([C[0] - s.T[0] * R[0] * sf * k0, C, (C[-1] + s.T[-1] * R[-1] * sf * k1)[::-1]]); R = np.concatenate([R[0] * cf, R, (R[-1] * cf)[::-1]]); N = np.vstack([np.repeat(N[:1], cap, 0), N, np.repeat(N[-1:], cap, 0)]); B = np.vstack([np.repeat(B[:1], cap, 0), B, np.repeat(B[-1:], cap, 0)])
        s.P = C[:, None] + (N[:, None] * s.c[None, :, None] * achata + B[:, None] * s.s[None, :, None]) * R[:, None, None]

    def pele(s, t, ang, h=0.0):
        """ponto na superfície: t ao longo (0 a 1), ang em graus em volta"""
        t = np.atleast_1d(np.asarray(t, float)); a = np.radians(np.broadcast_to(np.asarray(ang, float), t.shape)); q = t * (len(s.C) - 1); I = lambda X: np.stack([np.interp(q, np.arange(len(X)), X[:, j]) for j in range(3)], 1)
        n = uni(I(s.N) * np.cos(a)[:, None] + I(s.B) * np.sin(a)[:, None]); return I(s.C) + n * (np.interp(q, np.arange(len(s.R)), s.R)[:, None] + h), n


def bola(c, r, n=26, m=36, M=None):
    r = np.broadcast_to(np.asarray(r, float), (3,)); f = np.linspace(0, np.pi, n)[:, None]; t = np.linspace(0, 2 * np.pi, m, endpoint=False)[None]; P = np.stack([np.sin(f) * np.cos(t) * r[0], np.sin(f) * np.sin(t) * r[1], -np.cos(f) * r[2] * np.ones_like(t)], -1); return (P if M is None else P @ np.asarray(M).T) + np.asarray(c, float)


class Corpo:
    """tronco, roupão, sapato: seções empilhadas (z, largura, fundura, centro x, centro y)"""
    def __init__(s, sec, n=44, m=64, quina=2.35, fecha=5, M=None, o=(0, 0, 0), tampa=0.10):
        S = fio(np.asarray(sec, float), n); s.S = S[np.argsort(S[:, 0])]; s.q = quina; s.M = np.eye(3) if M is None else np.asarray(M); s.o = np.asarray(o, float); t = np.linspace(0, 2 * np.pi, m, endpoint=False); e = 2 / quina
        cx, cy = np.sign(np.cos(t)) * np.abs(np.cos(t)) ** e, np.sign(np.sin(t)) * np.abs(np.sin(t)) ** e; Z, W, F, X, Y = s.S.T; f = np.linspace(math.pi / 2, 0, fecha, endpoint=False); g = min(tampa, 0.5 * W.min())
        ab = lambda i, sg: [(Z[i] + sg * g * math.sin(a), (W[i] - g * 0.6 + g * 0.6 * math.cos(a)) if a < 1.5 else 0.0, (F[i] - g * 0.6 + g * 0.6 * math.cos(a)) if a < 1.5 else 0.0, X[i], Y[i]) for a in f]
        T = np.vstack([ab(0, -1), s.S, ab(-1, 1)[::-1]]); P = np.stack([T[:, 3:4] + T[:, 1:2] * cx, T[:, 4:5] + T[:, 2:3] * cy, T[:, 0:1] * np.ones_like(cx)], -1); s.P = P @ s.M.T + s.o

    def frente(s, x, z, h=0.0, lado=-1):
        """ponto na frente do corpo (x para o lado, z altura)"""
        x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float)); W, F, X, Y = (np.interp(z, s.S[:, 0], s.S[:, i]) for i in (1, 2, 3, 4)); k = np.clip(np.abs((x - X) / W), 0, 0.985); y = (1 - k ** s.q) ** (1 / s.q); n = np.stack([np.sign(x - X) * k ** (s.q - 1) / W, lado * np.maximum(y, 0.05) ** (s.q - 1) / F, np.zeros_like(k)], -1); n = uni(n)
        return (np.stack([X + np.sign(x - X) * k * W, Y + lado * y * F, z], -1) + n * np.asarray(h, float)[..., None]) @ s.M.T + s.o, n @ s.M.T


def vira(P):
    """1 se a grade já olha para fora; -1 se está do avesso (mão espelhada)"""
    a = np.roll(P, -1, 1) - np.roll(P, 1, 1); b = np.gradient(P, axis=0); return np.sign(((P - P.mean((0, 1))) * np.cross(a, b)).sum())


def normais(P):
    a = np.roll(P, -1, 1) - np.roll(P, 1, 1); b = np.gradient(P, axis=0); N = np.cross(a, b); L = np.linalg.norm(N, axis=2, keepdims=True); N = N / np.maximum(L, 1e-9)
    for i, j in ((0, 1), (-1, -2)):
        if L[i].max() < 1e-7:
            N[i] = uni(N[j].mean(0))
    c = P.mean((0, 1)); s = np.sign(((P - c) * N).sum(2).mean()); return N * (s if s else 1)


# ---------------------------------------------------------------- materiais
def _nt(nome):
    m = bpy.data.materials.get(nome)
    if m:
        return m, None
    m = bpy.data.materials.new(nome); m.use_nodes = True; m.node_tree.nodes.clear(); m.cycles.emission_sampling = "NONE"; return m, m.node_tree


def material(nome="boneco", L=(-0.62, -0.42, 0.66), luz="#FFFFFF", forca=1.0):
    """sombra pintada: claro do lado da luz, lilás do outro, brilho e beirada; alfa da cor = 0 deixa chapado (tinta)"""
    m, nt = _nt(nome)
    if nt:
        N, K = nt.nodes.new, nt.links.new

        def conta(op, a, b=None, c=None):
            n = N("ShaderNodeMath"); n.operation = op
            for i, v in enumerate((a, b, c)):
                if v is None:
                    continue
                K(v, n.inputs[i]) if hasattr(v, "is_output") else setattr(n.inputs[i], "default_value", v)
            return n.outputs[0]

        def faixa(v, a, b, c=0.0, d=1.0):
            n = N("ShaderNodeMapRange"); n.interpolation_type = "SMOOTHSTEP"; K(v, n.inputs[0]); n.inputs[1].default_value, n.inputs[2].default_value, n.inputs[3].default_value, n.inputs[4].default_value = a, b, c, d; return n.outputs[0]

        def ponto(a, b):
            n = N("ShaderNodeVectorMath"); n.operation = "DOT_PRODUCT"; K(a, n.inputs[0]); K(b, n.inputs[1]); return n.outputs["Value"]

        def mist(f, a, b, modo="MIX"):
            n = N("ShaderNodeMix"); n.data_type = "RGBA"; n.blend_type = modo; n.clamp_factor = True; K(f, n.inputs[0]) if hasattr(f, "is_output") else setattr(n.inputs[0], "default_value", f)
            for v, i in ((a, 6), (b, 7)):
                K(v, n.inputs[i]) if hasattr(v, "is_output") else setattr(n.inputs[i], "default_value", (*v, 1))
            return n.outputs[2]
        g = N("ShaderNodeNewGeometry"); cor = N("ShaderNodeAttribute"); cor.attribute_name = "Cor"; amb = N("ShaderNodeAttribute"); amb.attribute_name = "Amb"; l = N("ShaderNodeCombineXYZ"); l.name = "LUZ"; brilho = N("ShaderNodeRGB"); brilho.name = "COR_LUZ"
        nl, nv = ponto(g.outputs["Normal"], l.outputs[0]), ponto(g.outputs["Normal"], g.outputs["Incoming"]); base = cor.outputs["Color"]
        escuro = mist(1.0, base, lin("#B79BDC"), "MULTIPLY"); medio = mist(1.0, base, lin("#D9C6F0"), "MULTIPLY")
        c = mist(faixa(nl, -0.75, 0.15), escuro, medio); c = mist(faixa(nl, -0.15, 0.62), c, base)
        c = mist(conta("MULTIPLY", conta("MULTIPLY", faixa(nv, 0.62, 0.30), faixa(nl, 0.25, -0.35)), 0.55), c, escuro)                     # meia-lua lilás do lado escuro
        c = mist(conta("MULTIPLY", conta("MULTIPLY", faixa(nv, 0.30, 0.14), faixa(nl, 0.15, -0.3)), 0.75), c, medio)                      # luz que volta na beirada
        claro = N("ShaderNodeVectorMath"); claro.operation = "MULTIPLY_ADD"; K(base, claro.inputs[0]); claro.inputs[1].default_value = (1.12, 1.10, 1.02); claro.inputs[2].default_value = (0.07, 0.066, 0.055); c = mist(conta("MULTIPLY", faixa(nl, 0.62, 1.0), 0.75), c, claro.outputs[0])
        c = mist(conta("MULTIPLY", amb.outputs["Fac"], 1.0), mist(1.0, c, lin("#8F6FC4"), "MULTIPLY"), c)
        c = mist(1.0, c, brilho.outputs[0], "MULTIPLY"); c = mist(cor.outputs["Alpha"], cor.outputs["Color"], c)
        e = N("ShaderNodeEmission"); K(c, e.inputs[0]); out = N("ShaderNodeOutputMaterial"); K(e.outputs[0], out.inputs[0])
    nt = m.node_tree; v = uni(A(*L)); [setattr(nt.nodes["LUZ"].inputs[i], "default_value", float(v[i])) for i in range(3)]; nt.nodes["COR_LUZ"].outputs[0].default_value = (*(lin(luz) * forca), 1); return m


def contorno(cor=TINTA):
    m, nt = _nt("contorno" + cor)
    if nt:
        N, K = nt.nodes.new, nt.links.new; g = N("ShaderNodeNewGeometry"); e = N("ShaderNodeEmission"); e.inputs[0].default_value = (*lin(cor), 1); t = N("ShaderNodeBsdfTransparent"); x = N("ShaderNodeMixShader"); K(g.outputs["Backfacing"], x.inputs[0]); K(t.outputs[0], x.inputs[1]); K(e.outputs[0], x.inputs[2]); o = N("ShaderNodeOutputMaterial"); K(x.outputs[0], o.inputs[0])
    return m


def sombra_mat():
    m, nt = _nt("sombra_chao")
    if nt:
        N, K = nt.nodes.new, nt.links.new; c = N("ShaderNodeAttribute"); c.attribute_name = "Cor"; e = N("ShaderNodeEmission"); K(c.outputs["Color"], e.inputs[0]); t = N("ShaderNodeBsdfTransparent"); x = N("ShaderNodeMixShader"); K(c.outputs["Alpha"], x.inputs[0]); K(t.outputs[0], x.inputs[1]); K(e.outputs[0], x.inputs[2]); o = N("ShaderNodeOutputMaterial"); K(x.outputs[0], o.inputs[0])
    return m


# ---------------------------------------------------------------- montagem
class Boneco:
    """junta as peças em 2 malhas (cor e contorno); a cada quadro só os pontos mudam"""
    def __init__(s, nome, mat=None):
        s.nome, s.mat, s.o, s.h, s.top, s.fino, s.lagrimas = nome, mat or material(), None, None, None, 1.0, None; s.zera()        # lagrimas: outro Boneco só para elas

    def zera(s):
        s.p, s.k = [], []

    def parte(s, nome):
        """avisa qual parte do corpo vem agora (o palco usa isso para deixar partes transparentes)"""

    def poe(s, P, cor, linha=LINHA, amb=1.0, chapado=False, pele=False):
        """P = grade (n, m, 3); cor '#hex', (3,) ou (n, m, 3); linha = espessura do contorno (0 sem)"""
        if linha:
            P = P if vira(P) > 0 else P[:, ::-1]
        c = lin(cor) if isinstance(cor, str) else np.asarray(cor, float); C = np.empty(P.shape[:2] + (4,), np.float32); C[..., :3] = c; C[..., 3] = 0.0 if chapado else 0.62 if pele else 1.0; s.p.append((P, C, np.broadcast_to(np.asarray(amb, np.float32), P.shape[:2]), linha)); return P

    def tinta(s, pts, larg, up, cor=TINTA, achata=0.45, n=16, m=8, cap=4):
        """traço de caneta grudado numa superfície"""
        up = np.asarray(up, float); q = Tubo(pts, np.atleast_1d(larg) / 2, n, m, cap, None, achata) if up.ndim == 1 and False else Tubo(pts, np.atleast_1d(np.asarray(larg, float)) / 2, n, m, cap, fio(up, n) if up.ndim == 2 else np.repeat(up[None], n, 0), achata); s.poe(q.P, cor, 0, chapado=True); return q

    def fecha(s, M=np.eye(3), o=(0, 0, 0), k=1.0):
        """leva para o mundo (gira M, escala k, desloca o) e entrega ao Blender"""
        V, C, Q, H = [], [], [], []; F, FH = [], []; a = b = 0; q = (sum(P.shape[0] * P.shape[1] for P, *_ in s.p), sum(P.shape[0] * P.shape[1] for P, _, _, w in s.p if w))
        if s.top not in (None, q):                               # mudaram as peças: refaz a malha
            [bpy.data.objects.remove(o) for o in (s.o, s.h) if o]; s.top = s.o = s.h = None
        for P, c, am, w in s.p:
            n, m, _ = P.shape; V.append(P.reshape(-1, 3)); C.append(c.reshape(-1, 4)); Q.append(np.asarray(am).ravel())
            if s.top is None:
                F.append(_faces(n, m) + a)
            a += n * m
            if w:
                H.append((P + normais(P) * w * s.fino).reshape(-1, 3))
                if s.top is None:
                    FH.append(_faces(n, m) + b)
                b += n * m
        W = lambda X: (np.vstack(X) @ np.asarray(M).T * k + np.asarray(o, float)).astype(np.float32); V = W(V); H = W(H) if H else np.zeros((0, 3), np.float32); C = np.vstack(C).astype(np.float32); Q = np.concatenate(Q).astype(np.float32)
        if s.top is None:
            s.top = (len(V), len(H)); s.o = _malha(s.nome, V, np.vstack(F), s.mat); s.o.data.attributes.new("Cor", "FLOAT_COLOR", "POINT"); s.o.data.attributes.new("Amb", "FLOAT", "POINT"); s.h = _malha(s.nome + "_linha", H, np.vstack(FH), contorno()) if len(H) else None
        else:
            s.o.data.vertices.foreach_set("co", V.ravel()); s.o.data.update()
            if s.h:
                s.h.data.vertices.foreach_set("co", H.ravel()); s.h.data.update()
        s.o.data.attributes["Cor"].data.foreach_set("color", C.ravel()); s.o.data.attributes["Amb"].data.foreach_set("value", Q); s.zera(); return s

    def some(s, v=True):
        for o in (s.o, s.h):
            if o:
                o.hide_render = v

    def ve(s, camera=True, reflexo=True):
        for o in (s.o, s.h):
            if o:
                o.visible_camera, o.visible_glossy = camera, reflexo


def _faces(n, m):
    i = np.arange(n - 1)[:, None] * m; j = np.arange(m)[None]; k = (j + 1) % m; return np.stack([i + j, i + k, i + m + k, i + m + j], -1).reshape(-1, 4)


def _malha(nome, V, F, mat):
    me = bpy.data.meshes.new(nome); me.vertices.add(len(V)); me.vertices.foreach_set("co", V.ravel()); me.loops.add(F.size); me.loops.foreach_set("vertex_index", F.ravel().astype(np.int32)); me.polygons.add(len(F)); me.polygons.foreach_set("loop_start", np.arange(0, F.size, 4, dtype=np.int32)); me.update(calc_edges=True); me.polygons.foreach_set("use_smooth", np.ones(len(F), bool))
    P = V[F[len(F) // 2]]                       # normais para fora
    o = bpy.data.objects.new(nome, me); bpy.context.scene.collection.objects.link(o); me.materials.append(mat); o.visible_diffuse = o.visible_shadow = False; return o


# ---------------------------------------------------------------- rosto
NEUTRO = dict(yaw=0.0, pitch=0.0, rol=0.0, olho=1.0, palp=0.0, palp_ang=0.0, gx=0.0, gy=0.0, feliz=0.0, sy_e=0.0, sy_d=0.0, sa_e=0.0, sa_d=0.0,
              boca_w=0.13, boca_c=0.0, torta=0.0, boca_x=0.0, abre=0.0, redonda=0.0, treme=0.0, rubor=0.0, agua=0.0, gota=-1.0, gota2=-1.0, t=0.0,
              bochecha=0.0, cor=0.0, roxo=0.0)            # bochecha cheia de ar (0 a 1); cor = até onde o rosto ficou vermelho (0 a 1), roxo = 0 vermelho, 1 roxo


class Cabeca:
    """bola da cabeça e tudo o que gruda nela; u para a direita, v para cima (em raios)"""
    def __init__(s, c, e, r=(1.0, 0.97, 1.02)):
        s.c, s.e, s.r = np.asarray(c, float), e, A(*r); s.M = giro(e["yaw"], e["pitch"], e["rol"])

    def incha(s, p):
        """bochechas cheias de ar: empurra para fora os pontos p (dentro da cabeça) perto das bochechas"""
        k = s.e.get("bochecha", 0.0)
        if not k:
            return p
        d = uni(p); f = np.ones(d.shape[:-1])
        for l in (-1, 1):                                        # cada bochecha é uma bola que sai da cabeça, com a emenda macia
            q = d @ uni(A(l * 0.80, -0.54, -0.33)); g = 0.50 ** 2 - 0.86 ** 2 * (1 - q * q); b = np.where((g > 0) & (q > 0), 0.86 * q + np.sqrt(np.maximum(g, 0)), 0.0); f = np.logaddexp(16 * f, 16 * b) / 16
        return p * (1 + k * (f - np.logaddexp(16.0, 0.0) / 16))[..., None]

    def em(s, u, v, h=0.0):
        u, v = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float)); a, b = u / s.r[0], v / s.r[2]; q = np.hypot(a, b); f = np.where(q > 0.97, 0.97 / np.maximum(q, 1e-9), 1); a, b = a * f, b * f; y = -np.sqrt(1 - a * a - b * b)
        p = s.incha(np.stack([a * s.r[0], y * s.r[1], b * s.r[2]], -1)); n = uni(np.stack([a / s.r[0], y / s.r[1], b / s.r[2]], -1)); return (p + n * np.asarray(h, float)[..., None]) @ s.M.T + s.c, n @ s.M.T

    def traco(s, B, uv, larg, cor=TINTA, h=0.004, n=18, m=10, achata=0.5):
        uv = fio(np.asarray(uv, float), n); p, nn = s.em(uv[:, 0], uv[:, 1], h); q = Tubo(p, np.atleast_1d(np.asarray(larg, float)) / 2, n, m, 5, nn, achata); B.poe(q.P, cor, 0, chapado=True); return q

    def mancha(s, B, uv, cor, h=0.006, aneis=5, alto=0.0, chapado=True):
        """forma cheia grudada na cabeça; cor pode ser função(uv)"""
        uv = np.asarray(uv, float); c = uv.mean(0); k = np.linspace(0, 1, aneis + 1)[:, None, None]; g = c + (uv[None] - c) * k; p, _ = s.em(g[..., 0], g[..., 1], h + alto * (1 - k[..., 0] ** 2)); B.poe(p, cor(g) if callable(cor) else cor, 0, chapado=chapado)


def oval(cx, cz, rx, rz, m=40, corta=None, ang=0.0):
    """oval; corta = altura da pálpebra (0 a 1 de cima para baixo), inclinada por ang"""
    t = np.linspace(0, 2 * np.pi, m, endpoint=False); x, z = np.cos(t) * rx, np.sin(t) * rz
    if corta is not None:
        z = np.minimum(z, rz - 2 * rz * corta + x * math.tan(math.radians(ang)))
    return np.stack([cx + x, cz + z], 1)


def rosto(B, K, sep=0.37, ez=-0.16, rx=0.185, rz=0.225, iris="#6A4BE0", sob=(0.17, 0.52, 0.10), boca_z=-0.60, cilios=False, labio=None):
    """olhos, pálpebras, sobrancelhas, boca, bochecha e lágrimas; sempre a mesma quantidade de peças"""
    e = K.e; esc, cl = lin("#1B0A48"), lin(iris); T = e["t"]
    for lado in (-1, 1):
        cx, cz = lado * sep, ez; ox, oz = cx + e["gx"] * 0.075, cz + e["gy"] * 0.06; k = e["olho"]; ax, az = rx * (0.92 + 0.08 * k), rz * k; f = e["feliz"]; p = float(np.clip(e["palp"], 0, 1)); some = p > 0.93 or f > 0.5; ang = e["palp_ang"] * lado
        grad = lambda g: esc + (cl - esc) * (passo(-(g[..., 1] - oz) / az, 0.15, 1.05) * 0.62)[..., None]
        z0 = 1e-4 if some else 1.0; K.mancha(B, oval(ox, oz, ax * z0, az * z0, corta=p, ang=ang), grad, 0.006, 6)
        lid = oz + az - 2 * az * p                              # pálpebra: barra grossa quando está pesada; cílio de canto quando aberta
        if some:
            s_ = 1 if f > 0.5 else -1; an = np.linspace(-1, 1, 7) * 1.25; h_ = az * (0.62 if f > 0.5 else 0.42); L = np.stack([ox + ax * 1.08 * np.sin(an) / math.sin(1.25), oz + s_ * (h_ * np.cos(an) - h_ * 0.62)], 1); w = 0.080
        elif p > 0.10:
            h = ax * (1.0 * math.sqrt(max(0.1, 1 - (1 - 2 * p) ** 2)) + 0.30); d = h * math.tan(math.radians(ang)); L = [(ox - h, lid - d), (ox, lid), (ox + h, lid + d)]; w = 0.085
        else:
            a0, a1 = (math.radians(q) for q in ((150, 22) if lado > 0 else (158, 30))); L = [(ox + ax * 1.03 * math.cos(a), oz - 2 * az * p + az * 1.03 * math.sin(a)) for a in np.linspace(a0, a1, 5)]; w = 0.050 + 0.10 * p
        K.traco(B, L, w, h=0.012)
        for j, (dx, dz, r) in enumerate(((-0.34, 0.40, 0.056), (0.36, -0.12, 0.030), (0.02, -0.52, 0.020))):        # brilhos
            hx, hz = ox + ax * dx, oz + az * dz + 0.006 * math.sin(T * 6 + j) * e["agua"]; vis = not some and hz + r < lid - 0.02; r_ = r * (1 + 0.55 * e["agua"]) if vis else 1e-4; K.mancha(B, oval(hx, hz, r_, r_ * 1.15, 14), "#FFFFFF", 0.014, 2)
        for j in (0, 1):                                        # cílios
            if cilios:
                a = math.radians((38, 8)[j]); y0 = min(oz + az * math.sin(a), lid) if not some else oz; x0 = ox + lado * ax * (math.cos(a) if not some else 0.9); q = 0.10 if not some or f > 0.5 else -0.05; K.traco(B, [(x0, y0), (x0 + lado * 0.055, y0 + q * 0.45), (x0 + lado * 0.095, y0 + q * (1.0 - 0.45 * j))], [0.045, 0.036, 0.018], h=0.012, n=8, m=8)
        sy, sa = (e["sy_e"], e["sa_e"]) if lado < 0 else (e["sy_d"], e["sa_d"]); bz = cz + rz * (1.0 + 0.6 * (max(k, 1) - 1)) + sob[0] + sy * 0.15; an = math.radians(-sa * lado); c, d = math.cos(an), math.sin(an); h = sob[1] / 2; P = [(lado * 0.02 + cx + u * h * c - w_ * d, bz + u * h * d + w_ * c) for u, w_ in ((-1, -0.028), (-0.5, 0.012), (0, 0.026), (0.5, 0.012), (1, -0.028))]; K.traco(B, P, [sob[2] * 0.86, sob[2], sob[2], sob[2], sob[2] * 0.86], h=0.010, n=20, m=12, achata=0.6)
        K.mancha(B, oval(cx + lado * 0.16, cz - rz * 1.62, 0.15, 0.085, 24), "#FF8FA3", 0.003, 3) if e["rubor"] > 5 else None
    w, ab, c_, red = e["boca_w"], e["abre"], e["boca_c"], float(np.clip(e["redonda"], 0, 1)); m = 32; t = np.linspace(0, 2 * np.pi, m, endpoint=False); x = np.cos(t); aberta = ab > 0.03; w_ = w * (1 - 0.35 * red); alt = max(ab, 1e-4)
    cima, baixo = boca_z + (0.10 + 0.0 * c_) * ab, boca_z - 1.0 * ab; curva_ = lambda x: -c_ * 0.16 * (1 - x * x); sn = np.sin(t); z = np.where(sn > 0, boca_z + sn * alt * (0.28 + 0.62 * red), boca_z + sn * alt * (1.15 - 0.25 * red)) - c_ * 0.10 * (1 - x * x) + c_ * 0.05; q = 1.0 if aberta else 1e-4
    B0 = np.stack([w_ * x * q, boca_z + (z - boca_z) * q], 1); K.mancha(B, B0, "#4A1036", 0.006, 4)
    li = B0.copy(); cen = A(0, z.min() + alt * 0.30); li = cen + (np.stack([0.60 * w_ * x, 0.42 * alt * sn], 1) if aberta else np.stack([x, sn], 1) * 1e-4); li[:, 1] = np.maximum(li[:, 1], z.min() + 0.012); K.mancha(B, li, "#F07C8C", 0.010, 3)
    de = (np.stack([0.66 * w_ * x, z.max() - 0.018 - alt * 0.13 + sn * alt * 0.13 + curva_(x) * 0.25], 1) if aberta and red < 0.6 and ab > 0.07 and not e.get("banguela") else np.stack([x, sn], 1) * 1e-4 + A(0, boca_z)); K.mancha(B, de, "#FFFFFF", 0.010, 3)
    if aberta:
        L = np.vstack([B0, B0[:1]]); K.traco(B, L[::4] if len(L[::4]) > 3 else L, 0.058, TINTA, 0.012, 40, 10)
    else:
        tr = e["treme"]; ab_ = 1.32 if c_ > 0 else 1.05; an = np.linspace(-1, 1, 9) * ab_; P = np.stack([w * np.sin(an) / math.sin(ab_), boca_z + c_ * 0.05 - c_ * (0.125 if c_ > 0 else 0.095) * (np.cos(an) - math.cos(ab_)) / (1 - math.cos(ab_)) + tr * 0.005 * np.sin(np.linspace(-1, 1, 9) * 7.5 + T * 15)], 1); P[:, 1] += e["torta"] * P[:, 0]; P[:, 0] += e["boca_x"]; K.traco(B, P, 0.070, TINTA, 0.012, 40, 10)
    La = B.lagrimas or B
    for u, lado in ((e["gota"], 1), (e["gota2"], -1)):           # lágrimas em 3D escorrendo
        ch = float(np.clip(u / 0.2, 0, 1)); q = float(passo(u, 0.2, 1.0)); x = lado * (sep + rx * 0.42 + 0.05 * math.sin(q * 2.2)); z0 = ez - rz * 0.80; g = 0.055 * (0.4 + 0.7 * ch) if u > 0 else 1e-4; p, n = K.em(x, z0 - 0.62 * q, 0.03 if u > 0 else -0.3); up, _ = K.em(x, z0 - 0.62 * q + 0.1, 0.03 if u > 0 else -0.3); d = uni(up - p); gr = Tubo([p - d * g * 0.6, p, p + d * g * 0.9, p + d * g * 1.9], [g * 0.85, g, g * 0.6, g * 0.12], 14, 16, 5, n, 0.8); La.poe(gr.P, "#8FD3FA", 0.012 if u > 0 else 1e-5, 1.0)
        b, _ = K.em(x - g * 0.3, z0 - 0.62 * q + g * 0.1, 0.03 + g * 0.8 if u > 0 else -0.3); La.poe(bola(b, g * 0.26, 8, 10), "#FFFFFF", 0, chapado=True); q0 = max(q, 1e-3); zz = np.linspace(z0, z0 - 0.62 * q0, 6); K.traco(La, np.stack([lado * (sep + rx * 0.42 + 0.05 * np.sin(np.linspace(0, q0, 6) * 2.2)), zz], 1), 0.050 if u > 0.22 else 1e-4, "#BFE6FB", 0.002, 12, 8, 0.3)


# ---------------------------------------------------------------- mãos
def dedo(base, d, up, comp, r, dobra=(10, 15, 10), n=16, m=14):
    """três ossinhos dobrando para o lado de up"""
    d, up = uni(d), uni(up); p, q = [np.asarray(base, float)], 0.0
    for L, g in zip((0.40, 0.34, 0.26), dobra):
        q += math.radians(g); p.append(p[-1] + (d * math.cos(q) + up * math.sin(q)) * comp * L)
    return Tubo(p, [r * 1.04, r * 1.02, r, r * 0.9], n, m, 6, up)


def dobrado(base, d, up, r, ang=205, R=0.098):
    """dedo fechado na palma"""
    d, up = uni(d), uni(up); a = np.radians(np.linspace(0, ang, 9)); b = np.asarray(base, float); return Tubo([b + (d * math.sin(t) + up * (1 - math.cos(t))) * R for t in a], [r, r * 1.04, r, r * 0.9], 18, 16, 6, np.cross(d, up))


def mao(B, pulso, d, up, k=1.0, lado=1, pose="solta", cor="#FFFFFF", linha=LINHA):
    """mão de 4 dedos; d = para onde aponta, up = lado da palma (para onde os dedos fecham), lado = +1 polegar à direita de d x up"""
    d, up = uni(d), uni(np.asarray(up, float) - (np.asarray(up, float) @ uni(d)) * uni(d)); s = np.cross(d, up) * lado; w = np.asarray(pulso, float); M = np.stack([s, up, d], 1); c = w + d * 0.17 * k
    B.poe(bola(c, A(0.185, 0.125, 0.20) * k, 18, 24, M), cor, linha); B.poe(Tubo([w - d * 0.16 * k, w + d * 0.12 * k], [0.125 * k, 0.13 * k], 6, 20, 4).P, cor, linha); D = dict(solta=((12, 22, 18), (18, 26, 18), (24, 28, 20), (-8, 18)), punho=((82, 88, 62), (84, 90, 62), (86, 92, 62), (55, 60)), aberta=((2, 5, 4), (0, 4, 4), (3, 6, 5), (-4, 6)), segura=((48, 62, 45), (50, 64, 45), (52, 66, 45), (30, 40)), aponta=((0, 4, 2), (84, 90, 62), (86, 92, 62), (52, 62)), paz=((0, 5, 4), (0, 5, 4), (88, 94, 62), (58, 74)))[pose]
    for i, (x, L, ab) in enumerate(((0.115, 0.36, 6), (0.0, 0.40, 0), (-0.112, 0.34, -7))):
        a = math.radians((17, -11, -7)[i] if pose == "paz" else ab * (2.0 if pose == "aberta" else 1.0)); b0 = c + (s * x + d * 0.10 + up * 0.01) * k
        if D[i][0] > 70:
            B.poe(dobrado(b0 - d * 0.02 * k, d, up, 0.080 * k, 200 + 6 * i, 0.10 * k).P, cor, linha); B.poe(bola(b0 + (up * 0.098 + d * 0.012) * k, 0.082 * k, 12, 16), cor, 0); continue          # a bolinha fecha o miolo da dobra
        B.poe(dedo(c + (s * x + d * 0.10 + up * 0.01) * k, d * math.cos(a) + s * math.sin(a), up, L * k, 0.074 * k, D[i]).P, cor, linha)
    a = D[3]; B.poe(dedo(c + (s * 0.13 - d * 0.05 + up * 0.03) * k, d * 0.62 + s * 0.78, up * 0.8 + d * 0.5 - s * 0.55 if pose in ("punho", "segura", "aponta", "paz") else up, 0.33 * k, 0.078 * k, (a[0], a[1], a[1] * 0.6)).P, cor, linha); return c


def mao_v(B, pulso, d, up, k=1.0, lado=1, cor="#FFFFFF", linha=LINHA):
    """mão em V vista pela palma: dois dedos para cima, um dobrado e o polegar por cima dele; lado = +1 polegar à direita de d x up"""
    d = uni(d); up = np.asarray(up, float); up = uni(up - (up @ d) * d); s = np.cross(d, up) * lado; w = np.asarray(pulso, float); P = lambda x, f, z: w + (s * x + up * f + d * z) * k          # x = lado do polegar, f = para fora da palma, z = para a ponta
    B.poe(bola(P(0, 0, 0.18), A(0.205, 0.140, 0.215) * k, 20, 28, np.stack([s, up, d], 1)), cor, linha); B.poe(Tubo([w - d * 0.16 * k, w + d * 0.12 * k], [0.125 * k, 0.13 * k], 6, 20, 4).P, cor, linha)
    for x0, x1, L in ((0.085, 0.250, 0.50), (-0.075, -0.170, 0.52)):
        B.poe(Tubo([P(x0, 0, 0.20), P((x0 + x1) / 2, 0, 0.20 + L * 0.52), P(x1, 0.012, 0.20 + L)], [0.084 * k, 0.082 * k, 0.076 * k], 20, 20, 8).P, cor, linha)
    B.poe(Tubo([P(-0.125, 0.04, 0.24), P(-0.128, 0.15, 0.275), P(-0.122, 0.215, 0.20), P(-0.112, 0.205, 0.10)], [0.080 * k, 0.082 * k, 0.080 * k, 0.074 * k], 22, 20, 8).P, cor, linha)
    B.poe(Tubo([P(0.140, 0.03, 0.115), P(0.128, 0.17, 0.140), P(0.030, 0.290, 0.165), P(-0.085, 0.325, 0.170)], [0.090 * k, 0.088 * k, 0.084 * k, 0.078 * k], 24, 20, 8).P, cor, linha); return P(0, 0, 0.18)


def punho(B, T, cor, larg=0.13, k=1.10, linhas=6):
    """barra sanfonada na ponta da manga"""
    p, d = T.C[-1], T.T[-1]; r = T.R[-1]; q = Tubo([p - d * larg * 0.75, p - d * larg * 0.2, p + d * larg * 0.35], [r * k * 0.98, r * k * 1.04, r * k * 0.98], 8, 26, 5, T.N[-1], 1.0, 0.45); B.poe(q.P, cor); b_ = Tubo([p + d * larg * 0.40, p + d * larg * 0.52], r * k * 0.70, 4, 22, 4, T.N[-1], 1.0, 0.1); B.poe(b_.P, mix(cor, "#3A1650", 0.55), 0)
    for a in np.linspace(0, 360, linhas * 2, endpoint=False):
        x, n = q.pele([0.12, 0.5, 0.88], a, 0.004); B.tinta(x, 0.020, n, n=5, m=6, cap=2)
    return q


def braco(B, S, E, W, r, cor, up=None, dobras=(0.42, 0.52, 0.80), lado=1, macio=0.0, n=30, m=26):
    """manga macia do ombro ao pulso, com dobrinhas no cotovelo; macio = de que distância do cotovelo a curva começa (sem dobra por cima dela mesma)"""
    S, E, W = (np.asarray(v, float) for v in (S, E, W)); C = [S, S + (E - S) * 0.6, E + ((S + W) / 2 - E) * 0.10, E + (W - E) * 0.45, W]
    if macio:
        a, b = np.linalg.norm(S - E), np.linalg.norm(W - E); p, q = E + (S - E) * min(1, macio / a), E + (W - E) * min(1, macio / b); C = [S] * (macio < a * 0.95) + [p * (1 - t) ** 2 + E * 2 * t * (1 - t) + q * t ** 2 for t in np.linspace(0, 1, 9)] + [W] * (macio < b * 0.95)
    T = Tubo(C, r, n, m, 7, up, 1.0, (1.0, 0.12)); B.poe(T.P, cor); dentro = uni((S + W) / 2 - E + A(1e-3, 0, 0))
    for i, t in enumerate(dobras):
        j = int(t * (n - 1)); a = math.degrees(math.atan2(dentro @ T.B[j], dentro @ T.N[j])); g = np.linspace(-1, 1, 5) * (34 if i < 2 else 26) + a + (0, 14, -30)[i]; x, nn = T.pele(t + 0.035 * np.abs(np.linspace(-1, 1, 5)) * (1 if i else -1), g, 0.003); B.tinta(x, [0.012, 0.026, 0.030, 0.026, 0.012], nn, n=10, m=6, cap=2)
    return T


def sapato(B, p, k=1.0, giro_=0.0, cor="#EB5E4D", sola="#FFFFFF", pe=0.0, chinelo=False):
    """tênis: sola branca, corpo e cadarço; pe = inclinação do pé em graus"""
    M = giro(giro_, pe, 0); o = np.asarray(p, float); Q = lambda P: P @ M.T * k + o
    S = bola((0, -0.14, 0.0), (0.275, 0.47, 0.13), 16, 32); S[..., 2] = np.maximum(S[..., 2], -0.045) + 0.045; B.poe(Q(S), sola); U = bola((0, -0.12, 0.10), (0.250, 0.43, 0.215), 20, 32); f = passo(-U[..., 1], -0.05, 0.5); U[..., 2] = np.maximum(U[..., 2], 0.07) - 0.085 * f * passo(U[..., 2], 0.1, 0.3); B.poe(Q(U), cor)
    for j in range(2):
        y = -0.20 - j * 0.10; x = np.linspace(-0.11, 0.11, 5); z = 0.10 + 0.215 * np.sqrt(np.maximum(0, 1 - (x / 0.25) ** 2 - ((y + 0.12) / 0.43) ** 2)) - 0.085 * passo(-y, -0.05, 0.5) + 0.004; B.tinta(Q(np.stack([x, np.full(5, y), z], 1)), 0.042 * k, M @ A(0, -0.3, 1), "#FFFFFF" if not chinelo else cor, n=8, m=6)


# ---------------------------------------------------------------- o personagem sem nome
CASACO, CASACO2, CALCA, TENIS = "#FFC21F", "#F29A12", "#35308A", "#F0503F"
CARA = dict(NEUTRO, palp=0.42, palp_ang=4, sa_e=-4, sa_d=-2, sy_d=0.12, boca_w=0.115, boca_c=0.25)
MACIO = None                                   # curva do cotovelo (None = dobra marcada, como na prévia)
TOPO = 5.75                                    # altura total, em raios


def interroga(espelha=False):
    """traçado do ? em volta de (0, 0), altura 1"""
    a = np.radians(np.linspace(195, -62, 11)); x, z = 0.24 * np.cos(a), 0.22 + 0.235 * np.sin(a); q = np.vstack([np.stack([x, z], 1), [(0.035, -0.09), (0.0, -0.22)]]); return q * A(-1, 1) if espelha else q


def membro(B, s, b, mo="solta", Q=lambda p: np.asarray(p, float), d=None, palma=None, unhas=False):
    """um braço do personagem: s = -1 esquerda de quem vê, +1 direita; b = (cotovelo, pulso); d e palma mudam a direção da mão"""
    B.parte("braco_e" if s < 0 else "braco_d"); T = braco(B, Q((s * 0.58, 0.06, 3.04)), Q(b[0]), Q(b[1]), [0.33, 0.33, 0.31, 0.28], CASACO, macio=0.0 if MACIO is None else MACIO); punho(B, T, CASACO2); B.parte("mao_e" if s < 0 else "mao_d"); r = T.T[-1]; d = r if d is None else uni(A(*d)); mao(B, T.C[-1] + r * 0.05, d, A(-s, 0.35, 0) if palma is None else A(*palma), 1.0, 1 if s > 0 else -1, mo); return T


def unha(B, T, t=0.86, ang=0.0, rt=0.10, ra=34, cor="#F3E2FB"):
    """unha na ponta do dedo"""
    a = np.linspace(0, 2 * np.pi, 22, endpoint=False); k = np.linspace(0, 1, 4)[:, None]; P = np.stack([T.pele(np.clip(t + rt * np.cos(a) * q, 0, 1), ang + ra * np.sin(a) * q, 0.005)[0] for q in k[:, 0]]); B.poe(P, cor, 0, chapado=True); L, n = T.pele(np.clip(t + rt * np.cos(np.linspace(1.3, 5.0, 9)), 0, 1), ang + ra * np.sin(np.linspace(1.3, 5.0, 9)), 0.006); B.tinta(L, [0.008, 0.016, 0.018, 0.016, 0.008], n, n=16, m=6, cap=2)


def segura_quadro(B, lado, a=0.56, aperta=0.0, sobe=0.0, ombro=(1.81, -2.7, 1.35), cotovelo=(1.51, -1.9, 0.85)):
    """mão que segura um porta-retrato visto de perto: polegar na frente, dedos atrás. Medidas no plano do quadro (x, y, para quem vê)"""
    Q = lambda p: A(p[0] * lado, p[1] + sobe, p[2]); pu = A(a + 0.33, -0.66, 0.13); c_ = (A(*cotovelo) + pu) / 2 + (A(*cotovelo) - A(*ombro)) * 0.10; T = Tubo([Q(v) for v in (ombro, (A(*ombro) + A(*cotovelo)) / 2 + (A(*cotovelo) - pu) * 0.06, cotovelo, tuple(c_), tuple(pu))], [0.34, 0.34, 0.33, 0.31, 0.27], 34, 30, 6, None, 1.0, (1.0, 0.12)); B.poe(T.P, CASACO)
    for t, g0 in ((0.62, -20), (0.72, 25), (0.86, -35)):
        x, n = T.pele(t + 0.03 * np.linspace(-1, 1, 5), np.linspace(-32, 32, 5) + g0 + 180, 0.003); B.tinta(x, [0.010, 0.024, 0.028, 0.024, 0.010], n, n=10, m=6, cap=2)
    punho(B, T, CASACO2, 0.15, 1.12, 7); d = uni(Q((a + 0.12, -0.18, -0.04)) - Q(pu) - A(0, 0, 0)); B.poe(Tubo([Q(pu) - d * 0.05, Q(pu) + d * 0.30], [0.145, 0.155], 8, 22, 4).P, "#FFFFFF", pele=True)
    for i in range(3):                                          # dedos passando por trás
        y = -0.10 + 0.135 * i; B.poe(Tubo([Q(v) for v in ((a + 0.20, y - 0.10, 0.02), (a + 0.165 - 0.015 * i, y, -0.06), (a + 0.05, y + 0.06, -0.13), (a - 0.22, y + 0.09, -0.15))], [0.085, 0.086, 0.080, 0.070], 20, 18, 6).P, "#FFFFFF", pele=True)
    c = Q((a + 0.155, -0.24, -0.01)); f = uni(Q((a + 0.10, 0.0, -0.06)) - Q((a + 0.21, -0.45, 0.04))); n = uni(A(0, 0, 1) - f * f[2]); B.poe(bola(c, (0.155, 0.13, 0.25), 20, 28, np.stack([np.cross(n, f), n, f], 1)), "#FFFFFF", pele=True)
    p = [Q(v) for v in ((a + 0.13, -0.30, 0.10), (a + 0.035, -0.17, 0.155), (a - 0.075 - 0.02 * aperta, -0.045, 0.150 - 0.01 * aperta), (a - 0.165 - 0.03 * aperta, 0.075, 0.115 - 0.015 * aperta))]; D = Tubo(p, [0.112, 0.097, 0.088, 0.078], 26, 22, 7, A(0, 0, 1)); B.poe(D.P, "#FFFFFF", pele=True); unha(B, D, 0.90, 0.0, 0.095, 40)
    for t in (0.44, 0.50):
        x, nn = D.pele(np.full(5, t) + 0.012 * np.cos(np.linspace(-1.5, 1.5, 5)), np.linspace(-34, 34, 5), 0.003); B.tinta(x, [0.006, 0.015, 0.006], nn, n=10, m=6, cap=2)


def folha(p):
    """pano plano visto dos dois lados, a partir de uma grade aberta de pontos"""
    return np.concatenate([p, p[:, ::-1]], 1)


def quadro(B, a=0.56, b=0.44, moldura="#F29A3C", papel="#FFF6E4"):
    """porta-retrato em pé no plano x, y; a foto entra por cima, em z = 0.052"""
    B.poe(Corpo([(-0.05, a, b, 0, 0), (0.0, a + 0.005, b + 0.005, 0, 0), (0.035, a, b, 0, 0)], 8, 72, 16, 3, tampa=0.006).P, moldura); g = np.linspace(-1, 1, 5); P = np.stack(np.meshgrid(g * (a - 0.02), g * (b - 0.02), indexing="ij") + [np.full((5, 5), 0.047)], -1); B.poe(folha(P), papel, 0, chapado=True); r = 0.09; L = []
    for sx, sy, a0 in ((1, -1, -90), (1, 1, 0), (-1, 1, 90), (-1, -1, 180)):
        L += [(sx * (a - r) + r * math.cos(math.radians(a0 + q)), sy * (b - r) + r * math.sin(math.radians(a0 + q)), 0.045) for q in (0, 18, 36, 54, 72, 90)]
    L = [(0, -b, 0.045)] + L + [(0, -b, 0.045)]; q = [A(*L[0])]
    for v in L[1:]:                                              # pontos juntos para a quina não abrir
        v = A(*v); k = max(1, int(np.linalg.norm(v - q[-1]) / 0.05)); q += [q[-1] + (v - q[-1]) * j / k for j in range(1, k + 1)] if k > 1 else [v]
    B.poe(Tubo(q, 0.050, 120, 16, 4, A(0, 0, 1)).P, moldura, LINHA * 0.8)


def perna(B, s, L, z0, cor, larg=0.40, quadril=1.62, r=(0.31, 0.32, 0.30), kpe=0.92, n=24, m=28):
    """uma perna: L = (passo, altura) ou dict(j=joelho, p=pé no chão, a=ponta do pé para cima em graus, g=giro do pé); devolve o tubo e o lugar do sapato"""
    x = s * larg; quad = A(x * 0.92, 0.02, quadril + z0)
    if isinstance(L, dict):
        a, g = L.get("a", 0.0), L.get("g", 6 * s); p = A(*L["p"]); M = giro(g, a, 0); pe = p + M @ A(0, 0.02, 0.30); j = A(*L["j"]); quad = quad + A(*L.get("q", (0, 0, 0))); la, lb = np.linalg.norm(quad - j), np.linalg.norm(pe - j); w = 0.42; u, v = j + (quad - j) * min(1, w / la), j + (pe - j) * min(1, w / lb); C = [quad] * (w < la * 0.95) + [u * (1 - t) ** 2 + j * 2 * t * (1 - t) + v * t ** 2 for t in np.linspace(0, 1, 7)] + [pe] * (w < lb * 0.95); T = Tubo(C, list(r), n + 6, m, 5); onde = (p, kpe, g)
    else:
        py, pz = L; pe = A(x * 1.05, py, 0.30 + pz); joelho = (quad + pe) / 2 + A(0, -0.16 * min(1, abs(py) + pz * 2), 0.02); T = Tubo([quad, joelho, pe], list(r), n, m, 5); onde = ((x * 1.08, py - 0.02, pz), kpe, 6 * s)
    B.poe(T.P, cor, amb=passo(np.linspace(0, 1, T.P.shape[0]), 0.0, 0.35)[:, None] * 0.5 + 0.5); return T, onde


def onde_pe(L):
    return L.get("a", 0.0) if isinstance(L, dict) else -60 * L[1]


def voce(B, e=None, braco_e=None, braco_d=None, mao_e="solta", mao_d="solta", pernas=((0, 0), (0, 0)), espelha=False, inclina=0.0, sobe=0.0, cabeca=True, sem=(), palma_e=None, palma_d=None, dir_e=None, dir_d=None):
    """pés em z = 0; braço = (cotovelo, pulso); pernas = ((passo, altura) esquerda, direita)"""
    e = dict(CARA, **(e or {})); z0 = sobe; M = giro(0, 0, 0) @ A([1, 0, 0], [0, math.cos(inclina), -math.sin(inclina)], [0, math.sin(inclina), math.cos(inclina)]); q0 = A(0, 0, 1.45 + z0); Q = lambda p: (np.asarray(p, float) - A(0, 0, 1.45)) @ M.T + q0
    for s, L in zip((-1, 1), pernas or ()):
        B.parte("perna_e" if s < 0 else "perna_d"); T, onde = perna(B, s, L, z0, CALCA, 0.40, 1.62, (0.31, 0.32, 0.30)); B.parte("pe_e" if s < 0 else "pe_d"); sapato(B, *onde, TENIS, pe=onde_pe(L)); B.parte("perna_e" if s < 0 else "perna_d")
        x_, n = T.pele(np.array([0.93, 0.93, 0.93, 0.93, 0.93]), np.linspace(-80, 80, 5), 0.004); B.tinta(x_, 0.024, n, n=10, m=6, cap=2); x_, n = T.pele(np.linspace(0.50, 0.47, 4), np.linspace(20, 75, 4) * s, 0.003); B.tinta(x_, [0.010, 0.024, 0.010], n, n=8, m=6, cap=2)
    B.parte("corpo"); sec = [(1.30, 0.80, 0.56, 0, 0), (1.42, 0.86, 0.61, 0, 0), (1.62, 0.87, 0.63, 0, -0.01), (2.10, 0.83, 0.60, 0, -0.01), (2.70, 0.78, 0.55, 0, 0), (3.15, 0.68, 0.48, 0, 0.02), (3.40, 0.52, 0.40, 0, 0.03), (3.48, 0.42, 0.34, 0, 0.03)]; o = q0 - M @ A(0, 0, 1.45)
    be, bd = braco_e or ((-1.02, 0.02, 2.40), (-1.02, -0.18, 1.78)), braco_d or ((1.02, 0.02, 2.40), (1.02, -0.18, 1.78)); C = Corpo(sec, M=M, o=o); z = np.linspace(0, 1, C.P.shape[0]); B.poe(C.P, CASACO, amb=1 - 0.55 * passo(z, 0.80, 0.94)[:, None])
    hem = Corpo([(1.22, 0.79, 0.555, 0, 0), (1.31, 0.86, 0.615, 0, 0), (1.42, 0.885, 0.64, 0, 0), (1.50, 0.87, 0.625, 0, 0)], 12, 64, M=M, o=o, fecha=3); B.poe(hem.P, CASACO2)
    for x in np.linspace(-0.78, 0.78, 15):
        p, n = hem.frente(np.full(3, x), [1.27, 1.35, 1.45], 0.004); B.tinta(p, 0.020, n, n=5, m=6, cap=2)
    bx, bz = A(-0.34, 0.34, 0.50, 0.50, -0.50, -0.50, -0.34), A(2.12, 2.12, 1.80, 1.56, 1.56, 1.80, 2.12)               # bolso canguru
    u = fio(np.stack([bx, bz], 1), 40); g = u.mean(0) + (u - u.mean(0)) * np.linspace(0, 1, 6)[:, None, None]; p, _ = C.frente(g[..., 0], g[..., 1], 0.035 * (1 - np.linspace(0, 1, 6)[:, None] ** 6)); B.poe(p, mix(CASACO, CASACO2, 0.22), 0)
    seg = [[(-0.34, 2.12), (0, 2.12), (0.34, 2.12)], [(0.34, 2.12), (0.43, 1.97), (0.50, 1.80), (0.50, 1.57)], [(-0.34, 2.12), (-0.43, 1.97), (-0.50, 1.80), (-0.50, 1.57)]]
    for s_ in seg:
        s_ = A(*s_); p, n = C.frente(s_[:, 0], s_[:, 1], 0.03); B.tinta(p, 0.030, n, n=14, m=8)
    for s in (-1, 1):                                            # costura tracejada
        for j in range(4):
            a, b = 0.12 + j * 0.2, 0.22 + j * 0.2; P0, P1 = A(0.32 * s, 2.05), A(0.44 * s, 1.80); q = A(P0 + (P1 - P0) * a, P0 + (P1 - P0) * b); p, n = C.frente(q[:, 0] - 0.0 * s, q[:, 1], 0.04); B.tinta(p, 0.022, n, "#FFF3C9", n=4, m=6, cap=2)
    q = interroga(espelha) * A(0.74, 0.62) + A(0, 2.56); p, n = C.frente(q[:, 0], q[:, 1], 0.006); B.tinta(p, 0.115, n, achata=0.35, n=40, m=12, cap=6); p, n = C.frente(np.array([-0.004, 0.004]), 2.265, 0.006); B.tinta(p, 0.135, n, achata=0.35, n=4, m=14, cap=6)
    for s, x0 in ((-1, -0.66), (1, 0.64)):                         # dobras do casaco
        for (za, zb) in ((2.42, 2.30), (1.96, 1.90)):
            p, n = C.frente(np.linspace(x0, x0 * 0.62, 4), [za, za - 0.03, zb + 0.02, zb], 0.003); B.tinta(p, [0.010, 0.026, 0.010], n, n=10, m=6, cap=2)
    cz = 4.74; cab = Q((0, -0.02, cz)); K = Cabeca(cab, e)
    meia = [(0.035, -0.500, 3.470), (0.24, -0.470, 3.495), (0.50, -0.330, 3.555), (0.69, -0.080, 3.625), (0.790, 0.190, 3.700), (0.710, 0.570, 3.790), (0.385, 0.830, 3.785)]; g = [0.120, 0.130, 0.150, 0.190, 0.255, 0.310, 0.350]        # capuz: gola fininha embaixo do queixo, volume só atrás
    capuz = Tubo([Q((-x, y, z)) for x, y, z in meia] + [Q((0, 0.905, 3.745))] + [Q(v) for v in meia[::-1]], g + [0.36] + g[::-1], 76, 28, 7); B.poe(capuz.P, CASACO, amb=0.86)
    B.poe(bola(Q((0, 0.02, 3.56)), (0.62, 0.50, 0.13), 14, 36, M), mix(CASACO, "#A8560F", 0.42), 0)          # forro do capuz
    for s in (-1, 1):                                            # cordões
        c = [C.frente(x, z, h)[0] for x, z, h in ((s * 0.19, 3.42, 0.100), (s * 0.27, 3.22, 0.085), (s * 0.21, 3.05, 0.070), (s * 0.28, 2.90, 0.070))]; T = Tubo(c, 0.042, 22, 14, 5); B.poe(T.P, "#FFF6E0", 0.022); d = uni(c[-1] - c[-2]); B.poe(Tubo([c[-1] - d * 0.01, c[-1] + d * 0.12], [0.050, 0.066], 6, 14, 4).P, "#FFF6E0", 0.022)
    for s, b, mo in ((-1, be, mao_e), (1, bd, mao_d)):
        if s not in sem:
            membro(B, s, b, mo, Q, dir_e if s < 0 else dir_d, palma_e if s < 0 else palma_d)
    if cabeca:
        B.parte("cabeca"); P0 = bola((0, 0, 0), K.r, 60, 84); cor = "#FFFFFF"
        if e.get("cor", 0.0) > 0:                                # o rosto vai enchendo de cor, de baixo para cima
            w = passo(-1.10 + 2.35 * e["cor"] - P0[..., 2], -0.10, 0.20)[..., None]; cor = lin("#FFFFFF") * (1 - 0.90 * w) + mix("#FF4A3E", "#8E3FE0", e["roxo"]) * 0.90 * w
        B.poe(K.incha(P0) @ K.M.T + K.c, cor, pele=True); rosto(B, K)
    B.parte("corpo"); return C, K


# ---------------------------------------------------------------- a mãe
CABELO, CABELO2, FAIXA, ROUPAO, ROUPAO2, CINTO = "#4A2430", "#7A4450", "#1FB5A8", "#FF6F7D", "#FFF4DF", "#D8475F"
MAE = dict(NEUTRO, boca_w=0.17, boca_c=0.9)


def cabelo_mamae(B, K, t=0.0, bal=0.0):
    """cabelo preso num coque, com faixa e dois cachos soltos na frente"""
    Q = lambda p: np.asarray(p, float) @ K.M.T + K.c; n, m = 26, 84; th = np.linspace(0, 2 * np.pi, m, endpoint=False); fr = np.cos(th + np.pi / 2)                        # 1 na testa, -1 na nuca
    lim = np.radians(np.interp(fr, (-1, -0.35, 0.10, 0.45, 0.72, 0.93, 1.0), (132, 128, 118, 96, 66, 50, 44))); f = np.linspace(0, 1, n)[:, None] * lim[None]; esp = 0.085 * (1 - np.linspace(0, 1, n)[:, None] ** 7) + 0.004; r = 1 + esp
    P = np.stack([np.sin(f) * np.cos(th) * K.r[0] * r, np.sin(f) * np.sin(th) * K.r[1] * r, np.cos(f) * K.r[2] * r], -1); g = passo(np.cos(f - 0.55), 0.955, 1.0) * passo(fr, -0.2, 0.4); cor = lin(CABELO) + (lin(CABELO2) - lin(CABELO)) * (g * 0.8)[..., None]; B.poe(Q(P), cor)
    for a in np.linspace(-1, 1, 9):                               # fios puxados para trás
        x = np.linspace(0.02, 0.9, 6); an = -np.pi / 2 + a * 1.15; l = np.radians(np.interp(math.cos(a * 1.15), (0.1, 0.45, 0.72, 0.93, 1.0), (118, 96, 66, 50, 44))); ff = l * (0.30 + 0.66 * np.linspace(0, 1, 6)); p = np.stack([np.sin(ff) * np.cos(an) * 1.092, np.sin(ff) * np.sin(an) * 1.092 * 0.97, np.cos(ff) * 1.092 * 1.02], 1); B.tinta(Q(p), [0.010, 0.022, 0.012], Q(p) - K.c, "#2A0F22", n=12, m=6, cap=2)
    fa = np.linspace(-1.62, 1.62, 13); p = np.stack([np.sin(fa) * 1.075 * np.cos(0.42 * np.cos(fa)), -np.cos(fa) * 0.86, 0.60 + 0.12 * np.cos(fa) - 0.42 * np.abs(fa / 1.62) ** 2.2], 1); p = uni(p / A(1, 0.97, 1.02)) * A(1, 0.97, 1.02) * 1.105; T = Tubo(Q(p), 0.115, 40, 16, 4, Q(p) - K.c, 0.42); B.poe(T.P, FAIXA)      # faixa
    c = A(0.02 + bal * 0.05, 0.10, 1.42); R = giro(0, 6, -8 + bal * 5); B.poe(Q(bola(c, (0.50, 0.47, 0.44), 30, 44, R)), lin(CABELO)); B.poe(Q(bola(c - A(0, 0, 0.36), (0.30, 0.30, 0.12), 12, 30, R)), FAIXA)
    for j, (r0, z) in enumerate(((0.43, -0.10), (0.36, 0.14), (0.24, 0.30))):       # voltas do coque
        a = np.linspace(-2.9, 0.1, 9) + j * 0.35; q = np.stack([np.cos(a) * r0, np.sin(a) * r0 * 0.95, z + 0.10 * np.sin(a * 1.5 + j)], 1); q = uni(q / A(0.50, 0.47, 0.44)) * A(0.50, 0.47, 0.44) * 1.008; B.tinta(Q(q @ R.T + c), [0.012, 0.030, 0.030, 0.012], q @ R.T @ K.M.T, "#2A0F22", n=22, m=6, cap=2)
    a = np.linspace(-2.2, -0.9, 6); q = uni(np.stack([np.cos(a), np.sin(a), np.full(6, 0.95)], 1)) * A(0.50, 0.47, 0.44) * 1.012; B.tinta(Q(q @ R.T + c), [0.02, 0.07, 0.02], q @ R.T @ K.M.T, CABELO2, n=14, m=8, achata=0.2)
    for s in (-1, 1):                                            # cachos ao lado do rosto
        w = lambda k: 0.05 * math.sin(t * 2.2 + k * 1.3 + s) + bal * 0.06 * k; pts = [(s * 0.86, -0.42, 0.42), (s * 1.02, -0.40, 0.12), (s * (0.90 + w(1)), -0.42, -0.14), (s * (1.06 + w(1.5)), -0.38, -0.40), (s * (0.92 + w(2)), -0.40, -0.66), (s * (1.02 + w(2.4)), -0.36, -0.88)]; T = Tubo([Q(v) for v in pts], [0.12, 0.15, 0.15, 0.13, 0.10, 0.035], 40, 20, 6); B.poe(T.P, lin(CABELO))
        for j, tt in enumerate((0.16, 0.36, 0.56, 0.75)):
            x, nn = T.pele(np.linspace(tt - 0.05, tt + 0.07, 5), np.linspace(-70, 60, 5) * (1 if j % 2 else -1), 0.003); B.tinta(x, [0.010, 0.026, 0.010], nn, CABELO2 if j % 2 else "#2A0F22", n=10, m=6, cap=2)
        o, nn = K.em(s * 0.955, -0.30, 0.03); a = np.linspace(0, 2 * np.pi, 12); r = 0.095; q = np.stack([np.full(12, 0.0), np.cos(a) * r * 0.5, np.sin(a) * r], 1) + A(s * 0.99, -0.16, -0.34); B.poe(Tubo(Q(q), 0.022, 26, 10, 0).P, "#FFC83A", 0.016)           # argola


def caneca(B, c, k=1.0, M=np.eye(3)):
    Q = lambda p: np.asarray(p, float) @ np.asarray(M).T * k + np.asarray(c, float); r = [(-0.24, 0.17, 0.17, 0, 0), (-0.20, 0.205, 0.205, 0, 0), (0.0, 0.215, 0.215, 0, 0), (0.22, 0.22, 0.22, 0, 0)]; C = Corpo(r, 14, 36, 2.0, 3); B.poe(Q(C.P), "#FFC83A", LINHA * 0.8)
    x = np.linspace(0, 1, 6)[:, None]; t = np.linspace(0, 2 * np.pi, 36, endpoint=False)[None]; P = np.stack([x * 0.185 * np.cos(t), x * 0.185 * np.sin(t), np.full((6, 36), 0.328)], -1); B.poe(Q(P), "#7A3B22", 0, chapado=True); B.poe(Tubo([Q(v) for v in ((0.19, 0, 0.14), (0.37, 0, 0.11), (0.37, 0, -0.10), (0.19, 0, -0.14))], 0.045 * k, 16, 12, 3).P, "#FFC83A", LINHA * 0.8)
    a = np.linspace(0, 2 * np.pi, 32, endpoint=False); h = np.stack([0.0072 * 16 * np.sin(a) ** 3 * 0.75, 0.0072 * (13 * np.cos(a) - 5 * np.cos(2 * a) - 2 * np.cos(3 * a) - np.cos(4 * a)) * 0.75], 1); g = h[None] * np.linspace(0, 1, 4)[:, None, None]; x = g[..., 0]; P = np.stack([x, -np.sqrt(np.maximum(0, 0.222 ** 2 - x ** 2)) - 0.004, g[..., 1] + 0.0], -1); B.poe(Q(P), "#F0503F", 0, chapado=True)


def mamae(B, e=None, braco_e=None, braco_d=None, mao_e="solta", mao_d="segura", com_caneca=True, passo_=None, t=0.0, bal=0.0, inclina=0.0, xic=None, palma_e=None, palma_d=None):
    """corpo inteiro, pés em z = 0, uns 6,3 raios de altura; passo_ = fase do andar"""
    e = dict(MAE, **(e or {})); e["t"] = t; M = giro(bal * 3, 0, bal * 2) @ A([1, 0, 0], [0, math.cos(inclina), -math.sin(inclina)], [0, math.sin(inclina), math.cos(inclina)]); sobe = 0.0 if passo_ is None else 0.05 * abs(math.sin(passo_)); q0 = A(0, 0, 1.0 + sobe); Q = lambda p: (np.asarray(p, float) - A(0, 0, 1.0)) @ M.T + q0; o = q0 - M @ A(0, 0, 1.0)
    for s in (-1, 1):
        f = (passo_ or 0) + (0 if s < 0 else math.pi); py, pz = ((0.42 * math.cos(f), 0.24 * max(0, -math.sin(f))) if passo_ is not None else (0, 0)); quad, pe = A(s * 0.30, 0.02, 1.7 + sobe), A(s * 0.32, py, 0.24 + pz); T = Tubo([quad, (quad + pe) / 2 + A(0, -0.12 * min(1, pz * 4), 0), pe], [0.27, 0.23, 0.19], 22, 24, 5); B.poe(T.P, "#FFFFFF", amb=0.35 + 0.65 * passo(np.linspace(0, 1, T.P.shape[0]), 0.25, 0.75)[:, None]); sapato(B, (s * 0.33, py - 0.02, pz), 0.86, 6 * s, "#FFD9DE", "#FFFFFF", -50 * pz, True)
    h = bal * 0.05; sec = [(0.98, 0.92, 0.66, h, 0), (1.12, 0.95, 0.69, h, 0), (1.9, 0.83, 0.60, h * 0.6, 0), (2.7, 0.66, 0.47, 0, 0), (3.02, 0.63, 0.45, 0, 0), (3.6, 0.68, 0.47, 0, 0), (3.98, 0.58, 0.41, 0, 0.02), (4.18, 0.36, 0.30, 0, 0.03)]; C = Corpo(sec, 56, 64, M=M, o=o); B.poe(C.P, ROUPAO, amb=1 - 0.55 * passo(np.linspace(0, 1, C.P.shape[0]), 0.84, 0.96)[:, None])
    bar = Corpo([(0.93, 0.925, 0.665, h, 0), (1.02, 0.965, 0.70, h, 0), (1.12, 0.962, 0.70, h, 0), (1.18, 0.950, 0.69, h, 0)], 10, 64, M=M, o=o, fecha=3); B.poe(bar.P, ROUPAO2)
    pes = Tubo([Q((0, 0.02, 4.0)), Q((0, 0.0, 4.55))], [0.235, 0.215], 8, 24, 0); B.poe(pes.P, "#FFFFFF", amb=0.45)
    v = np.linspace(0, 1, 9); g = np.stack([np.stack([x * (0.30 * (1 - v)), 4.20 - 0.80 * v], 1) for x in np.linspace(-1, 1, 8)], 1); p, _ = C.frente(g[..., 0], g[..., 1], 0.008); B.poe(np.concatenate([p, p[:, ::-1]], 1), "#C9B6F5", 0, amb=0.9)            # blusa do pijama
    z = np.linspace(1.24, 2.72, 7); p, n = C.frente(0.05 + 0.10 * (2.72 - z) / 1.5 + h, z, 0.004); B.tinta(p, 0.034, n, n=20, m=8)
    for s in (-1, 1):                                            # gola clara cruzada
        L = [C.frente(x, z, 0.03)[0] for x, z in ((s * 0.36, 4.12), (s * 0.31, 3.80), (s * 0.18, 3.42), (0.03, 3.05))]; N_ = [C.frente(x, z)[1] for x, z in ((s * 0.36, 4.12), (s * 0.31, 3.80), (s * 0.18, 3.42), (0.03, 3.05))]; B.poe(Tubo(L, [0.10, 0.115, 0.105, 0.075], 24, 16, 5, fio(N_, 24), 0.45).P, ROUPAO2)
        for za, zb in ((3.52, 3.40), (2.30, 2.12)):
            p, n = C.frente(np.linspace(s * 0.55, s * 0.34, 4), np.linspace(za, zb, 4), 0.003); B.tinta(p, [0.010, 0.026, 0.010], n, n=10, m=6, cap=2)
    ci = Corpo([(2.76, 0.670, 0.480, 0, 0), (2.80, 0.690, 0.500, 0, 0), (2.98, 0.685, 0.498, 0, 0), (3.02, 0.665, 0.478, 0, 0)], 10, 64, M=M, o=o, fecha=2); B.poe(ci.P, CINTO)
    for s, dx in ((-1, -0.17), (1, 0.20)):
        L = [C.frente(x, z, 0.07)[0] for x, z in ((0.08, 2.86), (0.08 + dx * 0.6, 2.60), (0.08 + dx + bal * 0.08, 2.26))]; B.poe(Tubo(L, [0.055, 0.075, 0.085], 16, 14, 4, C.frente(0.0, 2.6)[1], 0.45).P, CINTO)
    B.poe(bola(C.frente(0.08, 2.88, 0.05)[0], (0.105, 0.075, 0.10), 14, 20), CINTO)
    be, bd = braco_e or ((-0.98, 0.0, 3.05), (-0.96, -0.22, 2.38)), braco_d or ((0.98, -0.10, 3.10), (0.46, -0.74, 3.12))
    for s, b, mo in ((-1, be, mao_e), (1, bd, mao_d)):
        T = braco(B, Q((s * 0.56, 0.0, 3.76)), Q(b[0]), Q(b[1]), [0.29, 0.28, 0.28, 0.29], ROUPAO); punho(B, T, ROUPAO2, 0.15, 1.10, 0); d = T.T[-1]; c = mao(B, T.C[-1] + d * 0.06, d, A(0, -1, 0) if com_caneca and s > 0 else A(*(palma_e if s < 0 else palma_d)) if (palma_e if s < 0 else palma_d) is not None else A(-s, 0.2, 0) if mo != "segura" else A(-0.15, -1, 0.05), 0.95, 1 if s > 0 else -1, mo)
        if s > 0 and com_caneca:
            caneca(B, xic if xic is not None else c + d * 0.16 + A(0, -0.24, 0.02), 1.0)
    K = Cabeca(Q((0, -0.04, 5.22)), e, (0.98, 0.95, 1.0)); B.poe(bola((0, 0, 0), K.r, 60, 84) @ K.M.T + K.c, "#FFFFFF", pele=True); rosto(B, K, 0.36, -0.14, 0.17, 0.215, "#B0683A", (0.15, 0.46, 0.072), -0.58, True); cabelo_mamae(B, K, t, bal); return C, K


# ---------------------------------------------------------------- sombra macia no chão
def sombra(nome, c, rx, ry, forca=0.55, cor="#3A1B45", ang=0.0):
    """mancha escura sob os pés (malha com transparência que some na beirada)"""
    k = np.linspace(0, 1, 14); t = np.linspace(0, 2 * np.pi, 40, endpoint=False); a = math.radians(ang); X, Y = np.outer(k, np.cos(t)) * rx, np.outer(k, np.sin(t)) * ry; P = np.stack([c[0] + X * math.cos(a) - Y * math.sin(a), c[1] + X * math.sin(a) + Y * math.cos(a), np.full_like(X, c[2])], -1).reshape(-1, 3).astype(np.float32); C = np.empty((14, 40, 4), np.float32); C[..., :3] = lin(cor); C[..., 3] = (forca * (1 - passo(k, 0.0, 1.0)))[:, None]; o = bpy.data.objects.get(nome)
    if not o:
        o = _malha(nome, P, _faces(14, 40), sombra_mat()); o.data.attributes.new("Cor", "FLOAT_COLOR", "POINT")
    else:
        o.data.vertices.foreach_set("co", P.ravel()); o.data.update()
    o.data.attributes["Cor"].data.foreach_set("color", C.ravel()); return o
