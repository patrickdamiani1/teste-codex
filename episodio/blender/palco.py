"""Palco: desenha os quadros do EP08 (e dos próximos) direto com OpenGL no processador, em qualquer cenário.

  - cenário parado: malha com a luz já gravada (feita por blender/assar_cenario.py -> build/ep8/cenarios/<nome>.npz)
  - peças soltas do cenário (porta, balanço, portão): giram e andam com uma matriz
  - atores: bonecos de blender/boneco.py, sem passar pelo Blender; podem ficar transparentes por partes
  - chão encerado ou molhado, sombras macias, figuras coladas (cartaz, tela, letreiro), brilhos, chuva e céu

A conta de cor é a mesma dos materiais aprovados na prévia (blender/rapido.py).
"""
import os, math, sys
os.environ.setdefault("LP_NUM_THREADS", "1")
import moderngl
import numpy as np
import boneco as G
from boneco import A, lin, uni, passo, giro, mix, TINTA

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CEN = os.path.join(RAIZ, "build", "ep8", "cenarios")
MAC = sys.platform == "darwin" or os.environ.get("PALCO_GL") == "410"       # o Mac só tem OpenGL 4.1 (PALCO_GL=410 testa esse caminho no Linux)
VER = "#version 410" if MAC else "#version 450"

VS = VER + """
layout(location=0) in vec3 pos; layout(location=1) in vec3 nor; layout(location=2) in vec2 uv; layout(location=3) in vec4 cor; layout(location=4) in vec4 ext;
uniform mat4 M, VP; uniform vec4 corte0; out vec3 P; out vec3 N; out vec2 T; out vec4 C; out vec4 X; invariant gl_Position;
void main() { vec4 w = M * vec4(pos, 1); P = w.xyz; N = mat3(M) * nor; T = uv; C = cor; X = ext; gl_Position = VP * w; gl_ClipDistance[0] = dot(corte0, w); }"""
CAB = VER + """
in vec3 P; in vec3 N; in vec2 T; in vec4 C; in vec4 X; out vec4 S; uniform vec3 olho; uniform vec4 nevoa, nevoa2;
float faixa(float v, float a, float b) { float t = clamp((v - a) / (b - a), 0., 1.); return t * t * (3. - 2. * t); }
vec3 longe(vec3 c) { return nevoa.a > 0. ? mix(c, nevoa.rgb, nevoa.a * faixa(distance(P, olho), nevoa2.x, nevoa2.y)) : c; }
"""


def pula(fs):
    """ponto escondido atrás de outra coisa não faz a conta da luz (o processador fazia e jogava fora); a imagem fica idêntica.  PULA=0 desliga, para comparar"""
    if MAC or os.environ.get("PULA") == "0" or fs.count("void main() {") != 1:
        return fs
    return fs.replace("#version 450\n", "#version 450\n#extension GL_ARB_post_depth_coverage : require\nlayout(early_fragment_tests) in; layout(post_depth_coverage) in;\n", 1).replace("void main() {", "void pinta() {") + "\nvoid main() { if (gl_SampleMaskIn[0] != 0) pinta(); }"


FS_LUZ = CAB + """uniform sampler2D luz, reflexo; uniform vec3 cera, sala0, sala1, forca; uniform bool tem; uniform mat4 VP;
float fresnel(float c, float ior) { float g = ior * ior - 1. + c * c; if (g <= 0.) return 1.; g = sqrt(g); float a = (g - c) / (g + c), b = (c * (g + c) - 1.) / (c * (g - c) + 1.); return .5 * a * a * (1. + b * b); }
void main() { vec3 c = texture(luz, T).rgb * forca * C.rgb + X.rgb; if (C.a > .5 && tem) { vec3 n = normalize(N), v = normalize(olho - P); float k = clamp(fresnel(abs(dot(n, v)), cera.x) * cera.y + cera.z, 0., 1.);
  vec3 r = reflect(-v, n); r.z = max(r.z, .01); vec3 m = max((sala0 - P) / r, (sala1 - P) / r); float d = min(min(m.x, m.y), m.z); vec3 q = P + d * r;
  vec4 w = VP * vec4(q.xy, -q.z, 1); c = mix(c, texture(reflexo, clamp(w.xy / max(w.w, .01) * .5 + .5, 0., 1.)).rgb, k); } S = vec4(longe(c), 1); }"""
