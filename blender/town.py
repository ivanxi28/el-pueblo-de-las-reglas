# Valdeoscuro - reusable blocky fishing town set.
# Run: blender -b -P town.py -> town.blend (dawn lighting) + test renders.
# Sea is y<0, land y>0 (quay edge at y=0). 1 unit = 1 m (Teo is ~2.5 m tall).
import os, sys, time, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from common import (reset, mat, box, cyl, cone, prism, world, light, settings,
                    camera, render, save, face, R)

PASTEL = [(1, .82, .7), (.72, .86, 1), (1, .93, .62), (.78, .94, .76), (.96, .78, .88), (.84, .79, 1)]


def group(name, x, y, rz=0):
    """Empty that owns a prop built around the origin; returns (empty, adopt)."""
    e = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(e)

    def adopt(o):
        o.parent = e
        return o
    return e, adopt, (x, y, rz)


def place(e, xyrz):
    e.location = (xyrz[0], xyrz[1], 0)
    e.rotation_euler.z = R(xyrz[2])


def house(name, x, y, w, d, h, color, rz=0):
    """Pastel cube house with red gable roof; door faces -Y before rotation rz."""
    e, a, at = group(name, x, y, rz)
    a(box(name + "_walls", (w, d, h), (0, 0, h / 2), mat(f"wall{color}", PASTEL[color], .85), bevel=.06))
    a(prism(name + "_roof", w + .5, d + .5, 1.8, (0, 0, h), "roof"))
    hs = .75  # winter: snow on the top of the roof, same slope
    a(prism(name + "_snow", (w + .5) * hs / 1.8 + .1, d + .6, hs, (0, 0, h + 1.8 - hs + .04), "snow"))
    fy = -d / 2
    a(box(name + "_door", (1.1, .12, 2.1), (-w * .22 if w > 4 else 0, fy, 1.05), "door", bevel=.03))
    floors = max(1, int(h // 2.6))
    for f in range(floors):
        z = 1.6 + f * 2.6
        xs = (w * .25,) if f == 0 and w > 4 else ((-w * .25, w * .25) if f else ())
        for i, wx in enumerate(xs):
            a(box(f"{name}_frame{f}{i}", (1.0, .1, 1.15), (wx, fy - .01, z), "trim", bevel=.02))
            a(box(f"{name}_win{f}{i}", (.75, .12, .9), (wx, fy - .02, z), "window", bevel=0))
    place(e, at)
    return e


def boat(name, x, y, rz, color):
    e, a, at = group(name, x, y, rz)
    hull = mat(f"hull_{name}", color, .5)
    a(box(name + "_hull", (1.7, 3.6, .8), (0, 0, -.45), hull, bevel=.2))
    a(box(name + "_bow", (1.2, 1.2, .8), (0, 1.75, -.45), hull, bevel=.15, rot=(0, 0, 45)))
    a(box(name + "_rim", (1.75, 3.65, .1), (0, 0, -.08), "white", bevel=.04))
    a(box(name + "_cabin", (1.0, 1.1, .8), (0, -.6, .3), "white", bevel=.08))
    a(box(name + "_cabinRoof", (1.15, 1.25, .1), (0, -.6, .75), hull, bevel=.03))
    a(cyl(name + "_mast", .05, 2.6, (0, .6, 1.2), "door", verts=8))
    place(e, at)
    return e


def lighthouse(x, y):
    e, a, at = group("Lighthouse", x, y)
    a(cyl("lh_base", 3, 1.8, (0, 0, -.9), "stone", verts=24))
    for i in range(6):
        r1, r2 = 1.35 - i * .06, 1.35 - (i + 1) * .06
        o = cone(f"lh_seg{i}", r1, r2, 1.8, (0, 0, .9 + i * 1.8), mat("lh_red", (.8, .08, .07), .5) if i % 2 == 0 else "white")
        a(o)
    a(cyl("lh_gallery", 1.45, .2, (0, 0, 10.9), "door"))
    a(cyl("lh_lamp", .8, 1.3, (0, 0, 11.65), "lamp", verts=16))
    a(cone("lh_cap", 1.05, 0, 1.0, (0, 0, 12.8), mat("lh_red", (.8, .08, .07), .5)))
    place(e, at)


def town_hall(x, y):
    e, a, at = group("TownHall", x, y)
    cream, white = mat("hall", (.96, .9, .74), .8), "white"
    a(box("hall_body", (14, 7, 8), (0, 0, 4), cream, bevel=.08))
    a(prism("hall_roof", 7.6, 14.6, 2.4, (0, 0, 8), "roof", rot_z=90))
    a(box("hall_tower", (3, 3, 5), (0, 0, 10.5), cream, bevel=.06))
    a(cone("hall_spire", 2.4, 0, 2.2, (0, 0, 14.1), "roof", verts=4)).rotation_euler.z = R(45)
    a(cyl("hall_clock", .9, .1, (0, -1.55, 11), white, rot=(90, 0, 0)))
    a(box("hall_hand1", (.08, .05, .7), (0, -1.62, 11.3), "door", bevel=0))
    a(box("hall_hand2", (.5, .05, .08), (.22, -1.62, 11), "door", bevel=0))
    a(cyl("hall_flagpole", .06, 3, (0, 0, 14.5), "door", verts=8))
    a(box("hall_flag", (1.4, .05, .8), (.75, 0, 15.5), mat("flag", (.15, .35, .85), .6), bevel=0))
    a(box("hall_portico", (11, 1.8, .6), (0, -4.2, 4.3), white, bevel=.05))
    for i, cx in enumerate((-4.5, -1.5, 1.5, 4.5)):
        a(cyl(f"hall_col{i}", .3, 4, (cx, -4.6, 2), white, verts=16))
    a(box("hall_door", (2, .15, 3), (0, -3.55, 1.5), "door", bevel=.03))
    for i in range(2):
        a(box(f"hall_step{i}", (6 - i, 1.2 - i * .4, .2), (0, -5.8 + i * .4, .1 + i * .2), "stone", bevel=.02))
    for row, z in enumerate((2, 6)):
        for i, wx in enumerate((-5.8, -3, 3, 5.8) if row == 0 else (-5.8, -3, 0, 3, 5.8)):
            a(box(f"hall_win{row}{i}", (1, .12, 1.4), (wx, -3.52, z), "window", bevel=0))
    place(e, at)


def fountain(x, y):
    e, a, at = group("Fountain", x, y)
    a(cyl("ft_basin", 2.2, .7, (0, 0, .35), "stone", bevel=.08))
    a(cyl("ft_water", 2.0, .05, (0, 0, .62), "water"))
    a(cyl("ft_pillar", .3, 1.8, (0, 0, 1.3), "stone"))
    a(cyl("ft_bowl", .9, .3, (0, 0, 2.1), "stone", bevel=.05))
    a(cyl("ft_top", .15, .5, (0, 0, 2.5), "stone"))
    place(e, at)


def lamp_post(name, x, y):
    e, a, at = group(name, x, y)
    a(cyl(name + "_pole", .07, 3.4, (0, 0, 1.7), "door", verts=8))
    a(box(name + "_lamp", (.35, .35, .45), (0, 0, 3.6), "lamp", bevel=.04))
    a(box(name + "_cap", (.5, .5, .1), (0, 0, 3.87), "door", bevel=.02))
    place(e, at)


def winter_props():
    """Crates, rope coils, nets, snow patches and foam around the pier/breakwater."""
    random.seed(11)
    mat("snow", (.94, .96, 1), .6)
    crate, rope, net = mat("crate_wood", (.55, .38, .2), .7), mat("rope", (.75, .62, .4), .9), mat("net", (.12, .3, .25), .9)
    for i, (cx, cy, n) in enumerate(((-9.2, -2.5, 3), (-6.8, -12, 2), (-5, 3, 2), (6, 2.2, 3), (-20, 3.5, 2))):
        for k in range(n):
            s = random.uniform(.6, .8)
            box(f"Crate{i}_{k}", (s, s, s), (cx + (k % 2) * .75, cy + (k // 2) * .1, s / 2 + (k // 2) * .75),
                crate, bevel=.03, rot=(0, 0, random.uniform(-12, 12)))
    for i, (rx, ry) in enumerate(((-6.9, -7), (-9.1, -16), (8.6, -3), (-14, 2.6))):
        for k in range(3):
            bpy.ops.mesh.primitive_torus_add(major_radius=.32 - k * .02, minor_radius=.05, location=(rx, ry, .05 + k * .09))
            o = bpy.context.object
            o.name = f"Rope{i}_{k}"
            o.data.materials.append(rope)
    for i, (nx, ny, rz) in enumerate(((-9.0, -6, 0), (-7, -18, 90), (4, 2.6, 15))):
        box(f"Net{i}", (1.4, 1.1, .12), (nx, ny, .06), net, bevel=.05, rot=(0, 0, rz))
        box(f"NetFloat{i}", (.15, .15, .15), (nx + .5, ny - .3, .15), mat("float", (.95, .4, .1), .4), bevel=.06)
    for i in range(40):  # snow patches along walls and the quay
        x, y = random.uniform(-28, 28), random.choice((random.uniform(4.6, 5.3), random.uniform(.3, 1), random.uniform(12, 29)))
        w = random.uniform(.6, 2.2)
        box(f"Snow{i}", (w, w * random.uniform(.4, .8), .06), (x, y, .03), "snow", bevel=.03, rot=(0, 0, random.uniform(0, 90)))
    foam = bpy.data.materials.new("foam")
    foam.use_nodes = True
    nt = foam.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (.95, .97, 1, 1)
    out = nt.nodes["Material Output"]
    tr, mix = nt.nodes.new("ShaderNodeBsdfTransparent"), nt.nodes.new("ShaderNodeMixShader")
    noise, ramp = nt.nodes.new("ShaderNodeTexNoise"), nt.nodes.new("ShaderNodeValToRGB")
    noise.inputs["Scale"].default_value, noise.inputs["Detail"].default_value = 3, 8
    ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[1].position = .5, .62
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], mix.inputs["Fac"])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(bsdf.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    for i, (fx, fy, w, d) in enumerate(((-10.1, -11, .9, 22.4), (-5.9, -11, .9, 22.4), (-8, -22.4, 4.5, .9),
                                       (7.6, -13, 1, 26.4), (12.4, -13, 1, 26.4), (10, -28, 7, 7), (0, .5, 60, .9))):
        box(f"Foam{i}", (w, d, .01), (fx, fy, -.58), foam, bevel=0)


def build():
    random.seed(7)
    # shared materials (lighting variants tweak window/lamp/water)
    mat("snow", (.94, .96, 1), .6)
    mat("stone", (.55, .55, .56), .9)
    mat("cobble", (.66, .62, .56), .9)
    mat("roof", (.75, .17, .1), .7)
    mat("door", (.28, .17, .1), .6)
    mat("trim", (.97, .97, .95), .5)
    mat("window", (.2, .3, .45), .2, emit=.001)
    mat("lamp", (1, .8, .45), .3, emit=.001)
    mat("water", (.08, .32, .42), .08)
    grass = mat("hill", (.35, .55, .33), .95)

    bpy.ops.mesh.primitive_plane_add(size=1200, location=(0, -590, -.6))
    bpy.context.object.name = "Sea"
    bpy.context.object.data.materials.append(mat("water"))
    box("Land", (240, 140, 1.6), (0, 70, -.8), "stone", bevel=0)
    box("Street", (240, 140, .04), (0, 70, .02), "cobble", bevel=0)
    # headlands framing the bay + hills behind the town
    for i, (hx, hy, w, d, h) in enumerate(((-52, -25, 40, 60, 9), (55, -35, 40, 70, 12),
                                            (-25, 70, 50, 30, 14), (25, 80, 60, 30, 20), (0, 95, 120, 30, 26))):
        box(f"Hill{i}", (w, d, h), (hx, hy, h / 2 - .6), grass, bevel=1.5)

    # stone pier (west) with bollards, breakwater + lighthouse (east)
    box("Pier", (3.5, 22, 1.6), (-8, -11, -.8), "stone", bevel=.08)
    for i in range(5):
        for s in (-1, 1):
            cyl(f"Bollard{i}{s}", .18, .5, (-8 + s * 1.45, -3 - i * 4.5, .25), "door", verts=12)
    box("Breakwater", (4, 26, 1.6), (10, -13, -.8), "stone", bevel=.1)
    for i in range(14):
        s = random.uniform(.8, 1.6)
        box(f"Rock{i}", (s, s, s), (10 + random.choice((-2.3, 2.3)), -random.uniform(1, 25), -.6),
            "stone", bevel=.15, rot=(random.uniform(0, 40), random.uniform(0, 40), random.uniform(0, 90)))
    lighthouse(10, -28)
    for i, (bx, by, rz, col) in enumerate(((-5, -6, 0, (.15, .35, .8)), (-5, -14, 6, (.2, .6, .35)),
                                           (-11.2, -9, -8, (.85, .15, .1)), (3, -8, 20, (1, .75, .1)),
                                           (1, -17, -35, (.95, .95, .95)))):
        boat(f"Boat{i}", bx, by, rz, col)

    # seafront row (gap at x=-3..3 leads to the plaza)
    for side in (-1, 1):
        x = 3.2
        i = 0
        while x < 30:
            w = random.uniform(4, 5.5)
            house(f"House{side}_{i}", side * (x + w / 2), 7.5, w, 5, random.choice((4.6, 5.2, 7.2)),
                  (i * 2 + (side > 0)) % len(PASTEL))
            x += w + .25
            i += 1
    for i, lx in enumerate((-20, -12, -4, 4, 12, 20)):
        lamp_post(f"Lamp{i}", lx, 1.2)

    # plaza: paving, fountain, town hall, flanking houses
    box("Plaza", (22, 18, .06), (0, 21, .05), mat("plaza", (.8, .74, .62), .9), bevel=0)
    fountain(0, 20)
    winter_props()
    town_hall(0, 33.5)
    for i, (hx, hy) in enumerate(((-13.5, 17), (-13.5, 24), (13.5, 17), (13.5, 24))):
        house(f"PlazaHouse{i}", hx, hy, 5, 5, 5.2 if i % 2 else 7.2, (i + 3) % len(PASTEL), rz=-90 if hx < 0 else 90)

    sun = light("Sun", "SUN", 3, (0, 0, 30), (40, 0, 30))
    light("SkyFill", "SUN", .5, (0, 0, 30), (10, 0, 180))
    sun.data.angle = R(3)
    settings()


def _emit(name, strength, base=None):
    b = bpy.data.materials[name].node_tree.nodes["Principled BSDF"]
    b.inputs["Emission Strength"].default_value = strength
    if base:
        b.inputs["Base Color"].default_value = b.inputs["Emission Color"].default_value = (*base, 1)


def sky(stops, strength):
    """World with a vertical gradient: stops = [(height 0..1, rgb), ...] from horizon up."""
    w = bpy.data.worlds.new("SkyGradient")
    w.use_nodes = True
    nt = w.node_tree
    tc, sep, ramp = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeSeparateXYZ"), nt.nodes.new("ShaderNodeValToRGB")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    nt.links.new(sep.outputs["Z"], ramp.inputs["Fac"])
    els = ramp.color_ramp.elements
    els[0].position, els[0].color = stops[0][0], (*stops[0][1], 1)
    els[1].position, els[1].color = stops[-1][0], (*stops[-1][1], 1)
    for p, rgb in stops[1:-1]:
        els.new(p).color = (*rgb, 1)
    bg = nt.nodes["Background"]
    nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = strength
    bpy.context.scene.world = w


def lighting(variant):
    """'day' or 'dawn' (cold blue dawn, low warm sun, lit windows/lamps)."""
    sun, fill = bpy.data.objects["Sun"], bpy.data.objects["SkyFill"]
    if variant == "dawn":
        sky([(0, (1, .68, .5)), (.08, (.75, .7, .78)), (.3, (.35, .45, .7)), (1, (.12, .18, .38))], .7)
        sun.data.energy, sun.data.color = 2.2, (1, .7, .5)
        sun.rotation_euler = (R(84), 0, R(35))  # 6 deg above the sea horizon
        fill.data.energy, fill.data.color = .8, (.55, .65, 1)
        _emit("window", 1.1, (1, .78, .4))
        _emit("lamp", 3)
        _emit("water", 0, (.06, .22, .33))
    else:
        world((.55, .75, 1), .8)
        sun.data.energy, sun.data.color = 4, (1, .97, .9)
        sun.rotation_euler = (R(40), 0, R(30))
        fill.data.energy, fill.data.color = .4, (.8, .9, 1)
        _emit("window", 0, (.2, .3, .45))
        _emit("lamp", .5)
        _emit("water", 0, (.08, .32, .42))


if __name__ == "__main__":
    t = time.time()
    reset()
    build()
    lighting("dawn")
    save("town.blend")
    camera((0, -62, 20), (2, 2, -4), lens=28)
    render("town_harbour_dawn.png")
    camera((-8, -.5, 2.2), (4, -40, 1.5), lens=24)
    render("town_pier_dawn.png")
    import teo  # Teo for scale on the seafront street
    arm = teo.build()
    arm.location, arm.rotation_euler.z = (-11, 2.6, 0), R(-65)
    face(arm, "happy")
    camera((-18, 1.2, 1.9), (-5, 4.5, 2.4), lens=28)
    render("town_street_dawn.png")
    for o in arm.children_recursive + [arm]:
        bpy.data.objects.remove(o, do_unlink=True)
    lighting("day")
    camera((0, -62, 20), (2, 2, -4), lens=28)
    render("town_harbour_day.png")
    print(f"DONE town total {time.time() - t:.1f}s")
