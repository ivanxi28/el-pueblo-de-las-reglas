# 14 more residents of Valdeoscuro (same blocky style, rig, pose()/face()).
# Run all:  blender -b -P cast2.py           -> <name>.blend, <name>_front.png, <name>_34.png
# Run one:  blender -b -P cast2.py -- nico
# Use from other scripts: import cast2; cast2.BUILDS["nico"](x)
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Matrix
from common import (humanoid, rig, faces, face, attach, box, cyl, cone, ball, torus, mat, pose,
                    char_main, R)



def skin(tone):
    return mat("skin_" + tone, {"pale": (1, .84, .74), "tan": (.88, .64, .45), "brown": (.6, .4, .26),
                                "dark": (.38, .24, .15)}[tone], .6)


def P(kind, **over):
    """Body presets: adult, big, thin, kid, teen, old."""
    base = {
        "adult": dict(leg_h=.8, leg_w=.3, leg_d=.36, leg_x=.17, torso=(.7, .42, .8), head=(.8, .75, .75), arm_w=.21, arm_len=.78),
        "big": dict(leg_h=.74, leg_w=.36, leg_d=.42, leg_x=.22, torso=(1.0, .6, .85), head=(.84, .78, .78), arm_w=.25, arm_len=.78),
        "thin": dict(leg_h=1.0, leg_w=.24, leg_d=.3, leg_x=.14, torso=(.55, .35, .9), head=(.7, .7, .82), arm_w=.16, arm_len=.88),
        "kid": dict(leg_h=.55, leg_w=.26, leg_d=.3, leg_x=.14, torso=(.58, .36, .55), head=(.74, .7, .7), arm_w=.18, arm_len=.55, eye=1.15),
        "teen": dict(leg_h=.7, leg_w=.27, leg_d=.32, leg_x=.15, torso=(.62, .38, .68), head=(.76, .72, .72), arm_w=.19, arm_len=.68, eye=1.08),
        "old": dict(leg_h=.7, leg_w=.27, leg_d=.32, leg_x=.15, torso=(.66, .42, .72), head=(.76, .72, .72), arm_w=.2, arm_len=.7),
    }[kind].copy()
    base.update(over)
    return base


def hair_cap(name, arm, g, m, back=.3, sides=0.0):
    t, f = g.top, g.front
    w, d = g.hs[0] + .04, g.hs[1] + .04
    box(f"{name}_hair", (w, d, .14), (0, 0, t - .03), m, arm, "Head", bevel=.05)
    if back:
        box(f"{name}_hairBack", (w, .1, back), (0, d / 2 - .03, t - back / 2), m, arm, "Head", bevel=.04)
    if sides:
        for s in (1, -1):
            box(f"{name}_hairSide{s}", (.1, d * .8, sides), (s * (w / 2 - .02), .05, t - sides / 2), m, arm, "Head", bevel=.04)


def glasses(name, arm, g, m, r=.15, drop=0.0):
    s = g.hs[0] / .8
    ez = g.hc[2] + .05 * s - drop
    for S, sx in (("L", 1), ("R", -1)):
        torus(f"{name}_glass{S}", r * s, .016, (sx * .18 * s, g.front - .045, ez), m, arm, "Head")
    box(f"{name}_bridge", (.07, .02, .02), (0, g.front - .045, ez + .03), m, arm, "Head", bevel=0)


SIT = {"HipL": (-90, 0, 0), "HipR": (-90, 0, 0), "KneeL": (90, 0, 0), "KneeR": (90, 0, 0),
       "ShoulderL": (-25, 0, 0), "ShoulderR": (-25, 0, 0), "ElbowL": (-30, 0, 0), "ElbowR": (-30, 0, 0)}


def sit(arm, g):
    """Seated pose; lowers the character so the feet touch the ground. Returns the ground z in rest space.
    Marks arm["sit"]/arm["z0"] so shot scripts can keep it seated when they re-place or reset it."""
    pose(arm, SIT)
    k = g.hip * .5 - .03
    arm.location.z = -k
    arm["sit"], arm["z0"] = 1, -k
    return k


def held(name, arm, g, side, size, m, dy=-.12, dz=0.0, rot=(0, 0, 0), bevel=.02):
    """A box held in one hand (side 'L' or 'R'), parented to that forearm."""
    x = (1 if side == "L" else -1) * g.sx
    return box(name, size, (x, dy, g.wrist + dz), m, arm, "Elbow" + side, bevel=bevel, rot=rot)


