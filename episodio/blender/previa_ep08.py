"""Prévia do novo estilo, toda em 3D: o personagem sem nome visto de fora, com a câmera sempre andando.

Uso (ambiente bpy):
  python blender/previa_ep08.py -- --cena retrato                      -> as duas fotos do porta-retrato
  python blender/previa_ep08.py -- --cena entra [--de 0 --ate 90] [--passo 1] [--res 1920] [--samples 10] [--quarto quarto] [--pasta f]
Os quadros saem em build/pov/<pasta>/<cena>/NNNN.png. As bocas seguem build/pov/bocas.json (feito por tools/previa_ep08.py).
POV_DIR=outra pasta no lugar de build/pov (a versão em outra língua tem as bocas dela).
"""
import sys, os, math, json, time
import bpy
import numpy as np
from mathutils import Euler, Matrix
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI, os.path.join(AQUI, "..", "src")]
import quarto_dele as P
import boneco as G
from quarto_dele import arg
from boneco import A, lin, passo, giro, uni
from ep8_tempos import FPS, DUR
from blender_util import vai, vem, quique, pisca, entre

POV = os.environ.get("POV_DIR") or os.path.join(P.RAIZ, "build", "pov"); KV, KM = 0.28, 0.262            # metros por raio de cabeça: você e a mãe
VIDRO = P.ESP["x"]


# ---------------------------------------------------------------- preparo
def motor(res, spp):
    sc = bpy.context.scene; r = sc.render; r.engine = "CYCLES"; c = sc.cycles; c.samples = spp; c.use_denoising = False; c.use_adaptive_sampling = True; c.adaptive_min_samples = min(4, spp); c.adaptive_threshold = 0.04; c.max_bounces = 4; c.glossy_bounces = 3; c.transparent_max_bounces = 24
    r.use_persistent_data = True; r.resolution_x, r.resolution_y = res, res * 9 // 16; r.resolution_percentage = 100; r.image_settings.file_format = "PNG"; r.image_settings.color_mode = "RGB"; r.image_settings.compression = 10; sc.view_settings.view_transform = "Standard"; sc.view_settings.look = "None"; sc.view_settings.exposure = 0.0
    d = bpy.data.cameras.new("olho"); d.sensor_width = 36; d.clip_start = 0.02; o = bpy.data.objects.new("olho", d); sc.collection.objects.link(o); sc.camera = o; return sc, o


def olha(cam, pos, inc, gira=0.0, rol=0.0, abre=72.0):
    """inc = para cima (graus), gira = para a esquerda, rol = tomba, abre = quantos graus cabem na largura"""
    R = Euler((0, 0, math.radians(gira))).to_matrix() @ Euler((math.radians(90 + inc), 0, 0)).to_matrix() @ Euler((0, 0, math.radians(rol))).to_matrix()
    cam.location = tuple(pos); cam.rotation_euler = R.to_euler(); cam.data.lens = 18 / math.tan(math.radians(abre) / 2); return np.array(R)


def respira(t, k=1.0):
    """a câmera nunca para: respiração e balanço de quem está em pé"""
    s = math.sin; return k * A(0.006 * s(1.9 * t) + 0.003 * s(4.1 * t + 1), 0.003 * s(1.3 * t + 2), 0.007 * s(2.3 * t + 0.5)), k * 0.45 * s(1.7 * t + 0.3), k * 0.55 * s(1.1 * t + 1.2), k * 0.5 * s(0.9 * t)


def simples(cor, claro=1.0, escuro=0.62, L=(-0.5, -0.55, 0.67)):
    """tinta com luz pintada para a porta (o resto do quarto já tem a luz gravada)"""
    k = "simples" + str(cor); m = bpy.data.materials.get(k)
    if not m:
        m = bpy.data.materials.new(k); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, C = nt.nodes.new, nt.links.new; g = N("ShaderNodeNewGeometry"); d = N("ShaderNodeVectorMath"); d.operation = "DOT_PRODUCT"; C(g.outputs["Normal"], d.inputs[0]); d.inputs[1].default_value = tuple(uni(A(*L))); r = N("ShaderNodeMapRange"); r.interpolation_type = "SMOOTHSTEP"; C(d.outputs["Value"], r.inputs[0]); r.inputs[1].default_value, r.inputs[2].default_value, r.inputs[3].default_value, r.inputs[4].default_value = -0.6, 0.8, escuro, claro
        e = N("ShaderNodeEmission"); e.inputs[0].default_value = tuple(cor)[:3] + (1,); C(r.outputs[0], e.inputs[1]); o = N("ShaderNodeOutputMaterial"); C(e.outputs[0], o.inputs[0]); m.cycles.emission_sampling = "NONE"
    return m


def quarto(nome):
    """abre o quarto com a luz gravada, tira as lâmpadas (não precisa mais), encera o chão e põe a porta"""
    bpy.ops.wm.open_mainfile(filepath=os.path.join(POV, nome + ".blend")); sc = bpy.context.scene
    for o in list(sc.objects):
        if o.type in ("LIGHT", "CAMERA"):
            bpy.data.objects.remove(o)
    if sc.world and sc.world.node_tree:
        b = sc.world.node_tree.nodes["Background"]; b.inputs[0].default_value = (*lin("#BFEBFF"), 1); b.inputs[1].default_value = 1.0
    encera(bpy.data.objects["quarto"]); antes = set(sc.objects); eixo = P.porta(0); P.remates()
    for o in set(sc.objects) - antes:
        if o.type == "MESH":
            for s in o.material_slots:
                b = s.material.node_tree.nodes.get("Principled BSDF"); s.material = simples(tuple(b.inputs["Base Color"].default_value)) if b else s.material
    return eixo