FS_SIMPLES = CAB + """uniform vec3 L, brilho; void main() { vec3 n = normalize(N); if (!gl_FrontFacing) n = -n; S = vec4(longe(C.rgb * mix(X.x, X.y, faixa(dot(n, L), -.6, .8)) * brilho), 1); }"""
FS_BONECO = CAB + """uniform vec3 L, brilho, kE, kM, kA; uniform bool fantasma;
void main() { vec3 n = normalize(N); if (!gl_FrontFacing) n = -n; float nl = dot(n, L), nv = dot(n, normalize(olho - P)); vec3 b = C.rgb, e = b * kE, m = b * kM;
  vec3 c = mix(e, m, faixa(nl, -.75, .15)); c = mix(c, b, faixa(nl, -.15, .62)); c = mix(c, e, clamp(faixa(nv, .62, .30) * faixa(nl, .25, -.35) * .55, 0., 1.)); c = mix(c, m, clamp(faixa(nv, .30, .14) * faixa(nl, .15, -.3) * .75, 0., 1.));
  c = mix(c, b * vec3(1.12, 1.10, 1.02) + vec3(.07, .066, .055), faixa(nl, .62, 1.) * .75); c = mix(c * kA, c, clamp(X.x, 0., 1.)); c = mix(b * min(brilho, vec3(1)), c * brilho, clamp(C.a, 0., 1.));
  if (fantasma) { c = mix(c, vec3(.42, .78, 1.), (1. - X.y) * .45); S = vec4(c, X.y); } else S = vec4(longe(c), 1); }"""
FS_TINTA = CAB + """uniform vec3 tinta; uniform bool fantasma; void main() { S = fantasma ? vec4(mix(tinta, vec3(.10, .30, .80), (1. - X.x) * .55), mix(X.x, 1., .45)) : vec4(tinta, 1); }"""
FS_SOMBRA = CAB + "void main() { S = C; }"
FS_FIGURA = CAB + """uniform sampler2D img; uniform vec4 tom; uniform vec3 soma; void main() { vec4 t = texture(img, T); vec3 c = mix(t.rgb / 12.92, pow((t.rgb + .055) / 1.055, vec3(2.4)), step(.04045, t.rgb)); S = vec4(c * tom.rgb + soma, t.a * tom.a); }"""
VS_FIM = VER + "\nout vec2 Q; void main() { gl_Position = vec4(gl_VertexID == 1 ? 3. : -1., gl_VertexID == 2 ? 3. : -1., 1., 1.); Q = gl_Position.xy; }"
FS_CEU = VER + """
in vec2 Q; out vec4 S; uniform mat4 inv; uniform vec3 alto, baixo, chao; uniform float curva;
void main() { vec4 a = inv * vec4(Q, -1, 1), b = inv * vec4(Q, 1, 1); vec3 d = normalize(b.xyz / b.w - a.xyz / a.w); float z = d.z; S = vec4(z > 0. ? mix(baixo, alto, pow(clamp(z, 0., 1.), curva)) : mix(baixo, chao, clamp(-z * 6., 0., 1.)), 1); }"""
FS_FIM = VER + """
uniform sampler2DMS img; uniform sampler2D grao; uniform float peso[16]; uniform int F; out vec4 S;
void main() { ivec2 q = ivec2(gl_FragCoord.xy) * F; vec3 c = vec3(0); for (int i = 0; i < 4 * F * F; i++) c += texelFetch(img, q + ivec2((i >> 2) & (F - 1), i >> 3), i & 3).rgb * peso[i];
  c = clamp(c, 0., 1.); c = mix(c * 12.92, 1.055 * pow(c, vec3(1. / 2.4)) - .055, step(.0031308, c)); S = vec4(c + (texelFetch(grao, ivec2(gl_FragCoord.xy), 0).r - .5) / 255., 1); }"""


# ---------------------------------------------------------------- atores
_IDX = {}


