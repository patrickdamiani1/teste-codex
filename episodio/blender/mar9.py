"""Água do EP09, desenhada quadro a quadro: mar visto de cima (ondas, brilho do sol, espuma), superfície vista de baixo, luz que dança no fundo e a cor da água ao longe.

Herda o Palco do EP08 e só troca a conta da "cor ao longe"; com mar=None o desenho é igual ao do EP08.
Cada cenário tem a sua água em AGUA; um plano pode mudar qualquer valor com s.mar(chave=valor).
"""
import math, os
import moderngl
import numpy as np
import palco as PL
from boneco import A, lin, uni

COMUM = """
float faixa_(float v, float a, float b) { float t = clamp((v - a) / (b - a), 0., 1.); return t * t * (3. - 2. * t); }
"""
AGUA_GL = """uniform float mar, tm; uniform vec4 agua, agua2; uniform vec3 calto, cmeio, cbaixo, solm; uniform sampler2D caus;
vec3 turva(vec3 c) { vec3 d = P - olho; float l = length(d); d /= l; vec3 f = d.z > 0. ? mix(cmeio, calto, pow(d.z, agua.w)) : mix(cmeio, cbaixo, clamp(-d.z * 6., 0., 1.)); return mix(c, f, min(1. - exp(-pow(max(l - agua.x, 0.) * agua.y, 1.35)), .985)); }
vec3 danca(vec3 c, vec3 n) { if (agua.z <= 0.) return c; vec2 q = P.xy + solm.xy * (agua2.w - P.z); vec4 a = texture(caus, q * agua2.x + vec2(.031, .017) * tm), b = texture(caus, vec2(.8 * q.x - .6 * q.y, .6 * q.x + .8 * q.y) * agua2.x * .83 - vec2(.023, -.029) * tm); float k = max(min(a.r, b.r) * 1.15, faixa(a.a + b.a, .55, 1.25) * .80);
  return c * (1. + agua.z * faixa(n.z, -.25, .65) * (k - agua2.y) * exp(-distance(P, olho) * agua2.z)); }
"""
_velho = "vec3 longe(vec3 c) {"
CAB = PL.CAB.replace(_velho, AGUA_GL + _velho + " if (mar > .5) return turva(danca(c, normalize(N)));")
VS_MAR = PL.VER + """
in vec2 g; uniform mat4 VP; uniform float tm, nivel; uniform vec2 centro; uniform vec4 on[6]; out vec3 P;
void main() { vec2 q = centro + g; float f = 1. / (1. + dot(g, g) * .0012), z = 0.; for (int i = 0; i < 6; i++) z += on[i].z * sin(dot(on[i].xy, q) + on[i].w * tm + float(i) * 1.7); P = vec3(q, nivel + z * f); gl_Position = VP * vec4(P, 1); }"""
CAB_MAR = PL.VER + """
in vec3 P; out vec4 S; uniform vec3 olho, L; uniform float tm, nivel; uniform vec2 centro; uniform vec4 on[6]; uniform sampler2D caus; uniform vec3 raso, medio, fundo, ceu0, ceu1; uniform vec4 pulo;
float faixa(float v, float a, float b) { float t = clamp((v - a) / (b - a), 0., 1.); return t * t * (3. - 2. * t); }
vec2 onda() { vec2 g = vec2(0), q = P.xy - centro; float f = 1. / (1. + dot(q, q) * .0012); for (int i = 0; i < 6; i++) g += on[i].xy * on[i].z * cos(dot(on[i].xy, P.xy) + on[i].w * tm + float(i) * 1.7); return g * f; }
vec4 tx(vec2 q, float e, vec2 v) { return texture(caus, q * e + v * tm); }
vec2 gira(vec2 q) { return vec2(.8 * q.x - .6 * q.y, .6 * q.x + .8 * q.y); }
"""
FS_CIMA = CAB_MAR + """uniform vec4 nevoa, nevoa2;
float margem(float x) { return 7. + .9 * sin(x * .23) + .5 * sin(x * .61 + 1.); }
void main() { vec3 v = olho - P; float d = length(v); v /= d; vec2 g = onda(), q = P.xy; float perto = exp(-d * .040);
  vec4 a = tx(q, .110, vec2(.016, .011)), b = tx(gira(q), .172, vec2(-.013, .017)); vec2 m = (a.gb - .5) + (b.gb - .5); vec3 n = normalize(vec3(-(g * 1.5 + m * .55 * (.25 + .75 * perto)), 1.));
  float y = P.y - margem(P.x), fim = faixa(abs(P.x), 25., 38.), prof = max(max(0., -y * .16), fim * 4. * faixa(P.y, -8., 4.)); vec3 c = mix(raso, medio, 1. - exp(-prof * 1.6)); c = mix(c, fundo, 1. - exp(-max(prof - .9, 0.) * .75));
  float al = (P.z - nivel) / .10; c *= 1. + .10 * clamp(al, -1.4, 1.6); c *= mix(1., .80 + .40 * faixa(dot(n, L), .35, .95), .8);
  float r1 = tx(q + g * 1.2, .150, vec2(.018, .010)).a, r2 = tx(gira(q) + g * 1.2, .125, vec2(-.012, .016)).a; float rede = faixa(r1 * r2, .10, .55); c = mix(c, vec3(.80, 1., 1.), rede * .62 * exp(-d * .050));
  float co = max(dot(n, v), 0.), fr = .02 + .98 * pow(1. - co, 5.); vec3 rr = reflect(-v, n); c = mix(c, mix(ceu0, ceu1, pow(clamp(rr.z, 0., 1.), .55)), clamp(fr * .80, 0., .62));
  float s = pow(max(dot(n, normalize(L + v)), 0.), 260.); c += vec3(1., .96, .82) * faixa(s, .30, .62) * .95; float f2 = tx(q, .9, vec2(.05, .03)).r; c += vec3(1.) * faixa(f2, .80, .98) * pow(max(dot(n, normalize(L + v)), 0.), 24.) * .8;
  float va = .40 * sin(tm * .75 + P.x * .33) + .18 * sin(tm * .52 - P.x * .71); float be = y + .75 + va + .35 * (r1 - .5); float es = faixa(be, -.10, .12) + .85 * faixa(.16 - abs(be + .95 + .25 * sin(P.x * .9 + tm * .4)), 0., .10) * faixa(r2, .05, .5); es *= 1. - fim;
  float py = mod(P.y + 5. - .25 + 1.175, 2.35) - 1.175; vec2 e = vec2(abs(P.x) - 1.33, py); float de = length(e), an = atan(e.y, e.x); if (P.y > -6. && P.y < 11.) es += faixa(.045 - abs(de - .235 - .035 * sin(an * 5. + tm * 1.6) - .03 * sin(tm * 1.3 + P.y)), 0., .035) + .7 * faixa(.03 - abs(de - .40 - .04 * sin(an * 4. - tm) - .04 * sin(tm * .9 + P.y * 2.)), 0., .03);
  if (pulo.w > 0.) { float dp = distance(P.xy, pulo.xy), rr2 = 2.6 * pulo.z; es += pulo.w * (faixa(.20 - abs(dp - rr2 - .10 * sin(atan(P.y - pulo.y, P.x - pulo.x) * 7.)), 0., .14) * exp(-pulo.z * 1.2) + faixa(.10 - abs(dp - rr2 * .60), 0., .08) * exp(-pulo.z * 1.4) + (1. - faixa(dp, .35 + .5 * pulo.z, .85 + .9 * pulo.z)) * exp(-pulo.z * .9)); }
  c = mix(c, vec3(.97, 1., 1.), clamp(es, 0., 1.) * .93); if (nevoa.a > 0.) c = mix(c, nevoa.rgb, nevoa.a * faixa(d, nevoa2.x, nevoa2.y)); S = vec4(c, clamp(.34 + prof * 3.2 + es + fr, 0., 1.)); }"""
