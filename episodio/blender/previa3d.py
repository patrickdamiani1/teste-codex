"""Prévia 3D de 10 s: Tião em 3D (mesmo desenho do 2D: cores, cabelo cacheado, pijama) no quarto 3D.

  blender -b blender/blend/quarto.blend -P blender/previa3d.py -- [--frames 1-317] [--res 1280] [--samples 24]
Saída: build/previa3d/f_####.png. Animação sincronizada com build/previa3d/anim.json.
"""
import bpy, sys, os, json, math
from mathutils import Vector, Euler

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
def arg(n, d):
    return argv[argv.index(n) + 1] if n in argv else d
A = json.load(open(os.path.join(ROOT, "build", "previa3d", "anim.json")))
FPS = 30
sc = bpy.context.scene
sc.render.fps = FPS


def lin(h):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c] + [1]


_mats = {}
def mat(h, rough=0.55, sss=0.0, sheen=0.0):
    k = (h, rough, sss, sheen)
    if k in _mats:
        return _mats[k]
    m = bpy.data.materials.new("p3d_" + h)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = lin(h)
    b.inputs["Roughness"].default_value = rough
    if sss:
        b.inputs["Subsurface Weight"].default_value = sss
        b.inputs["Subsurface Radius"].default_value = (1.0, 0.35, 0.2)
        b.inputs["Subsurface Scale"].default_value = 0.02
    if sheen:
        b.inputs["Sheen Weight"].default_value = sheen
    _mats[k] = m
    return m


def _new(o, h, parent=None, **mk):
    o.data.materials.append(mat(h, **mk))
    for p in o.data.polygons:
        p.use_smooth = True
    if parent:
        o.parent = parent
    return o


def sphere(loc, r, h=None, parent=None, scale=(1, 1, 1), seg=32, **mk):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2, radius=r, location=loc)
    o = bpy.context.object
    o.scale = scale
    return _new(o, h, parent, **mk) if h else o


def capsule(a, b, r, h=None, parent=None, r2=None, **mk):
    """cápsula (cone arredondado se r2) como malha única, já fundida."""
    a, b = Vector(a), Vector(b)
    d = b - a
    bpy.ops.mesh.primitive_cone_add(vertices=32, radius1=r, radius2=r2 or r, depth=d.length, location=(a + b) / 2)
    c = bpy.context.object
    c.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    parts = [c, sphere(a, r), sphere(b, r2 or r)]
    o = fuse(parts, 0.008)
    return _new(o, h, parent, **mk) if h else o


def fuse(parts, voxel=0.01, smooth=4):
    """junta peças e funde numa malha lisa (sem emendas)."""
    bpy.ops.object.select_all(action="DESELECT")
    for p in parts:
        p.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    if len(parts) > 1:
        bpy.ops.object.join()
    o = bpy.context.object
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    r = o.modifiers.new("r", "REMESH"); r.mode = "VOXEL"; r.voxel_size = voxel
    bpy.ops.object.modifier_apply(modifier="r")
    if smooth:
        sm = o.modifiers.new("s", "SMOOTH"); sm.iterations = smooth; sm.factor = 0.8
        bpy.ops.object.modifier_apply(modifier="s")
    return o


def place(o, parent, h, **mk):
    """move a malha (em coordenadas do mundo) para baixo de um 'osso' sem deslocar."""
    mw = o.matrix_world.copy()
    o.parent = parent
    o.matrix_world = mw
    return _new(o, h, None, **mk)


def empty(name, loc, parent=None):
    e = bpy.data.objects.new(name, None)
    sc.collection.objects.link(e)
    e.location = loc
    if parent:
        e.parent = parent
    return e


def key(o, f, **kw):
    for k, v in kw.items():
        setattr(o, k, v)
        o.keyframe_insert(k, frame=f)


obj = lambda o, h, parent=None, rough=0.55: _new(o, h, parent, rough=rough)

