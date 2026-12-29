"""Desenho das capas animadas (ambiente bpy): os mesmos bonecos e cenários do episódio, mas pintados como desenho animado de verdade:
contorno preto grosso, sombra marcada, dobras na roupa, brilho, contraluz e fundo transparente.

  camada(...)  -> um boneco pronto, com transparência
  passes(...)  -> o cenário separado em cor pura, relevo, luz e distância; tools/capa_animada_ep08.py pinta e risca por cima
"""
import os, sys, math
os.environ.setdefault("LP_NUM_THREADS", "2")
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import cv2, numpy as np
import diretor as D, boneco as G, palco as PL
from boneco import A, giro, uni, lin, bola, passo, Tubo, TINTA, LINHA
ALTO = 60.0                                      # os bonecos ficam bem acima do cenário: atrás deles só existe céu, que vira transparente
PRETO = "#0B0712"

# ---------------------------------------------------------------- o jeito de pintar (troca os desenhos do palco só para a capa)
PL.FS_BONECO = PL.CAB + """uniform vec3 L, brilho, kE, kM, kA; uniform bool fantasma;
float sorte(vec3 p) { p = fract(p * .1031); p += dot(p, p.zyx + 31.32); return fract((p.x + p.y) * p.z); }
float ruido(vec3 p) { vec3 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); vec2 e = vec2(0, 1);
  return mix(mix(mix(sorte(i), sorte(i + e.yxx), f.x), mix(sorte(i + e.xyx), sorte(i + e.yyx), f.x), f.y), mix(mix(sorte(i + e.xxy), sorte(i + e.yxy), f.x), mix(sorte(i + e.xyy), sorte(i + e.yyy), f.x), f.y), f.z); }
float pano(vec3 p) { vec3 q = p * vec3(4.3, 4.3, 3.4); q += .9 * vec3(ruido(p * 3.1), ruido(p * 3.1 + 7.), ruido(p * 3.1 + 13.)); float a = 1. - abs(2. * ruido(q) - 1.), b = 1. - abs(2. * ruido(q * 1.9 + 5.) - 1.); return a * a * .82 + b * b * .18; }
void main() { vec3 n = normalize(N), v = normalize(olho - P); if (!gl_FrontFacing) n = -n; vec3 b = C.rgb; float claro = smoothstep(.45, .72, min(b.r, min(b.g, b.b))), nv = dot(n, v);
  if (C.a < .3) { S = fantasma ? vec4(mix(b, vec3(.02, .16, .62), smoothstep(0., .6, 1. - X.y)), mix(X.y, 1., .72)) : vec4(b, 1); return; }
  float pele = max(claro, step(C.a, .8)); vec3 m = n;
  if (pele < .5) { float d = .004, h = pano(P); vec3 g = vec3(pano(P + vec3(d, 0, 0)) - h, pano(P + vec3(0, d, 0)) - h, pano(P + vec3(0, 0, d)) - h) / d; g -= dot(g, n) * n; m = normalize(n - g * .055 * kM.x); }
  float nl = dot(m, L); vec3 s1 = mix(pow(b, vec3(1.38)) * .74, b * vec3(.60, .58, .90), claro), s2 = mix(pow(b, vec3(1.75)) * .46, b * vec3(.36, .34, .70), claro), hi = mix(b * 1.08 + vec3(.16, .15, .10) * (1. - .5 * claro), vec3(1), claro);
  float esc = 1. - smoothstep(.10, .45, max(b.r, max(b.g, b.b))); s1 = mix(s1, b * .74, esc); s2 = mix(s2, b * .46, esc); hi += vec3(.09, .10, .26) * esc; b *= 1. + .35 * esc;
  vec3 c = mix(s2, s1, smoothstep(-.52, -.40, nl)); c = mix(c, b * .93, smoothstep(.00, .10, nl)); c = mix(c, b * 1.03, smoothstep(.10, .60, nl)); c = mix(c, hi, smoothstep(.76, .86, nl) * mix(.75, .5, pele));
  c = mix(c * vec3(.42, .36, .60), c, clamp(X.x, 0., 1.)); float f = 1. - nv, lu = dot(n, L); c += vec3(1., .90, .62) * smoothstep(.58, .70, f) * smoothstep(.10, .45, lu) * mix(.42, .12, claro); c += vec3(.20, .45, 1.) * smoothstep(.60, .74, f) * smoothstep(-.05, -.45, lu) * .30;
  if (fantasma) S = vec4(mix(c * brilho, vec3(.42, .78, 1.), (1. - X.y) * .45), X.y); else S = vec4(c * brilho + (kE + kA) * 1e-9, 1); }"""
