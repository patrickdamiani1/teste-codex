"""Grava os quadros da prévia dezenas de vezes mais rápido, com a mesma imagem do Cycles.

O quarto já tem a luz gravada e os personagens pintam a própria luz; então não precisa traçar raio: a cena do Blender é
desenhada direto com OpenGL no processador. São até 4 desenhos por quadro (cena, dentro do espelho, brilho do chão e chão
dentro do espelho), com 16 amostras por ponto, na mesma conta de cor dos materiais.

  python blender/rapido.py -- --cena entra,dedo [--so 0.5/1.7 | --de --ate --passo] [--quarto quarto] [--pasta final] [--res 1920] [--refaz 1]
"""
import os, sys, time
os.environ.setdefault("LP_NUM_THREADS", "4")
import bpy, moderngl, cv2
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI, os.path.join(AQUI, "..", "src")]
import previa_ep08 as E8
from quarto_dele import arg
from boneco import lin, uni, TINTA
from ep8_tempos import FPS, DUR

VS = """#version 450
layout(location=0) in vec3 pos; layout(location=1) in vec3 nor; layout(location=2) in vec2 uv; layout(location=3) in vec4 cor; layout(location=4) in vec4 ext;
uniform mat4 M, VP; uniform vec4 corte0, corte1; out vec3 P; out vec3 N; out vec2 T; out vec4 C; out vec4 X;
void main() { vec4 w = M * vec4(pos, 1); P = w.xyz; N = mat3(M) * nor; T = uv; C = cor; X = ext; gl_Position = VP * w; gl_ClipDistance[0] = dot(corte0, w); gl_ClipDistance[1] = dot(corte1, w); }"""
CAB = """#version 450
in vec3 P; in vec3 N; in vec2 T; in vec4 C; in vec4 X; out vec4 S; uniform vec3 olho;
float faixa(float v, float a, float b) { float t = clamp((v - a) / (b - a), 0., 1.); return t * t * (3. - 2. * t); }
"""
# cor da peça x luz gravada + brilho próprio; no chão encerado entra o reflexo (mesma conta de Fresnel do Cycles), torto
# conforme a curvinha de cada tábua: segue o raio até a parede (ou até o que está dentro do espelho) e vê onde ele cai na imagem refletida
FS_LUZ = CAB + """uniform sampler2D luz, reflexo; uniform vec3 cera, sala0, sala1; uniform vec4 vidro; uniform bool tem; uniform mat4 VP;
float fresnel(float c, float ior) { float g = ior * ior - 1. + c * c; if (g <= 0.) return 1.; g = sqrt(g); float a = (g - c) / (g + c), b = (c * (g + c) - 1.) / (c * (g - c) + 1.); return .5 * a * a * (1. + b * b); }
void main() { vec3 c = texture(luz, T).rgb * C.rgb + X.rgb; if (C.a > .5 && tem) { vec3 n = normalize(N), v = normalize(olho - P); float k = clamp(fresnel(abs(dot(n, v)), cera.x) * cera.y + cera.z, 0., 1.);
  vec3 r = reflect(-v, n); r.z = max(r.z, .01); vec3 m = max((sala0 - P) / r, (sala1 - P) / r); float d = min(min(m.x, m.y), m.z); vec3 q = P + d * r;
  if (m.x <= d + .001 && r.x > 0. && q.y > vidro.x && q.y < vidro.y && q.z > vidro.z && q.z < vidro.w) q += 1.4 * r;
  vec4 w = VP * vec4(q.xy, -q.z, 1); c = mix(c, texture(reflexo, clamp(w.xy / max(w.w, .01) * .5 + .5, 0., 1.)).rgb, k); } S = vec4(c, 1); }"""
FS_SIMPLES = CAB + """uniform vec3 L; void main() { vec3 n = normalize(N); if (!gl_FrontFacing) n = -n; S = vec4(C.rgb * mix(X.x, X.y, faixa(dot(n, L), -.6, .8)), 1); }"""
FS_BONECO = CAB + """uniform vec3 L, brilho, kE, kM, kA;
void main() { vec3 n = normalize(N); if (!gl_FrontFacing) n = -n; float nl = dot(n, L), nv = dot(n, normalize(olho - P)); vec3 b = C.rgb, e = b * kE, m = b * kM;
  vec3 c = mix(e, m, faixa(nl, -.75, .15)); c = mix(c, b, faixa(nl, -.15, .62)); c = mix(c, e, clamp(faixa(nv, .62, .30) * faixa(nl, .25, -.35) * .55, 0., 1.)); c = mix(c, m, clamp(faixa(nv, .30, .14) * faixa(nl, .15, -.3) * .75, 0., 1.));
  c = mix(c, b * vec3(1.12, 1.10, 1.02) + vec3(.07, .066, .055), faixa(nl, .62, 1.) * .75); c = mix(c * kA, c, clamp(X.x, 0., 1.)); S = vec4(mix(b, c * brilho, clamp(C.a, 0., 1.)), 1); }"""
