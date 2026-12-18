# Sets and props for episodes 2-5, same blocky look as the town.
# Run:  blender -b -P sets.py [-- ep2 ep4] [--final]
#   -> ..\epN\sets\<set>.blend + preview stills ..\epN\sets\<set>_*.png (540x960 unless --final)
import os, sys, math, random, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy
from mathutils import Vector
import common, cast2
from common import mat, box, cyl, cone, ball, torus, camera, light, world, settings, pose, face, dup_char, R

ROOT = os.path.dirname(HERE)
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
FINAL = "--final" in ARGS
BUILD_ONLY = False


def emat(name, rgb, strength):
    return mat(name, rgb, .5, emit=strength)


def txt(body, loc, size, m="black", rot=(90, 0, 0)):
    cu = bpy.data.curves.new("txt", "FONT")
    cu.body, cu.size, cu.align_x, cu.align_y, cu.extrude = body, size, "CENTER", "CENTER", .02
    o = bpy.data.objects.new("Txt_" + body[:10], cu)
    bpy.context.scene.collection.objects.link(o)
    o.location, o.rotation_euler = loc, [R(a) for a in rot]
    o.data.materials.append(m if isinstance(m, bpy.types.Material) else mat(m))
    return o


def curve(name, pts, radius, m):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions, cu.bevel_depth = "3D", radius
    sp = cu.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for p, v in zip(sp.points, pts):
        p.co = (*v, 1)
    o = bpy.data.objects.new(name, cu)
    bpy.context.scene.collection.objects.link(o)
    o.data.materials.append(m if isinstance(m, bpy.types.Material) else mat(m))
    return o


def ground(name, size, m, z=0):
    bpy.ops.mesh.primitive_plane_add(size=size, location=(0, 0, z))
    o = bpy.context.object
    o.name = name
    o.data.materials.append(m)
    return o


def night(moon=1.2):
    world((.06, .09, .2), .9)  # readable night: deep blue, not black
    light("Moon", "SUN", moon * 2.2, (0, 0, 30), (55, 0, -30), color=(.6, .7, 1))
    light("MoonFill", "SUN", .8, (0, 0, 30), (70, 0, 150), color=(.4, .45, .8))


def sunny(energy=4, rot=(45, 0, 30)):
    world((.55, .75, 1), .9)
    light("Sun", "SUN", energy, (0, 0, 30), rot, color=(1, .95, .85))


def fresh():
    common.reset()
    settings()
    mat("metal", (.7, .7, .75), .25)
    scn = bpy.context.scene
    if not FINAL:
        scn.render.resolution_percentage = 50
    return scn


def shoot(ep, name, views):
    """views: [(tag, cam_loc, target, lens)] -> epN/sets/name_tag.png, plus name.blend."""
    if BUILD_ONLY:  # episode.py builds the set and frames its own shots
        return
    out = os.path.join(ROOT, ep, "sets")
    os.makedirs(out, exist_ok=True)
    import look
    look.finish(bpy.context.scene)
    if not FINAL:
        bpy.context.scene.eevee.taa_render_samples = 16
    for tag, loc, tgt, lens in views:
        camera(loc, tgt, lens)
        common.render(os.path.join(out, f"{name}_{tag}.png"))
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, name + ".blend"))


def person(builder, loc, rz=0, expr="neutral", rots=None):
    a = cast2.BUILDS[builder][0]() if isinstance(builder, str) else builder()
    a.location, a.rotation_euler.z = (loc[0], loc[1], loc[2] if len(loc) > 2 else a.location.z), R(rz)
    face(a, expr)
    if rots:
        pose(a, rots)
    return a


