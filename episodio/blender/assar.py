"""Grava a luz do quarto 3D numa textura só ("assar"): a imagem fica igual e cada quadro passa a sair em segundos.

  python blender/assar.py -- [--tam 4096] [--samples 32]      -> build/pov/quarto.blend
Guarda só a luz (sem a cor); a cor de cada peça continua nítida no material.
"""
import os, sys, math, time
import bpy
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import quarto_dele as P
from quarto_dele import B, arg, X0, X1, Y0, Y1, Z1

T0 = time.time(); TAM = int(arg("--tam", 4096)); SPP = int(arg("--samples", 32))
diz = lambda *a: print("[%5.1fs]" % (time.time() - T0), *a, flush=True)
FORA = ("vidro", "colcha", "ceu", "morro", "nuv", "sub")
raiz = lambda o: o.name.split(".")[0]


def sozinho(o):
    bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o


def desdobra(o, margem):
    """abre a malha para a textura de luz, sem sobrepor nada"""
    sozinho(o); uv = o.data.uv_layers.new(name="LM"); o.data.uv_layers.active = uv
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=margem, area_weight=0.0, correct_aspect=True, scale_to_bounds=False); bpy.ops.object.mode_set(mode="OBJECT")


def assa(o, tam, spp):
    """calcula a luz que chega em cada pontinho da peça"""
    sc = bpy.context.scene; img = bpy.data.images.new("LM_" + o.name, tam, tam, float_buffer=True, alpha=False); nos = []
    for s in o.material_slots:
        nt = s.material.node_tree; n = nt.nodes.new("ShaderNodeTexImage"); n.image = img; nt.nodes.active = n; n.select = True; nos.append((nt, n))
    sozinho(o); sc.cycles.samples = spp; b = sc.render.bake; b.use_pass_direct = b.use_pass_indirect = True; b.use_pass_color = False; b.margin = 10; b.margin_type = "EXTEND"
    bpy.ops.object.bake(type="DIFFUSE", pass_filter={"DIRECT", "INDIRECT"}, margin=10, use_clear=True)
    [nt.nodes.remove(n) for nt, n in nos]; diz("assado", o.name, tam); return img


