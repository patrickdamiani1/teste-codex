"""Descobre sozinho a hora de cada acontecimento das cenas do EP09, para o som cair no quadro certo: roda as cenas sem desenhar nada e anota o que acontece.

  python tools/eventos9.py [plano ...]    (ambiente bpy)  -> build/ep9/eventos.json  {plano: [[segundos dentro do plano, tipo, detalhe, lado (-1 a 1), distância], ...]}
"""
import glob, importlib, json, math, os, sys
os.environ.setdefault("LP_NUM_THREADS", "1")
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(AQUI); sys.path.insert(0, os.path.join(RAIZ, "blender"))
import numpy as np
import base9 as Z
D = Z.D; A = Z.A; VAI = {}; POSES = {}; EV = []; ANT = {}; DET = {}


class Cab:
    M = np.eye(3); c = A(0, 0, 4.4)


class Falso:
    """faz de conta que é um ator: aceita qualquer desenho e não faz conta nenhuma"""
    def __init__(s, nome="x", o=(0, 0, 0), k=0.28, M=np.eye(3)):
        s.nome, s.o_, s.k_, s.M, s.K, s.tb, s.ppu, s.alfas = nome, np.asarray(o, float), k, M, Cab(), {i: np.zeros((8, 3)) for i in range(8)}, 50.0, {}

    def __getattr__(s, n):
        if n.startswith("__"):
            raise AttributeError(n)
        return lambda *a, **k: None


class Palco:
    W, H = 1920, 1080; imgs = {}; VP = np.eye(4); cen = {}

    def __getattr__(s, n):
        if n.startswith("__"):
            raise AttributeError(n)
        return lambda *a, **k: None


class Filme:
    P = Palco(); at = {}; multi = {}; img2 = {}; vin = 1.0

    def figura(s, n):
        return n


def onde(s, p):
    try:
        x, _ = s.tela(p); d = float(np.linalg.norm(np.asarray(p, float) - s.camera[0])); return round(max(-1, min(1, (x / 1920 - 0.5) * 2)), 2), round(d, 1)
    except Exception:
        return 0.0, 5.0


def anota(s, tipo, det, t, p=None):
    """t = tempo desde que começou; anota quando passa de zero"""
    k = (tipo, det); v = ANT.get(k); ANT[k] = t
    if t > 0 and (v is None and t < 0.12 or v is not None and v <= 0) or (v is not None and t > 0 and t < v - 0.2):
        EV.append([round(max(0, s.t - t), 2), tipo, det, *(onde(s, p) if p is not None else (0.0, 5.0))])