# =========================================================== EPISODE 2: the frozen lake
def ep2_lake():
    fresh()
    night(1.0)
    ice = ground("Ice", 120, mat("lake_ice", (.62, .78, .9), .08))
    ground("Shore_snow", 400, mat("snow", (.94, .96, 1), .6), -.05)
    ice.location.z = .02
    random.seed(2)
    glow = emat("ice_glow", (.25, .9, 1), 6)
    for i in range(14):  # glowing lines just under the ice
        x0, y0, a = random.uniform(-30, 30), random.uniform(-10, 40), random.uniform(0, math.pi)
        pts, p = [], Vector((x0, y0, .0))
        for k in range(18):
            a += random.uniform(-.35, .35)
            p = p + Vector((math.cos(a), math.sin(a), 0)) * 1.4
            pts.append(tuple(p))
        curve(f"GlowLine{i}", pts, .05, glow)
    crack = [(-6 + i * 1.1, 6 + i * 2.2 + (1.4 if i % 2 else -1.4), .03) for i in range(16)]  # zig-zag like lightning
    curve("Crack", crack, .12, mat("crack_black", (.01, .01, .02), .2))
    curve("CrackGlow", [(x, y, z - .02) for x, y, z in crack], .2, emat("crack_glow", (.4, .95, 1), 3))
    # hole of black water with a giant eye under it
    cyl("Hole", 4, .05, (14, 30, .03), mat("black_water", (0, .005, .01), .05))
    ball("EyeWhite", 2.2, (14, 30, -1.1), mat("eye_white", (.9, .92, .85), .3))
    cyl("EyeIris", 1.1, .1, (14, 30, 1.0), emat("eye_iris", (1, .75, .1), 2.5))
    cyl("EyePupil", .45, .12, (14, 30, 1.03), mat("black", (.0, .0, .0), .1))
    for i in range(10):  # pine trees around the lake
        a = i / 10 * math.tau
        x, y = 62 * math.cos(a), 62 * math.sin(a) + 20
        cone(f"Pine{i}", 3, 0, 9, (x, y, 4.5), mat("pine", (.08, .25, .18), .8), verts=6)
        cone(f"PineSnow{i}", 1.3, 0, 2.5, (x, y, 7.9), "snow", verts=6)
    shoot("ep2", "lago_noche", [("ancho", (0, -38, 9), (4, 20, 0), 28),
                                ("grieta", (-6, -2, 3.5), (2, 22, 0), 32),
                                ("ojo", (14, 21, 6), (14, 30, .5), 40)])


def sled(name, loc, rz, color):
    e = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(e)
    for o in (box(name + "_seat", (.6, 1.1, .12), (0, 0, .35), mat("sled_" + name[-1], color, .5)),
              box(name + "_runL", (.06, 1.3, .06), (.25, 0, .05), "metal"), box(name + "_runR", (.06, 1.3, .06), (-.25, 0, .05), "metal"),
              box(name + "_postF", (.5, .06, .28), (0, -.45, .2), "metal"), box(name + "_postB", (.5, .06, .28), (0, .45, .2), "metal")):
        o.parent = e
    e.location, e.rotation_euler.z = loc, R(rz)
    return e