def finish(arm, g, x, extra=0.0):
    arm["height"] = g.top + extra
    arm.location.x = x
    return arm


# ---------------------------------------------------------------- people
def don_ernesto(x=0, name="DonErnesto"):
    arm, g = humanoid(name, P("big", skin=skin("tan"), top=mat("ernesto_shirt", (.55, .7, .9)),
                              legs=mat("ernesto_trousers", (.25, .25, .3)), shoes="shoe"))
    white = mat("apron_white", (.95, .95, .93), .7)
    box(f"{name}_apron", (.86, .06, .95), (0, -.32, g.hip + .25), white, arm, "Torso", bevel=.02)
    box(f"{name}_apronStrap", (.5, .05, .06), (0, -.32, g.neck - .05), white, arm, "Torso", bevel=.01)
    box(f"{name}_cap", (.78, .74, .22), (0, 0, g.top + .1), white, arm, "Head", bevel=.06)
    s = g.hs[0] / .8
    for S, sx in (("L", 1), ("R", -1)):  # huge bushy brows over every expression
        box(f"{name}_bushyBrow{S}", (.28, .07, .1), (sx * .18 * s, g.front - .03, g.hc[2] + .2 * s), mat("bushy_hair", (.2, .15, .12), .9),
            arm, "Head", bevel=.03, rot=(0, -sx * 12, 0))
    face(arm, "angry")
    return finish(arm, g, x, .2)


def nico(x=0, name="Nico"):
    arm, g = humanoid(name, P("kid", skin=skin("brown"), top=mat("nico_hoodie", (.95, .45, .1)),
                              legs=mat("jeans", (.15, .3, .65)), shoes=mat("sneaker_white", (.9, .9, .9), .5)))
    hair_cap(name, arm, g, mat("hair_black", (.06, .05, .05), .8), back=.15)
    strap = mat("goggle_strap", (.35, .22, .12), .6)
    box(f"{name}_goggleStrap", (g.hs[0] + .05, g.hs[1] + .05, .06), (0, 0, g.top - .14), strap, arm, "Head", bevel=.02)
    for s in (1, -1):
        cyl(f"{name}_goggle{s}", .1, .08, (s * .14, g.front - .04, g.top - .14), mat("goggle_lens", (.4, .8, .9), .05), arm, "Head", rot=(90, 0, 0), bevel=.02)
    k = sit(arm, g)
    chair, metal = mat("chair_blue", (.15, .3, .7), .4), mat("metal", (.7, .7, .75), .25)
    seat = g.hip - .06
    box(f"{name}_seat", (.62, .55, .08), (0, .05, seat), chair, arm, "Root")
    box(f"{name}_back", (.62, .08, .6), (0, .32, seat + .3), chair, arm, "Root")
    for s in (1, -1):
        cyl(f"{name}_wheel{s}", .32, .06, (s * .4, .12, k + .32), mat("tyre", (.08, .08, .08), .6), arm, "Root", rot=(0, 90, 0), bevel=.02)
        cyl(f"{name}_hub{s}", .1, .08, (s * .4, .12, k + .32), metal, arm, "Root", rot=(0, 90, 0))
        cyl(f"{name}_caster{s}", .07, .05, (s * .22, -.42, k + .07), mat("tyre", (.08, .08, .08), .6), arm, "Root", rot=(0, 90, 0))
    box(f"{name}_footrest", (.5, .2, .04), (0, -.45, k + .2), metal, arm, "Root", bevel=.01)
    cyl(f"{name}_antenna", .015, .9, (.28, .38, seat + .9), metal, arm, "Root", verts=8)
    ball(f"{name}_antennaTip", .04, (.28, .38, seat + 1.36), mat("led_red", (1, .1, .1), .3, emit=3), arm, "Root")
    box(f"{name}_toolbox", (.36, .22, .2), (-.12, .46, seat + .05), mat("toolbox_red", (.8, .1, .1), .4), arm, "Root", bevel=.02)
    cyl(f"{name}_lamp", .07, .12, (-.3, .3, seat + .65), mat("lamp", (1, .85, .5), .3, emit=4), arm, "Root", rot=(90, 0, 0))
    face(arm, "happy")
    return finish(arm, g, x, .05 - k)


