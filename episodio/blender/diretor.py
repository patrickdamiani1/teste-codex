"""Diretor do EP08: junta atores, objetos, câmera, luz, fala e efeitos de cada quadro.

Cada plano é uma função com o nome do plano (blender/cenas8_*.py), marcada com @cena, que recebe um Quadro s e arruma tudo na hora s.t.
Sempre comece por s.cam(...): os bonecos usam a câmera para saber quantos pontos precisam desenhar.
"""
import json, math, os, sys
import cv2
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(AQUI); sys.path[:0] = [p for p in (AQUI, os.path.join(RAIZ, "src")) if p not in sys.path]
import boneco as G
import elenco8 as E
import palco as PL
from boneco import A, NEUTRO, Corpo, Tubo, bola, giro, lin, mix, passo, uni
from elenco8 import BR, PENDURADO, SENTADO, anda, braco_abs, corre_bracos, corre_pernas, expr, mistura_b, mistura_e
from ep8_linha import FPS, linha, palavra, dur
from ep8_falas import QUEM
from blender_util import entre, quique, vai, vem

KV, KC, KA, KM, KB, KS = 0.28, 0.25, 0.262, 0.262, 0.24, 0.26          # metros por raio de cabeça: você, crianças, adultos, mãe, bichos, estrela
PLANOS, FALA = linha(); PLANO = {p["id"]: p for p in PLANOS}; CENA = {}
_b = os.path.join(RAIZ, "build", "voz_ep08", "bocas.json"); BOCA = json.load(open(_b)) if os.path.exists(_b) else {}
FIG = os.path.join(RAIZ, "build", "ep8", "figuras")
# luz dos bonecos em cada cenário: de onde vem e de que cor
LUZ = dict(rua_dia=((-0.55, -0.50, 0.67), (1.0, 1.0, 1.0)), escola_dia=((-0.55, -0.50, 0.67), (1.0, 1.0, 1.0)), pracinha=((-0.55, -0.50, 0.67), (1.0, 1.0, 1.0)), refeitorio=((-0.45, -0.50, 0.74), (1.0, 1.0, 1.0)), sala=((-0.62, -0.42, 0.66), (1.0, 1.0, 1.0)), estudio=((-0.45, -0.60, 0.66), (1.0, 1.0, 1.0)),
           cozinha=((-0.30, -0.45, 0.84), (1.0, 0.95, 0.88)), casa_avo=((-0.30, -0.45, 0.84), (1.0, 0.96, 0.90)), quarto_noite=((-0.62, 0.30, 0.72), (0.70, 0.74, 1.0)), rua_noite=((-0.45, -0.55, 0.70), (0.70, 0.75, 1.0)), escola_noite=((-0.45, -0.55, 0.70), (0.72, 0.77, 1.0)))
SOLTA = dict(rua_noite=(0.42, 0.45, 0.70), escola_noite=(0.45, 0.48, 0.74), quarto_noite=(0.50, 0.52, 0.80), cozinha=(1.0, 0.94, 0.86), casa_avo=(1.0, 0.95, 0.88))
SOME = dict(rua_noite=("bici", "mesa_rua"))                             # peças que só aparecem quando a cena pede


def cena(f):
    CENA[f.__name__] = f; return f


# ---------------------------------------------------------------- curvas no tempo
def K(t, *q, reto=False):
    """número, ponto ou lista de números entre marcas: K(t, (0, a), (1.2, b), ...)"""
    v = lambda x: np.asarray(x, float) if isinstance(x, (tuple, list, np.ndarray)) else float(x)
    if t <= q[0][0]:
        return v(q[0][1])
    for (a, x), (b, y) in zip(q, q[1:]):
        if t < b:
            u = (t - a) / (b - a); u = u if reto else u * u * (3 - 2 * u); return v(x) + (v(y) - v(x)) * u
    return v(q[-1][1])


def mola(u, k=0.13):
    """0 a 1 com uma passadinha do ponto"""
    return 0.0 if u <= 0 else u * u * (3 - 2 * u) if u < 1 else 1 + k * math.exp(-(u - 1) * 2.6) * math.sin((u - 1) * 5.2)


def pose(p):
    return BR[p] if isinstance(p, str) else p


def kb(t, *q):
    """braço por marcas: kb(t, (0, "baixo"), (0.8, "acena", 0.25), ...)"""
    v = pose(q[0][1])
    for x in q[1:]:
        if t > x[0]:
            v = mistura_b(v, pose(x[1]), mola((t - x[0]) / (x[2] if len(x) > 2 else 0.24)))
    return v


def mv(p, pu=(0, 0, 0), co=(0, 0, 0)):
    """desloca o pulso e o cotovelo de uma pose"""
    p = pose(p); return (tuple(A(*p[0]) + A(*co)), tuple(A(*p[1]) + A(*pu)), *p[2:])