def indices(formas, fechadas=None):
    """triângulos de uma lista de grades (n, m): só depende das formas, então fica guardado; com fechadas, as partes fechadas vêm primeiro"""
    k = (formas, fechadas)
    if k not in _IDX:
        o, q, a = [], [], 0
        for i, (n, m) in enumerate(formas):
            f = G._faces(n, m) + a; (o if fechadas is None or fechadas[i] else q).append(np.concatenate([f[:, [0, 1, 2]], f[:, [0, 2, 3]]])); a += n * m
        v = np.concatenate(o + q).astype(np.int32).ravel(); _IDX[k] = v if fechadas is None else (v, sum(3 * len(x) for x in o), sum(3 * len(x) for x in q))
    return _IDX[k]


def ralo(P, C, ppu, erro=0.28):
    """de quantas em quantas linhas e colunas a grade pode pular: mede de verdade quanto o contorno e a cor mudariam (em pontos da tela)"""
    def cabe(A_, q, k, eixo):
        """tirando as linhas que não são múltiplas de k: distância de cada ponto tirado até a reta que passa a ligar os vizinhos"""
        A_, q = (A_, q) if eixo == 0 else (A_.swapaxes(0, 1), q.swapaxes(0, 1)); n = A_.shape[0]; fica = np.unique(np.r_[np.arange(0, n, k), n - 1]) if eixo == 0 else np.arange(0, n + 1, k); i = np.setdiff1d(np.arange(n), fica % n); j = np.searchsorted(fica, i); a, b = fica[j - 1] % n, fica[j] % n; u = A_[b] - A_[a]; v = A_[i] - A_[a]; t = np.clip((v * u).sum(-1) / np.maximum((u * u).sum(-1), 1e-12), 0, 1); d = v - u * t[..., None]; w = ((i - fica[j - 1]) / (fica[j] - fica[j - 1])).reshape((-1,) + (1,) * (q.ndim - 1))
        return (d * d).sum(-1).max() * ppu * ppu < erro * erro and np.abs(q[i] - q[a] * (1 - w) - q[b] * w).max() < 0.03
    n, m = P.shape[:2]; r = []
    for eixo, t in ((0, n), (1, m)):
        k = 1
        for x in (4, 3, 2):
            if (t % x == 0 if eixo else t > 4) and t // x >= 5 and cabe(P, C, x, eixo):
                k = x; break
        r.append(np.unique(np.r_[np.arange(0, t, k), t - 1]) if eixo == 0 else np.arange(0, t, k))
    return r