# ------------------------------------------------------------------ Tião (mesmo desenho da ficha, em 3D)
SKIN, HAIR, TOP, BOT, SHOE, CHEEK, INK = "#F6CDB3", "#4A2817", "#F07D6A", "#2FAFA3", "#FBF8F3", "#F09A8C", "#321A38"
SK = dict(rough=0.45, sss=0.25)
CL = dict(rough=0.8, sheen=0.4)
X0, Y0 = 0.55, -0.35
# esqueleto (empties) montado em pé, depois tudo é preso ao osso certo
root = empty("tiao", (X0, Y0, 0))
bpy.context.view_layer.update()
hips = empty("hips", (X0, Y0, 0.50))
chest = empty("chest", (X0, Y0, 0.50))
neck = empty("neck", (X0, Y0, 0.86))
head = empty("head", (X0, Y0, 1.08))
sh = {s: empty(f"sh{s}", (X0 + s * 0.15, Y0, 0.80)) for s in (-1, 1)}
el = {s: empty(f"el{s}", (X0 + s * 0.19, Y0, 0.61)) for s in (-1, 1)}
bpy.context.view_layer.update()
for o, p in [(hips, root), (chest, hips), (neck, chest), (head, neck)] + [(sh[s], chest) for s in (-1, 1)] + [(el[s], sh[s]) for s in (-1, 1)]:
    mw = o.matrix_world.copy(); o.parent = p; o.matrix_world = mw
bpy.context.view_layer.update()
x, y = X0, Y0
# pernas finas, meias e tênis brancos com sola escura
for s in (-1, 1):
    lx = x + s * 0.065
    place(capsule((lx, y, 0.42), (lx, y, 0.09), 0.034, r2=0.03), hips, SKIN, **SK)
    place(capsule((lx, y, 0.11), (lx, y, 0.06), 0.034), hips, SHOE, rough=0.6)
    sh_ = fuse([sphere((lx, y - 0.03, 0.045), 0.06, scale=(0.85, 1.55, 0.6)),
                sphere((lx, y - 0.075, 0.04), 0.05, scale=(1, 1, 0.75))], 0.008, 3)
    place(sh_, hips, SHOE, rough=0.5)
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.058, depth=0.022, location=(lx, y - 0.045, 0.011))
    so = bpy.context.object; so.scale = (0.95, 1.7, 1)
    place(so, hips, INK, rough=0.7)
# bermuda turquesa
shorts = fuse([sphere((x, y, 0.47), 0.15, scale=(1, 0.75, 0.6))] +
              [capsule((x + s * 0.07, y, 0.46), (x + s * 0.075, y, 0.32), 0.07, r2=0.072) for s in (-1, 1)], 0.01, 3)
place(shorts, hips, BOT, **CL)
# moletom coral com capuz e cordões
hood = fuse([sphere((x, y, 0.64), 0.17, scale=(1, 0.74, 1.15)),
             sphere((x, y + 0.01, 0.78), 0.15, scale=(1.05, 0.8, 0.5)),
             sphere((x, y + 0.04, 0.84), 0.11, scale=(1.2, 0.9, 0.45)),
             sphere((x, y, 0.5), 0.165, scale=(1, 0.76, 0.35))], 0.01, 4)
place(hood, chest, TOP, **CL)
for s in (-1, 1):
    place(capsule((x + s * 0.035, y - 0.128, 0.79), (x + s * 0.04, y - 0.13, 0.69), 0.008), chest, SHOE, rough=0.5)
place(capsule((x - 0.11, y - 0.125, 0.55), (x + 0.11, y - 0.125, 0.55), 0.012), chest, "#D9705F", **CL)  # bolso
# braços: manga (ombro->cotovelo), antebraço com punho, mão
hands = {}
for s in (-1, 1):
    place(capsule((x + s * 0.15, y, 0.79), (x + s * 0.19, y, 0.61), 0.045, r2=0.04), sh[s], TOP, **CL)
    place(capsule((x + s * 0.19, y, 0.61), (x + s * 0.2, y, 0.46), 0.04, r2=0.037), el[s], TOP, **CL)
    hd = fuse([sphere((x + s * 0.2, y - 0.005, 0.41), 0.045, scale=(0.75, 0.9, 1.1)),
               capsule((x + s * 0.2 - s * 0.02, y - 0.035, 0.43), (x + s * 0.2 - s * 0.03, y - 0.05, 0.39), 0.014)], 0.006, 3)
    hands[s] = place(hd, el[s], SKIN, **SK)
# pescoço e cabeça grande (proporção da ficha)
place(capsule((x, y, 0.84), (x, y, 0.92), 0.04), neck, SKIN, **SK)
skull = fuse([sphere((x, y, 1.08), 0.2, scale=(1, 0.93, 1)),
              sphere((x, y - 0.03, 0.98), 0.15, scale=(1, 0.9, 0.8)),
              sphere((x, y - 0.19, 1.04), 0.03, scale=(1, 0.8, 0.85))] +              # nariz
             [sphere((x + s * 0.198, y + 0.01, 1.06), 0.045, scale=(0.45, 0.75, 1)) for s in (-1, 1)], 0.007, 4)