FS_BAIXO = CAB_MAR + """uniform vec4 agua; uniform vec3 calto, cmeio, cbaixo; uniform float claro;
void main() { vec3 d = P - olho; float l = length(d); d /= l; vec2 g = onda(), q = P.xy; vec4 a = tx(q, .10, vec2(.020, .013)), b = tx(gira(q), .16, vec2(-.016, .021)); vec2 m = (a.gb - .5) + (b.gb - .5); vec3 n = normalize(vec3(-(g * 2.0 + m * .95), 1.));
  float c = abs(dot(d, n)), jan = faixa(c, .50, .78); float rede = max(min(a.r, b.r) * 1.5, faixa(a.a * b.a, .12, .5) * .75); vec3 col = mix(medio, ceu1, jan) + vec3(.62, .95, .92) * rede * (.30 + .55 * jan) * claro;
  vec3 s = normalize(L + vec3(m * .5 + g, 0)); float p = max(dot(d, s), 0.); col += vec3(1., 1., .90) * (pow(p, 90.) * 1.3 + pow(p, 14.) * .30) * claro; vec3 f = d.z > 0. ? mix(cmeio, calto, pow(d.z, agua.w)) : cmeio; S = vec4(mix(col, f, min(1. - exp(-pow(max(l - agua.x, 0.) * agua.y * .85, 1.35)), .985)), 1.); }"""

