"""Som do EP08 completo: vozes, efeitos de verdade, o ar de cada lugar, passarinhos e a música, tudo no quadro certo.

Uso: python3 tools/som8.py [voz] [efeitos] [lugares] [musica] [mistura] [sem_voz]        (sem nada = tudo)
  cada parte fica guardada em build/ep8/som/*.npy; "mistura" junta tudo nos volumes da prévia aprovada -> build/ep8/som/final.wav
"""
import sys, os, json, math, wave, hashlib
import numpy as np
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "src")); os.environ.setdefault("VOZ_DIR", os.path.join(ROOT, "build", "voz_ep08_abre"))
import ep8_linha as LI, ep8_tempos as AB, audio, trilha3d, trilha8
SR = 48000; SOM = os.path.join(ROOT, "build", "ep8", "som"); os.makedirs(SOM, exist_ok=True)
PL, F = LI.linha(); Q = {p["id"]: p for p in PL}; TOTAL = PL[-1]["q1"] / 30; N = int(round(TOTAL * SR))
T = lambda p, d=0.0: Q[p]["q0"] / 30 + d                         # hora do vídeo: d segundos depois do começo do plano
D = lambda p: (Q[p]["q1"] - Q[p]["q0"]) / 30
W = lambda c, w, n=0: F[c][0] + LI.palavra(c, w, n)              # começo de uma palavra
E = lambda c: F[c][1]                                            # fim de uma fala
A8 = lambda c, d=0.0: AB.INICIO[c] + d                           # abertura (0 a 22 s)


def le(f):
    with wave.open(f) as w:
        return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768


def poe(y, t, x, g=1.0, pan=0.0):
    i = int(round(t * SR)); a = max(0, -i); i = max(0, i); x = x[a:a + max(0, len(y) - i)]
    if y.ndim == 1:
        y[i:i + len(x)] += x * g
    else:
        y[i:i + len(x), 0] += x * g * (1 - pan) * 0.8; y[i:i + len(x), 1] += x * g * (1 + pan) * 0.8


# ================================================================ vozes
FORTE = {"maesoueu": -2.5, "aindaestou": -1.8, "desculpa": -1.2, "doi": -1.0, "musica": -1.2, "perdoa": -1.2, "lembrou": -1.0, "seunome": -0.5, "psiu": -2.0, "pedido": -1.5, "balanco": -0.8, "lembrademim": -1.0, "todomundo": -1.0,
         "socorro": 1.0, "ajuda": 1.0, "melhor": 1.0, "meufilho": 1.0, "corre": 0.8, "consegui": 1.0, "barrigada": 1.0, "comprar": 0.8, "nao": 1.0, "nadanao": 0.8, "cancelar": 0.8}


