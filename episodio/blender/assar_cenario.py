"""Monta um cenário do EP08, grava a luz numa textura só e guarda pronto para o palco.py.

  python blender/assar_cenario.py -- --cenario refeitorio [--tam 4096] [--samples 32]   -> build/ep8/cenarios/<nome>.npz
"""
import os, sys, math, time
import bpy
import numpy as np
import cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit8 as K
from kit8 import B, arg, RAIZ
import cenarios8, cenarios8_fora, cenarios9, cenarios9_vila, cenarios9_fundo

T0 = time.time(); TAM = int(arg("--tam", 4096)); SPP = int(arg("--samples", 32)); CEN = os.path.join(RAIZ, "build", "ep8", "cenarios"); TMP = os.path.join(CEN, "tmp")
diz = lambda *a: print("[%6.1fs]" % (time.time() - T0), *a, flush=True)
raiz = lambda o: o.name.split(".")[0]


def pega(col, campo, n, k, tipo=np.float32):
    a = np.empty(n * k, tipo); col.foreach_get(campo, a); return a.reshape(n, k) if k > 1 else a


def sozinho(o):
    bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o


def junta(L, nome):
    """várias peças viram uma malha só, já com os cantos arredondados"""
    bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in L]; bpy.context.view_layer.objects.active = L[0]; bpy.ops.object.convert(target="MESH"); L = [o for o in bpy.context.selected_objects]; bpy.context.view_layer.objects.active = L[0]
    for o in L:                                                  # peça fechada (o avesso nunca aparece) ou aberta (folha, cortina, cúpula de abajur)?
        me = o.data
        if me.attributes.get("aberta"):
            continue
        ok = len(me.polygons) > 3 and bool((np.bincount(pega(me.loops, "edge_index", len(me.loops), 1, np.int32), minlength=len(me.edges)) == 2).all())
        if ok:
            me.calc_loop_triangles(); v = pega(me.vertices, "co", len(me.vertices), 3).astype(float)[pega(me.loop_triangles, "vertices", len(me.loop_triangles), 3, np.int32)]; v = v - v.mean((0, 1)); vol = np.einsum("ij,ij->i", v[:, 0], np.cross(v[:, 1], v[:, 2])).sum(); ok = vol * o.matrix_world.determinant() > 0 and vol > 0
        me.attributes.new("aberta", "INT", "FACE").data.foreach_set("value", np.full(len(me.polygons), 0 if ok else 1, np.int32))
    if len(L) > 1:
        bpy.ops.object.join()
    q = bpy.context.object; q.name = nome; bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); return q


def pontos(q, luz=False, cera=None):
    """malha -> triângulos soltos: posição, normal, textura, cor (com cera no alfa) e brilho próprio"""
    me = q.data; me.calc_loop_triangles(); n = len(me.loop_triangles); tl = pega(me.loop_triangles, "loops", n, 3, np.int32).ravel(); mi = np.repeat(pega(me.loop_triangles, "material_index", n, 1, np.int32), 3); lv = pega(me.loops, "vertex_index", len(me.loops), 1, np.int32); co = pega(me.vertices, "co", len(me.vertices), 3)[lv[tl]]; no = pega(me.corner_normals, "vector", len(me.loops), 3)[tl]
    uv = pega(me.uv_layers["LM"].data, "uv", len(me.loops), 2)[tl] if luz else np.zeros((n * 3, 2), np.float32); c, x = np.zeros((len(me.materials), 4), np.float32), np.zeros((len(me.materials), 4), np.float32)
    for i, m in enumerate(me.materials):
        b = m.node_tree.nodes["Principled BSDF"]; c[i, :3] = b.inputs["Base Color"].default_value[:3]; x[i, :3] = c[i, :3] * (b.inputs["Emission Strength"].default_value if tuple(b.inputs["Emission Color"].default_value)[:3] != (0, 0, 0) or b.inputs["Emission Strength"].default_value == 0 else 0)
    T = np.concatenate([co, no, uv, c[mi], x[mi]], 1).astype(np.float32)
    if cera is not None:
        T[(np.abs(T[:, 2]) < 0.004) & (T[:, 5] > 0.95), 11] = 1.0
    ab = me.attributes.get("aberta"); s_ = pega(ab.data, "value", len(me.polygons), 1, np.int32)[pega(me.loop_triangles, "polygon_index", n, 1, np.int32)] if ab else np.ones(n, np.int32); return T, s_