def limpa(img, tam):
    """tira o chuvisco com o mesmo limpador do Cycles: a textura vira um cartaz, fotografado de frente"""
    cru = os.path.join(P.RAIZ, "build", "pov", "cru_" + img.name + ".exr"); img.filepath_raw = cru; img.file_format = "OPEN_EXR"; img.save()
    era = bpy.context.window.scene if bpy.context.window else bpy.context.scene; sc = bpy.data.scenes.new("limpa"); sc.render.engine = "CYCLES"
    me = bpy.data.meshes.new("cartaz"); me.from_pydata([(0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0)], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new(name="LM")
    for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
        uv.data[i].uv = c
    o = bpy.data.objects.new("cartaz", me); sc.collection.objects.link(o); m = bpy.data.materials.new("cartaz"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = img; t.interpolation = "Closest"; em = nt.nodes.new("ShaderNodeEmission"); out = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(t.outputs[0], em.inputs[0]); nt.links.new(em.outputs[0], out.inputs[0]); me.materials.append(m)
    d = bpy.data.cameras.new("c"); d.type = "ORTHO"; d.ortho_scale = 1; c = bpy.data.objects.new("c", d); sc.collection.objects.link(c); c.location = (0.5, 0.5, 1); sc.camera = c
    sc.render.resolution_x = sc.render.resolution_y = tam; sc.render.resolution_percentage = 100; sc.cycles.samples = 1; sc.cycles.use_adaptive_sampling = False; sc.cycles.pixel_filter_type = "BOX"; sc.cycles.filter_width = 0.01
    sc.cycles.use_denoising = True; sc.cycles.denoiser = "OPENIMAGEDENOISE"; sc.cycles.denoising_input_passes = "RGB"; sc.view_settings.view_transform = "Raw"; sc.render.image_settings.file_format = "OPEN_EXR"; sc.render.image_settings.color_depth = "32"; sc.render.image_settings.color_mode = "RGB"
    sc.render.filepath = cru.replace("cru_", "limpo_"); bpy.ops.render.render(write_still=True, scene="limpa"); bpy.data.scenes.remove(sc)
    n = bpy.data.images.load(sc_f := cru.replace("cru_", "limpo_")); n.colorspace_settings.name = "Linear Rec.709"; n.pack(); return n


def pinta(o, img):
    """troca o material: cor da peça x luz gravada (+ brilho próprio)"""
    for s in o.material_slots:
        m = s.material; b = m.node_tree.nodes["Principled BSDF"]; c = tuple(b.inputs["Base Color"].default_value); e = b.inputs["Emission Strength"].default_value
        k = m.name + "_" + o.name; n = bpy.data.materials.get(k)
        if not n:
            n = bpy.data.materials.new(k); n.use_nodes = True; nt = n.node_tree; nt.nodes.clear(); N, L = nt.nodes.new, nt.links.new
            uv = N("ShaderNodeUVMap"); uv.uv_map = "LM"; t = N("ShaderNodeTexImage"); t.image = img; L(uv.outputs[0], t.inputs[0])
            v = N("ShaderNodeVectorMath"); v.operation = "MULTIPLY"; L(t.outputs[0], v.inputs[0]); v.inputs[1].default_value = c[:3]
            a = N("ShaderNodeVectorMath"); a.operation = "ADD"; L(v.outputs[0], a.inputs[0]); a.inputs[1].default_value = [x * e for x in c[:3]]
            em = N("ShaderNodeEmission"); L(a.outputs[0], em.inputs[0]); out = N("ShaderNodeOutputMaterial"); L(em.outputs[0], out.inputs[0]); n.cycles.emission_sampling = "NONE"
        s.material = n


def main():
    sc = B.reset(); sc.cycles.max_bounces = 4; sc.cycles.diffuse_bounces = 3; sc.cycles.glossy_bounces = 1; sc.cycles.use_denoising = False; sc.cycles.use_adaptive_sampling = False
    sc.cycles.caustics_reflective = sc.cycles.caustics_refractive = False
    P.paredes(); c1 = P.colcha(1.0, "colcha1"); c0 = P.colcha(0.0, "colcha0"); P.cama(); P.moveis(); P.canto_da_cama(); P.fotinhas(); P.espelho(); P.luzes(); P.retos(); c0.hide_render = True
    for m in bpy.data.materials:
        m.cycles.emission_sampling = "NONE"
    bpy.context.view_layer.update(); J = [o for o in sc.objects if o.type == "MESH" and raiz(o) not in FORA and not raiz(o).startswith("colcha")]
    bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in J]; bpy.context.view_layer.objects.active = J[0]
    bpy.ops.object.convert(target="MESH"); bpy.ops.object.join(); q = bpy.context.object; q.name = "quarto"; bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); diz("peças juntas:", len(J), "faces", len(q.data.polygons))
    n = len(q.data.polygons); c = np.empty(n * 3, np.float32); q.data.polygons.foreach_get("center", c); c = c.reshape(-1, 3); nn = np.empty(n * 3, np.float32); q.data.polygons.foreach_get("normal", nn); nn = nn.reshape(-1, 3)
    some = (c[:, 0] < X0 - 0.115) | (c[:, 0] > X1 + 0.1) | (c[:, 1] < Y0 - 0.1) | (c[:, 1] > Y1 + 1.58) | (c[:, 2] > Z1 + 0.06) | ((c[:, 2] < -0.015) & (nn[:, 2] < -0.5))
    q.data.polygons.foreach_set("select", some)
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_mode(type="FACE"); bpy.ops.object.mode_set(mode="OBJECT"); q.data.polygons.foreach_set("select", some); bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.delete(type="FACE"); bpy.ops.object.mode_set(mode="OBJECT")
    diz("faces escondidas fora:", int(some.sum()), "ficam", len(q.data.polygons)); desdobra(q, 0.0007) if not arg("--colcha") else None; diz("desdobrado")
    so_colcha = arg("--colcha"); im = None if so_colcha else assa(q, TAM, SPP); t1 = TAM * 3 // 8 // 8 * 8
    for o in ((c0,) if so_colcha else (c1, c0)):
        c1.hide_render, c0.hide_render = o is not c1, o is not c0; desdobra(o, 0.002); o["im"] = 0; pinta(o, limpa(assa(o, t1, SPP), t1))
    if so_colcha:                                    # só refaz a colcha sem as pernas
        f = os.path.join(P.RAIZ, "build", "pov", "colcha0.blend"); bpy.data.libraries.write(f, {c0}, fake_user=True); return diz("salvo", f)
    pinta(q, limpa(im, TAM)); diz("limpo"); c1.hide_render = False; c0.hide_render = True
    for o in list(sc.objects):                      # lá fora: céu, morros e nuvens já prontos
        if raiz(o) in ("ceu", "morro", "nuv", "sub"):
            b = o.material_slots[0].material.node_tree.nodes["Principled BSDF"]; cor = tuple(b.inputs["Base Color"].default_value); f = {"ceu": 1.25, "morro": 0.95, "nuv": 1.35, "sub": 0.45}[raiz(o)]
            m = bpy.data.materials.new("fora_" + raiz(o)); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); em = nt.nodes.new("ShaderNodeEmission"); em.inputs[0].default_value = cor; em.inputs[1].default_value = f; out = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(em.outputs[0], out.inputs[0]); m.cycles.emission_sampling = "NONE"; o.material_slots[0].material = m
    f = os.path.join(P.RAIZ, "build", "pov", arg("--saida", "quarto") + ".blend"); bpy.ops.wm.save_as_mainfile(filepath=f, compress=False); diz("salvo", f)


main()