place(skull, head, SKIN, **SK)
for s in (-1, 1):
    place(sphere((x + s * 0.11, y - 0.165, 1.0), 0.04, scale=(1, 0.35, 0.65), seg=24), head, CHEEK, rough=0.6)
# olhos grandes: branco, íris castanha, pupila e brilho
eyes = []
for s in (-1, 1):
    e = empty(f"eye{s}", (x + s * 0.075, y - 0.15, 1.1), None)
    bpy.context.view_layer.update()
    mw = e.matrix_world.copy(); e.parent = head; e.matrix_world = mw
    sphere((0, 0, 0), 0.062, "#FFFDF8", e, scale=(0.9, 0.7, 1.05), rough=0.15)
    sphere((0, -0.04, -0.004), 0.034, "#5A3A2A", e, scale=(1, 0.45, 1.08), rough=0.1)
    sphere((0, -0.052, -0.004), 0.019, "#1E1018", e, scale=(1, 0.4, 1.05), rough=0.05)
    sphere((-0.012, -0.059, 0.012), 0.008, "#FFFFFF", e, scale=(1, 0.5, 1), seg=12, rough=0.05)
    eyes.append(e)
    place(capsule((x + s * 0.045, y - 0.18, 1.2), (x + s * 0.11, y - 0.165, 1.19), 0.012), head, HAIR, rough=0.7)
mouth = sphere((x, y - 0.178, 0.955), 0.04, "#5A2436", None, scale=(1, 0.35, 0.22), seg=24, rough=0.4)
bpy.context.view_layer.update()
mw = mouth.matrix_world.copy(); mouth.parent = head; mouth.matrix_world = mw
MOUTH_S = tuple(mouth.scale)
# cabelo castanho cacheado: dezenas de cachos fundidos numa massa só
import random
random.seed(5)
curls = []
for i in range(120):
    th = random.uniform(0, 2 * math.pi)
    ph = random.uniform(0.0, 1.45)
    if math.sin(th) < -0.35 and ph > 0.62:       # deixa a testa e o rosto livres
        continue
    if abs(math.cos(th)) > 0.85 and ph > 1.25:   # deixa as orelhas aparecendo
        continue
    r = 0.2
    p = (x + r * math.sin(ph) * math.cos(th), y + r * 0.93 * math.sin(ph) * math.sin(th) + 0.01, 1.1 + r * math.cos(ph))
    curls.append(sphere(p, random.uniform(0.04, 0.07), seg=16))
for i in range(9):                                 # franja de cachinhos na testa
    a = -0.6 + i * 0.15
    curls.append(sphere((x + 0.16 * math.sin(a), y - 0.15 * math.cos(a) - 0.01, 1.25 - 0.02 * abs(a)), 0.045, seg=16))
place(fuse(curls, 0.006, 0), head, HAIR, rough=0.5, sheen=0.3)
# lápis amarelo atrás da orelha
pen = capsule((x + 0.2, y + 0.05, 1.17), (x + 0.24, y - 0.09, 1.1), 0.011)
place(pen, head, "#FFC94A", rough=0.4)
place(sphere((x + 0.243, y - 0.1, 1.097), 0.012, seg=12), head, "#F3D9B8", rough=0.6)

# ------------------------------------------------------------------ objetos no teto e ventilador
CEIL = 2.70
clock = empty("clock", (0.05, 0.25, CEIL - 0.1))
bpy.ops.mesh.primitive_cylinder_add(vertices=40, radius=0.14, depth=0.08, location=(0, 0, 0))
cb = obj(bpy.context.object, "#E8574F", clock, 0.35)
cb.rotation_euler = (math.radians(90), 0, 0)
bpy.ops.mesh.primitive_cylinder_add(vertices=40, radius=0.115, depth=0.01, location=(0, -0.042, 0))
cf = obj(bpy.context.object, "#FFFDF8", clock)
cf.rotation_euler = (math.radians(90), 0, 0)
for s in (-1, 1):
    sphere((s * 0.1, 0, 0.14), 0.05, "#FFC94A", clock, scale=(1, 1, 0.6))     # sinos (de ponta-cabeça)
    capsule((s * 0.09, 0, -0.12), (s * 0.12, 0, -0.17), 0.012, INK, clock)