class Ator(G.Boneco):
    """um boneco que não passa pelo Blender: guarda os pontos prontos para o OpenGL"""
    def __init__(s, nome, L=(-0.62, -0.42, 0.66), luz=(1.0, 1.0, 1.0)):
        s.nome, s.fino, s.lagrimas, s.alfa = nome, 1.0, None, 1.0; s.o = s.h = s.top = s.mat = None; s.L, s.luz = uni(L), np.asarray(luz, float); s.reflete = True; s.alfas = {}; s.ppu = None; s.zera()

    def zera(s):
        s.p, s.k, s.al = [], [], []; s.alfa = s.alfas.get("corpo", 1.0)

    def parte(s, nome):
        s.alfa = s.alfas.get(nome, s.alfas.get("tudo", 1.0))

    def poe(s, *a, **k):
        P = G.Boneco.poe(s, *a, **k); s.al.append(s.alfa); return P

    def fecha(s, M=np.eye(3), o=(0, 0, 0), k=1.0):
        """ppu (pontos de tela por raio de cabeça), quando dado, tira os pontos que não fazem diferença no tamanho em que ele aparece"""
        M = np.asarray(M, float); o = np.asarray(o, float); s.fechadas = tuple(bool(p[3]) and float(np.ptp(p[0][0], 0).max()) < 1e-5 and float(np.ptp(p[0][-1], 0).max()) < 1e-5 for p in s.p); fino = {}
        if s.ppu:
            for i, (P, c, am, w) in enumerate(s.p):
                a, b = ralo(P, c[..., :3], s.ppu)
                if len(a) < P.shape[0] or len(b) < P.shape[1]:
                    N = G.normais(P); e = lambda x: x[a][:, b] if np.ndim(x) >= 2 and x.shape[:2] == P.shape[:2] else x[a] if np.ndim(x) >= 2 and x.shape[0] == P.shape[0] else x[:, b] if np.ndim(x) >= 2 and x.shape[1] == P.shape[1] else x; fino[i] = N[a][:, b]; s.p[i] = (P[a][:, b], e(c), e(np.asarray(am)), w)
        F = tuple(p[0].shape[:2] for p in s.p); FH = tuple(p[0].shape[:2] for p in s.p if p[3]); n = sum(a * b for a, b in F); nh = sum(a * b for a, b in FH)
        V, H = np.empty((n, 12), np.float32), np.empty((nh, 4), np.float32); a = b = 0; fan = min(s.al) < 0.999 if s.al else False
        for i, ((P, c, am, w), al) in enumerate(zip(s.p, s.al)):
            q = P.shape[0] * P.shape[1]; N = fino[i] if i in fino else G.normais(P); v = V[a:a + q]; v[:, :3] = P.reshape(-1, 3); v[:, 3:6] = N.reshape(-1, 3); v[:, 6:10] = c.reshape(-1, 4); v[:, 10] = np.asarray(am).ravel(); v[:, 11] = al; a += q
            if w:
                H[b:b + q, :3] = (P + N * w * s.fino).reshape(-1, 3); H[b:b + q, 3] = al; b += q
        V[:, :3] = V[:, :3] @ M.T * k + o; V[:, 3:6] = V[:, 3:6] @ M.T; H[:, :3] = H[:, :3] @ M.T * k + o; s.V, s.H, s.F, s.FH, s.fan = V, H, F, FH, fan; s.zera(); return s


