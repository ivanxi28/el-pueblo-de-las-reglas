# Lola - 8-year-old girl: pigtails with yellow ribbons, red raincoat, yellow boots, grey bunny.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import humanoid, box, cyl, mat, char_main


def build(x=0, name="Lola"):
    coat, boots = mat("lola_coat", (.85, .08, .08), .35), mat("lola_boots", (1, .78, .05), .35)
    arm, g = humanoid(name, dict(
        leg_h=.55, leg_w=.26, leg_d=.3, leg_x=.14, torso=(.58, .36, .55), head=(.74, .7, .7),
        arm_w=.18, arm_len=.55, top=coat, legs=mat("lola_tights", (.2, .2, .35)),
        lower_legs=boots, shoes=boots, eye=1.15))
    hair, ribbon, plush = mat("lola_hair", (.35, .18, .08)), mat("ribbon", (1, .85, .1), .4), mat("plush", (.62, .62, .65), .95)
    t, f = g.top, g.front
    box(f"{name}_coatSkirt", (.66, .42, .24), (0, 0, g.hip + .06), coat, arm, "Torso")
    for i, z in enumerate((g.hip + .3, g.hip + .45)):
        cyl(f"{name}_button{i}", .03, .02, (0, -.19, z), ribbon, arm, "Torso", rot=(90, 0, 0))
    box(f"{name}_hairCap", (.78, .74, .16), (0, 0, t - .04), hair, arm, "Head", bevel=.05)
    box(f"{name}_fringe", (.76, .06, .1), (0, f - .02, t - .1), hair, arm, "Head", bevel=.03)
    box(f"{name}_hairBack", (.78, .1, .5), (0, .35, t - .3), hair, arm, "Head", bevel=.04)
    for S, s in (("L", 1), ("R", -1)):
        box(f"{name}_pigtail{S}", (.15, .17, .36), (s * .47, .05, t - .36), hair, arm, "Head", bevel=.06, rot=(0, -s * 15, 0))
        box(f"{name}_ribbon{S}", (.22, .2, .09), (s * .44, .05, t - .17), ribbon, arm, "Head", bevel=.03)
    # grey bunny held in her right hand
    hx, hz = -g.sx, g.wrist
    box(f"{name}_bunnyBody", (.16, .12, .2), (hx, -.15, hz - .02), plush, arm, "ElbowR", bevel=.04)
    box(f"{name}_bunnyHead", (.15, .12, .13), (hx, -.15, hz + .14), plush, arm, "ElbowR", bevel=.04)
    for i, dx in enumerate((-.035, .035)):
        box(f"{name}_bunnyEar{i}", (.04, .03, .13), (hx + dx, -.15, hz + .26), plush, arm, "ElbowR", bevel=.015)
        box(f"{name}_bunnyEye{i}", (.02, .01, .02), (hx + dx, -.215, hz + .15), "black", arm, "ElbowR", bevel=0)
    arm["height"] = t
    arm.location.x = x
    return arm


if __name__ == "__main__":
    char_main(build, "lola", expr34="happy")