PL.FS_TINTA = PL.CAB + """uniform vec3 tinta; uniform bool fantasma;
void main() { S = fantasma ? vec4(mix(tinta, vec3(.02, .16, .62), smoothstep(0., .6, 1. - X.x)), mix(X.x, 1., .72)) : vec4(tinta, 1); }"""   # contorno azul na parte transparente, como no episódio, só que mais forte para aparecer na capa pequena
PASSE = """float m = QUAL.x; vec3 c = m < .5 ? cor_ : m < 1.5 ? n * .5 + .5 : m < 2.5 ? luz_ * .5 : vec3(clamp(log(1. + distance(P, olho)) / 5.2, 0., 1.)); """
PL.FS_LUZ = PL.CAB + """uniform sampler2D luz, reflexo; uniform vec3 cera, sala0, sala1, forca; uniform bool tem;
void main() { vec3 n = normalize(N); if (dot(n, olho - P) < 0.) n = -n; vec3 luz_ = texture(luz, T).rgb, cor_ = C.rgb + X.rgb; """ + PASSE.replace("QUAL", "forca") + """if (tem) c += (texture(reflexo, vec2(0)).rgb + cera + sala0 + sala1) * 1e-9; S = vec4(c, 1); }"""
PL.FS_SIMPLES = PL.CAB + """uniform vec3 L, brilho;
void main() { vec3 n = normalize(N); if (dot(n, olho - P) < 0.) n = -n; vec3 cor_ = C.rgb, luz_ = vec3(faixa(dot(n, L), -.2, .5)); """ + PASSE.replace("QUAL", "brilho") + """S = vec4(c, 1); }"""

ROSTO = G.rosto; CARA = [None]
G.rosto = lambda B, K, *a, **k: (CARA[0] or ROSTO)(B, K, *a, **k)
MAO, SAPATO, GRANDE = G.mao, G.sapato, dict(mao=1.20, pe=1.12)      # mãos e pés um pouco maiores, como em desenho animado
G.mao = lambda B, pulso, d, up, k=1.0, *a, **kw: MAO(B, pulso + uni(d) * (0.13 if getattr(B, "lugar", "") in GRANDE else 0), d, up, k * GRANDE.get(getattr(B, "lugar", ""), GRANDE["mao"]), *a, **kw)
BRACO, PERNA = G.braco, G.perna


def vinco(B, T, t, v, abre=45, larg=0.045, curva=0.03, h=0.008):
    """uma dobra do pano: risco fino, grosso e fino de novo, atravessado no tubo e virado para o lado v"""
    j = int(np.clip(t, 0, 1) * (len(T.C) - 1)); a = math.degrees(math.atan2(v @ T.B[j], v @ T.N[j])); u = np.linspace(-1, 1, 9); x, n = T.pele(np.clip(t + curva * (1 - u ** 2), 0.02, 0.98), a + u * abre, h); B.tinta(x, [0.006, larg * 0.6, larg, larg * 0.75, larg * 0.4, 0.006], n, n=24, m=8, cap=3)