# ---------------------------------------------------------------- desenho
class Palco:
    def __init__(s, res=1920, ss=2):
        s.W, s.H, s.ss, s.poupa = res, res * 9 // 16, ss, True; c = s.ctx = moderngl.create_context(standalone=True, require=410) if sys.platform == "darwin" else moderngl.create_context(standalone=True, backend="egl"); W2, H2 = ss * s.W, ss * s.H; P = lambda fs: c.program(vertex_shader=VS, fragment_shader=pula(fs))
        s.p = dict(luz=P(FS_LUZ), simples=P(FS_SIMPLES), boneco=P(FS_BONECO), tinta=P(FS_TINTA), sombra=P(FS_SOMBRA), figura=P(FS_FIGURA)); s.fim = c.program(vertex_shader=VS_FIM, fragment_shader=FS_FIM); s.pceu = c.program(vertex_shader=VS_FIM, fragment_shader=FS_CEU); s.vfim, s.vceu = c.vertex_array(s.fim, []), c.vertex_array(s.pceu, [])
        s.mc = c.texture((W2, H2), 4, samples=4, dtype="f2"); s.ms = c.framebuffer([s.mc], c.depth_texture((W2, H2), samples=4)); s.rw, s.rh = s.W, s.H; s.rc = c.texture((s.rw, s.rh), 4, samples=4, dtype="f2"); s.rms = c.framebuffer([s.rc], c.depth_texture((s.rw, s.rh), samples=4))          # o reflexo do chão não precisa de tantos pontos
        s.tref = c.texture((s.rw, s.rh), 4, dtype="f2"); s.tref.filter = moderngl.LINEAR, moderngl.LINEAR; s.tref.repeat_x = s.tref.repeat_y = False; s.fref = c.framebuffer([s.tref]); s.saida = c.framebuffer([c.texture((s.W, s.H), 3)])
        g = np.random.default_rng(1).random((s.H, s.W), np.float32); s.grao = c.texture((s.W, s.H), 1, g.tobytes(), dtype="f4"); s.grao.filter = moderngl.NEAREST, moderngl.NEAREST
        bh = lambda x: 0.35875 - 0.48829 * np.cos(2 * np.pi * x) + 0.14128 * np.cos(4 * np.pi * x) - 0.01168 * np.cos(6 * np.pi * x); L = ((0.375, 0.125), (0.875, 0.375), (0.125, 0.625), (0.625, 0.875)); w = np.zeros(16)
        for i in range(4 * ss * ss):
            w[i] = bh((((i >> 2) & (ss - 1)) + L[i & 3][0]) / ss / 1.5 - 0.5 / 1.5 + 0.5) * bh(((i >> 3) + L[i & 3][1]) / ss / 1.5 - 0.5 / 1.5 + 0.5)
        s.fim["peso"].value = tuple((w / w.sum()).tolist()); s.fim["F"].value = ss; p = s.p["boneco"]; p["kE"].value, p["kM"].value, p["kA"].value = (tuple(map(float, lin(x))) for x in ("#B79BDC", "#D9C6F0", "#8F6FC4")); s.p["tinta"]["tinta"].value = tuple(map(float, lin(TINTA))); s.cen, s.imgs, s.buf, s.nomes = {}, {}, {}, None
        s.vq = c.buffer(np.array([(-.5, -.5, 0, 0, 0, 1, 0, 0), (.5, -.5, 0, 0, 0, 1, 1, 0), (.5, .5, 0, 0, 0, 1, 1, 1), (-.5, .5, 0, 0, 0, 1, 0, 1)], np.float32).tobytes()); s.iq = c.buffer(np.array([0, 1, 2, 0, 2, 3], np.int32).tobytes()); s.vfig = c.vertex_array(s.p["figura"], [(s.vq, "3f 3f 2f", *[k if k in s.p["figura"] else None for k in ("pos", "nor", "uv")])], s.iq) if all(k in s.p["figura"] for k in ("pos", "nor", "uv")) else c.vertex_array(s.p["figura"], [(s.vq, "3f 12x 2f", "pos", "uv")], s.iq)

    def vao(s, prog, vbo, fmt, ibo=None):
        """liga um pacote de pontos num desenho, pulando o que o desenho não usa"""
        p = s.p[prog]; f, a = [], []
        for k, t in fmt:
            usa = k in p; f.append(t if usa else "%dx" % (4 * int(t[0]))); a += [k] if usa else []
        return s.ctx.vertex_array(p, [(vbo, " ".join(f), *a)], ibo)

    # ---- cenário
    def cenario(s, nome):
        if nome in s.cen:
            return s.cen[nome]
        for k in list(s.cen):                                    # um cenário por vez na memória
            q = s.cen.pop(k); q["vbo"].release(); q["tex"].release(); [v["vbo"].release() for v in q["soltas"].values()]
        z = np.load(os.path.join(CEN, nome + ".npz"), allow_pickle=True); lm = z["luz"]; t = s.ctx.texture((lm.shape[1], lm.shape[0]), 3, np.ascontiguousarray(lm, np.float16).tobytes(), dtype="f2", alignment=1); t.filter = moderngl.LINEAR, moderngl.LINEAR
        fm = (("pos", "3f"), ("nor", "3f"), ("uv", "2f"), ("cor", "4f"), ("ext", "4f")); T = z["malha"]; b = s.ctx.buffer(T.astype(np.float32).tobytes()); q = dict(nome=nome, tex=t, vbo=b, vao=s.vao("luz", b, fm), bl=z["blocos"], bc=z["caixas"].astype(float), cu=z["fechados"] if "fechados" in z else np.zeros(len(z["blocos"]), bool), soltas={}, info=z["info"].item())
        for k in z["soltas"].item() if "soltas" in z else {}:
            m = z["soltas"].item()[k]; b = s.ctx.buffer(m["malha"].astype(np.float32).tobytes()); q["soltas"][k] = dict(vbo=b, vao=s.vao("simples", b, fm), eixo=np.asarray(m["eixo"], float), ang=float(m.get("ang", 0) or 0))
        s.cen[nome] = q; return q

    def gira_solta(s, nome, k, z=0.0, x=0.0, o=(0, 0, 0)):
        """matriz de uma peça solta: gira z graus (porta, portão) ou x graus (balanço) a partir da posição fechada"""
        v = s.cenario(nome)["soltas"][k]; return matriz(v["eixo"] + np.asarray(o, float), giro(v["ang"] + z, x))

    def imagem(s, nome, arr=None):
        """textura de uma figura (altura, largura, 4) em 0..255"""
        if arr is not None:
            if nome in s.imgs:
                s.imgs[nome].release()
            a = np.ascontiguousarray(arr[::-1], np.uint8); t = s.ctx.texture((a.shape[1], a.shape[0]), 4, a.tobytes(), alignment=1); t.build_mipmaps(); t.filter = moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR; t.repeat_x = t.repeat_y = False; s.imgs[nome] = t
        return s.imgs[nome]

    def _ator(s, a):
        """manda os pontos do ator para o OpenGL (reaproveita os pacotes)"""
        for tipo, V, F, fm in (("boneco", a.V, a.F, (("pos", "3f"), ("nor", "3f"), ("cor", "4f"), ("ext", "2f"))), ("tinta", a.H, a.FH, (("pos", "3f"), ("ext", "1f")))):
            k = (a.nome, tipo); q = s.buf.get(k)
            if not len(V):
                s.buf[k] = None; continue
            if q is None or q[3] != (F, a.fechadas):
                if q:
                    [x.release() for x in q[:3]]
                I, n1, n2 = indices(F, a.fechadas if tipo == "boneco" else None) if tipo == "boneco" else (indices(F), 0, 0); vb, ib = s.ctx.buffer(V.tobytes(), dynamic=True), s.ctx.buffer(I.tobytes()); p = s.p[tipo]
                va = s.ctx.vertex_array(p, [(vb, "3f 3f 4f 2f", "pos", "nor", "cor", "ext")], ib) if tipo == "boneco" else s.ctx.vertex_array(p, [(vb, "3f 12x" if False else "3f 1f", "pos", "ext")], ib); s.buf[k] = [vb, ib, va, (F, a.fechadas), n1, n2]
            else:
                q[0].write(V.tobytes())

    def _passe(s, VP, olho, atores, Q, corte=None, vira=False, reflexo=False, soltas=None, sombras=(), figuras=(), camera=True):
        c = s.ctx; c.enable_only(moderngl.DEPTH_TEST); c.depth_func = "<"; c.front_face = "cw" if vira else "ccw"; c.enable_direct(0x3000) if corte is not None else c.disable_direct(0x3000); I = np.eye(4, dtype="f4").tobytes(); vp = VP.T.astype("f4").tobytes(); alvo = s.ms if camera else s.rms; inf = Q["info"]; nv = s.nevoa
        for p in s.p.values():
            p["VP"].write(vp); p["M"].write(I)
            for k, v in (("corte0", corte if corte is not None else (0, 0, 0, 1)), ("olho", tuple(map(float, olho))), ("nevoa", tuple(nv[0]) if nv else (0, 0, 0, 0)), ("nevoa2", tuple(nv[1]) if nv else (0, 1, 0, 0))):
                if k in p:
                    p[k].value = v
        pb, pt = s.p["boneco"], s.p["tinta"]; pb["fantasma"].value = pt["fantasma"].value = False; fan = []

        def boneco(a, modo=0):
            q, h = s.buf.get((a.nome, "boneco")), s.buf.get((a.nome, "tinta"))
            if q:
                pb["L"].value, pb["brilho"].value = tuple(map(float, a.L)), tuple(map(float, a.luz))
                if s.poupa and q[4]:
                    c.enable(moderngl.CULL_FACE); c.cull_face = "back"; q[2].render(vertices=q[4]); c.disable(moderngl.CULL_FACE)
                    if q[5]:
                        q[2].render(vertices=q[5], first=q[4])
                else:
                    q[2].render()
            if h:
                c.enable(moderngl.CULL_FACE); c.cull_face = "front"; h[2].render(); c.disable(moderngl.CULL_FACE)
        for a in atores:
            if not camera and not a.reflete:
                continue
            (fan.append(a) if a.fan else boneco(a))
        for nome, M in (soltas or {}).items():                   # peças soltas do cenário
            v = Q["soltas"][nome]; p = s.p["simples"]; p["L"].value, p["brilho"].value = tuple(map(float, uni(A(*inf.get("sol", (-0.5, -0.55, 0.67)))))), tuple(map(float, s.luz_soltas)); p["M"].write(np.asarray(M, "f4").T.tobytes()); v["vao"].render()
        L = s.p["luz"]; L["luz"].value, L["reflexo"].value, L["tem"].value = 0, 1, bool(reflexo); L["forca"].value = tuple(map(float, s.forca)); Q["tex"].use(0); s.tref.use(1)
        if reflexo:
            L["cera"].value = tuple(inf["cera"]); L["sala0"].value, L["sala1"].value = tuple(inf["sala"][0]), tuple(inf["sala"][1])
        bc = Q["bc"]; q = np.stack([bc[:, [i, j, k], [0, 1, 2]] for i in (0, 1) for j in (0, 1) for k in (0, 1)], 1); h = np.concatenate([q, np.ones((*q.shape[:2], 1))], 2); w = h @ VP.T; fora = np.zeros(len(q), bool)
        for i in range(3):
            fora |= (w[..., i] < -w[..., 3]).all(1) | (w[..., i] > w[..., 3]).all(1)
        if corte is not None:
            fora |= (h @ np.asarray(corte) < 0).all(1)
        ve = np.flatnonzero(~fora); d = np.linalg.norm(np.clip(olho, bc[ve, 0], bc[ve, 1]) - olho, axis=1)
        cu = Q["cu"][ve] & s.poupa; ordem = np.argsort(d)            # de perto para longe: o que fica escondido custa menos
        for fechado in (True, False):                            # peça fechada: o avesso nem é desenhado
            if fechado:
                c.enable(moderngl.CULL_FACE); c.cull_face = "back"
            for i in ordem[cu[ordem] == fechado]:
                a, n = Q["bl"][ve[i]]; Q["vao"].render(first=int(a), vertices=int(n))
            c.disable(moderngl.CULL_FACE)
        c.disable_direct(0x3000); c.depth_func = "<="; p = s.pceu; p["inv"].write(np.linalg.inv(VP).T.astype("f4").tobytes()); ce = s.ceu
        for k, v in zip(("alto", "baixo", "chao"), ce[:3]):
            p[k].value = tuple(map(float, v))
        p["curva"].value = float(ce[3]); s.vceu.render(moderngl.TRIANGLES, vertices=3)
        s.depois_do_ceu(VP, olho, camera)
        if corte is not None:
            c.enable_direct(0x3000)
        c.enable(moderngl.BLEND); c.blend_func = moderngl.SRC_ALPHA, moderngl.ONE_MINUS_SRC_ALPHA; alvo.depth_mask = False
        if camera and sombras:
            V = np.concatenate(sombras).astype(np.float32); b = s.ctx.buffer(V.tobytes()); v = s.ctx.vertex_array(s.p["sombra"], [(b, "3f 4f", "pos", "cor")]); v.render(moderngl.TRIANGLES); v.release(); b.release()
        for f in figuras:                                        # (imagem, matriz, tom, soma, modo)
            if not camera and f.get("so_camera", True):
                continue
            p = s.p["figura"]; p["M"].write(np.asarray(f["M"], "f4").T.tobytes()); p["tom"].value, p["soma"].value = tuple(map(float, f["tom"])), tuple(map(float, f.get("soma", (0, 0, 0)))); s.imgs[f["img"]].use(2); p["img"].value = 2; c.blend_func = (moderngl.SRC_ALPHA, moderngl.ONE) if f.get("luz") else (moderngl.SRC_ALPHA, moderngl.ONE_MINUS_SRC_ALPHA); c.depth_func = "1" if f.get("por_cima") else "<="; s.vfig.render()
        c.depth_func = "<="; c.blend_func = moderngl.SRC_ALPHA, moderngl.ONE_MINUS_SRC_ALPHA
        for a in fan:                                            # transparente: primeiro só a profundidade, depois a cor uma vez só
            alvo.depth_mask = True; c.blend_func = moderngl.ZERO, moderngl.ONE; boneco(a); c.blend_func = moderngl.SRC_ALPHA, moderngl.ONE_MINUS_SRC_ALPHA; alvo.depth_mask = False; pb["fantasma"].value = pt["fantasma"].value = True; boneco(a); pb["fantasma"].value = pt["fantasma"].value = False
        alvo.depth_mask = True; c.disable(moderngl.BLEND); c.disable_direct(0x3000)

    def depois_do_ceu(s, VP, olho, camera):
        """lugar para desenhar algo depois do cenário e do céu (o mar de blender/mar9.py); aqui não faz nada"""

    def quadro(s, nome, cam, atores=(), soltas=None, sombras=(), figuras=(), ceu=None, nevoa=None, forca=(1, 1, 1), luz_soltas=(1, 1, 1), reflexo=True):
        """cam = (posição, alvo, abertura em graus na horizontal, inclinação); devolve a imagem (altura, largura, 3) em RGB"""
        Q = s.cenario(nome); inf = Q["info"]; s.ceu = [lin(x) if isinstance(x, str) else x for x in (ceu or inf["ceu"])]; s.nevoa = nevoa if nevoa is not None else inf.get("nevoa"); s.forca, s.luz_soltas = forca, luz_soltas; p, alvo, abre, rol = cam; p, alvo = np.asarray(p, float), np.asarray(alvo, float); f = uni(alvo - p); d = uni(np.cross(f, (0, 0, 1))); u = np.cross(d, f); r = math.radians(rol); d, u = d * math.cos(r) + u * math.sin(r), u * math.cos(r) - d * math.sin(r); V = np.eye(4); V[0, :3], V[1, :3], V[2, :3] = d, u, -f; V[:3, 3] = -V[:3, :3] @ p
        n, z = inf.get("perto", 0.03), inf.get("longe", 120.0); a = 1 / math.tan(math.radians(abre) / 2); K = np.array([[a, 0, 0, 0], [0, a * s.W / s.H, 0, 0], [0, 0, -(z + n) / (z - n), -2 * z * n / (z - n)], [0, 0, -1, 0]]); VP = K @ V; [s._ator(x) for x in atores]; c = s.ctx; tem = reflexo and "cera" in inf
        soltas = {**{k: s.gira_solta(nome, k) for k in Q["soltas"]}, **(soltas or {})}
        if tem:
            R = np.diag([1.0, 1, -1, 1]); s.rms.use(); s.rms.clear(0, 0, 0, 1, depth=1.0); s._passe(VP @ R, p * A(1, 1, -1), atores, Q, (0, 0, 1, -0.0002), True, False, soltas, (), figuras, False); c.copy_framebuffer(s.fref, s.rms)
        s.ms.use(); s.ms.clear(0, 0, 0, 1, depth=1.0); s._passe(VP, p, atores, Q, None, False, tem, soltas, sombras, figuras, True)
        c.enable_only(moderngl.NOTHING); s.saida.use(); s.mc.use(0); s.grao.use(1); s.fim["img"].value, s.fim["grao"].value = 0, 1; s.vfim.render(moderngl.TRIANGLES, vertices=3); s.VP = VP
        return np.frombuffer(s.saida.read(components=3, alignment=1), np.uint8).reshape(s.H, s.W, 3)[::-1]


def sombra(c, rx, ry, forca=0.55, cor="#3A1B45", ang=0.0):
    """mancha macia no chão, já em triângulos (x, y, z, r, g, b, a)"""
    n, m = 8, 28; k = np.linspace(0, 1, n); t = np.linspace(0, 2 * np.pi, m, endpoint=False); a = math.radians(ang); X, Y = np.outer(k, np.cos(t)) * rx, np.outer(k, np.sin(t)) * ry; V = np.empty((n * m, 7), np.float32); V[:, 0], V[:, 1], V[:, 2] = (c[0] + X * math.cos(a) - Y * math.sin(a)).ravel(), (c[1] + X * math.sin(a) + Y * math.cos(a)).ravel(), c[2]; V[:, 3:6] = lin(cor); V[:, 6] = np.repeat(forca * (1 - passo(k, 0, 1)), m); return V[indices(((n, m),))]


def matriz(o=(0, 0, 0), giro_=np.eye(3), k=1.0):
    M = np.eye(4); M[:3, :3] = np.asarray(giro_) * np.asarray(k, float); M[:3, 3] = o; return M