FS_CHAPADO = CAB + "uniform vec3 tinta; void main() { S = vec4(tinta, 1); }"
FS_SOMBRA = CAB + "void main() { S = C; }"
FS_FOTO = CAB + """uniform sampler2D com, sem, mapa; uniform float k, liga; vec3 li(vec3 c) { return mix(c / 12.92, pow((c + .055) / 1.055, vec3(2.4)), step(.04045, c)); }
void main() { vec4 m = texture(mapa, T); float d = k - m.r, g = d * 18.; g = exp(-g * g) * m.g * liga; S = vec4(min(mix(li(texture(com, T).rgb), li(texture(sem, T).rgb), clamp(d * 10. + .5, 0., 1.)) + g * vec3(1., .72, .18), vec3(1)), 1); }"""
FS_VIDRO = CAB + """uniform sampler2D reflexo; uniform vec3 tinta; uniform bool tem;
void main() { float c = 1. - abs(dot(normalize(N), normalize(olho - P))); vec3 f = tinta + (1. - tinta) * c * c * c * c * c; S = vec4(tem ? texelFetch(reflexo, ivec2(gl_FragCoord.xy), 0).rgb * f : tinta, 1); }"""
VS_FIM = "#version 450\nvoid main() { gl_Position = vec4(gl_VertexID == 1 ? 3. : -1., gl_VertexID == 2 ? 3. : -1., 0., 1.); }"
FS_FIM = """#version 450
uniform sampler2DMS img; uniform sampler2D grao; uniform float peso[16]; out vec4 S;
void main() { ivec2 q = ivec2(gl_FragCoord.xy) * 2; vec3 c = vec3(0); for (int i = 0; i < 16; i++) c += texelFetch(img, q + ivec2((i >> 2) & 1, i >> 3), i & 3).rgb * peso[i];
  c = clamp(c, 0., 1.); c = mix(c * 12.92, 1.055 * pow(c, vec3(1. / 2.4)) - .055, step(.0031308, c)); S = vec4(c + (texelFetch(grao, ivec2(gl_FragCoord.xy), 0).r - .5) / 255., 1); }"""


def pega(col, nome, n, k=1, tipo=np.float32):
    a = np.empty(n * k, tipo); col.foreach_get(nome, a); return a.reshape(-1, k) if k > 1 else a