capsule((0, -0.05, 0), (0, -0.05, 0.08), 0.007, INK, clock)
capsule((0, -0.05, 0), (0.05, -0.05, 0), 0.007, INK, clock)
clock.rotation_euler = (0, math.radians(180), 0)    # de ponta-cabeça, grudado no teto
clock.location.z = CEIL - 0.17
bpy.ops.mesh.primitive_cube_add(size=1, location=(-0.75, 0.35, CEIL - 0.08))
pil = obj(bpy.context.object, "#F7F1FA", None, 0.7)
pil.scale = (0.62, 0.4, 0.15)
bev = pil.modifiers.new("b", "BEVEL"); bev.width = 0.06; bev.segments = 6
pil.modifiers.new("s", "SUBSURF").levels = 2
pil.rotation_euler = (0, 0, math.radians(12))
fan = empty("fan", (0.6, 0.0, 2.33))
for i in range(4):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0))
    b = obj(bpy.context.object, "#C9B79C", fan)
    b.scale = (0.55, 0.12, 0.015)
    b.location = (0.33 * math.cos(i * math.pi / 2), 0.33 * math.sin(i * math.pi / 2), 0)
    b.rotation_euler = (0, 0, i * math.pi / 2)

# ------------------------------------------------------------------ animação
F = lambda t: int(round(t * FPS)) + 1
N = int(A["dur"] * FPS)
key(fan, 1, rotation_euler=Euler((0, 0, 0)))
key(fan, N, rotation_euler=Euler((0, 0, N / FPS * 2.4 * math.tau / 6)))
for fc in fan.animation_data.action.fcurves:
    for kp in fc.keyframe_points:
        kp.interpolation = "LINEAR"
# alarme tocando: despertador tremendo até ~7.4 s
for f in range(1, F(7.4), 2):
    key(clock, f, rotation_euler=Euler((math.radians(4 * (1 if f % 4 else -1)), math.radians(180), 0)))
key(clock, F(7.5), rotation_euler=Euler((0, math.radians(180), 0)))
# respiração
for f in range(1, N + 1, 40):
    key(chest, f, scale=(1, 1, 1))
    key(chest, f + 20, scale=(1.008, 1.008, 1.012))
LOOK_UP = Euler((math.radians(-28), 0, math.radians(-6)))
CAM_LOOK = Euler((math.radians(4), 0, 0))
key(head, 1, rotation_euler=LOOK_UP)
key(head, F(0.9), rotation_euler=LOOK_UP)
key(head, F(1.2), rotation_euler=CAM_LOOK)
key(head, F(2.3), rotation_euler=CAM_LOOK)
key(head, F(2.6), rotation_euler=LOOK_UP)
key(head, F(7.9), rotation_euler=LOOK_UP)
key(head, F(8.15), rotation_euler=CAM_LOOK)
key(head, F(8.6), rotation_euler=Euler((math.radians(-6), 0, math.radians(3))))
key(head, F(9.9), rotation_euler=Euler((math.radians(-6), 0, 0)))
key(head, F(10.4), rotation_euler=Euler((math.radians(-20), 0, math.radians(-5))))
# piscadas
for t in (1.45, 5.0, 8.3):
    for e in eyes:
        s0 = tuple(e.scale)
        key(e, F(t) - 2, scale=s0); key(e, F(t), scale=(s0[0], s0[1], s0[2] * 0.1)); key(e, F(t) + 2, scale=s0)
# braços: soltos -> "mas por quê?!" (ombros e mãos pra cima) -> caem
REST = {s: Euler((0, -s * math.radians(4), 0)) for s in (-1, 1)}
REST_E = {s: Euler((math.radians(-8), 0, 0)) for s in (-1, 1)}
UP = {s: Euler((math.radians(-10), -s * math.radians(38), 0)) for s in (-1, 1)}
UP_E = {s: Euler((math.radians(-25), -s * math.radians(75), 0)) for s in (-1, 1)}
for s in (-1, 1):
    for f, a, b in [(1, REST, REST_E), (F(8.45), REST, REST_E), (F(8.75), UP, UP_E), (F(9.9), UP, UP_E), (F(10.4), REST, REST_E)]:
        key(sh[s], f, rotation_euler=a[s]); key(el[s], f, rotation_euler=b[s])
