# Generic fisherman NPC: yellow oilskins, cap, rubber boots. variant 0/1 changes cap and beard.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import humanoid, box, mat, char_main


def build(x=0, name="Pescador", variant=0):
    oil = mat("oilskin", (1, .78, .08), .3)
    arm, g = humanoid(name, dict(
        leg_h=.78, leg_w=.33, leg_d=.38, leg_x=.19, torso=(.76, .46, .78), head=(.8, .76, .76),
        arm_w=.23, arm_len=.76, top=oil, legs=oil, lower_legs=mat("boots", (.12, .3, .18), .35),
        shoes=mat("boots", (.12, .3, .18), .35), mouth_dz=-.04 if variant else 0))
    cap = mat("cap_navy", (.1, .14, .3), .8) if variant == 0 else mat("cap_red", (.6, .12, .1), .8)
    t, f, hc = g.top, g.front, g.hc
    box(f"{name}_cap", (.84, .8, .16), (0, 0, t + .02), cap, arm, "Head", bevel=.05)
    box(f"{name}_peak", (.6, .3, .05), (0, f - .1, t - .02), cap, arm, "Head", bevel=.02)
    box(f"{name}_collar", (.84, .52, .12), (0, 0, g.neck - .04), oil, arm, "Torso", bevel=.04)
    for i in range(3):
        box(f"{name}_clasp{i}", (.07, .03, .04), (0, -.235, g.hip + .2 + i * .2), "black", arm, "Torso", bevel=.01)
    box(f"{name}_pocket", (.22, .03, .16), (.2, -.235, g.hip + .15), oil, arm, "Torso", bevel=.015)
    if variant:
        box(f"{name}_beard", (.7, .08, .3), (0, f - .02, hc[2] - .26), mat("beard", (.45, .45, .47), .9), arm, "Head", bevel=.05)
    arm["height"] = t + .1
    arm.location.x = x
    return arm


if __name__ == "__main__":
    char_main(build, "pescador", expr34="scared")