def encera(q, forca=0.16):
    """tábuas com um brilho leve de cera: refletem o quarto e os pés"""
    me = q.data; n = len(me.polygons); c = np.empty(n * 3, np.float32); me.polygons.foreach_get("center", c); c = c.reshape(-1, 3); nn = np.empty(n * 3, np.float32); me.polygons.foreach_get("normal", nn); nn = nn.reshape(-1, 3); mi = np.empty(n, np.int32); me.polygons.foreach_get("material_index", mi)
    chao = (nn[:, 2] > 0.95) & (np.abs(c[:, 2]) < 0.003); novo = {}
    for i in np.unique(mi[chao]):
        m = me.materials[int(i)].copy(); m.name = "cera_" + m.name; nt = m.node_tree; N, L = nt.nodes.new, nt.links.new; out = next(x for x in nt.nodes if x.type == "OUTPUT_MATERIAL"); em = next(x for x in nt.nodes if x.type == "EMISSION"); f = N("ShaderNodeFresnel"); f.inputs[0].default_value = 1.35; k = N("ShaderNodeMath"); k.operation = "MULTIPLY_ADD"; L(f.outputs[0], k.inputs[0]); k.inputs[1].default_value = forca * 4; k.inputs[2].default_value = 0.02; k.use_clamp = True
        g = N("ShaderNodeBsdfGlossy"); g.inputs["Roughness"].default_value = 0.0; x = N("ShaderNodeMixShader"); L(k.outputs[0], x.inputs[0]); L(em.outputs[0], x.inputs[1]); L(g.outputs[0], x.inputs[2]); L(x.outputs[0], out.inputs[0]); me.materials.append(m); novo[int(i)] = len(me.materials) - 1
    for a, b in novo.items():
        mi[chao & (mi == a)] = b
    me.polygons.foreach_set("material_index", mi); me.update()


# ---------------------------------------------------------------- bocas
_B = {}


def boca(cena, t):
    """abertura (0 a 1) e largura da boca na hora t da cena"""
    if not _B:
        f = os.path.join(POV, "bocas.json"); _B.update(json.load(open(f)) if os.path.exists(f) else {"_": 1})
    v = _B.get(cena)
    if not v:
        return 0.0, 0.5
    i = min(len(v) - 1, max(0, int(t * 100))); return v[i][0], v[i][1]


def fala(e, cena, t, w=0.17, k=0.20):
    """põe a fala na expressão: abre, arredonda no "o/u" e alarga no "e/i" """
    ab, vo = boca(cena, t); e = dict(e)
    if ab > 0.06:
        e["abre"] = 0.03 + k * ab; e["redonda"] = max(0.0, 1 - vo * 2) if vo < 0.5 else 0.0; e["boca_w"] = w * (1.0 + 0.12 * (vo - 0.5))
    return e


# ---------------------------------------------------------------- cenas
CAMA_DEITA, CAMA_SENTA = (0.0, -2.44, 0.264), (0.0, -2.80, 0.214)            # onde fica a base do corpo dele na cama
MAE = (0.30, 0.42)


