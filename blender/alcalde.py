# Alcalde Ordonez - chubby mayor: huge black moustache, red sash, small top hat, grey suit, gold buttons.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import humanoid, box, cyl, mat, char_main


def build(x=0, name="Alcalde"):
    suit = mat("alcalde_suit", (.38, .4, .45), .6)
    arm, g = humanoid(name, dict(
        leg_h=.72, leg_w=.36, leg_d=.42, leg_x=.22, torso=(.98, .62, .85), head=(.82, .78, .78),
        arm_w=.24, arm_len=.78, top=suit, legs=suit, shoes=mat("black_shoe", (.06, .06, .06), .4),
        mouth_dz=-.06))
    gold, sash, hat = mat("gold", (1, .72, .15), .25), mat("sash", (.8, .04, .08), .5), mat("hat", (.04, .04, .04), .35)
    t, f, hc = g.top, g.front, g.hc
    zc = g.hip + .85 / 2
    box(f"{name}_belly", (.9, .1, .75), (0, -.33, zc), suit, arm, "Torso", bevel=.05)
    for i, z in enumerate((zc - .25, zc - .05, zc + .2)):
        cyl(f"{name}_button{i}", .035, .03, (0, -.39, z), gold, arm, "Torso", rot=(90, 0, 0))
    box(f"{name}_sashFront", (.2, .04, 1.0), (0, -.395, zc), sash, arm, "Torso", bevel=.01, rot=(0, 35, 0))
    box(f"{name}_sashBack", (.2, .04, 1.0), (0, .325, zc), sash, arm, "Torso", bevel=.01, rot=(0, -35, 0))
    box(f"{name}_moustache", (.44, .07, .09), (0, f - .02, hc[2] - .14), "black", arm, "Head", bevel=.03)
    for S, s in (("L", 1), ("R", -1)):
        box(f"{name}_moustacheTip{S}", (.13, .06, .07), (s * .26, f - .02, hc[2] - .11), "black", arm, "Head",
            bevel=.025, rot=(0, -s * 30, 0))
    cyl(f"{name}_hatBrim", .32, .03, (0, 0, t + .03), hat, arm, "Head")
    cyl(f"{name}_hat", .2, .32, (0, 0, t + .2), hat, arm, "Head")
    cyl(f"{name}_hatBand", .205, .06, (0, 0, t + .08), sash, arm, "Head")
    arm["height"] = t + .36
    arm.location.x = x
    return arm


if __name__ == "__main__":
    char_main(build, "alcalde", expr34="surprised")