def cobre(img, T, tam):
    """espalha a luz para fora de cada pedacinho e conserta as peças menores que um ponto da textura (pegam a luz da peça vizinha)"""
    a = np.empty(tam * tam * 4, np.float32); img.pixels.foreach_get(a); a = a.reshape(tam, tam, 4)[..., :3].copy(); m = (a.max(-1) > 0).astype(np.float32); t = T[:, :8].reshape(-1, 3, 8); c = t.mean(1); bom = np.zeros(len(t), bool)
    for w in ((1/3, 1/3, 1/3), (0.8, 0.1, 0.1), (0.1, 0.8, 0.1), (0.1, 0.1, 0.8), (0.45, 0.45, 0.1), (0.45, 0.1, 0.45), (0.1, 0.45, 0.45)):   # só é "sem luz" se vários pontos dele estiverem no escuro (o meio pode estar atrás de um móvel)
        q = np.clip(np.floor((t[:, :, 6:8] * np.array(w, np.float32)[None, :, None]).sum(1) * tam - 0.5).astype(int), 0, tam - 2); x, y = q.T; bom |= (m[y, x] + m[y, x + 1] + m[y + 1, x] + m[y + 1, x + 1]) > 0
    diz("sem luz própria: %d de %d triângulos" % ((~bom).sum(), len(bom)))
    if (~bom).any():
        f = lambda i: np.concatenate([c[i, :3], 0.30 * c[i, 3:6]], 1).astype(np.float32).copy(); b = np.flatnonzero(bom); r = np.flatnonzero(~bom); ix = cv2.flann_Index(f(b), dict(algorithm=1, trees=4)); viz, _ = ix.knnSearch(f(r), 1, params=dict(checks=48)); T.reshape(-1, 3, 16)[r, :, 6:8] = c[b[viz[:, 0]], 6:8][:, None]
    for _ in range(10):
        w = cv2.blur(m, (3, 3)); v = cv2.blur(a * m[..., None], (3, 3)); n = (m == 0) & (w > 1e-6); a[n] = v[n] / w[n][:, None]; m[n] = 1.0
    img.pixels.foreach_set(np.concatenate([a, np.ones((tam, tam, 1), np.float32)], 2).ravel()); img.update()


def ombro(L, teto):
    """segura a luz forte embaixo da lâmpada, para a toalha branca não estourar"""
    y = L.max(-1); a = 0.62 * teto; k = np.where(y > a, (a + (teto - a) * (1 - np.exp(-(y - a) / (teto - a)))) / np.maximum(y, 1e-6), 1.0); return L * k[..., None]


def blocos(T, ab, tam):
    """junta os triângulos em blocos: o que está fora da câmera nem é desenhado"""
    T = T.reshape(-1, 3, 16); g = np.floor(T[..., :3].mean(1) / tam).astype(np.int64); g = ab.astype(np.int64) * 10 ** 10 + (g[:, 0] + 500) * 1000000 + (g[:, 1] + 500) * 1000 + g[:, 2] + 500; i = np.argsort(g, kind="stable"); T, g = T[i], g[i]; ini = np.r_[0, np.flatnonzero(np.diff(g)) + 1, len(g)]
    return T, [(a * 3, (b - a) * 3) for a, b in zip(ini[:-1], ini[1:])], [(T[a:b, :, :3].min((0, 1)), T[a:b, :, :3].max((0, 1))) for a, b in zip(ini[:-1], ini[1:])], [bool(g[a] < 10 ** 10) for a in ini[:-1]]