def vale(x=0, name="Vale"):
    arm, g = humanoid(name, P("teen", skin=skin("pale"), top=mat("vale_hoodie", (.15, .55, .55)),
                              legs=mat("vale_jeans", (.12, .12, .18)), shoes=mat("sneaker_white", (.9, .9, .9), .5)))
    purple = mat("hair_purple", (.55, .2, .85), .7)
    hair_cap(name, arm, g, purple, back=.55, sides=.4)
    box(f"{name}_hood", (.5, .14, .3), (0, .24, g.neck - .02), mat("vale_hoodie", (.15, .55, .55)), arm, "Torso", bevel=.06)
    phones = mat("headphones", (.1, .1, .12), .3)
    for s in (1, -1):
        cyl(f"{name}_earcup{s}", .1, .07, (s * .3, -.08, g.neck + .02), phones, arm, "Torso", rot=(0, 90, 0), bevel=.02)
    box(f"{name}_phoneBand", (.62, .06, .05), (0, .1, g.neck + .05), phones, arm, "Torso", bevel=.02)
    deck = held(f"{name}_skate", arm, g, "L", (.06, .24, .8), mat("skate_deck", (.9, .3, .5), .5), dy=.05, dz=-.05)
    for i, dz in enumerate((-.28, .28)):
        box(f"{name}_skateTruck{i}", (.1, .2, .04), (g.sx + .05, .05, g.wrist - .05 + dz), "metal" if "metal" in bpy.data.materials else mat("metal", (.7, .7, .75), .25),
            arm, "ElbowL", bevel=.01)
    face(arm, "happy")
    return finish(arm, g, x)


def _twin(name, hoodie):
    arm, g = humanoid(name, P("kid", skin=skin("tan"), top=mat(name.lower() + "_hoodie", hoodie),
                              legs=mat("kid_shorts", (.3, .3, .4)), shoes=mat("sneaker_white", (.9, .9, .9), .5)))
    hair_cap(name, arm, g, mat("hair_brown", (.35, .2, .1), .8), back=.15)
    for i in range(4):  # spiky tufts
        box(f"{name}_tuft{i}", (.12, .12, .12), (-.24 + i * .16, -.1, g.top + .08), mat("hair_brown", (.35, .2, .1), .8),
            arm, "Head", bevel=.03, rot=(0, 20 - i * 13, 45))
    s = g.hs[0] / .8
    mz = g.hc[2] - .17 * s - .02 * s
    for i, dx in enumerate((-.04, .04)):  # gap-tooth grin, shown with the happy face
        t = box(f"{name}_tooth{i}", (.05, .02, .045), (dx * s, g.front - .012, mz - .035), "white", bevel=.008)
        t["expr"] = "happy"
        attach(t, arm, "Head")
    face(arm, "happy")
    return arm, g


def gemelos_ruiz(x=0, name="GemelosRuiz"):
    a, g = _twin(name + "A", (.2, .65, .25))
    b, _ = _twin(name + "B", (1, .8, .1))
    b.parent, b.matrix_parent_inverse = a, Matrix()
    b.location.x = .95
    face(a, "happy")
    return finish(a, g, x - .475)  # x = centre of the pair


def maestra_ines(x=0, name="MaestraInes"):
    arm, g = humanoid(name, P("adult", leg_h=.9, torso=(.66, .4, .85), skin=skin("brown"),
                              top=mat("ines_cardigan", (.82, .62, .22)), legs=mat("ines_trousers", (.2, .2, .3)),
                              shoes=mat("black_shoe", (.06, .06, .06), .4)))
    hair_cap(name, arm, g, mat("hair_darkbrown", (.18, .1, .06), .8), back=.6, sides=.35)
    glasses(name, arm, g, mat("glasses_red", (.85, .08, .1), .3))
    for i in range(3):
        cyl(f"{name}_button{i}", .03, .02, (0, -.21, g.hip + .2 + i * .22), mat("button_brown", (.3, .18, .1), .4), arm, "Torso", rot=(90, 0, 0))
    held(f"{name}_notebook", arm, g, "R", (.1, .5, .65), mat("notebook_blue", (.15, .3, .75), .5), dy=-.1, dz=.2)
    face(arm, "neutral")
    return finish(arm, g, x)


