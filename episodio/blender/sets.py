"""Gera os cenários do episódio em Blender e renderiza imagens paradas.

Uso:
  blender -b -P blender/sets.py -- --set quarto [--res 3840] [--samples 48] [--preview]

Cada cenário gera:
  assets/sets/<set>.png         fundo (sem personagens)
  assets/sets/<set>_<layer>.png camadas extras com alfa (ex.: árvore da praça)
  assets/sets/<set>.json        âncoras projetadas em pixels (chão, teto, móveis...)
  blender/blend/<set>.blend     projeto editável

Convenção de mundo: X para a direita, Y para o fundo, Z para cima. O "plano do
palco" é Y=0, onde personagens 2D ficam em pé. A câmera fica em Y negativo.
"""
import bpy, bmesh, sys, os, json, math
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def arg(name, default=None):
    if name in argv:
        i = argv.index(name)
        return argv[i + 1] if i + 1 < len(argv) and not argv[i + 1].startswith("--") else True
    return default


SET = arg("--set", "quarto")
RES = int(arg("--res", 3200))
SAMPLES = int(arg("--samples", 48))
FILL = 450

# ---------------------------------------------------------------- paleta
def hexrgb(h, k=1.0):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    # sRGB -> linear
    c = [((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c]
    return (c[0] * k, c[1] * k, c[2] * k, 1)


PAL = {
    "coral": "#F08A78", "coral_soft": "#F4BFB2", "coral_deep": "#D9705F",
    "turq": "#3FB8AC", "turq_soft": "#B5E0DA", "turq_deep": "#2E8F87",
    "yellow": "#FFC94A", "cream": "#F6EEE2", "ceiling": "#F7F1E8",
    "wood": "#D8A27F", "wood_dark": "#B98163", "plum": "#321A38",
    "grey": "#C9C3C8", "sky": "#BFE2EC", "white": "#FBF8F3",
    "leaf": "#7CC2A0", "leaf_dark": "#4E9C7E", "asphalt": "#8C8592",
    "stone": "#D8CFC6", "night": "#2A2C55",
}

_mats = {}


def mat(color, rough=0.75, emit=0.0, name=None):
    key = (color, rough, emit)
    if key in _mats:
        return _mats[key]
    m = bpy.data.materials.new(name or f"m_{color}_{emit}")
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    rgba = hexrgb(PAL.get(color, color))
    b.inputs["Base Color"].default_value = rgba
    b.inputs["Roughness"].default_value = rough
    if emit > 0:
        b.inputs["Emission Color"].default_value = rgba
        b.inputs["Emission Strength"].default_value = emit
    _mats[key] = m
    return m


def link(ob, coll=None):
    (coll or bpy.context.scene.collection).objects.link(ob)
    return ob


def _finish(ob, color, bevel, rough=0.75, emit=0.0, coll=None, segs=4):
    link(ob, coll)
    if color:
        ob.data.materials.append(mat(color, rough, emit))
    if bevel:
        md = ob.modifiers.new("bev", "BEVEL")
        md.width = bevel
        md.segments = segs
        md.limit_method = "NONE"
    for p in ob.data.polygons:
        p.use_smooth = True
    return ob


def box(name, center, size, color, bevel=0.03, **kw):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= size[0]; v.co.y *= size[1]; v.co.z *= size[2]
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me)
    ob.location = center
    return _finish(ob, color, bevel, **kw)


def cyl(name, center, r, h, color, bevel=0.02, verts=48, axis="Z", r2=None, **kw):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=verts, radius1=r,
                          radius2=r if r2 is None else r2, depth=h)
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me)
    ob.location = center
    if axis == "X":
        ob.rotation_euler = (0, math.pi / 2, 0)
    elif axis == "Y":
        ob.rotation_euler = (math.pi / 2, 0, 0)
    return _finish(ob, color, bevel, **kw)


def sphere(name, center, r, color, scale=(1, 1, 1), **kw):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=40, v_segments=24, radius=r)
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me)
    ob.location = center
    ob.scale = scale
    return _finish(ob, color, 0, **kw)


def plane(name, center, size, color, rot=(0, 0, 0), **kw):
    return box(name, center, (size[0], size[1], 0.02), color, bevel=0, **kw) if rot == (0, 0, 0) else \
        _rot(box(name, center, (size[0], size[1], 0.02), color, bevel=0, **kw), rot)


def _rot(ob, rot):
    ob.rotation_euler = rot
    return ob


# ---------------------------------------------------------------- cena base
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _mats.clear()
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = SAMPLES
    # o Blender do Ubuntu vem sem OpenImageDenoise: sem denoise aqui, limpeza
    # feita depois com o filtro nlmeans do FFmpeg (ver tools/denoise_sets.sh)
    # Com o Blender oficial (pip install bpy) use --oidn: limpa o ruído sem embaçar.
    sc.cycles.use_denoising = bool(arg("--oidn"))
    if arg("--oidn"):
        sc.cycles.denoiser = "OPENIMAGEDENOISE"
        sc.cycles.denoising_input_passes = "RGB_ALBEDO_NORMAL"
        sc.cycles.denoising_prefilter = "ACCURATE"
    sc.cycles.sample_clamp_indirect = 3.0
    sc.cycles.blur_glossy = 1.0
    sc.cycles.max_bounces = 6
    sc.render.film_transparent = False
    try:
        sc.view_settings.view_transform = "AgX"
        sc.view_settings.look = "AgX - Medium Low Contrast"
    except Exception:
        try:
            sc.view_settings.view_transform = "Filmic"
            sc.view_settings.look = "Medium Low Contrast"
        except Exception:
            pass
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGBA"
    world = bpy.data.worlds.new("world")
    sc.world = world
    world.use_nodes = True
    return sc


def set_world(color, strength):
    bg = bpy.context.scene.world.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = hexrgb(PAL.get(color, color))
    bg.inputs["Strength"].default_value = strength