class Cenas:
    """a câmera fica sempre do lado de fora, mostrando o personagem; ela nunca para"""
    def __init__(s, cam, eixo):
        s.cam, s.eixo = cam, eixo; s.b = {}; s.img = None

    def quadro(s, nome, t):
        """arruma a cena nome na hora t e mostra só quem está nela"""
        s.usa = set(); s.coberta(True); [setattr(o, "hide_render", True) for o in bpy.data.objects if o.name.startswith("sombra_") or o.name == "foto"]; getattr(s, nome)(t); [b.some(n not in s.usa) for n, b in s.b.items() if b.o]

    def coberta(s, dentro):
        bpy.data.objects["colcha1"].hide_render = not dentro; bpy.data.objects["colcha0"].hide_render = dentro

    def bon(s, nome, **kw):
        s.usa.add(nome)
        if nome not in s.b:
            s.b[nome] = G.Boneco(nome, G.material("mat_" + nome, **kw))
        return s.b[nome]

    def porta(s, ab):
        s.eixo.rotation_euler = (0, 0, math.radians(104 * ab))

    def mira(s, t, p, alvo, abre, rol=0.0, k=0.5):
        """câmera em p olhando para o alvo, com o balanço leve de quem filma na mão"""
        d, a, b, c = respira(t, k); p, alvo = A(*p) + d, A(*alvo); v = alvo - p; olha(s.cam, p, math.degrees(math.atan2(v[2], math.hypot(v[0], v[1]))) + a * 0.7, math.degrees(math.atan2(-v[0], v[1])) + b * 0.7, rol + c * 0.6, abre)

    def ele(s, o, gira, e, be=None, bd=None, me="solta", md="solta", pernas=((0, 0), (0, 0)), sem=(), sombra=0.6, L=(-0.62, -0.42, 0.66), so_no_espelho=False, **kw):
        """o personagem sem nome, de corpo inteiro, no lugar o e virado para gira (0 = olha para a cama, 180 = para a porta, 90 = para o espelho)"""
        B = s.bon("ele", L=L); B.lagrimas = s.bon("lagrimas", L=L) if so_no_espelho else None; m = B.mat.node_tree.nodes["LUZ"]; [setattr(m.inputs[i], "default_value", float(v)) for i, v in enumerate(uni(A(*L)))]; G.voce(B, e, be, bd, me, md, pernas, sem=sem, **kw); B.fecha(giro(gira), o, KV)
        if so_no_espelho:
            B.lagrimas.fecha(giro(gira), o, KV); B.lagrimas.ve(False, True)
        if pernas:
            G.sombra("sombra_ele", (o[0], o[1], o[2] + 0.004), 0.32, 0.28, sombra).hide_render = False

    def mae(s, e, o, yaw, t, be=None, mo="solta", f=None, bal=0.0, inclina=0.0, bd=None, palma=None, L=(-0.66, -0.40, 0.62)):
        B = s.bon("mae", L=L); G.mamae(B, e, be, bd, mo, "segura", True, f, t, bal, inclina, palma_e=palma); B.fecha(giro(yaw), o, KM); G.sombra("sombra_mae", (o[0] + 0.03, o[1] + 0.02, o[2] + 0.003), 0.36, 0.25, 0.62).hide_render = False

    # 1. dormindo: abre o olho
    def dorme(s, t):
        T = DUR["dorme"]; s.porta(0); ab = vai(t, 0.62, 0.80) * 0.45 + vai(t, 0.98, 1.12) * 0.55; r = 0.010 * math.sin(t * 2.6); i = -1.309 + r; o = A(*CAMA_DEITA); u = vai(t, 0, T, 1); H = o + A(0, 0, 0.406) + A(0, 0.921 * math.sin(i), 0.921 * math.cos(i))
        e = dict(pitch=66 - 4 * ab, yaw=-7 + 5 * ab, rol=5 - 3 * ab, palp=1.0 - 0.72 * ab if ab < 1 else 0.10, olho=1.0 * (1 if ab < 0.9 else pisca(t, (1.20,), 0.13)), sy_e=-0.2 + 0.7 * ab, sy_d=-0.2 + 0.7 * ab, boca_w=0.075, boca_c=0.0, abre=0.045 * (1 - ab), redonda=1.0); e["palp"] = 1.0 if ab < 0.04 else e["palp"]
        s.ele(o, 180, e, inclina=i, pernas=None, L=(0.85, 0.10, 0.52)); s.mira(t, H + A(0.30, 0.66, 0.92) * entre(1.06, 0.98, u), H + A(0.0, 0.02, -0.02), entre(50, 44, u), -6 + 3 * u, 0.4)

    def sentado(s, e, be=None, bd=None, inclina=0.0, sobe=0.0, L=(0.62, 0.42, 0.66), **kw):
        s.ele((CAMA_SENTA[0], CAMA_SENTA[1], CAMA_SENTA[2] + sobe), 180, e, be, bd, inclina=inclina, pernas=None, L=L, **kw)

    # 2. senta e se espreguiça
    def senta(s, t):
        T = DUR["senta"]; s.porta(0); u = quique(t, 0.0, 0.42, 0.12); br = vai(t, 0.15, 0.55) * (1 - vai(t, 0.92, 1.28)); fecha = vai(t, 0.18, 0.36) * (1 - vai(t, 0.86, 1.0)); z = vai(t, 1.0, T)
        e = dict(pitch=entre(46, 12 * br, u), yaw=-14 * z, rol=5 * math.sin(t * 3) * (1 - z), palp=0.18 * (1 - vai(t, 0.9, 1.1)), feliz=1.0 if fecha > 0.5 else 0.0, abre=0.17 * fecha, redonda=0.6, boca_w=0.14, boca_c=0.3, sy_e=0.7 * br, sy_d=0.7 * br, olho=pisca(t, (1.18,)))
        lado = lambda k: (tuple(entre(A(k * 1.05, 0.05, 2.42), A(k * 1.18, 0.10, 3.95), br)), tuple(entre(A(k * 1.00, -0.42, 1.98), A(k * 0.98, 0.02, 5.25), br)))
        s.sentado(e, lado(-1), lado(1), entre(-0.92, -0.10 * br, u), md="punho" if br > 0.4 else "solta", me="punho" if br > 0.4 else "solta"); q = vai(t, 0, T, 1); s.mira(t, entre(A(1.18, -0.55, 1.50), A(1.00, -0.78, 1.46), q), (-0.06, -2.80, entre(1.27, 1.20, q)), entre(58, 53, q), 0, 0.6)

    # 3. por cima do ombro: a foto nas mãos dele
    def foto(s, t):
        T = DUR["foto"]; s.porta(0); q = vai(t, 0, T, 1); e = dict(pitch=-24 - 3 * vai(t, 1.4, 2.0), yaw=-3, palp=0.2); s.sentado(e, inclina=0.10, sem=(-1, 1)); P_ = s.maos(t, vai(t, 1.35, 2.65), vem(t, 1.6, 2.7)); s.mira(t, entre(A(0.84, -2.95, 1.92), A(0.70, -2.87, 1.80), q), P_ + entre(A(-0.040, -0.040, 0.040), A(-0.035, -0.022, 0.022), q), entre(39, 35.5, q), 6 - 2 * q, 0.4)

    def maos(s, t, u, aperta=0.0, desce=0.0):
        """porta-retrato nas mãos dele; u = quanto ele já sumiu da foto"""
        P_ = A(0.0, -2.27, 1.075) + A(0, 0, 0.004 * math.sin(2 * t) - 0.16 * desce); n = uni(A(0.03 * math.sin(t), -0.72, 0.69)); up = uni(np.cross(n, A(1, 0.0, 0.035 + 0.02 * math.sin(0.9 * t)))); F = giro(27) @ np.stack([np.cross(up, n), up, n], 1); B = s.bon("maos", L=(0.45, -0.20, 0.86)); B.fino = 0.72
        om = lambda l: tuple(F.T @ (A(l * 0.165, CAMA_SENTA[1] + 0.05, CAMA_SENTA[2] + 3.10 * KV) - P_) / KV * A(l, 1, 1)); q = 0.5 + 0.5 * math.sin(t * 9); G.quadro(B); [G.segura_quadro(B, l, aperta=(q * aperta if l > 0 else 0), ombro=om(l), cotovelo=tuple(A(*om(l)) * A(0.5, 0.75, 0.75) + A(0.95, -0.55, -0.10))) for l in (1, -1)]; B.fecha(F, P_, KV); s.poe_foto(F, P_, u); return P_

    def poe_foto(s, F, o, u):
        """a foto dentro do quadro; u = 0 com você, 1 sem você. Some em pedacinhos de luz"""
        a, b = 0.485, 0.365
        if not s.img:
            me = bpy.data.meshes.new("foto"); me.from_pydata([(-a, -b, 0.052), (a, -b, 0.052), (a, b, 0.052), (-a, b, 0.052)], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new(name="uv"); [setattr(uv.data[i], "uv", c) for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]; ob = bpy.data.objects.new("foto", me); bpy.context.scene.collection.objects.link(ob)
            fs = [bpy.data.images.load(os.path.join(POV, f"foto_{n}.png")) for n in ("com", "sem")]; I = [np.array(f.pixels[:], np.float32).reshape(-1, 1200, 4) for f in fs]; h, w = I[0].shape[:2]; r = np.random.default_rng(3); ru = np.zeros((h, w), np.float32)
            for q, f in ((6, 0.5), (14, 0.3), (40, 0.2)):          # manchas grandes, médias e pequenas
                n = r.random((h // (1200 // q) + 3, q + 3)).astype(np.float32); y, x = np.mgrid[0:h, 0:w].astype(np.float32) * q / 1200; i, j = y.astype(int), x.astype(int); y, x = y - i, x - j; y, x = y * y * (3 - 2 * y), x * x * (3 - 2 * x); ru += f * (n[i, j] * (1 - y) * (1 - x) + n[i + 1, j] * y * (1 - x) + n[i, j + 1] * (1 - y) * x + n[i + 1, j + 1] * y * x)
            ru = (ru - ru.min()) / (ru.max() - ru.min()); ru = 0.62 * ru + 0.38 * (1 - np.linspace(0, 1, h, dtype=np.float32)[:, None]); dif = np.abs(I[0][..., :3] - I[1][..., :3]).max(-1) > 0.02; mapa = bpy.data.images.new("foto_mapa", w, h, float_buffer=True); mapa.colorspace_settings.name = "Non-Color"; mapa.pixels.foreach_set(np.stack([ru, dif, dif * 0, dif * 0 + 1], -1).astype(np.float32).ravel()); mapa.update()
            m = bpy.data.materials.new("foto"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); C = nt.links.new
            def no(tipo, op=None, a=(), **k):
                n = nt.nodes.new("ShaderNode" + tipo); [setattr(n, x, v) for x, v in dict(k, **({"operation": op} if op else {})).items()]
                for x, v in enumerate(a):
                    C(v, n.inputs[x]) if isinstance(v, bpy.types.NodeSocket) else v is None or setattr(n.inputs[x], "default_value", v)
                return n.outputs[0]
            com, sem, ma = (no("TexImage", image=x) for x in (*fs, mapa)); k = no("Value"); liga = no("Value"); sep = nt.nodes.new("ShaderNodeSeparateColor"); C(ma, sep.inputs[0]); d = no("Math", "SUBTRACT", (k, sep.outputs[0])); f = no("Math", "MULTIPLY_ADD", (d, 10.0, 0.5), use_clamp=True); g = no("Math", "MULTIPLY", (d, 18.0)); g = no("Math", "EXPONENT", (no("Math", "MULTIPLY", (no("Math", "MULTIPLY", (g, g)), -1.0)),)); g = no("Math", "MULTIPLY", (no("Math", "MULTIPLY", (g, sep.outputs[1])), liga))
            mx = nt.nodes.new("ShaderNodeMixRGB"); C(f, mx.inputs[0]); C(com, mx.inputs[1]); C(sem, mx.inputs[2]); br = nt.nodes.new("ShaderNodeVectorMath"); br.operation = "SCALE"; br.inputs[0].default_value = (1.0, 0.72, 0.18); C(g, br.inputs["Scale"]); x = no("VectorMath", "MINIMUM", (no("VectorMath", "ADD", (mx.outputs[0], br.outputs[0])), (1, 1, 1)))
            em = nt.nodes.new("ShaderNodeEmission"); C(x, em.inputs[0]); ou = nt.nodes.new("ShaderNodeOutputMaterial"); C(em.outputs[0], ou.inputs[0]); m.cycles.emission_sampling = "NONE"; me.materials.append(m); s.img = (ob, k, liga)
        ob, k, liga = s.img; k.default_value = u * 1.34 - 0.17; liga.default_value = float(0 < u < 1); M = np.eye(4); M[:3, :3] = F * KV; M[:3, 3] = o; ob.matrix_world = Matrix(M.tolist()); ob.hide_render = False

    # 4. o rosto dele olhando a foto; escuta a porta
    def reage(s, t):
        T = DUR["reage"]; s.porta(0); q = vai(t, 0, T, 1); o = vai(t, T - 0.42, T - 0.20); a = vai(t, 0.18, 0.42); e = dict(pitch=entre(-17, 3, o), yaw=entre(17, -9, o), rol=entre(-7, 2, o), palp=0.0, olho=(1.0 + 0.16 * a) * pisca(t, (0.10, T - 0.36)), gy=-0.75 * (1 - o), gx=-0.6 * o, sy_e=0.85 * a, sy_d=0.5 * a, sa_e=9 * a, sa_d=9 * a, boca_w=0.085, boca_c=-0.6, abre=0.055 * a, redonda=1.0)
        s.sentado(e, inclina=0.07, sem=(-1, 1)); s.maos(3 + t, 1.0, 0.0, 0.35 * o); s.mira(t, entre(A(-0.78, -1.02, 1.52), A(-0.62, -1.24, 1.52), q), (0.0, -2.72, entre(1.36, 1.43, q)), entre(55, 47, q), -2, 0.5)

    # 5. a mãe abre a porta e dá bom-dia (ele de costas, na cama)
    def entra(s, t):
        T = DUR["entra"]; q = vai(t, 0, T, 1); s.porta(0.02 + 0.98 * quique(t, 0.12, 0.72)); vira = vai(t, 0.05, 0.4); s.sentado(dict(yaw=entre(-6, -9, vira) + 2 * math.sin(t * 1.7), pitch=2 + 2 * math.sin(t * 2.3), rol=-3 * vai(t, 1.4, 1.9), palp=0.1), inclina=0.03 + 0.01 * math.sin(t * 2.2), L=(-0.66, -0.30, 0.69))
        u = vai(t, 0.18, 1.55, 1); y = entre(2.75, MAE[1], 1 - (1 - u) ** 1.5); x = entre(0.72, MAE[0], vai(t, 0.7, 1.5)); anda = 1 - vai(t, 1.25, 1.55); f = 7.6 * t; ac = vai(t, 0.85, 1.2) * (1 - vai(t, T - 0.45, T - 0.1)); on = math.sin(t * 11) * ac
        e = dict(yaw=entre(8, -3, vai(t, 0.7, 1.5)) + 1.6 * on, pitch=-1 + 2 * math.sin(t * 5) * anda, rol=5 * ac * math.sin(t * 5.5), sy_e=0.35, sy_d=0.35, boca_w=0.19, abre=0.13 * (1 - vai(t, 1.3, 1.5)), feliz=1.0 if 0.95 < t < 1.3 else 0.0); e = fala(e, "entra", t, 0.19, 0.22); e["olho"] = 1.04 * pisca(t, (T - 0.7,))
        be = tuple(tuple(entre(A(*p), A(*g), ac)) for p, g in zip(((-1.0, 0.25 * math.sin(f) * anda, 3.05), (-0.98, -0.22 + 0.45 * math.sin(f) * anda, 2.38)), ((-1.12, -0.10, 3.42), (-1.32 + 0.20 * on, -0.36, 4.28)))); s.mae(e, (x, y, 0.024 if y < 1.3 else 0.004), -5, t, be, "aberta" if ac > 0.5 else "solta", f if anda > 0.02 else None, 0.5 * math.sin(f) * anda + 0.3 * on, palma=(entre(1.0, 0.15, ac), entre(0.35, -1.0, ac), 0.0))
        s.mira(t, entre(A(-2.42, -3.42, 1.66), A(-2.16, -2.98, 1.58), q), entre(A(0.55, -1.15, 1.02), A(0.42, -0.95, 0.98), q), entre(64, 60, q), 0, 0.7)

    # 6. de perto: ela não conhece ele
    def quem(s, t):
        T = DUR["quem"]; s.porta(1); q_ = vai(t, 0, T, 1); cai = vai(t, 0.05, 0.40); q = vai(t, 0.32, 0.62); e = dict(yaw=entre(-3, 6, q), pitch=entre(0, 3, cai) - 3 * vai(t, 1.1, 1.5), rol=entre(0, -11, vai(t, 0.5, 1.05)), olho=entre(1.0, 1.12, q) * pisca(t, (0.10, 0.30, T - 0.50)), sy_e=entre(0.35, 0.15, cai) + 0.95 * q, sy_d=entre(0.35, -0.30, cai) - 0.2 * q, sa_e=entre(0, 7, q), sa_d=entre(0, -13, q), palp=0.04 * q, boca_w=entre(0.19, 0.10, cai), boca_c=entre(1.0, -0.35, cai), gx=0.25 * math.sin(t * 5) * (0.6 < t < 1.2))
        e = fala(e, "quem", t, 0.13, 0.20); s.mae(e, (MAE[0], MAE[1], 0.024), -5, t, None, "solta", None, 0.25 * math.sin(t * 1.7), 0.03 + 0.06 * vai(t, 0.5, 1.6)); s.mira(t, entre(A(-0.62, -1.10, 1.40), A(-0.50, -0.86, 1.42), q_), (MAE[0] - 0.02, MAE[1] - 0.05, entre(1.44, 1.40, q_)), entre(45, 37, q_), 1.5 - 3 * q_, 0.5)

    # 7. o susto dele
    def susto(s, t):
        T = DUR["susto"]; s.porta(1); q = 1 - (1 - vai(t, 0.0, 0.55, 1)) ** 2; a = quique(t, 0.05, 0.26, 0.2); sai = vai(t, T - 0.24, T + 0.10); e = dict(palp=0.0, olho=(1.0 + 0.22 * a) * pisca(t, (0.62,)), pitch=3 - 5 * a, yaw=entre(-7, -4, q) + 18 * sai, rol=3 * a, sy_e=1.1 * a, sy_d=1.1 * a, sa_e=7 * a, sa_d=7 * a, abre=0.15 * a, redonda=1.0, boca_w=0.115, boca_c=-0.35, gx=0.05 * math.sin(t * 31) * a)
        be = ((-1.12, -0.18, 2.55), (-0.90, -0.86, 2.55)); s.sentado(e, be, tuple((-x, y, z) for x, y, z in be), -0.10 * a + 0.26 * sai, 0.02 * a, me="aberta", md="aberta"); s.mira(t, entre(A(0.42, -1.10, 1.50), A(0.28, -1.52, 1.53), q), (0.0, -2.78, 1.46), entre(56, 47, q), 3 * q, 0.6)

    # 8. corre pelo quarto até o espelho
    def corre(s, t):
        T = DUR["corre"]; s.coberta(False); s.porta(1); u = t / T; x = entre(-1.62, 1.34, u); f = t * 14.2; c, d = math.cos(f), math.sin(f); y = entre(0.45, 0.0, u)
        perna = lambda g, h: (-0.92 * g, 0.62 * max(0.0, h)); br = lambda l, g: ((l * 1.00, 0.10 - 0.75 * g, 2.55 + 0.10 * abs(g)), (l * 0.82, -0.72 - 0.72 * g, 2.78 + 0.62 * g)); e = dict(palp=0.0, olho=1.10, sy_e=0.7, sy_d=0.7, sa_e=12, sa_d=12, abre=0.10, redonda=0.5, boca_w=0.13, boca_c=-0.5, pitch=4, yaw=-10, rol=3 * d)
        s.ele((x, y, 0.024 if abs(x - 0.2) < 1.0 else 0.004), 90, e, br(-1, -d), br(1, d), "punho", "punho", (perna(d, c), perna(-d, -c)), inclina=0.17, sobe=0.16 * abs(c), sombra=0.5)
        s.mae(dict(yaw=entre(-30, 34, u), sy_e=0.8, sy_d=0.8, boca_w=0.09, abre=0.09, redonda=1.0, olho=1.08, gx=entre(-0.7, 0.7, u)), (0.70, 1.50, 0.004), -2, t, ((-0.94, -0.45, 3.02), (-0.36, -0.80, 3.62)), "aberta", None, 0.0, 0.03, palma=(0.5, 0.6, 0.3)); s.mira(t, (entre(-0.95, 0.86, vai(t, 0, T, 1)), -2.18, 1.06), (entre(-1.30, 1.10, u), 0.25, 0.86), 73, -2.0 + 0.8 * d, 1.0)

    # 9. corpo inteiro na frente do espelho, com o reflexo
    def espelho(s, t):
        T = DUR["espelho"]; s.coberta(False); s.porta(1); u = vai(t, 0, T, 1); ch = vai(t, 0.0, 0.34); q = vai(t, 0.48, 0.85); m = vai(t, 0.95, 1.35); o = (entre(1.16, 1.45, 1 - (1 - ch) ** 2), P.ESP["y"] - 0.17, 0.004); k = 1 - ch; f = 0.6 + t * 13
        be = tuple(tuple(entre(entre(A(*x), A(*y), q), A(*z), m)) for x, y, z in zip(((-1.02, 0.02, 2.40), (-1.02, -0.18, 1.78)), ((-1.04, -0.30, 2.42), (-0.62, -1.02, 2.72)), ((-1.10, -0.42, 2.66), (-0.94, -0.84, 3.72)))); bd = tuple((-x, y, z) for x, y, z in be)
        g = vai(t, 0.80, 1.12); vira = lambda l, b: (tuple(entre(A(-l, 0.35, 0), A(-0.35 * l, 1, 0), g)), tuple(entre(uni(np.subtract(b[1], b[0])), A(-0.15 * l, 0.05, 1), g))); (pe, de), (pd, dd) = vira(-1, be), vira(1, bd)          # palmas para o rosto: de costas aparecem todos os dedos
        e = dict(palp=0.0, olho=1.10 * pisca(t, (0.40, 1.42)), pitch=-13 * q * (1 - m), gy=-0.7 * q * (1 - m), yaw=6 * math.sin(t * 2.1) * (1 - q) + 8 * m, rol=6 * m, sy_e=0.55, sy_d=0.65, sa_e=7, sa_d=7, boca_w=0.095, boca_c=-0.5, abre=0.05 * m, redonda=1.0)
        s.ele(o, 90, e, be, bd, "aberta" if q > 0.5 else "solta", "aberta" if q > 0.5 else "solta", ((0.45 * math.sin(f) * k, 0.25 * max(0, math.cos(f)) * k), (-0.45 * math.sin(f) * k, 0.25 * max(0, -math.cos(f)) * k)), espelha=True, inclina=0.10 * k, L=(0.42, 0.58, 0.70), palma_e=pe, palma_d=pd, dir_e=de, dir_d=dd); s.mira(t, entre(A(-1.72, 1.04, 1.36), A(-1.40, 0.92, 1.36), u), (2.02, -0.50, entre(0.78, 0.77, u)), entre(55, 52, u), 0, 0.6)

    # 10. o rosto dele no espelho, por cima do ombro
    def frente(s, t, e, u, be=None, me="solta", **kw):
        s.coberta(False); s.porta(1); s.ele((1.98, s.LA, 0.004), 90, e, be, None, me, "solta", espelha=True, L=(0.42, 0.58, 0.70), so_no_espelho=True, **kw); s.mira(t, entre(A(1.08, 0.56, 1.45), A(1.17, 0.50, 1.43), u), (VIDRO, s.Y0 - 0.025, s.Z0 - 0.02), entre(46, 39, u), 0, 0.35)

    def rosto(s, t):
        s.frente(t, s.cara(t), 0.62 * vai(t, 0, DUR["rosto"], 1))

    def cara(s, t, segue=0.0):
        """assusta, pisca, entende e chora"""
        a, tr = vai(t, 0.30, 0.55), vai(t, 1.35, 2.1); return dict(yaw=-9 * (1 - vai(t, 0.1, 1.0)) + 6 * math.sin(t * 1.3) * (1 - tr) + segue, pitch=2 - 5 * tr, rol=5 * vai(t, 0.2, 0.9) - 8 * tr, palp=0.13 * tr, palp_ang=-9 * tr, olho=(1.06 + 0.10 * a - 0.10 * tr) * pisca(t, (0.24, 1.18, 1.38, 2.75)), sy_e=0.5 + 0.4 * a - 0.25 * tr, sy_d=0.5 + 0.4 * a - 0.25 * tr, sa_e=19 * tr, sa_d=19 * tr, boca_w=0.10 + 0.02 * tr, boca_c=-0.15 - 0.85 * tr, abre=(0.05 + 0.05 * a) * (1 - vai(t, 1.05, 1.35)), redonda=1.0, treme=tr, agua=vai(t, 1.4, 2.0), gota=(t - 2.05) / 1.15 if t > 2.05 else -1.0, gota2=(t - 2.75) / 1.15 if t > 2.75 else -1.0, t=t)

    # 11. ele escreve "?" no vidro, em cima do próprio rosto
    def dedo(s, t):
        T = DUR["dedo"]; L, ponta, toca = s.risco(t); alvo = A(VIDRO - 0.012 - 0.07 * (1 - toca), s.Y0 - ponta[0], s.Z0 + ponta[1]); o = A(1.98, s.LA, 0.004); q = (alvo - o) @ giro(90) / KV; e = s.cara(DUR["rosto"] + t); e.update(yaw=4 - 5 * ponta[0] / 0.1, gx=0.4, gota=((t + 1.1) % 1.9) / 1.15, gota2=((t + 0.4) % 1.9) / 1.15, olho=0.98 * pisca(t, (1.25, 2.25)))
        dr = uni(A(0.66, -0.56, 0.43)); pa = A(0.35, -0.30, -0.90); br = A(-0.62, 0.22, -1.02); up = uni(pa - (pa @ dr) * dr); lad = -np.cross(dr, up); pu = q + uni(br) * 0.05 - dr * 0.695 - lad * 0.153 - up * 0.01; co = pu + br; w = vai(t, 2.02, 2.42); co, pu = entre(co, A(-1.02, 0.02, 2.40), w), entre(pu, A(-1.02, -0.18, 1.78), w)
        s.frente(t, e, 0.62 + 0.38 * vai(t, 0, T, 1), (tuple(co), tuple(pu)), "aponta" if w < 0.5 else "solta", palma_e=tuple(pa) if w < 0.5 else None, dir_e=tuple(uni(entre(dr, A(0.0, -0.3, -1.0), w))) if w < 0.5 else None); s.giz(L)

    LA = P.ESP["y"] - 0.10; _r = (VIDRO - 1.14) / (2 * VIDRO - 1.98 - 1.14); Y0, Z0 = 0.52 + (LA - 0.52) * _r, 1.44 + (1.315 - 1.44) * _r        # lugar dele e o meio do rosto refletido, visto pela câmera

    def risco(s, t):
        """traço do ? feito até a hora t: pontos (direita, cima) em metros no vidro, onde está o dedo e se ele encosta"""
        q = G.interroga() * 0.26; q = G.fio(q, 60); u = vai(t, 0.45, 1.50, 1); n = max(2, int(1 + u * 59)); pt = A(0.0, -0.40) * 0.26; w = vai(t, 1.50, 1.72); onde = q[n - 1] + (pt - q[-1]) * w; toca = min(1.0, vai(t, 0.20, 0.45) * (1 - 0.7 * math.sin(math.pi * w)) * (1 - vai(t, 1.95, 2.35))); onde = onde + A(0.10, -0.16) * vai(t, 1.95, 2.45); return (q[:n] if u > 0 else None, t > 1.72), onde, toca

    def giz(s, L):
        """o risco claro no vidro embaçado"""
        B = s.bon("giz"); q, ponto = L; y = lambda P_: np.stack([np.full(len(P_), VIDRO - 0.004), s.Y0 - P_[:, 0], s.Z0 + P_[:, 1]], 1); X = np.asarray(q if q is not None else A((0, 0), (1e-4, 1e-4)), float); k = 1.0 if q is not None else 1e-3
        for w, c in ((0.036, "#7CC3F2"), (0.023, "#FFFFFF")):
            T = G.Tubo(y(X) - A(0.001 if w < 0.03 else 0, 0, 0), w / 2 * k, 60, 12, 6, A(-1, 0, 0), 0.12); B.poe(T.P, c, 0, chapado=True); z = y(A((0, -0.40 * 0.26), (0, 0)))[0] - A(0.001 if w < 0.03 else 0, 0, 0); r_ = w * 0.60 if ponto else 1e-5; B.poe(G.bola(z, (r_ * 0.12, r_, r_), 14, 28), c, 0, chapado=True)
        B.fecha(); B.ve(True, False)


# ---------------------------------------------------------------- as fotos do porta-retrato
def retrato(res=1200, spp=24):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc, cam = motor(res, spp); sc.render.resolution_y = res * 3 // 4; B = G.Boneco("fundo"); x, z = np.linspace(-9, 9, 40), np.linspace(-2, 11, 30); g = np.stack(np.meshgrid(z, x, indexing="ij"), -1); P_ = np.stack([g[..., 1], np.full(g.shape[:2], 9.0), g[..., 0]], -1); c = lin("#7CCBFF") + (lin("#EAF9FF") - lin("#7CCBFF")) * passo(-g[..., 0], -8, -1)[..., None]; B.poe(G.folha(P_), G.folha(c), 0, chapado=True)
    B.poe(G.bola((3.6, 8.6, 7.4), (0.95, 0.1, 0.95)), "#FFE27A", 0, chapado=True)
    for cx, cz, r in ((-3.9, 7.0, 0.62), (-3.1, 7.2, 0.8), (-2.3, 6.95, 0.6), (1.0, 7.9, 0.45), (1.6, 8.05, 0.6), (2.2, 7.9, 0.45)):
        B.poe(G.bola((cx, 8.4, cz), (r, 0.1, r * 0.72)), "#FFFFFF", 0, chapado=True)
    for cx, cy, r, h, c in ((-4.2, 7.5, 5.0, 2.9, "#8AD387"), (4.4, 7.0, 5.4, 2.5, "#6CC078"), (0, 5.0, 12, 0.55, "#97DE7E")):
        B.poe(G.bola((cx, cy, -0.2), (r, 0.6, h), 30, 60), c, 0.05)
    B.poe(G.bola((0, 0.5, -0.62), (12, 6, 0.6), 20, 60), "#97DE7E", 0); B.poe(G.Tubo([(-3.5, 2.6, 0), (-3.4, 2.6, 1.7), (-3.55, 2.6, 3.1)], [0.36, 0.28, 0.26]).P, "#B9713C")
    for cx, cy, cz, r in ((-3.55, 2.7, 4.1, 1.25), (-4.4, 2.8, 3.4, 0.9), (-2.75, 2.5, 3.5, 0.9)):
        B.poe(G.bola((cx, cy, cz), r), "#58B368")
    for i in range(14):                                          # florzinhas
        a = i * 2.399; X, Y = 3.4 * math.sqrt((i + 0.6) / 14) * math.cos(a) * 1.25, -0.6 + 1.6 * math.sin(a); B.poe(G.bola((X, Y, 0.10), (0.11, 0.11, 0.09), 8, 12), ("#FFD94A", "#FFFFFF", "#FF9EB6")[i % 3], 0.02)
    B.fecha(); cor = G.ROUPAO, G.ROUPAO2, G.CINTO; G.ROUPAO, G.ROUPAO2, G.CINTO = "#3FC0B0", "#FFFFFF", "#F2A03A"; m = G.Boneco("mae"); G.mamae(m, dict(abre=0.17, boca_w=0.20, rol=6, yaw=6, sy_e=0.4, sy_d=0.4), ((-1.12, -0.10, 3.42), (-1.36, -0.32, 4.30)), ((1.10, -0.10, 3.25), (1.32, -0.55, 3.55)), "aberta", "solta", False, None, 0.4, palma_e=(0.1, -1, 0), palma_d=(0, 0.2, -1)); m.fecha(giro(3), (-1.02, 0, 0.0), 0.95); v = G.Boneco("voce"); G.voce(v, dict(palp=0.0, feliz=1.0, abre=0.17, boca_w=0.19, boca_c=0.6, rol=-7, yaw=-5, sy_e=0.4, sy_d=0.4), None, ((1.12, -0.20, 2.95), (1.32, -0.55, 3.88)), "solta", "aberta", palma_d=(-0.1, -1, 0)); v.fecha(giro(-3), (1.12, 0.05, 0.0)); G.sombra("s1", (-1.0, 0, 0.03), 1.1, 0.8, 0.5, "#1E5B3A"); sv = G.sombra("s2", (1.12, 0.05, 0.03), 1.1, 0.8, 0.5, "#1E5B3A")
    cam.location = (0.05, -15, 3.52); cam.rotation_euler = (math.radians(89.0), 0, 0); cam.data.lens = 18 / math.tan(math.radians(35.5) / 2)
    for n in ("com", "sem"):
        v.some(n == "sem"); sv.hide_render = n == "sem"; sc.render.filepath = os.path.join(POV, f"foto_{n}.png"); bpy.ops.render.render(write_still=True)


def main():
    nome = arg("--cena"); res, spp = int(arg("--res", 1920)), int(arg("--samples", 10))
    if nome == "retrato":
        return retrato()
    eixo = quarto(arg("--quarto", "quarto")); sc, cam = motor(res, spp); C = Cenas(cam, eixo); so = arg("--so")
    for nm in nome.split(","):
        n = int(round(DUR[nm] * FPS)); de, ate, ps = int(arg("--de", 0)), min(n, int(arg("--ate", n))), int(arg("--passo", 1)); quais = [int(round(float(k) * FPS)) for k in str(so).split("/")] if so else range(de, ate, ps); pasta = os.path.join(POV, arg("--pasta", "f"), nm); os.makedirs(pasta, exist_ok=True)
        for k in quais:
            f = os.path.join(pasta, f"{k:04d}.png")
            if os.path.exists(f) and not arg("--refaz"):
                continue
            t0 = time.time(); C.quadro(nm, k / FPS); t1 = time.time(); sc.render.filepath = f; bpy.ops.render.render(write_still=True); print(f"QUADRO {nm} {k} monta {t1 - t0:.2f} foto {time.time() - t1:.1f}", flush=True)


if __name__ == "__main__":
    main()