class Rapido:
    def __init__(s, sc, cam, res):
        s.sc, s.cam, s.W, s.H = sc, cam, res, res * 9 // 16; c = s.ctx = moderngl.create_context(standalone=True, backend="egl"); W2, H2 = 2 * s.W, 2 * s.H
        P = lambda fs: c.program(vertex_shader=VS, fragment_shader=fs)
        s.p = dict(luz=P(FS_LUZ), simples=P(FS_SIMPLES), boneco=P(FS_BONECO), chapado=P(FS_CHAPADO), sombra=P(FS_SOMBRA), foto=P(FS_FOTO), vidro=P(FS_VIDRO)); s.fim = c.program(vertex_shader=VS_FIM, fragment_shader=FS_FIM); s.vfim = c.vertex_array(s.fim, [])
        s.mc = c.texture((W2, H2), 4, samples=4, dtype="f2"); s.ms = c.framebuffer([s.mc], c.depth_texture((W2, H2), samples=4)); s.tex, s.fb = {}, {}
        for k in ("espelho", "chao", "duplo"):
            s.tex[k] = c.texture((W2, H2), 4, dtype="f2"); s.tex[k].filter = moderngl.LINEAR, moderngl.LINEAR; s.tex[k].repeat_x = s.tex[k].repeat_y = False; s.fb[k] = c.framebuffer([s.tex[k]])
        s.saida = c.framebuffer([c.texture((s.W, s.H), 3)]); g = np.random.default_rng(1).random((s.H, s.W), np.float32); s.grao = c.texture((s.W, s.H), 1, g.tobytes(), dtype="f4"); s.grao.filter = moderngl.NEAREST, moderngl.NEAREST
        bh = lambda x: 0.35875 - 0.48829 * np.cos(2 * np.pi * x) + 0.14128 * np.cos(4 * np.pi * x) - 0.01168 * np.cos(6 * np.pi * x); L = ((0.375, 0.125), (0.875, 0.375), (0.125, 0.625), (0.625, 0.875))      # mesmo filtro do Cycles (Blackman-Harris 1,5)
        w = np.array([bh((((i >> 2) & 1) + L[i & 3][0]) / 2 / 1.5 - 0.5 / 1.5 + 0.5) * bh(((i >> 3) + L[i & 3][1]) / 2 / 1.5 - 0.5 / 1.5 + 0.5) for i in range(16)]); s.fim["peso"].value = tuple((w / w.sum()).tolist())
        p = s.p["boneco"]; p["kE"].value, p["kM"].value, p["kA"].value = (tuple(map(float, lin(x))) for x in ("#B79BDC", "#D9C6F0", "#8F6FC4")); s.p["chapado"]["tinta"].value = tuple(map(float, lin(TINTA))); L = s.p["luz"]; Q = E8.P; L["sala0"].value, L["sala1"].value, L["vidro"].value = (Q.X0, Q.Y0, -9.0), (E8.VIDRO, Q.Y1, Q.Z1), (Q.ESP["y"] - Q.ESP["w"] / 2, Q.ESP["y"] + Q.ESP["w"] / 2, Q.ESP["z0"], Q.ESP["z1"]); s.p["simples"]["L"].value = tuple(map(float, uni(np.array((-0.5, -0.55, 0.67)))))
        s.ceu = tuple(sc.world.node_tree.nodes["Background"].inputs[0].default_value)[:3]; s.fixo, s.movel, s.imgs = {}, {}, {}; s.dg = bpy.context.evaluated_depsgraph_get(); [s.prende(o) for o in sc.objects if o.type == "MESH"]; s.junta()

    # ---- texturas e malhas que não mudam
    def imagem(s, img, srgb=False):
        if img.name not in s.imgs:
            w, h = img.size; a = np.empty(w * h * 4, np.float32); img.pixels.foreach_get(a); a = a.reshape(h, w, 4)[..., :3]
            t = s.ctx.texture((w, h), 3, np.ascontiguousarray(a, np.float16).tobytes(), dtype="f2", alignment=1) if not srgb else s.ctx.texture((w, h), 3, np.ascontiguousarray(np.round(a * 255), np.uint8).tobytes(), alignment=1); t.filter = moderngl.LINEAR, moderngl.LINEAR; s.imgs[img.name] = t
        return s.imgs[img.name]

    def prende(s, o):
        """malha parada do Blender -> pontos soltos, já com a cor de cada peça"""
        me = o.evaluated_get(s.dg).to_mesh(); me.calc_loop_triangles(); n = len(me.loop_triangles); tl = pega(me.loop_triangles, "loops", n, 3, np.int32).ravel(); mi = np.repeat(pega(me.loop_triangles, "material_index", n, 1, np.int32), 3); lv = pega(me.loops, "vertex_index", len(me.loops), 1, np.int32); co = pega(me.vertices, "co", len(me.vertices), 3)[lv[tl]]; no = pega(me.corner_normals, "vector", len(me.loops), 3)[tl]
        uv = pega(me.uv_layers["LM"].data, "uv", len(me.loops), 2)[tl] if "LM" in me.uv_layers else np.zeros((n * 3, 2), np.float32); c, x, tipo, img = np.zeros((len(me.materials), 4), np.float32), np.zeros((len(me.materials), 4), np.float32), "luz", None
        for i, m in enumerate(me.materials):
            N = {q.type: q for q in m.node_tree.nodes}; em = N.get("EMISSION")
            if "BSDF_PRINCIPLED" in N:
                tipo = "vidro"; s.tinta = tuple(N["BSDF_PRINCIPLED"].inputs["Base Color"].default_value)[:3]
            elif "MAP_RANGE" in N:
                tipo = "simples"; c[i, :3] = em.inputs[0].default_value[:3]; r = N["MAP_RANGE"]; x[i, :2] = r.inputs[3].default_value, r.inputs[4].default_value
            elif "TEX_IMAGE" in N:
                img = N["TEX_IMAGE"].image; V = {q.operation: tuple(q.inputs[1].default_value) for q in m.node_tree.nodes if q.type == "VECT_MATH"}; c[i, :3], x[i, :3] = V["MULTIPLY"], V["ADD"]
                if "BSDF_GLOSSY" in N:
                    c[i, 3] = 1; s.p["luz"]["cera"].value = (N["FRESNEL"].inputs[0].default_value, N["MATH"].inputs[1].default_value, N["MATH"].inputs[2].default_value)
            else:
                x[i, :3] = np.array(em.inputs[0].default_value[:3]) * em.inputs[1].default_value
        s.fixo[o.name] = [tipo, img, np.concatenate([co, no, uv, c[mi], x[mi]], 1).astype(np.float32), None, None]; o.evaluated_get(s.dg).to_mesh_clear()

    def junta(s):
        """o que está sempre parado vira uma malha só, em blocos de 60 cm (só desenha os blocos que a câmera vê)"""
        ks = [k for k, v in s.fixo.items() if v[0] == "luz" and not k.startswith("colcha")]; T = [];
        for k in ks:
            a = s.fixo.pop(k); M = np.array(bpy.data.objects[k].matrix_world, np.float32); a[2][:, :3] = a[2][:, :3] @ M[:3, :3].T + M[:3, 3]; T.append(a[2]); s.lm = a[1] or getattr(s, "lm", None)
        T = np.concatenate(T).reshape(-1, 3, 16); g = np.floor(T[..., :3].mean(1) / 0.6).astype(np.int64); g = (g[:, 0] + 500) * 1000000 + (g[:, 1] + 500) * 1000 + g[:, 2] + 500; i = np.argsort(g, kind="stable"); T, g = T[i], g[i]; ini = np.r_[0, np.flatnonzero(np.diff(g)) + 1, len(g)]
        s.bl = [(int(a) * 3, int(b - a) * 3) for a, b in zip(ini[:-1], ini[1:])]; s.bc = np.array([(T[a:b, :, :3].min((0, 1)), T[a:b, :, :3].max((0, 1))) for a, b in zip(ini[:-1], ini[1:])]); s.quarto = s.vao("luz", s.ctx.buffer(T.tobytes())); s.juntos = set(ks)
        for v in s.fixo.values():
            v[3] = s.vao(v[0], s.ctx.buffer(v[2].tobytes())); v[2] = None

    def vao(s, prog, vbo, ibo=None):
        p = s.p[prog]; f, a, n = [], [], dict(pos="3f", nor="3f", uv="2f", cor="4f", ext="4f")
        for k, t in n.items():
            usa = k in p; f.append(t if usa else "%dx" % (4 * int(t[0]))); a += [k] if usa else []
        return s.ctx.vertex_array(p, [(vbo, " ".join(f), *a)], ibo)

    # ---- o que se mexe: lê do Blender a cada quadro
    def le(s, o):
        me = o.data; m = me.materials[0]; nv = len(me.vertices); k = (o.name, me.session_uid); tipo = "boneco" if "LUZ" in m.node_tree.nodes else "chapado" if m.name.startswith("contorno") else "sombra" if m.name == "sombra_chao" else "foto"; a = np.zeros((nv, 16), np.float32); a[:, :3] = pega(me.vertices, "co", nv, 3); a[:, 8:12] = 1
        if tipo == "boneco":
            a[:, 3:6] = pega(me.vertex_normals, "vector", nv, 3); a[:, 12] = pega(me.attributes["Amb"].data, "value", nv)
        if tipo in ("boneco", "sombra"):
            a[:, 8:12] = pega(me.attributes["Cor"].data, "color", nv, 4)
        if tipo == "foto":
            a[:, 6:8] = ((0, 0), (1, 0), (1, 1), (0, 1))
        if k not in s.movel:
            [v[0].release() for q, v in list(s.movel.items()) if q[0] == o.name and [s.movel.pop(q)]]; me.calc_loop_triangles(); n = len(me.loop_triangles); vb, ib = s.ctx.buffer(a.tobytes(), dynamic=True), s.ctx.buffer(pega(me.loop_triangles, "vertices", n, 3, np.int32).tobytes()); s.movel[k] = (s.vao(tipo, vb, ib), vb, tipo)
        else:
            s.movel[k][1].write(a.tobytes())
        return s.movel[k]

    # ---- um desenho da cena, vista por uma câmera (ou pela câmera espelhada)
    def cena(s, VP, olho, corte=(), vira=False, reflexo=None, vidro=None, camera=False):
        c = s.ctx; c.enable_only(moderngl.DEPTH_TEST); c.front_face = "cw" if vira else "ccw"; ct = [(0, 0, 0, 1), (0, 0, 0, 1)]; ct[:len(corte)] = corte; [c.enable_direct(0x3000 + i) if i < len(corte) else c.disable_direct(0x3000 + i) for i in (0, 1)]; I = np.eye(4, dtype="f4").tobytes(); vp = VP.T.astype("f4").tobytes()
        for p in s.p.values():
            p["VP"].write(vp); p["M"].write(I); p["corte0"].value, p["corte1"].value = ct
            if "olho" in p:
                p["olho"].value = tuple(map(float, olho))
        def ve(o):
            return not o.hide_render and (o.visible_camera if camera else o.visible_glossy)
        L = s.p["luz"]; L["luz"].value, L["reflexo"].value, L["tem"].value = 0, 1, reflexo is not None; s.imagem(s.lm).use(0); reflexo and s.tex[reflexo].use(1)
        q = np.stack([s.bc[:, [i, j, k], [0, 1, 2]] for i in (0, 1) for j in (0, 1) for k in (0, 1)], 1); h = np.concatenate([q, np.ones((*q.shape[:2], 1))], 2); w = h @ VP.T; fora = np.zeros(len(q), bool)
        for i in range(3):
            fora |= (w[..., i] < -w[..., 3]).all(1) | (w[..., i] > w[..., 3]).all(1)
        for x in corte:
            fora |= (h @ np.asarray(x) < 0).all(1)
        ini = None
        for (a, n), f in zip(s.bl + [(-1, 0)], list(fora) + [True]):          # junta blocos vizinhos num desenho só
            if not f:
                ini = (a, n) if ini is None else (ini[0], ini[1] + n) if ini[0] + ini[1] == a else (s.quarto.render(first=ini[0], vertices=ini[1]), (a, n))[1]
            elif ini is not None:
                s.quarto.render(first=ini[0], vertices=ini[1]); ini = None
        for nome, (tipo, img, _, v, _) in s.fixo.items():
            o = bpy.data.objects[nome]
            if not ve(o) or (tipo == "vidro" and vidro is None):
                continue
            s.p[tipo]["M"].write(np.array(o.matrix_world, "f4").T.tobytes())
            if tipo == "luz":
                s.imagem(img).use(0)
            if tipo == "vidro":
                g = s.p["vidro"]; g["reflexo"].value, g["tinta"].value, g["tem"].value = 1, s.tinta, True; s.tex[vidro].use(1)
            v.render()
        depois = []
        for o in s.vivos:
            if not ve(o):
                continue
            v, _, tipo = s.lidos[o.name]; m = o.data.materials[0].node_tree.nodes
            if tipo == "boneco":
                p = s.p["boneco"]; p["L"].value = tuple(m["LUZ"].inputs[i].default_value for i in range(3)); p["brilho"].value = tuple(m["COR_LUZ"].outputs[0].default_value)[:3]; v.render()
            elif tipo == "chapado":                      # contorno: só o lado de dentro da casca aparece
                c.enable(moderngl.CULL_FACE); c.cull_face = "front"; v.render(); c.disable(moderngl.CULL_FACE)
            elif tipo == "foto":
                p = s.p["foto"]; p["M"].write(np.array(o.matrix_world, "f4").T.tobytes()); val = [x for x in m if x.type == "VALUE"]; p["k"].value, p["liga"].value = (x.outputs[0].default_value for x in val); im = [x.image for x in m if x.type == "TEX_IMAGE"]; [(s.imagem(x, i < 2).use(2 + i), p[n].__setattr__("value", 2 + i)) for i, (x, n) in enumerate(zip(im, ("com", "sem", "mapa")))]; v.render()
            else:
                depois.append(v)
        c.enable(moderngl.BLEND); c.blend_func = moderngl.SRC_ALPHA, moderngl.ONE_MINUS_SRC_ALPHA; s.ms.depth_mask = False; [v.render() for v in depois]; s.ms.depth_mask = True; c.disable(moderngl.BLEND)

    def quadro(s):
        """desenha a cena do Blender como está agora; devolve a imagem (altura, largura, 3) em RGB"""
        bpy.context.view_layer.update(); c = s.ctx; cam = s.cam; V = np.array(cam.matrix_world.inverted()); K = np.array(cam.calc_matrix_camera(s.dg, x=s.W, y=s.H)); olho = np.array(cam.matrix_world)[:3, 3]; VP = K @ V; s.vivos = [o for o in s.sc.objects if o.type == "MESH" and not o.hide_render and o.name not in s.fixo and o.name not in s.juntos]; s.lidos = {o.name: s.le(o) for o in s.vivos}
        xe = E8.VIDRO; Re, Rc = np.eye(4), np.diag([1.0, 1, -1, 1]); Re[0, 0], Re[0, 3] = -1, 2 * xe; ce, cc = (-1, 0, 0, xe), (0, 0, 1, -0.0002); ol = lambda R: (R @ np.r_[olho, 1])[:3]
        def passe(nome, *a, **k):
            s.ms.use(); s.ms.clear(*s.ceu, 1, depth=1.0); s.cena(*a, **k)
            if nome:
                c.copy_framebuffer(s.fb[nome], s.ms)
        o = bpy.data.objects["vidro"]; r = np.array([(xe, y, z, 1) for y in (E8.P.ESP["y"] - 0.45, E8.P.ESP["y"] + 0.45) for z in (0.1, 1.9)]); w = r @ VP.T; ve_v = olho[0] < xe and not any((w[:, i] < -w[:, 3]).all() or (w[:, i] > w[:, 3]).all() for i in range(3))
        w = r @ Rc @ VP.T; ve_vc = olho[0] < xe and not any((w[:, i] < -w[:, 3]).all() or (w[:, i] > w[:, 3]).all() for i in range(3))
        if ve_v or ve_vc:
            passe("duplo", VP @ Re @ Rc, ol(Rc @ Re), (ce, cc))
        if ve_v:
            passe("espelho", VP @ Re, ol(Re), (ce,), True, "duplo")
        passe("chao", VP @ Rc, ol(Rc), (cc,), True, None, "duplo" if ve_vc else None); passe(None, VP, olho, (), False, "chao", "espelho" if ve_v else None, True)
        [c.disable_direct(0x3000 + i) for i in (0, 1)]; c.enable_only(moderngl.NOTHING); s.saida.use(); s.mc.use(0); s.grao.use(1); s.fim["img"].value, s.fim["grao"].value = 0, 1; s.vfim.render(moderngl.TRIANGLES, vertices=3)
        return np.frombuffer(s.saida.read(components=3, alignment=1), np.uint8).reshape(s.H, s.W, 3)[::-1]