def braco(B, S, E, W, r, cor, up=None, dobras=(), **k):
    """a manga do episódio com dobras de verdade no ombro, no cotovelo e antes do punho"""
    T = BRACO(B, S, E, W, r, cor, up, (), **k); S, E, W = (np.asarray(v, float) for v in (S, E, W)); a, b = np.linalg.norm(E - S), np.linalg.norm(W - E); e = a / (a + b); d = uni((S + W) / 2 - E + A(1e-3, 0, 0)); q = uni(d * 0.75 + A(0, -0.85, 0)); f = A(0, -1, 0.0)
    fecha = float(uni(S - E) @ uni(W - E)) > -0.55; g = 0.17 if fecha else 0.10; q = uni(d * 0.35 + A(0, -1, 0)) if fecha else q                                     # cotovelo muito dobrado: menos riscos, mais separados
    for t, v, ab, la, cu in (*(() if fecha else ((e - g, q, 34, 0.040, 0.045), (e, q, 48, 0.050, 0.012), (e + g, q, 34, 0.040, -0.045))), (0.80, uni(f + d * 0.3), 40, 0.036, 0.022), (0.87, uni(f - d * 0.5), 30, 0.030, 0.018), (0.13, uni(f - d * 0.2), 34, 0.034, 0.05)):
        vinco(B, T, t, v, ab, la, cu)
    return T


def perna(B, s, L, z0, cor, *a, **k):
    T, onde = PERNA(B, s, L, z0, cor, *a, **k); f = A(0, -1, 0); d = A(s, 0, 0)
    for t, v, ab, la, cu in ((0.40, uni(f - d * 0.9), 38, 0.040, 0.05), (0.50, uni(f - d * 1.1), 44, 0.046, 0.0), (0.60, uni(f - d * 0.9), 34, 0.038, -0.05), (0.76, uni(f + d * 0.6), 44, 0.036, 0.03), (0.84, uni(f - d * 0.3), 52, 0.040, 0.025), (0.22, uni(f + d * 0.8), 32, 0.034, 0.06)):
        vinco(B, T, t, v, ab, la, cu)
    return T, onde


def sapato(B, p, k=1.0, giro_=0.0, cor="#EB5E4D", sola="#FFFFFF", pe=0.0, chinelo=False):
    """tênis de desenho: sola grossa com friso, bico branco, faixa do lado, língua e cadarço"""
    k = k * GRANDE["pe"]
    if chinelo:
        return SAPATO(B, p, k, giro_, cor, sola, pe, True)
    M = giro(giro_, pe, 0); o = np.asarray(p, float); Q = lambda P: np.asarray(P, float) @ M.T * k + o; zc = lambda x, y: 0.10 + 0.215 * np.sqrt(np.maximum(0, 1 - (x / 0.25) ** 2 - ((y + 0.12) / 0.43) ** 2)) - 0.085 * passo(-y, -0.05, 0.5) * passo(0.10 + 0.215 * np.sqrt(np.maximum(0, 1 - (x / 0.25) ** 2 - ((y + 0.12) / 0.43) ** 2)), 0.1, 0.3)
    S = bola((0, -0.14, 0.0), (0.285, 0.485, 0.17), 18, 40); S[..., 2] = np.clip(S[..., 2], -0.045, 0.10) + 0.045; B.poe(Q(S), sola); U = bola((0, -0.12, 0.10), (0.250, 0.43, 0.215), 24, 40); y0 = U[..., 1].copy(); f = passo(-U[..., 1], -0.05, 0.5); U[..., 2] = np.maximum(U[..., 2], 0.07) - 0.085 * f * passo(U[..., 2], 0.1, 0.3)
    C = np.empty(U.shape); C[:] = lin(cor); C[y0 < -0.455] = lin("#FFFFFF"); B.poe(Q(U), C); g = np.linspace(-1, 1, 15); x = 0.165 * g; y = -0.415 - 0.050 * np.sqrt(np.maximum(0, 1 - g ** 2)) + 0.012; B.tinta(Q(np.stack([x, y, zc(x, y) + 0.010], 1)), 0.026 * k, M @ A(0, -0.6, 1), n=26, m=8)       # costura do bico
    a = np.radians(np.linspace(150, 390, 40)); B.tinta(Q(np.stack([0.287 * np.cos(a), -0.14 + 0.488 * np.sin(a), np.full(40, 0.088)], 1)), 0.022 * k, uni(M @ A(0, -0.4, 1)), n=60, m=6)                                                                                          # friso da sola
    for j in range(3):
        y = -0.12 - j * 0.085; x = np.linspace(-0.115 + 0.008 * j, 0.115 - 0.008 * j, 7); B.tinta(Q(np.stack([x, y + 0.022 * np.cos(x * 14), zc(x, np.full(7, y)) + 0.020], 1)), 0.070 * k, M @ A(0, -0.3, 1), TINTA, n=12, m=8); B.tinta(Q(np.stack([x, y + 0.022 * np.cos(x * 14), zc(x, np.full(7, y)) + 0.030], 1)), 0.042 * k, M @ A(0, -0.3, 1), "#FFFFFF", n=12, m=8)
    for s in (-1, 1):                                            # faixa do lado
        y = np.linspace(-0.02, -0.26, 7); z = 0.135 + 0.05 * np.linspace(1, 0, 7); x = s * 0.25 * np.sqrt(np.maximum(0, 1 - ((y + 0.12) / 0.43) ** 2 - ((z - 0.10) / 0.215) ** 2)); B.tinta(Q(np.stack([x * 1.03, y, z], 1)), [0.02 * k, 0.05 * k, 0.055 * k, 0.02 * k], M @ A(s, 0, 0.2), "#FFFFFF", n=14, m=8)