z0 = hips.location.copy()
for t, dz in [(8.45, 0), (8.6, -0.02), (8.8, 0.015), (9.0, 0)]:
    key(hips, F(t), location=z0 + Vector((0, 0, dz)))
key(chest, F(9.9), rotation_euler=Euler((0, 0, 0))); key(chest, F(10.4), rotation_euler=Euler((math.radians(8), 0, 0)))
# boca pela voz
mo = A["mouth"]
prev = None
for f in range(len(mo)):
    v = round(mo[f], 2)
    if v != prev:
        key(mouth, f + 1, scale=(MOUTH_S[0] * (1 - 0.15 * v), MOUTH_S[1], MOUTH_S[2] * (0.7 + 3.5 * v)))
        prev = v

# ------------------------------------------------------------------ câmera
cam = sc.camera
cam.data.lens = 32
def camk(f, loc, aim, lens=32, interp="BEZIER"):
    d = Vector(aim) - Vector(loc)
    key(cam, f, location=Vector(loc), rotation_euler=d.to_track_quat("-Z", "Y").to_euler())
    cam.data.lens = lens; cam.data.keyframe_insert("lens", frame=f)
HEADP = (X0, Y0, 1.12)
camk(1, (0.2, -4.6, 1.15), (0.25, 0.0, 0.95))
camk(F(2.0), (0.25, -4.3, 1.2), (0.3, 0.0, 1.0))
camk(F(2.4), (0.25, -4.3, 1.2), (0.3, 0.0, 1.0))
camk(F(4.2), (0.1, -2.6, 1.3), (0.05, 0.25, CEIL - 0.15), 30)
camk(F(5.4), (0.0, -2.6, 1.3), (-0.05, 0.25, CEIL - 0.15), 30)
camk(F(7.4), (-0.3, -2.6, 1.3), (-0.7, 0.35, CEIL - 0.1), 30)
# corte: Tião de corpo inteiro
camk(F(7.75), (-0.3, -2.6, 1.3), (-0.7, 0.35, CEIL - 0.1), 30)
camk(F(7.75) + 1, (X0 + 0.1, -4.0, 0.95), (X0, Y0, 0.72), 35)
camk(N, (X0 + 0.05, -3.7, 0.92), (X0, Y0, 0.72), 35)
for fc in cam.animation_data.action.fcurves:
    kps = fc.keyframe_points
    for i, kp in enumerate(kps):
        if abs(kp.co.x - F(7.75)) < 0.5:
            kp.interpolation = "CONSTANT"

# ------------------------------------------------------------------ render
res = int(arg("--res", 1280))
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = res, res * 9 // 16, 100
sc.render.engine = arg("--engine", "CYCLES")
if sc.render.engine == "BLENDER_EEVEE":
    sc.eevee.taa_render_samples = int(arg("--samples", 24))
    sc.eevee.use_gtao = True
    sc.eevee.use_soft_shadows = True
sc.cycles.device = "CPU"
sc.cycles.samples = int(arg("--samples", 24))
sc.cycles.use_denoising = False
sc.cycles.max_bounces = 4
sc.render.use_persistent_data = True
sc.view_settings.view_transform = "AgX"
sc.view_settings.look = "AgX - Punchy"
sc.view_settings.exposure = -1.0
sc.render.use_freestyle = False
sc.render.line_thickness = 1.6
ls = sc.view_layers[0].freestyle_settings.linesets[0] if sc.view_layers[0].freestyle_settings.linesets else sc.view_layers[0].freestyle_settings.linesets.new("l")
if ls.linestyle is None:
    ls.linestyle = bpy.data.linestyles.new("tinta")
ls.linestyle.color = lin(INK)[:3]
ls.select_by_edge_types = True
ls.select_silhouette, ls.select_border, ls.select_crease = True, True, False
sc.render.image_settings.file_format = "PNG"
fr = arg("--frames", f"1-{N}").split("-")
sc.frame_start, sc.frame_end = int(fr[0]), int(fr[1])
sc.render.filepath = os.path.join(ROOT, "build", "previa3d", "f_")
if "--still" in argv:
    sc.frame_set(int(fr[0]))
    sc.render.filepath = os.path.join(ROOT, "build", "previa3d", f"still_{fr[0]}.png")
    bpy.ops.render.render(write_still=True)
else:
    bpy.ops.render.render(animation=True)
