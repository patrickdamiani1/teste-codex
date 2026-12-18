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
    sc.cycles.use_denoising = False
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


SETS = {
    "quarto": set_quarto, "cozinha": set_cozinha, "sala": set_sala, "rua": set_rua,
    "praca_dia": set_praca_dia, "praca_noite": set_praca_noite,
}


def render(path):
    bpy.context.scene.render.filepath = path
    bpy.ops.render.render(write_still=True)


def main():
    cam, layers = SETS[SET]()
    sc = bpy.context.scene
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


main()
