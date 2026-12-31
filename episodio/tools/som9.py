"""Som do EP09 completo: a voz do dono do canal, efeitos gravados de verdade, o ar de cada lugar, gaivotas e a música, tudo no quadro certo.

Uso: python3 tools/som9.py [voz] [efeitos] [lugares] [musica] [mistura]        (sem nada = tudo)
  as partes ficam em /dev/shm/som9 (memória: o disco é pequeno); "mistura" junta tudo nos volumes da prévia aprovada -> /dev/shm/som9/final.wav
"""
import sys, os, json, math, wave, hashlib
import numpy as np
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); sys.path[:0] = [os.path.join(ROOT, "src"), os.path.join(ROOT, "tools")]
import ep9_linha as LI, audio, trilha3d, previa9 as PV
from previa9 import filtra, media, faixa, grave, coracao, carretilha, bracada
SR = 48000; SOM = os.environ.get("SOM9", "/dev/shm/som9"); os.makedirs(SOM, exist_ok=True); FPS = 30
PL, F = LI.linha(); Q = {p["id"]: p for p in PL}; TOTAL = PL[-1]["q1"] / FPS; N = int(round(TOTAL * SR)); ABRE = PL[0]["q0"] / FPS      # a abertura (0 a 24,9 s) é a prévia aprovada
T = lambda p, d=0.0: Q[p]["q0"] / FPS + d                        # hora do vídeo: d segundos depois do começo do plano
D = lambda p: (Q[p]["q1"] - Q[p]["q0"]) / FPS
W = lambda c, w, n=0: F[c][0] + LI.palavra(c, w, n)              # hora do vídeo em que começa uma palavra
E = lambda c: F[c][1]                                            # fim de uma fala
r = lambda p, c, w, n=0: W(c, w, n) - T(p)                       # a mesma coisa, contada do começo do plano
AGUA = {"mar_recife", "mar_azul", "mar_cidade", "mar_fundo", "escritorio"}


def le(f):
    with wave.open(f) as w:
        return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768


poe = PV.poe


# ================================================================ vozes
ABERTURA = (("pudesse", 0.15), ("eita", 3.60), ("prende", 4.97), ("ue", 9.12), ("consegui", 9.91), ("mar", 11.75), ("peixe_", 14.47), ("problema", 16.68), ("fundo", 17.73), ("alguem", 21.03), ("eagora", 23.04))
CORTE = {"eita", "ue", "consegui"}                               # pedaços das gravações de verdade
FORTE = dict(consegui=0.8, eita=0.5, alguem=-1.0, espera=-1.5, continua=-1.5, faz50=-1.2, naoachou=-1.5, escrevi=-1.5, faltou=-1.0, guardou=-1.2, ainda=-1.5, cresceu1=-1.0, tudoperde=-1.0, elequem=-0.8, ninguem=-1.0, carta1=-1.0, carta2=-1.2, carta3=-1.0,
             pramim=-1.5, vezes=-1.0, vcresceu=-1.0, encolheu=-1.2, demora=-1.5, pontinha=-1.0, poe=-1.2, saudade=-0.8, copo=-1.5, cuidado=-1.0, desce=-1.0, chao=-1.0, navio=-0.8, puxa=0.8, prova=0.6, prova2=0.6, corre3=0.8, quebra=0.8, pular=0.8,
             pulou=0.8, um=0.8, emeu=0.8, like1=0.5, like2=0.5, agora=0.6)