def doctora_kowalski(x=0, name="DoctoraKowalski"):
    coat = mat("lab_coat", (.96, .96, .96), .6)
    arm, g = humanoid(name, P("adult", skin=skin("pale"), top=coat, legs=mat("kowalski_trousers", (.25, .3, .4)),
                              shoes=mat("black_shoe", (.06, .06, .06), .4)))
    box(f"{name}_coatTail", (.74, .46, .45), (0, 0, g.hip - .15), coat, arm, "Torso", bevel=.03)
    box(f"{name}_shirt", (.18, .03, .5), (0, -.215, g.neck - .3), mat("kowalski_shirt", (.4, .75, .6), .6), arm, "Torso", bevel=.01)
    hair_cap(name, arm, g, mat("hair_blonde", (.95, .78, .38), .7), back=.42, sides=.42)
    hx = -g.sx  # giant magnifying glass in the right hand
    box(f"{name}_lensHandle", (.06, .06, .35), (hx, -.12, g.wrist + .05), mat("handle_black", (.08, .08, .08), .4), arm, "ElbowR", bevel=.02)
    torus(f"{name}_lensRing", .26, .035, (hx, -.12, g.wrist + .48), mat("brass", (.85, .65, .25), .25), arm, "ElbowR")
    cyl(f"{name}_lensGlass", .25, .02, (hx, -.12, g.wrist + .48), mat("lens_glass", (.75, .9, 1), .02), arm, "ElbowR", rot=(90, 0, 0))
    face(arm, "surprised")
    return finish(arm, g, x)


def anselmo(x=0, name="Anselmo"):
    oil = mat("oilskin", (1, .78, .08), .3)
    arm, g = humanoid(name, P("old", skin=skin("pale"), top=oil, legs=mat("anselmo_trousers", (.2, .25, .35)),
                              shoes=mat("boots", (.12, .3, .18), .35), mouth_dz=-.04))
    beard = mat("beard_white", (.92, .92, .92), .9)
    box(f"{name}_beard", (.72, .12, .42), (0, g.front - .03, g.hc[2] - .28), beard, arm, "Head", bevel=.08)
    box(f"{name}_moustache", (.4, .07, .08), (0, g.front - .04, g.hc[2] - .12), beard, arm, "Head", bevel=.03)
    cyl(f"{name}_brim", .55, .04, (0, .05, g.top + .02), oil, arm, "Head", rot=(-8, 0, 0))
    box(f"{name}_hat", (.8, .76, .2), (0, 0, g.top + .1), oil, arm, "Head", bevel=.08)
    bino = mat("binoculars", (.12, .12, .12), .3)
    for s in (1, -1):
        cyl(f"{name}_bino{s}", .06, .2, (s * .07, -.27, g.neck - .3), bino, arm, "Torso", rot=(90, 0, 0), bevel=.01)
    box(f"{name}_binoStrap", (.04, .02, .4), (.18, -.22, g.neck - .15), mat("strap_leather", (.35, .2, .1), .6), arm, "Torso", bevel=0, rot=(0, -25, 0))
    face(arm, "neutral")
    return finish(arm, g, x, .15)


def dona_pura(x=0, name="DonaPura"):
    arm, g = humanoid(name, P("big", torso=(.95, .58, .8), skin=skin("tan"), top=mat("pura_dress", (.85, .45, .55)),
                              legs=mat("pura_stockings", (.85, .7, .6)), shoes=mat("black_shoe", (.06, .06, .06), .4)))
    hair = mat("hair_brown", (.35, .2, .1), .8)
    hair_cap(name, arm, g, hair, back=.25)
    ball(f"{name}_bun", .2, (0, .05, g.top + .17), hair, arm, "Head")
    box(f"{name}_apron", (.8, .06, .85), (0, -.3, g.hip + .2), mat("apron_white", (.95, .95, .93), .7), arm, "Torso", bevel=.02)
    flour = mat("flour", (1, 1, 1), .95)
    s = g.hs[0] / .8
    for i, (fx, fz, r) in enumerate(((.25, -.05, .05), (-.05, -.1, .035), (-.28, .1, .03))):
        cyl(f"{name}_flour{i}", r, .01, (fx * s, g.front - .006, g.hc[2] + fz * s), flour, arm, "Head", rot=(90, 0, 0))
    hx = -g.sx
    cyl(f"{name}_rollingPin", .06, .55, (hx, -.18, g.wrist), mat("pin_wood", (.75, .55, .3), .6), arm, "ElbowR", rot=(0, 90, 0))
    face(arm, "happy")
    return finish(arm, g, x, .3)