G.braco, G.perna, G.sapato = braco, perna, sapato
li = lambda x: np.where(x <= 0.04045, x / 12.92, ((x + 0.055) / 1.055) ** 2.4)
sr = lambda x: np.where(x <= 0.0031308, x * 12.92, 1.055 * np.maximum(x, 1e-9) ** (1 / 2.4) - 0.055)
_foto = lambda F, nome, cam, at, c, **k: li(np.array(F.P.quadro(nome, cam, at, {q: PL.matriz((0, 0, -50), k=1e-4) for q in F.P.cenario(nome)["soltas"]} if nome == "estudio" else None, (), (), ceu=(c, c, c, 1.0), nevoa=((0, 0, 0, 0), (0, 1, 0, 0)), reflexo=False, **k), np.float32) / 255)


def _cru(P):
    """lê o último desenho com todos os números, sem arredondar para 256 tons"""
    if not hasattr(P, "cru"):
        c = P.ctx; P.cru = c.program(vertex_shader=PL.VS_FIM, fragment_shader="#version 450\nuniform sampler2DMS img; uniform int F; out vec4 S; void main() { ivec2 q = ivec2(gl_FragCoord.xy) * F; vec4 c = vec4(0); for (int i = 0; i < 4 * F * F; i++) c += texelFetch(img, q + ivec2((i >> 2) & (F - 1), i >> 3), i & 3); S = c / float(4 * F * F); }"); P.cru["F"].value = P.ss; P.vcru = c.vertex_array(P.cru, []); P.fcru = c.framebuffer([c.texture((P.W, P.H), 4, dtype="f4")])
    P.fcru.use(); P.mc.use(0); P.cru["img"].value = 0; P.vcru.render(4, vertices=3); return np.frombuffer(P.fcru.read(components=4, dtype="f4", alignment=1), np.float32).reshape(P.H, P.W, 4)[::-1, :, :3].copy()


def tela(cam, res, p):
    """onde um ponto do mundo aparece na imagem (x, y, distância)"""
    o = A(*cam[0]); f = uni(A(*cam[1]) - o); r = uni(np.cross(f, (0, 0, 1))); u = np.cross(r, f); v = A(*p) - o; d = v @ f; k = res / 2 / math.tan(math.radians(cam[2] / 2)); return res / 2 + v @ r / d * k, res * 9 / 32 - v @ u / d * k, d