def limpa(img, tam, nome):
    """tira o chuvisco com o limpador do Cycles: a textura vira um cartaz, fotografado de frente"""
    os.makedirs(TMP, exist_ok=True); cru, lim = (os.path.join(TMP, f"{k}_{nome}.exr") for k in ("cru", "limpo")); img.filepath_raw = cru; img.file_format = "OPEN_EXR"; img.save(); sc = bpy.data.scenes.new("limpa"); sc.render.engine = "CYCLES"; me = bpy.data.meshes.new("cartaz"); me.from_pydata([(0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0)], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new(name="LM")
    for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
        uv.data[i].uv = c
    o = bpy.data.objects.new("cartaz", me); sc.collection.objects.link(o); m = bpy.data.materials.new("cartaz"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); t = nt.nodes.new("ShaderNodeTexImage"); t.image = img; t.interpolation = "Closest"; em = nt.nodes.new("ShaderNodeEmission"); out = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(t.outputs[0], em.inputs[0]); nt.links.new(em.outputs[0], out.inputs[0]); me.materials.append(m)
    d = bpy.data.cameras.new("c"); d.type = "ORTHO"; d.ortho_scale = 1; c = bpy.data.objects.new("c", d); sc.collection.objects.link(c); c.location = (0.5, 0.5, 1); sc.camera = c; r = sc.render; r.resolution_x = r.resolution_y = tam; r.resolution_percentage = 100; sc.cycles.samples = 1; sc.cycles.use_adaptive_sampling = False; sc.cycles.pixel_filter_type = "BOX"; sc.cycles.filter_width = 0.01; sc.cycles.use_denoising = True; sc.cycles.denoiser = "OPENIMAGEDENOISE"; sc.cycles.denoising_input_passes = "RGB"; sc.view_settings.view_transform = "Raw"; r.image_settings.file_format = "OPEN_EXR"; r.image_settings.color_depth = "32"; r.image_settings.color_mode = "RGB"; r.filepath = lim; bpy.ops.render.render(write_still=True, scene="limpa"); bpy.data.scenes.remove(sc)
    n = bpy.data.images.load(lim); a = np.empty(tam * tam * 4, np.float32); n.pixels.foreach_get(a); [os.remove(f) for f in (cru, lim)]; return a.reshape(tam, tam, 4)[..., :3]


def main():
    nome = arg("--cenario"); f = dict(cenarios8.DENTRO, **cenarios8_fora.FORA, **cenarios9.MAR, **cenarios9_vila.VILA, **cenarios9_fundo.FUNDO)[nome]; sc = B.reset(); sc.cycles.max_bounces = 4; sc.cycles.diffuse_bounces = 3; sc.cycles.glossy_bounces = 1; sc.cycles.use_denoising = sc.cycles.use_adaptive_sampling = False; sc.cycles.caustics_reflective = sc.cycles.caustics_refractive = False; info = f(); K.retos(); diz(nome, "montado:", len(bpy.data.objects), "peças")
    for m in bpy.data.materials:
        m.cycles.emission_sampling = "NONE"
    for o in sc.objects:
        if o.type == "LIGHT":
            o.visible_camera = o.visible_glossy = False
    bpy.context.view_layer.update(); fora = [o for o in sc.objects if raiz(o).startswith("fora_")]; soltas = {}
    for k, (eixo, ang, L) in K.SOLTAS.items():
        q = junta(L, "solta_" + k); T, _ = pontos(q); T[:, 12:16] = (0.62, 1.0, 0, 0); soltas[k] = dict(malha=T, eixo=eixo, ang=ang); bpy.data.objects.remove(q)
    F = None
    if fora:
        q = junta(fora, "fora"); F, _ = pontos(q); e = F[:, 12:15].copy(); F[:, 8:12] = 0; F[:, 12:15] = np.where(e.max(1, keepdims=True) > 0, e, F[:, 12:15]); bpy.data.objects.remove(q)
    q = junta([o for o in sc.objects if o.type in ("MESH", "FONT", "CURVE")], "cenario"); me = q.data; n = len(me.polygons); c, nn = pega(me.polygons, "center", n, 3), pega(me.polygons, "normal", n, 3); some = (c[:, 2] < 0.004) & (nn[:, 2] < -0.5)
    if info.get("corta"):
        a, b, d, e, z = info["corta"]; some |= (c[:, 0] < a) | (c[:, 0] > b) | (c[:, 1] < d) | (c[:, 1] > e) | (c[:, 2] > z)
    if info.get("tira") is not None:
        some |= info.pop("tira")(c, nn)
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_mode(type="FACE"); bpy.ops.mesh.select_all(action="DESELECT"); bpy.ops.object.mode_set(mode="OBJECT"); me.polygons.foreach_set("select", some); bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.delete(type="FACE"); bpy.ops.object.mode_set(mode="OBJECT"); diz("faces", len(me.polygons), "escondidas", int(some.sum())); uv = me.uv_layers.new(name="LM"); me.uv_layers.active = uv
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=2.6 / TAM, area_weight=0.0, correct_aspect=True, scale_to_bounds=False); bpy.ops.object.mode_set(mode="OBJECT"); diz("desdobrado"); img = bpy.data.images.new("LM_" + nome, TAM, TAM, float_buffer=True, alpha=False); nos = []
    for s in q.material_slots:
        nt = s.material.node_tree; t = nt.nodes.new("ShaderNodeTexImage"); t.image = img; nt.nodes.active = t; t.select = True; nos.append((nt, t))
    sozinho(q); sc.cycles.samples = SPP; b = sc.render.bake; b.use_pass_direct = b.use_pass_indirect = True; b.use_pass_color = False; bpy.ops.object.bake(type="DIFFUSE", pass_filter={"DIRECT", "INDIRECT"}, margin=0, use_clear=True); diz("assado", TAM, SPP); T, ab = pontos(q, True, info.get("cera")); cobre(img, T, TAM); L = limpa(img, TAM, nome); L = ombro(L, info.pop("teto")) if info.get("teto") else L; diz("limpo", "claro médio %.2f, p95 %.2f" % (L[L.max(-1) > 0].mean(), np.percentile(L[L.max(-1) > 0], 95)))
    T, bl, bc, cu = blocos(T, ab, info.get("bloco", 0.8))
    if F is not None:
        T2, b2, c2, _ = blocos(F, np.ones(len(F) // 3, int), 30.0); bl += [(a + len(T) * 3, n) for a, n in b2]; bc += c2; cu += [False] * len(b2); T = np.concatenate([T, T2])
    bl, bc, cu = np.array(bl, np.int64), np.array(bc, np.float32), np.array(cu, bool)
    info.pop("corta", None); os.makedirs(CEN, exist_ok=True); np.savez(os.path.join(CEN, nome + ".npz"), malha=T.reshape(-1, 16), blocos=bl, caixas=bc, fechados=cu, luz=np.clip(L, 0, 60).astype(np.float16), soltas=np.array(soltas, object), info=np.array(info, object)); diz("salvo", nome, "triângulos", len(T), "blocos", len(bl), "fechados %.2f" % (bl[cu, 1].sum() / bl[:, 1].sum()))


main()