def mariela(x=0, name="Mariela"):
    arm, g = humanoid(name, P("adult", skin=skin("dark"), top=mat("post_uniform", (.2, .35, .65)),
                              legs=mat("post_trousers", (.12, .15, .3)), shoes=mat("black_shoe", (.06, .06, .06), .4)))
    hair_cap(name, arm, g, mat("hair_black", (.06, .05, .05), .8), back=.2)
    ball(f"{name}_puff", .16, (0, .32, g.top - .15), mat("hair_black", (.06, .05, .05), .8), arm, "Head")
    cap = mat("post_cap", (.1, .15, .35), .6)
    box(f"{name}_cap", (.84, .8, .16), (0, 0, g.top + .04), cap, arm, "Head", bevel=.05)
    box(f"{name}_visor", (.55, .28, .04), (0, g.front - .1, g.top - .02), cap, arm, "Head", bevel=.02)
    leather = mat("satchel_leather", (.45, .25, .1), .5)
    box(f"{name}_satchel", (.12, .45, .38), (.42, 0, g.hip + .05), leather, arm, "Torso", bevel=.03)
    box(f"{name}_satchelStrap", (.06, .44, .04), (0, 0, g.neck - .05), leather, arm, "Torso", bevel=0)
    # red bicycle standing beside her (moves with her root)
    red, tyre = mat("bike_red", (.85, .08, .08), .3), mat("tyre", (.08, .08, .08), .6)
    bx = -.9
    for i, by in enumerate((-.55, .55)):
        torus(f"{name}_bikeWheel{i}", .34, .04, (bx, by, .38), tyre, arm, "Root", rot=(0, 90, 0))
    box(f"{name}_bikeFrame", (.05, 1.0, .06), (bx, 0, .62), red, arm, "Root", bevel=.01, rot=(10, 0, 0))
    box(f"{name}_bikeDown", (.05, .06, .6), (bx, -.2, .45), red, arm, "Root", bevel=.01, rot=(-35, 0, 0))
    box(f"{name}_bikeSeat", (.14, .26, .06), (bx, .35, .82), mat("bike_seat", (.1, .1, .1), .5), arm, "Root", bevel=.02)
    box(f"{name}_bikeBar", (.5, .05, .05), (bx, -.5, .95), "metal" if "metal" in bpy.data.materials else mat("metal", (.7, .7, .75), .25),
        arm, "Root", bevel=.01)
    box(f"{name}_bikeBasket", (.36, .3, .22), (bx, -.68, .8), leather, arm, "Root", bevel=.02)
    face(arm, "happy")
    return finish(arm, g, x, .2)


def sargento_bermudez(x=0, name="SargentoBermudez"):
    blue = mat("police_blue", (.1, .18, .42), .5)
    arm, g = humanoid(name, P("adult", torso=(.78, .46, .82), skin=skin("tan"), top=blue, legs=blue,
                              shoes=mat("black_shoe", (.06, .06, .06), .4)))
    box(f"{name}_belt", (.8, .48, .08), (0, 0, g.hip + .05), mat("belt_black", (.05, .05, .05), .3), arm, "Torso", bevel=.01)
    box(f"{name}_cap", (.86, .82, .2), (0, 0, g.top + .06), blue, arm, "Head", bevel=.05)
    box(f"{name}_visor", (.6, .3, .04), (0, g.front - .1, g.top - .03), mat("belt_black", (.05, .05, .05), .3), arm, "Head", bevel=.02)
    cyl(f"{name}_badge", .06, .02, (0, g.front - .015, g.top + .08), mat("gold", (1, .72, .15), .25), arm, "Head", rot=(90, 0, 0))
    cyl(f"{name}_chestBadge", .05, .02, (.2, -.24, g.neck - .22), mat("gold", (1, .72, .15), .25), arm, "Torso", rot=(90, 0, 0))
    box(f"{name}_whistleCord", (.03, .02, .32), (-.1, -.235, g.neck - .17), mat("cord_white", (.9, .9, .9), .6), arm, "Torso", bevel=0, rot=(0, 20, 0))
    box(f"{name}_whistle", (.09, .05, .05), (-.16, -.25, g.neck - .33), mat("metal", (.7, .7, .75), .25), arm, "Torso", bevel=.015)
    box(f"{name}_moustache", (.3, .06, .06), (0, g.front - .02, g.hc[2] - .12), mat("hair_black", (.06, .05, .05), .8), arm, "Head", bevel=.02)
    face(arm, "neutral")
    return finish(arm, g, x, .15)