def main():
    eixo = E8.quarto(arg("--quarto", "quarto")); res = int(arg("--res", 1920)); sc, cam = E8.motor(res, 1); C = E8.Cenas(cam, eixo); bpy.context.view_layer.update(); t0 = time.time(); R = Rapido(sc, cam, res); print("pronto em %.1f s" % (time.time() - t0), R.ctx.info["GL_RENDERER"], flush=True); so = arg("--so")
    for nm in arg("--cena").split(","):
        n = int(round(DUR[nm] * FPS)); de, ate, ps = int(arg("--de", 0)), min(n, int(arg("--ate", n))), int(arg("--passo", 1)); quais = [int(round(float(k) * FPS)) for k in str(so).split("/")] if so else range(de, ate, ps); pasta = os.path.join(E8.POV, arg("--pasta", "f"), nm); os.makedirs(pasta, exist_ok=True)
        for k in quais:
            f = os.path.join(pasta, f"{k:04d}.png")
            if os.path.exists(f) and not arg("--refaz"):
                continue
            t0 = time.time(); C.quadro(nm, k / FPS); t1 = time.time(); im = R.quadro(); t2 = time.time(); cv2.imwrite(f, im[..., ::-1], [cv2.IMWRITE_PNG_COMPRESSION, 1]); print(f"QUADRO {nm} {k} monta {t1 - t0:.2f} desenha {t2 - t1:.2f} grava {time.time() - t2:.2f}", flush=True)


if __name__ == "__main__":
    main()