def ex(e):
    return expr(e) if isinstance(e, str) else expr(e[0], **e[1]) if isinstance(e, tuple) else dict(NEUTRO, **e)


def ke(t, *q, **mais):
    """rosto por marcas: ke(t, (0, "sorri"), (1.2, "susto", 0.12), ...)"""
    v = ex(q[0][1])
    for x in q[1:]:
        if t > x[0]:
            u = (t - x[0]) / (x[2] if len(x) > 2 else 0.18); v = mistura_e(v, ex(x[1]), min(1.0, u * u * (3 - 2 * u)) if u < 1 else 1.0)
    v = dict(v); v.update(mais); return v


def rumo(a, b):
    """para que lado virar para ir de a até b (0 = para -Y, 90 = para +X)"""
    return math.degrees(math.atan2(b[0] - a[0], -(b[1] - a[1])))


def acaso(nome, i=0):
    """número fixo (0 a 1) para cada nome"""
    h = 2166136261
    for c in f"{nome}{i}":
        h = ((h ^ ord(c)) * 16777619) & 0xFFFFFFFF
    return ((h >> 7) % 100003) / 100003


def piscada(nome, T):
    """piscadas naturais, sempre iguais para o mesmo boneco"""
    q = -acaso(nome) * 3; i = 0
    while q < T + 0.2:
        i += 1; q += 2.1 + 2.6 * acaso(nome, i % 97)
        for z in (q, q + 0.26) if acaso(nome, i + 500) > 0.84 else (q,):
            u = (T - z) / 0.15
            if 0 <= u <= 1:
                return 1 - 0.95 * math.sin(math.pi * u) ** 0.7
    return 1.0


_FALAS_DE = {}
for c_, (a_, b_) in FALA.items():
    _FALAS_DE.setdefault(QUEM[c_], []).append((a_, b_, c_))


def boca_de(quem, T):
    """(abertura, largura, média) da boca de quem está falando agora"""
    for a, b, c in _FALAS_DE.get(quem, ()):
        if a - 0.02 <= T < b + 0.02 and c in BOCA:
            v = BOCA[c]; i = min(len(v) - 1, max(0, int((T - a) * 100))); j = v[max(0, i - 14):i + 15]; return v[i][0], v[i][1], sum(x[0] for x in j) / len(j)
    return 0.0, 0.5, 0.0


# ---------------------------------------------------------------- texturas de luz
def _texturas(P):
    n = 256; y, x = np.mgrid[0:n, 0:n].astype(np.float32); x, y = (x - n / 2 + 0.5) / (n / 2), (y - n / 2 + 0.5) / (n / 2); r = np.hypot(x, y); I = lambda a, c=(255, 255, 255): np.dstack([np.full((n, n, 3), c, np.uint8), (np.clip(a, 0, 1) * 255).astype(np.uint8)])
    P.imagem("brilho", I(np.clip(1 - r, 0, 1) ** 2.2)); P.imagem("bola", I((1 - np.clip((r - 0.90) * 12, 0, 1)))); P.imagem("faisca", I(np.clip(1 - (np.abs(x) ** 0.5 + np.abs(y) ** 0.5), 0, 1) ** 0.6 * 1.3 + np.clip(1 - r * 2.6, 0, 1) ** 2)); P.imagem("anel", I(np.exp(-((r - 0.80) / 0.09) ** 2)))
    a = np.arctan2(y, x); P.imagem("raios", I(np.clip(1 - r, 0, 1) ** 0.8 * np.clip(0.5 + 0.9 * np.cos(a * 12), 0, 1))); k = np.cos(np.pi / 5); m = np.abs((np.arctan2(x, -y) + np.pi * 3) % (2 * np.pi / 5) - np.pi / 5); P.imagem("estrela5", I(np.clip((0.82 * k * 0.62 / np.maximum(np.cos(np.abs(m - np.pi / 5) ) * 0.62 + np.sin(np.abs(m - np.pi / 5)) * 0.62, 1e-3) - r) * 40, 0, 1)))


class Filme:
    """o que fica guardado entre um quadro e outro"""
    def __init__(s, res=1920, ss=2):
        s.P = PL.Palco(res, ss); _texturas(s.P); s.at, s.multi, s.img2 = {}, {}, {}; w, h = s.P.W, s.P.H; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); r = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2) / math.sqrt(2); s.vin = (1 - 0.07 * np.clip((r - 0.45) / 0.55, 0, 1) ** 2)[..., None]

    def figura(s, nome):
        """imagem de build/ep8/figuras/<nome>.png como textura"""
        if nome not in s.P.imgs:
            a = cv2.imread(os.path.join(FIG, nome + ".png"), cv2.IMREAD_UNCHANGED); a = np.dstack([a, np.full(a.shape[:2], 255, np.uint8)]) if a.shape[2] == 3 else a; s.P.imagem(nome, a[..., [2, 1, 0, 3]])
        return nome

    def quadro(s, nome, q):
        """desenha o quadro q (número no episódio) do plano nome; devolve RGB uint8 já com acabamento"""
        c = Quadro(s, PLANO[nome], q); CENA[nome](c); return c.fim()