class Q(Z.Quadro9b):
    def ator(s, nome, o=(0, 0, 0), k=0.28, *a, **q):
        return Falso(nome, o, k)

    def pessoa(s, nome, o, gira=0.0, *a, k=None, sobe=0.0, chao=None, **q):
        fi = D.E.FICHAS.get(q.get("ficha") or nome); k = k or (Z.KV if nome.startswith("voce") else Z.KC if fi and fi["tipo"] == "crianca" else Z.KA); o = np.asarray(o, float); f = Falso(nome, o, k, Z.giro(gira)); z = sobe * k
        c = ("pulo", nome); v = ANT.get(c, 0.0); ANT[c] = z
        if v > 0.02 and z <= 0.02:
            EV.append([round(s.t, 2), "pisa", nome, *onde(s, o)])
        L = DET.setdefault((s.pl["id"], nome), []); L.append((round(s.t, 2), *np.round(o, 2))); ex = q.get("extra")
        if ex and nome.startswith("voce"):
            pass
        return f

    def otavio(s, o=Z.POLVO, gira=0.0, e="sorri", k=Z.KO, **q):
        return Falso("otavio", o, k, Z.giro(gira))

    def bicho(s, tipo, o, gira=0.0, *a, **q):
        return Falso(tipo, o, 0.2, Z.giro(gira))

    def figurante(s, nome, ficha, o, gira, *a, **q):
        return Falso(nome, o, 0.25, Z.giro(gira))

    def aquario(s, o, gira, e, be="solto", bd="solto", nivel=12, racha=0, beto=None, some=False, **kw):
        a = s.ele(o, gira, e, be, bd, **{k: v for k, v in kw.items() if k != "extra"}); s.aq, s.aqR = a.o_ + a.k_ * A(0, 0, 4.5), 1.42 * a.k_; r = ANT.get("racha", 0); ANT["racha"] = racha
        if racha > r:
            EV.append([round(s.t, 2), "racha", str(racha), *onde(s, s.aq)])
        return a

    def obj(s, nome, fun, o=(0, 0, 0), M=np.eye(3), k=0.28, **q):
        L = DET.setdefault((s.pl["id"], "obj " + nome), []); L.append((round(s.t, 2), *np.round(np.asarray(o, float), 2))); return Falso(nome, o, k, M)

    def mundo(s, nome, fun, *a, **k):
        return Falso(nome)

    def placa(s, *a, **k):
        pass

    def grito(s, img, p, t, *a, **k):
        anota(s, "grito", img, t, p)

    def letreiro(s, img, t, *a, **k):
        anota(s, "letreiro", img, t)

    def faiscas(s, p, r, n=12, t=None, *a, **k):
        if t is not None:
            anota(s, "faiscas", "", t, p)

    def papelinhos(s, p, t, *a, **k):
        anota(s, "papel", "", t, p)

    def jato(s, nasce, t, n, dura, seed=1, *a, **k):
        try:
            p = nasce(0.0)
        except Exception:
            p = None
        anota(s, "jato", f"n{n} d{dura:.2f} s{seed}", t, p)

    def clarao(s, a, *b, **k):
        anota(s, "clarao", "", a - 0.15)

    def linhas(s, a, *b, **k):
        anota(s, "linhas", "", a - 0.05)

    def anel(s, c, r, *a, **k):
        pass

    def volta(s, *a, **k):
        pass

    def raios(s, *a, **k):
        pass

    def plancton(s, *a, **k):
        pass

    def cardume(s, *a, **k):
        pass

    def tinta(s, *a, **k):
        pass

    def chuva(s, *a, **k):
        pass

    def fim(s):
        return None