# (rumo em graus, tamanho da onda em metros, altura, velocidade)
def ondas(*q):
    r = [(2 * math.pi / L * math.cos(math.radians(a)), 2 * math.pi / L * math.sin(math.radians(a)), h, w) for a, L, h, w in q]; return (r + [(0, 0, 0, 0)] * 6)[:6]


ONDAS = dict(mar_pier=ondas((78, 6.4, 0.050, 1.25), (110, 3.9, 0.034, 1.7), (40, 2.7, 0.022, 2.1), (150, 1.8, 0.013, 2.6), (20, 1.15, 0.008, 3.3), (95, 13.0, 0.050, 0.8)),
             mar_recife=ondas((70, 5.0, 0.085, 1.1), (120, 3.1, 0.055, 1.5), (30, 2.1, 0.034, 2.0), (160, 1.4, 0.018, 2.6), (95, 9.0, 0.08, 0.7)))
# agua = (onde começa a turvar, quanto turva, força da luz que dança, curva do céu); agua2 = (tamanho do desenho da luz, meio, some com a distância, altura da superfície)
AGUA = dict(mar_pier=dict(tipo="cima", nivel=0.0, centro=(0, -4), raso="#8FF2E2", medio="#1FC3D6", fundo="#1488D0", ceu0="#E4F8FF", ceu1="#5BB9F5"),
            mar_recife=dict(tipo="baixo", nivel=7.2, centro=(0, 0), agua=(6.0, 0.030, 1.35, 0.80), agua2=(0.175, 0.24, 0.022, 7.2), medio="#39C4E6", fundo="#2AA9D6", raso="#FFFFFF", ceu0="#FFFFFF", ceu1="#D8FFFF", claro=1.0),
            mar_fundo=dict(tipo=None, agua=(6.0, 0.027, 0.50, 0.75), agua2=(0.12, 0.22, 0.05, 16.0)))
AGUA.update(mar_pier_festa=dict(AGUA["mar_pier"]), mar_cidade=dict(AGUA["mar_recife"], agua=(8.0, 0.028, 1.15, 0.80)), mar_azul=dict(AGUA["mar_recife"], agua=(9.0, 0.030, 0.0, 0.80)), escritorio=dict(tipo=None, agua=(9.0, 0.016, 0.0, 0.75), agua2=(0.12, 0.22, 0.05, 16.0)),
            mar_pier_tarde=dict(tipo="cima", nivel=0.0, centro=(0, -4), raso="#FFD2A0", medio="#D07AA6", fundo="#6D5FC0", ceu0="#FFE2B0", ceu1="#8E84EA"))
ONDAS.update(mar_pier_festa=ONDAS["mar_pier"], mar_pier_tarde=ONDAS["mar_pier"], mar_cidade=ONDAS["mar_recife"], mar_azul=ONDAS["mar_recife"])