class Quadro:
    def __init__(s, F, pl, q):
        s.F, s.P, s.pl, s.cen = F, F.P, pl, pl["cen"]; s.n = q - pl["q0"]; s.T, s.t, s.d = q / FPS, s.n / FPS, (pl["q1"] - pl["q0"]) / FPS; s.u = s.t / max(1e-6, s.d); s.at, s.so, s.fi, s.po, s.sol, s.kw = [], [], [], [], {}, {}; s.L, s.luz = LUZ[s.cen]; s.camera = None; s.usados = {}; s.chuva_ = None; s.base = None

    # ---- tempo das falas dentro do plano
    def f(s, c, w=None, n=0):
        """hora em que a fala c (ou a palavra w dela) começa, contada do começo do plano"""
        return FALA[c][0] + (palavra(c, w, n) if w else 0.0) - s.pl["q0"] / FPS

    def ff(s, c):
        return FALA[c][1] - s.pl["q0"] / FPS

    # ---- câmera
    def cam(s, p, a, abre=40.0, rol=0.0, k=1.0):
        """câmera em p olhando para a, com o balanço leve de quem filma na mão (a câmera nunca fica parada)"""
        T, z = s.T, math.sin; k = k * 0.6; d = k * A(0.006 * z(1.9 * T) + 0.003 * z(4.1 * T + 1), 0.003 * z(1.3 * T + 2), 0.007 * z(2.3 * T + 0.5)); p, a = np.asarray(p, float) + d, np.asarray(a, float) + d * 0.3; L = np.linalg.norm(a - p); g = k * math.radians(0.45) * L; f = uni(a - p); r = uni(np.cross(f, (0, 0, 1))); a = a + r * g * z(1.1 * T + 1.2) + np.cross(r, f) * g * z(1.7 * T + 0.3)
        s.camera = (p, a, float(abre), rol + k * 0.4 * z(0.9 * T)); s.dir, s.lado, s.cima = f, r, np.cross(r, f)

    def trav(s, a, b, reto=False, rol=(0, 0), k=1.0):
        """câmera que anda durante o plano: a, b = (posição, alvo, abertura)"""
        u = s.u if reto else s.u * s.u * (3 - 2 * s.u) * 0.5 + s.u * 0.5; m = lambda x, y: np.asarray(x, float) * (1 - u) + np.asarray(y, float) * u; s.cam(m(a[0], b[0]), m(a[1], b[1]), m(a[2], b[2]), rol[0] + (rol[1] - rol[0]) * u, k)

    def ppu(s, o, k):
        return max(4.0, k * (s.P.W / 2) / math.tan(math.radians(s.camera[2] / 2)) / max(0.25, float(np.linalg.norm(np.asarray(o, float) + A(0, 0, 3.4 * k) - s.camera[0]))))

    # ---- atores
    def ator(s, nome, o=(0, 0, 0), k=KV, L=None, luz=None, alfas=None, reflete=True):
        n = nome + ("" if nome not in s.usados else f"#{s.usados[nome]}"); s.usados[nome] = s.usados.get(nome, 0) + 1; a = s.F.at.get(n)
        if a is None:
            a = s.F.at[n] = PL.Ator(n)
        a.L, a.luz, a.alfas, a.reflete, a.fino = uni(A(*(L or s.L))), np.asarray(luz if luz is not None else s.luz, float), alfas or {}, reflete, 1.0; a.zera(); a.ppu = s.ppu(o, k); s.at.append(a); return a

    def vida(s, nome, e, quem, w=0.0, k=0.20, quieto=0.0):
        """fala, piscada e o mexidinho natural da cabeça"""
        e = dict(e); T = s.T; h = acaso(nome) * 6.28; v = 1 - quieto; e["yaw"] += 1.7 * v * math.sin(0.83 * T + h); e["pitch"] += 1.1 * v * math.sin(1.13 * T + 2 * h); e["rol"] += 0.9 * v * math.sin(0.71 * T + 3 * h); ab, vo, me = boca_de(quem, T)
        if me > 0.02:
            e["pitch"] += 4.5 * (ab * 0.5 + me * 0.5 - 0.28) * v; e["rol"] += 1.6 * v * math.sin(3.1 * T + h); e["sy_e"] += 0.22 * me; e["sy_d"] += 0.22 * me
        if ab > 0.06:
            bw = max(0.13, e["boca_w"]) if not w else w; e["abre"] = 0.03 + k * ab; e["redonda"] = max(0.0, 1 - vo * 2) if vo < 0.5 else 0.0; e["boca_w"] = bw * (1.0 + 0.12 * (vo - 0.5)); e["treme"] *= 0.3
        elif me > 0.02:
            e["abre"] = 0.0; e["redonda"] = 0.0
        if e["feliz"] < 0.5 and e["palp"] < 0.85:
            p = piscada(nome, T); e["palp"] = 1 - (1 - e["palp"]) * p
        return e

    def pessoa(s, nome, o, gira=0.0, e="neutro", be="solto", bd="solto", pernas=None, ficha=None, k=None, sobe=0.0, inclina=0.0, tomba=0.0, bal=0.0, alfas=None, extra=None, som=0.6, chao=None, incl=None, piv=(0, 0, 0), quem=None, w=0.0, kb_=0.20, L=None, luz=None, quieto=0.0, mac=False, reflete=True, respira=1.0, sem=(), mochila=None, **kw):
        """qualquer pessoa em pé no lugar o, virada para gira. incl = (para trás, para o lado) em graus gira o corpo inteiro em volta de piv (raios de cabeça)"""
        fi = E.FICHAS.get(ficha or nome); k = k or (KV if nome.startswith("voce") else KM if nome.startswith("mae") else KC if fi["tipo"] == "crianca" else KA); o = np.asarray(o, float); a = s.ator(nome, o, k, L, luz, alfas, reflete); quem = quem or nome; e = s.vida(nome, ex(e), quem, w, kb_, quieto); h = acaso(nome, 7) * 6.28; r = respira * math.sin(2.3 * s.T + h); inclina = inclina + 0.007 * r; be, bd = mv(be, (0, 0, 0.014 * r)), mv(bd, (0, 0, 0.014 * r)); pernas = pernas if pernas is not None else ((0, 0), (0, 0)); a.parte("corpo")
        if nome.startswith("voce"):
            x, y = braco_abs("ele", -1, be), braco_abs("ele", 1, bd); C, Kb = G.voce(a, e, x[:2], y[:2], x[2], y[2], pernas, inclina=inclina, sobe=sobe, sem=sem, palma_e=x[3], palma_d=y[3], dir_e=x[4], dir_d=y[4])
            if mac:
                a.parte("cabeca"); E.macarrao(a, Kb, s.T, 0.4 if mac is True else mac)
        elif nome.startswith("mae"):
            x, y = braco_abs("mae", -1, be), braco_abs("mae", 1, bd); G.mamae(a, e, x[:2], y[:2], x[2], y[2], False, kw.get("fase"), s.T, bal, inclina, palma_e=x[3], palma_d=y[3]); C = Kb = None
        else:
            C, Kb = E.pessoa(a, fi, be, bd, e, pernas, sobe, inclina, tomba, s.T, bal, sem, kw.get("oc_testa", 0.0))
            if mac:
                E.macarrao(a, Kb, s.T, 0.4)
        if extra:
            extra(a, C, Kb)
        M = giro(gira); q = o
        if incl:
            R = giro(0, incl[0], incl[1]); q = o + k * (M @ (A(*piv) - R @ A(*piv))); M = M @ R
        a.fecha(M, q, k); a.M, a.o_, a.k_ = M, q, k
        if som:
            z = o[2] if chao is None else chao; alto = max(0.0, o[2] - z + sobe * k); f = som / (1 + 2.2 * alto); r_ = (0.34 if nome.startswith("voce") else 0.30 if k < KA else 0.36) * (1 + 0.5 * alto); s.so.append(PL.sombra((o[0] + 0.02, o[1] + 0.01, z + 0.020), r_, r_ * 0.82, f * (alfas or {}).get("corpo", (alfas or {}).get("tudo", 1.0)), ang=gira))
        return a

    def ele(s, o, gira=0.0, e="neutro", be="solto", bd="solto", **kw):
        return s.pessoa(kw.pop("nome", "voce"), o, gira, e, be, bd, quem=kw.pop("quem", "voce"), **kw)

    def mae(s, o, gira=0.0, e="neutro", be="solto", bd="solto", **kw):
        return s.pessoa("mae", o, gira, e, be, bd, w=kw.pop("w", 0.0), kb_=0.21, **kw)

    def figurante(s, nome, ficha, o, gira, fase, fun, som=0.5, k=None, L=None):
        """gente do fundo: cada fase do movimento é montada uma vez só e reaproveitada; fun(fase) -> argumentos de E.pessoa (e, be, bd, pernas, sobe, ...)"""
        fi = E.FICHAS[ficha]; k = k or (KC if fi["tipo"] == "crianca" else KA); a = s.ator(nome, o, k, L); g = 2 ** round(math.log2(a.ppu) * 1.5) if False else round(math.log(a.ppu, 1.35)); a.ppu = 1.35 ** (g + 0.5); ch = (nome, ficha, fase, g)
        if ch not in s.F.multi:
            if len(s.F.multi) > 900:
                s.F.multi.clear()
            q = dict(fun(fase)); pu = q.pop("extra", None); e = ex(q.pop("e")); be, bd = pose(q.pop("be", "solto")), pose(q.pop("bd", "solto")); C, Kb = E.pessoa(a, fi, be, bd, e, **q)
            if pu:
                pu(a, C, Kb)
            a.fecha(); s.F.multi[ch] = (a.V, a.H, a.F, a.FH, a.fan, a.fechadas)
        V, H, a.F, a.FH, a.fan, a.fechadas = s.F.multi[ch]; M = giro(gira); o = np.asarray(o, float); V, H = V.copy(), H.copy(); V[:, :3] = V[:, :3] @ M.T * k + o; V[:, 3:6] = V[:, 3:6] @ M.T; H[:, :3] = H[:, :3] @ M.T * k + o; a.V, a.H = V, H
        if som:
            s.so.append(PL.sombra((o[0] + 0.02, o[1] + 0.01, max(0, o[2]) + 0.020), 0.30, 0.25, som, ang=gira))
        return a

    def bicho(s, tipo, o, gira=0.0, e="neutro", som=0.6, chao=None, alfas=None, incl=None, extra=None, **kw):
        o = np.asarray(o, float); a = s.ator(tipo, o, KB, alfas=alfas); e = s.vida(tipo, ex(e), tipo); e["t"] = s.T; Kb = E.bicho(a, tipo, e, t=s.T, **kw)
        if extra:
            extra(a, None, Kb)
        M = giro(gira); q = o
        if incl:
            R = giro(0, incl[0], incl[1]); M = M @ R
        a.fecha(M, q, KB); z = o[2] if chao is None else chao; alto = max(0.0, o[2] - z); s.so.append(PL.sombra((o[0], o[1], z + 0.020), 0.20 * (1 + alto), 0.42 * (1 + alto), som / (1 + 2.5 * alto), ang=gira)); a.M, a.o_, a.k_ = M, q, KB; return a

    def estrela(s, o, gira=0.0, e="alegre", be="solto", bd="solto", brilha=0.5, halo=1.0, k=KS, extra=None, roda=0.0, **kw):
        """a estrela do pedido, flutuando; o = lugar do meio dela"""
        o = np.asarray(o, float) + A(0, 0, 0.035 * math.sin(2.2 * s.T)); b = o - A(0, 0, 1.75 * k); a = s.ator("estrela", b, k, L=tuple(uni(uni((s.camera[0] - o) * A(1, 1, 0.4)) + A(-0.25, 0, 0.75))), luz=(1.06, 1.04, 0.98)); e = s.vida("estrela", ex(e), "estrela", 0.0, 0.22); Kb = E.estrela(a, e, pose(be), pose(bd), s.T, gira=roda, brilha=brilha, **kw)
        if extra:
            extra(a, None, Kb)
        a.fecha(giro(gira), b, k)
        if halo:
            s.brilho(o + s.dir * 0.30, 1.5 * k / KS * (1 + 0.05 * math.sin(5 * s.T)), "#FFD96A", 0.42 * halo)
        a.M, a.o_, a.k_ = giro(gira), b, k; return a

    def obj(s, nome, fun, o=(0, 0, 0), M=np.eye(3), k=KV, som=0.0, chao=0.0, **kw):
        """objeto solto: fun(B) desenha em volta de (0, 0, 0)"""
        a = s.ator(nome, o, k, **kw); fun(a); a.fecha(M, o, k)
        if som:
            s.so.append(PL.sombra((o[0], o[1], chao + 0.02), som, som * 0.8, 0.5 / (1 + 2.0 * max(0, o[2] - chao)))) if True else None
        return a

    # ---- luz, figuras e chuva
    def placa(s, img, p, w, h=None, rot=0.0, cor=(1, 1, 1), a=1.0, luz=False, M=None, soma=(0, 0, 0), por_cima=False, so_camera=True):
        """imagem virada para a câmera (ou presa à matriz M, no plano x, z olhando para -y)"""
        h = h or w; c = lin(cor) if isinstance(cor, str) else cor; m = np.eye(4)
        if M is None:
            r = math.radians(rot); x, y = s.lado * math.cos(r) + s.cima * math.sin(r), -s.lado * math.sin(r) + s.cima * math.cos(r); m[:3, 0], m[:3, 1], m[:3, 2] = x * w, y * h, -s.dir
        else:
            M = np.asarray(M, float); r = math.radians(rot); x, z = M @ A(math.cos(r), 0, math.sin(r)), M @ A(-math.sin(r), 0, math.cos(r)); m[:3, 0], m[:3, 1], m[:3, 2] = x * w, z * h, M @ A(0, -1, 0)
        m[:3, 3] = p; s.fi.append(dict(img=img if img in s.P.imgs else s.F.figura(img), M=m, tom=(*map(float, c), float(a)), soma=soma, luz=luz, por_cima=por_cima, so_camera=so_camera))

    def brilho(s, p, tam, cor="#FFFFFF", a=0.5, img="brilho", rot=0.0, **k):
        s.placa(img, p, tam, rot=rot, cor=cor, a=a, luz=True, **k)

    def faiscas(s, p, r, n=12, t=None, cor="#FFE27A", tam=0.12, seed=1, dura=1.0, sobe=0.3, a=1.0):
        """pontinhos de luz que nascem em volta de p; t = tempo desde o começo (some depois de dura)"""
        g = np.random.default_rng(seed); t = s.T if t is None else t
        for i in range(n):
            q0, v, d, z = g.random(), g.normal(0, 1, 3), 0.5 + 0.7 * g.random(), g.random(); u = (t - q0 * dura * 0.5) / d if dura < 50 else ((t / d + q0) % 1.0)
            if 0 < u < 1:
                b = math.sin(math.pi * u); s.placa("faisca", np.asarray(p, float) + uni(v) * r * (0.35 + 0.65 * u ** 0.5) * (0.5 + 0.5 * z) + A(0, 0, sobe * u), tam * (0.6 + 0.8 * z) * b, rot=40 * u + 90 * z, cor=cor, a=a * b, luz=True)

    def sombra(s, c, rx, ry=None, f=0.55, cor="#3A1B45", ang=0.0):
        s.so.append(PL.sombra(c, rx, ry or rx, f, cor, ang))

    def anel(s, c, r, larg, a, cor="#DCEBFF", m=18):
        """aro no chão (respingo)"""
        t = np.linspace(0, 2 * np.pi, m + 1); q = lambda R: np.stack([c[0] + R * np.cos(t), c[1] + R * np.sin(t), np.full(m + 1, c[2])], 1); i, e = q(max(0.0, r - larg)), q(r); V = np.empty((m * 6, 7), np.float32); V[:, 3:6] = lin(cor); V[:, 6] = a
        V[0::6, :3], V[1::6, :3], V[2::6, :3], V[3::6, :3], V[4::6, :3], V[5::6, :3] = i[:-1], e[:-1], e[1:], i[:-1], e[1:], i[1:]; s.so.append(V)

    def chuva(s, forca=1.0, para=None, solo=0.0, caixa=None, seed=5):
        """chuva perto da câmera; para = hora do episódio em que as gotas congelam no ar"""
        s.chuva_ = (forca, para); T = min(s.T, para) if para else s.T; g = np.random.default_rng(seed); n = int(46 * forca); c = s.camera[0] + s.dir * 4.2; x = c[0] + g.uniform(-5, 5, n); y = c[1] + g.uniform(-4.5, 4.5, n); f, d = g.random(n), g.uniform(0.32, 0.55, n)
        for i in range(n):                                       # respingos no chão
            u = (T / d[i] + f[i]) % 1.0; k = math.floor(T / d[i] + f[i]); X, Y = c[0] + ((x[i] - c[0] + k * 1.37) % 10) - 5, c[1] + ((y[i] - c[1] + k * 2.11) % 9) - 4.5
            if caixa and not (caixa[0] < X < caixa[1] and caixa[2] < Y < caixa[3]):
                continue
            s.anel((X, Y, solo + 0.022), 0.02 + 0.10 * u, 0.012, 0.55 * (1 - u) * min(1, forca))

    def _chuva(s, im):
        forca, para = s.chuva_; T = min(s.T, para) if para else s.T; g = np.random.default_rng(11); n = int(620 * forca); R = 4.6; v = A(0.9, 0.35, -8.6); q0 = g.random((n, 3)); p = q0 * A(2 * R, 2 * R, 7.0) + v * T; b = s.camera[0] + s.dir * 2.6 + A(0, 0, 0.2) - A(R, R, 3.5); p = (p - b) % A(2 * R, 2 * R, 7.0) + b; h = lambda P_: np.concatenate([P_, np.ones((len(P_), 1))], 1) @ s.P.VP.T; W, H = s.P.W, s.P.H
        L = 0.030 if not para or s.T < para else 0.030 * max(0.10, 1 - (s.T - para) * 6); a, c = h(p), h(p - v * L); ok = (a[:, 3] > 0.45) & (c[:, 3] > 0.45); a, c = a[ok], c[ok]; z = a[:, 3]; xy = lambda q: np.stack([(q[:, 0] / q[:, 3] * 0.5 + 0.5) * W, (0.5 - q[:, 1] / q[:, 3] * 0.5) * H], 1); a, c = xy(a), xy(c); m = np.zeros((H, W), np.uint8); E_ = W / 1920
        for (x0, y0), (x1, y1), d in zip(a, c, z):
            if -50 < x0 < W + 50 and -200 < y0 < H + 200:
                k = 1 / d; cv2.line(m, (int(x0 * 8), int(y0 * 8)), (int(x1 * 8), int(y1 * 8)), int(min(255, 60 + 95 * min(1, k * 1.3))), max(1, int(round(3.2 * k * E_ + 0.4))), cv2.LINE_AA, 3)
        if para and s.T > para:                                  # gotinhas paradas no ar
            f_ = min(1, (s.T - para) * 5)
            for (x0, y0), d in zip(a, z):
                if 0 < x0 < W and 0 < y0 < H:
                    cv2.circle(m, (int(x0 * 8), int(y0 * 8)), int(8 * max(1.0, 7.5 / d * E_)), int(230 * f_), -1, cv2.LINE_AA, 3)
        k = m[..., None].astype(np.float32) * (0.62 / 255); im[...] = im + (np.array([225, 236, 255], np.float32) - im) * k

    # ---- depois do desenho
    def tela(s, p):
        """ponto do mundo -> pontos da tela"""
        q = s.P.VP @ A(*p, 1.0); return (q[0] / q[3] * 0.5 + 0.5) * s.P.W, (0.5 - q[1] / q[3] * 0.5) * s.P.H

    def letra(s, img, x=0.5, y=0.5, esc=1.0, a=1.0, rot=0.0):
        """imagem pronta (texto, relógio) por cima do quadro; x, y de 0 a 1; esc = 1 no tamanho feito para 1920"""
        if a > 0.003 and esc > 0.01:
            s.po.append(lambda im: _cola(im, s._img2(img), x * s.P.W, y * s.P.H, esc * s.P.W / 1920, a, rot))

    def _img2(s, n):
        if n not in s.F.img2:
            i = cv2.imread(os.path.join(FIG, n + ".png"), cv2.IMREAD_UNCHANGED)[..., [2, 1, 0, 3]].astype(np.float32); i[..., :3] *= i[..., 3:] / 255; s.F.img2[n] = i
        return s.F.img2[n]

    def abertura(s, cena, t, zoom=1.0, x=0.5, y=0.5):
        """usa um quadro já pronto da abertura (prévia aprovada) no lugar do desenho"""
        d = os.path.join(RAIZ, "build", "pov", "final4", cena); n = min(len(os.listdir(d)) - 1, max(0, int(t * FPS + 0.5))); im = cv2.imread(os.path.join(d, "%04d.png" % n))[..., ::-1]; H, W = im.shape[:2]; w, h = W / zoom, H / zoom; x0, y0 = (W - w) * x, (H - h) * y; M = np.array([[s.P.W / w, 0, -x0 * s.P.W / w], [0, s.P.H / h, -y0 * s.P.H / h]], np.float32); s.base = cv2.warpAffine(im, M, (s.P.W, s.P.H), flags=cv2.INTER_LINEAR if zoom * s.P.W / W > 0.99 else cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)

    def clarao(s, a, cor=(255, 255, 255)):
        if a > 0.003:
            s.po.append(lambda im: im.__iadd__((np.array(cor, np.float32) - im) * float(min(1, a))))

    def escuro(s, a, cor=(0, 0, 0)):
        s.clarao(a, cor)

    def iris(s, r, x=0.5, y=0.5, cor=(20, 12, 46)):
        """círculo que fecha (r em fração da largura)"""
        def f(im):
            H, W = im.shape[:2]; m = np.zeros((H, W), np.float32); cv2.circle(m, (int(x * W * 8), int(y * H * 8)), int(max(0, r) * W * 8), 1.0, -1, cv2.LINE_AA, 3); im[...] = im * m[..., None] + np.array(cor, np.float32) * (1 - m[..., None])
        if r < 1.2:
            s.po.append(f)

    def linhas(s, a, x=0.5, y=0.5, n=46, dentro=0.42, cor=(255, 255, 255), seed=0):
        """riscos de velocidade saindo do ponto (x, y)"""
        def f(im):
            H, W = im.shape[:2]; m = np.zeros((H, W), np.float32); g = np.random.default_rng(seed + s.n // 2)
            for i in range(n):
                t = (i + g.random()) * 2 * math.pi / n; r0 = W * (dentro + 0.16 * g.random()); w = 0.004 + 0.010 * g.random(); p = [(x * W + math.cos(q) * r, y * H + math.sin(q) * r) for q, r in ((t, r0), (t - w, W * 1.2), (t + w, W * 1.2))]; cv2.fillPoly(m, [np.round(np.array(p) * 8).astype(np.int32)], 1.0, cv2.LINE_AA, 3)
            im[...] = im + (np.array(cor, np.float32) - im) * (m[..., None] * a)
        if a > 0.003:
            s.po.append(f)

    def fim(s):
        P = s.P; sol = {k: PL.matriz((0, 0, -50), k=1e-4) for k in SOME.get(s.cen, ())}; sol.update(s.sol); im = s.base if s.base is not None else P.quadro(s.cen, s.camera, s.at, sol, s.so, s.fi, **{"luz_soltas": SOLTA.get(s.cen, (1, 1, 1)), **s.kw}).astype(np.float32)
        if s.base is None:
            x = im / 255; p = cv2.resize(x, None, fx=0.25, fy=0.25, interpolation=cv2.INTER_AREA); y = p @ np.array([0.299, 0.587, 0.114], np.float32); br = p * np.clip((y - 0.72) / 0.28, 0, 1)[..., None] ** 1.5; br = cv2.GaussianBlur(br, (0, 0), 14 * P.W / 1920); br = cv2.resize(br, (P.W, P.H), interpolation=cv2.INTER_LINEAR); x = 1 - (1 - x) * (1 - br * 0.16); x = x * s.F.vin * 255
        else:
            x = im.astype(np.float32)
        if s.chuva_:
            s._chuva(x)
        for f in s.po:
            f(x)
        return (np.clip(x, 0, 255) + 0.5).astype(np.uint8)


def _cola(im, g, cx, cy, k, a, rot):
    """cola uma imagem (cor já multiplicada pela transparência) girada e no tamanho certo"""
    h, w = g.shape[:2]; r = math.radians(rot); c, d = k * math.cos(r), k * math.sin(r); M = np.array([[c, -d, cx - c * w / 2 + d * h / 2], [d, c, cy - d * w / 2 - c * h / 2]], np.float32); R = math.hypot(w, h) * k / 2 + 3; H, W = im.shape[:2]; x0, x1, y0, y1 = int(max(0, cx - R)), int(min(W, cx + R)), int(max(0, cy - R)), int(min(H, cy + R))
    if x1 <= x0 or y1 <= y0:
        return
    M[0, 2] -= x0; M[1, 2] -= y0; q = cv2.warpAffine(g, M, (x1 - x0, y1 - y0), flags=cv2.INTER_AREA if k < 0.6 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0)); z = im[y0:y1, x0:x1]; z[...] = z * (1 - q[..., 3:] / 255 * a) + q[..., :3] * a