def olhar(cam):
    """câmera (lugar, alvo, abertura, inclinação) -> para a frente, para a direita e o giro que deixa um boneco de frente para ela"""
    f = uni((A(*cam[1]) - A(*cam[0])) * A(1, 1, 0)); r = uni(np.cross(f, (0, 0, 1))); return f, r, math.degrees(math.atan2(-f[0], f[1]))


def camada(F, cam, monta, L=(-0.55, -0.50, 0.67), luz=(1.0, 1.0, 1.0), fino=1.6, dentro=2.6, sombra=False, vidro=None):
    """desenha o que monta(s, z) puser em cena (z = altura do chão) e devolve (altura, largura, 4) em 0..1 com a transparência certinha nas bordas
    fino = contorno de fora; dentro = grossura (em pontos de uma tela de 1280) dos riscos entre uma peça e outra; sombra=True devolve também a sombra no chão
    vidro = função(lugar, pontos) -> quanto cada ponto aparece (1 = inteiro, 0 = invisível): deixa uma parte transparente e azulada, igual no episódio"""
    s = D.Quadro(F, dict(id="capa", cen="estudio", q0=16290, q1=16350), 16310); s.L, s.luz = tuple(L), luz; z = A(0, 0, ALTO); s.cam(A(*cam[0]) + z, A(*cam[1]) + z, cam[2], cam[3] if len(cam) > 3 else 0.0, k=0); at = s.ator
    def ator(*a, **k):
        r = at(*a, **k); r.fino, r.ppu = fino, None; r.marca, r.lugar = [], "corpo"; po, pa = r.poe, r.parte
        def poe(P, cor, linha=LINHA, amb=1.0, chapado=False, pele=False):
            r.marca.append((r.lugar, bool(chapado), bool(linha))); return po(P, cor, linha, amb, chapado, pele)
        def parte(nome):
            r.lugar = nome; pa(nome)
        r.poe, r.parte = poe, parte; return r
    s.ator = ator; monta(s, z); F.P.p["tinta"]["tinta"].value = tuple(map(float, lin(PRETO))); velha = lin(TINTA)
    for a in s.at:
        i = 0
        for n, m in a.F:                                         # só peça inteira da cor da tinta vira preta (o degradê do olho passa por essa cor e ficaria com pontinhos)
            v = a.V[i:i + n * m]; i += n * m; q = np.abs(v[:, 6:9] - velha).max(1) < 2e-3
            if q.mean() > 0.9:
                v[q, 6:9] = lin(PRETO)
        if vidro and len(a.marca) == len(a.F):
            i = j = 0; fh = iter(a.FH)
            for (n, m), (lugar, chapado, linha) in zip(a.F, a.marca):
                a.V[i:i + n * m, 11] = vidro(lugar, a.V[i:i + n * m, :3] - z); i += n * m
                if linha:
                    n, m = next(fh); a.H[j:j + n * m, 3] = vidro(lugar, a.H[j:j + n * m, :3] - z); j += n * m
            a.fan = bool(a.V[:, 11].min() < 0.999)
    def fora():
        p, b = (_foto(F, "estudio", s.camera, s.at, c) for c in ("#000000", "#FFFFFF")); a = np.clip(1 - (b - p).mean(2), 0, 1); a = np.where(a > 0.985, 1, np.where(a < 0.012, 0, a)); return np.dstack([sr(np.clip(p / np.maximum(a, 1e-3)[..., None], 0, 1)), a]).astype(np.float32)
    im = fora()
    if dentro and all(len(a.marca) == len(a.F) for a in s.at):
        velhos = [(a.V.copy(), a.H.copy(), a.fan) for a in s.at]; g = np.random.default_rng(3); cores = {}
        for i, a in enumerate(s.at):
            k = 0; ult = None; a.fan = False; a.V[:, 11] = 1
            for j, ((n, m), (lugar, chapado, linha)) in enumerate(zip(a.F, a.marca)):
                v = a.V[k:k + n * m]; k += n * m
                if chapado:
                    v[:, :3] = (0, 0, -900); continue            # riscos, olhos e boca não ganham outro risco em volta
                q = (i, lugar) if lugar.startswith("mao") else (i, j) if linha or ult is None else ult; ult = q; c = cores.setdefault(q, g.choice([0.15, 0.5, 1.0], 3) * g.uniform(0.75, 1.0, 3)); v[:, 6:9] = c; v[:, 9] = 0; v[:, 10] = 1
            a.H[:, :3] = (0, 0, -900)
        F.P.quadro("estudio", s.camera, s.at, {q: PL.matriz((0, 0, -50), k=1e-4) for q in F.P.cenario("estudio")["soltas"]}, (), (), ceu=("#000000",) * 3 + (1.0,), nevoa=((0, 0, 0, 0), (0, 1, 0, 0)), reflexo=False); d = _cru(F.P)
        for a, (V, H, fan) in zip(s.at, velhos):
            a.V, a.H, a.fan = V, H, fan
        r = np.zeros(d.shape[:2], np.float32)
        for e in (0, 1):
            r = np.maximum(r, np.abs(np.roll(d, -1, e) - np.roll(d, 1, e)).max(2))
        k = d.shape[1] / 1280; w = max(1, int(round(dentro * k)) | 1); r = np.clip(r * 3, 0, 1); r = cv2.dilate(r, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (w, w))) if w > 1 else r; r = np.clip(cv2.GaussianBlur(r, (0, 0), 0.55 * max(k, 1)) * 1.5 - 0.25, 0, 1) * (im[..., 3] > (0.12 if vidro else 0.5)); v = im[..., 3:]; w = G.passo(1 - cv2.erode(np.where(d.max(2) > 0.02, im[..., 3], 1).astype(np.float32), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(9 * k) | 1,) * 2)), 0, 0.6)[..., None] if vidro else 0; c = sr(lin(PRETO) * (1 - w) + A(0.02, 0.16, 0.62) * w); im[..., :3] = im[..., :3] * (1 - r[..., None]) + c * r[..., None]; im[..., 3] = np.where(v[..., 0] < 0.985, v[..., 0] + (1 - v[..., 0]) * 0.72 * r, v[..., 0])
    if not sombra:
        return im
    l = uni(A(*L))
    for a in s.at:                                               # a sombra é o próprio boneco achatado no chão, na direção da luz
        h = np.maximum(a.V[:, 2] - ALTO, 0); a.V[:, 0] -= l[0] / l[2] * h; a.V[:, 1] -= l[1] / l[2] * h; a.V[:, 2] = ALTO + 0.004; a.V[:, 6:10] = (0, 0, 0, 0); a.H[:, 2] = ALTO - 5; a.H[:, :2] = 0
    return im, fora()[..., 3]