def ep2_race():
    fresh()
    sunny(3.5, (55, 0, 20))
    mat("metal", (.7, .7, .75), .25)
    ground("Ice", 200, mat("lake_ice", (.62, .78, .9), .08))
    plank = mat("plank_wood", (.5, .34, .2), .7)
    # sail-sled: barn planks, three old skis, flowery bedsheet sail, Lola's bunny on the mast
    for i in range(6):
        box(f"Plank{i}", (2.6, .38, .1), (0, -1 + i * .4, .5), plank, bevel=.02, rot=(0, 0, random.uniform(-2, 2)))
    for i, x in enumerate((-1.1, 0, 1.1)):
        box(f"Ski{i}", (.16, 3.2, .05), (x, 0, .1), mat("ski_" + "ryg"[i], ((.8, .1, .1), (1, .8, .1), (.1, .5, .2))[i], .4), bevel=.02)
        box(f"SkiTip{i}", (.16, .3, .05), (x, -1.68, .2), mat("ski_" + "ryg"[i]), bevel=.02, rot=(35, 0, 0))
        box(f"SkiPost{i}", (.12, .12, .35), (x, 0, .3), plank)
    cyl("Mast", .07, 4.5, (0, .2, 2.7), plank, verts=10)
    box("Boom", (.08, 2, .08), (0, .9, 1.1), plank)
    sheet = mat("flower_sheet", (.98, .95, .9), .9)
    box("Sail", (.04, 1.9, 3.4), (0, 1.05, 2.9), sheet, bevel=0, rot=(0, 0, 8))
    random.seed(4)
    for i in range(26):  # printed flowers on the bedsheet
        cyl(f"Flower{i}", random.uniform(.06, .12), .02, (-.03, .2 + random.uniform(0, 1.7), 1.3 + random.uniform(0, 3.1)),
            mat("flower_" + str(i % 3), ((1, .4, .6), (1, .8, .2), (.5, .6, 1))[i % 3], .6), rot=(0, 90, 0))
    plush = mat("plush", (.62, .62, .65), .95)
    box("BunnyBody", (.22, .18, .28), (0, .05, 2.2), plush, bevel=.05)
    box("BunnyHead", (.2, .17, .18), (0, .05, 2.45), plush, bevel=.05)
    for dx in (-.05, .05):
        box(f"BunnyEar{dx}", (.05, .04, .18), (dx, .05, 2.62), plush, bevel=.02)
    torus("BunnyRope", .14, .02, (0, .2, 2.2), mat("rope", (.75, .62, .4), .9), rot=(0, 0, 0))
    # 30 sleds on the start line + banner
    cols = [(.85, .1, .1), (.1, .4, .85), (1, .75, .1), (.2, .65, .3), (.6, .3, .8)]
    for i in range(30):
        sled(f"Sled{i:02d}{i % 5}", (-22 + (i % 15) * 3, 8 + (i // 15) * 3, 0), 0, cols[i % 5])
    for x in (-24, 22):
        cyl(f"BannerPole{x}", .08, 5, (x, 6, 2.5), plank, verts=8)
    box("Banner", (46, .05, 1.2), (-1, 6, 4.3), mat("banner_red", (.85, .1, .1), .6), bevel=0)
    txt("SALIDA - GRAN CARRERA DE TRINEOS", (-1, 5.95, 4.3), .8, "white")
    box("StartLine", (46, .3, .01), (-1, 6.5, .01), mat("line_white", (.98, .98, .98), .5), bevel=0)
    shoot("ep2", "carrera", [("trineo_vela", (5, -7, 2.5), (0, .5, 1.8), 30),
                             ("salida", (0, -12, 6), (0, 10, 1), 24)])


def ep2_town():
    fresh()
    sunny(3, (50, 0, 40))
    wall = mat("school_plaster", (.95, .88, .7), .9)
    ground("Floor", 40, mat("school_wood", (.6, .42, .25), .7))
    box("SchoolWall", (12, .3, 5), (0, 2, 2.5), wall, bevel=0)
    # termómetro de canciones
    box("ThermoBoard", (2, .08, 4), (-3, 1.8, 2.4), mat("board_white", (.97, .97, .95), .6))
    cyl("ThermoTube", .18, 3.2, (-3, 1.72, 2.6), mat("glass_tube", (.85, .9, .95), .1), verts=16)
    cyl("ThermoFill", .12, 2.2, (-3, 1.68, 2.1), mat("thermo_red", (.9, .08, .08), .3), verts=16)
    ball("ThermoBulb", .32, (-3, 1.7, .85), mat("thermo_red"))
    txt("TERMÓMETRO", (-3, 1.74, 4.15), .22, "black")
    txt("DE CANCIONES", (-3, 1.74, 3.85), .22, "black")
    for i, (z, song) in enumerate(((3.5, "¡a gritos!"), (2.9, "fuerte"), (2.3, "normal"), (1.7, "bajito"), (1.2, "susurro"))):
        txt(song, (-2.0, 1.74, z), .16, "black")
        box(f"ThermoTick{i}", (.25, .03, .03), (-2.6, 1.74, z), "black", bevel=0)
    # skates locked away in the town hall
    bars = mat("metal", (.45, .45, .5), .3)
    box("CageBase", (2.6, 1.4, .1), (3, 0, .05), bars)
    for i in range(9):
        cyl(f"CageBar{i}", .03, 2, (1.8 + i * .3, -.7, 1.05), bars, verts=8)
    box("CageTop", (2.6, 1.4, .08), (3, 0, 2.05), bars)
    box("Padlock", (.25, .1, .3), (3, -.78, 1.1), mat("brass", (.85, .65, .25), .25), bevel=.04)
    torus("PadlockLoop", .09, .025, (3, -.78, 1.3), mat("brass"), rot=(90, 0, 0))
    for i in range(6):
        x = 2.0 + (i % 3) * .7
        z = .1 + (i // 3) * .9
        box(f"SkateBoot{i}", (.3, .5, .4), (x, 0, z + .32), mat("skate_white", (.95, .95, .93), .5), bevel=.06)
        box(f"SkateBlade{i}", (.04, .6, .1), (x, 0, z + .06), "metal", bevel=.01)
    txt("PROHIBIDO PATINAR", (3, 1.8, 3.1), .3, mat("sign_red", (.8, .05, .05), .5))
    shoot("ep2", "escuela_y_patines", [("termometro", (-2.6, -3.2, 2.5), (-3, 1.8, 2.5), 35),
                                      ("patines", (3.6, -3.4, 1.6), (3, 0, 1.0), 35)])


# =========================================================== EPISODE 3: the whistle
def ep3_mountain():
    fresh()
    night(.8)
    ground("Snowfield", 400, mat("snow", (.94, .96, 1), .6))
    cone("Mountain", 40, 2, 45, (0, 80, 22), mat("rock_dark", (.25, .25, .3), .8), verts=8)
    cone("MountainSnow", 14, 0, 16, (0, 80, 37), "snow", verts=8)
    ring = emat("sound_ring", (.6, .8, 1), 4)
    for i in range(6):  # sound-wave rings that bend down toward the town
        t = torus(f"SoundRing{i}", 6 + i * 5, .12, (0, 72 - i * 9, 40 - i * 5.5), ring, rot=(70 + i * 6, 0, 0))
        b = t.modifiers.new("bend", "SIMPLE_DEFORM")
        b.deform_method, b.angle, b.deform_axis = "BEND", R(-25 - i * 6), "X"
    random.seed(3)
    for i in range(14):  # village roofs below
        x, y = random.uniform(-30, 30), random.uniform(-10, 10)
        box(f"Hut{i}", (3, 3, 2.4), (x, y, 1.2), mat("hut_wall", (.85, .75, .6), .9))
        light(f"HutWin{i}", "POINT", 30, (x, y - 1.8, 1.4), (0, 0, 0), color=(1, .7, .35))
    shoot("ep3", "montana_noche", [("ondas", (0, -45, 8), (0, 60, 25), 28)])


def teapot(name, loc, color):
    e = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(e)
    m = mat("pot_" + name, color, .3)
    parts = [box(name + "_body", (.6, .5, .45), (0, 0, .25), m, bevel=.12), box(name + "_lid", (.3, .3, .1), (0, 0, .52), m, bevel=.04),
             ball(name + "_knob", .06, (0, 0, .6), m), cyl(name + "_spout", .05, .4, (.4, 0, .35), m, rot=(0, 50, 0), verts=10),
             torus(name + "_handle", .14, .03, (-.33, 0, .28), m, rot=(90, 0, 0))]
    for o in parts:
        o.parent = e
    e.location = loc
    return e


def ep3_plaza():
    fresh()
    night(.6)
    ground("Plaza", 80, mat("plaza_cobble", (.55, .52, .5), .9))
    wood = mat("stage_wood", (.5, .3, .18), .7)
    box("Stage", (10, 5, 1.2), (0, 6, .6), wood)
    for s in (-1, 1):
        box(f"Curtain{s}", (1.6, .3, 5), (s * 4.4, 8.2, 3.7), mat("curtain_red", (.6, .05, .08), .9), bevel=.05)
    box("StageTop", (10.4, .4, .8), (0, 8.2, 6.4), mat("curtain_red"))
    box("Banner", (8, .05, .9), (0, 8.4, 5.4), mat("banner_cream", (.98, .93, .75), .6), bevel=0)
    txt("CONCURSO DE SILBIDOS", (0, 8.35, 5.4), .5, "black")
    bulbs = emat("bulb", (1, .8, .4), 5)
    for i in range(24):
        x = -11 + i
        ball(f"Bulb{i}", .1, (x, 3, 5.5 - .6 * math.sin(i / 23 * math.pi)), bulbs)
    # Lola's reed organ: 20 cane pipes + hot-water-bottle bellows
    cane = mat("cane_wood", (.85, .72, .42), .6)
    for i in range(20):
        h = .5 + i * .07
        cyl(f"Cane{i}", .05, h, (-1 + i * .11, 5, 1.2 + h / 2), cane, verts=10)
    box("OrganBase", (2.4, .5, .2), (0, 5, 1.3), wood)
    box("Bellows", (.7, .45, .35), (1.6, 5, 1.45), mat("rubber_red", (.85, .15, .12), .4), bevel=.12)
    # people hiding under tables
    for i, x in enumerate((-10, -5, 5, 10)):
        box(f"TableTop{i}", (3, 1.6, .1), (x, -6, 1.1), mat("table_wood", (.55, .35, .2), .7))
        box(f"TableCloth{i}", (3.1, 1.7, .7), (x, -6, .75), mat("tablecloth_check", (.9, .9, .9), .8), bevel=0)
    teapot("TeapotA", (-10, -6, 1.15), (.2, .5, .8))
    teapot("TeapotB", (5, -6, 1.15), (.85, .3, .2))
    for i, x in enumerate((-10.6, -9.3, 4.4, 9.6)):  # pairs of eyes peeking under the cloths
        for dx in (-.1, .1):
            ball(f"PeekEye{i}{dx}", .07, (x + dx, -6.9, .32), "white")
    # El Silbón: very tall, cape and wide-brimmed hat, two soft glowing eyes (friendly-spooky)
    cape = mat("cape_black", (.02, .02, .03), .6)
    cone("SilbonCape", .9, .25, 2.6, (8, 14, 1.3), cape, verts=8)
    box("SilbonHead", (.4, .4, .45), (8, 14, 2.85), mat("shadow_face", (.05, .05, .07), .7), bevel=.1)
    cyl("SilbonBrim", .85, .05, (8, 14, 3.1), cape, verts=24)
    cyl("SilbonCrown", .3, .5, (8, 14, 3.35), cape, verts=16)
    for dx in (-.09, .09):
        ball(f"SilbonEye{dx}", .05, (8 + dx, 13.79, 2.9), emat("silbon_eye", (1, .95, .6), 8))
    box("Diploma", (1, .04, .7), (-3, 7.6, 2.2), mat("paper", (.97, .95, .85), .8))
    txt("DIPLOMA", (-3, 7.56, 2.35), .16, "black")
    txt("al mejor silbido", (-3, 7.56, 2.12), .09, "black")
    shoot("ep3", "plaza_concurso", [("escenario", (0, -14, 3.5), (0, 5, 2.5), 26),
                                    ("silbon", (2, -2, 1.5), (8, 14, 2.2), 35),
                                    ("organo", (.6, 1.6, 2.0), (.3, 5, 1.7), 35)])


def ep3_props():
    fresh()
    sunny(3)
    ground("Floor", 40, mat("kitchen_tiles", (.85, .85, .8), .6))
    for i, (x, col) in enumerate(((-1.6, (.2, .5, .8)), (0, (.85, .3, .2)), (1.6, (.3, .7, .4)))):
        teapot(f"Pot{i}", (x, 0, 0), col)
    ref = person(lambda: cast2.humanoid("Arbitro", cast2.P("adult", skin=cast2.skin("tan"),
                                                                  top=mat("ref_black", (.05, .05, .05), .6),
                                                                  legs=mat("ref_shorts", (.05, .05, .05), .6),
                                                                  shoes="shoe"))[0],
                 (4, 1, 0), -20, "happy", {"ShoulderR": (0, 0, 120), "ElbowR": (0, 0, 20)})
    bell = mat("brass", (.85, .65, .25), .25)
    cone("Bell", .18, .06, .25, (4 - .7, 1.2, 3.3), bell, verts=16)
    dog = cast2.bombilla(-4)
    dog.rotation_euler.z = R(30)
    pose(dog, {"Neck": (-50, 0, 0)})
    face(dog, "surprised")
    shoot("ep3", "teteras_arbitro_perro", [("props", (0, -9, 2.4), (0, 0, 1.2), 30)])


# =========================================================== EPISODE 4: glowing sea
def ep4_beach():
    fresh()
    night(.5)
    ground("Sand", 300, mat("sand", (.75, .65, .5), .95))
    sea = ground("Sea", 600, mat("night_water", (.01, .03, .08), .1), .05)
    sea.location.y = -305
    glow = emat("biolum", (.1, .55, 1), 7)
    for i in range(7):  # glowing wave crests
        y = -3 - i * 4.5
        pts = [(x, y + .5 * math.sin(x * .4 + i), .12) for x in range(-40, 41, 2)]
        curve(f"Wave{i}", pts, .15 + .04 * (6 - i), glow)
    shadow = mat("deep_shadow", (0, 0, 0), .5)
    for i in range(4):  # long dark shadows rising under the glowing water
        o = ball(f"Shadow{i}", 1, (-12 + i * 8, -18 - i * 3, .08), shadow)
        o.scale = (1.2, 6, .05)
    for x in range(-20, 21, 4):  # chain closing the beach
        cyl(f"ChainPost{x}", .12, 1.2, (x, 4, .6), mat("post_white", (.9, .9, .9), .5), verts=8)
    for i in range(40):
        torus(f"ChainLink{i}", .12, .03, (-20 + i, 4, 1.0 - .25 * math.sin((i % 4) / 4 * math.pi)), mat("metal", (.6, .6, .65), .3),
              rot=(90, 0, 90 * (i % 2)))
    box("ClosedSign", (1.6, .05, .8), (0, 3.95, 1.5), mat("sign_cream", (.98, .93, .75), .6))
    txt("PLAYA CERRADA", (0, 3.92, 1.5), .22, mat("sign_red", (.8, .05, .05), .5))
    dog = cast2.bombilla(3)
    dog.location.y, dog.rotation_euler.z = 1.5, R(-160)
    # glass-bottom boat (shower door + oars) and the 20 rental boats with stirring sticks
    hull = mat("hull_green", (.2, .55, .4), .5)
    box("GlassBoatL", (.15, 3, .6), (-6, -4, .35), hull)
    box("GlassBoatR", (.15, 3, .6), (-4.6, -4, .35), hull)
    box("ShowerDoor", (1.3, 2.6, .04), (-5.3, -4, .12), mat("glass_door", (.8, .95, 1), .02), bevel=0)
    for s in (-1, 1):
        box(f"Oar{s}", (.08, 2.4, .05), (-5.3 + s * 1.3, -4, .7), mat("oar_wood", (.6, .42, .25), .6), rot=(0, s * 20, 0))
    for i in range(20):
        x, y = -16 + (i % 10) * 3.4, -12 - (i // 10) * 4
        box(f"Rental{i}", (1.1, 2.2, .45), (x, y, .3), mat("hull_rent" + str(i % 3), ((.9, .8, .2), (.9, .3, .2), (.3, .5, .9))[i % 3], .5), bevel=.15)
        box(f"Stick{i}", (.05, .05, 1.6), (x + .3, y - .6, .7), mat("stick_wood", (.6, .42, .25), .6), rot=(25, 0, 0))
    shoot("ep4", "playa_noche", [("olas", (0, 12, 3.5), (0, -20, 0), 28),
                                 ("barcas", (-8, 4, 3), (-6, -10, 0), 30)])


def ep4_doors():
    fresh()
    night(.4)
    ground("Street", 60, mat("street_cobble", (.5, .48, .46), .9))
    glow = emat("hand_glow", (.2, .7, 1), 6)
    for d in range(3):
        x = -3 + d * 3
        box(f"Facade{d}", (2.8, .3, 4), (x, 1, 2), mat("plaster_" + str(d), ((.9, .8, .7), (.75, .85, .8), (.85, .75, .8))[d], .9))
        box(f"Door{d}", (1.1, .1, 2.2), (x, .82, 1.1), mat("door_wood", (.45, .25, .15), .6))
        fingers = 6 if d == 1 else 5
        box(f"Palm{d}", (.28, .02, .3), (x, .76, 1.3), glow, bevel=0)
        for f in range(fingers):
            a = -35 + f * (70 / (fingers - 1))
            fx, fz = x + .2 * math.sin(R(a)), 1.5 + .12 * math.cos(R(a))
            box(f"Finger{d}_{f}", (.05, .02, .18), (fx, .76, fz), glow, bevel=0, rot=(0, a, 0))
    shoot("ep4", "puertas_manos", [("puertas", (0, -6, 1.6), (0, 1, 1.5), 32),
                                   ("seis_dedos", (0, -1.2, 1.4), (0, .8, 1.4), 45)])


# =========================================================== EPISODE 5: travelling stones
def stone(name, loc, s, rz=0):
    o = box(name, (1.6 * s, 1.2 * s, .9 * s), (loc[0], loc[1], .4 * s), mat("stone_grey", (.5, .48, .45), .9), bevel=.25 * s, rot=(0, 0, rz))
    return o


def ep5_plain():
    fresh()
    sunny(4.5, (40, 0, 60))
    ground("CrackedMud", 400, mat("mud_cobble", (.72, .58, .42), .95))
    trail = mat("trail_dark", (.45, .35, .25), .95)
    random.seed(5)
    for i in range(9):
        x, y = random.uniform(-25, 25), random.uniform(5, 50)
        s = random.uniform(.7, 1.6)
        stone(f"Stone{i}", (x, y), s, random.uniform(0, 90))
        a = random.uniform(-.6, .6)
        pts = [(x - math.sin(a) * k * 2 + math.sin(k * .5) * .4, y + math.cos(a) * k * 2, .01) for k in range(1, 12)]
        curve(f"Trail{i}", pts, .25 * s, trail)
    # pallet hide-out with an old camera
    pal = mat("pallet_wood", (.65, .5, .3), .8)
    for i in range(3):
        for k in range(5):
            box(f"Pallet{i}_{k}", (1.2, .08, .12), (-8 + i * .05, -6 + i * 1.2, .2 + k * .25), pal, bevel=.01, rot=(0, 0, 90))
    cyl("CamLens", .12, .25, (-7.6, -5.8, 1.2), "black", rot=(90, 0, 0))
    box("CamBody", (.4, .3, .3), (-7.6, -5.55, 1.2), mat("cam_body", (.15, .15, .15), .4), bevel=.04)
    for a in (0, 120, 240):
        box(f"Tripod{a}", (.04, .04, 1.1), (-7.6 + .25 * math.cos(R(a)), -5.55 + .25 * math.sin(R(a)), .55), "metal", rot=(10, 0, a))
    shoot("ep5", "llanura_piedras", [("rastros", (0, -12, 4), (0, 25, 0), 26),
                                     ("escondite", (-9.5, -9, 1.6), (-7.6, -5.6, 1.1), 35)])


def ep5_aerial():
    fresh()
    sunny(4.5, (40, 0, 60))
    ground("CrackedMud", 400, mat("mud_cobble", (.72, .58, .42), .95))
    random.seed(6)
    for i in range(46):  # stones forming a curved wall with one gap
        a = -70 + i * 3.2
        if 10 < a < 22:
            continue
        stone(f"WallStone{i}", (40 * math.sin(R(a)), 40 * math.cos(R(a)) - 20), random.uniform(1, 1.6), a)
    # rain flood + hoses making an ice track
    flood = ground("Flood", 60, mat("flood_water", (.35, .45, .5), .05), .03)
    flood.location = (-30, -40, .03)
    box("IceTrack", (2.5, 50, .05), (12, -30, .05), mat("lake_ice", (.62, .78, .9), .08), bevel=0)
    for i in range(3):
        curve(f"Hose{i}", [(9 - i, -55 + k * 2, .1 + .05 * math.sin(k)) for k in range(10)], .08, mat("hose_green", (.1, .6, .2), .4))
    shoot("ep5", "vista_aerea", [("muro", (0, -20, 90), (0, -5, 0), 24)])


def ep5_plaza():
    fresh()
    sunny(4, (45, 0, 40))
    ground("Plaza", 80, mat("plaza_cobble", (.8, .74, .62), .9))
    big = stone("LaAbuela", (0, 4), 3.2, 10)
    big.location.z = 6.5
    # crane taking the stone
    yellow = mat("crane_yellow", (1, .75, .1), .4)
    box("CraneTower", (1, 1, 14), (-9, 6, 7), yellow)
    box("CraneBoom", (14, .8, .8), (-3, 6, 14), yellow)
    box("CraneCab", (1.8, 1.8, 1.6), (-9, 6, 13), mat("crane_cab", (.2, .3, .5), .4))
    cyl("CraneCable", .04, 5.5, (0, 4, 10.8), "black", verts=8)
    box("Plinth", (5, 4, 1.2), (8, 10, .6), mat("plinth_stone", (.85, .82, .78), .8))
    box("Sign", (3.4, .06, 1), (8, 7.94, 2.5), mat("sign_cream", (.98, .93, .75), .6))
    txt("LA PIEDRA VIAJERA", (8, 7.9, 2.65), .3, "black")
    txt("3 €", (8, 7.9, 2.25), .32, mat("sign_red", (.8, .05, .05), .5))
    # people pushing (built once, copied)
    srcs = [cast2.BUILDS[k][0]() for k in ("fermin", "mariela", "dona_pura", "sargento_bermudez", "anselmo")]
    for s in srcs:
        s.location.z = -100
    push = {"ShoulderL": (-80, 0, 0), "ShoulderR": (-80, 0, 0), "Torso": (20, 0, 0)}
    for i in range(18):
        d = dup_char(srcs[i % 5], f"Pusher{i}", (-3.5 + (i % 6) * 1.4, -4 - (i // 6) * 1.6, 0))
        pose(d, push)
        face(d, "angry" if i % 2 else "surprised")
    stone("PushStone", (0, -1.5), 2.2)
    shoot("ep5", "plaza_monumento", [("grua", (6, -16, 5), (-1, 5, 6), 26)])


SETS = {"ep2": (ep2_lake, ep2_race, ep2_town), "ep3": (ep3_mountain, ep3_plaza, ep3_props),
        "ep4": (ep4_beach, ep4_doors), "ep5": (ep5_plain, ep5_aerial, ep5_plaza)}

if __name__ == "__main__":
    t = time.time()
    for ep in [a for a in ARGS if a in SETS] or SETS:
        for fn in SETS[ep]:
            fn()
    print(f"DONE sets total {time.time() - t:.1f}s")