# ---------------------------------------------------------------- sentar
def sentado(h, k, abre=0.42, frente=1.04, bal=0.0):
    """altura do corpo e pernas de quem senta num assento de altura h (metros), com os pés no chão"""
    z = h - 1.33 * k; return z, tuple(dict(j=(s * abre, -frente, 1.60), p=(s * (abre + 0.02), -frente - 0.06 - bal * (0.35 if s > 0 else -0.35), -z / k + abs(bal) * 0.12), a=14 * abs(bal)) for s in (-1, 1))


def no_chao(k, abre=0.50, dobra=0.42, frente=1.80):
    """sentado no chão, de pernas esticadas: altura e pernas"""
    z = -1.30 * k; return z, tuple(dict(j=(s * (abre - 0.02), -frente * 0.52, 1.60 + dobra), p=(s * abre, -frente, 1.30), a=52, g=14 * s) for s in (-1, 1))


# ---------------------------------------------------------------- andar e correr
def caminho(t, *q):
    """anda pelos pontos ((hora, (x, y)), ...); devolve posição, rumo, distância andada e velocidade"""
    p = lambda z: K(z, *q, reto=True); a = p(t); L = d = 0.0; g = None
    for (t0, a0), (t1, b0) in zip(q, q[1:]):
        d = float(np.hypot(*(np.subtract(b0, a0)))); u = min(1, max(0, (t - t0) / (t1 - t0))); L += d * u
        if d > 1e-6 and (g is None or t >= t0 - 0.10):
            r = rumo(a0, b0); w = 1.0 if g is None else min(1, max(0, (t - t0 + 0.10) / 0.20)); g = r if g is None else g + ((r - g + 180) % 360 - 180) * w
    v = float(np.hypot(*(p(t + 0.02) - p(t - 0.02)))) / 0.04; return a, g or 0.0, L, v


def passos(L, k=KV, a=0.52, h=0.26):
    """pernas de quem anda depois de L metros (o pé fica preso no chão)"""
    return anda(-L / (2 * a * k) * math.pi, a, h)


def fase_corre(L, k=KV):
    return -L / (2 * 0.86 * k * 1.35) * math.pi


def corrida(L, k=KV):
    """pernas, braço esquerdo, braço direito e pulinho de quem corre depois de L metros"""
    f = fase_corre(L, k); b = corre_bracos(f); return dict(pernas=corre_pernas(f), be=b[0], bd=b[1], sobe=0.17 * abs(math.cos(f + 0.4)))


def bracos_andar(L, k=KV, a=0.52, b=0.34):
    f = -L / (2 * a * k) * math.pi; c = b * math.cos(f); return mv("solto", (0, -c, 0.06 * abs(c)), (0, -c * 0.45, 0)), mv("solto", (0, c, 0.06 * abs(c)), (0, c * 0.45, 0))