def passes(F, nome, cam):
    """o cenário em cor pura, relevo, luz gravada, distância (em metros) e onde é céu"""
    s = D.Quadro(F, dict(id="capa", cen=nome, q0=16290, q1=16350), 16310); s.cam(*cam[:3], cam[3] if len(cam) > 3 else 0.0, k=0)
    def v(q, c="#000000"):
        F.P.quadro(nome, s.camera, (), None, (), (), ceu=(c, c, c, 1.0), nevoa=((0, 0, 0, 0), (0, 1, 0, 0)), reflexo=False, forca=(q, 0, 0), luz_soltas=(q, 0, 0)); return _cru(F.P)
    d = v(3); a = np.clip(1 - (v(3, "#FFFFFF") - d).mean(2), 0, 1); k = np.maximum(a, 1e-3)[..., None]; return dict(cor=v(0) / k, relevo=v(1) / k * 2 - 1, luz=v(2) / k * 2, longe=np.expm1(np.minimum(d[..., 0] / k[..., 0], 1) * 5.2), solido=a)


# ---------------------------------------------------------------- caras exageradas
def _disco(K, c, r, d0, raio, h, m=30, n=5):
    """rodinha que acompanha a curva do olho: d0 = para onde olha, raio em ângulo"""
    d0 = uni(A(*d0)); u = uni(np.cross(d0, (0, 0, 1))); v = np.cross(u, d0); t = np.linspace(0, 2 * np.pi, m, endpoint=False); k = np.linspace(0, 1, n)[:, None, None] * raio; q = uni(d0 + k * (np.cos(t)[None, :, None] * u + np.sin(t)[None, :, None] * v)); return (q * r * (1 + h)) @ K.M.T + c