def voz():
    """todas as falas no lugar, com o mesmo volume da prévia; a emoção pode ser um pouco mais baixinha ou mais forte"""
    from voices import Line
    y = np.zeros(N, np.float32); ab = [(A8(c, t0), Line(q, t).data) for c, t0, q, t in AB.FALAS]
    for t, x in ab:
        poe(y, t, x)
    V = trilha3d.forca(y[:22 * SR]); R = []
    for c, (a, b) in F.items():
        x = le(os.path.join(LI.VOZ, c + ".wav")); L = trilha3d.forca(np.concatenate([x, np.zeros(SR // 5, np.float32)])); alvo = V + FORTE.get(c, 0.0); g = float(np.clip(0.85 * (alvo - L), -7, 7)); p = np.abs(x).max() * 10 ** (g / 20)
        if p > 0.95:
            g -= 20 * math.log10(p / 0.95)
        poe(y, a, x, 10 ** (g / 20)); R.append((c, round(L, 1), round(g, 1)))
    np.save(SOM + "/voz.npy", y); l = np.array([r[1] for r in R]); print(f"voz: abertura {V:.1f} LUFS; falas de {l.min():.1f} a {l.max():.1f} (mediana {np.median(l):.1f}); todas juntas agora {forca(y):.1f}")
    print("   mais mexidas:", sorted(R, key=lambda r: -abs(r[2]))[:10])


# ================================================================ sons feitos aqui (o que não achamos gravado)
_t = lambda d: np.arange(int(d * SR)) / SR


def faixa(n, f0, f1, seed=0):
    X = np.fft.rfft(np.random.default_rng(seed).standard_normal(n)); f = np.fft.rfftfreq(n, 1 / SR); X *= np.exp(-0.5 * (np.log((f + 1) / math.sqrt(f0 * f1)) / math.log(f1 / f0) * 2.2) ** 2); x = np.fft.irfft(X, n); return x / np.abs(x).max()


def vento_que_passa(d, f0, f1, seed=1, meio=0.5):
    """um 'fuuu' macio cujo som vai de f0 até f1: a estrela voando, a lembrança chegando"""
    n = int(d * SR); u = np.arange(n) / n; y = np.zeros(n)
    for k in range(6):
        q = k / 5; c = f0 * (f1 / f0) ** q; y += faixa(n, c * 0.72, c * 1.38, seed + k) * np.exp(-0.5 * ((u - q) / 0.17) ** 2)
    e = np.where(u < meio, np.sin(np.pi / 2 * u / meio) ** 2, np.cos(np.pi / 2 * (u - meio) / (1 - meio)) ** 2); return (y * e * 0.7).astype(np.float32)


def assobio(notas):
    """assobio de gente: quase um apito só, com ar junto e a nota escorregando; notas = [(hora, nota MIDI, duração)]"""
    d = max(t + q for t, m, q in notas) + 0.55; n = int(d * SR); y = np.zeros(n); r = np.random.default_rng(12)
    for t0, m, q in notas:
        k = int(q * SR); t = np.arange(k) / SR; f = 440 * 2 ** ((m - 69) / 12) * (1 - 0.13 * np.exp(-t / 0.035)) * (1 + 0.006 * np.sin(2 * np.pi * 5.6 * t) * np.clip(t / 0.15, 0, 1)) * (1 - 0.05 * np.clip((t - q + 0.09) / 0.09, 0, 1)); ph = 2 * np.pi * np.cumsum(f) / SR
        a = np.clip(t / 0.030, 0, 1) ** 1.5 * np.clip((q - t) / 0.07, 0, 1); tr = np.interp(t, np.arange(0, q + 0.03, 0.02), 1 + 0.10 * r.standard_normal(len(np.arange(0, q + 0.03, 0.02)))); i = int(t0 * SR)
        y[i:i + k] += (np.sin(ph) + 0.035 * np.sin(2 * ph)) * a * tr * 0.55 + faixa(k, f.mean() * 0.8, f.mean() * 1.3, int(m)) * a * 0.10
    k = int(0.5 * SR); ec = r.standard_normal(k) * np.exp(-np.arange(k) / SR * 6.9 / 0.5); ec[:int(0.02 * SR)] = 0; ec /= np.sqrt((ec ** 2).sum()); M = n + k; e2 = np.fft.irfft(np.fft.rfft(y, M) * np.fft.rfft(ec, M), M)[:n]; return audio.lp_fast((y + 0.22 * e2).astype(np.float32), 3200)


def barriga(d=1.15, seed=3):
    """barriga roncando de fome"""
    n = int(d * SR); t = np.arange(n) / SR; r = np.random.default_rng(seed); y = np.zeros(n)
    for k in range(9):
        c = d * (0.08 + 0.84 * k / 8) + r.normal(0, 0.03); w = 0.05 + 0.06 * r.random(); f = 85 + 95 * r.random(); g = 0.5 + 0.5 * r.random(); u = t - c; e = np.exp(-0.5 * (u / w) ** 2); ph = 2 * np.pi * (f * u + (40 + 80 * r.random()) * u ** 2); y += g * e * (np.sin(ph) + 0.55 * np.sin(2.02 * ph + 1) + 0.25 * np.sin(3.1 * ph))
    return ((y * (0.75 + 0.25 * np.sin(2 * np.pi * 17 * t)) + 0.25 * audio.lp_fast(faixa(n, 90, 320, seed), 500) * np.sin(np.pi * t / d)) * 0.42).astype(np.float32)


def beijo():
    """smack!"""
    t = _t(0.20); x = faixa(len(t), 1100, 2600, 9) * np.clip(t / 0.10, 0, 1) ** 2 * (t < 0.115) * 0.35; q = np.clip(t - 0.115, 0, None); x += (t >= 0.115) * np.sin(2 * np.pi * (900 * q - 2600 * q * q)) * np.exp(-q / 0.012) * 0.7 + (t >= 0.115) * faixa(len(t), 1200, 3000, 10) * np.exp(-q / 0.010) * 0.5; return x.astype(np.float32)


def acorde(notas, passo, inst="harpa", dur=1.8, g=1.0):
    """algumas notas de verdade, para efeitos com música dentro"""
    y = np.zeros(int((passo * len(notas) + dur + 0.9) * SR), np.float32)
    for k, m in enumerate(notas):
        poe(y, k * passo, trilha3d.nota(inst, m, dur) * g)
    return y


def dourado(forte=1.0):
    """um pedacinho dele volta: harpa subindo, uma nota longa que cresce e um ar quente. Nada de sininho"""
    y = acorde((50, 57, 62, 66, 69, 74, 78), 0.075, "harpa", 2.0, 0.85); v = trilha3d.nota("viola", 69, 2.0) * 0.55 + trilha3d.nota("viola", 62, 2.0) * 0.55; k = min(len(v), len(y)); y[:k] += v[:k]; a = vento_que_passa(1.5, 420, 1900, 31, 0.6) * 0.20; y[:len(a)] += a; return (y * forte).astype(np.float32)


def coracao():
    n = int(0.62 * SR); x = np.zeros(n)
    for a, g in ((0.0, 1.0), (0.23, 0.72)):
        i = int(a * SR); t = np.arange(n - i) / SR; x[i:] += g * np.sin(2 * np.pi * (46 * t + 26 * 0.03 * (1 - np.exp(-t / 0.03)))) * np.exp(-t / 0.075) * np.minimum(1, t / 0.004)
    return (x * 0.9).astype(np.float32)


def some():
    """um desenho desaparece: um sopro para dentro"""
    x = vento_que_passa(0.42, 1900, 500, 17, 0.72); return x * 0.9


def grave(d=1.6, f=52):
    t = _t(d); return (np.sin(2 * np.pi * (f * t + 9 * 0.08 * (1 - np.exp(-t / 0.08)))) * np.exp(-t / (d * 0.28)) * np.minimum(1, t / 0.006) * np.clip((d - t) / (0.45 * d), 0, 1) * 0.8).astype(np.float32)


def rebobina():
    """a fita voltando: o próprio som da abertura, de trás para a frente e bem rápido"""
    v = np.load(SOM + "/voz.npy")[int(8 * SR):int(21.5 * SR)][::-1]; n = int(1.06 * SR); u = np.linspace(0, 1, n); k = np.interp(np.cumsum(0.5 + np.sin(np.pi * u)), [0, np.sum(0.5 + np.sin(np.pi * u))], [0, len(v) - 1]); x = np.interp(k, np.arange(len(v)), v)
    x = audio.lp_fast(x.astype(np.float32), 2600); x = x / (np.abs(x).max() + 1e-9) * 0.5 + vento_que_passa(1.06, 1500, 380, 8)[:n] * 0.5; x[-SR // 25:] *= np.linspace(1, 0, SR // 25); return x.astype(np.float32)


CRIA = dict(coracao=coracao, beijo=beijo, some=some, dourado=dourado, barriga=barriga, barriga2=lambda: barriga(1.0, 7), grave=grave, rebobina=rebobina,
            estrela_vem=lambda: vento_que_passa(0.75, 1500, 420, 3, 0.75), estrela_vai=lambda: vento_que_passa(0.95, 420, 1700, 5, 0.35), cadente=lambda: vento_que_passa(1.35, 1700, 520, 11, 0.45), lembra=lambda: vento_que_passa(0.60, 420, 1500, 21, 0.75),
            pronto=lambda: acorde((67, 71, 74), 0.05, "harpa", 0.8, 0.8), assobio1=lambda: assobio([(0, 90, .32), (.40, 88, .42)]), assobio2=lambda: assobio([(0, 90, .32), (.40, 86, .60)]), assobio_fraco=lambda: assobio([(0, 88, .5)]),
            sopro_dentro=lambda: vento_que_passa(0.5, 300, 1500, 41, 0.92))
_G = {}


def som(nome):
    if nome not in _G:
        if nome.startswith("riso_"):
            _G[nome] = le(os.path.join(ROOT, "build", "voz_ep03", "risos", nome[5:] + ".wav"))
        elif nome in CRIA:
            _G[nome] = CRIA[nome]()
        else:
            _G[nome] = audio.get_sfx(nome)
    return _G[nome]


# ================================================================ efeitos, plano por plano
EV = []; _pr = np.random.default_rng(5)


def e(t, nome, g, pan=0.0, lp=None, ate=None, tom=0.0, de=0.0, sobe=0.0):
    """t em segundos do vídeo; lp = abafa; ate = corta (macio) nessa hora; tom = semitons; de = começa depois do começo do som; sobe = entrada macia"""
    EV.append((t, nome, g, pan, lp, ate, tom, de, sobe))


_ult = {}


def passos(p, a, b, passo, g=0.40, tipo="tenis", x0=0.0, x1=None, cresce=1.0):
    """passos de a até b dentro do plano p, sem repetir o mesmo som duas vezes seguidas"""
    k = {"tenis": 7, "poca": 6, "chinelo": 4}[tipo]; t = a; n = max(1, int((b - a) / passo + 0.5))
    for i in range(n):
        j = int(_pr.integers(1, k + 1)); j = j % k + 1 if j == _ult.get(tipo) else j; _ult[tipo] = j; q = i / max(1, n - 1); x = x0 + ((x1 if x1 is not None else x0) - x0) * q
        e(T(p, t), f"{tipo}{j}", g * (1 + (cresce - 1) * q) * float(_pr.uniform(0.86, 1.08)), x, tom=float(_pr.uniform(-0.7, 0.7))); t += passo * float(_pr.uniform(0.97, 1.03))
        if tipo == "poca" and i % 2 == 0:
            e(T(p, t - passo), f"tenis{j % 7 + 1}", g * 0.55, x)


def soco(p, fala):
    """o personagem principal batendo no LIKE e no INSCREVER-SE"""
    a, b, c = W(fala, "like") + .10, W(fala, "inscreve") + .12, W(fala, "comenta") + .1
    for t, s, x in ((a, "soco_mao1", -.30), (b, "soco_mao2", .30)):
        e(t - .20, "zunido1", .34, x); e(t - .015, s, 1.70, x * .6); e(t - .005, "baque3", .95, x * .6); e(t + .05, "estalo", .40, x)
    e(c - .02, "estalo", .50); e(b + .30, "torcida", .10, ate=b + 2.2, sobe=.3)


def tabela():
    # ------------------------------------------------ abertura: a mesma da prévia aprovada
    import previa_ep08 as pv
    for f in (pv.dedo_no_vidro, pv.sopro, pv.longe):
        CRIA[f.__name__] = f
    CRIA["longe2"] = lambda: pv.longe("chinelo4")
    for c, t, n, g in pv.SONS:
        e(A8(c, t), n, g, math.sin(sum(map(ord, n)) + t) * 0.12)
    # ------------------------------------------------ gancho e título
    e(T("g1", -.06), "macaneta", .50, .15); e(T("g1", .33), "baque2", .30, .30); passos("g1", .10, 1.45, .2212, .92); e(T("g1", 1.50), "tenis_chia", .13); e(T("g1", 1.80), "folego1", .26); e(T("g1", 2.10), "pano_real", .20, -.2); e(T("g1", 2.72), "folego2", .24); e(T("g1", 3.15), "pano_real", .20, .2)
    e(T("tit"), "grave", .50); [e(T("tit", t), n, g) for t, n, g in ((.10, "fof", .30), (.40, "fof", .30), (.86, "baque3", .30))]
    # ------------------------------------------------ o dia do macarrão
    e(T("a1", -.02), "rebobina", .55); e(T("a1", 1.04), "estalo", .30); passos("a2", .05, 1.35, .20, .34, x0=.25, x1=-.25)
    e(T("a3", .66), "splat2", .42, -.1); e(T("a3", 1.0), "talheres", .16, -.2); d = W("almoco", "melhor"); e(d + .02, "zunido1", .28); e(d + .78, "tenis2", .62); e(d + .80, "baque2", .22)
    passos("a4", .15, .95, .33, .34); passos("a4", 1.1, 5.0, .59, .36); e(W("lugar", "coisa") + .1, "estalo", .22, .15); [e(T("a5", t), n, .30) for t, n in ((.75, "tenis3"), (1.95, "tenis6"))]; e(W("nem", "nem"), "estalo", .34)
    for w, n, g in (("um", "tenis1", .55), ("dois", "tenis4", .66), ("tres", "tenis5", .80)):
        e(W("passos", w) + .05, n, g); e(W("passos", w) + .05, "baque2", g * .45)
    e(W("passos", "tres") + .07, "pano_real", .34); e(T("a7", .02), "sopro_dentro", .30); [e(T("a7", t), "coracao", .62) for t in (.35, 1.25, 2.10)]; e(T("a7", 1.70), "talheres", .16, lp=900); e(T("a7", 1.2), "vento", .22, lp=700) if "vento" in CRIA else None
    e(T("a8", -.03), "zunido2", .50); e(T("a8", .10), "talheres", .30, .2); e(T("a8", .55), "zunido1", .30, -.2); e(T("a9", .04), "turma_susto", .50); e(T("a9", .10), "zunido3", .30, .2); e(T("a10", .02), "zunido2", .52, -.1); e(T("a10", .12), "ar_susto", .34)
    x = T("a11"); e(x, "baque1", .85); e(x + .01, "bandeja_bate", .62, .15); e(x + .10, "talheres", .42, .25); e(x + .22, "bandeja_roda", .34, .3, ate=x + 2.35); b = W("adivinha", "cai") + .55; e(b - .52, "zunido3", .26, lp=2200); e(b - .10, "splat1", .85); e(W("cabelo", "agora") + .10, "splat2", .20)
    e(T("a13", .18), "riso_lara_curta", .34, .2); e(T("a13", 2.15), "turma_ri3", .30, ate=T("a14", .5), sobe=.3); e(T("a14"), "turma_ri1", .50, -.1, sobe=.15); e(T("a14", 2.35), "turma_ri2", .46, .2); e(T("a14", 2.70), "riso_davi", .38, -.35)
    r = W("cantina", "ri") + .05; e(T("a15"), "turma_ri3", .16, .1, lp=2600, ate=T("a15", 3.2)); e(r, "riso_luciana", .55, .05); e(r + .82, "riso_luciana", .50, .05, tom=-.6); e(E("cantina") + .05, "riso_luciana", .52, .05, tom=.5)
    [e(T("a16", t), "estalo", g, x) for t, g, x in ((.38, .34, 0), (.95, .26, -.3), (1.40, .26, .3), (1.95, .24, -.1), (2.6, .22, .25))]; e(T("a16", .5), "riso_tiao", .30, .1); e(T("a16", 2.2), "turma_ri2", .20, -.1); e(T("a17"), "turma_ri1", .26, lp=3000, ate=T("a18")); e(W("demais", "ah") - .05, "pano_real", .24)
    e(T("a18"), "turma_ri2", .28, lp=1300, ate=T("a18", 4.3)); e(T("a18", .5), "turma_ri3", .20, lp=700, ate=T("a18", 4.4)); e(T("a18", 3.82), "funga1", .36)
    # ------------------------------------------------ de noite
    e(T("n1", 1.4), "turma_ri1", .24, -.25, lp=520, ate=T("n2", -.3), sobe=.8); e(T("n1", 1.38), "lencol_real", .30); e(T("n1", 2.62), "lencol_real", .28); e(T("n1", 5.12), "suspiro", .30)
    t = W("cadente", "estrela") - .1; e(t - .05, "cadente", .50, -.1); e(W("cadente", "voce") + .08, "pano_real", .20); e(T("n3", 3.05), "funga2", .30)
    e(T("n4", .0), "estrela_vem", .55, -.3); e(T("n4", .60), "estalo", .34, -.1); e(T("n4", .63), "pano_voa", .20); a = W("anota", "anota"); e(a - .02, "papel_puxa", .36, -.1); e(a + .40, "lapis", .55, -.1, ate=a + 1.6); f = E("deixa") + .22; e(f, "estrela_vai", .52, -.25); c = W("cuidado", "cuidado"); e(c - .05, "grave", .42)
    e(T("k1", .05), "estalo", .24); soco("k1", "like1")
    # ------------------------------------------------ ninguém lembra
    [e(W("hoje", w) - .12 - .33, "foto_clique", .30) for w in ("foto", "nome", "ninguem")]; [e(W("hoje", w) - .12, "grave", .30) for w in ("foto", "nome", "ninguem")]
    passos("b2", .05, 3.25, .2212, .72, x0=-.1, x1=.1); e(T("b2", 1.22), "folego1", .22); fr = max(T("b3", .35), W("sorriso", "para") - .05); passos("b3", .02, fr - T("b3"), .2212, .72); e(fr, "tenis_chia", .15); e(fr + .02, "tenis3", .60); e(fr + .40, "folego1", .26); e(W("sorriso", "sorrisinho") + .22, "estalo", .30)
    n = W("brigar", "ninguem", 1) - .05; e(n - .02, "pano_voa", .34); [e(n + t, k, g) for t, k, g in ((.62, "tenis2", .62), (.62, "baque2", .28), (1.24, "tenis5", .52), (1.80, "tenis1", .46))]; e(n + .64, "zunido1", .18)
    q = W("dever", "que", 0) + .12; e(q - .02, "papel_amassa", .34); e(q + .06, "pano_voa", .30); [e(q + t, "papel_puxa", g, x) for t, g, x in ((.55, .24, -.3), (.95, .20, .3), (1.45, .16, -.1))]
    ne = W("zeca", "nem"); passos("b6", .10, ne - T("b6") + 2.4, .245, .34, x0=-.45, x1=.15); no = W("chamada", "nome") - .3; [e(no + .30 * j, "pano_real", .11, x) for j, x in enumerate((-.3, .1, .3, -.1, .2, -.3, .3, 0))]; e(E("chamada") - .1, "pano_real", .14)
    d = W("prova", "dia"); e(d - .22, "papel_puxa", .42); e(d + .18, "turma_susto", .40); e(T("b9", .05), "pano_real", .14); e(T("b10", .3), "lapis", .18, -.3); e(T("b11", .02), "cadeira_arrasta", .58, 0); e(T("b11", 1.44), "baque2", .30); a = W("pipoca", "abre"); e(a - .30, "saco_abre", .46); e(a + .15, "estalo", .55); e(a + .75, "pipoca_come", .42)
    e(T("b12", .1), "lapis", .20, .3); e(E("sete") - .02, "lapis", .18, -.3); e(T("b13", .0), "pipoca_come", .26, ate=T("b13", .4)); e(E("estudo") + .02, "pipoca_come", .46)
    passos("b14", .02, .60, .16, .55); e(T("b14", .60), "pano_voa", .36); [e(T("b14", t), k, g) for t, k, g in ((1.37, "tenis4", .62), (1.37, "baque2", .30), (1.87, "tenis1", .50), (2.37, "tenis6", .44))]
    [e(T("b15", .24 + .476 * i), f"tenis{i % 7 + 1}", .36, (-.15, .15)[i % 2]) for i in range(8)]; q = W("vergonha", "mas"); [e(T("b16", .12 + .476 * i), f"tenis{(i + 3) % 7 + 1}", .36) for i in range(6) if T("b16", .12 + .476 * i) < q - .1]; e(q + .02, "tenis_chia", .10)
    e(T("b17", .08), "torcida", .26, ate=T("b18", .20)); e(T("b18", .42), "barriga", .52); e(T("b19", .75), "geladeira_abre", .26, .3); e(W("fiado", "mas") - .05, "pano_voa", .30, .2); e(T("b21", 1.66), "barriga2", .44); e(E("falha") + .06, "barriga", .46, ate=T("c1", .1))
    # ------------------------------------------------ o amigo
    [e(T("c1", .02 + .7407 * i), "baque2", .16, .30, lp=1500) for i in range(1, 5)]; passos("c1", .15, 2.9, .27, .30, x0=-.4, x1=-.1)
    e(T("c2", -.10), "lembra", .22); m = T("c2", .55)
    for u, v in ((m, 1.0), (T("c2", 2.60), .72)):
        for k, (dt, nm, g, x) in enumerate(((0, "bate_mao", .55, -.1), (.32 if v == 1 else .30, "bate_mao", .55, .1), (.66 if v == 1 else .62, "baque2", .42, 0), (1.0 if v == 1 else .95, "zunido1", .24, 0), (1.58 if v == 1 else 1.52, "baque3", .62, 0))):
            e(u + dt * v, nm, g, x)
    e(T("c2", 1.9), "riso_davi_curta", .30, -.2); m1, m2, co, gi, ba = W("mao", "mao", 0) + .12, W("mao", "mao", 1) + .12, W("mao", "cotovelo") + .28, W("mao", "girou") + .05, W("mao", "barrigada") + .28
    [e(t - .08, "pano_voa", g) for t, g in ((m1, .24), (m2, .24), (co, .24), (gi, .30))]; e(ba - .06, "zunido3", .34); e(ba + .42, "baque1", .85); e(ba + .55, "baque4", .30, .1); e(ba + .44, "toim", .13, lp=900)
    e(T("c6", 1.72), "funga1", .36); e(T("c5", 3.72), "suspiro", .22); o = W("olhapratras", "olha"); q = W("olhapratras", "coisa") - .1; passos("c7", .1, o - .15 - T("c7"), .46, .26, x0=0, x1=.25); passos("c7", q - T("c7"), D("c7"), .42, .24, x0=.25, x1=.45, cresce=.5)
    [e(T("c8", t), "balanco_range", g, x, ate=T("c8", t + 1.55)) for t, g, x in ((.10, .32, -.05), (1.70, .26, .10), (3.35, .30, -.05), (5.0, .24, .1))]
    e(T("c9", -.32), "latido", .60, -.35); e(T("c9", .75), "latidos", .34, -.2); e(T("c9", 2.2), "ofega", .26, .05, ate=T("c10", .28)); e(T("c10", .10), "rosna", .60, -.1, ate=F["esquecesim"][0] + .55); e(T("c10", .48), "ar_susto", .28, .15)
    ra = W("rabinho", "rabinho") - .15; e(T("c11", .55), "fareja", .62, -.05, ate=ra + .1); e(ra + .05, "ofega", .26, -.05, ate=T("c12", .5)); [e(ra + .2 + .185 * 2 * i, "pano_real", .10, -.25, lp=2500) for i in range(5)]; e(T("c12", 1.35), "choro2", .34, -.25); e(T("c12", 2.6), "ofega", .13, -.45, ate=T("c12", 4.6))
    # ------------------------------------------------ sumindo
    h = W("desenhos", "somem") - .10
    for i, t in enumerate((h, h + .42, h + .84, W("desenhos", "um", 0) + .05, W("desenhos", "um", 1) + .10)):
        e(t - .28, "some", .46, -.1 + .05 * i); e(t + .02, "papel_puxa", .10)
    e(E("cadeira") + .04, "funga2", .34, .1); e(T("d5", -.32), "lembra", .20); e(T("d5", .10), "pano_real", .22); e(T("d6", .10), "trovao1", .42, .2); passos("d6", .1, 1.7, .33, .30, x0=-.1, x1=.1); passos("d6", 3.3, 4.4, .36, .30, "poca", .1, .25)
    e(E("tombo") + .06, "funga1", .34); v = W("atraves", "vê") - .1; e(v - .25, "sopro_dentro", .40); [e(T("d9", t), "coracao", .62) for t in (.0, .80, 1.55)]; e(v + .4, "coracao", .50); e(T("d9", 1.2), "trovao2", .30, -.2)
    e(T("d10", -.12), "estrela_vem", .55, .3); e(T("d10", .60), "estalo", .36, .15); e(T("d10", .30), "ar_susto", .24, -.15); e(W("somedevez", "todo"), "lapis", .30, .2, ate=W("somedevez", "quando")); vc = W("somedevez", "você") - .05; e(vc - .3, "sopro_dentro", .30); e(vc, "grave", .55); e(T("d13", .22), "poca2", .42); e(T("d14", .06), "papel_abre", .55, .1); e(T("d14", .30), "papel_puxa", .20, .1)
    [e(T("d15", .15 + .31 * i), f"poca{i % 6 + 1}", .30) for i in range(6)]; de = W("pedacinho", "devolve") - .05; e(de, "dourado", .38); bo = W("nunca", "boa"); e(bo + .25, "estrela_vai", .55, .25); e(bo + 1.0, "trovao2", .20, .3)
    # ------------------------------------------------ as portas
    e(T("d18", .02), "toc_porta", .85, .1); e(T("d18", 1.62), "macaneta", .50, .1); e(T("d18", 1.78), "porta_range", .34, .1); fe = E("comprar") + .12; e(T("d19", -.05), "macaneta", .46); e(fe + .08, "porta_bate", 1.0, .05); e(fe + .10, "baque1", .45); e(E("gato") + .08, "miado", .50, -.1); e(T("d20", .92), "pano_real", .10)
    passos("d21", .05, 1.7, .36, .30, "poca", -.25, .1); passos("d21", 3.0, 3.9, .34, .30, "poca", .1, .25); b = W("beijo", "beijo", 0) - .05; e(b - .115, "beijo", .75); e(T("d22", -.10), "lembra", .18); passos("d23", .10, 1.7, .42, .28, "chinelo", .1, -.1); te = W("oculos", "testa") - .15; e(te, "estalo", .28)
    e(T("d24", .12), "geladeira_abre", .52, .15); e(T("d24", .95), "baque4", .16, .2, lp=2500); e(T("d24", 1.6), "geladeira_fecha", .36, .15); e(T("d25", .38), "estalo", .24); e(T("d26", 3.42), "toc_porta", .85, .05, ate=T("d26", 3.98)); e(T("d27", -.04), "macaneta", .50, .05); e(T("d27", .06), "porta_range", .40, .05)
    en = W("neto", "entra") - .1; passos("d29", en - T("d29") + .3, en - T("d29") + 1.5, .36, .28, "chinelo", .05, .1); e(T("d29", .12), "baque2", .16)
    # ------------------------------------------------ na mesa da vó
    e(E("todomundo") + .04, "funga1", .32, -.1); aq = W("guardoaqui", "aqui") - .25; [e(aq + .2 + .75 * i, "coracao", .40) for i in range(2)]; m = W("maovolta", "a", 0) - .05; e(m + .10, "dourado", .85); [e(T("e7", .383 * i), f"tenis{(2 * i) % 7 + 1}", .40, -.2) for i in range(1, 8)]; e(E("consegui") - .15, "riso_davi_curta", .34, -.2, ate=T("e8", .35))
    [e(T(p, -.22), "lembra", .20) for p in ("e9", "e10", "e11")]; e(T("e10", .15), "ofega", .24, .1, ate=T("e11", -.02)); co = W("coracao", "mas") - .1; e(co + .3, "tenis2", .36); passos("e13", .15, 3.6, .235, .46, x0=-.1, x1=-.35, cresce=.6)
    f = W("fogao", "está") - .2; e(f - .04, "fogo_acende", .62, .2); e(f + .05, "chama", .46, .2, ate=T("f1", .1)); passos("e14", f - T("e14") + .3, f - T("e14") + 1.0, .20, .32, "chinelo", .1, .2)
    # ------------------------------------------------ a corrida
    passos("f1", .05, .55, .2, .50); passos("f1", 1.05, 2.40, .2273, .50, "poca", .1, -.1); e(T("f1", 2.02), "porta_bate", .30, .2, lp=3000); e(T("f1", .12), "estalo", .30, -.3); passos("f2", .02, 1.33, .2273, .62, "poca", 0, 0)
    e(T("f3", .05), "pano_voa", .40); e(T("f3", .86), "poca4", .80); e(T("f3", .87), "baque2", .36); passos("f4", .0, .40, .20, .50, "poca"); e(T("f4", .42), "zunido1", .34); e(T("f4", .75), "tenis_chia", .10); passos("f4", .80, 1.37, .2, .50, "poca", 0, -.1); e(T("f5", .05), "zunido2", .30); e(T("f5", .12), "agua_bate", .36); e(T("f5", .30), "tenis_chia", .12, lp=2200); e(T("f5", 1.25), "poca3", .46)
    pe = W("cerca", "bolo") - .15 + .28; e(T("f6", .12), "talheres", .22, .15); e(T("f6", .55), "talheres", .18, .1); e(pe, "bate_mao", .30); e(pe + .35, "folego1", .30, sobe=.05); passos("f7", .0, .75, .2273, .52, "poca", .15, 0); e(T("f7", .56), "estalo", .24, .3)
    fz = W("assobio", "aquele") - .25; e(fz + .35, "assobio1", .30); e(E("assobio") + .15, "assobio2", .42); e(T("f8", -.42), "latidos", .46, -.45); passos("f8", 0, .6, .13, .20, "poca", -.5, -.2); e(T("f8", .60), "baque2", .42); e(T("f8", .62), "poca5", .50); e(T("f8", .85), "riso_davi_curta", .34, .1); e(T("f8", 1.2), "ofega", .24, -.1, ate=T("f9")); e(W("elelembrou", "volta") - .30, "dourado", .85)
    passos("f9", .0, 2.13, .2273, .54, "poca"); e(T("f9", 1.75), "latido", .50, .15, de=.2); e(T("f10", .15), "portao_range", .50, .1); passos("f10", 2.0, 3.9, .2273, .46, "poca", -.5, -.2, 1.3); e(T("f11", -.12), "lembra", .20); e(T("f12", -.05), "folego1", .30, -.1); e(W("soummenino", "você") - .32, "pano_real", .24, .15); e(E("senti") + .02, "funga2", .26, .15); e(T("f15", .28), "dourado", .80)
    passos("f16", .0, 1.40, .2273, .54, "poca", .3, 0); e(T("f16", .36), "estalo", .24, .3); fz = W("janela", "faz") - .15; [e(fz + t - .08, "pano_voa", g) for t, g in ((.55, .26), (.92, .26), (1.35, .26), (1.85, .30))]; [e(fz + t, "bate_mao", .16, lp=1500) for t in (.55, .92)]; e(W("janela", "chuva") - .1, "trovao2", .34, -.2)
    for w, k in (("mão", 0), ("mão", 1)):
        t = W("maodevagar", w, k) + .05; e(t, "bate_mao", .20, -.1); e(t + .12, "bate_mao", .15, .2, lp=1400)
    e(W("maodevagar", "girou") + .0, "zunido1", .20); e(T("f18", -.06), "porta_range", .30, .2, ate=T("f18", .4)); ba = W("barrigada", "barrigada") + .30; passos("f18", .05, ba - T("f18") - .1, .16, .55, "poca", .1, 0); e(ba - .01, "baque3", 1.35); e(ba, "soco_mao3", .80); e(ba + .01, "bate_mao", .40); e(ba + .02, "agua_bate", .36); e(ba + .45, "riso_davi_curta", .36, -.2); e(ba + .62, "riso_tiao", .30, .25, ate=T("f19", .15))
    e(E("evoce") + .02, "riso_davi_curta", .30, -.15); e(E("nuncafoi") + .02, "funga2", .28, -.05); vo = F["historia"][0] - .05 + .85; e(vo, "dourado", .80); e(T("f22", -.05), "estrela_vem", .34, 0, tom=3); e(T("f22", .12), "estalo", .38); e(T("f22", .28), "tique1", .40, -.2)
    [e(T("f23", .1 + .5 * i), f"tique{i % 2 + 1}", .34, -.1) for i in range(7)]; e(T("f24", .05), "folego1", .30); passos("f24", .33, 2.85, .1955, .62, "poca", .1, 0); do = W("junta", "dobra") - .1; e(do + .25, "tenis_chia", .14, lp=3000); e(do + .30, "agua_bate", .36, -.2)
    es = W("junta", "escorrega") + .42; passos("f25", max(0, es - T("f25") - 1.2), es - T("f25"), .1955, .62, "poca"); e(es, "tenis_chia", .22); e(es + .01, "agua_bate", .46); e(es + .06, "zunido3", .44); [e(es + .42 + .46 * i, ("zunido1", "zunido2")[i % 2], .34, (-.2, .2)[i % 2]) for i in range(5) if es + .42 + .46 * i < T("f26", -.1)]
    e(T("f26", .13), "baque1", .95); e(T("f26", .13), "poca1", .85); e(T("f26", .15), "agua_bate", .55); e(T("f26", .72), "folego1", .34); e(T("f26", 1.25), "folego2", .30)
    # ------------------------------------------------ a mãe
    e(T("h1", .04), "macaneta", .50, .1); e(T("h1", .15), "porta_range", .38, .1); r = W("lagrima", "respira"); e(T("h2", .62), "funga1", .24); e(r - .05, "folego2", .34); e(E("lagrima") - .25, "suspiro", .22); e(E("desculpa") + .06, "suspiro", .24, .1); e(W("semtoque", "assobio") - .1, "assobio_fraco", .10); e(E("aindaestou") + .02, "funga2", .24)
    for i, w in enumerate(("cinco", "quatro", "três")):
        t = W("cinco", w) - .08; e(t, "grave", .58); e(t, "tique1", .72); e(t + .45, "tique2", .50); e(t + .1, "coracao", .50)
    e(T("h6", .1), "trovao1", .34, -.2); e(T("h7", .30), "pano_real", .50); e(T("h7", .44), "baque2", .18); pa = W("parou", "parou", 0) + .12; e(pa - .50, "sopro_dentro", .50, ate=pa + .02); e(pa, "grave", .55); e(T("h9", .82), "pano_real", .20); e(T("h10", .30), "suspiro", .22, .1)
    e(T("h11", 1.95), "funga1", .30, .15); e(T("h12", .10), "dourado", .85); e(T("h12", 1.35), "dourado", .42); co = W("meianoite", "continua") - .1; e(co + .55, "tenis2", .50); e(co + 1.0, "tenis5", .40); e(E("meianoite") + .08, "riso_davi_curta", .34, -.1); e(E("perdoa") + .05, "funga2", .30, .15); e(E("lembrou") + .04, "pano_real", .40)
    e(T("h15", -.10), "estrela_vem", .34, tom=3); e(T("h15", .05), "estalo", .38); e(T("h15", .84), "soco_mao3", .62, .1); e(T("h15", .85), "baque2", .35, .1); na = F["nao"][0] - .06; e(na + .12, "estrela_vai", .50, .2)
    # ------------------------------------------------ tudo volta
    [e(T("h16", .10 + .20 * i), "estalo", .38, .3 - .15 * i) for i in range(5)]; de = W("voltam", "desenhos") - .22; [e(de + .10 + .17 * k, "estalo", .34, -.2 + .1 * k) for k in range(5)]; e(de - .05, "lembra", .18)
    for t0, k, g, x in ((.05, "fof", .30, -.1), (.18, "baque3", .40, .3), (.30, "fof", .24, .1), (.40, "baque4", .40, -.35), (.52, "fof", .28, .25), (.62, "tok", .30, 0), (.74, "baque4", .40, -.3), (.80, "fof", .22, -.05), (.92, "tok", .30, .1), (1.02, "fof", .28, 0), (1.18, "tok", .28, .05), (1.26, "fof", .22, -.2), (1.36, "fof", .24, .4)):
        e(T("h17", t0 + .33), k, g, x)
    e(T("h17", .85), "brinquedos", .30, .1); e(T("h17", 1.45), "cai_caixa", .24, -.1); e(E("arrumar") + .03, "riso_davi_curta", .34, -.2)
    # ------------------------------------------------ no outro dia
    passos("i1", .05, 3.0, .27, .34, x0=.1, x1=-.1); tu = W("outrodia", "todo") - .05; e(tu + .65, "talheres", .22, .3); e(W("olhala", "é") + .45, "turma_ri3", .24, .1, ate=T("i3", .5)); e(W("coca", "respira") - .10, "folego2", .40); e(T("i4", .20), "splat1", .72); e(T("i4", .34), "turma_ri1", .46, -.1, ate=T("i5", 1.2)); e(T("i4", .60), "riso_davi", .52, .05); e(T("i4", 1.5), "riso_lara_curta", .30, .3)
    d = W("pracima", "dez")
    for t, q, o in ((T("i5", .42), .62, .30), (W("pracima", "uma"), .95, 0), (W("pracima", "duas"), .95, .28), (d, .46, 0), (d + .46, .46, .30), (d + .92, .46, 0), (d + 1.38, .46, .26), (d + 1.84, .46, 0)):
        e(t - .02, "pano_voa", .30); e(t + q, "baque2", .30); (e(t + .02, "oba", o * .85, ate=t + 1.9) if o else None)
    e(T("i5", .1), "torcida", .11, ate=W("ritanto", "esquece"), sobe=.4); e(T("i6", .0), "turma_ri2", .26, .1, ate=W("ritanto", "esquece") + .3); e(T("i6", .6), "riso_davi", .32, -.05); i = W("ritanto", "importante"); e(i - .15, "estalo", .38)
    e(T("i7", .15), "papel_puxa", .24, .1); e(E("mocinho") - .3, "lapis", .14, -.3); e(T("i9", -.10), "estrela_vem", .30, tom=4, ate=T("i9", .5)); e(T("i9", .03), "estalo", .46); nn = E("nadanao") + .1; e(nn, "lapis", .62, ate=T("j1"), tom=2)
    # ------------------------------------------------ lembrado
    tb = W("tomboesquecido", "tombo"); passos("j1", .05, tb - T("j1") - .45, .235, .32, x0=-.3, x1=0); e(tb - .42, "zunido1", .34); e(tb, "baque1", .72); e(tb + .30, "turma_ri2", .38, .1, ate=T("j2", .6)); e(tb + .55, "riso_davi", .34, -.1); e(tb + .75, "latidos", .32, -.3); e(T("j2", .20), "pano_real", .40); g = E("quemama") + .42; e(g - .33, "foto_clique", .60)
    [e(T("k2", t), "estalo", .30, x) for t, x in ((.30, -.3), (.55, .3), (1.0, -.1), (1.35, .15))]; soco("k3", "like2"); e(T("k4", .06), "estalo", .20); e(E("valeu") + .05, "torcida", .10, ate=T("x1"), sobe=.2)
    [e(T("x1", t), "baque4", .13, .1, lp=1800) for t in (.55, 1.25, 1.95, 2.6)]; e(T("x2", .18), "estalo", .22, .1); r = E("tambemnao") + .32; e(r, "riso_davi_curta", .46, -.15); e(r + .05, "riso_luciana", .48, .2); e(r + .85, "riso_luciana", .38, .2, tom=-.5, ate=TOTAL - .05)


def efeitos():
    EV.clear(); sys.path.insert(0, os.path.join(ROOT, "tools")); tabela(); y = np.zeros((N, 2), np.float32)
    for t, n, g, pan, lp, ate, tm, de, sobe in sorted(EV):
        x = np.asarray(som(n), np.float32)[int(de * SR):]
        if tm:
            x = np.interp(np.arange(0, len(x) - 1, 2 ** (tm / 12)), np.arange(len(x)), x).astype(np.float32)
        if lp:
            x = audio.lp_fast(x, lp)
        x = x.copy()
        if sobe:
            k = min(int(sobe * SR), len(x)); x[:k] *= np.sin(np.linspace(0, math.pi / 2, k)) ** 2
        if ate is not None and t + len(x) / SR > ate:
            k = max(0, int((ate - t) * SR)); x = x[:k]; q = min(len(x), int(min(0.30, 0.25 * len(x) / SR + 0.01) * SR)); x[len(x) - q:] *= np.cos(np.linspace(0, math.pi / 2, q)) ** 2
        poe(y, t, x, g, pan)
    np.save(SOM + "/efeitos.npy", y); json.dump([(round(a[0], 3), a[1], a[2]) for a in sorted(EV)], open(SOM + "/efeitos.json", "w")); print("efeitos:", len(EV), "sons,", len({a[1] for a in EV}), "diferentes")


# ================================================================ o ar de cada lugar
def laco(nome, d, seed=0, cruza=1.2):
    """a gravação repetida sem emenda, começando de um ponto qualquer"""
    x = audio.get_sfx(nome); r = np.random.default_rng(seed); n = int(d * SR); c = int(min(cruza, len(x) / SR * 0.3) * SR); y = np.zeros(n + len(x), np.float32); i = 0; de = int(r.integers(0, len(x) // 2)); s = np.sin(np.linspace(0, math.pi / 2, c)).astype(np.float32)
    while i < n:
        z = x[de:].copy(); de = 0
        if len(z) < 2 * c:
            z = x.copy()
        if i:
            z[:c] *= s
        z[-c:] *= s[::-1]; y[i:i + len(z)] += z; i += len(z) - c
    return y[:n]


def vento(d, seed=0):
    n = int(d * SR); t = np.arange(n) / SR; r = np.random.default_rng(seed); k = np.arange(0, d + 1.6, 1.5); return audio.lp_fast(faixa(n, 130, 480, seed), 700).astype(np.float32) * np.interp(t, k, 0.45 + 0.55 * r.random(len(k))).astype(np.float32)


def lugares():
    """cada lugar com o som dele, no volume certo em relação à voz (LU abaixo dela)"""
    V = forca(np.load(SOM + "/voz.npy")); y = np.zeros((N, 2), np.float32); FC = {}
    ch = ["d%d" % i for i in range(6, 22)] + ["d26", "d27", "d28", "d29"] + ["f%d" % i for i in range(1, 27) if i != 11] + ["h%d" % i for i in range(1, 8)]; dentro = ["d23", "d24", "d25"] + ["e%d" % i for i in range(1, 15) if i not in (9, 10, 11)]; porta = {"d18", "d19", "d26", "d27", "d28", "d29", "f12", "f13", "f14", "f15", "f17", "f19", "f20", "f21", "h1", "h2", "h3", "h4", "h5", "h6", "h7"}

    def por(nome, a, b, abaixo, ent=.30, sai=.30, lp=None, seed=0, pan=0.0):
        if .15 < ent <= .5:
            a -= ent / 2
        if .15 < sai <= .5:
            b += sai / 2
        a = max(0, a); d = b - a
        if d <= 0.1:
            return
        f = (lambda q: vento(d, seed + q)) if nome == "vento" else (lambda q: laco(nome, d, seed + q))
        x0, x1 = f(0), f(77)
        if lp:
            x0, x1 = audio.lp_fast(x0, lp), audio.lp_fast(x1, lp)
        ch_ = (nome, lp)
        if ch_ not in FC:
            z = vento(20, 5) if nome == "vento" else laco(nome, 20, 5); z = audio.lp_fast(z, lp) if lp else z; FC[ch_] = trilha3d.forca(np.stack([.85 * z, .85 * z], 1))
        g = 10 ** ((V + abaixo - FC[ch_]) / 20); n = len(x0); t = np.arange(n) / SR; en = np.clip(t / ent, 0, 1) * np.clip((d - t) / sai, 0, 1); en = np.sin(en * math.pi / 2) ** 2 if ent > .05 else en; i = int(a * SR); k = min(n, N - i)
        y[i:i + k, 0] += ((.80 * x0 + .28 * x1) * en * g * (1 - pan))[:k]; y[i:i + k, 1] += ((.28 * x0 + .80 * x1) * en * g * (1 + pan))[:k]

    def trechos(ids):
        """planos seguidos viram um trecho só"""
        o = []
        for p in PL:
            if p["id"] in ids:
                a, b = p["q0"] / 30, p["q1"] / 30
                if o and abs(o[-1][1] - a) < 1e-6:
                    o[-1][1] = b
                else:
                    o.append([a, b])
        return o
    fora = lambda c, menos=(): [p["id"] for p in PL if p["cen"] == c and p["id"] not in menos]
    for k, (a, b) in enumerate(trechos(fora("rua_dia") + fora("escola_dia"))):
        por("aves_fora1", a, b, -24.0, seed=k, lp=4800); por("folhas_vento", a, b, -31.0, seed=k + 9, lp=5200)
    for k, (a, b) in enumerate(trechos(fora("pracinha", ("e9", "e10")))):
        if a < T("c4") < b:                                      # quando o amigo não lembra, tudo fica mais quietinho
            por("aves_fora1", a, T("c3", 4.1), -25.0, seed=k, lp=4800, sai=.25); por("aves_fora2", T("c7"), b, -29.0, seed=k, lp=3800, ent=2.0); por("folhas_vento", a, b, -30.0, seed=k + 9, lp=5200); por("fonte_agua", a, b, -33.0, seed=k + 3, lp=4200)
        else:
            por("aves_fora1", a, b, -24.5, seed=k, lp=4800); por("folhas_vento", a, b, -31.0, seed=k + 9, lp=5200); por("fonte_agua", a, b, -33.0, seed=k + 3, lp=4200)
    for a, b in ((T("b6"), T("b7")), (T("b14"), T("b15"))):
        por("escola_fundo", a, b, -31.0, lp=1800, seed=4)
    por("escola_fundo", T("a1", 1.05), T("a7"), -25.5, .25, .20, seed=1); por("louca_fundo", T("a1", 1.05), T("a7"), -31.0, .25, .20, seed=2); por("escola_fundo", T("a7"), T("a8"), -31.0, .15, .1, 480, 3); por("escola_fundo", T("a8"), T("a11"), -30.0, .1, .04, 2500, 5)
    tu = W("outrodia", "todo") - .05; por("escola_fundo", T("i1"), tu + .05, -25.0, .3, .10, seed=6); por("louca_fundo", T("i1"), tu + .05, -31.0, .3, .10, seed=7); por("escola_fundo", T("i5"), T("i7"), -26.0, .8, .4, seed=8)
    for a, b in trechos(fora("sala")):
        por("escola_fundo", a, b, -35.0, lp=650, seed=11)
    for k, (a, b) in enumerate(trechos(fora("quarto_noite", ("b1",)))):
        por("grilos", a, b, -34.0, .5, .5, 3000, k)
    por("grilos", T("d2"), T("d4"), -37.0, .3, .3, 1500, 15); por("aves_fora1", T("x1"), T("x2", D("x2")), -31.0, .5, .5, 2600, 31); por("aves_fora1", T("d22"), T("d23"), -30.0, .3, .3, 2600, 32)
    por("grilos", T("d1"), T("d2"), -33.0, .4, .3, 3600, 5); por("grilos", T("d4"), T("d5"), -33.0, .4, .3, 3600, 6); por("vento", T("d1"), T("d2"), -31.0, .5, .3, None, 7); por("vento", T("d4"), T("d5"), -31.0, .4, .3, None, 8)
    # a chuva: começa em gotas, cresce, fica lá fora quando ele entra, e para de uma vez quando o relógio para
    por("gotas_chuva", T("d6"), T("d6", 3.2), -23.0, .3, 1.4, seed=1)
    pa = W("parou", "parou", 0) + .12; tr = trechos(ch); tr[-1][1] = pa
    for k, (a, b) in enumerate(tr):
        en = 1.8 if a == T("d6") else .20; sa = .02 if b == pa else .25; por("chuva_chao", a, b, -20.5, en, sa, 6000, k); por("chuva_grama", a, b, -24.5, en, sa, 5200, k + 20); por("vento", a, b, -30.0, en, sa, None, k + 40)
    for p in porta:
        por("chuva_calha", T(p), T(p, D(p)), -28.0, .2, .2, 4200, 3)
    por("vento", T("h5"), pa, -24.0, 5.0, .02, None, 90); por("folhas_vento", T("h6"), pa, -26.0, 2.0, .02, 4500, 91)
    for k, (a, b) in enumerate(trechos(dentro)):
        por("chuva_chao", a, b, -31.0, .25, .25, 750, k + 60)
    for k, (a, b) in enumerate(trechos(fora("casa_avo"))):       # o relógio da vó
        t = a + .35; j = 0; x = [audio.get_sfx("tique1"), audio.get_sfx("tique2")]
        while t < b - .3:
            if not (T("e14", 1.6) < t < T("f1")):
                poe(y, t, x[j % 2], .055, .25)
            t += .92; j += 1
    por("grilos", T("h12", 1.5), T("h16"), -35.0, 3.0, .4, 3200, 21); por("grilos", T("h16"), T("h17"), -37.0, .3, .3, 1800, 22)
    # a abertura: os passarinhos da prévia aprovada, no mesmo volume
    sys.path.insert(0, os.path.join(ROOT, "tools")); import previa_ep08 as pv; o = pv.passarinhos(); L = trilha3d.forca(o); V0 = trilha3d.forca(np.load(SOM + "/voz.npy")[:22 * SR]); y[:len(o)] += (o * 10 ** ((V0 + pv.PASSAROS - L) / 20)).astype(np.float32)
    np.save(SOM + "/lugares.npy", y); print("lugares prontos:", ", ".join(sorted({c[0] for c in FC})))


# ================================================================ música
def musica():
    """toca a partitura inteira aos pedaços; o volume fica parelho, sempre bem baixinho"""
    P, corta = trilha8.episodio8(T, W, E, TOTAL); y = np.zeros((N + 14 * SR, 2)); passo = 40.0; k = 0; o = trilha3d.previa(AB.INICIO, AB.TOTAL)
    while k * passo < TOTAL:
        a, b = k * passo, (k + 1) * passo; pt = [(t - a, *r) for t, *r in P if a <= t < b]
        if pt:
            ch = os.path.join(SOM, "m_" + hashlib.md5(repr([[round(float(v), 4) if not isinstance(v, str) else v for v in p] for p in pt]).encode()).hexdigest()[:12] + ".npy")     # pedaço que não mudou não é tocado de novo
            if not os.path.exists(ch):
                np.save(ch, trilha3d.toca(pt, passo + 13).astype(np.float32))
            z = np.load(ch); i = int(a * SR); z = z[:len(y) - i]; y[i:i + len(z)] += z
        k += 1
    y = y[:N]; t = np.arange(N) / SR
    for a, b in corta:
        y *= (1 - np.clip((t - a) / .14, 0, 1) * np.clip((b - t) / .03, 0, 1))[:, None]
    # volume parelho: as partes cheias descem um pouco e as fininhas sobem um pouco
    h = SR // 4; e2 = (y[:N // h * h] ** 2).reshape(-1, h, 2).mean((1, 2)); w = np.hanning(25); w /= w.sum(); m = np.convolve(np.pad(e2, 12, "edge"), w, "valid"); L = 10 * np.log10(m + 1e-9); ref = np.median(L[L > -60]); G = np.clip(-0.55 * (L - ref), -7, 6); G[L < -58] = 0; G = np.convolve(np.pad(G, 6, "edge"), np.ones(13) / 13, "valid"); y *= (10 ** (np.interp(t, (np.arange(len(G)) + .5) * h / SR, G) / 20))[:, None]
    y = y * 10 ** ((-40 - forca(y[22 * SR:])) / 20); o = o * 10 ** ((-40 - trilha3d.forca(o)) / 20); y[:len(o)] += o[:N]
    np.save(SOM + "/musica.npy", y.astype(np.float32)); print("música:", len(P), "notas")


# ================================================================ tudo junto
PASSAROS, MUSICA = -23.0, -19.0


def peso_k(f):
    """o peso do ouvido (o mesmo de trilha3d.forca)"""
    f = f + 1e-6; s = (f / 1500) ** 2; return 1 / (1 + (38 / f) ** 2) * (1 + (10 ** 0.2 - 1) * s / (1 + s))


def forca(pega, n=None):
    """volume percebido (LUFS), feito em pedaços de 30 s para não encher a memória; pega = matriz ou função (a, b) -> pedaço"""
    if n is None:
        x = pega; n = len(x); pega = lambda a, b: x[a:b]
    k = SR // 10; B = 30 * SR; P = SR; en = []
    for a in range(0, n, B):
        b = min(n, a + B); a0, b0 = max(0, a - P), min(n, b + P); z = np.asarray(pega(a0, b0), np.float32).reshape(b0 - a0, -1); X = np.fft.rfft(z, axis=0); fr = np.fft.rfftfreq(len(z), 1 / SR); X *= peso_k(fr)[:, None]; y = np.fft.irfft(X, len(z), axis=0)[a - a0:b - a0]
        en.append((y[:len(y) // k * k] ** 2).reshape(-1, k, y.shape[1]).mean(1).sum(1) * (2 if y.shape[1] == 1 else 1))
    b = np.convolve(np.concatenate(en), np.ones(4) / 4, "valid"); L = -0.691 + 10 * np.log10(b + 1e-12); q = b[L > -70]; g = -0.691 + 10 * np.log10(q.mean()) - 10; return -0.691 + 10 * np.log10(b[(L > -70) & (L > g)].mean())


def segura(x, teto=0.80):
    """segura só os picos, sem mudar o resto (olha 6 ms para a frente, solta macio)"""
    h = 48; n = len(x) // h * h; p = np.abs(x[:n]).reshape(-1, h, 2).max((1, 2)); g = np.minimum(1, teto / np.maximum(p, 1e-6)); r = 7; q = np.pad(g, r, "edge"); m = np.lib.stride_tricks.sliding_window_view(q, 2 * r + 1).min(1); w = np.hanning(2 * r + 1)[1:-1]; w /= w.sum(); m = np.convolve(np.pad(m, len(w) // 2, "edge"), w, "valid")
    s = np.empty_like(m); v = 1.0; so = 1 - math.exp(-1 / 70)          # volta ao normal em 70 ms
    for i, a in enumerate(m.tolist()):
        v = a if a < v else v + (a - v) * so; s[i] = v
    y = np.empty_like(x)
    for a in range(0, len(x), 40 * SR):
        b = min(len(x), a + 40 * SR); y[a:b] = x[a:b] * np.interp(np.arange(a, b), (np.arange(len(s)) + .5) * h, s).astype(np.float32)[:, None]
    return y, s


def pedacos():
    """cada parte já no volume do vídeo: voz, efeitos, lugares, música e o ar da sala"""
    v = np.load(SOM + "/voz.npy"); fx, lu, mu = (np.load(SOM + f"/{k}.npy", mmap_mode="r") for k in ("efeitos", "lugares", "musica")); V = forca(v)
    fala = np.clip(audio._media((audio._media(np.abs(v), int(.03 * SR)) > .01).astype(np.float32), int(.25 * SR)) * 1.5, 0, 1).astype(np.float32); gm = 10 ** ((V + MUSICA + 40) / 20)
    # na música de ninar, a parte sem narração aparece um pouquinho mais
    AU = ([E("musica") - .6, E("musica") + .3, T("h10", .1), T("h10", .7), T("h11", .0), T("h11", .3), T("h12", 3.9), T("h13", .5)], [0, 5.5, 5.5, 1.5, 1.5, 3.0, 3.0, 0])
    pm = lambda a, b: mu[a:b] * (gm * 10 ** ((np.interp(np.arange(a, b) / SR, *AU) - 4 * fala[a:b]) / 20)).astype(np.float32)[:, None]
    pl = lambda a, b: lu[a:b] * (1 - .35 * fala[a:b])[:, None]; pf = lambda a, b: fx[a:b] * (.75 * (1 - .45 * fala[a:b]))[:, None]
    ar = np.stack([faixa(20 * SR, 140, 900, 21), faixa(20 * SR, 140, 900, 22)], 1).astype(np.float32) * .010; return v, V, pf, pl, pm, ar


def sem_voz():
    """só música, efeitos e lugares, nos mesmos volumes do vídeo (para dublar em outra língua) -> build/ep8/som/musica_e_efeitos.wav"""
    v, V, pf, pl, pm, ar = pedacos(); z = np.load(SOM + "/partes.npz")["voz"]; u = v[::6][:len(z)]; k = np.abs(u) > .05; g = float(np.median(z[k] / u[k])); y = np.empty((N, 2), np.float32)
    for a in range(0, N, 40 * SR):
        b = min(N, a + 40 * SR); y[a:b] = (pf(a, b) + pl(a, b) + pm(a, b) + np.tile(ar, (2, 1))[:b - a]) * np.float32(g)
    f = int(.5 * SR); y[-f:] *= np.linspace(1, 0, f, dtype=np.float32)[:, None]; y, s = segura(y); grava(SOM + "/musica_e_efeitos.wav", y); print(f"sem voz: {forca(y):.1f} LUFS, pico {20 * math.log10(max(y.max(), -y.min())):.1f} dB, ganho {g:.3f}")


def mistura():
    v, V, pf, pl, pm, ar = pedacos(); x = np.empty((N, 2), np.float32); d = {k: np.empty(len(range(0, N, 6)), np.float32) for k in ("voz", "fx", "lu", "mu")}
    for a in range(0, N, 40 * SR):
        b = min(N, a + 40 * SR); pt = dict(voz=v[a:b, None], fx=pf(a, b), lu=pl(a, b), mu=pm(a, b)); x[a:b] = pt["voz"] + pt["fx"] + pt["lu"] + pt["mu"] + np.tile(ar, (2, 1))[:b - a]
        for k, z in pt.items():
            d[k][a // 6:a // 6 + len(range(a, b, 6))] = z[::6, 0]
    f = int(.5 * SR); x[-f:] *= np.linspace(1, 0, f, dtype=np.float32)[:, None]; g = 10 ** ((-14 - forca(x)) / 20)
    for _ in range(2):
        y, s = segura(x * np.float32(g)); g *= 10 ** ((-14 - forca(y)) / 20)
    y, s = segura(x * np.float32(g)); del x; print(f"voz {V:.1f} | efeitos {forca(pf, N):.1f} | lugares {forca(pl, N):.1f} | música {forca(pm, N):.1f} LUFS; tudo {forca(y):.1f}, pico {20 * math.log10(max(y.max(), -y.min())):.1f} dB; seguro em {100 * (s < .99).mean():.1f}% do tempo, no máximo {20 * math.log10(s.min()):.1f} dB")
    R = json.load(open(SOM + "/efeitos.json")); q = s.copy(); o = []
    while len(o) < 14 and q.min() < .63:
        i = int(q.argmin()); h = i * 48 / SR; o.append(f"{h:.1f}s {20 * math.log10(q[i]):.1f} dB ({min(R, key=lambda r: abs(r[0] - h))[1]})"); q[max(0, i - 500):i + 500] = 1
    print("   onde mais segurou:", "; ".join(o)); grava(SOM + "/final.wav", y); np.savez(SOM + "/partes.npz", **{k: z * np.float32(g) for k, z in d.items()})


def grava(f, x):
    with wave.open(f, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        for a in range(0, len(x), 40 * SR):
            w.writeframes((np.clip(x[a:a + 40 * SR], -1, 1) * 32767).astype(np.int16).tobytes())


if __name__ == "__main__":
    a = sys.argv[1:] or ["voz", "efeitos", "lugares", "musica", "mistura"]
    for k in a:
        globals()[k]()