def fermin(x=0, name="Fermin"):
    arm, g = humanoid(name, P("thin", skin=skin("pale"), top=mat("fermin_suit", (.45, .42, .3)),
                              legs=mat("fermin_suit", (.45, .42, .3)), shoes=mat("black_shoe", (.06, .06, .06), .4)))
    hair_cap(name, arm, g, mat("hair_black", (.06, .05, .05), .8), back=.1)
    box(f"{name}_tie", (.08, .03, .45), (0, -.185, g.neck - .25), mat("tie_green", (.15, .45, .25), .5), arm, "Torso", bevel=.01)
    glasses(name, arm, g, mat("glasses_black", (.05, .05, .05), .3), r=.11, drop=.13)  # on the tip of his nose
    held(f"{name}_clipboard", arm, g, "L", (.06, .34, .44), mat("clipboard", (.55, .38, .2), .6), dy=-.1, dz=.15)
    held(f"{name}_paper", arm, g, "L", (.065, .3, .36), mat("paper", (.97, .97, .95), .8), dy=-.1, dz=.13, bevel=0)
    face(arm, "neutral")
    return finish(arm, g, x)


def _sister(name):
    arm, g = humanoid(name, P("old", skin=skin("pale"), top=mat("olmedo_check", (.75, .2, .25), .8),
                              legs=mat("olmedo_skirt", (.3, .3, .35), .8), shoes=mat("black_shoe", (.06, .06, .06), .4)))
    hair = mat("grey_hair", (.78, .78, .8), .8)
    hair_cap(name, arm, g, hair, back=.25)
    ball(f"{name}_bun", .15, (0, .18, g.top + .06), hair, arm, "Head")
    return arm, g


def hermanas_olmedo(x=0, name="HermanasOlmedo"):
    a, g = _sister(name + "A")
    b, gb = _sister(name + "B")
    k = sit(a, g)
    sit(b, gb)
    b.parent, b.matrix_parent_inverse = a, Matrix()
    b.location = (1.0, 0, 0)
    wood = mat("bench_wood", (.5, .32, .16), .6)
    seat = g.hip - .06
    box(f"{name}_benchSeat", (2.2, .6, .08), (.5, .05, seat), wood, a, "Root", bevel=.02)
    box(f"{name}_benchBack", (2.2, .06, .45), (.5, .38, seat + .35), wood, a, "Root", bevel=.02)
    for i, bx in enumerate((-.5, 1.5)):
        box(f"{name}_benchLeg{i}", (.08, .5, seat - k), (bx, .05, (seat + k) / 2), mat("metal", (.25, .25, .27), .4), a, "Root", bevel=.01)
    face(a, "happy")
    return finish(a, g, x - .5, .1 - k)  # x = centre of the bench


# ---------------------------------------------------------------- animals
def quadruped(name, body, leg_h, head, color, ears, tail, eye=1.2, eye_mat="white"):
    """Blocky four-legged animal facing -Y; returns (arm, head_centre, front_y, top)."""
    bw, bd, bh = body
    hw, hd, hh = head
    bz = leg_h + bh / 2
    hy, hz = -bd / 2 - hd * .3, leg_h + bh + hh * .3
    bones = [("Root", (0, 0, 0), (0, .3, 0), None), ("Body", (0, bd / 2, bz), (0, -bd / 2, bz), "Root"),
             ("Neck", (0, -bd / 2, bz), (0, hy, hz - hh / 2), "Body"), ("Head", (0, hy, hz - hh / 2), (0, hy, hz + hh / 2), "Neck"),
             ("Tail", (0, bd / 2, bz + bh * .3), (0, bd / 2 + .3, bz + bh * .3 + .3), "Body")]
    legs = []
    for nm, lx, ly in (("LegFL", 1, -1), ("LegFR", -1, -1), ("LegBL", 1, 1), ("LegBR", -1, 1)):
        p = (lx * (bw / 2 - .08), ly * (bd / 2 - .1), leg_h)
        bones.append((nm, p, (p[0], p[1], .02), "Body"))
        legs.append((nm, p))
    arm = rig(name, bones)
    m = mat(name.lower() + "_fur", color, .9)
    box(f"{name}_body", body, (0, 0, bz), m, arm, "Body", bevel=.08)
    box(f"{name}_head", head, (0, hy, hz), m, arm, "Head", bevel=.08)
    for nm, (lx, ly, lz) in legs:
        box(f"{name}_{nm}", (.13, .14, leg_h + .05), (lx, ly, leg_h / 2), m, arm, nm, bevel=.03)
    ears(arm, m, (0, hy, hz), head)
    tail(arm, m, (0, bd / 2, bz + bh * .3))
    hc, front = (0, hy, hz), hy - hd / 2
    faces(arm, name, hc, head, eye, 0, eye_mat)
    face(arm, "neutral")
    arm["height"] = hz + hh / 2 + .2
    return arm, hc, front