def textura(n=512):
    """quatro desenhos que se repetem sem emenda: luz no fundo (R), ondinhas (G, B) e rede de luz de desenho animado (A)"""
    arq = os.path.join(PL.RAIZ, "build", "ep9", "agua.npy")
    if os.path.exists(arq):
        return np.load(arq)
    v, u = np.mgrid[0:n, 0:n].astype(np.float64) / n; px, py = u * 2 * np.pi - 251.3274, v * 2 * np.pi - 251.3274; ix, iy = px.copy(), py.copy(); c = np.ones_like(u); T = 23.0
    for k in range(5):
        t = T * (1 - 3.5 / (k + 1)); ix, iy = px + np.cos(t - ix) + np.sin(t + iy), py + np.sin(t - iy) + np.cos(t + ix); c += 1 / np.hypot(px / (np.sin(ix + t) / 0.005), py / (np.cos(iy + t) / 0.005))
    R = np.abs(1.17 - (c / 5) ** 1.4) ** 8; R = np.clip(R / np.percentile(R, 99.3), 0, 1)
    g = np.random.default_rng(4); gx, gy = np.zeros_like(u), np.zeros_like(u)
    for _ in range(46):
        a, b = g.integers(-9, 10, 2); r = math.hypot(a, b)
        if r < 1.5:
            continue
        w = r ** -1.15; f = g.uniform(0, 6.28); q = np.cos(2 * np.pi * (a * u + b * v) + f) * w; gx += a * q; gy += b * q
    s = 3.2 * max(gx.std(), gy.std()); W = [np.clip(x / s * 0.5 + 0.5, 0, 1) for x in (gx, gy)]
    pts = np.array([((i + g.uniform(0.12, 0.88)) / 7, (j + g.uniform(0.12, 0.88)) / 7) for i in range(7) for j in range(7)]); uu, vv = u + 0.016 * np.sin(2 * np.pi * (3 * v + 0.2)) + 0.010 * np.sin(2 * np.pi * (5 * u + 2 * v)), v + 0.016 * np.sin(2 * np.pi * (3 * u)) + 0.010 * np.cos(2 * np.pi * (4 * u - 3 * v)); f1 = np.full_like(u, 9.0); f2 = f1.copy()
    for x, y in pts:
        dx, dy = np.abs(uu - x) % 1.0, np.abs(vv - y) % 1.0; d = np.hypot(np.minimum(dx, 1 - dx), np.minimum(dy, 1 - dy)); f2 = np.where(d < f1, f1, np.minimum(f2, d)); f1 = np.minimum(f1, d)
    e = np.clip((f2 - f1) / 0.042, 0, 1); Q = 1 - e * e * (3 - 2 * e); a = (np.dstack([R, *W, Q]) * 255 + 0.5).astype(np.uint8); os.makedirs(os.path.dirname(arq), exist_ok=True); np.save(arq, a); return a


def alto(cen, x, y, t):
    """altura da onda num ponto (para a boia e os respingos)"""
    m = AGUA[cen]; g = A(x - m["centro"][0], y - m["centro"][1]); return m["nivel"] + sum(h * math.sin(a * x + b * y + w * t + i * 1.7) for i, (a, b, h, w) in enumerate(ONDAS[cen])) / (1 + float(g @ g) * 0.0012)