def olhao(B, K, s, uv=(0.36, 0.04), r=(0.31, 0.25, 0.41), sai=0.05, olha=(-0.35, -1, 0.0), iris="#B0683A", ri=0.36, rp=0.20, cilios=False):
    """um olho pulando para fora do rosto"""
    r = A(*r); c, n = K.em(s * uv[0], uv[1], 0.0); c = c + n * sai; B.poe(bola((0, 0, 0), r, 34, 46) @ K.M.T + c, "#FFFFFF", LINHA * 1.05, amb=1.0)
    B.poe(_disco(K, c, r, olha, ri + 0.055, 0.004), TINTA, 0, chapado=True); B.poe(_disco(K, c, r, olha, ri, 0.008), iris, 0, chapado=True); B.poe(_disco(K, c, r, olha, rp, 0.012), "#160830", 0, chapado=True)
    d = uni(A(*olha)); B.poe(_disco(K, c, r, d + A(-0.13, 0, 0.17), rp * 0.52, 0.018), "#FFFFFF", 0, chapado=True); B.poe(_disco(K, c, r, d + A(0.15, 0, -0.14), rp * 0.26, 0.018), "#FFFFFF", 0, chapado=True)
    for a, l in ((18, 0.17), (44, 0.19), (70, 0.17)) if cilios else ():
        a = math.radians(a); p = A(s * math.cos(a) * r[0], -0.06, math.sin(a) * r[2]); f = uni(A(s * math.cos(a) * 0.9, -0.15, math.sin(a) + 0.25)); q = np.stack([p * 0.98, p + f * l * 0.55, p + f * l + A(0, 0, l * 0.25)]) @ K.M.T + c; B.poe(Tubo(q, [0.036, 0.028, 0.008], 10, 10, 4).P, TINTA, 0, chapado=True)


def bocao(B, K, z=-0.50, w=0.33, cima=0.18, baixo=0.34, cai=0.10, aperta=0.74, treme=0.012):
    """boca de desespero: estreita em cima, larga embaixo, com os cantos caídos e o lábio de baixo tremendo"""
    v = np.linspace(0, 2 * np.pi, 72, endpoint=False); co, se = np.cos(v), np.sin(v); q = 2 / 2.9; X, Y = np.sign(co) * np.abs(co) ** q, np.sign(se) * np.abs(se) ** q; u = (Y + 1) / 2; lar = w * X * (1 - (1 - aperta) * u); alt = np.where(Y > 0, Y * cima, Y * baixo) - cai * np.abs(X) ** 2.4 * (0.35 + 0.65 * u) + treme * np.sin(X * 10) * (Y < -0.3); P = np.stack([lar, z + alt], 1); K.mancha(B, P, "#560C30", 0.006, 7)
    lx = 0.72 * co; L = np.stack([w * lx * 0.98, z - baixo * 0.66 + np.where(se > 0, 0.15 * se * (1 - 0.22 * np.exp(-(lx / 0.14) ** 2)), 0.075 * se) - cai * 0.35 * np.abs(lx) ** 2.4], 1); K.mancha(B, L, "#FF6F86", 0.018, 8)
    x2 = np.linspace(-0.80, 0.80, 26); topo = cima * (1 - np.abs(x2) ** 2.9) ** (1 / 2.9) - cai * np.abs(x2) ** 2.4 - 0.02; T = np.vstack([np.stack([w * aperta * x2, z + topo], 1), np.stack([w * aperta * x2[::-1], z + topo[::-1] - 0.095 * (1 - (np.abs(x2[::-1]) / 0.86) ** 5)], 1)]); K.mancha(B, T, "#FFFFFF", 0.022, 5)
    K.traco(B, np.vstack([P, P[:1]])[::2], 0.080, TINTA, 0.020, 110, 12)