def main(L):
    [importlib.import_module(os.path.splitext(os.path.basename(f))[0]) for f in sorted(glob.glob(os.path.join(RAIZ, "blender", "cenas9_*.py")))]
    # respingos: vale para todas as cenas que importaram a função
    velho = Z.respinga; Q_ = {}

    def troca(nome, fun):
        v = getattr(Z, nome, None) or getattr(D, nome, None)
        for m in list(sys.modules.values()):
            if v is not None and getattr(m, nome, None) is v:
                setattr(m, nome, fun(v))

    def f_lanca(v):
        def g(t, a, b, d, alto=1.2):
            s = Q_["s"]; p0 = tuple(np.round(np.asarray(a, float), 1)); anota(s, "voa", f"d{d:.2f}", t, a); anota(s, "cai", f"d{d:.2f}", t - d, b); return v(t, a, b, d, alto)
        return g

    def f_pulso(v):
        def g(t, t0, d):
            s = Q_["s"]
            if d <= 0.7:
                anota(s, "pulso", f"{t0:.2f}/{d:.2f}", t - t0)
            return v(t, t0, d)
        return g

    def f_passo(v, k_):
        def g(L, k=0.28, *a, **q):
            s = Q_["s"]; f = math.floor(L / (k_ * k)); c = ("L", v.__name__, round(k, 3)); u = ANT.get(c); ANT[c] = f
            if u is not None and f != u:
                EV.append([round(s.t, 2), "passo", v.__name__, 0.0, 5.0])
            return v(L, k, *a, **q)
        return g

    def f_pe(v):
        def g(t, vv=2.6, h=0.34):
            r = v(t, vv, h); s = Q_["s"]; f = math.floor(t * vv); u = ANT.get("pe"); ANT["pe"] = f
            if u is not None and f != u:
                EV.append([round(s.t, 2), "pulinho", "", 0.0, 5.0])
            return r
        return g

    def f_soco(v):
        def g(s, tl, ti, tc, *a, **k):
            anota(s, "soco", "like", s.t - tl); anota(s, "soco", "inscrever", s.t - ti); return v(s, tl, ti, tc, *a, **k)
        return g
    import inspect, itertools, linecache, re

    def onde_foi():
        """nome da variável (ou pedaço de texto) logo antes da conta, na linha da cena"""
        f = sys._getframe(2); c = f.f_code
        if "cenas9" not in c.co_filename:
            return None
        l, _, a, _ = next(itertools.islice(c.co_positions(), f.f_lasti // 2, None)); x = linecache.getline(c.co_filename, l).encode()[:a].decode(errors="ignore"); m = re.search(r"([A-Za-z_][A-Za-z_0-9]*)\s*=\s*[^;=]{0,40}$", x); return m.group(1) if m else re.sub(r"\s+", " ", x[-22:])

    def f_vai(v):
        def g(t, a, b):
            n = onde_foi(); s = Q_["s"]
            if n and np.ndim(t) == 0 and np.ndim(a) == 0 and abs(float(t) - s.t) < 1e-6 and -0.3 < b - a < 1.6 and 0 <= a < s.d:
                VAI.setdefault(s.pl["id"], {}).setdefault((round(float(a), 2), round(float(b), 2)), n)
            return v(t, a, b)
        return g

    def f_k(v, letra):
        def g(t, *q):
            s = Q_["s"]
            if "cenas9" in sys._getframe(1).f_code.co_filename and abs(float(t) - s.t) < 1e-6:
                nome = lambda x: x if isinstance(x, str) else (x[0] if isinstance(x, tuple) and isinstance(x[0], str) else "*"); POSES.setdefault(s.pl["id"], {}).setdefault(letra + " " + ">".join(f"{float(z[0]):.1f}{nome(z[1])}" for z in q if float(z[0]) < s.d), 1)
            return v(t, *q)
        return g
    troca("vai", f_vai); troca("kb", lambda v: f_k(v, "b")); troca("ke", lambda v: f_k(v, "e")); troca("lanca", f_lanca); troca("pulso", f_pulso); troca("corrida", lambda v: f_passo(v, 0.86 * 1.35)); troca("bracos_andar", lambda v: f_passo(v, 1.04)); troca("pula_num_pe", f_pe); troca("soco9", f_soco)

    def respinga(s, q, u, k=1.0, forca=1.0, *a, **kw):
        anota(s, "respinga", f"k{k:.2f} f{forca:.1f} ({q[0]:.1f},{q[1]:.1f})", u, (q[0], q[1], 0))
    for m in list(sys.modules.values()):
        if getattr(m, "respinga", None) is velho:
            m.respinga = respinga
    F = Filme(); saida = {}; erros = {}
    for n in L or list(D.PLANO):
        p = D.PLANO[n]; EV.clear(); ANT.clear()
        if n not in D.CENA:
            continue
        for q in range(p["q0"], p["q1"]):
            c = Q(F, p, q); Q_["s"] = c
            try:
                D.CENA[n](c)
            except Exception as x:
                import traceback; l = traceback.extract_tb(x.__traceback__)[-1]; erros.setdefault(n, f"{repr(x)[:120]} {os.path.basename(l.filename)}:{l.lineno} {l.name}")
        vistos = set(); saida[n] = [list(e) for e in EV if not ((round(e[0], 1), e[1], e[2]) in vistos or vistos.add((round(e[0], 1), e[1], e[2])))]
    a = os.path.join(RAIZ, "build", "ep9", "eventos.json"); json.dump(saida, open(a, "w")); print("erros:", erros)
    for n in saida:
        print(n, "| " + " ".join(f"{b}[{a[0]:.2f}-{a[1]:.2f}]" for a, b in sorted(VAI.get(n, {}).items())) if n in VAI else "", "| " + "; ".join(POSES.get(n, {})) if n in POSES else "")


if __name__ == "__main__":
    main(sys.argv[1:])