def camera(width_m=7.0, dist=6.0, height=1.35, res=None, tilt_deg=0.0, shift_y=0.0):
    sc = bpy.context.scene
    res = res or (RES, RES * 9 // 16)
    # luz de preenchimento atrás da câmera (invisível), mantém o fundo claro e com pouco contraste
    fill = area((0, -dist - 1, height + 1.2), (80, 0, 0), 7, FILL, "#FFF4EA")
    fill.visible_camera = False
    cam_data = bpy.data.cameras.new("cam")
    cam_data.sensor_fit = "HORIZONTAL"
    cam_data.sensor_width = 36
    cam_data.lens = 36 / 2 / (width_m / 2 / dist)
    cam_data.shift_y = shift_y
    cam = bpy.data.objects.new("cam", cam_data)
    cam.location = (0, -dist, height)
    cam.rotation_euler = (math.radians(90 + tilt_deg), 0, 0)
    link(cam)
    sc.camera = cam
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = 100
    return cam


def sun(rot_deg=(50, 0, -70), strength=3.0, color="#FFF1DE", angle=8):
    d = bpy.data.lights.new("sun", "SUN")
    d.energy = strength
    d.color = hexrgb(color)[:3]
    d.angle = math.radians(angle)
    ob = bpy.data.objects.new("sun", d)
    ob.rotation_euler = tuple(math.radians(a) for a in rot_deg)
    link(ob)
    return ob


def area(loc, rot_deg, size, energy, color="#FFFFFF"):
    d = bpy.data.lights.new("area", "AREA")
    d.energy = energy
    d.size = size
    d.color = hexrgb(color)[:3]
    ob = bpy.data.objects.new("area", d)
    ob.location = loc
    ob.rotation_euler = tuple(math.radians(a) for a in rot_deg)
    ob.visible_camera = False
    link(ob)
    return ob


def point(loc, energy, color="#FFD9A0", r=0.1):
    d = bpy.data.lights.new("pt", "POINT")
    d.energy = energy
    d.shadow_soft_size = r
    d.color = hexrgb(color)[:3]
    ob = bpy.data.objects.new("pt", d)
    ob.location = loc
    link(ob)
    return ob


# ---------------------------------------------------------------- âncoras
ANCHORS = {}


def anchor(name, xyz):
    ANCHORS[name] = xyz


def project_all(cam):
    sc = bpy.context.scene
    bpy.context.view_layer.update()
    W, H = sc.render.resolution_x, sc.render.resolution_y
    out = {}
    for k, p in ANCHORS.items():
        v = world_to_camera_view(sc, cam, Vector(p))
        out[k] = [round(v.x * W, 1), round((1 - v.y) * H, 1)]
    # escala: pixels por metro no plano do palco (Y=0), medida na vertical
    a = world_to_camera_view(sc, cam, Vector((0, 0, 0)))
    b = world_to_camera_view(sc, cam, Vector((0, 0, 1)))
    out["_px_per_m"] = round((b.y - a.y) * H, 2)
    out["_size"] = [W, H]
    return out


def px_per_m_at(cam, y):
    sc = bpy.context.scene
    H = sc.render.resolution_y
    a = world_to_camera_view(sc, cam, Vector((0, y, 0)))
    b = world_to_camera_view(sc, cam, Vector((0, y, 1)))
    return round((b.y - a.y) * H, 2)


# ---------------------------------------------------------------- objetos reutilizáveis
def window(cx, z, w, h, back_y, frame="white", glass="#DDF1F4", light=0.0):
    box("win_frame", (cx, back_y - 0.02, z), (w + 0.16, 0.08, h + 0.16), frame, 0.02)
    box("win_glass", (cx, back_y - 0.05, z), (w, 0.04, h), glass, 0.0, rough=0.2, emit=light)
    box("win_bar_v", (cx, back_y - 0.08, z), (0.05, 0.03, h), frame, 0.01)
    box("win_bar_h", (cx, back_y - 0.08, z), (w, 0.03, 0.05), frame, 0.01)
    box("win_sill", (cx, back_y - 0.12, z - h / 2 - 0.06), (w + 0.3, 0.2, 0.06), frame, 0.02)


def room(width=8.4, back=1.6, height=2.7, wall="turq_soft", floor="wood", ceil="ceiling", front=-7.0):
    hw = width / 2
    box("floor", (0, (back + front) / 2, -0.05), (width + 0.4, back - front, 0.1), floor, 0)
    box("ceiling", (0, (back + front) / 2, height + 0.05), (width + 0.4, back - front, 0.1), ceil, 0)
    box("wall_back", (0, back + 0.05, height / 2), (width + 0.4, 0.1, height + 0.2), wall, 0)
    box("wall_l", (-hw - 0.05, (back + front) / 2, height / 2), (0.1, back - front, height + 0.2), wall, 0)
    box("wall_r", (hw + 0.05, (back + front) / 2, height / 2), (0.1, back - front, height + 0.2), wall, 0)
    box("baseboard", (0, back - 0.02, 0.06), (width, 0.04, 0.12), "white", 0.01)
    box("crown", (0, back - 0.03, height - 0.05), (width, 0.06, 0.1), "white", 0.01)
    area((0, -1.5, 0.3), (180, 0, 0), 6, 350, "#FFF1E4")  # rebatimento para clarear o teto


def plant(x, y, s=1.0, pot="coral_soft"):
    cyl("pot", (x, y, 0.18 * s), 0.16 * s, 0.36 * s, pot, 0.02, r2=0.12 * s)
    for i, (dx, dz, r) in enumerate([(0, 0.55, 0.22), (-0.12, 0.45, 0.16), (0.13, 0.48, 0.17)]):
        sphere(f"leaf{i}", (x + dx * s, y, dz * s), r * s, "leaf")


def tree_round(x, y, s=1.0, trunk="wood_dark", leaf="leaf"):
    cyl("trunk", (x, y, 0.9 * s), 0.12 * s, 1.8 * s, trunk, 0.02)
    sphere("crown1", (x, y, 2.3 * s), 0.9 * s, leaf)
    sphere("crown2", (x - 0.55 * s, y + 0.1, 1.95 * s), 0.6 * s, leaf)
    sphere("crown3", (x + 0.6 * s, y + 0.1, 2.0 * s), 0.62 * s, leaf)


def person_silhouette(x, y, h, color, coll=None):
    cyl("body", (x, y, h * 0.36), h * 0.17, h * 0.62, color, 0.08, coll=coll, r2=h * 0.13)
    sphere("head", (x, y, h * 0.8), h * 0.13, color, coll=coll)


# ================================================================ CENÁRIOS
def set_quarto():
    sc = reset()
    set_world("#EAF3F3", 1.2)
    room(wall="#CDEAE5", floor="wood")
    window(-1.2, 1.65, 1.3, 1.1, 1.6, light=0.6)
    # cama à esquerda (frente rente ao palco)
    box("bed_frame", (-2.45, 0.35, 0.22), (2.0, 1.2, 0.44), "wood", 0.05)
    box("mattress", (-2.45, 0.35, 0.53), (1.9, 1.12, 0.2), "white", 0.08)
    box("blanket", (-2.25, 0.3, 0.66), (1.45, 1.16, 0.12), "coral_soft", 0.06)
    box("headboard", (-3.42, 0.35, 0.75), (0.1, 1.2, 1.1), "wood", 0.05)
    # mesinha de cabeceira (à direita da cama)
    box("nightstand", (-1.05, 0.5, 0.28), (0.55, 0.45, 0.56), "turq", 0.04)
    box("ns_drawer", (-1.05, 0.27, 0.32), (0.4, 0.02, 0.16), "turq_deep", 0.01)
    cyl("lamp_base", (-1.18, 0.55, 0.62), 0.07, 0.1, "cream", 0.01)
    cyl("lamp_shade", (-1.18, 0.55, 0.82), 0.14, 0.22, "yellow", 0.01, r2=0.1, emit=0.0)
    anchor("ns_top", (-0.95, 0.0, 0.56))
    # escrivaninha e porta à direita
    box("desk", (1.6, 1.25, 0.38), (1.3, 0.6, 0.06), "wood", 0.02)
    for dx in (-0.6, 0.6):
        box("desk_leg", (1.6 + dx, 1.25, 0.18), (0.05, 0.5, 0.36), "wood_dark", 0.01)
    box("door_frame", (3.3, 1.55, 1.07), (1.05, 0.08, 2.14), "white", 0.02)
    box("door", (3.3, 1.52, 1.03), (0.9, 0.06, 2.06), "coral_soft", 0.02)
    sphere("door_knob", (2.98, 1.47, 1.0), 0.04, "yellow")
    anchor("door", (3.3, 0.0, 0.0))
    # espaço do cartaz (cartaz é desenhado em 2D)
    box("cork", (1.6, 1.58, 1.55), (1.0, 0.03, 0.75), "#E9D5BF", 0.01)
    anchor("poster", (1.6, 1.5, 1.55))
    # tapete
    cyl("rug", (0.6, -0.3, 0.005), 1.1, 0.01, "coral_soft", 0.0, r2=1.1)
    # ventilador de teto (pás desenhadas em 2D para poder girar)
    cyl("fan_rod", (0.6, 0.0, 2.55), 0.025, 0.3, "white", 0.0)
    cyl("fan_hub", (0.6, 0.0, 2.38), 0.14, 0.12, "white", 0.02)
    anchor("fan", (0.6, 0.0, 2.38))
    plant(3.75, 0.9, 1.0)
    # lâmpada de teto suave
    area((0, 0, 2.6), (0, 0, 0), 2.0, 60, "#FFF6E8")
    sun((55, 0, -60), 2.2, "#FFEED8")
    area((-1.2, 3.0, 1.7), (90, 0, 180), 1.4, 120, "#FFF4E0")
    cam = camera()
    anchor("floor_l", (-3.5, 0, 0)); anchor("floor_r", (3.5, 0, 0))
    anchor("ceil_l", (-3.5, 0, 2.7)); anchor("ceil_r", (3.5, 0, 2.7))
    anchor("bed_top", (-2.3, 0.0, 0.72))
    return cam, {}


def set_cozinha():
    sc = reset()
    set_world("#F6ECE6", 1.2)
    room(wall="coral_soft", floor="#E9DCCB")
    window(1.4, 1.65, 1.2, 1.0, 1.6, light=0.6)
    # bancada ao fundo
    box("counter", (-1.6, 1.25, 0.45), (3.2, 0.62, 0.9), "turq", 0.03)
    box("counter_top", (-1.6, 1.22, 0.92), (3.3, 0.68, 0.05), "cream", 0.02)
    for i in range(4):
        box("cab_line", (-3.0 + i * 0.9, 0.93, 0.45), (0.02, 0.02, 0.8), "turq_deep", 0.0)
    box("upper_cab", (-1.9, 1.4, 2.0), (2.4, 0.38, 0.7), "turq", 0.03)
    box("toaster", (-0.6, 1.2, 1.06), (0.36, 0.22, 0.24), "coral", 0.05)
    anchor("toaster_slot", (-0.6, 1.2, 1.2))
    box("fridge", (3.2, 1.15, 0.95), (0.95, 0.75, 1.9), "white", 0.08)
    box("fridge_line", (3.2, 0.77, 1.2), (0.9, 0.02, 0.02), "grey", 0.0)
    # mesa no palco (frente)
    box("table_top", (0.0, 0.25, 0.76), (1.9, 1.0, 0.07), "wood", 0.03)
    for dx in (-0.85, 0.85):
        for dy in (-0.15, 0.65):
            box("table_leg", (dx, dy, 0.37), (0.07, 0.07, 0.74), "wood_dark", 0.01)
    anchor("table_top", (0.0, 0.0, 0.8))
    anchor("table_l", (-0.95, 0.0, 0.8)); anchor("table_r", (0.95, 0.0, 0.8))
    # cadeiras (laterais)
    for x, s in ((-1.35, 1), (1.35, -1)):
        box("chair_seat", (x, 0.3, 0.46), (0.5, 0.5, 0.05), "coral", 0.02)
        box("chair_back", (x - 0.23 * s, 0.3, 0.75), (0.05, 0.5, 0.6), "coral", 0.02)
        for dx in (-0.2, 0.2):
            box("chair_leg", (x + dx, 0.3, 0.22), (0.04, 0.4, 0.44), "wood_dark", 0.0)
    anchor("chair_l", (-1.35, 0.0, 0.48)); anchor("chair_r", (1.35, 0.0, 0.48))
    cyl("pendant_cord", (0, 0.2, 2.5), 0.01, 0.4, "plum", 0.0)
    cyl("pendant", (0, 0.2, 2.25), 0.25, 0.18, "yellow", 0.01, r2=0.06)
    area((0, 0, 2.6), (0, 0, 0), 2.5, 70, "#FFF6E8")
    sun((55, 0, -60), 2.0, "#FFEED8")
    area((1.4, 3.0, 1.7), (90, 0, 180), 1.4, 120, "#FFF4E0")
    cam = camera()
    anchor("ceil_l", (-3.5, 0, 2.7)); anchor("ceil_r", (3.5, 0, 2.7))
    return cam, {}


def set_sala():
    sc = reset()
    set_world("#EEF2EE", 1.2)
    room(wall="#CFE7E1", floor="wood")
    # porta de entrada à direita
    box("door_frame", (2.7, 1.55, 1.1), (1.15, 0.08, 2.2), "white", 0.02)
    box("door", (2.7, 1.52, 1.05), (1.0, 0.06, 2.1), "turq", 0.02)
    sphere("door_knob", (2.33, 1.46, 1.0), 0.045, "yellow")
    anchor("front_door", (2.7, 0.0, 0.0))
    # sofá à esquerda
    box("sofa_base", (-1.6, 0.9, 0.25), (2.4, 0.9, 0.42), "coral", 0.08)
    box("sofa_back", (-1.6, 1.3, 0.65), (2.4, 0.25, 0.65), "coral", 0.1)
    box("sofa_arm_l", (-2.8, 0.9, 0.48), (0.25, 0.9, 0.5), "coral", 0.1)
    box("sofa_arm_r", (-0.4, 0.9, 0.48), (0.25, 0.9, 0.5), "coral", 0.1)
    anchor("sofa_seat", (-1.6, 0.0, 0.5))
    # rack e TV
    box("rack", (0.9, 1.35, 0.25), (1.4, 0.4, 0.5), "wood", 0.03)
    box("tv", (0.9, 1.45, 0.95), (1.1, 0.06, 0.65), "#5B5367", 0.02)
    cyl("rug", (-0.6, 0.2, 0.005), 1.6, 0.01, "turq_soft", 0.0)
    plant(-3.6, 1.1, 1.2, pot="turq")
    box("frame1", (-1.6, 1.58, 1.75), (0.7, 0.03, 0.5), "#E3B9A6", 0.01)
    box("frame2", (-0.75, 1.58, 1.85), (0.4, 0.03, 0.4), "#B8D9D2", 0.01)
    box("lamp_pole", (-3.3, 0.6, 0.8), (0.04, 0.04, 1.6), "plum", 0.0)
    cyl("lamp_sh", (-3.3, 0.6, 1.65), 0.22, 0.3, "cream", 0.01, r2=0.16)
    area((0, 0, 2.6), (0, 0, 0), 2.5, 70, "#FFF6E8")
    sun((55, 0, -60), 2.0, "#FFEED8")
    cam = camera()
    anchor("ceil_l", (-3.5, 0, 2.7)); anchor("ceil_r", (3.5, 0, 2.7))
    return cam, {}


def _curtain(cx, z, w, h, y, cols, torn=False):
    """cortina listrada aberta, presa dos dois lados da janela"""
    n = 7
    for side in (-1, 1):
        for i in range(n):
            x = cx + side * (w / 2 + 0.16 - i * 0.075)
            hh = h * (1.0 - i * 0.045)
            if torn and side == 1:
                hh *= (0.95, 0.7, 0.9, 0.55, 0.8, 0.45, 0.6)[i]
            cyl("curt", (x, y + 0.02 * (i % 2), z + h / 2 - hh / 2), 0.042, hh, cols[i % 2], 0.0, verts=16)
    cyl("rod", (cx, y, z + h / 2 + 0.03), 0.022, w + 0.75, "#5A3B2A", 0.0, axis="X")


def casa(feliz):
    """Casa rústica de madeira do Roberto (EP02). feliz=False: noite, reboco caído, tábuas gastas, cortina
    rasgada. feliz=True: a mesma casa clara, com toalha xadrez, flores e lareira acesa.
    Garrafas, espelho e desenho são objetos 2D por cima."""
    sc = reset()
    W1, B = 8.4, 1.6
    set_world("#FFF0D2" if feliz else "#6E6F9E", 1.0 if feliz else 0.7)
    plaster = "#F6DDA6" if feliz else "#9C938F"
    wains = "#D79A5B" if feliz else "#6E4632"
    beam = "#8A5632" if feliz else "#47302A"
    tabua = ("#C98D57", "#BC804C", "#D39A64") if feliz else ("#6B4A3A", "#5E4033", "#775344")
    box("floor", (0, (B - 7.0) / 2, -0.06), (W1, B + 7.0, 0.08), tabua[1], 0)
    for i in range(13):       # tábuas do chão, de lado a lado
        y = B - 0.2 - i * 0.4
        for j in range(4):
            x0 = -W1 / 2 + (j + (0.5 if i % 2 else 0.0)) * 2.4
            box("tab", (x0 + 0.6, y, -0.01), (2.36, 0.375, 0.03), tabua[(i * 2 + j) % 3], 0.008)
    box("wall", (0, B + 0.05, 1.4), (W1, 0.1, 2.9), plaster, 0)
    for sx in (-1, 1):
        box("side", (sx * (W1 / 2 + 0.05), (B - 7.0) / 2, 1.4), (0.1, B + 7.0, 2.9), plaster, 0)
    box("ceil", (0, (B - 7.0) / 2, 2.76), (W1, B + 7.0, 0.1), "#B98153" if feliz else "#4A342C", 0)
    for x in (-3.0, -1.0, 1.0, 3.0):      # vigas do teto
        box("beam_c", (x, -1.5, 2.64), (0.2, 6.2, 0.18), beam, 0.03)
    # lambri de madeira na metade de baixo
    for i in range(28):
        x = -W1 / 2 + 0.15 + i * 0.3
        falta = (not feliz) and i in (9, 17)
        if not falta:
            box("lambri", (x, B - 0.02, 0.5), (0.285, 0.05, 1.0), wains, 0.012)
    box("rail", (0, B - 0.05, 1.02), (W1, 0.1, 0.09), beam, 0.02)
    for x in (-3.55, 1.72):               # colunas de madeira
        box("post", (x, B - 0.05, 1.35), (0.2, 0.14, 2.7), beam, 0.03)
    box("beam_t", (0, B - 0.07, 2.45), (W1, 0.16, 0.18), beam, 0.03)
    if not feliz:                         # reboco caído com tijolos à mostra
        for cx, cz, linhas in ((-2.35, 1.75, ((-1, 2), (-2, 3), (-2, 2), (-1, 1))), (3.75, 1.5, ((-1, 1), (-1, 2), (0, 1)))):
            for r, (a0, a1) in enumerate(linhas):
                for k in range(a0, a1):
                    box("brick", (cx + k * 0.2 + (0.1 if r % 2 else 0), B - 0.01, cz + r * 0.105), (0.185, 0.05, 0.09),
                        ("#9A5444", "#85463A", "#A8604C")[(k + r) % 3], 0.012)
    # janela com paisagem
    wx, wz = -0.75, 1.62
    box("sky", (wx, B - 0.005, wz), (1.15, 0.02, 0.85), "#A9DDF0" if feliz else "#27305F", 0, emit=0.9 if feliz else 0.35)
    sphere("hill1", (wx - 0.3, B - 0.03, wz - 0.32), 0.4, "#7CC27A" if feliz else "#2C4A50", scale=(1, 0.03, 0.36), emit=0.25 if feliz else 0)
    sphere("hill2", (wx + 0.32, B - 0.035, wz - 0.34), 0.36, "#5FAE72" if feliz else "#243E48", scale=(1, 0.03, 0.36), emit=0.25 if feliz else 0)
    if not feliz:
        for sx, sz in ((-0.35, 0.25), (0.1, 0.3), (0.38, 0.15), (-0.1, 0.08)):
            sphere("star", (wx + sx, B - 0.03, wz + sz), 0.012, "#FFF3C4", emit=6)
        sphere("moon", (wx + 0.3, B - 0.03, wz + 0.27), 0.07, "#FFF3C4", scale=(1, 0.2, 1), emit=3)
    box("under", (wx, B - 0.05, wz - 0.62 + 0.13), (1.4, 0.12, 0.08), beam, 0.015)
    box("w_t", (wx, B - 0.06, wz + 0.46), (1.3, 0.1, 0.08), beam, 0.015)
    for x in (-0.61, 0, 0.61):
        box("w_v", (wx + x, B - 0.045, wz), (0.07 if x else 0.045, 0.1, 0.95), beam, 0.012)
    box("w_h", (wx, B - 0.05, wz), (1.2, 0.08, 0.045), beam, 0.01)
    _curtain(wx, wz + 0.02, 1.3, 1.15, B - 0.16, ("#3E6FB5", "#FBF3E0") if feliz else ("#A65A3C", "#B9A58C"), torn=not feliz)
    # porta
    box("door_frame", (2.75, B - 0.04, 1.08), (1.2, 0.1, 2.16), beam, 0.02)
    for i in range(5):
        box("door", (2.75 - 0.4 + i * 0.2, B - 0.09, 1.02), (0.19, 0.06, 2.02), "#3F8A62" if feliz else "#33506B", 0.012)
    for z in (0.45, 1.6):
        box("hinge", (2.52, B - 0.13, z), (0.5, 0.02, 0.06), "#3A3038", 0.005)
    sphere("door_knob", (3.13, B - 0.16, 1.0), 0.05, "yellow")
    anchor("front_door", (2.75, 0, 0))
    # lareira de pedra à esquerda
    fx = -2.75
    box("fp", (fx, 1.35, 0.62), (1.25, 0.5, 1.24), "#B9A99A" if feliz else "#6F6668", 0.05)
    for i in range(14):
        box("fp_s", (fx - 0.5 + (i % 5) * 0.25, 1.09, 0.95 + (i // 5) * 0.13), (0.22, 0.03, 0.11),
            ("#CDBDAC", "#A8988B", "#BFAE9E")[i % 3] if feliz else ("#7D7374", "#5F5759", "#746A6B")[i % 3], 0.02)
    box("fp_hole", (fx, 1.09, 0.42), (0.72, 0.06, 0.62), "#2B1C1E", 0.05)
    box("mantel", (fx, 1.28, 1.29), (1.45, 0.66, 0.1), beam, 0.02)
    for a0 in (-0.14, 0.14):
        cyl("log", (fx + a0, 1.04, 0.17), 0.055, 0.42, "#5A3B2A", 0.01, axis="X")
    if feliz:
        for x, h, c0 in ((-0.13, 0.3, "#FF9A3C"), (0.02, 0.42, "#FF7A2F"), (0.15, 0.28, "#FFB84A"), (0.02, 0.24, "#FFE08A")):
            sphere("fire", (fx + x, 1.02 - (0.03 if h < 0.25 else 0), 0.22 + h / 2), h / 2, c0, scale=(0.42, 0.2, 1), emit=3)
        point((fx, 0.75, 0.5), 25, "#FFB066", 0.2)
    # mesa e bancos ao fundo, no meio (o palco fica livre na frente)
    tx, ty = 0.62, 0.95
    box("table", (tx, ty, 0.74), (1.75, 0.75, 0.07), "#A66B3E" if feliz else "#5E4033", 0.02)
    for sx in (-0.75, 0.75):
        for sy in (-0.28, 0.28):
            box("leg", (tx + sx, ty + sy, 0.36), (0.09, 0.09, 0.7), beam, 0.015)
    anchor("table_top", (tx, 0.95, 0.78)); anchor("table_front", (tx, ty - 0.375, 0.78))
    if feliz:
        n, q = 14, 1.79 / 14
        for i in range(n):                 # toalha xadrez: tampo e barra
            for j in range(6):
                m = (i % 2) + (j % 2)
                cc = ("#FBF6E8", "#9DB9DE", "#4F7FC0")[m]
                box("cl", (tx - 0.895 + q * (i + 0.5), ty - 0.385 + 0.1283 * (j + 0.5), 0.783), (q, 0.1283, 0.012), cc, 0)
            for j in range(2):
                box("cl2", (tx - 0.895 + q * (i + 0.5), ty - 0.392, 0.715 - 0.128 * j), (q, 0.012, 0.128), ("#FBF6E8", "#9DB9DE", "#4F7FC0")[(i % 2) + (j % 2)], 0)
        cyl("vase", (tx - 0.6, ty, 0.93), 0.085, 0.28, "#2F62A8", 0.02, r2=0.06)
        for k, (dx, dz, c0) in enumerate(((-0.13, 0.33, "#FFD34F"), (0.0, 0.42, "#FBF8F3"), (0.13, 0.34, "#F08AA0"), (-0.05, 0.25, "#F08A78"))):
            box("stem", (tx - 0.6 + dx / 2, ty, 1.05 + dz / 2), (0.014, 0.014, dz), "#4E9C5E", 0)
            for m in range(6):
                an = m * math.pi / 3
                sphere("pet", (tx - 0.6 + dx + 0.045 * math.cos(an), ty - 0.05, 1.07 + dz + 0.045 * math.sin(an)), 0.034, c0, scale=(1, 0.4, 1))
            sphere("mid", (tx - 0.6 + dx, ty - 0.075, 1.07 + dz), 0.03, "#E8A33C")
        for bx in (-0.1, 0.4):
            cyl("bowl", (tx + bx, ty - 0.12, 0.835), 0.07, 0.09, "#E8813A", 0.01, r2=0.125)
            cyl("soup", (tx + bx, ty - 0.12, 0.877), 0.108, 0.01, "#F6B04A", 0)
    # banco caído (antes) ou em pé (depois)
    if feliz:
        for bx in (-0.35, 0.45):
            cyl("stool", (tx + bx, 0.42, 0.42), 0.17, 0.05, "#B87B48", 0.015)
            for an in (0.6, 2.2, 3.8, 5.4):
                cyl("sl", (tx + bx + 0.11 * math.cos(an), 0.42 + 0.11 * math.sin(an), 0.2), 0.022, 0.4, beam, 0)
    else:
        cyl("stool", (tx + 1.0, 0.55, 0.17), 0.17, 0.05, "#6B4A3A", 0.015, axis="X")
        for dy, dz in ((-0.1, 0.07), (0.1, 0.07), (-0.1, 0.27), (0.1, 0.27)):
            cyl("sl", (tx + 1.2, 0.55 + dy, dz), 0.022, 0.4, beam, 0, axis="X")
    # poltrona velha do Roberto, onde ele acorda
    ax = -1.35
    cp, cd = ("#C9674F", "#B5563F") if feliz else ("#6D4B4E", "#5C3F43")
    box("arm_seat", (ax, 0.75, 0.28), (0.95, 0.75, 0.4), cp, 0.09)
    box("arm_back", (ax, 1.08, 0.72), (0.95, 0.24, 0.8), cp, 0.11)
    for sx in (-1, 1):
        box("arm_a", (ax + sx * 0.5, 0.75, 0.42), (0.2, 0.78, 0.55), cd, 0.09)
    anchor("sofa_seat", (ax, 0.0, 0.5))
    if not feliz:
        box("remendo", (ax + 0.22, 0.37, 0.3), (0.2, 0.02, 0.17), "#8A7350", 0.01)
    cyl("rug", (-0.2, 0.0, 0.012), 1.35, 0.012, "#D9705F" if feliz else "#5A4046", 0)
    cyl("rug2", (-0.2, 0.0, 0.016), 1.05, 0.012, "#F6E3B8" if feliz else "#6F5551", 0)
    anchor("mirror", (1.2, B, 1.6)); anchor("drawing", (0.45, B, 1.8)); anchor("window", (wx, B, wz))
    if feliz:
        area((0, 0, 2.5), (0, 0, 0), 2.6, 95, "#FFE6B8")
        area((-0.75, -2.6, 2.3), (62, 0, 0), 2.0, 45, "#FFF2D8")
        sun((52, 0, -50), 2.0, "#FFE2AE")
    else:
        area((0.4, -0.2, 2.5), (0, 0, 0), 1.6, 105, "#FFC98A")
        area((-3, -3.2, 2.3), (62, 0, -35), 2.0, 80, "#8D96E0")
    cam = camera()
    anchor("ceil_l", (-3.5, 0, 2.55)); anchor("ceil_r", (3.5, 0, 2.55))
    return cam, {}


def set_casa_antes():
    return casa(False)


def set_casa_depois():
    return casa(True)


def _casinha(x, y, w, h, wall, roof, door):
    """casinha da vila: reboco claro, vigas aparentes e telhado de duas águas"""
    box("ch", (x, y + 1.2, h / 2), (w, 2.4, h), wall, 0.02)
    b = "#7A4B30"
    for bx in (-w / 2 + 0.07, -w / 6, w / 6, w / 2 - 0.07):
        box("cv", (x + bx, y - 0.02, h / 2), (0.13, 0.08, h), b, 0.015)
    for bz in (0.12, h * 0.55, h - 0.06):
        box("chz", (x, y - 0.03, bz), (w, 0.08, 0.13), b, 0.015)
    rh = w * 0.5
    me = bpy.data.meshes.new("gable")
    v = [(-w / 2, 0, 0), (w / 2, 0, 0), (0, 0, rh), (-w / 2, 2.4, 0), (w / 2, 2.4, 0), (0, 2.4, rh)]
    me.from_pydata(v, [], [(0, 1, 2), (3, 5, 4), (0, 2, 5, 3), (1, 4, 5, 2), (0, 3, 4, 1)])
    ob = bpy.data.objects.new("gable", me); ob.location = (x, y, h); link(ob); ob.data.materials.append(mat(wall))
    L = math.hypot(w / 2 + 0.3, rh + 0.3 * rh / (w / 2)); an = math.atan2(rh, w / 2)
    for sx in (-1, 1):
        r = box("tel", (x + sx * (w / 4 + 0.08), y + 1.05, h + rh / 2 + 0.02), (L, 2.9, 0.13), roof, 0.03)
        r.rotation_euler = (0, sx * an, 0)
    dx = -w * 0.33 if door else 0
    if door:
        box("cd", (x + dx, y - 0.05, 0.85), (0.62, 0.06, 1.7), door, 0.03)
        sphere("cdk", (x + dx + 0.2, y - 0.1, 0.85), 0.035, "yellow")
    for wx in ((w * 0.02, w * 0.33) if door else (-w * 0.3, 0.0, w * 0.3)):
        box("cw", (x + wx, y - 0.05, h * 0.76 if not door else 1.15), (0.5, 0.05, 0.5), "#CFEAF2", 0.02, rough=0.3)
        box("cwv", (x + wx, y - 0.08, h * 0.76 if not door else 1.15), (0.04, 0.03, 0.5), "white", 0)
        box("cwf", (x + wx, y - 0.12, (h * 0.76 if not door else 1.15) - 0.3), (0.6, 0.16, 0.1), b, 0.02)
        for k in range(4):
            sphere("fl", (x + wx - 0.21 + k * 0.14, y - 0.15, (h * 0.76 if not door else 1.15) - 0.2), 0.055, ("#F08AA0", "#FFD34F")[k % 2])


def set_vila():
    """Vila (EP02): pracinha de pedra com casinhas de madeira, barraca e bandeirinhas."""
    sc = reset()
    set_world("#7CCBF5", 1.25)
    box("chao", (0, 5, -0.05), (40, 26, 0.1), "#C9B79C", 0)
    import random
    rnd = random.Random(5)
    for i in range(16):
        y = -2.6 + i * 0.52
        x = -9.0 + rnd.uniform(0, 0.6)
        while x < 9:
            w = rnd.uniform(0.55, 1.1)
            box("pedra", (x + w / 2, y, 0.0), (w - 0.06, 0.46, 0.06), rnd.choice(("#D9C9AE", "#CDBB9F", "#E1D2B8", "#C4B196")), 0.03)
            x += w
    _casinha(-3.6, 5.2, 3.6, 2.2, "#F3DDB0", "#B5563F", "#3F8A62")
    _casinha(0.6, 6.4, 3.4, 2.4, "#EFE3CB", "#8A5632", "#33668F")
    _casinha(4.6, 5.4, 3.4, 2.1, "#F1CFA6", "#A04A3A", "#8A3F38")
    # barraca de frutas
    bx, by = 2.75, 2.6
    box("bar", (bx, by, 0.45), (1.9, 0.7, 0.9), "#A66B3E", 0.03)
    for sx in (-0.88, 0.88):
        box("barp", (bx + sx, by - 0.3, 1.1), (0.07, 0.07, 2.2), "#7A4B30", 0.01)
    for k in range(8):
        r = box("toldo", (bx - 0.945 + k * 0.27, by - 0.25, 2.15), (0.27, 1.1, 0.05), ("#D9574A", "#FBF3E0")[k % 2], 0.01)
        r.rotation_euler = (math.radians(18), 0, 0)
    for k in range(7):
        for j in range(2):
            sphere("fruta", (bx - 0.75 + k * 0.25, by - 0.22 + j * 0.18, 0.97), 0.1, ("#F0903A", "#D9483F", "#7CC27A")[(k // 2) % 3])
    # bandeirinhas
    for k in range(27):
        t = k / 26
        x, z = -5.2 + t * 10.4, 3.35 - 0.55 * math.sin(t * math.pi)
        r = box("band", (x, 3.2, z - 0.1), (0.2, 0.02, 0.2), ("#D9574A", "#FFD34F", "#4F8FC0", "#6DB56F")[k % 4], 0)
        r.rotation_euler = (0, math.radians(45), 0)
    for x, y0, s0 in ((-6.4, 5.5, 1.05), (7.2, 5.5, 1.0), (-1.6, 9.5, 1.45), (2.8, 10.0, 1.4), (-8.2, 10, 1.6)):
        tree_round(x, y0, s0)
    for x in (-5.0, -4.6, -2.2, 1.9):
        sphere("arb", (x, 4.9, 0.22), 0.3, "leaf_dark", scale=(1, 0.8, 0.9))
    for x in range(-9, 10, 3):
        sphere("morro", (x, 24, -1.5), 5.2, "#8CC98A", scale=(1, 0.3, 1))
    for x, z, s0 in ((-5, 8.2, 1), (0.8, 9.2, 1.2), (6, 8.0, 0.9)):
        for dx, r in ((-0.9, 0.7), (0, 1.0), (0.95, 0.75)):
            sphere("nuv", (x * 1.6 + dx * s0, 26, z + 0.1), r * s0, "#FFFFFF", scale=(1, 0.4, 0.75), emit=0.5)
    sun((48, 0, -35), 3.2, "#FFE9C4")
    cam = camera(width_m=7.0, dist=6.0, height=1.4, shift_y=0.06)
    anchor("floor_l", (-3.5, 0, 0.03)); anchor("floor_r", (3.5, 0, 0.03))
    return cam, {}


def house(x, y, w, h, wall, roof, door=None, win=True, depth=3.0):
    box("house", (x, y + depth / 2, h / 2), (w, depth, h), wall, 0.04)
    box("roof", (x, y + depth / 2, h + 0.12), (w + 0.3, depth + 0.3, 0.24), roof, 0.05)
    if win:
        for wx in ((-w / 4, w / 4) if w > 3 else (0,)):
            if door is not None and abs(wx - door) < 0.6:
                continue
            box("hwin", (x + wx, y - 0.02, h * 0.62), (0.8, 0.06, 0.75), "#E4F3F4", 0.02, rough=0.3)
            box("hwin_f", (x + wx, y - 0.01, h * 0.62), (0.92, 0.04, 0.87), "white", 0.02)
    if door is not None:
        box("hdoor", (x + door, y - 0.02, 1.0), (0.95, 0.06, 2.0), "white", 0.02)
        box("hdoor_in", (x + door, y - 0.04, 0.98), (0.8, 0.04, 1.9), "turq_deep", 0.02)


def set_rua():
    sc = reset()
    set_world("sky", 1.0)
    # calçada (palco) e rua à frente
    box("sidewalk", (0, 0.6, 0.06), (30, 4.0, 0.12), "stone", 0.01)
    box("curb", (0, -1.4, 0.06), (30, 0.12, 0.14), "white", 0.01)
    box("street", (0, -6, -0.02), (30, 9.0, 0.04), "asphalt", 0)
    box("grass_far", (0, 30, -0.03), (80, 40, 0.04), "leaf", 0)
    # casa do Tião à direita, com marquise
    house(2.6, 2.6, 4.0, 3.0, "coral_soft", "coral_deep", door=-0.6)
    box("marquee", (2.0, 2.0, 2.35), (1.8, 1.2, 0.1), "white", 0.02)
    anchor("marquee_under", (2.0, 0.0, 2.3))
    anchor("house_door", (2.0, 0.0, 0.0))
    house(-2.8, 3.2, 4.4, 3.4, "turq_soft", "turq_deep", door=0.8)
    house(-8.0, 4.0, 4.4, 3.0, "cream", "coral_deep")
    house(7.8, 4.0, 4.4, 3.4, "#E8D7F0", "turq_deep")
    house(-3, 14, 6, 5, "coral_soft", "coral_deep")
    house(5, 16, 6, 6, "turq_soft", "turq_deep")
    tree_round(-0.4, 1.9, 1.1)
    # poste e lixeira
    cyl("lamp_post", (-4.2, 0.2, 1.7), 0.06, 3.4, "plum", 0.0)
    sphere("lamp_head", (-4.2, 0.2, 3.45), 0.18, "cream")
    cyl("bin", (-1.9, -0.6, 0.42), 0.26, 0.84, "turq", 0.03, r2=0.24)
    cyl("bin_lid", (-1.9, -0.6, 0.86), 0.28, 0.06, "turq_deep", 0.02)
    anchor("bin_top", (-1.9, 0.0, 0.88))
    sun((50, 0, -65), 3.2, "#FFF0DA")
    cam = camera(width_m=8.0, dist=7.0, height=1.4, res=(RES, int(RES * 1.1)), shift_y=0.12)
    anchor("floor_l", (-4, 0, 0.12)); anchor("floor_r", (4, 0, 0.12))
    return cam, {}


def xmas_tree(coll, lit=False, y=9.0, h=9.0):
    """Árvore de Natal de metal da praça (camada separada)."""
    base = 0.0
    cyl("xt_base", (0, y, 0.35), 0.9, 0.7, "plum", 0.05, coll=coll)
    tiers = 5
    for i in range(tiers):
        t0 = i / tiers
        r = 2.9 * (1 - t0) + 0.25
        hh = h / tiers * 1.35
        z = 0.7 + i * (h - 0.7) / tiers + hh / 2
        cyl(f"xt_tier{i}", (0, y, z), r, hh, "leaf_dark", 0.05, r2=r * 0.35, coll=coll)
        # luzinhas
        n = int(10 + 18 * (1 - t0))
        for k in range(n):
            a = 2 * math.pi * k / n + i * 0.4
            zz = z - hh * 0.35
            rr = r * 0.92
            col = ("yellow", "coral", "turq", "white")[k % 4]
            sphere("bulb", (math.cos(a) * rr, y + math.sin(a) * rr, zz), 0.09, col, coll=coll,
                   emit=(6.0 if lit else 0.0))
    top = 0.7 + h
    cyl("xt_spike", (0, y, top + 0.35), 0.05, 0.9, "grey", 0.0, coll=coll)
    anchor("tree_top", (0, y, top + 0.75))
    anchor("tree_base", (0, y, 0.0))
    anchor("tree_mid", (0, y, top * 0.5))
    if lit:
        point((0, y - 3, top * 0.5), 2500, "#FFD58A", 2.0)


def praca_common(night=False):
    box("pave", (0, 6, -0.02), (60, 30, 0.04), "stone" if not night else "#B9AEB8", 0)
    box("street_f", (0, -6, -0.03), (60, 10, 0.04), "asphalt", 0)
    for x in (-9, -4.5, 4.5, 9):
        tree_round(x, 6.5 + (x % 3), 1.2, leaf="leaf" if not night else "#3F6E6A")
    for x in (-6.5, 6.5):
        box("bench", (x, 3.0, 0.45), (1.6, 0.5, 0.1), "wood", 0.02)
        box("bench_back", (x, 3.22, 0.7), (1.6, 0.06, 0.4), "wood", 0.02)
    house(-12, 18, 7, 6, "coral_soft", "coral_deep")
    house(-3, 22, 6, 8, "turq_soft", "turq_deep")
    house(8, 20, 8, 6, "cream", "coral_deep")
    box("church", (3, 26, 5), (5, 4, 10), "white", 0.05)
    cyl("church_tower", (3, 26, 11.5), 0.9, 3, "white", 0.05, r2=0.1)
    cyl("coreto", (-8, 11, 1.4), 1.8, 0.3, "white", 0.05)


def set_praca_dia():
    sc = reset()
    set_world("sky", 1.0)
    praca_common(False)
    # base da barraca da Dona Cida (toldo é 2D)
    box("stall_table", (-1.6, 0.35, 0.45), (2.4, 0.9, 0.9), "wood", 0.03)
    box("stall_cloth", (-1.6, -0.12, 0.6), (2.45, 0.03, 0.55), "turq", 0.01)
    for dx in (-1.2, 1.2):
        cyl("stall_pole", (-1.6 + dx, 0.0, 1.15), 0.035, 2.3, "white", 0.0)
    anchor("stall_pole_l", (-2.8, 0.0, 2.3)); anchor("stall_pole_r", (-0.4, 0.0, 2.3))
    anchor("stall_table", (-1.6, 0.0, 0.92))
    for i, c in enumerate(("coral", "yellow", "leaf", "coral_deep")):
        box("crate", (-2.4 + i * 0.55, 0.3, 1.03), (0.48, 0.38, 0.22), "wood_dark", 0.02)
        for k in range(5):
            sphere("fruit", (-2.55 + i * 0.55 + (k % 3) * 0.13, 0.25 + (k // 3) * 0.12, 1.18), 0.075,
                   {"coral": "#F59A3E", "yellow": "#F4D35E", "leaf": "#9BC53D", "coral_deep": "#E4572E"}[c])
    # outras barracas ao fundo
    for x, c in ((3.0, "coral_soft"), (6.5, "turq_soft"), (-6.5, "coral_soft")):
        box("o_stall", (x, 4.5, 0.45), (2.0, 0.8, 0.9), "wood", 0.03)
        box("o_roof", (x, 4.5, 2.3), (2.3, 1.3, 0.08), c, 0.03)
        for dx in (-1.0, 1.0):
            cyl("o_pole", (x + dx, 4.0, 1.15), 0.03, 2.3, "white", 0.0)
    sun((48, 0, -65), 3.2, "#FFF0DA")
    cam = camera(width_m=8.0, dist=7.0, height=1.4, res=(RES, int(RES * 1.3)), shift_y=0.2)
    coll = bpy.data.collections.new("tree")
    bpy.context.scene.collection.children.link(coll)
    xmas_tree(coll, lit=False, y=11.0, h=8.0)
    anchor("floor_l", (-4, 0, 0)); anchor("floor_r", (4, 0, 0))
    return cam, {"tree": coll}


def set_praca_noite():
    global FILL
    FILL = 120
    sc = reset()
    set_world("night", 0.35)
    praca_common(True)
    # multidão (silhuetas suaves)
    import random
    random.seed(7)
    for row, y in enumerate((4.0, 5.5, 7.0)):
        for k in range(16):
            x = -10 + k * 1.3 + random.uniform(-0.3, 0.3) + row * 0.4
            if abs(x) < 3.4:
                continue
            h = random.uniform(1.4, 1.8)
            person_silhouette(x, y, h, random.choice(["#5B4A78", "#6A5584", "#4F4470"]))
    # varal de luzes
    for side in (-1, 1):
        for k in range(14):
            t = k / 13
            x = side * (3.5 + t * 7)
            z = 4.5 - math.sin(t * math.pi) * 0.6 + t * 1.0
            sphere("str_bulb", (x, 6.0, z), 0.08, ("yellow", "coral", "turq")[k % 3], emit=5.0)
    for x in (-5.5, 5.5):
        cyl("lamp_post", (x, 1.5, 1.8), 0.07, 3.6, "plum", 0.0)
        sphere("lamp_glow", (x, 1.5, 3.65), 0.22, "#FFE2A8", emit=8.0)
        point((x, 1.2, 3.4), 300, "#FFD9A0", 0.3)
    area((-6, -4, 6), (60, 0, -50), 6, 900, "#FFE0B8")
    area((6, -3, 5), (60, 0, 50), 6, 400, "#9FA8FF")
    # microfone/púlpito no palco
    box("podium", (2.6, 0.4, 0.55), (0.7, 0.5, 1.1), "coral_deep", 0.04)
    anchor("podium_top", (2.6, 0.0, 1.1))
    cam = camera(width_m=8.0, dist=7.0, height=1.4, res=(RES, int(RES * 1.3)), shift_y=0.2)
    coll = bpy.data.collections.new("tree")
    bpy.context.scene.collection.children.link(coll)
    xmas_tree(coll, lit=False, y=11.0, h=8.0)
    coll2 = bpy.data.collections.new("tree_lit")
    bpy.context.scene.collection.children.link(coll2)
    xmas_tree(coll2, lit=True, y=11.0, h=8.0)
    anchor("floor_l", (-4, 0, 0)); anchor("floor_r", (4, 0, 0))
    return cam, {"tree": coll, "tree_lit": coll2}


# ---------------------------------------------------------------- EP03: seis lugares
def _comodo(parede, faixa, piso, rodape="#FBF6EC", listras=None, B=1.6, W1=8.4):
    """quarto/sala claros: paredes, tábuas, rodapé e moldura; faixa = metade de baixo da parede"""
    reset()
    set_world("#FFF3E0", 1.0)
    box("floor", (0, (B - 7) / 2, -0.06), (W1, B + 7, 0.08), piso[1], 0)
    for i in range(13):
        for j in range(4):
            box("tab", (-W1 / 2 + (j + (0.5 if i % 2 else 0)) * 2.4 + 0.6, B - 0.2 - i * 0.4, -0.01), (2.37, 0.385, 0.03), piso[(i * 2 + j) % 3], 0.008)
    box("wall", (0, B + 0.05, 1.4), (W1, 0.1, 2.9), parede, 0)
    for sx in (-1, 1):
        box("side", (sx * (W1 / 2 + 0.05), (B - 7) / 2, 1.4), (0.1, B + 7, 2.9), parede, 0)
    box("ceil", (0, (B - 7) / 2, 2.76), (W1, B + 7, 0.1), "#FFF8EC", 0)
    if listras:
        for i in range(14):
            box("lis", (-W1 / 2 + 0.3 + i * 0.6, B - 0.004, 1.8), (0.3, 0.01, 1.9), listras, 0)
    if faixa:
        box("faixa", (0, B - 0.01, 0.45), (W1, 0.04, 0.9), faixa, 0)
        for i in range(11):
            box("alm", (-W1 / 2 + 0.42 + i * 0.76, B - 0.035, 0.48), (0.6, 0.03, 0.56), faixa, 0.03)
        box("moldura", (0, B - 0.03, 0.92), (W1, 0.07, 0.07), rodape, 0.015)
    box("rod", (0, B - 0.03, 0.08), (W1, 0.06, 0.16), rodape, 0.015)
    box("sanca", (0, B - 0.05, 2.58), (W1, 0.1, 0.12), rodape, 0.02)


def _janela(cx, cz, w, h, cortina, B=1.6, ceu="#9BD8F5", emit=0.9):
    y = B - 0.02
    box("ceu", (cx, y, cz), (w, 0.02, h), ceu, 0, emit=emit)
    for dx, r in ((-0.22, 0.42), (0.26, 0.36)):
        sphere("morro", (cx + dx * w, y - 0.02, cz - h * 0.42), r * w * 0.8, "#7CC97A", scale=(1, 0.03, 0.55), emit=0.25)
    for dx, r in ((-0.06, 0.05), (0.0, 0.075), (0.07, 0.055)):
        sphere("nuv", (cx + 0.18 * w + dx, y - 0.02, cz + h * 0.26), r, "#FFFFFF", scale=(1, 0.1, 0.7), emit=0.9)
    # tampa o que o morro passa para baixo do vidro
    box("peitoril", (cx, y - 0.05, cz - h / 2 - 0.05), (w + 0.24, 0.16, 0.1), "white", 0.02)
    box("jt", (cx, y - 0.03, cz + h / 2 + 0.03), (w + 0.14, 0.08, 0.08), "white", 0.015)
    for x in (-w / 2 - 0.03, 0, w / 2 + 0.03):
        box("jv", (cx + x, y - 0.03, cz), (0.08 if x else 0.045, 0.08, h), "white", 0.012)
    box("jh", (cx, y - 0.03, cz), (w, 0.07, 0.045), "white", 0.01)
    _curtain(cx, cz + 0.02, w + 0.2, h + 0.3, B - 0.16, cortina)


def _fim_comodo(luz="#FFF0D0"):
    area((0, 0, 2.5), (0, 0, 0), 2.6, 80, luz)
    area((-0.75, -2.6, 2.3), (62, 0, 0), 2.0, 40, "#FFF6E6")
    sun((52, 0, -50), 1.7, "#FFE9C0")
    cam = camera()
    anchor("floor_l", (-3.5, 0, -0.15)); anchor("floor_r", (3.5, 0, -0.15))
    anchor("ceil_l", (-3.5, 0, 2.55)); anchor("ceil_r", (3.5, 0, 2.55))
    return cam, {}


def _quadro(cx, cz, w, h, moldura, fundo, B=1.6):
    box("qm", (cx, B - 0.03, cz), (w, 0.05, h), moldura, 0.015)
    box("qf", (cx, B - 0.06, cz), (w - 0.1, 0.02, h - 0.1), fundo, 0)


def _livros(x0, z0, n, y, cores, seed=1):
    import random
    r = random.Random(seed); x = x0
    for i in range(n):
        w, h = r.uniform(0.04, 0.075), r.uniform(0.17, 0.26)
        box("livro", (x + w / 2, y, z0 + h / 2), (w, 0.16, h), cores[i % len(cores)], 0.006)
        x += w + 0.006
    return x


def _cama(cx, cabeceira, colcha, travesseiro, faixa):
    y = 0.95
    box("cama", (cx, y, 0.26), (2.1, 1.05, 0.28), cabeceira, 0.04)
    box("cabec", (cx - 1.05, y, 0.6), (0.12, 1.15, 1.15), cabeceira, 0.06)
    box("pes", (cx + 1.05, y, 0.42), (0.1, 1.1, 0.66), cabeceira, 0.05)
    box("colchao", (cx, y, 0.48), (1.98, 1.0, 0.22), "white", 0.08)
    box("colcha", (cx + 0.32, y, 0.52), (1.34, 1.06, 0.27), colcha, 0.09)
    for k in (-0.1, 0.35, 0.8):
        box("fx", (cx + k, y, 0.523), (0.13, 1.066, 0.275), faixa, 0.09)
    box("trav", (cx - 0.7, y - 0.05, 0.66), (0.42, 0.75, 0.18), travesseiro, 0.09)


def set_quarto_tiao():
    """Quarto do Tião: azul, com foguete, planetas e escrivaninha."""
    _comodo("#6FB7E8", "#3F7FC4", ("#D9A066", "#CC9158", "#E2AD74"))
    B = 1.6
    _cama(-2.75, "#C9763E", "#E2574C", "#FFD34F", "#FFD34F")
    _janela(-0.55, 1.65, 1.15, 0.95, ("#F08A3C", "#FFF3DC"))
    # planetas e estrelas pintados
    for x, z, r, c0 in ((-3.3, 2.05, 0.2, "#F08A3C"), (-2.45, 1.7, 0.13, "#7CC97A"), (-1.95, 2.2, 0.1, "#FFD34F")):
        sphere("plan", (x, B - 0.02, z), r, c0, scale=(1, 0.12, 1))
    an = cyl("anel", (-3.3, B - 0.03, 2.05), 0.33, 0.015, "#FFE3A0", 0); an.scale = (1, 0.18, 1); an.rotation_euler = (0.35, 0.35, 0)
    for x, z in ((-2.8, 2.3), (-2.9, 1.5), (-1.7, 1.75), (0.6, 2.25), (1.9, 2.3), (3.6, 1.95), (3.3, 2.35)):
        sphere("est", (x, B - 0.02, z), 0.035, "#FFF3B0", scale=(1, 0.2, 1), emit=1.2)
    # escrivaninha, luminária, globo e prateleira
    box("mesa", (1.65, 1.15, 0.78), (1.7, 0.7, 0.07), "#E8B878", 0.02)
    for x in (0.88, 2.42):
        box("pe", (x, 1.15, 0.38), (0.08, 0.62, 0.74), "#C9763E", 0.015)
    box("gav", (2.12, 1.1, 0.56), (0.52, 0.6, 0.36), "#F6D9A8", 0.02); sphere("pux", (2.12, 0.78, 0.56), 0.035, "#E2574C")
    cyl("gl_b", (1.1, 1.1, 0.84), 0.09, 0.04, "#8A5632", 0.01); cyl("gl_h", (1.1, 1.1, 0.9), 0.02, 0.1, "#8A5632", 0)
    sphere("globo", (1.1, 1.1, 1.07), 0.15, "#3E8FD0"); sphere("terra", (1.06, 1.06, 1.1), 0.125, "#6DB56F", scale=(0.9, 1, 0.8))
    cyl("lu_b", (2.2, 1.2, 0.83), 0.1, 0.03, "#E2574C", 0.01); cyl("lu_h", (2.2, 1.2, 1.0), 0.016, 0.34, "#E2574C", 0)
    cyl("lu_c", (2.2, 1.15, 1.22), 0.17, 0.17, "#E2574C", 0.01, r2=0.08); point((2.2, 1.0, 1.1), 8, "#FFD9A0")
    _livros(1.4, 0.815, 6, 1.25, ("#E2574C", "#3FB8AC", "#FFD34F", "#A78BD0"), 3)
    box("prat", (1.65, B - 0.16, 1.72), (1.6, 0.3, 0.05), "#C9763E", 0.01)
    # foguete, bola e blocos
    cyl("fog", (1.2, 1.42, 1.93), 0.075, 0.26, "#FBF8F3", 0.01); cyl("fogp", (1.2, 1.42, 2.14), 0.075, 0.16, "#E2574C", 0, r2=0.0)
    sphere("fogj", (1.2, 1.34, 1.97), 0.035, "#3E8FD0"); box("foga", (1.2, 1.42, 1.8), (0.26, 0.03, 0.1), "#E2574C", 0.01)
    for k, c0 in enumerate(("#FFD34F", "#7CC97A", "#F08AA0")):
        box("blo", (1.65 + (k % 2) * 0.16, 1.4, 1.83 + (k // 2) * 0.15), (0.15, 0.15, 0.15), c0, 0.02)
    sphere("bol", (2.2, 1.4, 1.85), 0.11, "#F08A3C")
    _quadro(3.35, 1.55, 0.75, 0.95, "#FFD34F", "#27427A")
    sphere("lua", (3.4, B - 0.08, 1.68), 0.16, "#FFF3C4", scale=(1, 0.1, 1), emit=0.4)
    box("banq", (1.55, 0.6, 0.45), (0.45, 0.4, 0.07), "#3FB8AC", 0.03)
    for dx in (-0.16, 0.16):
        box("bp", (1.55 + dx, 0.6, 0.2), (0.06, 0.32, 0.42), "#2E8F87", 0.01)
    cyl("tap", (0, 0, 0.012), 1.35, 0.012, "#27427A", 0); cyl("tap2", (0, 0, 0.017), 1.12, 0.012, "#FFD34F", 0); cyl("tap3", (0, 0, 0.022), 0.9, 0.012, "#5B93D6", 0)
    plant(3.45, 1.0, 1.0, "#E2574C")
    return _fim_comodo()


def set_quarto_bia():
    """Quarto da Bia: lilás e rosa, varal de luzes, penteadeira e estante."""
    _comodo("#E9B4DC", "#B98AD6", ("#E3B58C", "#D9A67A", "#EBC29C"), listras="#F2C8E6")
    B = 1.6
    _cama(2.65, "#FBF6EC", "#7E63C4", "#F7A8C4", "#F7A8C4")
    _janela(0.35, 1.65, 1.15, 0.95, ("#8E6BD0", "#FBEFFA"))
    for k in range(17):                 # varal de luzes
        t = k / 16
        x, z = -3.9 + t * 7.8, 2.42 - 0.2 * abs(math.sin(t * math.pi * 3))
        sphere("lz", (x, B - 0.12, z), 0.045, ("#FFD34F", "#FF9EC0", "#8FE0D6")[k % 3], emit=4)
    # penteadeira com espelho redondo
    box("pent", (-1.35, 1.2, 0.74), (1.3, 0.55, 0.07), "#FBF6EC", 0.02)
    for x in (-1.92, -0.78):
        box("pp", (x, 1.2, 0.36), (0.07, 0.5, 0.7), "#F0DDE8", 0.015)
    box("pg", (-1.35, 1.0, 0.62), (0.9, 0.2, 0.16), "#F7A8C4", 0.02); sphere("pk", (-1.35, 0.87, 0.62), 0.03, "#FFD34F")
    cyl("em", (-1.35, B - 0.06, 1.38), 0.42, 0.06, "#FFD34F", 0.015, axis="Y"); cyl("ev", (-1.35, B - 0.1, 1.38), 0.35, 0.02, "#D6ECF7", 0, axis="Y", rough=0.25)
    for x, h, c0 in ((-1.75, 0.16, "#7E63C4"), (-1.62, 0.11, "#F08A78"), (-1.0, 0.14, "#3FB8AC")):
        cyl("fr", (x, 1.15, 0.78 + h / 2), 0.045, h, c0, 0.01)
    cyl("puf", (-1.35, 0.55, 0.22), 0.26, 0.4, "#F08AB0", 0.06)
    # estante
    box("est", (-3.15, 1.35, 1.0), (1.05, 0.42, 1.95), "#FBF6EC", 0.02)
    for k in range(4):
        z = 0.12 + k * 0.47
        box("nicho", (-3.15, 1.13, z + 0.2), (0.93, 0.03, 0.4), "#C9A3DE", 0)
        if k != 2:
            _livros(-3.58, z + 0.01, 7 if k % 2 else 11, 1.06, ("#7E63C4", "#F08AB0", "#FFD34F", "#3FB8AC", "#F08A78"), 10 + k)
    sphere("urso", (-3.25, 1.05, 1.2), 0.11, "#C98D57"); sphere("ursoc", (-3.25, 1.04, 1.35), 0.085, "#C98D57")
    for sx in (-0.06, 0.06):
        sphere("urel", (-3.25 + sx, 1.04, 1.43), 0.03, "#A66B3E")
    plant(-2.85, 1.05, 0.0001)
    for x, z, w, h, c0 in ((1.75, 1.85, 0.5, 0.6, "#8FE0D6"), (2.45, 1.7, 0.65, 0.5, "#FFE3A0"), (3.2, 1.9, 0.5, 0.65, "#F7A8C4")):
        _quadro(x, z, w, h, "#FBF6EC", c0); sphere("cq", (x, B - 0.08, z), 0.11, "#E2574C", scale=(1, 0.1, 1))
    cyl("tap", (-0.2, 0, 0.012), 1.35, 0.012, "#F08AB0", 0); cyl("tap2", (-0.2, 0, 0.017), 1.1, 0.012, "#FBEFFA", 0)
    return _fim_comodo("#FFE9F0")


def set_sala_cida():
    """Sala da Dona Cida: amarela e verde, sofá florido, relógio de pêndulo e televisão antiga."""
    _comodo("#F7CF6B", "#3F9A78", ("#B9703F", "#AC6336", "#C67C49"), listras="#FADB87")
    B = 1.6
    # sofá
    sx0 = -0.75
    box("sofa", (sx0, 0.95, 0.32), (2.1, 0.8, 0.4), "#D9574A", 0.09); box("sofe", (sx0, 1.32, 0.75), (2.1, 0.24, 0.8), "#D9574A", 0.12)
    for s_ in (-1, 1):
        box("sofb", (sx0 + s_ * 1.08, 0.95, 0.46), (0.24, 0.84, 0.62), "#B8443A", 0.1)
        box("alma", (sx0 + s_ * 0.6, 1.02, 0.72), (0.4, 0.16, 0.38), ("#FFE3A0", "#8FD0B4")[s_ > 0], 0.08)
    for k in range(9):
        sphere("flor", (sx0 - 0.85 + k * 0.21, 1.19, 0.98 + 0.09 * (k % 2)), 0.045, ("#FFE3A0", "#FBF8F3")[k % 2], scale=(1, 0.3, 1))
    # relógio de pêndulo
    gx = 1.25
    box("rel", (gx, 1.35, 1.0), (0.56, 0.4, 2.0), "#7A4526", 0.03); box("rel_b", (gx, 1.33, 0.12), (0.68, 0.46, 0.24), "#5E331B", 0.03)
    box("rel_t", (gx, 1.33, 2.02), (0.7, 0.48, 0.12), "#5E331B", 0.03)
    box("rel_v", (gx, 1.14, 0.88), (0.36, 0.03, 0.98), "#F4DFAE", 0.02)
    cyl("face", (gx, 1.13, 1.66), 0.22, 0.05, "#FFD34F", 0.01, axis="Y"); cyl("face2", (gx, 1.095, 1.66), 0.18, 0.02, "#FFFDF5", 0, axis="Y")
    r = box("pt1", (gx + 0.03, 1.075, 1.7), (0.022, 0.012, 0.13), "plum", 0); r.rotation_euler = (0, 0.5, 0)
    r = box("pt2", (gx - 0.05, 1.075, 1.68), (0.022, 0.012, 0.1), "plum", 0); r.rotation_euler = (0, -1.0, 0)
    box("pend", (gx, 1.1, 0.98), (0.022, 0.012, 0.66), "#B98A2E", 0); cyl("pendc", (gx, 1.09, 0.64), 0.09, 0.02, "#FFC94A", 0, axis="Y")
    # janela, quadros, cristaleira e tv
    _janela(-2.75, 1.65, 1.05, 0.95, ("#3F9A78", "#FFF6DC"))
    for x, z, w, h, c0 in ((-1.35, 1.8, 0.6, 0.46, "#8FD0E8"), (-0.6, 1.95, 0.46, 0.56, "#F4B0A0"), (0.1, 1.8, 0.56, 0.46, "#B5DDB0")):
        _quadro(x, z, w, h, "#7A4526", c0); sphere("cq", (x, B - 0.08, z - 0.03), 0.1, "#FBF8F3", scale=(1, 0.1, 1.1))
    box("comoda", (2.85, 1.15, 0.42), (1.4, 0.6, 0.8), "#8A5230", 0.03)
    for i in range(2):
        for j in range(2):
            box("cg", (2.52 + i * 0.66, 0.84, 0.25 + j * 0.36), (0.6, 0.03, 0.3), "#A86A40", 0.02); sphere("cgk", (2.52 + i * 0.66, 0.8, 0.25 + j * 0.36), 0.03, "#FFD34F")
    box("tv", (2.7, 1.15, 1.14), (0.85, 0.5, 0.6), "#C9763E", 0.05); box("tvs", (2.6, 0.89, 1.15), (0.55, 0.03, 0.44), "#5B7C84", 0.05)
    for k in range(2):
        cyl("tvb", (3.02, 0.88, 1.26 - k * 0.16), 0.035, 0.03, "#FBF6EC", 0.005, axis="Y")
    for a in (-0.4, 0.4):
        r = cyl("ant", (2.7 + a * 0.4, 1.15, 1.6), 0.01, 0.4, "#5B5367", 0); r.rotation_euler = (0, a, 0)
    cyl("vaso", (3.35, 1.1, 0.93), 0.09, 0.22, "#3E8FD0", 0.02, r2=0.06)
    for k, (dx, dz) in enumerate(((-0.1, 0.24), (0.02, 0.33), (0.13, 0.22))):
        cyl("cau", (3.35 + dx / 2, 1.1, 1.04 + dz / 2), 0.008, dz, "#4E9C5E", 0); sphere("fl", (3.35 + dx, 1.06, 1.04 + dz), 0.07, ("#E2574C", "#FFD34F", "#F08AA0")[k])
    plant(-3.65, 0.95, 1.1, "#D9574A")
    cyl("tap", (-0.4, 0, 0.012), 1.5, 0.012, "#B8443A", 0); cyl("tap2", (-0.4, 0, 0.017), 1.28, 0.012, "#F6E3B8", 0); cyl("tap3", (-0.4, 0, 0.022), 0.95, 0.012, "#3F9A78", 0)
    return _fim_comodo("#FFE6B0")


def set_escola():
    """Sala de aula: lousa verde, carteiras ao fundo, relógio de parede e desenhos."""
    _comodo("#BFE3D0", "#F0A85A", ("#E0B784", "#D6AA74", "#E8C294"))
    B = 1.6
    box("lm", (-0.1, B - 0.03, 1.72), (3.0, 0.06, 1.2), "#A66B3E", 0.02); box("lousa", (-0.1, B - 0.07, 1.72), (2.84, 0.03, 1.04), "#2F7358", 0)
    box("cal", (-0.1, B - 0.12, 1.09), (3.0, 0.14, 0.05), "#A66B3E", 0.01)
    for x, c0 in ((-0.6, "#FFFFFF"), (-0.45, "#FFD34F"), (0.5, "#F7A8C4")):
        box("giz", (x, B - 0.13, 1.125), (0.1, 0.03, 0.03), c0, 0.006)
    for z, w, x in ((2.02, 1.2, -0.7), (1.85, 0.8, -0.9)):
        box("risc", (x, B - 0.09, z), (w, 0.01, 0.022), "#EAF5EE", 0)
    sphere("sol", (0.85, B - 0.09, 1.85), 0.14, "#FFE08A", scale=(1, 0.05, 1))
    for k in range(8):
        a = k * math.pi / 4
        r = box("rai", (0.85 + 0.23 * math.cos(a), B - 0.09, 1.85 + 0.23 * math.sin(a)), (0.09, 0.01, 0.02), "#FFE08A", 0); r.rotation_euler = (0, -a, 0)
    # relógio de parede
    cyl("rp", (1.85, B - 0.05, 2.12), 0.24, 0.07, "#E2574C", 0.015, axis="Y"); cyl("rp2", (1.85, B - 0.1, 2.12), 0.19, 0.02, "#FFFDF5", 0, axis="Y")
    box("rpa", (1.85, B - 0.12, 2.18), (0.02, 0.01, 0.12), "plum", 0); box("rpb", (1.9, B - 0.12, 2.12), (0.1, 0.01, 0.02), "plum", 0)
    _janela(-2.85, 1.7, 1.15, 0.95, ("#5B93D6", "#FBF6EC"))
    # mural de desenhos
    box("mur", (3.1, B - 0.03, 1.55), (1.3, 0.05, 0.95), "#C98D57", 0.015)
    for k, c0 in enumerate(("#FFF6DC", "#BFE8F5", "#FBD3DF", "#DDF0C8", "#FFE3A0", "#FBF8F3")):
        x, z = 2.7 + (k % 3) * 0.4, 1.76 - (k // 3) * 0.42
        box("des", (x, B - 0.07, z), (0.32, 0.01, 0.34), c0, 0); sphere("desb", (x, B - 0.08, z), 0.07, ("#E2574C", "#FFD34F", "#3E8FD0")[k % 3], scale=(1, 0.1, 1))
    # carteiras
    for i, x in enumerate((-2.9, -1.45, 0.0, 1.45, 2.9)):
        box("cm", (x, 0.85, 0.66), (0.85, 0.5, 0.05), "#F4C98A", 0.02)
        for sx in (-0.36, 0.36):
            box("cpe", (x + sx, 0.85, 0.32), (0.045, 0.42, 0.64), "#5B93D6", 0.01)
        box("cad", (x, 1.28, 0.62), (0.44, 0.05, 0.36), ("#E2574C", "#3FB8AC", "#FFD34F")[i % 3], 0.04)
        box("cade", (x - 0.12, 0.8, 0.7), (0.24, 0.18, 0.02), ("#3E8FD0", "#F08A78", "#7CC97A")[i % 3], 0.004)
        r = cyl("lap", (x + 0.16, 0.78, 0.7), 0.012, 0.18, "#FFC94A", 0, axis="X")
    return _fim_comodo("#FFF4DC")


def _ceu_aberto(ceu, forca=1.25, nuvens="#FFFFFF"):
    reset()
    set_world(ceu, forca)
    for x, z, s0 in ((-7, 8.2, 1), (1.4, 9.4, 1.2), (9, 8.0, 0.9)):
        for dx, r in ((-0.9, 0.7), (0, 1.0), (0.95, 0.75)):
            sphere("nuv", (x + dx * s0, 26, z + 0.1), r * s0, nuvens, scale=(1, 0.4, 0.75), emit=0.5)


def _banco_praca(x, y, cor="#A66B3E"):
    for k in range(3):
        box("bpa", (x, y - 0.18 + k * 0.17, 0.46), (1.5, 0.14, 0.05), cor, 0.015)
        box("bpe", (x, y + 0.27, 0.62 + k * 0.16), (1.5, 0.05, 0.13), cor, 0.015)
    for sx in (-0.6, 0.6):
        box("bpp", (x + sx, y, 0.22), (0.07, 0.5, 0.44), "#3A3F58", 0.015)


def set_praca_fonte():
    """Praça da fonte no fim da tarde: céu rosado, igreja, árvores, bancos e lampiões."""
    _ceu_aberto("#FFB08A", 1.15, "#FFE3D0")
    box("chao", (0, 5, -0.05), (40, 26, 0.1), "#D9A985", 0)
    for i in range(12):                  # piso em xadrez de pedra
        for j in range(22):
            box("lj", (-9.4 + j * 0.88 + (0.44 if i % 2 else 0), -2.8 + i * 0.75, 0.0), (0.84, 0.71, 0.05), ("#E8C4A2", "#DDB490", "#F0D0B0")[(i + 2 * j) % 3], 0.02)
    box("grama", (0, 10.3, 0.02), (40, 8, 0.12), "#86B96A", 0.03)
    # igreja e casas
    box("ig", (3.4, 10.5, 2.0), (3.6, 3, 4.0), "#FBEBD0", 0.03); box("tor", (3.4, 9.35, 3.1), (1.3, 1.2, 6.2), "#FBEBD0", 0.03)
    cyl("tort", (3.4, 9.35, 6.9), 1.05, 1.5, "#C9574A", 0, verts=4, r2=0.0).rotation_euler = (0, 0, math.pi / 4)
    box("igp", (3.4, 8.7, 0.95), (0.8, 0.1, 1.9), "#8A4A2E", 0.03); cyl("igj", (3.4, 8.72, 4.7), 0.36, 0.06, "#FFFDF5", 0.01, axis="Y")
    box("igm", (3.4, 8.67, 4.8), (0.05, 0.02, 0.24), "plum", 0); box("igm2", (3.5, 8.67, 4.7), (0.2, 0.02, 0.05), "plum", 0)
    _casinha(-4.4, 8.4, 3.6, 2.3, "#F7D9A8", "#C9574A", "#3E8F87"); _casinha(-0.6, 9.4, 3.2, 2.2, "#F3C4B0", "#8A5632", "#3E6FB5")
    # fonte
    fx, fy = 0.0, 3.3
    cyl("f1", (fx, fy, 0.22), 1.45, 0.44, "#E9DCCB", 0.05); cyl("fa", (fx, fy, 0.43), 1.27, 0.05, "#4FB7DC", 0, rough=0.2)
    cyl("f2", (fx, fy, 0.75), 0.17, 0.9, "#E9DCCB", 0.03); cyl("f3", (fx, fy, 1.2), 0.3, 0.18, "#E9DCCB", 0.03, r2=0.72)
    cyl("fa2", (fx, fy, 1.3), 0.62, 0.03, "#4FB7DC", 0, rough=0.2); cyl("f4", (fx, fy, 1.5), 0.08, 0.45, "#E9DCCB", 0.02)
    sphere("f5", (fx, fy, 1.8), 0.15, "#FFC94A")
    for k in range(10):
        a = k * math.pi / 5
        for q in range(5):
            u = q / 4
            sphere("got", (fx + (0.66 + 0.3 * u) * math.cos(a), fy + (0.66 + 0.3 * u) * math.sin(a), 1.32 - 0.85 * u * u), 0.055, "#A9E2F5", scale=(0.7, 0.7, 1.5), emit=0.2)
    for x in (-2.75, 2.75):
        _banco_praca(x, 2.7)
    for x in (-4.0, 4.0):
        cyl("lp", (x, 2.9, 1.45), 0.05, 2.9, "#3A3F58", 0); sphere("lg", (x, 2.9, 3.0), 0.2, "#FFE9B0", emit=5); cyl("lt", (x, 2.9, 3.22), 0.2, 0.12, "#3A3F58", 0.01, r2=0.05)
    for x, y, s0 in ((-6.6, 5.6, 1.15), (6.9, 5.4, 1.15), (0.9, 13, 1.7), (-8.4, 10, 1.6), (8.0, 11, 1.7)):
        tree_round(x, y, s0, leaf="#7DB765")
    import random
    r = random.Random(4)
    for x0 in (-2.3, 2.3):              # canteiros
        box("cant", (x0 * 1.9, 4.6, 0.12), (2.2, 0.8, 0.26), "#B5714A", 0.03)
        for k in range(16):
            sphere("fl", (x0 * 1.9 - 1.0 + k * 0.13, 4.35 + r.uniform(0, 0.4), 0.33 + r.uniform(0, 0.1)), 0.08, ("#E2574C", "#FFD34F", "#F7A8C4", "#6DB56F")[k % 4])
    sun((58, 0, 48), 3.0, "#FFC48A")
    cam = camera(width_m=7.0, dist=6.0, height=1.4, shift_y=0.06)
    anchor("floor_l", (-3.5, 0, 0.03)); anchor("floor_r", (3.5, 0, 0.03))
    return cam, {}


def set_parquinho():
    """Parquinho: grama, escorregador, balanço e gangorra."""
    _ceu_aberto("#6FC6F5", 1.25)
    box("chao", (0, 5, -0.05), (40, 26, 0.1), "#86CC6C", 0)
    box("areia", (0, 2.4, 0.0), (9.4, 3.4, 0.05), "#F3D79A", 0.02)
    for k in range(20):
        cyl("tora", (-4.75 + k * 0.5, 0.72, 0.05), 0.09, 0.48, "#B5714A", 0.02, axis="X")
    # escorregador
    ex = -2.5
    for sx in (-0.36, 0.36):
        for sy in (0, 0.8):
            box("epo", (ex + sx - 0.5, 2.6 + sy, 1.1), (0.1, 0.1, 2.2), "#3E8FD0", 0.02)
    box("epl", (ex - 0.5, 3.0, 1.35), (0.9, 0.95, 0.08), "#FFD34F", 0.02)
    cyl("etel", (ex - 0.5, 3.0, 2.5), 0.9, 0.7, "#E2574C", 0, verts=4, r2=0.0).rotation_euler = (0, 0, math.pi / 4)
    for k in range(5):
        box("deg", (ex - 0.5, 2.55, 0.22 + k * 0.24), (0.66, 0.07, 0.06), "#FFD34F", 0.01)
    L = math.hypot(1.75, 1.2); a = math.atan2(1.2, 1.75)
    r = box("esc", (ex + 0.85, 3.0, 0.75), (L, 0.62, 0.06), "#E2574C", 0.02); r.rotation_euler = (0, a, 0)
    for sy in (-0.32, 0.32):
        r = box("escb", (ex + 0.85, 3.0 + sy, 0.84), (L, 0.06, 0.2), "#FF8A5C", 0.02); r.rotation_euler = (0, a, 0)
    # balanço
    bx = 2.3
    cyl("btr", (bx, 3.0, 2.3), 0.07, 2.7, "#E2574C", 0.01, axis="X")
    for sx in (-1.3, 1.3):
        for q in (-1, 1):
            r = cyl("bpe", (bx + sx, 3.0 + q * 0.42, 1.13), 0.06, 2.42, "#3E8FD0", 0); r.rotation_euler = (-q * 0.36 * -1, 0, 0)
    for dx, c0 in ((-0.6, "#FFD34F"), (0.6, "#7E63C4")):
        for q in (-0.2, 0.2):
            cyl("cor", (bx + dx + q, 3.0, 1.42), 0.014, 1.75, "#5B5367", 0)
        box("ass", (bx + dx, 3.0, 0.54), (0.5, 0.26, 0.06), c0, 0.02)
    # gangorra
    r = box("gan", (0.05, 2.1, 0.45), (2.1, 0.24, 0.08), "#3FB8AC", 0.03); r.rotation_euler = (0, 0.2, 0)
    cyl("ganb", (0.05, 2.1, 0.2), 0.24, 0.44, "#FFD34F", 0.01, r2=0.07)
    # cerca, árvores, morros e casinhas
    for k in range(36):
        x = -10.5 + k * 0.6
        box("cer", (x, 6.2, 0.45), (0.2, 0.06, 0.9), "#FBF8F3", 0.03)
    for z in (0.3, 0.65):
        box("cerh", (0, 6.25, z), (21, 0.05, 0.09), "#FBF8F3", 0.01)
    for x, y, s0 in ((-6.3, 5.0, 1.2), (6.5, 5.0, 1.15), (-3.0, 9.0, 1.4), (0.5, 9.8, 1.6), (4.2, 9.2, 1.4), (-8.4, 9.5, 1.6), (8.6, 9.8, 1.6)):
        tree_round(x, y, s0, leaf=("#6DBB7E", "#8CCB6A")[int(abs(x)) % 2])
    for x in range(-12, 13, 4):
        sphere("morro", (x, 24, -1.5), 5.4, "#9AD489", scale=(1, 0.3, 1))
    import random
    r = random.Random(8)
    for k in range(40):
        x, y = r.uniform(-7, 7), r.choice((r.uniform(-1.6, 0.3), r.uniform(4.6, 5.8)))
        sphere("flr", (x, y, 0.04), 0.045, r.choice(("#FFFFFF", "#FFD34F", "#F7A8C4")))
    sun((48, 0, -35), 3.2, "#FFF0D0")
    cam = camera(width_m=7.0, dist=6.0, height=1.4, shift_y=0.06)
    anchor("floor_l", (-3.5, 0, 0.0)); anchor("floor_r", (3.5, 0, 0.0))
    return cam, {}


# ---------------------------------------------------------------- EP04: noite da virada (céu transparente: os fogos entram por trás)
def _tira(*nomes):
    for o in list(bpy.context.scene.objects):
        if o.name.split(".")[0] in nomes:
            bpy.data.objects.remove(o, do_unlink=True)


def _varal(x0, x1, z, y, n, queda=0.5):
    for k in range(n):
        t = k / (n - 1)
        sphere("lamp", (x0 + (x1 - x0) * t, y, z - queda * math.sin(t * math.pi)), 0.06, ("#FFD34F", "#FF8A6B", "#6FE0D0", "#FFF3C8")[k % 4], emit=4.0)


def _janelas_acesas():
    for o in list(bpy.context.scene.objects):
        if o.name.split(".")[0] == "cw":
            x, y, z = o.location
            box("cwn", (x, y - 0.012, z), (0.5, 0.05, 0.5), "#FFD27A", 0.02, emit=1.6)


def set_vila_festa():
    """A vila na noite da virada: casas acesas, varal de luzes, faixa e mesa da ceia."""
    global FILL
    FILL = 170
    set_vila()
    _tira("nuv", "sun", "cam", "area", "fruta", "morro")
    set_world("#33407E", 0.55)
    bpy.context.scene.render.film_transparent = True
    _janelas_acesas()
    _varal(-6.0, -1.35, 3.7, 2.4, 15); _varal(-1.35, 6.2, 3.7, 2.4, 23)
    for x in (-6.2, -1.35, 6.3):
        cyl("poste", (x, 2.6, 1.9), 0.05, 3.8, "#3A3F58", 0)
    for x in (-4, -1, 2, 5):
        point((x, 1.6, 3.0), 110, "#FFC885", 0.5)
    for x, y in ((-3.6, 4.3), (0.7, 5.4), (4.4, 4.4)):
        point((x, y, 1.3), 40, "#FFC070", 0.2)
    # mesa da ceia
    mx, my = -2.7, 2.7
    box("mesa", (mx, my, 0.42), (2.0, 0.8, 0.84), "#FBF6EC", 0.04); box("mesaf", (mx, my - 0.41, 0.72), (2.0, 0.02, 0.14), "#E8B23E", 0)
    for k in range(5):
        cyl("prato", (mx - 0.8 + k * 0.4, my - 0.12, 0.87), 0.14, 0.03, "#FFFFFF", 0.005)
        sphere("com", (mx - 0.8 + k * 0.4, my - 0.12, 0.93), 0.1, ("#E2574C", "#F0903A", "#7CC27A", "#FFD34F", "#B0603A")[k], scale=(1, 1, 0.7))
    sun((48, 0, -35), 0.5, "#9FB4FF")
    cam = camera(width_m=7.0, dist=6.0, height=1.4, res=(RES, int(RES * 0.8125)), shift_y=0.185)
    return cam, {}


def set_quintal():
    """Quintal da casa da Dona Cida à noite: casinha de cachorro, cerca, árvore e varal de luzes."""
    global FILL
    FILL = 170
    reset()
    set_world("#33407E", 0.6)
    bpy.context.scene.render.film_transparent = True
    box("chao", (0, 5, -0.05), (40, 26, 0.1), "#5FA862", 0)
    for i in range(7):                  # caminho de pedra
        cyl("ped", (-3.4 + i * 0.85, 0.55 + 0.25 * math.sin(i * 1.7), 0.005), 0.36, 0.04, ("#CDBB9F", "#D9C9AE")[i % 2], 0.02)
    # casa à esquerda
    _casinha(-4.3, 3.0, 3.8, 2.5, "#F7CF6B", "#B5463F", "#3F8A62"); _janelas_acesas()
    # cerca
    for k in range(40):
        box("cer", (-11 + k * 0.55, 5.6, 0.75), (0.46, 0.07, 1.5), ("#B9784A", "#AD6C40", "#C48554")[k % 3], 0.03)
    for z in (0.4, 1.1):
        box("cerh", (0, 5.52, z), (24, 0.05, 0.1), "#8A5230", 0.01)
    # casinha do Joãozinho
    cx, cy, w, h = 2.15, 1.55, 1.15, 0.82
    for a, b in (((cx, cy + 0.96, h / 2), (w, 0.06, h)), ((cx - w / 2, cy + 0.5, h / 2), (0.07, 1.0, h)), ((cx + w / 2, cy + 0.5, h / 2), (0.07, 1.0, h)),
                 ((cx - 0.45, cy, h / 2), (0.25, 0.07, h)), ((cx + 0.45, cy, h / 2), (0.25, 0.07, h)), ((cx, cy, h - 0.05), (0.652, 0.06, 0.1))):
        box("cc", a, b, "#D9574A", 0.015)
    box("ccd", (cx, cy + 0.5, 0.02), (w, 1.0, 0.05), "#6B3C28", 0)
    rh = 0.5
    me = bpy.data.meshes.new("cg")
    me.from_pydata([(-w / 2, 0, 0), (w / 2, 0, 0), (0, 0, rh), (-w / 2, 1, 0), (w / 2, 1, 0), (0, 1, rh)], [], [(0, 1, 2), (3, 5, 4)])
    ob = bpy.data.objects.new("cg", me); ob.location = (cx, cy - 0.03, h); link(ob); ob.data.materials.append(mat("#D9574A"))
    L = math.hypot(w / 2 + 0.14, rh + 0.12); an = math.atan2(rh, w / 2)
    for sx in (-1, 1):
        r = box("cct", (cx + sx * (w / 4 + 0.04), cy + 0.45, h + rh / 2), (L, 1.25, 0.08), "#FFF3E0", 0.02); r.rotation_euler = (0, sx * an, 0)
    cyl("osso", (cx, cy - 0.06, h + 0.17), 0.028, 0.2, "#FFFDF5", 0.0, axis="X")
    for a in (-0.1, 0.1):
        for b in (-0.03, 0.03):
            sphere("ossob", (cx + a, cy - 0.06, h + 0.17 + b), 0.038, "#FFFDF5")
    # pote, árvore, arbustos, varal
    cyl("pote", (1.15, 1.2, 0.07), 0.17, 0.14, "#3E8FD0", 0.02, r2=0.22); cyl("potea", (1.15, 1.2, 0.135), 0.18, 0.01, "#A9E2F5", 0)
    for x, y, s0 in ((4.6, 3.6, 1.35), (-7.4, 5, 1.2), (0.2, 8.4, 1.5), (6.8, 7.5, 1.6)):
        tree_round(x, y, s0, leaf="#4FA36C")
    for x in (-1.9, -1.4, 0.4, 3.6):
        sphere("arb", (x, 5.0, 0.25), 0.36, "#3F8F5E", scale=(1, 0.8, 0.9))
    _varal(-2.6, 4.4, 3.0, 3.2, 20, 0.45)
    for x in (-1.5, 1.0, 3.0):
        point((x, 2.0, 2.4), 70, "#FFC885", 0.5)
    point((-3.8, 2.0, 1.3), 40, "#FFC070", 0.2)
    sun((48, 0, -35), 0.6, "#9FB4FF")
    cam = camera(width_m=7.0, dist=6.0, height=1.4, res=(RES, int(RES * 0.8125)), shift_y=0.185)
    anchor("floor_l", (-3.5, 0, 0.0)); anchor("floor_r", (3.5, 0, 0.0))
    return cam, {}


def set_sala_noite():
    """A sala da Dona Cida à noite, com um abajur aceso e a janela escura."""
    global FILL
    FILL = 150
    set_sala_cida()
    _tira("ceu", "morro", "nuv", "sun", "cam", "area")
    set_world("#5A62A8", 0.45)
    box("ceu", (-2.75, 1.58, 1.65), (1.05, 0.02, 0.95), "#1D2560", 0, emit=0.6)
    cyl("abp", (0.62, 1.2, 0.75), 0.03, 1.5, "#7A4526", 0); cyl("abb", (0.62, 1.2, 0.03), 0.17, 0.06, "#7A4526", 0.01)
    cyl("abc", (0.62, 1.2, 1.55), 0.26, 0.34, "#FFD98A", 0.01, r2=0.15, emit=1.8)
    point((0.62, 0.8, 1.5), 60, "#FFC070", 0.25)
    area((0.3, -0.5, 2.4), (0, 0, 0), 2.0, 45, "#FFC98A")
    cam = camera()
    return cam, {}


# ---------------------------------------------------------------- EP05: a casa nova da avó
def _madeira(tons, escuro="#7A4526", W1=8.4, B=1.6, vigas=True):
    """parede de tábuas em pé, com vigas"""
    n = 28
    for i in range(n):
        w = W1 / n
        box("tb", (-W1 / 2 + (i + 0.5) * w, B + 0.015, 1.35), (w - 0.012, 0.05, 2.7), tons[(i * 3 + i // 4) % len(tons)], 0.008)
    if vigas:
        for x in (-4.05, 4.05):
            box("vg", (x, B - 0.06, 1.35), (0.2, 0.14, 2.7), escuro, 0.02)
        for x in (-2.8, 0.0, 2.8):
            box("vt", (x, (B - 7) / 2, 2.62), (0.2, B + 7, 0.16), escuro, 0.02)
    box("rodm", (0, B - 0.05, 0.09), (W1, 0.08, 0.18), escuro, 0.015)
    box("sanm", (0, B - 0.06, 2.54), (W1, 0.1, 0.12), escuro, 0.02)


def _luvas(x, z, cor="#E2433C", y=1.5, k=1.0):
    """par de luvas de boxe pendurado num gancho"""
    cyl("gan", (x, y, z), 0.03 * k, 0.12, "#5B5367", 0.005, axis="Y")
    for sx in (-1, 1):
        r = cyl("cad", (x + sx * 0.06 * k, y - 0.04, z - 0.1 * k), 0.008, 0.22 * k, "#FBF8F3", 0); r.rotation_euler = (0, -sx * 0.5, 0)
        cx = x + sx * 0.13 * k
        box("lpu", (cx, y - 0.06, z - 0.24 * k), (0.13 * k, 0.12 * k, 0.12 * k), "#FBF8F3", 0.03 * k)
        sphere("lma", (cx, y - 0.07, z - 0.4 * k), 0.13 * k, cor, scale=(0.92, 0.8, 1.05))
        sphere("lde", (cx - sx * 0.1 * k, y - 0.11, z - 0.34 * k), 0.055 * k, cor, scale=(0.9, 0.9, 1.3))


def _saco(x, y=0.95, cor="#D9443C", z=1.15):
    cyl("scor", (x, y, 2.2), 0.014, 0.95, "#C9C3C8", 0)
    cyl("sac", (x, y, z), 0.23, 1.2, cor, 0.06)
    for dz in (-0.42, 0.42):
        cyl("sfx", (x, y, z + dz), 0.235, 0.09, "#FBF8F3", 0.01)


def _halter(x, y, z, r, cor, comp=0.3):
    cyl("hb", (x, y, z), 0.022, comp + 0.1, "#C9C3C8", 0.004, axis="X")
    for sx in (-1, 1):
        cyl("hp", (x + sx * comp / 2, y, z), r, 0.1, cor, 0.02, axis="X")


def _trofeu(x, y, z, k=1.0):
    cyl("tb1", (x, y, z + 0.03 * k), 0.07 * k, 0.06 * k, "#5E331B", 0.008)
    cyl("tb2", (x, y, z + 0.11 * k), 0.018 * k, 0.12 * k, "#FFC94A", 0.003)
    cyl("tb3", (x, y, z + 0.24 * k), 0.05 * k, 0.17 * k, "#FFC94A", 0.012, r2=0.1 * k)


def set_casa_avo():
    """Sala da casa nova da avó: chalé de madeira, lareira, berço, troféus e luvas na parede."""
    _comodo("#D79A5E", None, ("#A9683A", "#9C5D31", "#B87645"))
    _madeira(("#DFA566", "#D59A5B", "#E6B073", "#CF9253"))
    B = 1.6
    # lareira de pedra com fogo e troféus
    fx = -2.75
    box("lar", (fx, 1.3, 0.62), (1.55, 0.55, 1.24), "#B9AFA8", 0.05); box("chm", (fx, 1.42, 1.95), (0.95, 0.34, 1.35), "#A89E98", 0.04)
    for i in range(4):
        for j in range(3):
            if j < 2 and 0 < i < 3:
                continue
            box("ped", (fx - 0.57 + i * 0.38 + (0.05 if j % 2 else 0), 1.03, 0.2 + j * 0.37), (0.34, 0.06, 0.32), ("#CFC6BF", "#A79C95", "#BDB2AB")[(i + j) % 3], 0.05)
    box("boc", (fx, 1.01, 0.4), (0.72, 0.05, 0.62), "#3A2430", 0.04)
    for dx, h, c0 in ((-0.17, 0.26, "#FF8A3C"), (0.0, 0.4, "#FFB53C"), (0.16, 0.28, "#FF8A3C"), (0.02, 0.2, "#FFE58A")):
        cyl("fogo", (fx + dx, 0.96, 0.18 + h / 2), 0.1, h, c0, 0.01, r2=0.005, emit=2.2)
    r = cyl("len", (fx, 0.95, 0.15), 0.05, 0.6, "#7A4526", 0.01, axis="X")
    box("corn", (fx, 1.2, 1.28), (1.75, 0.65, 0.1), "#7A4526", 0.02)
    for x, k in ((-0.55, 0.9), (-0.2, 1.25), (0.2, 1.0), (0.55, 0.8)):
        _trofeu(fx + x, 1.05, 1.33, k)
    point((fx, 0.6, 0.5), 22, "#FF9F4A")
    # luvas e cinturão de campeã na parede
    _luvas(-1.35, 2.15, k=1.05)
    _janela(0.0, 1.62, 1.25, 1.0, ("#E2574C", "#FFF6DC"))
    box("cint", (1.5, B - 0.08, 1.95), (0.95, 0.04, 0.2), "#8C2F2A", 0.03); cyl("cin2", (1.5, B - 0.12, 1.95), 0.2, 0.05, "#FFC94A", 0.012, axis="Y"); sphere("cin3", (1.5, B - 0.16, 1.95), 0.08, "#FFF0B0", scale=(1, 0.2, 1))
    # poltrona
    ax = 1.55
    box("pol", (ax, 1.0, 0.33), (0.95, 0.75, 0.36), "#2FA196", 0.1); box("pole", (ax, 1.3, 0.75), (0.95, 0.22, 0.95), "#2FA196", 0.13)
    for sx in (-1, 1):
        box("polb", (ax + sx * 0.5, 1.0, 0.45), (0.2, 0.8, 0.5), "#23877D", 0.09)
    box("alm", (ax, 1.05, 0.68), (0.42, 0.16, 0.38), "#FFD34F", 0.08)
    # abajur e estante com pesos pequenos
    cyl("ab", (2.38, 1.2, 0.75), 0.022, 1.45, "#7A4526", 0); cyl("abb", (2.38, 1.2, 0.04), 0.15, 0.06, "#7A4526", 0.01); cyl("abc", (2.38, 1.2, 1.55), 0.26, 0.32, "#FFE3A0", 0.01, r2=0.16, emit=0.5)
    box("est", (3.3, 1.35, 1.0), (1.1, 0.42, 1.95), "#8A5230", 0.02)
    for j in range(3):
        box("estv", (3.3, 1.13, 0.36 + j * 0.6), (0.98, 0.04, 0.5), "#5E331B", 0.01)
    _livros(2.88, 1.33, 7, 1.08, ("#E2574C", "#3E8FD0", "#FFD34F", "#3F9A78"), 4); _trofeu(3.6, 1.06, 1.33, 1.1)
    _halter(3.05, 1.04, 0.84, 0.09, "#3E8FD0", 0.22); _halter(3.52, 1.04, 0.84, 0.09, "#E2574C", 0.22)
    _halter(3.28, 1.02, 0.27, 0.14, "#5B5367", 0.44)
    cyl("tap", (0.1, 0, 0.012), 1.6, 0.012, "#C24B3F", 0); cyl("tap2", (0.1, 0, 0.017), 1.36, 0.012, "#F6E3B8", 0); cyl("tap3", (0.1, 0, 0.022), 1.05, 0.012, "#2FA196", 0)
    return _fim_comodo("#FFDCA0")


def set_ringue_avo():
    """Galpão de madeira com o ringue de boxe da avó: cordas, sacos de pancada e luvas."""
    _comodo("#A5633A", None, ("#8A5230", "#7F4A2A", "#96603A"))
    _madeira(("#B06D42", "#A5633A", "#BB7A4D", "#9C5C34"), "#5E331B")
    B = 1.6
    # lona do ringue (o palco) e cordas atrás
    box("lona", (0, -1.0, 0.0), (6.3, 4.1, 0.04), "#6CB7E0", 0.01)
    box("lonb", (0, 0.99, 0.02), (6.3, 0.1, 0.05), "#E2433C", 0.01)
    for sx in (-1, 1):
        box("lonl", (sx * 3.1, -1.0, 0.022), (0.1, 4.1, 0.03), "#E2433C", 0.005)
        c0 = "#E2433C" if sx < 0 else "#3E7FD0"
        cyl("pos", (sx * 3.0, 0.9, 0.62), 0.055, 1.24, "#C9C3C8", 0.01)
        box("prot", (sx * 2.93, 0.84, 0.72), (0.2, 0.2, 0.86), c0, 0.06)
    for z, c0 in ((0.42, "#E2433C"), (0.72, "#FBF8F3"), (1.02, "#3E7FD0")):
        cyl("cor", (0, 0.9, z), 0.026, 5.9, c0, 0, axis="X")
    cyl("est1", (0, -0.2, 0.024), 0.95, 0.006, "#FFD34F", 0); cyl("est2", (0, -0.2, 0.028), 0.8, 0.006, "#6CB7E0", 0)
    # parede: luvas, placar, sino, janela
    for x, c0 in ((-2.35, "#E2433C"), (-1.75, "#3E7FD0"), (-1.15, "#FFC02E")):
        _luvas(x, 2.2, c0)
    box("gt", (-1.75, B - 0.05, 2.2), (1.7, 0.05, 0.12), "#5E331B", 0.01)
    box("plc", (0.35, B - 0.05, 1.95), (1.35, 0.07, 0.75), "#5E331B", 0.03); box("plc2", (0.35, B - 0.09, 1.95), (1.22, 0.03, 0.62), "#FFF0C8", 0.01)
    for sx, c0 in ((-1, "#E2433C"), (1, "#3E7FD0")):
        sphere("pl", (0.35 + sx * 0.26, B - 0.12, 1.96), 0.17, c0, scale=(1, 0.2, 1)); box("plp", (0.35 + sx * 0.26, B - 0.12, 1.75), (0.18, 0.04, 0.09), "#FBF8F3", 0.02)
    _janela(1.95, 1.85, 0.9, 0.75, ("#E2433C", "#FBF6EC"))
    cyl("sin", (2.9, B - 0.08, 1.75), 0.17, 0.07, "#FFC94A", 0.02, axis="Y"); sphere("sin2", (2.9, B - 0.14, 1.75), 0.05, "#B98A2E")
    _saco(-3.62); _saco(3.62, cor="#3E7FD0")
    for x in (-1.6, 1.6):
        cyl("lz", (x, 0.6, 2.42), 0.2, 0.16, "#3FB8AC", 0.01, r2=0.06); sphere("lzb", (x, 0.6, 2.32), 0.09, "#FFF3C0", emit=3.0)
    return _fim_comodo("#FFE3B0")


def set_academia_avo():
    """Academia da avó no celeiro: pesos, barra, espelho, corda e cartazes."""
    _comodo("#5FA98C", None, ("#4B4A66", "#45445E", "#52516E"))
    _madeira(("#7CC0A0", "#74B898", "#86C9AA", "#6EB092"), "#8A5230")
    B = 1.6
    # espelho grande
    box("esm", (-0.55, B - 0.05, 1.45), (2.3, 0.06, 1.35), "#8A5230", 0.03); box("esv", (-0.55, B - 0.09, 1.45), (2.14, 0.02, 1.19), "#CDEBF2", 0, emit=0.25)
    for x in (-1.1, -0.85, 0.05):
        r = box("esr", (x, B - 0.11, 1.45), (0.07, 0.005, 1.0), "#FFFFFF", 0, emit=0.4); r.rotation_euler = (0, 0.45, 0)
    # estante de halteres
    hx = -2.95
    for sx in (-0.72, 0.72):
        box("hpe", (hx + sx, 1.15, 0.6), (0.08, 0.5, 1.2), "#5B5367", 0.015)
    for j, (z, r) in enumerate(((0.28, 0.15), (0.68, 0.12), (1.06, 0.095))):
        box("hpr", (hx, 1.12, z - 0.02), (1.5, 0.42, 0.05), "#C9C3C8", 0.01)
        for i in range(3):
            _halter(hx - 0.47 + i * 0.47, 1.05, z + r, r, ("#E2433C", "#FFC02E", "#3E7FD0", "#8A5BC0")[(i + j) % 4], 0.22)
    # banco com barra
    bx = 0.75
    box("bnc", (bx, 1.0, 0.46), (1.3, 0.42, 0.12), "#E2433C", 0.04)
    for sx in (-0.45, 0.45):
        box("bnp", (bx + sx, 1.0, 0.2), (0.08, 0.36, 0.42), "#5B5367", 0.01)
    for sx in (-0.52, 0.52):
        box("bns", (bx + sx, 1.25, 0.6), (0.07, 0.07, 1.2), "#C9C3C8", 0.01)
    cyl("bar", (bx, 1.2, 1.18), 0.025, 2.3, "#E4E0E6", 0, axis="X")
    for sx in (-1, 1):
        cyl("an1", (bx + sx * 0.82, 1.2, 1.18), 0.3, 0.09, "#3E7FD0", 0.02, axis="X"); cyl("an2", (bx + sx * 0.93, 1.2, 1.18), 0.23, 0.08, "#FFC02E", 0.02, axis="X")
    # cartaz do braço forte, luvas, kettlebells, bola e saco
    _quadro(2.35, 1.75, 0.75, 0.9, "#8A5230", "#4C8FD8")
    r = cyl("br1", (2.27, B - 0.09, 1.6), 0.07, 0.3, "#E89A72", 0.02, axis="X"); r = cyl("br2", (2.44, B - 0.09, 1.74), 0.06, 0.32, "#E89A72", 0.02); sphere("br3", (2.27, B - 0.1, 1.69), 0.1, "#E89A72", scale=(1.1, 0.3, 0.8)); sphere("br4", (2.44, B - 0.1, 1.94), 0.085, "#E89A72", scale=(1, 0.4, 1))
    _luvas(3.2, 2.15)
    for x, k, c0 in ((2.05, 1.0, "#E2433C"), (2.42, 0.85, "#3E7FD0"), (2.72, 0.7, "#FFC02E")):
        sphere("ket", (x, 0.95, 0.15 * k), 0.16 * k, c0, scale=(1, 1, 0.95))
        bpy.ops.mesh.primitive_torus_add(location=(x, 0.95, 0.34 * k), rotation=(math.pi / 2, 0, 0), major_radius=0.085 * k, minor_radius=0.024 * k)
        bpy.context.object.data.materials.append(mat("#5B5367"))
    sphere("bolg", (3.45, 0.95, 0.42), 0.42, "#F08AA0")
    # pneu e tapete
    cyl("tp", (0, 0, 0.012), 0.01, 0.01, "#4B4A66", 0)
    box("tat", (0, -0.15, 0.01), (4.6, 1.5, 0.03), "#2FA196", 0.01); box("tat2", (0, -0.15, 0.017), (4.3, 1.25, 0.03), "#3FB8AC", 0.01)
    for x in (-1.7, 1.7):
        cyl("lz", (x, 0.6, 2.42), 0.2, 0.16, "#FFC02E", 0.01, r2=0.06); sphere("lzb", (x, 0.6, 2.32), 0.09, "#FFF3C0", emit=3.0)
    return _fim_comodo("#FFF0D0")


def set_corredor_escola():
    """Corredor da escola: armários coloridos, porta, mural e estante alta."""
    _comodo("#F6CF7E", None, ("#8FC4DC", "#B9DDEA", "#8FC4DC"))
    B = 1.6
    box("fxa", (0, B - 0.01, 2.2), (8.4, 0.03, 0.14), "#3E8FD0", 0)
    for i in range(7):
        x = -3.75 + i * 0.46
        c0 = ("#E2574C", "#FFC02E", "#3FB8AC", "#3E8FD0")[i % 4]
        box("arm", (x, 1.35, 1.0), (0.44, 0.45, 1.9), c0, 0.02)
        for k in range(3):
            box("ven", (x, 1.115, 1.66 - k * 0.07), (0.24, 0.02, 0.025), "#FFFDF5", 0.004)
        cyl("tri", (x + 0.14, 1.1, 1.0), 0.028, 0.04, "#FBF8F3", 0.004, axis="Y")
    # porta dupla
    box("pm", (0.55, B - 0.04, 1.06), (1.7, 0.1, 2.12), "#FFFDF5", 0.02)
    for sx in (-1, 1):
        box("pf", (0.55 + sx * 0.38, B - 0.1, 1.02), (0.74, 0.05, 1.98), "#3FB8AC", 0.02); cyl("pv", (0.55 + sx * 0.38, B - 0.14, 1.45), 0.2, 0.03, "#CDEBF2", 0.005, axis="Y", emit=0.4)
        box("pb", (0.55 + sx * 0.14, B - 0.16, 0.95), (0.05, 0.06, 0.3), "#FFC94A", 0.012)
    box("rel", (0.55, B - 0.06, 2.36), (0.6, 0.06, 0.24), "#E2574C", 0.03)
    # mural
    box("mur", (2.35, B - 0.03, 1.6), (1.3, 0.06, 0.95), "#C98D57", 0.02)
    for k, c0 in enumerate(("#FFF6DC", "#BFE8F5", "#FBD3DF", "#DDF0C8", "#FFE3A0", "#FBF8F3")):
        x, z = 1.95 + (k % 3) * 0.4, 1.81 - (k // 3) * 0.42
        box("des", (x, B - 0.08, z), (0.32, 0.01, 0.34), c0, 0); sphere("desb", (x, B - 0.09, z), 0.07, ("#E2574C", "#FFD34F", "#3E8FD0")[k % 3], scale=(1, 0.1, 1))
    box("bnq", (2.35, 1.15, 0.42), (1.4, 0.4, 0.07), "#D8A05E", 0.02)
    for sx in (-0.55, 0.55):
        box("bnqp", (2.35 + sx, 1.15, 0.2), (0.07, 0.34, 0.4), "#5B93D6", 0.01)
    plant(3.65, 1.1, 1.15, "#3E8FD0")
    return _fim_comodo("#FFF6E0")


def set_pista_avo():
    """Pista de treino da avó: chão de terra com raias, chalé, pneus, troncos e faixa de chegada."""
    _ceu_aberto("#7CC8F2", 1.2)
    box("chao", (0, 5, -0.05), (44, 26, 0.1), "#7FC466", 0)
    box("pista", (0, 0.1, 0.0), (44, 2.5, 0.05), "#D97B4E", 0)
    for y in (-1.05, 0.75, 1.32):
        box("raia", (0, y, 0.027), (44, 0.06, 0.01), "#FBF8F3", 0)
    # chalé
    hx = -3.1
    box("ch", (hx, 5.2, 1.15), (3.4, 2.4, 2.3), "#C98650", 0.03)
    for k in range(9):
        cyl("tor", (hx, 3.98, 0.14 + k * 0.26), 0.13, 3.6, ("#D59A5E", "#C98650")[k % 2], 0.02, axis="X")
    for sx in (-1, 1):
        r = box("tel", (hx + sx * 1.05, 5.0, 2.92), (2.65, 3.2, 0.14), "#C2453A", 0.03); r.rotation_euler = (0, sx * 0.62, 0)
    for k in range(5):
        cyl("emp", (hx, 3.98, 2.44 + k * 0.23), 0.13, 3.15 - k * 0.65, ("#D59A5E", "#C98650")[k % 2], 0.02, axis="X")
    box("prt", (hx - 0.8, 3.82, 0.85), (0.8, 0.08, 1.7), "#3E8FD0", 0.03); sphere("mac", (hx - 0.52, 3.76, 0.85), 0.05, "#FFD34F")
    box("jn", (hx + 0.75, 3.82, 1.25), (0.95, 0.08, 0.8), "#FBF8F3", 0.02); box("jn2", (hx + 0.75, 3.77, 1.25), (0.8, 0.04, 0.65), "#FFE9A8", 0, emit=0.6)
    box("jn3", (hx + 0.75, 3.73, 1.25), (0.05, 0.04, 0.65), "#FBF8F3", 0)
    _luvas(hx + 0.0, 1.95, y=3.8, k=1.1)
    # pneus, troncos e barra
    for k, x in enumerate((0.2, 0.95, 1.7)):
        bpy.ops.mesh.primitive_torus_add(location=(x, 2.5, 0.36), rotation=(math.pi / 2, 0, 0.25), major_radius=0.33, minor_radius=0.13)
        bpy.context.object.data.materials.append(mat(("#4B4A66", "#E2433C", "#FFC02E")[k]))
        for q in bpy.context.object.data.polygons: q.use_smooth = True
    for sx in (-0.7, 0.7):
        cyl("bf", (3.2 + sx, 2.7, 1.05), 0.06, 2.1, "#8A5230", 0.01)
    cyl("bfh", (3.2, 2.7, 2.05), 0.04, 1.5, "#C9C3C8", 0.005, axis="X")
    cyl("scor", (3.2, 2.7, 1.85), 0.02, 0.5, "#FBF8F3", 0); cyl("sac", (3.2, 2.7, 1.2), 0.2, 0.95, "#3E7FD0", 0.05); cyl("sfx", (3.2, 2.7, 1.5), 0.205, 0.08, "#FBF8F3", 0.01)
    for k in range(40):
        box("cer", (-11.7 + k * 0.6, 7.6, 0.45), (0.34, 0.06, 0.9), "#B97B4A", 0.03)
    box("cerh", (0, 7.55, 0.6), (24, 0.05, 0.1), "#8A5230", 0.01)
    for x, y, s0 in ((-7.4, 6.4, 1.3), (6.3, 5.6, 1.25), (0.6, 9.5, 1.5), (3.6, 9.8, 1.7), (-9.5, 9.5, 1.7), (9.2, 9.8, 1.7)):
        tree_round(x, y, s0, leaf=("#6DBB7E", "#8CCB6A")[int(abs(x)) % 2])
    for x in range(-12, 13, 4):
        sphere("morro", (x, 24, -1.5), 5.4, "#9AD489", scale=(1, 0.3, 1))
    sun((48, 0, -35), 3.0, "#FFF0D0")
    cam = camera(width_m=7.0, dist=6.0, height=1.4, shift_y=0.06)
    anchor("floor_l", (-3.5, 0, 0.0)); anchor("floor_r", (3.5, 0, 0.0))
    return cam, {}


def set_maternidade():
    """Quarto da maternidade: azul-claro, cama, bercinho, balões e flores."""
    _comodo("#A9DDEA", "#7CC3D8", ("#E9C99A", "#E0BC88", "#F0D4A8"))
    B = 1.6
    # nuvens pintadas
    for x, z in ((-3.3, 2.15), (0.45, 2.25), (3.55, 2.1)):
        for dx, r in ((-0.17, 0.12), (0, 0.18), (0.19, 0.13)):
            sphere("nv", (x + dx, B - 0.01, z), r, "#FFFFFF", scale=(1, 0.08, 0.75))
    _janela(-0.75, 1.62, 1.25, 0.95, ("#FFC94A", "#FFF6DC"))
    # cama de hospital
    cx = -2.55
    box("cb", (cx - 1.0, 1.0, 0.75), (0.1, 1.0, 1.1), "#FBF8F3", 0.05); box("cp", (cx + 1.0, 1.0, 0.55), (0.1, 1.0, 0.7), "#FBF8F3", 0.05)
    box("cm", (cx, 1.0, 0.42), (2.0, 0.95, 0.12), "#C9D6DE", 0.03); box("cl", (cx, 1.0, 0.57), (1.95, 0.95, 0.2), "white", 0.08)
    box("cc", (cx + 0.32, 1.0, 0.61), (1.3, 1.0, 0.24), "#F4A7B9", 0.09); box("ct", (cx - 0.65, 0.95, 0.75), (0.5, 0.75, 0.2), "#FFF6DC", 0.09)
    for sx in (-0.85, 0.85):
        cyl("cr", (cx + sx, 0.65, 0.17), 0.09, 0.06, "#5B5367", 0.01, axis="Y"); cyl("crh", (cx + sx, 0.75, 0.3), 0.025, 0.24, "#C9C3C8", 0)
    # criado-mudo com flores
    box("cri", (-1.15, 1.2, 0.35), (0.5, 0.45, 0.7), "#F6D9A8", 0.03); sphere("crk", (-1.15, 0.95, 0.45), 0.035, "#FFC94A")
    cyl("vs", (-1.15, 1.15, 0.82), 0.08, 0.22, "#3E8FD0", 0.02, r2=0.06)
    for dx, dz, c0 in ((-0.12, 0.2, "#E2574C"), (0.02, 0.3, "#FFD34F"), (0.14, 0.19, "#F08AA0")):
        cyl("ca", (-1.15 + dx / 2, 1.15, 0.92 + dz / 2), 0.009, dz, "#4E9C5E", 0); sphere("fl", (-1.15 + dx, 1.12, 0.92 + dz), 0.075, c0)
    # bercinho com rodinhas
    bx = 1.75
    box("bb", (bx, 1.05, 0.78), (0.95, 0.55, 0.3), "#D8F1F7", 0.06); box("bc", (bx, 1.05, 0.93), (0.82, 0.44, 0.1), "#FFFFFF", 0.04); box("bt", (bx + 0.1, 1.03, 0.97), (0.5, 0.46, 0.09), "#FFD98A", 0.04)
    for sx in (-0.38, 0.38):
        cyl("bp", (bx + sx, 1.05, 0.38), 0.025, 0.6, "#C9C3C8", 0); cyl("br", (bx + sx, 1.0, 0.07), 0.07, 0.05, "#5B5367", 0.01, axis="Y")
    box("bh", (bx, 1.05, 0.2), (0.85, 0.05, 0.05), "#C9C3C8", 0.01)
    # balões e quadro
    for x, z, c0 in ((2.85, 1.95, "#E2574C"), (3.2, 2.15, "#FFC94A"), (3.05, 1.65, "#3FB8AC")):
        sphere("bl", (x, 1.2, z), 0.2, c0, scale=(0.9, 0.9, 1.12)); r = cyl("bf", ((x + 3.05) / 2, 1.2, (z + 0.45) / 2 + 0.15), 0.006, z - 0.55, "#FBF8F3", 0); r.rotation_euler = (0, math.atan2(x - 3.05, z - 0.45), 0)
    box("pr", (3.05, 1.2, 0.32), (0.5, 0.4, 0.4), "#F08AA0", 0.03); box("prf", (3.05, 0.99, 0.32), (0.09, 0.02, 0.41), "#FFF6DC", 0.004); box("prg", (3.05, 1.2, 0.53), (0.52, 0.09, 0.03), "#FFF6DC", 0.004)
    _quadro(1.75, 1.85, 0.7, 0.62, "#FBF8F3", "#FFE3A0"); sphere("urs", (1.75, B - 0.08, 1.82), 0.17, "#B9764A", scale=(1, 0.15, 0.95))
    for sx in (-0.13, 0.13):
        sphere("uro", (1.75 + sx, B - 0.08, 1.98), 0.065, "#B9764A", scale=(1, 0.2, 1))
    cyl("tap", (0.1, 0, 0.012), 1.5, 0.012, "#FFFFFF", 0); cyl("tap2", (0.1, 0, 0.017), 1.32, 0.012, "#F4A7B9", 0); cyl("tap3", (0.1, 0, 0.022), 1.05, 0.012, "#FFF6DC", 0)
    return _fim_comodo("#FFF6E6")


# ---------------------------------------------------------------- EP06: Natal com neve
NEVE = "#F4F8FF"


def _pinheiro(x, y, s=1.0, z0=0.0, neve=True, cor="#2F7D5B"):
    cyl("pt", (x, y, z0 + 0.2 * s), 0.11 * s, 0.4 * s, "#7A4526", 0.01)
    for i, (r, h, z) in enumerate(((0.78, 0.95, 0.75), (0.6, 0.85, 1.25), (0.4, 0.75, 1.72))):
        cyl("pc", (x, y, z0 + z * s), r * s, h * s, cor, 0.02 * s, r2=0.05 * s)
        if neve:
            cyl("pn", (x, y, z0 + (z + h * 0.24) * s), r * 0.58 * s, h * 0.56 * s, NEVE, 0.03 * s, r2=0.03 * s)


def _casa_neve(x, y, w, h, wall, porta, guirlanda=True, z0=0.0, chamine=1):
    """casinha com telhado coberto de neve, chaminé, janelas acesas e guirlanda na porta"""
    b = "#8A5230"; F = 2.4
    box("nc", (x, y + F / 2, z0 + h / 2), (w, F, h), wall, 0.03)
    for bx in (-w / 2 + 0.07, w / 2 - 0.07):
        box("nv", (x + bx, y - 0.02, z0 + h / 2), (0.14, 0.08, h), b, 0.015)
    box("nh", (x, y - 0.03, z0 + h - 0.05), (w, 0.08, 0.14), b, 0.015)
    rh = w * 0.46
    me = bpy.data.meshes.new("ng")
    me.from_pydata([(-w / 2, 0, 0), (w / 2, 0, 0), (0, 0, rh), (-w / 2, F, 0), (w / 2, F, 0), (0, F, rh)], [], [(0, 1, 2), (3, 5, 4), (0, 2, 5, 3), (1, 4, 5, 2), (0, 3, 4, 1)])
    ob = bpy.data.objects.new("ng", me); ob.location = (x, y, z0 + h); link(ob); ob.data.materials.append(mat(wall))
    L = math.hypot(w / 2 + 0.32, rh + 0.32 * rh / (w / 2)); an = math.atan2(rh, w / 2)
    for sx in (-1, 1):
        for esp, dz, cor, ex in ((0.12, 0.0, b, 0.0), (0.24, 0.17, NEVE, 0.1)):
            r = box("nt", (x + sx * (w / 4 + 0.08), y + F / 2 - 0.15, z0 + h + rh / 2 + 0.02 + dz), (L + ex, F + 0.5 + ex, esp), cor, 0.04 if esp < 0.2 else 0.11)
            r.rotation_euler = (0, sx * an, 0)
        for k in range(5):                    # pingentes de neve na beirada
            t = (k + 0.7) / 5.4
            sphere("npi", (x + sx * t * (w / 2 + 0.25), y - 0.46, z0 + h + rh * (1 - t) - 0.02 - t * 0.12), 0.1 + 0.03 * (k % 2), NEVE, scale=(1, 0.8, 1.35))
    if chamine:
        cx = x + chamine * w * 0.24; cz = z0 + h + rh * 0.62
        box("nch", (cx, y + 0.75, cz + 0.42), (0.5, 0.5, 1.25), "#C25B45", 0.02)
        for i in range(4):
            box("nct", (cx + (0.1 if i % 2 else -0.1), y + 0.49, cz + 0.05 + i * 0.24), (0.22, 0.02, 0.1), "#D97A62", 0.01)
        box("ncb", (cx, y + 0.75, cz + 1.08), (0.64, 0.64, 0.12), "#A94A38", 0.02); box("ncn", (cx, y + 0.75, cz + 1.18), (0.68, 0.68, 0.16), NEVE, 0.07)
    dx = -w * 0.27
    box("np", (x + dx, y - 0.05, z0 + 0.82), (0.66, 0.07, 1.64), porta, 0.03); sphere("npk", (x + dx + 0.22, y - 0.11, z0 + 0.78), 0.04, "yellow")
    box("npd", (x + dx, y - 0.25, z0 + 0.05), (0.95, 0.5, 0.14), NEVE, 0.05)
    if guirlanda:
        for k in range(12):
            a = k * math.pi / 6; sphere("ngu", (x + dx + 0.16 * math.cos(a), y - 0.12, z0 + 1.2 + 0.16 * math.sin(a)), 0.06, "#2F8F5B")
            if k % 3 == 0:
                sphere("ngb", (x + dx + 0.16 * math.cos(a), y - 0.18, z0 + 1.2 + 0.16 * math.sin(a)), 0.028, "#E2433C")
        box("ngl", (x + dx, y - 0.17, z0 + 1.02), (0.14, 0.03, 0.08), "#E2433C", 0.02)
    for wx in (w * 0.05, w * 0.33):
        box("nj", (x + wx, y - 0.05, z0 + 1.2), (0.56, 0.05, 0.62), "#FFD27A", 0.02, emit=1.5)
        for a, q in (((0, 0), (0.045, 0.04, 0.62)), ((0, 0), (0.56, 0.04, 0.045))):
            box("njb", (x + wx, y - 0.09, z0 + 1.2), q, "white", 0)
        for sx in (-0.31, 0.31):
            box("njl", (x + wx + sx, y - 0.08, z0 + 1.2), (0.07, 0.07, 0.74), "white", 0.01)
        box("njp", (x + wx, y - 0.14, z0 + 0.84), (0.78, 0.22, 0.13), NEVE, 0.05)
    n = int(w / 0.24)
    for k in range(n):                        # luzinhas no beiral
        sphere("nlz", (x - w / 2 + (k + 0.5) * w / n, y - 0.14, z0 + h - 0.17 - 0.05 * (k % 2)), 0.05, ("#FF5A4A", "#FFD34F", "#58D68A", "#6FB8FF")[k % 4], emit=3.0)


def _chao_neve(largura=60):
    box("nchao", (0, 9, -0.05), (largura, 34, 0.1), NEVE, 0)
    import random
    r = random.Random(9)
    for i in range(26):
        x = r.uniform(-14, 14); y = r.uniform(1.6, 9)
        sphere("nmo", (x, y, -0.16), r.uniform(0.6, 1.5), NEVE, scale=(1.3, 0.7, 0.28))


def set_vila_neve():
    """Rua da vila na noite de Natal: chão de neve, casas com chaminé, pinheiros e lampiões. Mais larga que a tela, para passear."""
    global FILL
    FILL = 150
    reset(); set_world("#4A5AA8", 0.75)
    bpy.context.scene.render.film_transparent = True
    _chao_neve()
    _casa_neve(-6.1, 4.6, 3.6, 2.1, "#F2C98C", "#C23B3B"); _casa_neve(-1.7, 5.4, 3.4, 2.3, "#E79B7E", "#2F7F8F", chamine=-1)
    _casa_neve(2.7, 4.8, 3.6, 2.0, "#9CCBC0", "#C23B3B"); _casa_neve(7.0, 5.4, 3.4, 2.3, "#F0D9A8", "#3F6FB0", chamine=-1)
    for x, y, q in ((-8.9, 4.4, 1.5), (-3.85, 6.6, 1.7), (0.5, 7.0, 1.6), (4.9, 6.8, 1.75), (9.5, 4.6, 1.5), (-10.5, 8, 2.2), (11, 8, 2.2)):
        _pinheiro(x, y, q)
    for x in (-3.9, 0.55, 4.95):              # lampiões
        cyl("nlp", (x, 2.7, 1.2), 0.05, 2.4, "#3A3F58", 0); sphere("nlg", (x, 2.7, 2.5), 0.19, "#FFE1A0", emit=4); cyl("nlt", (x, 2.7, 2.71), 0.23, 0.13, NEVE, 0.03, r2=0.08)
        cyl("nlm", (x, 2.7, 0.06), 0.24, 0.16, NEVE, 0.05, r2=0.1); point((x, 2.2, 2.4), 75, "#FFC885", 0.4)
        box("nla", (x, 2.62, 2.12), (0.3, 0.05, 0.13), "#E2433C", 0.03)
    for x, y in ((-6.0, 3.6), (-1.6, 4.4), (2.8, 3.8), (7.0, 4.4)):
        point((x, y, 1.3), 45, "#FFB860", 0.2)
    bx, by = -2.75, 2.2                       # boneco de neve
    sphere("bn1", (bx, by, 0.36), 0.42, NEVE); sphere("bn2", (bx, by, 0.92), 0.3, NEVE); sphere("bn3", (bx, by, 1.34), 0.21, NEVE)
    for dx in (-0.075, 0.075):
        sphere("bno", (bx + dx, by - 0.19, 1.4), 0.028, "#321A38")
    cyl("bnn", (bx, by - 0.28, 1.33), 0.04, 0.2, "#FF8A3C", 0, axis="Y", r2=0.004).rotation_euler = (math.pi / 2, 0, 0)
    cyl("bnc", (bx, by, 1.12), 0.22, 0.1, "#E2433C", 0.03); box("bnd", (bx + 0.13, by - 0.22, 0.98), (0.1, 0.05, 0.26), "#E2433C", 0.02)
    cyl("bnh", (bx, by, 1.52), 0.25, 0.04, "#3A3F58", 0.01); cyl("bnj", (bx, by, 1.66), 0.16, 0.27, "#3A3F58", 0.02)
    for z in (0.82, 0.98):
        sphere("bnb", (bx, by - 0.29, z), 0.03, "#321A38")
    _varal(-8.5, -3.9, 3.2, 2.7, 22, 0.4); _varal(-3.9, 0.55, 2.65, 2.7, 20, 0.35); _varal(0.55, 4.95, 2.65, 2.7, 20, 0.35); _varal(4.95, 9.5, 2.65, 2.7, 20, 0.35)
    sun((48, 0, -35), 0.75, "#AFC4FF")
    cam = camera(width_m=12.0, dist=9.0, height=1.5, res=(RES, int(RES * 0.62)), shift_y=0.12)
    anchor("floor_l", (-3.5, 0, 0.0)); anchor("floor_r", (3.5, 0, 0.0))
    return cam, {}


def set_ceu_neve():
    """A cidade nevada vista do alto: telhados brancos, chaminés e pinheiros lá embaixo; o trenó passa por cima."""
    global FILL
    FILL = 120
    reset(); set_world("#4A5AA8", 0.8)
    bpy.context.scene.render.film_transparent = True
    box("nchao", (0, 40, -6.6), (160, 110, 0.1), NEVE, 0)
    import random
    r = random.Random(12); cores = ("#F2C98C", "#E79B7E", "#9CCBC0", "#F0D9A8", "#D98C8C", "#B9C7E8")
    k = 0
    for y, passo, x0 in ((9, 5.4, -13.5), (15, 5.8, -17.5), (22, 6.6, -26), (31, 7.6, -34)):
        x = x0
        while x < -x0 + 1:
            _casa_neve(x, y, r.uniform(3.2, 3.9), r.uniform(1.8, 2.4), cores[k % 6], ("#C23B3B", "#2F7F8F", "#3F6FB0")[k % 3], z0=-6.5, chamine=(-1, 1)[k % 2]); k += 1
            _pinheiro(x + passo / 2, y + r.uniform(-1.5, 1.5), r.uniform(1.0, 1.5), z0=-6.5); x += passo
    for x in range(-15, 16, 5):
        point((x, 7.0, -3.5), 260, "#FFC070", 0.6); point((x + 2, 13.0, -3.0), 260, "#FFC070", 0.6)
    for x in range(-60, 61, 11):
        sphere("nmt", (x, 62, -8), 12, "#C9D6F2", scale=(1, 0.3, 0.72 + 0.2 * ((x // 11) % 2)))
    sun((40, 0, -35), 0.9, "#B9CBFF")
    return camera(width_m=12.0, dist=9.0, height=1.5, res=(RES, int(RES * 0.62)), tilt_deg=-9, shift_y=0.1), {}


LAR = (-1.75, 0.92)                           # centro e frente da lareira da sala de Natal


def set_fabrica_natal():
    """Fábrica do Papai Noel: esteira com brinquedos, máquina de embrulhar, engrenagens, estante de presentes e janelas com neve."""
    global FILL
    FILL = 270
    _comodo("#C9574B", "#F6DDB4", ("#B97848", "#AC6C3E", "#C68453"), listras="#D3675A")
    B = 1.6
    cor = ("#E2433C", "#3FA06A", "#4F8FD0", "#FFC94A", "#B77BD0", "#FF8F5A")
    for sx in (-1, 1):                        # colunas de bengala doce
        x = sx * 2.02
        cyl("cd", (x, 1.4, 1.3), 0.13, 2.5, "#FFFDF5", 0.02)
        for k in range(8):
            t = cyl("cdl", (x, 1.4, 0.25 + k * 0.32), 0.138, 0.13, "#E2433C", 0.01); t.rotation_euler = (0, 0.42, 0)
    for wx in (-1.05, 1.05):                  # janelas com noite e montinho de neve
        _janela(wx, 1.75, 0.95, 0.85, ("#3FA06A", "#FFF6DC"), ceu="#26337A", emit=0.5)
        sphere("jmo", (wx, B - 0.04, 1.36), 0.4, NEVE, scale=(1, 0.03, 0.4), emit=0.3)
    _tira("morro", "nuv")
    # engrenagens girando na parede, no meio
    for gx, gz, gr, gc, n in ((0.0, 1.95, 0.32, "#FFC94A", 10), (0.42, 1.52, 0.2, "#4FB3A8", 8), (-0.38, 1.5, 0.19, "#8FA0C8", 8)):
        cyl("ge", (gx, B - 0.09, gz), gr, 0.1, gc, 0.02, axis="Y"); cyl("gei", (gx, B - 0.15, gz), gr * 0.4, 0.06, "#7A4526", 0.02, axis="Y")
        for k in range(n):
            a = k * math.tau / n
            d = box("ged", (gx + gr * 1.08 * math.cos(a), B - 0.09, gz + gr * 1.08 * math.sin(a)), (gr * 0.3, 0.1, gr * 0.3), gc, 0.01); d.rotation_euler = (0, -a, 0)
    # esteira
    box("est", (0, 0.95, 0.62), (4.5, 0.62, 0.12), "#4B4763", 0.05); box("esb", (0, 0.63, 0.6), (4.5, 0.05, 0.2), "#FFC94A", 0.02)
    for k in range(12):
        cyl("esr", (-2.06 + k * 0.375, 0.6, 0.6), 0.055, 0.05, "#7A6FA0", 0.01, axis="Y")
    for x in (-1.9, -0.65, 0.65, 1.9):
        box("esp", (x, 0.95, 0.28), (0.12, 0.45, 0.56), "#3FA06A", 0.02)

    def pres(x, y, z, w, h, a, b):
        box("pr", (x, y, z + h / 2), (w, w * 0.8, h), a, 0.02); box("prf", (x, y, z + h / 2), (w * 0.18, w * 0.8 + 0.02, h + 0.02), b, 0.01)
        for sx in (-1, 1):
            sphere("prl", (x + sx * 0.06, y, z + h + 0.045), 0.06, b, scale=(1.2, 0.6, 0.7))
    z = 0.68
    pres(-1.95, 0.9, z, 0.34, 0.28, "#4F8FD0", "#FFD34F")
    x = -1.45                                 # ursinho
    sphere("ub", (x, 0.9, z + 0.13), 0.14, "#C68B59"); sphere("uh", (x, 0.88, z + 0.34), 0.115, "#C68B59"); sphere("uf", (x, 0.78, z + 0.32), 0.05, "#F3DDBB")
    for sx in (-1, 1):
        sphere("uo", (x + sx * 0.09, 0.88, z + 0.44), 0.045, "#C68B59"); sphere("up", (x + sx * 0.1, 0.8, z + 0.05), 0.055, "#C68B59"); sphere("ue", (x + sx * 0.04, 0.775, z + 0.37), 0.015, "#321A38")
    pres(-0.95, 0.9, z, 0.3, 0.36, "#FFC94A", "#E2433C")
    x = -0.35                                 # trenzinho
    box("tb", (x, 0.88, z + 0.12), (0.42, 0.2, 0.12), "#E2433C", 0.02); box("tc", (x - 0.13, 0.88, z + 0.25), (0.17, 0.2, 0.2), "#4F8FD0", 0.02); cyl("tf", (x + 0.12, 0.88, z + 0.23), 0.035, 0.13, "#FFC94A", 0.01, r2=0.055)
    for dx in (-0.14, 0.0, 0.14):
        cyl("tr", (x + dx, 0.77, z + 0.055), 0.055, 0.04, "#4B4763", 0.01, axis="Y")
    sphere("bo", (0.2, 0.88, z + 0.14), 0.14, "#4FB3A8"); cyl("bol", (0.2, 0.88, z + 0.14), 0.143, 0.05, "#FFFDF5", 0)
    pres(0.7, 0.9, z, 0.32, 0.26, "#3FA06A", "#FFFDF5")
    # máquina de embrulhar, à direita
    mx = 1.55
    box("mq", (mx, 1.05, 1.02), (0.95, 0.85, 0.8), "#4FB3A8", 0.08); box("mqb", (mx - 0.42, 0.95, 0.86), (0.2, 0.5, 0.36), "#321A38", 0.02)
    cyl("fun", (mx, 1.05, 1.62), 0.16, 0.42, "#FFC94A", 0.02, r2=0.36)
    cyl("mos", (mx, 0.6, 1.2), 0.14, 0.05, "#FFFDF5", 0.01, axis="Y"); d = box("mop", (mx + 0.03, 0.565, 1.24), (0.02, 0.02, 0.12), "#E2433C", 0); d.rotation_euler = (0, 0.6, 0)
    for k, c0 in enumerate(("#FF5A4A", "#FFD34F", "#58D68A")):
        sphere("mbo", (mx - 0.18 + k * 0.18, 0.62, 0.86), 0.05, c0, emit=2.0)
    # estante de presentes, à esquerda, e pilha à direita
    ex = -3.05
    for zz in (0.08, 0.72, 1.36, 2.0):
        box("etp", (ex, 1.25, zz), (1.4, 0.55, 0.06), "#8A5230", 0.01)
    for sx in (-1, 1):
        box("etl", (ex + sx * 0.7, 1.25, 1.03), (0.07, 0.55, 2.0), "#7A4526", 0.01)
    for i, zz in enumerate((0.11, 0.75, 1.39, 2.03)):
        for k in range(3):
            pres(ex - 0.42 + k * 0.42, 1.15, zz, 0.32, (0.36, 0.26, 0.42)[(i + k) % 3] * (0.8 if i == 3 else 1), cor[(i * 2 + k) % 6], cor[(i * 2 + k + 3) % 6])
    for x, y, zz, w, h, i in ((2.75, 1.1, 0, 0.62, 0.55, 0), (3.4, 1.15, 0, 0.56, 0.75, 2), (2.8, 1.1, 0.6, 0.46, 0.4, 3), (3.35, 1.15, 0.8, 0.42, 0.36, 4), (2.8, 1.1, 1.05, 0.32, 0.3, 1)):
        pres(x, y, zz, w, h, cor[i], cor[(i + 3) % 6])
    cyl("tap", (0, 0, 0.012), 2.0, 0.012, "#3FA06A", 0); cyl("tap2", (0, 0, 0.017), 1.8, 0.012, "#FFF6DC", 0); cyl("tap3", (0, 0, 0.022), 1.6, 0.012, "#D9433C", 0)
    for x in range(24):
        sphere("pis", (-4.0 + x * 0.35, B - 0.14, 2.44 - 0.07 * (x % 2)), 0.045, ("#FF5A4A", "#FFD34F", "#58D68A", "#6FB8FF")[x % 4], emit=3.5)
    set_world("#FFE9CC", 0.65)
    cam, l = _fim_comodo("#FFD49A")
    for o in bpy.context.scene.objects:
        if o.name.startswith("sun"):
            o.data.energy = 0.6
    return cam, l


def set_sala_natal():
    """Sala do Tião na noite de Natal: chaminé grande de tijolo, meias, pinheiro enfeitado, presentes e neve na janela."""
    global FILL
    FILL = 270
    _comodo("#3F8F86", "#F3E3C6", ("#A9683A", "#9C5D31", "#B87645"), listras="#4A9C92")
    B = 1.6; fx, fy = LAR
    # lareira aberta (a boca tem fundo de verdade) e chaminé até o teto
    tij = ("#C25B45", "#B5503C", "#CD6B52")
    for sx in (-1, 1):
        box("ll", (fx + sx * 0.78, 1.26, 0.62), (0.42, 0.7, 1.24), "#A94A38", 0.03)
        for j in range(5):
            box("lt", (fx + sx * 0.78 + (0.05 if j % 2 else -0.05), 0.9, 0.13 + j * 0.24), (0.3, 0.05, 0.2), tij[(j + (sx > 0)) % 3], 0.03)
    box("ltop", (fx, 1.26, 1.12), (1.98, 0.7, 0.26), "#A94A38", 0.03)
    for i in range(5):
        box("lt", (fx - 0.78 + i * 0.39, 0.9, 1.12), (0.34, 0.05, 0.18), tij[i % 3], 0.03)
    box("lfu", (fx, 1.5, 0.5), (1.2, 0.05, 1.0), "#4A2A34", 0); box("lch", (fx, 1.2, 0.02), (1.2, 0.8, 0.05), "#5B3A3E", 0)
    box("lpi", (fx, 0.72, 0.03), (2.2, 0.42, 0.08), "#8F8790", 0.03)
    box("lcm", (fx, 1.38, 1.98), (1.25, 0.5, 1.4), "#B5503C", 0.03)
    for j in range(5):
        for i in range(3):
            box("lt", (fx - 0.4 + i * 0.4 + (0.08 if j % 2 else -0.05), 1.12, 1.5 + j * 0.23), (0.33, 0.04, 0.18), tij[(i + j) % 3], 0.03)
    box("lco", (fx, 1.16, 1.3), (2.25, 0.8, 0.11), "#7A4526", 0.02)
    for k in range(21):                       # festão com bolas na prateleira
        t = k / 20; x = fx - 1.05 + 2.1 * t; z = 1.27 - 0.09 * abs(math.sin(t * math.pi * 3))
        sphere("fe", (x, 0.74, z), 0.085, ("#2F8F5B", "#3AA36A")[k % 2])
        if k % 3 == 1:
            sphere("feb", (x, 0.66, z), 0.05, ("#FFD34F", "#E2433C")[k % 2], emit=0.6)
    for i, c0 in enumerate(("#E2433C", "#3FA06A", "#E2433C")):          # meias
        x = fx - 0.78 + i * 0.78
        if i == 1:
            continue
        box("me", (x, 0.84, 0.93), (0.17, 0.09, 0.36), c0, 0.05); box("mp", (x + 0.07, 0.83, 0.74), (0.27, 0.1, 0.15), c0, 0.06); box("mb", (x, 0.83, 1.1), (0.21, 0.12, 0.1), "#FFFFFF", 0.04)
    for x, h in ((-0.75, 0.24), (-0.55, 0.17), (0.6, 0.2)):
        cyl("ve", (fx + x, 1.1, 1.36 + h / 2), 0.05, h, "#FFF6E0", 0.01); sphere("vf", (fx + x, 1.1, 1.4 + h), 0.035, "#FFC24A", scale=(0.7, 0.7, 1.5), emit=6)
    # janela com noite e neve
    wx = 0.35
    _janela(wx, 1.65, 1.2, 1.0, ("#D9433C", "#FFF6DC"), ceu="#26337A", emit=0.5)
    _tira("morro", "nuv")
    for dx, q in ((-0.3, 0.42), (0.28, 0.36)):
        sphere("jmo", (wx + dx * 1.2, B - 0.04, 1.65 - 0.52), q * 0.9, NEVE, scale=(1, 0.03, 0.5), emit=0.3)
    box("jpt", (wx, B - 0.09, 1.09), (1.34, 0.2, 0.14), "white", 0.02)
    import random
    r = random.Random(2)
    for k in range(26):
        sphere("jne", (wx + r.uniform(-0.55, 0.55), B - 0.045, 1.65 + r.uniform(-0.3, 0.46)), r.uniform(0.01, 0.02), "#FFFFFF", emit=1.2)
    # pinheiro de Natal
    px, py = 2.35, 0.95
    cyl("vaso", (px, py, 0.16), 0.24, 0.32, "#D9433C", 0.03, r2=0.29); cyl("tro", (px, py, 0.4), 0.08, 0.3, "#7A4526", 0)
    niv = ((0.82, 0.8, 0.82), (0.66, 0.72, 1.25), (0.48, 0.64, 1.64), (0.3, 0.52, 1.98))
    for q, h, z in niv:
        cyl("pina", (px, py, z), q, h, "#2F8F5B", 0.03, r2=0.08)
    for i, (q, h, z) in enumerate(niv):
        n = (11, 9, 7, 5)[i]
        for k in range(n):
            a = math.pi + math.pi * (k + 0.5) / n
            rr = q * 0.9; c0 = ("#FFD34F", "#E2433C", "#6FB8FF", "#FFF3C8")[(k + i) % 4]
            sphere("bola", (px + rr * math.cos(a), py + rr * math.sin(a), z - h * 0.36), 0.055 if k % 2 else 0.035, c0, emit=0.5 if k % 2 else 4.0)
    for k in range(5):
        a = math.pi / 2 + k * math.tau / 5
        r0 = cyl("est", (px + 0.09 * math.cos(a), py - 0.02, 2.33 + 0.09 * math.sin(a)), 0.055, 0.16, "#FFD34F", 0, r2=0.004, emit=1.5); r0.rotation_euler = (0, math.pi / 2 - a, 0)
    sphere("estm", (px, py - 0.02, 2.33), 0.075, "#FFD34F", emit=1.5)
    for x, y, w, h, c0, c1 in ((1.62, 0.75, 0.42, 0.34, "#E2433C", "#FFF3C8"), (3.05, 0.7, 0.46, 0.44, "#4F8FD0", "#FFD34F"), (3.45, 1.05, 0.36, 0.62, "#FFC94A", "#E2433C"), (1.98, 0.52, 0.3, 0.22, "#58B98A", "#FFFFFF")):
        box("pr", (x, y, h / 2), (w, w * 0.8, h), c0, 0.02); box("prf", (x, y, h / 2), (w * 0.18, w * 0.8 + 0.02, h + 0.02), c1, 0.01)
        for sx in (-1, 1):
            sphere("prl", (x + sx * 0.07, y, h + 0.05), 0.07, c1, scale=(1.2, 0.6, 0.7))
    # poltrona e quadro
    ax = -3.55
    box("pol", (ax, 0.95, 0.33), (0.8, 0.75, 0.36), "#D9433C", 0.1); box("pole", (ax, 1.25, 0.75), (0.8, 0.22, 0.95), "#D9433C", 0.13)
    for sx in (-1, 1):
        box("polb", (ax + sx * 0.42, 0.95, 0.45), (0.18, 0.8, 0.5), "#B8332E", 0.08)
    box("alm", (ax, 0.98, 0.68), (0.38, 0.16, 0.36), "#FFF6E0", 0.08)
    cyl("tap", (0.3, 0, 0.012), 1.6, 0.012, "#D9433C", 0); cyl("tap2", (0.3, 0, 0.017), 1.4, 0.012, "#FFF6DC", 0); cyl("tap3", (0.3, 0, 0.022), 1.2, 0.012, "#2F8F5B", 0)
    for x in range(24):                       # pisca-pisca no alto da parede
        sphere("pis", (-4.0 + x * 0.35, B - 0.14, 2.44 - 0.07 * (x % 2)), 0.045, ("#FF5A4A", "#FFD34F", "#58D68A", "#6FB8FF")[x % 4], emit=3.5)
    point((px, 0.1, 1.2), 25, "#FFD08A", 0.3); point((fx, 0.4, 1.5), 14, "#FFC070", 0.3)
    set_world("#FFE9CC", 0.6)
    cam, l = _fim_comodo("#FFD49A")
    for o in bpy.context.scene.objects:
        if o.name.startswith("sun"):
            o.data.energy = 0.5
    for n, p in (("boca_e", (fx - 0.57, fy, 0.05)), ("boca_t", (fx + 0.57, fy, 0.99))):
        anchor(n, p)
    return cam, l


def _lareira(fx, tij, pedra, festao=True, meias=("#E2433C", "#E2433C"), B=1.6):
    """lareira com a boca aberta e chaminé até o teto, centrada em fx"""
    for sx in (-1, 1):
        box("ll", (fx + sx * 0.78, 1.26, 0.62), (0.42, 0.7, 1.24), tij[1], 0.03)
        for j in range(4):
            box("lt", (fx + sx * 0.78 + (0.05 if j % 2 else -0.05), 0.9, 0.13 + j * 0.24), (0.3, 0.05, 0.2), tij[(j + (sx > 0)) % 3], 0.03)
    box("ltop", (fx, 1.245, 1.12), (1.98, 0.7, 0.26), tij[1], 0.03)
    for i in range(5):
        box("lt", (fx - 0.78 + i * 0.39, 0.885, 1.12), (0.34, 0.05, 0.18), tij[i % 3], 0.03)
    box("lfu", (fx, 1.5, 0.5), (1.2, 0.05, 1.0), "#4A2A34", 0); box("lch", (fx, 1.2, 0.02), (1.2, 0.8, 0.05), "#5B3A3E", 0)
    box("lpi", (fx, 0.72, 0.03), (2.2, 0.42, 0.08), "#8F8790", 0.03); box("lcm", (fx, 1.38, 1.98), (1.25, 0.5, 1.4), tij[1], 0.03)
    for j in range(5):
        for i in range(3):
            box("lt", (fx - 0.4 + i * 0.4 + (0.08 if j % 2 else -0.05), 1.12, 1.5 + j * 0.23), (0.33, 0.04, 0.18), tij[(i + j) % 3], 0.03)
    box("lco", (fx, 1.16, 1.3), (2.25, 0.8, 0.11), pedra, 0.02)
    if festao:
        for k in range(21):
            t = k / 20; x = fx - 1.05 + 2.1 * t; z = 1.27 - 0.09 * abs(math.sin(t * math.pi * 3))
            sphere("fe", (x, 0.74, z), 0.085, ("#2F8F5B", "#3AA36A")[k % 2])
            if k % 3 == 1:
                sphere("feb", (x, 0.66, z), 0.05, ("#FFD34F", "#E2433C")[k % 2], emit=0.6)
    for sx, c0 in zip((-0.78, 0.78), meias or ()):
        x = fx + sx
        box("me", (x, 0.84, 0.93), (0.17, 0.09, 0.36), c0, 0.05); box("mp", (x + 0.07, 0.83, 0.74), (0.27, 0.1, 0.15), c0, 0.06); box("mb", (x, 0.83, 1.1), (0.21, 0.12, 0.1), "#FFFFFF", 0.04)


def _arvore(px, py, k=1.0, cor="#2F8F5B", bolas=("#FFD34F", "#E2433C", "#6FB8FF", "#FFF3C8"), estrela=True):
    cyl("vaso", (px, py, 0.16 * k), 0.24 * k, 0.32 * k, "#D9433C", 0.03, r2=0.29 * k); cyl("tro", (px, py, 0.4 * k), 0.08 * k, 0.3 * k, "#7A4526", 0)
    niv = ((0.82, 0.8, 0.82), (0.66, 0.72, 1.25), (0.48, 0.64, 1.64), (0.3, 0.52, 1.98))
    for i, (q, h, z) in enumerate(niv):
        cyl("pina", (px, py, z * k), q * k, h * k, cor, 0.03, r2=0.08 * k)
        n = (11, 9, 7, 5)[i]
        for j in range(n if bolas else 0):
            a = math.pi + math.pi * (j + 0.5) / n; rr = q * 0.9 * k
            sphere("bola", (px + rr * math.cos(a), py + rr * math.sin(a), (z - h * 0.36) * k), (0.055 if j % 2 else 0.035) * k, bolas[(j + i) % len(bolas)], emit=0.5 if j % 2 else 4.0)
    if estrela:
        for j in range(5):
            a = math.pi / 2 + j * math.tau / 5
            r0 = cyl("est", (px + 0.09 * k * math.cos(a), py - 0.02, (2.33 + 0.09 * math.sin(a)) * k), 0.055 * k, 0.16 * k, "#FFD34F", 0, r2=0.004, emit=1.5); r0.rotation_euler = (0, math.pi / 2 - a, 0)
        sphere("estm", (px, py - 0.02, 2.33 * k), 0.075 * k, "#FFD34F", emit=1.5)


def _caixa(x, y, z, w, h, a, b):
    box("pr", (x, y, z + h / 2), (w, w * 0.8, h), a, 0.02); box("prf", (x, y, z + h / 2), (w * 0.18, w * 0.8 + 0.02, h + 0.02), b, 0.01)
    for sx in (-1, 1):
        sphere("prl", (x + sx * 0.06, y, z + h + 0.045), 0.06, b, scale=(1.2, 0.6, 0.7))


def _noite_janela(wx, cortina, w=1.15, h=0.95, cz=1.65):
    _janela(wx, cz, w, h, cortina, ceu="#26337A", emit=0.5); _tira("morro", "nuv")
    for dx, q in ((-0.3, 0.38), (0.28, 0.32)):
        sphere("jmo", (wx + dx * w, 1.56, cz - h * 0.52), q * 0.9, NEVE, scale=(1, 0.03, 0.5), emit=0.3)
    box("jpt", (wx, 1.51, cz - h / 2 - 0.06), (w + 0.14, 0.2, 0.14), "white", 0.02)


def _pisca(n=24, z=2.44):
    for x in range(n):
        sphere("pis", (-4.0 + x * 0.35, 1.46, z - 0.07 * (x % 2)), 0.045, ("#FF5A4A", "#FFD34F", "#58D68A", "#6FB8FF")[x % 4], emit=3.5)


def _fim_natal(cor="#FFD49A", mundo=0.6, sol=0.5):
    set_world("#FFE9CC", mundo); cam, l = _fim_comodo(cor)
    for o in bpy.context.scene.objects:
        if o.name.startswith("sun"):
            o.data.energy = sol
    return cam, l


def set_sala_nilo_natal():
    """Sala do seu Nilo na noite de Natal: azul e quieta, sem enfeite nenhum, com uma poltrona só, uma foto e um pinheirinho seco."""
    global FILL
    FILL = 235
    _comodo("#5A6FA8", "#7A5A48", ("#8A5A3C", "#7C4F34", "#966545"), listras="#647AB2", rodape="#D8C7A8")
    B = 1.6
    _lareira(-1.75, ("#8E8AA0", "#7C788F", "#9C98AE"), "#5E3A28", festao=False, meias=None)
    _noite_janela(0.35, ("#7A4A5E", "#C9B79C"))
    _quadro(-1.75, 1.78, 0.62, 0.5, "#D8B15A", "#EAD9B4"); 
    for o in bpy.context.scene.objects:
        if o.name.split(".")[0] in ("qm", "qf"):
            o.location.y -= 0.52
    sphere("ft1", (-1.85, 0.99, 1.76), 0.075, "#C98D6A", scale=(1, 0.2, 1)); sphere("ft2", (-1.64, 0.99, 1.72), 0.055, "#E0A57E", scale=(1, 0.2, 1))
    # poltrona verde, abajur e mesinha
    ax = 2.0
    box("pol", (ax, 1.0, 0.28), (0.95, 0.8, 0.56), "#3F7F6A", 0.1); box("pole", (ax, 1.32, 0.85), (0.95, 0.24, 1.1), "#3F7F6A", 0.15)
    for sx in (-1, 1):
        box("polb", (ax + sx * 0.5, 1.0, 0.41), (0.2, 0.84, 0.76), "#326856", 0.09)
    box("alm", (ax, 1.05, 0.76), (0.42, 0.16, 0.38), "#E8C46A", 0.08)
    cyl("abp", (2.95, 1.25, 0.8), 0.03, 1.6, "#5E3A28", 0); cyl("abb", (2.95, 1.25, 0.03), 0.18, 0.06, "#5E3A28", 0.01); cyl("abc", (2.95, 1.25, 1.65), 0.28, 0.36, "#FFD98A", 0.01, r2=0.16, emit=1.6)
    point((2.95, 0.85, 1.55), 45, "#FFC070", 0.25)
    # pinheirinho seco num vaso
    x = 3.6
    cyl("vz", (x, 1.0, 0.14), 0.15, 0.28, "#A65A3C", 0.02, r2=0.19); cyl("vt", (x, 1.0, 0.55), 0.025, 0.6, "#7A5A3C", 0)
    for i, (a, z, q) in enumerate(((0.9, 0.55, 0.36), (-0.9, 0.62, 0.34), (0.8, 0.74, 0.26), (-0.8, 0.8, 0.22), (0.3, 0.88, 0.16))):
        r = cyl("vg", (x + math.sin(a) * q / 2, 1.0, z + math.cos(a) * q / 2), 0.014, q, "#7A5A3C", 0); r.rotation_euler = (0, a, 0)
        sphere("vf", (x + math.sin(a) * q, 1.0, z + math.cos(a) * q), 0.06, "#8FA05A", scale=(1, 0.8, 0.7))
    sphere("vb", (x + 0.25, 0.94, 0.68), 0.06, "#E2433C", emit=0.4)
    # estante de livros, à esquerda
    box("est", (-3.45, 1.35, 0.85), (1.0, 0.42, 1.65), "#6B4330", 0.02)
    for k in range(3):
        z = 0.14 + k * 0.5; box("nicho", (-3.45, 1.13, z + 0.2), (0.88, 0.03, 0.42), "#4A2E24", 0); _livros(-3.86, z + 0.01, 10, 1.06, ("#8A3F3A", "#3F6F8A", "#C99A4A", "#5E7F5A"), 20 + k)
    cyl("tap", (0.1, 0, 0.012), 1.7, 0.012, "#7A3F4A", 0); cyl("tap2", (0.1, 0, 0.017), 1.5, 0.012, "#D8C7A8", 0); cyl("tap3", (0.1, 0, 0.022), 1.3, 0.012, "#3F5F8A", 0)
    return _fim_natal("#E9C8A0", 0.5, 0.35)


def set_quarto_davi_natal():
    """Quarto do Davi na noite de Natal: verde-água, com dinossauros, cama e pinheirinho."""
    global FILL
    FILL = 250
    _comodo("#4FAF9E", "#F2A65A", ("#C99862", "#BC8B56", "#D6A66E"), listras="#58BBA9")
    B = 1.6
    _cama(2.55, "#4F7FC0", "#F2C14A", "#FBF8F3", "#E2574C")
    _noite_janela(-0.2, ("#E2574C", "#FFF3DC"))
    # estante de brinquedos com dinossauro
    box("est", (-3.05, 1.35, 0.62), (1.5, 0.42, 1.2), "#FBF6EC", 0.02)
    for i in range(2):
        for j in range(2):
            box("nicho", (-3.4 + i * 0.7, 1.13, 0.32 + j * 0.56), (0.62, 0.03, 0.48), "#D9EDE6", 0)
    _livros(-3.66, 0.1, 7, 1.06, ("#E2574C", "#3FB8AC", "#FFD34F", "#A78BD0"), 5); sphere("bol", (-2.7, 1.04, 0.24), 0.14, "#E2574C"); cyl("bolf", (-2.7, 1.04, 0.24), 0.143, 0.05, "#FBF8F3", 0)
    for k, c0 in enumerate(("#FFD34F", "#4F8FD0", "#E2574C")):
        box("blo", (-3.5 + (k % 2) * 0.17, 1.02, 0.74 + (k // 2) * 0.16), (0.15, 0.15, 0.15), c0, 0.02)
    dx, dz = -3.0, 1.24
    sphere("db", (dx, 1.2, dz + 0.2), 0.2, "#7CC97A", scale=(1.25, 0.8, 0.85)); sphere("dc", (dx + 0.32, 1.2, dz + 0.46), 0.12, "#7CC97A", scale=(1.25, 0.9, 0.9)); r = cyl("dp", (dx + 0.23, 1.2, dz + 0.33), 0.07, 0.28, "#7CC97A", 0.01); r.rotation_euler = (0, 0.55, 0)
    r = cyl("dr", (dx - 0.32, 1.2, dz + 0.16), 0.09, 0.4, "#7CC97A", 0, r2=0.015); r.rotation_euler = (0, -1.8, 0)
    for x in (-0.12, 0.12):
        cyl("dl", (dx + x, 1.14, dz + 0.05), 0.055, 0.14, "#5FAF62", 0.01)
    sphere("do", (dx + 0.37, 1.09, dz + 0.5), 0.022, "#321A38")
    for k in range(4):
        sphere("de", (dx - 0.2 + k * 0.12, 1.2, dz + 0.36 + 0.02 * (k in (1, 2))), 0.045, "#F2C14A")
    _quadro(1.05, 1.95, 0.62, 0.5, "#FBF6EC", "#26337A"); sphere("cq", (1.05, B - 0.08, 1.95), 0.12, "#FFD34F", scale=(1, 0.1, 1))
    _arvore(-1.6, 1.15, 0.52)
    cyl("tap", (0, 0, 0.012), 1.7, 0.012, "#E2574C", 0); cyl("tap2", (0, 0, 0.017), 1.5, 0.012, "#FFF6DC", 0); cyl("tap3", (0, 0, 0.022), 1.3, 0.012, "#4F7FC0", 0)
    _pisca(); return _fim_natal("#FFD8A8", 0.5, 0.35)


def _casa_entrega(parede, listras, faixa, tij, pedra, cort, tapete, arv, fx=-1.75, ax=2.3):
    global FILL
    FILL = 260
    _comodo(parede, faixa, ("#B9703F", "#AC6336", "#C67C49"), listras=listras)
    _lareira(fx, tij, pedra); _noite_janela(0.35, cort); _arvore(ax, 0.95, 1.0, *arv)
    for i, (dx, y, w, h) in enumerate(((-0.75, 0.75, 0.4, 0.3), (0.75, 0.7, 0.44, 0.42), (1.12, 1.05, 0.36, 0.55))):
        _caixa(ax + dx, y, 0, w, h, ("#E2433C", "#4F8FD0", "#FFC94A")[i], ("#FFF3C8", "#FFD34F", "#E2433C")[i])
    for r, z, c0 in ((1.6, 0.012, tapete[0]), (1.4, 0.017, "#FFF6DC"), (1.2, 0.022, tapete[1])):
        cyl("tap", (0.3, 0, z), r, 0.012, c0, 0)
    _pisca()


def set_casa_amarela():
    """Uma das casas da entrega: amarela, com lareira branca e piano."""
    _casa_entrega("#F2B84A", "#F7C665", "#FBF6EC", ("#F3E9DA", "#E4D8C6", "#FBF5EA"), "#8A5230", ("#4F8FD0", "#FFF6DC"), ("#4F8FD0", "#F08A5A"), ("#2F8F5B",))
    x = -3.6
    box("pi", (x, 1.15, 0.6), (1.0, 0.6, 1.15), "#5E331B", 0.03); box("pit", (x, 0.85, 0.72), (1.0, 0.35, 0.07), "#7A4526", 0.02); box("pik", (x, 0.76, 0.77), (0.92, 0.18, 0.04), "#FFFDF5", 0.005)
    for k in range(7):
        box("pib", (x - 0.38 + k * 0.127, 0.82, 0.8), (0.05, 0.1, 0.03), "#321A38", 0)
    return _fim_natal()


def set_casa_vermelha():
    """Outra casa da entrega: vermelha, com lareira cinza e troféus de futebol."""
    _casa_entrega("#C24F4A", "#CB5F58", "#F3DDB8", ("#9AA3B8", "#8890A6", "#ABB3C6"), "#5E331B", ("#3FA06A", "#FFF6DC"), ("#3FA06A", "#E8B23E"), ("#5FA9B8",))
    x = -3.6
    box("ar", (x, 1.25, 0.5), (0.95, 0.5, 0.95), "#4F6FA8", 0.03); sphere("bo", (x + 0.22, 1.05, 1.14), 0.16, "#FFFDF5")
    for a, b in ((0, 0.02), (0.1, 0.07), (-0.1, 0.06), (0.02, -0.09)):
        sphere("bp", (x + 0.22 + a, 0.9 + abs(a) * 0.4, 1.14 + b), 0.04, "#321A38", scale=(1, 0.4, 1))
    cyl("tro", (x - 0.2, 1.1, 1.03), 0.09, 0.1, "#5E331B", 0.01); cyl("tr2", (x - 0.2, 1.1, 1.13), 0.03, 0.12, "#FFC94A", 0); cyl("tr3", (x - 0.2, 1.1, 1.28), 0.06, 0.2, "#FFC94A", 0.02, r2=0.13)
    return _fim_natal()


def set_casa_verde():
    """Outra casa da entrega: verde-limão e lilás, com sofá e gaiola de passarinho."""
    _casa_entrega("#9CC25A", "#A9CC6B", "#8E6BC0", ("#D98C6A", "#C97A58", "#E49C7C"), "#FBF6EC", ("#B77BD0", "#FFF6DC"), ("#8E6BC0", "#FFC94A"), ("#F3F6FF", ("#E2433C", "#B77BD0", "#FFD34F", "#6FB8FF")))
    x = -3.65
    box("so", (x, 0.95, 0.27), (0.95, 0.75, 0.5), "#F08AA0", 0.1); box("soe", (x, 1.28, 0.75), (0.95, 0.22, 0.9), "#F08AA0", 0.13); box("alm", (x, 1.0, 0.68), (0.38, 0.16, 0.36), "#FFE3A0", 0.08)
    return _fim_natal()


def set_telhado_neve():
    """Em cima do telhado, com neve: chaminé grande de tijolo, luzinhas e a rua lá embaixo."""
    global FILL
    FILL = 150
    reset(); set_world("#4A5AA8", 0.8)
    bpy.context.scene.render.film_transparent = True
    box("ntl", (0, 0.2, -0.12), (30, 4.6, 0.24), NEVE, 0.1); box("ntb", (0, 2.45, -0.34), (30, 0.2, 0.3), "#8A5230", 0.03)
    import random
    r = random.Random(4)
    for i in range(14):
        sphere("nmo", (-9 + i * 1.4, r.uniform(1.0, 2.2), -0.12), r.uniform(0.5, 0.9), NEVE, scale=(1.4, 0.7, 0.32))
    tij = ("#C25B45", "#B5503C", "#CD6B52"); cx, cy = 2.3, 1.25
    box("nch", (cx, cy, 0.7), (1.3, 0.9, 1.5), tij[1], 0.03)
    for j in range(5):
        for i in range(3):
            box("nct", (cx - 0.42 + i * 0.42 + (0.07 if j % 2 else -0.05), cy - 0.45, 0.22 + j * 0.25), (0.35, 0.05, 0.19), tij[(i + j) % 3], 0.02)
    box("ncb", (cx, cy, 1.46), (1.55, 1.12, 0.17), "#A94A38", 0.03); box("ncn", (cx, cy, 1.6), (1.62, 1.18, 0.18), NEVE, 0.08)
    for k in range(15):
        t = k / 14; sphere("npz", (-7 + 14 * t, 2.3, 0.22 - 0.1 * abs(math.sin(t * math.pi * 7))), 0.06, ("#FFD34F", "#FF6F6B", "#6FE0D0", "#FFF3C8")[k % 4], emit=4)
    cores = ("#F2C98C", "#E79B7E", "#9CCBC0", "#F0D9A8", "#D98C8C", "#B9C7E8"); k = 0
    for y, passo, x0, z0 in ((8, 5.0, -10.5, -3.4), (14, 5.8, -17.5, -3.6), (22, 6.8, -27, -3.6)):
        x = x0
        while x < -x0 + 1:
            _casa_neve(x, y, r.uniform(3.1, 3.7), r.uniform(1.8, 2.3), cores[k % 6], ("#C23B3B", "#2F7F8F", "#3F6FB0")[k % 3], z0=z0, chamine=(-1, 1)[k % 2]); k += 1
            _pinheiro(x + passo / 2, y + r.uniform(-1, 1), r.uniform(1.0, 1.5), z0=z0); x += passo
    for x in range(-9, 10, 6):
        point((x, 6.0, -0.6), 160, "#FFC070", 0.6)
    point((cx - 1.2, -0.6, 1.8), 40, "#FFC885", 0.4)
    sun((44, 0, -35), 0.85, "#B9CBFF")
    cam = camera(width_m=10.0, dist=8.0, height=1.4, res=(RES, int(RES * 0.6)), shift_y=0.1)
    anchor("floor_l", (-3.5, 0, 0.0)); anchor("floor_r", (3.5, 0, 0.0)); anchor("boca", (cx, cy - 0.45, 1.69))
    return cam, {}


def set_sala_natal_manha():
    """A sala do Tião na manhã de Natal: sol na janela e muitos presentes."""
    global FILL
    set_sala_natal(); FILL = 300
    _tira("ceu", "jmo", "jne")
    box("ceu", (0.35, 1.58, 1.65), (1.2, 0.02, 1.0), "#A8DDF8", 0, emit=1.0)
    for dx, q in ((-0.3, 0.42), (0.28, 0.36)):
        sphere("jmo", (0.35 + dx * 1.2, 1.56, 1.13), q * 0.9, "#FFFFFF", scale=(1, 0.03, 0.5), emit=0.7)
    for x, y, w, h, c0, c1 in ((1.2, 0.95, 0.44, 0.5, "#B77BD0", "#FFF3C8"), (0.75, 1.05, 0.36, 0.3, "#FFC94A", "#E2433C"), (3.85, 0.8, 0.42, 0.4, "#E2433C", "#FFF3C8")):
        _caixa(x, y, 0, w, h, c0, c1)
    set_world("#FFF6E8", 0.95)
    for o in bpy.context.scene.objects:
        if o.name.startswith("sun"):
            o.data.energy = 1.5
    return bpy.context.scene.camera, {}


def _predio(x, y, w, h, cor, moldura="#FBF6EC", vidro="#BFE6F5", topo="caixa", cols=None, loja=None):
    """prédio de cidade com janelas em grade; loja: cor do toldo no térreo"""
    d = 3.0
    box("pr", (x, y + d / 2, h / 2), (w, d, h), cor, 0.05)
    box("prt", (x, y + d / 2, h + 0.1), (w + 0.22, d + 0.22, 0.22), moldura, 0.04)
    n = cols or max(2, int(w / 0.95)); z = 1.9 if loja else 0.95; k = 0
    while z < h - 0.5:
        for i in range(n):
            wx = x - w / 2 + w * (i + 0.5) / n
            box("prj", (wx, y - 0.02, z), (0.56, 0.05, 0.72), moldura, 0)
            box("prv", (wx, y - 0.05, z), (0.44, 0.04, 0.6), "#FFE3A0" if (i * 7 + k * 5 + int(x * 3)) % 6 == 0 else vidro, 0, rough=0.25, emit=0.25)
        z += 1.08; k += 1
    if loja:
        box("prl", (x, y - 0.03, 0.62), (w * 0.86, 0.06, 1.0), "#DDF3FA", 0.02, rough=0.2, emit=0.3)
        for i in range(8):
            q = box("prd", (x - w * 0.45 + w * 0.9 * (i + 0.5) / 8, y - 0.34, 1.3), (w * 0.9 / 8, 0.75, 0.06), loja if i % 2 else "#FFFFFF", 0.01)
            q.rotation_euler = (math.radians(24), 0, 0)
    if topo == "agua":
        cyl("cxa", (x + w * 0.18, y + 1.2, h + 1.0), 0.5, 0.9, "#A8622F", 0.03); cyl("cxt", (x + w * 0.18, y + 1.2, h + 1.62), 0.58, 0.4, "#7A4526", 0.02, r2=0.05)
        for sx in (-0.32, 0.32):
            box("cxp", (x + w * 0.18 + sx, y + 1.0, h + 0.4), (0.07, 0.07, 0.7), "#5B3A2B", 0)
    elif topo == "antena":
        cyl("ant", (x, y + 1.2, h + 1.1), 0.05, 2.0, "#3A3F58", 0); sphere("anb", (x, y + 1.2, h + 2.15), 0.13, "#FF5A4A", emit=2)
    else:
        box("cxs", (x - w * 0.2, y + 1.3, h + 0.45), (w * 0.35, 1.0, 0.6), moldura, 0.04)


def _carro(x, y, cor):
    box("ca", (x, y, 0.5), (2.1, 0.95, 0.5), cor, 0.16); box("cb", (x - 0.08, y, 0.9), (1.25, 0.85, 0.46), cor, 0.16)
    for dx in (-0.36, 0.22):
        box("cj", (x + dx, y - 0.44, 0.92), (0.46, 0.03, 0.28), "#CDEBF5", 0.03, rough=0.2)
    for dx in (-0.65, 0.65):
        cyl("cr", (x + dx, y - 0.46, 0.25), 0.25, 0.14, "#2B2A3A", 0.03, axis="Y"); cyl("cc", (x + dx, y - 0.54, 0.25), 0.11, 0.04, "#E9E4EC", 0.01, axis="Y")
    sphere("cf", (x + 1.03, y - 0.28, 0.52), 0.09, "#FFF3B0", emit=1.2)


PREDIOS = ((-10.2, 6.0, 3.6, 7.4, "#F2A65A", "agua", "#3FB8AC"), (-6.4, 6.3, 3.3, 5.0, "#5FB7D4", "caixa", "#E2433C"), (-2.9, 6.0, 3.1, 8.2, "#E9796B", "antena", "#FFC94A"),
     (0.5, 6.4, 3.0, 4.2, "#FFD071", "caixa", "#6B5B95"), (3.9, 6.0, 3.3, 7.0, "#7FC8A9", "agua", "#E2433C"), (7.4, 6.3, 3.2, 5.4, "#B99BDD", "caixa", "#3E7FD0"), (11.0, 6.0, 3.6, 8.0, "#F08FA6", "antena", "#FFC94A"))
PARTES_PREDIO = ("pr", "prt", "prj", "prv", "prl", "prd", "cxa", "cxt", "cxp", "cxs", "ant", "anb")


def set_cidade():
    """Avenida colorida no meio da cidade, com prédios altos; larga, para caber um monstro gigante. Céu recortado."""
    global FILL
    FILL = 420
    reset(); set_world("#BFE3F7", 0.95)
    bpy.context.scene.render.film_transparent = True
    box("rua", (0, -2.0, -0.05), (70, 9.4, 0.1), "#6E6A86", 0)
    for i in range(-12, 13):
        box("fx", (i * 2.4, -1.7, 0.004), (1.3, 0.16, 0.012), "#FFF3C8", 0)
    box("mf", (0, 2.72, 0.05), (70, 0.16, 0.16), "#FBF6EC", 0.02); box("cal", (0, 4.4, 0.03), (70, 3.3, 0.14), "#D9CFE0", 0.01)
    for i in range(-14, 15):
        box("clj", (i * 1.6, 4.4, 0.102), (0.03, 3.3, 0.004), "#BDB2C8", 0)
    for x, y, w, h, c, t, l in PREDIOS:
        _predio(x, y, w, h, c, topo=t, loja=l)
    for x, h, c in ((-13, 13, "#9DB4DE"), (-8.6, 10.5, "#A9C3E8"), (-4.2, 14, "#93A9D8"), (0.6, 11, "#B4C6EC"), (5.2, 13.5, "#9DB4DE"), (9.6, 10.8, "#A9C3E8"), (14, 13.5, "#93A9D8")):
        _predio(x, 15, 3.8, h, c, moldura="#C9D8F4", vidro="#D9ECFA")
    for x in (-8.2, -4.7, 2.2, 5.7, 9.2):
        cyl("av", (x, 3.7, 0.55), 0.09, 1.0, "#8A5230", 0.01)
        for dx, z, r in ((0, 1.65, 0.62), (-0.36, 1.35, 0.44), (0.36, 1.35, 0.44)):
            sphere("avf", (x + dx, 3.7, z), r, "#54B36A")
    for x in (-6.5, 0.4, 7.5):
        cyl("ps", (x, 3.0, 1.75), 0.055, 3.5, "#3A3F58", 0); sphere("pg", (x, 3.0, 3.55), 0.2, "#FFF3C8", emit=1.5)
    _carro(-9.4, 2.0, "#E2433C"); _carro(8.9, 2.0, "#FFC94A")
    cyl("hi", (-1.6, 3.0, 0.42), 0.14, 0.62, "#E2433C", 0.03); sphere("hj", (-1.6, 3.0, 0.76), 0.15, "#E2433C")
    sun((46, 0, -38), 3.0, "#FFF0D2")
    cam = camera(width_m=14.0, dist=11.0, height=1.9, res=(RES, int(RES * 0.72)), shift_y=0.14)
    anchor("floor_l", (-3.5, 0, 0.0)); anchor("floor_r", (3.5, 0, 0.0))
    return cam, {}


def _nova_colecao(nome):
    """coleção-camada: o que estiver nela é renderizado à parte, com transparência"""
    c = bpy.data.collections.new(nome); bpy.context.scene.collection.children.link(c); return c


def _para_camada(antes, col):
    for o in [o for o in bpy.context.scene.objects if o not in antes and o.type == "MESH"]:
        for q in list(o.users_collection):
            q.objects.unlink(o)
        col.objects.link(o)


def _toco(x, y, w, cor, seed=1):
    """o que sobra do prédio: paredes quebradas, vergalhões e entulho"""
    import random
    r = random.Random(seed); n = int(w / 0.42)
    for i in range(n):
        h = 0.55 + 1.25 * r.random() ** 1.6 + (0.7 if i in (0, n - 1) else 0)
        box("tc", (x - w / 2 + 0.06 + (w - 0.12) * (i + 0.5) / n, y + 0.9, h / 2), (w / n + 0.01, 0.4, h), cor, 0.02)
        if i % 3 == 1:
            cyl("tv", (x - w / 2 + w * (i + 0.5) / n, y + 0.9, h + 0.18), 0.02, 0.5, "#5B4A55", 0)
    box("tf", (x, y + 2.4, 0.5), (w, 0.2, 1.0), cor, 0.03)
    for i in range(16):
        k = r.uniform(0.14, 0.42); o = box("te", (x + r.uniform(-w * 0.42, w * 0.42), y + r.uniform(0.25, 0.65), k * 0.4), (k, k, k * 0.8), (cor, "#C9C0D2", "#B5ABC2", cor)[i % 4], 0.04)
        o.rotation_euler = (r.uniform(-0.6, 0.6), r.uniform(-0.6, 0.6), r.uniform(0, 3))


def set_cidade_q():
    """A mesma avenida com cinco prédios em camadas (p1 a p5) que podem cair; por trás ficam os tocos quebrados."""
    set_cidade()
    for o in list(bpy.context.scene.objects):
        if o.type == "MESH" and o.name.split(".")[0] in PARTES_PREDIO and o.location.y < 13:
            bpy.data.objects.remove(o, do_unlink=True)
    camadas = {}
    for i, (x, y, w, h, c, t, l) in enumerate(PREDIOS):
        if 1 <= i <= 5:
            _toco(x, y, w, c, i)
            antes = set(bpy.context.scene.objects); _predio(x, y, w, h, c, topo=t, loja=l)
            col = _nova_colecao(f"p{i}"); _para_camada(antes, col); camadas[f"p{i}"] = col
        else:
            _predio(x, y, w, h, c, topo=t, loja=l)
    col = _nova_colecao("frente")               # árvores, postes, hidrante: ficam na frente dos prédios
    for o in list(bpy.context.scene.objects):
        if o.type == "MESH" and o.name.split(".")[0] in ("av", "avf", "ps", "pg", "hi", "hj"):
            for q in list(o.users_collection):
                q.objects.unlink(o)
            col.objects.link(o)
    camadas["frente"] = col
    return bpy.context.scene.camera, camadas


def _sala_do_sofa(cortina):
    """a sala da Dona Cida do EP07: cortina amarela (ou só o varão, quando ela some) e o sofá numa camada à parte, para poder voar"""
    global _janela
    velha = _janela

    def janela(cx, cz, w, h, cores, B=1.6, **kw):
        antes = set(bpy.context.scene.objects)
        velha(cx, cz, w, h, ("#FFC42E", "#FFD86B"), B, **kw)
        if not cortina:
            for o in [o for o in bpy.context.scene.objects if o not in antes and o.name.split(".")[0] == "curt"]:
                bpy.data.objects.remove(o, do_unlink=True)
    _janela = janela
    set_sala_cida(); _janela = velha
    col = _nova_colecao("sofa")
    for o in list(bpy.context.scene.objects):
        if o.type == "MESH" and o.name.split(".")[0] in ("sofa", "sofe", "sofb", "alma", "flor"):
            for q in list(o.users_collection):
                q.objects.unlink(o)
            col.objects.link(o)
    return bpy.context.scene.camera, {"sofa": col}


def set_sala_heroi():
    return _sala_do_sofa(True)


def set_sala_sem_cortina():
    return _sala_do_sofa(False)


def set_terraco():
    """Terraço de um prédio alto, com a cidade lá atrás; céu recortado."""
    global FILL
    FILL = 330
    reset(); set_world("#FFD9C2", 0.85)
    bpy.context.scene.render.film_transparent = True
    box("te1", (0, 0.2, -0.1), (30, 5.6, 0.2), "#C98F7A", 0)
    for i in range(-12, 13):
        box("te2", (i * 1.1, 0.2, 0.003), (0.03, 5.6, 0.008), "#B57B69", 0)
    for j in range(5):
        box("te3", (0, -2.2 + j * 1.1, 0.003), (30, 0.03, 0.008), "#B57B69", 0)
    box("tm", (0, 2.95, 0.33), (30, 0.3, 0.66), "#F4E3D3", 0.03); box("tm2", (0, 2.95, 0.7), (30, 0.46, 0.12), "#E9796B", 0.03)
    # casinha da escada
    box("es", (2.95, 2.0, 1.2), (1.9, 1.5, 2.4), "#7FC8A9", 0.04); box("es2", (2.95, 2.0, 2.48), (2.2, 1.8, 0.16), "#FBF6EC", 0.04)
    box("ep", (2.75, 1.23, 0.95), (0.95, 0.06, 1.9), "#3E6FB0", 0.03); sphere("em", (3.1, 1.16, 0.95), 0.05, "#FFC94A")
    # caixa d'água, varal de roupa, vasos e antena
    for sx in (-0.45, 0.45):
        for sy in (-0.3, 0.3):
            box("cp", (-3.35 + sx, 2.0 + sy, 0.55), (0.09, 0.09, 1.1), "#5B3A2B", 0)
    cyl("ca", (-3.35, 2.0, 1.75), 0.72, 1.3, "#A8622F", 0.03); cyl("ct", (-3.35, 2.0, 2.65), 0.82, 0.5, "#7A4526", 0.02, r2=0.06)
    for z in (1.35, 1.75, 2.15):
        cyl("cc", (-3.35, 2.0, z), 0.735, 0.05, "#5B3A2B", 0)
    for x in (-2.0, 1.3):
        cyl("vp", (x, 2.3, 0.85), 0.035, 1.7, "#6E6A86", 0)
    cyl("vf", (-0.35, 2.3, 1.62), 0.012, 3.3, "#FBF6EC", 0, axis="X")
    for i, (cor, w, h) in enumerate((("#6FB8FF", 0.5, 0.62), ("#FFD34F", 0.42, 0.5), ("#F08FA6", 0.55, 0.7), ("#FBF6EC", 0.5, 0.55), ("#B99BDD", 0.4, 0.62))):
        box("vr", (-1.6 + i * 0.62, 2.3, 1.6 - h / 2), (w, 0.03, h), cor, 0.02)
    for x, s in ((1.75, 0.5), (-2.45, 0.42)):
        plant(x, 1.6, s)
    for x, h, c in ((-13, 5.4, "#F2A65A"), (-9.2, 3.6, "#5FB7D4"), (-5.6, 5.0, "#E9796B"), (-1.9, 3.0, "#FFD071"), (1.9, 4.5, "#B99BDD"), (5.6, 3.4, "#F08FA6"), (9.2, 5.6, "#7FC8A9"), (13, 4.2, "#5FB7D4")):
        _predio(x, 9.5, 3.3, h + 3, c); _baixa("pr", 3.0); _baixa("cx", 3.0)
    for x, h, c in ((-12, 6.4, "#C7A8D8"), (-7.4, 8.0, "#D3A9C9"), (-3.4, 6.2, "#C7A8D8"), (0.2, 7.6, "#D3A9C9"), (4.2, 6.6, "#C7A8D8"), (8.2, 8.2, "#D3A9C9"), (12.6, 6.6, "#C7A8D8")):
        _predio(x, 18, 3.9, h + 3, c, moldura="#E8D2E6", vidro="#FFE9C9"); _baixa("pr", 3.0); _baixa("cx", 3.0)
    sun((50, 0, -52), 2.6, "#FFD2A0")
    cam = camera(width_m=8.0, dist=7.0, height=1.5, res=(RES, int(RES * 0.68)), shift_y=0.13)
    anchor("floor_l", (-3, 0, 0.0)); anchor("floor_r", (3, 0, 0.0))
    return cam, {}


def _baixa(prefixo, dz):
    """desce o último prédio criado (visto de cima, só aparecem os andares altos)"""
    for o in bpy.context.scene.objects:
        if o.name.startswith(prefixo) and not o.get("baixo") and o.type == "MESH":
            o.location.z -= dz; o["baixo"] = 1


def set_ceu_cidade():
    """O alto da cidade: telhados coloridos embaixo e muito céu, para voar. Mais larga que a tela."""
    global FILL
    FILL = 380
    reset(); set_world("#BFE3F7", 0.95)
    bpy.context.scene.render.film_transparent = True
    for x, y, w, h, c, t in ((-8.2, 3.0, 3.2, 0.9, "#7FC8A9", "agua"), (-4.6, 3.4, 3.2, 0.3, "#F08FA6", "caixa"), (-1.1, 3.0, 3.1, 1.0, "#FFD071", "antena"), (2.4, 3.4, 3.1, 0.2, "#5FB7D4", "caixa"), (5.8, 3.0, 3.2, 0.8, "#E9796B", "agua"), (9.2, 3.4, 3.2, 0.4, "#B99BDD", "caixa")):
        _predio(x, y, w, h + 6, c, topo=t); _baixa("pr", 6.0); _baixa("c", 6.0); _baixa("an", 6.0)
    for x, h, c in ((-13, 2.0, "#9DB4DE"), (-9, 1.2, "#A9C3E8"), (-5.0, 2.3, "#93A9D8"), (-0.8, 1.4, "#B4C6EC"), (3.4, 2.4, "#9DB4DE"), (7.6, 1.3, "#A9C3E8"), (12, 2.1, "#93A9D8")):
        _predio(x, 12, 3.6, h + 6, c, moldura="#C9D8F4", vidro="#D9ECFA"); _baixa("pr", 6.0); _baixa("c", 6.0)
    sun((46, 0, -38), 3.0, "#FFF0D2")
    cam = camera(width_m=14.0, dist=11.0, height=2.6, res=(RES, int(RES * 0.72)), shift_y=0.12)
    anchor("floor_l", (-3.5, 0, 0.0)); anchor("floor_r", (3.5, 0, 0.0))
    return cam, {}



SETS = {
    "cidade": set_cidade, "cidade_q": set_cidade_q, "terraco": set_terraco, "sala_heroi": set_sala_heroi, "sala_sem_cortina": set_sala_sem_cortina, "ceu_cidade": set_ceu_cidade,
    "sala_nilo_natal": set_sala_nilo_natal, "quarto_davi_natal": set_quarto_davi_natal, "casa_amarela": set_casa_amarela, "casa_vermelha": set_casa_vermelha,
    "casa_verde": set_casa_verde, "telhado_neve": set_telhado_neve, "sala_natal_manha": set_sala_natal_manha,
    "vila_neve": set_vila_neve, "ceu_neve": set_ceu_neve, "sala_natal": set_sala_natal, "fabrica_natal": set_fabrica_natal,
    "maternidade": set_maternidade,
    "pista_avo": set_pista_avo, "casa_avo": set_casa_avo, "ringue_avo": set_ringue_avo, "academia_avo": set_academia_avo, "corredor_escola": set_corredor_escola,
    "vila_festa": set_vila_festa, "quintal": set_quintal, "sala_noite": set_sala_noite,
    "quarto": set_quarto, "cozinha": set_cozinha, "sala": set_sala, "casa_antes": set_casa_antes, "casa_depois": set_casa_depois, "vila": set_vila, "rua": set_rua,
    "praca_dia": set_praca_dia, "praca_noite": set_praca_noite,
    "quarto_tiao": set_quarto_tiao, "quarto_bia": set_quarto_bia, "sala_cida": set_sala_cida, "escola": set_escola,
    "praca_fonte": set_praca_fonte, "parquinho": set_parquinho,
}


def render(path):
    bpy.context.scene.render.filepath = path
    bpy.ops.render.render(write_still=True)


def main():
    cam, layers = SETS[SET]()
    sc = bpy.context.scene
    if arg("--vivo"):                  # cores vivas (EP03)
        sc.view_settings.view_transform = "Standard"
        sc.view_settings.look = "None"
        sc.view_settings.exposure = float(arg("--vivo"))
    outdir = os.path.join(ROOT, "assets", "sets")
    os.makedirs(outdir, exist_ok=True)
    os.makedirs(os.path.join(ROOT, "blender", "blend"), exist_ok=True)
    meta = project_all(cam)
    meta["_px_per_m_y"] = {str(y): px_per_m_at(cam, y) for y in (0, 3, 6, 11)}
    with open(os.path.join(outdir, f"{SET}.json"), "w") as f:
        json.dump(meta, f, indent=1)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, "blender", "blend", f"{SET}.blend"))
    if arg("--meta-only"):
        return
    names = list(layers.keys())
    # fundo: esconde camadas
    for n, c in layers.items():
        c.hide_render = True
    render(os.path.join(outdir, f"{SET}.png"))
    # camadas com alfa, mesma câmera; o resto vira "holdout" via film_transparent + esconder
    if names:
        sc.render.film_transparent = True
        others = [o for o in sc.objects if o.type == "MESH" and not any(o.name in c.objects for c in layers.values())]
        for o in others:
            o.hide_render = True
        for n in names:
            for m, c in layers.items():
                c.hide_render = (m != n)
            render(os.path.join(outdir, f"{SET}_{n}.png"))


if __name__ == "__main__":
    main()