def cara_mae(olha=(-0.62, -1, -0.10), k=1.0, **b):
    def f(B, K, *a, **kw):
        for s in (-1, 1):
            K.mancha(B, G.oval(s * 0.345, -0.05, 0.305 * k, 0.385 * k), TINTA, 0.004, 4); olhao(B, K, s, (0.345, -0.05), A(0.275, 0.22, 0.355) * k, 0.045, olha, ri=0.34, rp=0.18, cilios=True)
        bocao(B, K, **{**dict(z=-0.60, w=0.255, cima=0.11, baixo=0.33, cai=0.05, aperta=0.80, treme=0.0), **b})
    return f


def cara_confusa(olha=(-0.075, -0.035), boca="torta"):
    """cara de "ué?": uma sobrancelha lá em cima e a outra caída, um olho maior que o outro e a boca torta
    olha = para onde os olhos vão (direita, cima); boca = "torta" (risco em onda) ou "ha" (aberta de lado)"""
    def f(B, K, *a, **kw):
        esc, cl = lin("#1B0A48"), lin("#6A4BE0")
        for lado, rx, rz, sob in ((-1, 0.215, 0.275, ((-0.70, 0.36), (-0.54, 0.455), (-0.34, 0.505), (-0.14, 0.52))), (1, 0.250, 0.350, ((0.10, 0.655), (0.26, 0.785), (0.46, 0.790), (0.66, 0.665)))):
            x, z = lado * 0.37 + olha[0], 0.06 + olha[1]; cor = lambda g: esc + (cl - esc) * (passo(-(g[..., 1] - z) / rz, 0.15, 1.05) * 0.62)[..., None]
            K.mancha(B, G.oval(x, z, rx, rz, 120), cor, 0.006, 36); K.traco(B, [(x + rx * 1.03 * math.cos(v), z + rz * 1.03 * math.sin(v)) for v in np.radians(np.linspace(154, 26, 7))], [0.05, 0.072, 0.08, 0.08, 0.08, 0.072, 0.05], TINTA, 0.012, 24)
            for dx, dz, r in ((-0.30, 0.34, 0.084), (0.38, -0.14, 0.044), (-0.02, -0.55, 0.030)):
                r = r * rz / 0.35; K.mancha(B, G.oval(x + rx * dx, z + rz * dz, r, r * 1.18, 20), "#FFFFFF", 0.020, 2)
            K.traco(B, sob, [0.10, 0.145, 0.145, 0.10], TINTA, 0.012, 24, 12, 0.6)
        ox = olha[0] * 0.8
        if boca == "torta":
            u = np.linspace(-1, 1, 15); K.traco(B, np.stack([ox + 0.02 + 0.27 * u, -0.505 + 0.055 * np.sin(u * 4.1 + 0.55) + 0.045 * u], 1), 0.10, TINTA, 0.014, 60, 12)
        else:
            v = np.linspace(0, 2 * np.pi, 56, endpoint=False); x, y = np.cos(v), np.sin(v); P = np.stack([0.185 * x, 0.115 * y * (1 + 0.30 * x)], 1) @ np.array([[math.cos(0.30), math.sin(0.30)], [-math.sin(0.30), math.cos(0.30)]]) + (ox, -0.52); K.mancha(B, P, "#560C30", 0.006, 6); L = np.stack([0.110 * x, 0.045 * y], 1) + (ox - 0.005, -0.578); K.mancha(B, L, "#FF6F86", 0.012, 4); K.traco(B, np.vstack([P, P[:1]])[::2], 0.080, TINTA, 0.016, 90, 12)
    return f