def bombilla(x=0, name="Bombilla"):
    def ears(arm, m, hc, hs):  # floppy ears hanging down the sides
        for s in (1, -1):
            box(f"{name}_ear{s}", (.08, .2, .32), (s * (hs[0] / 2 + .03), hc[1] + .05, hc[2] - .02), mat("dog_ear", (.55, .4, .25), .9),
                arm, "Head", bevel=.04, rot=(0, s * 10, 0))

    def tail(arm, m, p):
        box(f"{name}_tail", (.08, .08, .35), (0, p[1] + .1, p[2] + .15), m, arm, "Tail", bevel=.03, rot=(35, 0, 0))

    arm, hc, front = quadruped(name, (.6, 1.0, .5), .35, (.55, .5, .5), (.88, .72, .48), ears, tail)
    glow = mat("dog_glow", (.3, .7, 1), .3, emit=5)
    for i, (sx, sy, sz, r) in enumerate(((1, -.2, .1, .08), (1, .25, -.05, .06), (-1, 0, .05, .09), (-1, .3, .12, .05), (0, .1, .26, .07))):
        if sx:
            cyl(f"{name}_spot{i}", r, .02, (sx * .305, sy, .35 + .25 + sz), glow, arm, "Body", rot=(0, 90, 0))
        else:
            cyl(f"{name}_spot{i}", r, .02, (0, sy, .35 + .5 + .005), glow, arm, "Body")
    box(f"{name}_nose", (.12, .06, .08), (0, front - .02, hc[2] - .1), "black", arm, "Head", bevel=.03)
    face(arm, "happy")
    arm.location.x = x
    return arm


def polvora(x=0, name="Polvora"):
    def ears(arm, m, hc, hs):
        for s, col in ((1, m), (-1, mat("cat_white_ear", (.95, .95, .95), .8))):
            o = cone(f"{name}_ear{s}", .1, 0, .16, (s * .14, hc[1] + .02, hc[2] + hs[2] / 2 + .07), col, verts=4)
            o.rotation_euler.z = R(45)
            attach(o, arm, "Head")

    def tail(arm, m, p):
        box(f"{name}_tail", (.06, .06, .5), (0, p[1] + .05, p[2] + .25), m, arm, "Tail", bevel=.025, rot=(15, 0, 0))

    arm, hc, front = quadruped(name, (.4, .75, .4), .28, (.45, .4, .4), (.06, .06, .07), ears, tail,
                               eye=1.25, eye_mat=mat("cat_eye", (1, .85, .1), .2))
    box(f"{name}_nose", (.06, .04, .04), (0, front - .015, hc[2] - .07), mat("cat_nose", (.9, .5, .6), .5), arm, "Head", bevel=.015)
    face(arm, "neutral")
    arm.location.x = x
    return arm


BUILDS = {
    "don_ernesto": (don_ernesto, "angry"), "bombilla": (bombilla, "happy"), "polvora": (polvora, "surprised"),
    "nico": (nico, "happy"), "vale": (vale, "happy"), "gemelos_ruiz": (gemelos_ruiz, "happy"),
    "maestra_ines": (maestra_ines, "happy"), "doctora_kowalski": (doctora_kowalski, "surprised"),
    "anselmo": (anselmo, "scared"), "dona_pura": (dona_pura, "happy"), "mariela": (mariela, "happy"),
    "sargento_bermudez": (sargento_bermudez, "angry"), "fermin": (fermin, "scared"), "hermanas_olmedo": (hermanas_olmedo, "happy"),
}

if __name__ == "__main__":
    wanted = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else list(BUILDS)
    for key in wanted:
        fn, expr = BUILDS[key]
        char_main(fn, key, expr34=expr)