def voz():
    """todas as falas no lugar, com o mesmo volume da prévia; a emoção pode ser um pouco mais baixinha ou mais forte"""
    y = np.zeros(N, np.float32); eco = np.zeros((int(ABRE + 4) * SR, 2), np.float32); R_ = []
    V = float(np.median([trilha3d.forca(np.concatenate([le(f"{ROOT}/build/ep9/voz/{c}.wav"), np.zeros(SR // 5, np.float32)])) for c in PV.R.FALAS]))
    for c, a, f in [(c, a, f"{ROOT}/build/ep9/voz/{c}.wav" if c in CORTE else f"{LI.VOZ}/{c}.wav") for c, a in ABERTURA] + [(c, F[c][0], f"{LI.VOZ}/{c}.wav") for c in F]:
        x = le(f); L = trilha3d.forca(np.concatenate([x, np.zeros(SR // 5, np.float32)])); g = float(np.clip(0.85 * (V + FORTE.get(c, 0.0) - L), -7, 7)); p = np.abs(x).max() * 10 ** (g / 20)
        if p > 0.95:
            g -= 20 * math.log10(p / 0.95)
        poe(y, a, x, 10 ** (g / 20)); R_.append((c, round(L, 1), round(g, 1)))
        if c == "alguem" and a < ABRE:                           # lá no fundo a pergunta volta
            for k, (d, v, q) in enumerate(((0.30, 0.22, -0.6), (0.60, 0.13, 0.6), (0.92, 0.07, -0.4))):
                poe(eco, a + d, filtra(x, 200, 1900 - 350 * k), 10 ** (g / 20) * v, q)
    np.save(SOM + "/voz.npy", y); np.save(SOM + "/eco.npy", eco); l = np.array([q[1] for q in R_]); print(f"voz: alvo {V:.1f} LUFS; {len(R_)} falas de {l.min():.1f} a {l.max():.1f} (mediana {np.median(l):.1f}); todas juntas {forca(y):.1f}"); print("   mais mexidas:", sorted(R_, key=lambda q: -abs(q[2]))[:10])


# ================================================================ sons feitos aqui
_t = lambda d: np.arange(int(d * SR)) / SR


def vento_que_passa(d, f0, f1, seed=1, meio=0.5):
    """um 'fuuu' macio cujo som vai de f0 até f1"""
    n = int(d * SR); u = np.arange(n) / n; y = np.zeros(n)
    for k in range(6):
        q = k / 5; c = f0 * (f1 / f0) ** q; y += faixa(n, c * 0.72, c * 1.38, seed + k) * np.exp(-0.5 * ((u - q) / 0.17) ** 2)
    e_ = np.where(u < meio, np.sin(np.pi / 2 * u / meio) ** 2, np.cos(np.pi / 2 * (u - meio) / (1 - meio)) ** 2); return (y * e_ * 0.7).astype(np.float32)


def acorde(notas, passo, inst="harpa", dur=1.8, g=1.0):
    """algumas notas de verdade, para efeitos com música dentro"""
    y = np.zeros(int((passo * len(notas) + dur + 0.9) * SR), np.float32)
    for k, m in enumerate(notas):
        poe(y, k * passo, trilha3d.nota(inst, m, dur).astype(np.float32) * g)
    return y


def folego_volta():
    """o fôlego dele voltando: harpa no tema do mar, uma nota que cresce e um ar quente"""
    y = acorde((43, 55, 62, 67, 71, 74, 79, 83), 0.085, "harpa", 2.2, 0.80); v = trilha3d.nota("viola", 67, 2.2) * 0.5 + trilha3d.nota("viola", 71, 2.2) * 0.4; k = min(len(v), len(y)); y[:k] += v[:k].astype(np.float32); a = vento_que_passa(1.6, 380, 1700, 31, 0.6) * 0.22; y[:len(a)] += a; return y


def rebobina(d):
    """a fita voltando: o próprio som da abertura, de trás para a frente e bem rápido"""
    v = np.load(SOM + "/voz.npy", mmap_mode="r")[int(3.4 * SR):int(24.6 * SR)][::-1]; n = int(d * SR); u = np.linspace(0, 1, n); q = 0.35 + np.sin(np.pi * u); k = np.interp(np.cumsum(q), [0, q.sum()], [0, len(v) - 1]); x = np.interp(k, np.arange(len(v)), v)
    x = audio.lp_fast(x.astype(np.float32), 2400); x = x / (np.abs(x).max() + 1e-9) * 0.5 + vento_que_passa(d, 1500, 380, 8, 0.3)[:n] * 0.4; x[-SR // 20:] *= np.linspace(1, 0, SR // 20); return x.astype(np.float32)


def apito():
    """o apito do fiscal, debaixo d'água: abafado e grosso, nada de agudo"""
    d = 0.52; t = _t(d); f = 830 * (1 + 0.035 * np.sign(np.sin(2 * np.pi * 27 * t))) * (1 - 0.10 * np.exp(-t / 0.03)); ph = 2 * np.pi * np.cumsum(f) / SR; a = np.clip(t / 0.02, 0, 1) * np.clip((d - t) / 0.10, 0, 1) * (0.7 + 0.3 * np.sin(2 * np.pi * 27 * t)); return filtra(((np.sin(ph) + 0.25 * np.sin(2 * ph)) * a * 0.45 + faixa(len(t), 600, 1300, 5) * a * 0.18).astype(np.float32), None, 1300)


def bate(f, d, ruido=0.4, dec=0.02, seed=1):
    """uma batidinha seca (dentes, tesoura, madeira): f = tom, dec = quanto dura"""
    t = _t(d); x = np.sin(2 * np.pi * f * t) * np.exp(-t / dec) + 0.5 * np.sin(2 * np.pi * f * 1.62 * t + 1) * np.exp(-t / (dec * 0.6)) + ruido * faixa(len(t), f * 0.8, f * 2.6, seed) * np.exp(-t / (dec * 0.5)); return (x * np.clip(t / 0.001, 0, 1) * 0.45).astype(np.float32)


def tesoura():
    """clic-clac das pinças do caranguejo"""
    y = np.zeros(int(0.30 * SR), np.float32); poe(y, 0.0, bate(620, 0.10, 0.9, 0.014, 3)); poe(y, 0.10, bate(840, 0.10, 0.9, 0.012, 4)); return filtra(y, None, 2600)


def treme_dentes(d=0.9, seed=7):
    y = np.zeros(int((d + 0.1) * SR), np.float32); t = 0.0; g = np.random.default_rng(seed)
    while t < d:
        poe(y, t, bate(560 + 80 * g.random(), 0.05, 0.5, 0.007, 5), (0.5 + 0.5 * g.random()) * math.sin(math.pi * min(1, t / d + 0.15)) ** 0.5); t += 0.062 + 0.012 * g.random()
    return filtra(y, None, 2200)


def motor(d=3.4):
    """o ônibus-sardinha: bolhas no ritmo de um motorzinho"""
    x = audio.get_sfx("bolhas_tubo"); x = np.interp(np.arange(0, len(x) - 1, 2 ** (-7 / 12)), np.arange(len(x)), x)[:int(d * SR)].astype(np.float32); t = np.arange(len(x)) / SR; return filtra(x * (0.35 + 0.65 * np.clip(np.sin(2 * np.pi * 7.5 * t), 0, 1)).astype(np.float32) + faixa(len(x), 60, 170, 9) * 0.16, None, 900)


def vidro_quebra():
    """o aquário se partindo: vidro de verdade em vários tamanhos, sem agudo de doer"""
    y = np.zeros(int(1.5 * SR), np.float32); x = audio.get_sfx("vidro_toque"); g = np.random.default_rng(4); poe(y, 0.0, audio.get_sfx("estalo"), 1.6); poe(y, 0.0, audio.get_sfx("baque1")[3000:], 0.8)
    for k in range(17):
        s = 2 ** (g.uniform(-9, 4) / 12); z = np.interp(np.arange(0, len(x) - 1, s), np.arange(len(x)), x).astype(np.float32); poe(y, 0.015 + 0.62 * g.random() ** 2.2, z, g.uniform(0.18, 0.55))
    return filtra(y, None, 4200)


def raio():
    """o estalo da luz pouco antes do trovão"""
    n = int(0.35 * SR); return (faixa(n, 250, 2400, 13) * np.exp(-np.arange(n) / SR / 0.07) * 0.6).astype(np.float32)


CRIA = dict(coracao=coracao, grave=grave, carretilha=carretilha, bracada=bracada, bracada2=lambda: bracada(0.5, 2), bracada3=lambda: bracada(1.3, 3), folego_volta=folego_volta, apito=apito, tesoura=tesoura, treme_dentes=treme_dentes, motor=motor, vidro_quebra=vidro_quebra, raio=raio,
            dente=lambda: filtra(bate(610, 0.09, 0.7, 0.012, 8), None, 2400), madeira=lambda: filtra(bate(190, 0.16, 0.7, 0.03, 9), None, 1500), brilho=lambda: acorde((67, 71, 74, 79), 0.055, "harpa", 1.1, 0.7), brilho2=lambda: acorde((60, 64, 67, 72), 0.06, "harpa", 1.3, 0.7),
            pergunta=lambda: acorde((55, 60), 0.16, "belisca", 0.7, 0.8), sai_ar=lambda: vento_que_passa(0.9, 900, 300, 12, 0.3), afunda=lambda: vento_que_passa(1.5, 620, 130, 14, 0.3), luz=lambda: vento_que_passa(0.9, 300, 1100, 15, 0.7), vento_curto=lambda: vento_que_passa(0.45, 1200, 380, 16, 0.4), rebobina=lambda: rebobina(min(2.15, D("a1") - r("a1", "filme", "filme") - 0.28)))
_G = {}


def som(nome):
    if nome not in _G:
        _G[nome] = np.asarray(le(os.path.join(ROOT, "build", "voz_ep03", "risos", nome[5:] + ".wav")) if nome.startswith("riso_") else CRIA[nome]() if nome in CRIA else audio.get_sfx(nome), np.float32)
    return _G[nome]


# ================================================================ efeitos, plano por plano
EV = []; _pr = np.random.default_rng(9); SECO = 1.45; MOLHADO = ("bolha", "bracada", "mergulho", "splash", "agua_", "afunda", "apito", "motor", "tesoura", "coracao", "grave")


MACIO = (("nilo", "ponto"), ("emponto", "ponto"))                 # palavras baixinhas em que um passo batia bem em cima: ali o barulho fica mais fraco


def e(p, d, nome, g, pan=0.0, lp=None, tom=0.0, dura=None, de=0.0, sobe=0.0):
    """p = plano, d = segundos dentro dele; lp = abafa; tom = semitons; dura = corta (macio) depois de tantos segundos; de = pula o começo da gravação; sobe = entrada macia. Dentro d'água tudo que não é água fica abafado"""
    if lp is None and Q[p]["cen"] in AGUA and not nome.startswith(MOLHADO):
        lp = 2000
    EV.append((T(p, d), nome, g * (1.0 if Q[p]["cen"] in AGUA else SECO), pan, lp, tom, dura, de, sobe))


def bolhinhas(p, a, b, n, g=0.30, pan=0.0, tom=3):
    """bolhinhas soltas, uma por uma, entre a e b"""
    for k in range(n):
        e(p, a + (b - a) * (k + float(_pr.random())) / n, f"bolha{1 + k % 2}", g * float(_pr.uniform(0.7, 1.1)), pan + float(_pr.uniform(-.25, .25)), None, tom + int(_pr.integers(-3, 5)))


def sopro(p, d, g=0.8, pan=0.0, dura=1.1, tom=0, lp=None, de=0.2):
    """um punhado de bolhas"""
    e(p, d, "bolhas_sopro", g, pan, lp or 4200, tom, dura, de)


def nada(p, tt, g=0.55, pan=0.3, lp=1000):
    """braçadas"""
    for k, t in enumerate(tt):
        e(p, t, "bracada" if k % 2 else "bracada2", g, pan * (-1) ** k, lp, k % 3)


_ult = {}


def passo(p, t, g=0.5, tipo="tenis", x=0.0, tom=0.0, lp=None):
    k = {"tenis": 7, "poca": 6, "chinelo": 4}[tipo]; j = int(_pr.integers(1, k + 1)); j = j % k + 1 if j == _ult.get(tipo) else j; _ult[tipo] = j; e(p, t, f"{tipo}{j}", g * float(_pr.uniform(0.86, 1.08)), x, lp, tom + float(_pr.uniform(-0.7, 0.7)))


def passos(p, tt, g=0.5, tipo="tenis", x0=0.0, x1=None, madeira=False, tom=0.0, lp=None):
    """passos nas horas tt; madeira = no píer, com o oco das tábuas"""
    n = max(1, len(tt) - 1)
    for i, t in enumerate(tt):
        x = x0 + ((x0 if x1 is None else x1) - x0) * i / n; passo(p, t, g, tipo, x, tom - (3 if madeira else 0), lp)
        if madeira:
            e(p, t, "madeira", g * 0.45 * float(_pr.uniform(0.8, 1.1)), x, None, float(_pr.uniform(-2, 1)))


de_a = lambda a, b, c: list(np.arange(a, b + 1e-6, c))


def plop(p, d, g=0.5, pan=0.0, tom=0):
    """uma coisa pequena caindo no mar"""
    e(p, d, "splash_limpo", g * 0.55, pan, 5200, 5 + tom, 0.8); e(p, d, "bolha2", g * 0.8, pan, None, -4 + tom); e(p, d + 0.02, "agua_bate", g * 0.5, pan, 3500, 2 + tom, 0.5)


def tchibum(p, d, g=1.0, pan=0.0):
    """gente caindo no mar"""
    g /= SECO if Q[p]["cen"] not in AGUA else 1
    e(p, d, "mergulho", 1.05 * g, pan); e(p, d + 0.01, "splash_limpo", 0.70 * g, pan, 6500); e(p, d + 0.01, "grave", 0.55 * g, pan)


def confete(p, d, g=0.5, pan=0.0):
    e(p, d, "pop", 0.42 * g, pan, 1900, -7); e(p, d + 0.02, "papel_amassa", 0.9 * g, pan, 5200, 2, 0.7); e(p, d + 0.05, "estalo", 0.7 * g, -pan, 5000)


def salto(p, tt, g=0.35, madeira=False, x=0.0):
    """a turma pulando de alegria: os pés chegando no chão"""
    for k, t in enumerate(tt):
        passos(p, [t], g, "tenis", x + 0.25 * (-1) ** k, None, madeira)


def soco(p, tl, ti, tc=None, agua=False):
    """o personagem principal batendo no LIKE e no INSCREVER-SE"""
    for t, s, x in ((tl, "soco_mao1", -.30), (ti, "soco_mao2", .30)):
        if agua:
            e(p, t - .42, "bracada2", .85, x, 1100, -2); e(p, t - .015, s, 1.9, x * .6, 2600, -2); e(p, t - .005, "baque3", 1.1, x * .6, 1300, -2, None, .06); sopro(p, t + .02, .65, x, .9, 2); e(p, t, "grave", .35)
        else:
            e(p, t - .20, "zunido1", .42, x); e(p, t - .015, s, 2.1, x * .6); e(p, t - .075, "baque3", 1.15, x * .6); e(p, t + .05, "estalo", .5, x, 5000)
    if tc is not None:
        e(p, tc - .02, "bolha2" if agua else "estalo", .55, 0, None, 3 if agua else 0)
    e(p, ti + .30, "torcida", .13, 0, 900 if agua else 4200, 0, 2.4, 0, .4)


def tabela():
    """a lista de todos os sons do episódio (as horas vêm das falas e dos movimentos das cenas)"""
    EV.clear(); w = r
    # ------------------------------------------------ gancho e título
    sopro("g1", .15, .45, -.5, .9, 0, 2600); x = w("g1", "chama", "liga"); e("g1", x - .38, "bracada2", .50, .2, 900); e("g1", x + .43, "tique1", .55, .1, 1500, -3); e("g1", x + .57, "tique1", .55, .1, 1500, -6)
    for d in (.30, 1.18, 2.05, 2.90):
        e("g1", d, "coracao", .55)
    e("g2", .35, "bicho_fundo", .40, .3, 700, -3, 2.6, .6, .3); e("g2", 1.48, "palpebra", .62, .1, 1500, -2, .7); e("g2", 1.50, "grave", .40); e("g2", 2.97, "palpebra", .55, .1, 1300, -4, .6)
    for k, d in enumerate((.15, .95, 1.75, 2.50, 3.22, 3.90)):
        e("g2", d, "coracao", .50 + .04 * k)
    e("tit", 0, "bolhas_sopro", .95, 0, 5200, 0, 1.6); e("tit", 0, "bracada", .60, 0, None, 2); e("tit", .05, "bolhas_tubo", .42, 0, 3600, 2, 2.7, .5)
    for k, d in enumerate((.10, .32, .56, .86)):
        e("tit", d, "bolha2", .60, -.3 + .2 * k, None, k * 2)
    e("tit", 2.55, "bracada", .55, 0, None, 3)
    # ------------------------------------------------ hoje de manhã
    x = w("a1", "filme", "filme"); e("a1", x - .05, "tique2", .75, 0, 3000, -2); e("a1", x + .22, "rebobina", .60, 0, None, 0, None, 0, .08)
    passos("a2", (.27, .50, .73, .97, 1.23, 1.47, 1.70), .50, "tenis", -.3, .2); passos("a3", de_a(.50, 5.2, .47), .42, "tenis", -.45, .35); passos("a4", (.07, .40, .73, 1.07), .46, "tenis", -.2, .3); passos("a5", (.13, .43, .73), .42, "tenis", -.2, 0); e("a5", .98, "miado", .40, .35, 5200)
    passos("a6", (.43, .83, 1.23, 1.63, 2.07, 2.47, 2.87, 3.27, 3.70, 4.10, 4.50, 4.90, 5.33), .72, "chinelo", -.4, .4)
    e("a7", .92, "vento_curto", .30, .1); e("a7", 1.49, "zunido2", .55, 0, 4500); e("a7", 1.47, "chinelo2", .55, .1); plop("a7", 2.23, .75, -.45); passos("a7", (2.23, 2.70, 3.13), .60, "chinelo", .1, .1, True)
    e("a8", .05, "riso_luciana", .42, .1, 6000, 0, 2.35); e("a8", 2.32, "pop", .26, .1, 1800, -5); e("a8", 2.36, "zunido3", .50, .2, 4800); plop("a8", 3.68, .60, -.3)
    e("a9", .10, "riso_lara", .24, -.5, 4200, 0, 2.6); e("a9", .55, "splash_limpo", .20, -.55, 3000, 4, .8); e("a9", 1.45, "agua_bate", .30, .5, 3000, 2); e("a9", 2.05, "splash_limpo", .18, .5, 2800, 5, .7); e("a9", 2.57, "agua_bate", .62, 0, 4000, -1); e("a9", 3.40, "riso_davi_curta", .22, .5, 4200)
    e("a10", 0, "chuva_calha", .52, 0, 4200, 3, None, 1.0, .05); e("a10", .02, "gotas_chuva", .34, .2, 4500, 0, D("a10")); e("a10", .75, "borracha", .34, .1, 2600, 4, .55)
    passos("a11", de_a(.27, 5.0, .27)[::2], .46, "tenis", -.3, .1, True, -2); e("a11", 5.35, "papel_amassa", .30, .1, 4200, -1, .7)
    e("a12", .28, "zunido3", .55, -.1, 4500); plop("a12", 1.38, .78, -.35); salto("a13", (.63, 1.26, 1.89), .20, True); e("a13", 1.62, "pano_real", .22, 0, 3200, 0, .5)
    e("a14", 1.70, "vento_curto", .24, .1); e("a14", 1.83, "bate_mao", .42, .1, 3000, -4); e("a14", 1.92, "balanco_range", .22, .2, 2200, 3, .5)
    x = w("a15", "cuidado", "tudo"); e("a15", x - .1, "grave", .50); e("a15", x + .1, "bicho_fundo", .34, 0, 420, -5, 2.6, .5, .4)
    e("a16", 1.36, "bolha2", .60, -.3, None, -3); e("a16", 1.38, "carretilha", .34, -.2); e("a16", 1.42, "balanco_range", .40, .1, 2600, -2, .6); passos("a16", (1.62, 1.86, 2.10, 2.30), .42, "tenis", .1, -.1, True); e("a16", 2.05, "carretilha", .30, -.2); e("a16", 2.55, "zunido1", .62, -.1); e("a16", 2.60, "pano_voa", .40, .2, 5000, 2, .6)
    e("a17", 0, "vento_curto", .30, 0, 1500, -4); e("a17", 4.18, "zunido1", .52, 0, 3800, -4, .7); tchibum("a17", 4.82, 1.0)
    e("a18", 0, "bolhas_sopro", 1.0, 0, 4200, -2, 1.6); e("a18", .05, "bolhas_tubo", .42, 0, 2800, 0, 2.0, .5); e("a18", .10, "bracada", .55, .2); x = w("a18", "folego", "vai"); e("a18", x, "sai_ar", .42, .1, 1600); e("a18", x + .05, "borracha", .34, .1, 1700, -5, .9); bolhinhas("a18", x, x + .9, 5, .30, .1); e("a18", x + 1.05, "bolha2", .95, .15, None, -9)
    bolhinhas("a19", .3, 1.7, 4, .22); e("a19", 2.34, "bolha2", .60, 0, None, -10); e("a19", 2.36, "afunda", .62, 0, 900); e("a19", 2.40, "grave", .45)
    # ------------------------------------------------ o lado bom
    x = w("b1", "respira", "respira"); e("b1", x - .05, "bracada", .65, 0, 800, 3); e("b1", x + .05, "folego1", .40, 0, 1200, -2); sopro("b1", x + .85, .75, 0, 1.0, 1); e("b1", 2.90, "pipoca_come", .85, 0, 1500, -2, 1.3, .7); bolhinhas("b1", 3.0, 4.4, 4, .26); e("b1", 4.9, "bolha1", .34, .1, None, 5)
    e("b2", .02, "bracada2", .80, -.5, None, 4); e("b2", .14, "apito", .42, -.2); sopro("b2", .12, .42, -.3, .7, 3); bolhinhas("b2", 1.2, 3.2, 4, .20, -.2)
    e("b3", .1, "bracada2", .40, .3, 900); e("b3", 3.05, "bate_mao", .85, .1, 1800, -3); e("b3", 3.07, "papel_puxa", .60, .1, 2200); bolhinhas("b3", 3.1, 3.6, 3, .26)
    e("b4", 2.30, "borracha", .62, -.1, None, -4, .75, .33); e("b4", 2.34, "grave", .42); sopro("b4", 2.36, .52, -.1, .8, 3)
    e("b5", 1.06, "borracha", .34, 0, 2400, 5, .30, .33); e("b5", 1.34, "bolha2", .62, 0, None, 1); e("b5", 1.56, "bolha1", .44, .1, None, 4); x = E("prova1") - T("b5")
    for k, q in enumerate((.12, .28, .44)):
        e("b5", x + q, "bolha2", .55, -.4 + .4 * k, None, 2 + 2 * k); e("b5", x + q, "bracada2", .30, -.4 + .4 * k, 1200, 4)
    x = w("b6", "prova2", "direita")
    for k in range(5):
        e("b6", x + .10 * k, "bracada2", .50, -.2 + .22 * k, 1500, 3 + k % 3)
    e("b6", x + .1, "bolhas_tubo", .32, .3, 2600, 2, 1.0, 1.0); e("b6", x + .35, "bracada", .60, -.4, 900, -2); e("b6", 5.72, "baque1", .95, 0, 1300, -1); e("b6", 5.77, "grave", .40); sopro("b6", 5.78, .75, 0, 1.0, 1)
    x = E("prova3") - T("b7")
    for k, q in enumerate((.10, .27, .44)):
        e("b7", x + q, "bolha1", .42, -.15 + .15 * k, None, -3)
    e("b7", w("b7", "qualera", "qual") - .05, "bolha2", .30, 0, None, -6); e("b8", 1.40, "bracada2", .55, 0, 1100, 2); e("b8", 1.70, "baque3", 1.20, 0, 1500, -2); e("b8", 1.78, "grave", .40); sopro("b8", 1.80, .60, 0, 1.0, 2); e("b8", 1.95, "torcida", .12, 0, 800, 0, 1.2, 0, .2)
    e("b9", .42, "papel_puxa", .55, 0, 2400, 0, .5); e("b9", 2.25, "brilho", .52, 0, 3000)
    soco("b10", w("b10", "like1", "like") + .10, w("b10", "like1", "inscreve") + .12, w("b10", "like1", "comenta") + .1, True); nada("b10", (.3, 1.4, 2.5, 3.6, 4.7), .30, .3, 700)
    e("b11", .02, "luz", .40, 0, 1500); sopro("b11", .3, .35, .5, 1.2, 3, 2600); e("b11", 1.1, "bracada", .42, -.6, 900, -3); e("b11", 2.0, "motor", .34, .5, 700, 4, 1.8, 0, .4); e("b11", 2.9, "bracada2", .40, .6, 1000, 2)
    e("b12", 0, "motor", .85, -.1, None, 0, D("b12"), 0, .10); e("b12", 1.0, "bracada3", .55, .3, 700, -3); e("b12", 2.7, "bolha2", .5, .2, None, -5); e("b12", 2.95, "bolha2", .5, .2, None, -5)
    e("b13", .78, "borracha", .62, 0, 2200, -2, .45, .33); e("b13", 1.12, "bolha2", .60, 0, None, 3); bolhinhas("b13", 1.2, 2.2, 3, .24)
    for d in (3.43, 3.85, 4.27):
        e("b14", d, "tesoura", .62, .1)
    bolhinhas("b14", .4, 2.8, 4, .20); x = w("b15", "siga", "siga"); e("b15", x - .1, "bracada2", .50, .2, 1100, 3); e("b15", x + .35, "bracada", .75, .55, None, 2); sopro("b15", x + .40, .50, .55, .9, 3)
    e("b16", .02, "baque2", .62, 0, 700, -2); e("b16", .1, "borracha", .20, -.2, 700, -9, 1.6, 0, .3); e("b16", 1.9, "borracha", .20, .1, 700, -9, 1.6, 0, .3); bolhinhas("b16", .8, 3.2, 3, .20)
    e("b17", .1, "bicho_fundo", .85, 0, 900, -2, 4.6, .4, .5); e("b17", .1, "grave", .50, 0, None, -3); e("b17", .3, "bracada3", .75, -.2, 600, -4); e("b17", 2.0, "bracada3", .70, .2, 600, -5); e("b17", 3.4, "bracada3", .60, -.2, 600, -4); sopro("b17", 1.2, .40, .2, 1.6, -2, 2600)
    e("b18", 0, "splash_limpo", .72, 0, 6000, -2); e("b18", .0, "mergulho", .60, 0, 5000, 2, 1.2); e("b18", .02, "fonte_agua", .45, 0, 5200, 0, 1.4); e("b18", .30, "zunido1", .60, .1); e("b18", 1.5, "vento_curto", .34, 0, 2400); e("b18", 2.3, "zunido1", .42, 0, 3600, -5, .6); e("b18", 2.86, "splash_limpo", .55, 0, 4500, 0, .24)
    # ------------------------------------------------ o fôlego perdido
    e("c1", .10, "splash_limpo", .75, 0, 5500, 1, 1.4); e("c1", .5, "agua_bate", .40, .3, 3500); x = w("c1", "puxaar", "puxa"); e("c1", x, "folego2", .75, 0, 4200)
    for d, s in ((3.78, 0), (4.23, 2), (4.63, 4)):
        e("c1", d, "folego1", .72, 0, 4200, s, .42)
    e("c2", .55, "agua_bate", .75, 0, 3600, -2); e("c2", .62, "bolhas_sopro", .60, 0, 3000, 0, .9); x = w("c2", "desaprendeu", "desaprendeu"); e("c2", x, "splash_limpo", .55, 0, 5000, 4, .9); e("c2", x + .15, "folego2", .55, 0, 4200, 1); e("c2", 3.60, "agua_bate", .70, 0, 3600, -3); e("c2", 3.66, "bolhas_sopro", .5, 0, 3000, 0, .34)
    e("c3", .30, "latido", .34, .4, 4500); e("c3", .75, "latido", .28, .4, 4500, 1); e("c3", w("c3", "mao", "estica") - .05, "splash_limpo", .46, -.2, 4800, 5, .8); e("c3", w("c3", "mao", "estica") + .5, "gota_cai", .40, -.2)
    salto("c4", (1.47, 1.93, 2.40, 2.83, 3.27, 3.73), .42, True, .1); passos("c4", (3.97, 4.20, 4.43, 4.67, 4.90), .42, "tenis", .1, .5, True); e("c4", 2.6, "agua_bate", .35, -.3, 3000)
    nada("c5", (.3, 1.5), .35, .3, 800); x = w("c5", "tudoperde", "fundo") if LI.palavra("tudoperde", "fundo") else 3.0; e("c5", x - .1, "grave", .55); e("c5", x, "bicho_fundo", .36, 0, 380, -6, 2.8, .5, .5); bolhinhas("c5", .5, 2.4, 3, .22)
    for k, (d, p_) in enumerate(((.98, .5), (1.04, -.6), (1.11, .7), (1.18, -.4), (1.26, .6), (1.35, -.7))):
        e("c6", d, "bracada2", .55, p_, 1500, 4 + k % 4)
    e("c6", .95, "bolhas_tubo", .34, 0, 2600, 2, .9, 1.0); bolhinhas("c6", 2.0, 3.6, 3, .18)
    e("c7", 4.05, "grave", .45, 0, None, 3); e("c7", 4.10, "luz", .34, 0, 1300)
    for k in range(6):
        e("c7", .6 + .8 * k, "tique1", .26, .1 if k % 2 else -.1, 1100, -5)
    e("c8", .3, "treme_dentes", .40, 0, None, 0, .8); e("c8", 1.80, "madeira", .85, .3); e("c8", 1.86, "balanco_range", .20, .3, 1800, 1, .5); e("c8", 2.7, "agua_bate", .30, -.2, 2800)
    e("c9", .4, "bracada2", .40, .2, 900); e("c9", 2.62, "bracada", .95, 0, None, -1); e("c9", 2.68, "bolhas_sopro", .85, 0, 3600, 0, 1.0); e("c9", 3.1, "bracada", .60, .2, 900, -3)
    # ------------------------------------------------ descendo para o fundo
    for k, x in enumerate(("dez", "vinte", "trinta", "cinquenta", "cem", "mil")):
        d = w("d1", "dez", x); e("d1", d, "bolha2", .52, -.2 + .08 * k, None, 2 - 3 * k); e("d1", d, "grave", .10 + .08 * k, 0, None, 2 - 1.5 * k)
    e("d1", .1, "bracada", .55, .3, 900); e("d1", 1.7, "bracada", .55, -.3, 800, -2); e("d1", 3.3, "bracada", .50, .3, 700, -3)
    e("d2", .95, "treme_dentes", .75); e("d2", 1.9, "bolha1", .3, .1, 1500, -2); x = w("d3", "lanterna", "acabar")
    e("d3", .3, "bracada2", .35, .2, 700, -3)
    for k, q in enumerate((0, .22, .50, .95, 1.10)):
        e("d3", x + q, "tique1", .46, .1, 1500, -2 - k % 2)
    x = w("d3", "pilha", "pilha") + .10; e("d3", x, "tique2", .80, .1, 1500, -5); e("d3", x + .02, "grave", .42); e("d3", x + .5, "coracao", .5)
    e("d4", .05, "baque2", .50, 0, 420, -4); sopro("d4", .1, .34, 0, 1.2, -3, 1800); e("d4", 1.6, "bracada3", .55, 0, 600, -3); e("d4", 4.36, "baque2", .55, 0, 420, -5); e("d4", 4.42, "bolha2", .34, .1, 1600, -6); e("d4", 5.6, "coracao", .5)
    e("d5", .45, "balanco_range", .62, -.4, 700, -9, 1.6); e("d5", 2.0, "porta_range", .50, .4, 600, -10, 2.0); e("d5", 3.3, "balanco_range", .52, .2, 650, -11, 1.4); e("d5", .2, "grave", .40, 0, None, -2)
    e("d6", .04, "palpebra", .85, .1, 1800, -2, .8); e("d6", .10, "grave", .60); e("d6", .16, "bicho_fundo", .56, .15, 900, -2, 2.1, .7)
    for d in (.97, 1.53, 2.13, 2.73, 3.33, 3.90, 4.50, 5.10):
        e("d6", d, "baque2", .42, 0, 380, -4); e("d6", d + .28, "coracao", .42)
    e("d6", 3.45, "palpebra", .5, .1, 1400, -4, .5); sopro("d6", .9, .45, 0, 1.0, 3)
    e("d7", .40, "porta_bate", 1.15, 0, 1500, -3); e("d7", .42, "grave", .65); sopro("d7", .5, .40, 0, 1.0, 0); e("d7", 2.30, "porta_range", .34, .1, 1200, -5, 1.0); e("d7", 3.6, "ofega", .5, 0, 1200, -1, 1.6)
    for d in (.19, .55, .87):
        e("d8", d - .03, "soco_mao3", 1.5, 0, 1200, -5); e("d8", d, "madeira", 1.1, 0, None, -3)
    e("d8", 4.0, "porta_range", .72, 0, 1300, -6, 2.2); e("d8", 4.05, "luz", .34, 0, 1100)
    for k, d in enumerate((.10, .30, .50)):
        e("d9", d, "tique2", .80, -.3 + .3 * k, 1800, -4); e("d9", d, "grave", .12, 0, None, 5)
    # ------------------------------------------------ Achados e Perdidos do Mar
    e("e1", 1.9, "luz", .34, 0, 1300); e("e1", 2.36, "tique2", .60, .1, 1500, -5); sopro("e1", .2, .30, .4, 1.2, -1, 2200)
    e("e2", .25, "bracada", .55, .2, 900); passos("e2", (.77, 1.17, 1.57, 1.97, 2.37, 2.77, 3.13), .34, "tenis", -.2, .1, False, -4, 600); e("e2", 4.60, "borracha", .46, .2, 1300, -5, .9)
    e("e3", .08, "papel_puxa", .85, 0, 2600, 0, .5); confete("e3", 1.99, .9); e("e3", 2.02, "brilho", .40, 0, 2600)
    e("e4", .3, "vento_curto", .3, -.5, 700, -6); e("e4", .6, "bracada3", .50, -.4, 500, -6); e("e4", 2.4, "bracada3", .50, .3, 500, -6); e("e4", 4.2, "bolha1", .34, 0, None, -4)
    for k, d in enumerate((2.07, 2.30, 2.55, 2.80)):
        e("e5", d, "borracha", .34, -.4 + .27 * k, 1500, -4 + k, .5, .3)
    for k, (d, s) in enumerate(zip((3.22, 3.74, 4.64, 5.34, 6.12, 6.86, 7.60, 8.42), (0, 2, 4, 5, 7, 9, 11, 12))):
        e("e5", d, "bolha2", .62, -.5 + .14 * k, None, s - 4); e("e5", d, "bracada2", .24, -.5 + .14 * k, 1000, 2)
    confete("e5", 10.11, 1.0); e("e5", 10.15, "brilho", .5, 0, 2800)
    for c, s, g, t_ in (("chave", "talheres", .40, -3), ("oculos", "vidro_toque", .55, -5), ("celular", "baque1", .55, 3), ("chinelo", "chinelo3", .95, 0)):
        try:
            d = w("e6", "chinelo", c)
        except Exception:
            continue
        e("e6", d - .12, s, g, .1, 2200, t_, .6); e("e6", d - .12, "bolha1", .30, .1, None, 2)
    x = w("e6", "umpe", "um") if not LI.palavra("umpe", "muito") else w("e6", "umpe", "muito")
    for k in range(9):
        e("e6", x - .05 + .085 * k, f"chinelo{k % 4 + 1}", .70, -.4 + .1 * k, 2200, k % 3 - 1)
    e("e6", x + .1, "bolhas_tubo", .32, 0, 2200, 0, 1.2, .6); bolhinhas("e7", .4, 2.2, 3, .20)
    e("e8", .5, "brinquedos", .62, .4, 1500, -3); e("e8", 1.2, "cai_caixa", .24, .5, 1000, -3, .8); e("e8", 1.75, "brinquedos", .55, .3, 1500, -5); e("e8", 2.40, "vidro_toque", .55, .2, 1900, -6, .5); e("e8", 2.62, "brilho2", .55, 0, 2600); e("e8", 4.6, "luz", .25, 0, 900)
    e("e9", .04, "bracada2", .62, .3, None, 2); e("e9", .10, "vidro_toque", .34, .3, 1500, -7, .4); e("e10", 2.10, "borracha", .34, .1, 1500, -2, .45, .3); e("e10", 2.48, "bolha2", .52, 0, None, 0); bolhinhas("e10", 4.2, 8.0, 4, .20)
    e("e11", 1.72, "bracada2", .55, 0, 1200, 2); e("e11", 1.93, "baque3", 1.40, 0, 1700, -1); e("e11", 2.01, "bate_mao", .55, 0, 2200, -3); e("e11", 2.01, "grave", .30); sopro("e11", 2.05, .36, 0, .7, 3)
    for d in (2.57, 3.07):
        e("e11b", d, "balanco_range", .55, .2, 1700, 0, .42); e("e11b", d, "carretilha", .22, .3, 1600, -4, .3); e("e11b", d + .05, "madeira", .55, .2)
    e("e12", .85, "balanco_range", .40, 0, 1300, -4, .8); e("e12", 2.10, "madeira", 1.0)
    for d in (2.31, 2.77):
        e("e12", d, "madeira", .85, 0, None, 1); e("e12", d + .10, "madeira", .6, 0, None, -1)
    passos("e13", (.10, .42, .74, 1.0), .32, "tenis", -.2, 0, False, -4, 600); e("e13", 2.0, "luz", .40, 0, 1400); e("e13", 4.49, "bolha2", .60, 0, None, 2); e("e13", 4.52, "brilho2", .34, 0, 2200)
    e("e14", .5, "pano_real", .62, 0, 1300, -2, .8); e("e14", 1.4, "pano_real", .55, 0, 1300, 0, .8); e("e15", .64, "baque2", .60, 0, 800, 0); e("e15", .68, "grave", .30); e("e15", .72, "brilho", .40, 0, 2400)
    e("e16", 1.58, "cadeira_arrasta", .42, .2, 1200, -4, .7); e("e16", 1.66, "vidro_dedo", .22, .2, 1400, -5, .8); e("e16", 2.08, "vidro_toque", .40, .1, 1500, -7, .4); bolhinhas("e17", 2.0, 5.6, 3, .16); e("e18", 2.6, "bolha1", .20, .2, 1400, -5)
    # ------------------------------------------------ o acordo
    e("f1", .28, "bracada2", .40, .2, 1000); e("f1", 1.3, "bracada2", .40, -.2, 1000, 2); e("f1", 2.1, "bracada", .45, 0, 1000, 1); x = w("f2", "tres", "tres")
    for k in range(3):
        e("f2", x + .12 * k, "borracha", .34, (.4, -.4, .1)[k], 1700, 1 + 3 * k, .30, .33); e("f2", x + .12 * k + .05, "bolha2", .45, (.4, -.4, .1)[k], None, 2 * k)
    x = w("f2", "tres", "folego"); e("f2", x - .02, "bate_mao", .85, 0, 1700, -4); e("f2", x, "grave", .25, 0, None, 2)
    for c, s, g, t_ in (("chinelo", "chinelo2", .80, 0), ("dentadura", "dente", .85, 0), ("garrafa", "vidro_toque", .52, -5)):
        d = w("f3", "lista", c); e("f3", d - .06, s, g, 0, 2400, t_, .5); e("f3", d, "bolha2", .34, 0, None, 3)
        if s == "dente":
            for q in (.16, .32, .48):
                e("f3", d + q, "dente", .75, 0, None, (-1, 1, 0)[int(q * 6) % 3])
    e("f3", w("f3", "lista", "carta") - .05, "papel_puxa", .50, 0, 2200, 0, .5) if LI.palavra("lista", "carta") else None
    x = w("f4", "astronauta", "agua") if LI.palavra("astronauta", "agua") else 3.0; s0 = F["astronauta"][0] - T("f4"); e("f4", .4, "treme_dentes", .28, 0, None, 0, .7); e("f4", s0 + .15, "luz", .42, 0, 1500); e("f4", s0 + .5, "vidro_dedo", .26, 0, 1700, -4, 1.2); e("f4", x - .1, "bolhas_sopro", .60, 0, 3200, 0, 1.3); e("f4", 6.17, "brilho", .55, 0, 3000); e("f4", 6.9, "vidro_toque", .42, 0, 2000, -5, .5)
    e("f5", 0, "bracada2", .75, -.5, None, 4); e("f5", 1.46, "bracada2", .70, .1, 1500, 3); e("f5", 1.90, "agua_bate", .80, 0, 2600, 1); sopro("f5", 1.95, .55, 0, .9, 4)
    # ------------------------------------------------ correndo na vila
    agita = lambda p, a, b, c, g=.22: [e(p, float(t), "poca%d" % (1 + k % 6), g, (-.15, .15)[k % 2], 2400, -2) for k, t in enumerate(np.arange(a, b, c))]
    passos("h1", de_a(.13, D("h1") - .1, .267), .52, "tenis", .1, -.1); agita("h1", .26, D("h1") - .2, .53, .30)
    for k in range(10):
        e("h1", .3 + .37 * k, "tique1", .20, .3, 1800, -3 if k % 2 else -5)
    x = w("h2", "emeu", "e") if LI.palavra("emeu", "e") else .1; e("h2", .20, "bate_mao", .50, 0, 3200, -2); passos("h2", (.70, 1.16, 1.62, 2.08, 2.54, 3.0), .55, "chinelo", .2, .2); e("h2", 3.50, "chinelo1", 1.1, -.1); e("h2", 3.53, "chinelo3", 1.1, .1); confete("h2", 3.52, .9); e("h2", 3.7, "oba", .20, 0, 4200, 0, 1.7)
    passos("h3", (.50, 1.03, 1.53), .75, "chinelo", 0, .1); e("h3", 1.40, "vento_curto", .30, .1); e("h3", 1.54, "zunido2", .58, .1, 4500); plop("h3", 3.55, .70, .4); passos("h3", (4.57,), .75, "chinelo"); e("h3", w("h3", "nomar", "mar") + .5, "grave", .25)
    passos("h4", de_a(.13, D("h4") - .1, .27), .46, "tenis", .1, -.1); agita("h4", .3, D("h4") - .3, .6, .26)
    for d in (2.10, 2.24, 2.80, 2.94, 3.50, 3.63):
        e("h4", d, "dente", .75, .1, None, 0 if d % .3 < .15 else -2)
    e("h5", 1.40, "brilho", .55, .1, 4500); e("h5", 1.38, "dente", .8, .1); e("h5", 5.60, "crunch", .34, .1, 4200, -2); e("h5", 5.62, "pipoca_come", .95, .1, 5000, 0, 1.3, .7)
    tb = w("h6", "bola", "bola") + .28; e("h6", tb - .80, "zunido3", .40, -.5, 3800); e("h6", tb - .06, "baque1", 1.0, 0, 2600, 5); e("h6", tb, "soco_mao3", 1.4, 0, 3500, 4); e("h6", tb + .01, "vidro_toque", .75, 0, 3800, -3); e("h6", tb + .55, "estalo", .95, .1, 4500); e("h6", tb + .56, "vidro_toque", .45, .1, 3400, 0, .4)
    for q, g in ((.92, .5), (1.35, .36), (1.70, .24)):
        e("h6", tb + q, "baque1", g, -.5, 1500, 7, None, .06)
    e("h6", tb + .60, "fonte_agua", .34, .1, 4200, 3, D("h6") - tb - .60, 0, .15); passos("h6", de_a(.2, tb - .2, .40), .40, "tenis", .3, .1); e("h7", 0, "fonte_agua", .34, .1, 4200, 3, .66); e("h7", .58, "pop", .30, .1, 1700, -6); e("h7", .60, "borracha", .42, .1, 2600, 3, .5, .33)
    e("h8", .12, "papel_abre", 1.3, 0, 5200, 0, 1.6); e("h8", w("h8", "letra", "mas") - .2, "papel_amassa", .40, 0, 4500, 0, .6)
    for d in (1.17, 3.60, 4.24):
        e("h9", d, "vento_curto", .30, 0, 1400, -4)
    e("h9", 2.4, "papel_amassa", .30, .2, 4000, 0, .5)
    # ------------------------------------------------ a carta é do seu Nilo
    passos("h10", (.20, .47, .77, 1.07, 1.33, 1.63, 1.93, 2.20, 2.50), .38, "tenis", 0, 0, True, -1); e("h10", 3.3, "suspiro", .40, 0, 3200); e("h10", 3.9, "papel_amassa", .26, 0, 3600, -1, .6)
    passos("h11", de_a(.20, 1.57, .27)[::2], .46, "tenis", .3, .1, True, -2); e("h11", 2.46, "zunido3", .52, .1, 4500); plop("h11", 3.60, .72, .4)
    e("h12", .05, "agua_bate", .30, .3, 2600); e("h12", w("h12", "oque", "o") - .02, "grave", .30, 0, None, 4)
    for c, m in (("pao", 0), ("chapeu", 2), ("letra", 4)):
        e("h12", w("h12", "liga", c), "bolha2", .30, 0, 2400, m)
    e("h12", w("h12", "liga", "letra") + .05, "brilho2", .42, 0, 3000); e("h13", .9, "funga1", .40, .2, 3800)
    ot = w("h14", "cabia", "otavio")
    e("h14", 0, "chuva_chao", .42, 0, 4800, 0, ot, 0, .1); e("h14", 0, "mar_praia", .70, -.2, 1800, -5, ot, 0, .1); e("h14", .1, "bracada3", .50, .3, 600, -3); e("h14", 1.2, "splash_limpo", .55, .4, 3000, -4, 1.4)
    for d in (.50, .78, 1.92):
        e("h14", d, "raio", .55, .3)
    e("h14", .58, "trovao1", .60, .2, 2600, 0, max(1.2, ot - .4)); e("h14", .9, "balanco_range", .55, .4, 1200, -8, 1.4); e("h14", ot + .3, "agua_bate", .42, .1, 2400, 1); e("h14", ot + .9, "brilho2", .42, 0, 2600)
    x = w("h15", "javolto", "volto"); bolhinhas("h15", .3, 1.8, 4, .24); e("h15", x + .12, "bracada", .75, .1, 900, 1); e("h15", x + .25, "bolhas_sopro", .50, .1, 2600, 1, 1.0); e("h15b", .1, "agua_bate", .46, .2, 2600, -1); e("h15b", .9, "agua_bate", .38, -.2, 2600, -3); e("h15b", .4, "balanco_range", .26, 0, 1500, -5, 1.0)
    for k, d in enumerate((.36, 1.04, 1.78, 2.69, 4.35, 5.43)):
        e("h16", d - .14, "zunido3", .44, .1, 4200, k % 3 - 1, .8)
    plop("h16", 3.59, .5, .3); plop("h16", 6.33, .5, .3); confete("h16", 2.28, .7)
    e("h17", 1.6, "agua_bate", .28, -.3, 2400); e("h18", .85, "funga2", .42, .1, 3600); e("h18", 4.5, "funga1", .34, .1, 3400, -1)
    # ------------------------------------------------ o aquário quebra
    qb = w("i1", "quebra", "quebra") + .10; e("i1", qb - .45, "estalo", .95, 0, 4500); e("i1", qb - .44, "vidro_toque", .55, 0, 3600, -1, .4); e("i1", qb - .2, "estalo", .75, .1, 4500, 2); e("i1", qb, "vidro_quebra", .80); e("i1", qb + .03, "splash_limpo", .80, 0, 5200, -1); e("i1", qb + .05, "agua_bate", .80, 0, 3600, -2); e("i1", qb + .9, "gota_cai", .45, .2)
    for d in (1.08, 1.70):
        e("i2", d, "madeira", 1.1, .1, None, 1); e("i2", d + .12, "madeira", .75, .1, None, -1)
    e("i3", .12, "pano_real", .55, 0, 4200, 1, .5); e("i3", .42, "borracha", .40, 0, 2800, 2, .4, .33); e("i3", .70, "baque1", .45, .2, 1600, 3); e("i3", .84, "vento_curto", .3); passos("i3", (1.12,), .55, "tenis", 0, 0, True)
    x = w("i3b", "pulou", "pula") - .30; passos("i3b", de_a(.13, x - .05, .235), .62, "tenis", -.1, .1, True); e("i3b", x + .02, "zunido1", .62, 0, 5000, -2); e("i3b", x + .35, "pano_voa", .36, .2, 4200, -2, .9); sp = next((d for d in np.arange(x, D("i3b"), .01) if np.interp(d - x, (0, .30, 1.55, 2.05), (0, .26, .74, 1.06)) * 1.35 >= 1.30), D("i3b") - .5); e("i3b", sp - .55, "zunido1", .40, 0, 3600, -5, .55); tchibum("i3b", sp - .03, 1.15)
    e("i4", 0, "bracada3", .78, -.3, 1100, 4); e("i4", .8, "bracada3", .72, .2, 1100, 3); e("i4", 1.6, "bracada3", .72, .5, 1100, 2); e("i4", 0, "bolhas_tubo", .46, 0, 2800, 3, D("i4"), .5); e("i4", .05, "bolhas_sopro", .60, -.2, 3600, 1, 1.2)
    passos("i5", de_a(.12, w("i5", "achedono", "dono"), .27), .40, "tenis", .2, 0, False, -4, 700); sopro("i5", .1, .38, .2, 1.0, 1); e("i6", .02, "papel_abre", 1.1, 0, 1900, -2, 1.0, .4); bolhinhas("i6", 1.6, 3.2, 2, .16)
    e("i7", w("i7", "carta2", "eu") + .41, "zunido3", .46, .1, 3800); plop("i7", w("i7", "carta2", "eu") + 1.50, .45, .3) if w("i7", "carta2", "sem") - w("i7", "carta2", "eu") > 1.75 else None
    e("i8", w("i8", "carta3", "achar") + .3, "papel_amassa", .45, 0, 1600, -3, .6); e("i8", w("i8", "pramim", "pra") + .8, "funga2", .46, 0, 1500, -3)
    al = w("i9", "vezes", "alguem")
    for k, m in enumerate((55, 59, 62, 67, 71, 74, 79)):
        EV.append((T("i9", .12 + (al - .4) * k / 7), ("nota", "harpa", m), .42, -.3 + .1 * k, 2600, 0, None, 0, 0))
    e("i9", .1, "luz", .30, 0, 900); e("i10", 1.10, "bolha2", .34, .1, None, -2); e("i10", w("i10", "perdida", "quem") - .4, "bracada", .55, .2, 900); e("i10", w("i10", "perdida", "quem") + .1, "vidro_toque", .34, .1, 1500, -6, .4)
    vo = w("i11", "fundomar", "volta") + .20; e("i11", 0, "bracada", .55, .3, 1000, 2); e("i11", vo - .10, "folego_volta", .80, 0, 3600); e("i11", vo, "folego2", .85, 0, 2200); e("i11", vo + .1, "bolhas_sopro", .55, 0, 3600, 1, 1.0); e("i11", 3.30, "bolhas_sopro", .85, 0, 4200, -1, 1.2); e("i11", 3.31, "folego1", .5, 0, 1600, 3); e("i11", 3.75, "bolha2", .5, 0, None, -3)
    e("i12", .06, "bracada2", .55, -.4, 1000); e("i12", .48, "baque1", .55, 0, 1300, 2); e("i12", .86, "borracha", .34, .3, 1500, -2, .4, .3); e("i12", 1.30, "madeira", 1.1, .3); e("i12", 1.40, "bracada3", .85, 0, 700, -4); e("i12", 1.6, "bolhas_tubo", .50, 0, 2400, -2, 1.3, .5); e("i12", 1.9, "cai_caixa", .24, -.4, 900, -4, .7)
    e("i13", 0, "bracada3", 1.0, -.2, 800, 0); e("i13", .9, "bracada3", 1.0, .2, 900, 2); e("i13", 1.8, "bracada3", 1.0, 0, 1100, 4); e("i13", 0, "bolhas_tubo", .62, 0, 3200, 0, D("i13"), .3); e("i13", .1, "bolhas_sopro", .60, 0, 3600, 0, 1.5); e("i13", 0, "bicho_fundo", .40, 0, 700, 1, 2.6, .6)
    e("i14", -.12, "mergulho", .75, -.3, 6000, -3); e("i14", -.10, "splash_limpo", .75, -.3, 6000, -4); e("i14", -.08, "grave", .48, -.2); e("i14", .35, "gotas_chuva", .50, -.2, 4500, 0, 2.2, 0, .1); e("i14", .9, "agua_bate", .40, .4, 3000, -3); e("i14", 1.0, "folego2", .75, .1, 4500, 0)
    e("i15", 0, "pano_real", .36, .1, 2800, -1, .8); e("i15", .15, "borracha", .20, -.1, 1500, -6, .9); e("i16", 1.95, "bolha1", .34, 0, 2600, 1); e("i16", 2.05, "brilho", .50, 0, 4000); e("i16", 2.8, "funga2", .28, .1, 3200)
    x = E("semcomp") - T("i17") + .05; e("i17", x, "riso_roberto", .40, .2, 5500, 0, D("i17") - x + .8); e("i17", x + .12, "riso_davi", .26, -.3, 5200, 0, D("i17") - x + .6); e("i17", x + .05, "turma_ri2", .20, 0, 4500, 0, D("i17") - x + .7); salto("i17", (5.93, 6.23, 6.50, 6.77), .30, True)
    e("i18", .8, "agua_bate", .24, -.3, 2000, -3); e("i18", 3.0, "suspiro", .30, .1, 2800, -1)
    # ------------------------------------------------ a fila no píer
    e("j1", .06, "brilho", .55, 0, 4500); e("j1", .08, "oba", .24, 0, 4800, 0, 2.6); salto("j1", (.40, .75, 1.10, 1.45, 1.85, 2.25), .28, True); e("j1", 2.6, "turma_ri3", .13, .3, 4200, 0, 2.8)
    passos("j2", (.40, .80, 1.20, 1.60), .72, "chinelo", .1, .1, True); e("j2", w("j2", "outro", "outro") + .30, "turma_ri2", .20, .1, 4600, 0, 1.6)
    for k, d in enumerate((.05, .60, 1.20)):
        e("j3", d, "vento_curto", .30, -.3 + .2 * k); e("j3", d + .55, "splash_limpo", .55, -.35 + .25 * k, 5200, 2 - 2 * k, 1.3); e("j3", d + .55, "mergulho", .40, -.35 + .25 * k, 4500, 3 - k, 1.0)
    e("j3", .1, "turma_ri1", .13, .2, 4500, 0, 2.2); nada("j4", (.2, .75, 1.3), .30, .3, 1400)
    for d in (.25, .80, 1.35, 1.85):
        e("j4", d, "agua_bate", .42, .1, 3600, float(_pr.uniform(-2, 2)))
    e("j4", 2.14, "splash_limpo", .62, 0, 5200, 3, 1.3); e("j4", 2.25, "brilho", .50, 0, 4200); e("j4", 2.6, "oba", .18, 0, 4600, 0, 1.4)
    nh = w("j5", "pao", "queijo") + .62; e("j5", nh - .40, "borracha", .20, -.2, 1500, -5, .4); e("j5", nh - .02, "crunch", .30, -.2, 2600, -7); e("j5", nh, "pipoca_come", 1.0, -.2, 4200, -4, 1.2, .7); e("j5", nh + .25, "turma_ri3", .12, .3, 4200, 0, 1.0)
    # ------------------------------------------------ recado e cena extra
    salto("k1", (.45, .90, 1.35), .22, True); e("k1", 6.26, "bolha2", .50, -.2, None, 2); e("k1", 6.42, "bolha2", .50, .2, None, 5); soco("k2", w("k2", "like2", "like") + .08, w("k2", "like2", "inscrever") + .12); oi = w("k2", "like2", "oito")
    for k in range(8):
        x = oi + .045 * k; e("k2", x - .015, f"soco_mao{k % 3 + 1}", 1.6, (-.5, .5)[k % 2], None, k % 4 - 1); e("k2", x - .07, "baque3", .60, (-.5, .5)[k % 2], 2600, k % 3); e("k2", x, "agua_bate", .16, (-.4, .4)[k % 2], 3600, 3)
    e("k2", oi + .40, "torcida", .17, 0, 4500, 0, 1.4, 0, .15); e("k2", oi + .35, "brilho", .45, 0, 4200)
    confete("k3", .25, 1.1, -.2); confete("k3", .42, .9, .3); e("k3", .30, "oba", .17, 0, 4600, 0, 2.4); plop("k3", .60, .5, .5); plop("k3", 1.70, .6, .5); salto("k3", (.6, 1.25, 1.9, 2.5), .25, True); e("k3", 4.40, "bolha2", .60, 0, None, 0); e("k3", 4.42, "brilho", .55, 0, 4200)
    e("x1", w("x1", "copo", "beber") - .35, "vidro_toque", .34, 0, 3200, -4, .5); passos("x1", (.25, .80), .20, "tenis", -.1, 0, False, -3, 1500)
    x = F["carteirinha"][0] - T("x2"); e("x2", x - .10, "agua_bate", .85, 0, 4500, 3); e("x2", x - .10, "bolha2", .75, 0, None, 2); e("x2", x, "gota_cai", .50, .2); e("x2", x + .45, "gota_cai", .30, -.2, None, 3); st = F["entalei"][0] - T("x2") - .30; e("x2", st, "borracha", .60, 0, 3200, 2, .60, .33); e("x2", st + .12, "vidro_toque", .55, 0, 3000, -5, .5); e("x2", st + .02, "grave", .22, 0, None, 5)
    for k, q in enumerate((.35, .62, .90)):
        e("x2", st + q, "borracha", .24, 0, 2600, 5 + k, .22, .33)
    return EV


def efeitos():
    tabela(); y = np.zeros((N + SR, 2), np.float32); falta = []; k0 = int(ABRE * SR)
    ab = PV.efeitos(); y[:len(ab)] += ab; R_ = [[round(t, 2), n] for t, n, *_ in PV.tabela()]                    # a abertura: a mesma tabela da prévia
    J = [(W(c, w) - .12, W(c, w) + .32) for c, w in MACIO]
    for t, nome, g, pan, lp, tom, dura, de, sobe in EV:
        g = g * .28 if any(a <= t <= b for a, b in J) else g
        if t < ABRE - .3 or t > TOTAL:
            falta.append((round(t, 2), nome)); continue
        x = trilha3d.nota(nome[1], nome[2], 2.0).astype(np.float32) if isinstance(nome, tuple) else som(nome); x = x[int(de * SR):]
        x = np.interp(np.arange(0, len(x) - 1, 2 ** (tom / 12)), np.arange(len(x)), x).astype(np.float32) if tom else x.copy()
        if dura and len(x) > dura * SR:
            x = x[:int(dura * SR)].copy(); k = min(len(x) // 2, int(.22 * SR)); x[-k:] *= np.cos(np.linspace(0, math.pi / 2, k)).astype(np.float32) ** 2
        k = int(max(sobe, .012 if de else 0) * SR)
        if k:
            k = min(k, len(x) // 2); x[:k] *= np.linspace(0, 1, k, dtype=np.float32)
        x = filtra(x, None, lp) if lp else x; poe(y, t, x, g, pan); R_.append([round(t, 2), str(nome), g])
    np.save(SOM + "/efeitos.npy", y[:N]); json.dump(sorted(R_, key=lambda q: q[0]), open(SOM + "/efeitos.json", "w")); print("efeitos:", len(EV), "sons; fora do vídeo:", falta[:8], "; pico", round(float(np.abs(y[k0:]).max()), 2))


# ================================================================ o ar de cada lugar
def laco(x, d, seed=0, cruza=1.2):
    """a gravação repetida sem emenda, começando de um ponto qualquer"""
    g = np.random.default_rng(seed); n = int(d * SR); c = int(min(cruza, len(x) / SR * 0.3) * SR); y = np.zeros(n + len(x), np.float32); i = 0; de = int(g.integers(0, len(x) // 2)); s = np.sin(np.linspace(0, math.pi / 2, c)).astype(np.float32)
    while i < n:
        z = x[de:].copy(); de = 0
        if len(z) < 2 * c:
            z = x.copy()
        if i:
            z[:c] *= s
        z[-c:] *= s[::-1]; y[i:i + len(z)] += z; i += len(z) - c
    return y[:n]


def lugares():
    """cada lugar com o som dele. Fora d'água: volume em LU abaixo da voz; dentro: os mesmos volumes da prévia"""
    V = forca(np.load(SOM + "/voz.npy", mmap_mode="r")); y = np.zeros((N + SR, 2), np.float32); av = np.zeros((N + SR, 2), np.float32); FC = {}; B = {}
    ab = PV.lugares(); y[:len(ab)] += ab
    g = le(ROOT + "/assets/sfx/gaivotas.wav"); a_ = np.zeros((PV.N, 2), np.float32); poe(a_, .10, g, 1.0, -.45); a_ *= PV.rampa((0, 0), (.2, 1), (PV.T("puxa", 1.1), 1), (PV.T("puxa", 1.35), 0))[:, None]; av[:len(a_)] += a_ * 10 ** ((V + PV.AVES - trilha3d.forca(a_[:int(4.4 * SR)])) / 20)
    BASE = dict(agua=lambda: faixa(24 * SR, 70, 260, 41), escuro=lambda: faixa(24 * SR, 34, 120, 51), finas=lambda: filtra(audio.get_sfx("bolhas_finas"), None, 1500), vento=lambda: filtra(faixa(24 * SR, 130, 480, 5) * np.interp(np.arange(24 * SR) / SR, np.arange(0, 25.5, 1.5), .45 + .55 * np.random.default_rng(5).random(17)).astype(np.float32), None, 700), geladeira=lambda: faixa(12 * SR, 95, 135, 6))

    def base(nome, lp):
        if (nome, lp) not in B:
            x = np.asarray(BASE[nome]() if nome in BASE else audio.get_sfx(nome), np.float32); B[nome, lp] = filtra(x, None, lp) if lp else x
        return B[nome, lp]

    def por(nome, a, b, nivel, ent=.30, sai=.30, lp=None, seed=0, onde=None, bruto=False):
        """nivel = LU abaixo da voz, ou (bruto) o volume direto da prévia"""
        alvo = y if onde is None else onde
        if .15 < ent <= .5:
            a -= ent / 2
        if .15 < sai <= .5:
            b += sai / 2
        a, b = max(ABRE, a), min(TOTAL, b); d = b - a
        if d <= .1:
            return
        x = base(nome, lp); x0, x1 = laco(x, d, seed), laco(x, d, seed + 77)
        if not bruto and (nome, lp) not in FC:
            z = laco(x, 20, 5); FC[nome, lp] = trilha3d.forca(np.stack([.85 * z, .85 * z], 1))
        q = nivel if bruto else 10 ** ((V + nivel - FC[nome, lp]) / 20); n = len(x0); t = np.arange(n) / SR; en = np.clip(t / ent, 0, 1) * np.clip((d - t) / sai, 0, 1); en = (np.sin(en * math.pi / 2) ** 2).astype(np.float32) if ent > .05 else en.astype(np.float32); i = int(a * SR)
        alvo[i:i + n, 0] += (.80 * x0 + .28 * x1) * en * q; alvo[i:i + n, 1] += (.28 * x0 + .80 * x1) * en * q

    def trechos(teste):
        """planos seguidos do mesmo jeito viram um trecho só"""
        o = []
        for p in PL:
            if teste(p):
                a, b = p["q0"] / FPS, p["q1"] / FPS
                if o and abs(o[-1][1] - a) < 1e-6:
                    o[-1][1] = b
                else:
                    o.append([a, b])
        return o
    LEMBRA = {"a7", "h14", "h15", "h15b"}; em = lambda *c: (lambda p: p["cen"] in c and p["id"] not in LEMBRA)
    for k, (a, b) in enumerate(trechos(em("vila"))):
        por("aves_fora1", a, b, -26.0, seed=k, lp=4600, onde=av); por("folhas_vento", a, b, -31.0, seed=k + 9, lp=5200); por("mar_praia", a, b, -33.0, seed=k + 3, lp=1200)
    for k, (a, b) in enumerate(trechos(em("vila_tarde"))):
        por("aves_fora2", a, b, -29.0, seed=k, lp=3800, onde=av); por("folhas_vento", a, b, -31.0, seed=k + 5, lp=5000); por("mar_praia", a, b, -33.0, seed=k + 6, lp=1200)
    for k, (a, b) in enumerate(trechos(em("mar_pier"))):
        por("mar_praia", a, b, -24.5, .04, .04, seed=k, lp=5200); por("gaivotas", a, b, -28.0, .3, .06, seed=k + 2, lp=4600, onde=av)
    for k, (a, b) in enumerate(trechos(em("mar_pier_tarde"))):
        por("mar_praia", a, b, -26.0, .06, .06, seed=k + 11, lp=4200); por("gaivotas", a, b, -31.0, .3, .06, seed=k + 5, lp=3600, onde=av)
    for k, (a, b) in enumerate(trechos(em("mar_pier_festa"))):
        por("mar_praia", a, b, -27.0, .06, .06, seed=k + 21, lp=4200); por("escola_fundo", a, b, -28.0, .3, .3, seed=k + 1, lp=3000); por("gaivotas", a, b, -31.0, .3, .06, seed=k + 8, lp=3600, onde=av)
    for k, (a, b) in enumerate(trechos(lambda p: p["cen"] in ("mar_recife", "mar_azul", "mar_cidade") and p["id"] not in LEMBRA)):
        por("agua", a, b, .10, .05, .05, seed=k, bruto=True); por("finas", a, b, .17, .05, .05, seed=k + 4, bruto=True)
    for k, (a, b) in enumerate(trechos(em("mar_cidade"))):
        por("escola_fundo", a, b, -29.0, .25, .25, 700, k + 2); por("bolhas_tubo", a, b, -31.0, .25, .25, 1400, k + 3)
    for k, (a, b) in enumerate(trechos(em("mar_fundo"))):
        por("escuro", a, b, .18, .05, .05, seed=k + 2, bruto=True); por("finas", a, b, .05, .05, .05, seed=k + 5, bruto=True)
    for k, (a, b) in enumerate(trechos(em("escritorio"))):
        por("escuro", a, b, .11, .05, .05, seed=k + 8, bruto=True); por("agua", a, b, .055, .05, .05, seed=k + 6, bruto=True); por("finas", a, b, .055, .05, .05, seed=k + 3, bruto=True); t = a + 5.0
        while t < b - 3:                                          # o navio velho range de vez em quando
            x = audio.get_sfx("balanco_range"); x = filtra(np.interp(np.arange(0, len(x) - 1, 2 ** (-10 / 12)), np.arange(len(x)), x).astype(np.float32), None, 520); poe(y, t, x, .16, (-.5, .5)[int(t) % 2]); t += 11.5
    por("mar_praia", T("a7"), T("a8"), -26.0, .05, .05, 1500, 31); por("vento", T("h14"), T("h15"), -21.0, .05, .2); por("agua", T("h15"), T("h15b"), .10, .05, .05, seed=33, bruto=True); por("mar_praia", T("h15b"), T("h16"), -25.0, .05, .05, 2200, 32)
    por("grilos", T("x1"), TOTAL, -29.0, .25, .3, 3200, 1); por("geladeira", T("x1"), TOTAL, -33.0, .3, .3)
    np.save(SOM + "/lugares.npy", y[:N]); np.save(SOM + "/aves.npy", av[:N]); print("lugares prontos")


# ================================================================ música
def musica():
    """toca a partitura inteira aos pedaços; o volume fica parelho, sempre bem baixinho"""
    import trilha9; P, corta = trilha9.episodio9(T, D, W, E, TOTAL); y = np.zeros((N + 14 * SR, 2), np.float32); passo_ = 40.0; k = 0; feitos = 0
    o = trilha9.previa9(PV.R.INICIO, PV.D, PV.R.TOTAL, PV.ESTOURA, PV.ABRE)
    while k * passo_ < TOTAL:
        a, b = k * passo_, (k + 1) * passo_; pt = [(t - a, *q) for t, *q in P if a <= t < b]
        if pt:
            ch = os.path.join(SOM, "m_" + hashlib.md5(repr([[round(float(v), 4) if not isinstance(v, str) else v for v in p] for p in pt]).encode()).hexdigest()[:12] + ".npy")
            if not os.path.exists(ch):
                np.save(ch, trilha3d.toca(pt, passo_ + 13).astype(np.float32)); feitos += 1
            z = np.load(ch); i = int(a * SR); z = z[:len(y) - i]; y[i:i + len(z)] += z
        k += 1
    y = y[:N]; t = np.arange(N) / SR
    for a, b in corta:
        y *= (1 - np.clip((t - a) / .14, 0, 1) * np.clip((b - t) / .03, 0, 1)).astype(np.float32)[:, None]
    # volume parelho: as partes cheias descem um pouco e as fininhas sobem um pouco
    h = SR // 4; e2 = (y[:N // h * h] ** 2).reshape(-1, h, 2).mean((1, 2)); w = np.hanning(25); w /= w.sum(); m = np.convolve(np.pad(e2, 12, "edge"), w, "valid"); L = 10 * np.log10(m + 1e-9); ref = np.median(L[L > -60]); G = np.clip(-0.55 * (L - ref), -7, 6); G[L < -58] = 0; G = np.convolve(np.pad(G, 6, "edge"), np.ones(13) / 13, "valid"); y *= (10 ** (np.interp(t, (np.arange(len(G)) + .5) * h / SR, G) / 20)).astype(np.float32)[:, None]
    y = y * np.float32(10 ** ((-40 - forca(y[int((ABRE + 1) * SR):])) / 20)); o = o * 10 ** ((-40 - trilha3d.forca(o)) / 20); y[:len(o)] += o[:N].astype(np.float32); np.save(SOM + "/musica.npy", y); print("música:", len(P), "notas;", feitos, "pedaços tocados agora")


# ================================================================ tudo junto
def peso_k(f):
    f = f + 1e-6; s = (f / 1500) ** 2; return 1 / (1 + (38 / f) ** 2) * (1 + (10 ** 0.2 - 1) * s / (1 + s))


def forca(x):
    """volume percebido (LUFS), feito em pedaços de 30 s para não encher a memória"""
    n = len(x); k = SR // 10; B = 30 * SR; en = []
    for a in range(0, n, B):
        b = min(n, a + B); a0, b0 = max(0, a - SR), min(n, b + SR); z = np.asarray(x[a0:b0], np.float32).reshape(b0 - a0, -1); X = np.fft.rfft(z, axis=0); fr = np.fft.rfftfreq(len(z), 1 / SR); X *= peso_k(fr)[:, None]; y = np.fft.irfft(X, len(z), axis=0)[a - a0:b - a0]
        en.append((y[:len(y) // k * k] ** 2).reshape(-1, k, y.shape[1]).mean(1).sum(1) * (2 if y.shape[1] == 1 else 1))
    b = np.convolve(np.concatenate(en), np.ones(4) / 4, "valid"); L = -0.691 + 10 * np.log10(b + 1e-12); q = b[L > -70]; g = -0.691 + 10 * np.log10(q.mean()) - 10; return -0.691 + 10 * np.log10(b[(L > -70) & (L > g)].mean())


def segura(x, teto=10 ** (-1.9 / 20)):
    """segura só os picos, sem mudar o resto (olha 6 ms para a frente, solta macio)"""
    h = 48; n = len(x) // h * h; p = np.abs(x[:n]).reshape(-1, h, 2).max((1, 2)); g = np.minimum(1, teto / np.maximum(p, 1e-6)); q_ = 7; m = np.lib.stride_tricks.sliding_window_view(np.pad(g, q_, "edge"), 2 * q_ + 1).min(1); w = np.hanning(2 * q_ + 1)[1:-1]; w /= w.sum(); m = np.convolve(np.pad(m, len(w) // 2, "edge"), w, "valid"); s = np.empty_like(m); v = 1.0; so = 1 - math.exp(-1 / 70)
    for i, a in enumerate(m.tolist()):
        v = a if a < v else v + (a - v) * so; s[i] = v
    y = np.empty_like(x)
    for a in range(0, len(x), 40 * SR):
        b = min(len(x), a + 40 * SR); y[a:b] = x[a:b] * np.interp(np.arange(a, b), (np.arange(len(s)) + .5) * h, s).astype(np.float32)[:, None]
    return y, s


def partes():
    """cada parte já no volume do vídeo (os da prévia aprovada): voz, eco, efeitos, música, gaivotas e o ar do lugar"""
    v = np.load(SOM + "/voz.npy"); V = forca(v); fala = media(np.clip(media(np.abs(v) > .02, .22) * 2.2, 0, 1), .10); q = lambda n: np.load(SOM + f"/{n}.npy")
    fx = q("efeitos"); fx *= (.56 * (1 - .66 * fala))[:, None]; mu = q("musica"); mu *= (10 ** ((V + PV.MUSICA + 40) / 20) * 10 ** (-4 / 20 * fala)).astype(np.float32)[:, None]; av = q("aves"); av *= (1 - .35 * fala)[:, None]; lu = q("lugares"); lu *= (.80 * (1 - .40 * fala))[:, None]; return v, V, dict(efeitos=fx, musica=mu, aves=av, lugares=lu)


def abre_espaco(x, v, quanto=0.55, lo=850.0, hi=5200.0):
    """enquanto alguém fala, o fundo abaixa só na faixa que deixa a fala clara (850 a 5200 Hz, até -7 dB); o resto dele continua igual"""
    n = len(x); b = 480; m = n // b * b; a = (np.abs(v[:m]).reshape(-1, b).max(1) > 0.02).astype(np.float64); me = lambda y, s: np.convolve(y, np.hanning(int(s * SR / b) | 1) / np.hanning(int(s * SR / b) | 1).sum(), "same")
    w = me(np.clip(me(a, 0.30) * 2.2, 0, 1), 0.12) * quanto; h = (np.arange(len(w)) + 0.5) * b / SR
    for c, p in MACIO:                                            # nas palavras baixinhas ele abaixa mais, com entrada e saída macias
        w = np.maximum(w, np.interp(h, [W(c, p) - .25, W(c, p) - .05, W(c, p) + .36, W(c, p) + .60], [0, .88, .88, 0]))
    w = np.interp(np.arange(n), h * SR, w).astype(np.float32); q = np.fft.rfftfreq(n, 1 / SR); q[0] = 1e-6
    H = (1 / (1 + (lo / q) ** 4) / (1 + (q / hi) ** 4)).astype(np.float32)
    for c in range(x.shape[1]):
        x[:, c] -= np.fft.irfft(np.fft.rfft(x[:, c]) * H, n).astype(np.float32) * w
    return x


def mistura():
    v, V, P = partes(); eco = np.load(SOM + "/eco.npy"); x = sum(P.values()); x[:len(eco)] += eco; abre_espaco(x, v); sem = {k: forca(p) for k, p in P.items()}; aqui = v[::480]; d = {k: p[::480, 0].copy() for k, p in P.items()}; del P
    np.save(SOM + "/fundo.npy", x); x += v[:, None]; f = int(.5 * SR); x[-f:] *= np.linspace(1, 0, f, dtype=np.float32)[:, None]; g = 10 ** ((-14 - forca(x)) / 20)
    for _ in range(2):
        y, s = segura(x * np.float32(g)); g *= 10 ** ((-14 - forca(y)) / 20)
    y, s = segura(x * np.float32(g)); print(f"voz {V:.1f} | " + " | ".join(f"{k} {n - V:+.1f}" for k, n in sem.items()) + f" LU; tudo {forca(y):.1f} LUFS, pico {20 * math.log10(max(y.max(), -y.min())):.1f} dB; seguro em {100 * (s < .99).mean():.1f}% do tempo, no máximo {20 * math.log10(s.min()):.1f} dB")
    R_ = json.load(open(SOM + "/efeitos.json")); q = s.copy(); o = []
    while len(o) < 14 and q.min() < .70:
        i = int(q.argmin()); h = i * 48 / SR; o.append(f"{h:.1f}s {20 * math.log10(q[i]):.1f} dB ({min(R_, key=lambda z: abs(z[0] - h))[1]})"); q[max(0, i - 500):i + 500] = 1
    print("   onde mais segurou:", "; ".join(o)); grava(SOM + "/final.wav", y); json.dump(dict(ganho=float(g)), open(SOM + "/mistura.json", "w"))


def grava(f, x):
    with wave.open(f, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        for a in range(0, len(x), 40 * SR):
            w.writeframes((np.clip(x[a:a + 40 * SR], -1, 1) * 32767).astype(np.int16).tobytes())


if __name__ == "__main__":
    for k in sys.argv[1:] or ["voz", "efeitos", "lugares", "musica", "mistura"]:
        globals()[k]()