class PalcoMar(PL.Palco):
    def __init__(s, res=1920, ss=2):
        super().__init__(res, ss); c = s.ctx; P = lambda fs: c.program(vertex_shader=PL.VS, fragment_shader=PL.pula(fs.replace(PL.CAB, CAB))); velhos = [s.p[k] for k in ("luz", "simples", "boneco", "tinta")]
        s.p.update(luz=P(PL.FS_LUZ), simples=P(PL.FS_SIMPLES), boneco=P(PL.FS_BONECO), tinta=P(PL.FS_TINTA.replace("vec4(tinta, 1)", "vec4(mar > .5 ? turva(tinta) : tinta, 1)"))); [p.release() for p in velhos]
        p = s.p["boneco"]; p["kE"].value, p["kM"].value, p["kA"].value = (tuple(map(float, lin(x))) for x in ("#B79BDC", "#D9C6F0", "#8F6FC4")); s.p["tinta"]["tinta"].value = tuple(map(float, lin(PL.TINTA)))
        a = textura(); s.caus = c.texture((a.shape[1], a.shape[0]), 4, a.tobytes()); s.caus.build_mipmaps(); s.caus.filter = moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR; s.caus.repeat_x = s.caus.repeat_y = True; s.m = None
        s.pm = dict(cima=c.program(vertex_shader=VS_MAR, fragment_shader=PL.pula(FS_CIMA)), baixo=c.program(vertex_shader=VS_MAR, fragment_shader=PL.pula(FS_BAIXO))); n, m = 168, 260; r = 0.22 * 1.0445 ** np.arange(n); th = np.arange(m) * 2 * np.pi / m; r[0] = 0
        G_ = np.stack([np.outer(r, np.cos(th)), np.outer(r, np.sin(th))], -1).astype(np.float32); i, j = np.mgrid[0:n - 1, 0:m]; k = (j + 1) % m; q = lambda a, b: (a * m + b).ravel(); I = np.stack([q(i, j), q(i + 1, j), q(i + 1, k), q(i, j), q(i + 1, k), q(i, k)], 1).astype(np.int32); s.gm = c.buffer(G_.tobytes()); s.im = c.buffer(I.tobytes()); s.vm = {k_: c.vertex_array(p_, [(s.gm, "2f", "g")], s.im) for k_, p_ in s.pm.items()}

    def quadro(s, nome, cam, *a, mar=None, **k):
        """mar = dict(t=hora, ...) muda qualquer valor de AGUA; luz = quanto a água está clara (1 = normal)"""
        s.m = m = dict(AGUA.get(nome, {}), **(mar or {})) if nome in AGUA else None; cor = lambda x: lin(x) if isinstance(x, str) else np.asarray(x, float)
        for p in (s.p[q] for q in ("luz", "simples", "boneco", "tinta")):
            sub = bool(m and "agua" in m); p["mar"].value = 1.0 if sub else 0.0
            if not sub:
                continue
            ce = [cor(x) * m.get("luz", 1.0) for x in (k.get("ceu") or s.cenario(nome)["info"]["ceu"])[:3]]; s.m["ceu"] = ce
            for q, v in (("agua", m["agua"]), ("agua2", m["agua2"]), ("calto", ce[0]), ("cmeio", ce[1]), ("cbaixo", ce[2]), ("tm", m.get("t", 0.0)), ("solm", m.get("solm", (0.13, 0.36, 0))), ("caus", 3)):
                if q in p:
                    p[q].value = tuple(map(float, v)) if np.ndim(v) else v if q == "caus" else float(v)
        if s.m and "ceu" in s.m:
            k = dict(k, ceu=(*s.m["ceu"], s.m["agua"][3])); s.caus.use(3)
        return super().quadro(nome, cam, *a, **k)

    def depois_do_ceu(s, VP, olho, camera):
        m = s.m
        if not m or not camera or not m.get("tipo"):
            return
        c, p = s.ctx, s.pm[m["tipo"]]; s.caus.use(3); inf = s.cenario(next(iter(s.cen)))["info"]; cor = lambda x: tuple(map(float, lin(x) if isinstance(x, str) else x)); lz = m.get("luz", 1.0); nv = s.nevoa or ((0, 0, 0, 0), (0, 1, 0, 0)); V = dict(olho=tuple(map(float, olho)), L=tuple(map(float, uni(A(*m.get("sol", inf["sol"]))))), tm=float(m.get("t", 0)), nivel=float(m["nivel"]), centro=tuple(map(float, m["centro"])), on=[tuple(map(float, x)) for x in ONDAS[next(iter(s.cen))]], caus=3, pulo=tuple(map(float, m.get("pulo", (0, 0, 0, 0)))), nevoa=tuple(nv[0]), nevoa2=tuple(nv[1]), claro=float(m.get("claro", 1.0) * lz)); V.update({k: tuple(x * lz for x in cor(m[k])) for k in ("raso", "medio", "fundo", "ceu0", "ceu1")})
        if "ceu" in m:
            V.update(calto=cor(m["ceu"][0]), cmeio=cor(m["ceu"][1]), cbaixo=cor(m["ceu"][2]), agua=tuple(map(float, m["agua"])))
        p["VP"].write(VP.T.astype("f4").tobytes())
        for k, v in V.items():
            if k in p:
                p[k].value = v
        c.depth_func = "<"; c.enable(moderngl.BLEND); c.blend_func = moderngl.SRC_ALPHA, moderngl.ONE_MINUS_SRC_ALPHA; s.vm[m["tipo"]].render(); c.disable(moderngl.BLEND); c.depth_func = "<="
