# Teo - blocky boy with orange beanie and striped scarf.
# Run: blender -b -P teo.py  -> teo.blend, teo_front.png, teo_34.png
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import humanoid, box, ball, mat, char_main


def build(x=0, name="Teo"):
    arm, g = humanoid(name, dict(
        leg_h=.8, leg_w=.32, leg_d=.36, leg_x=.18, torso=(.7, .4, .75), head=(.8, .75, .75),
        arm_w=.22, arm_len=.75, top=mat("teo_jacket", (.45, .26, .12)),
        legs=mat("jeans", (.15, .3, .65)), shoes="shoe"))
    beanie, scarf, white = mat("teo_beanie", (1, .42, .05)), mat("teo_scarf", (.1, .35, .9)), "white"
    z = g.top
    box(f"{name}_beanie", (.86, .81, .3), (0, 0, z + .055), beanie, arm, "Head", bevel=.07)
    box(f"{name}_beanieCuff", (.9, .85, .12), (0, 0, z - .075), mat("teo_beanie_rib", (1, .42, .05)), arm, "Head")
    ball(f"{name}_pompom", .13, (0, 0, z + .27), mat("teo_pompom_wool", (1, .55, .15)), arm, "Head")
    dark = mat("teo_jacket_dark", (.32, .18, .08))
    box(f"{name}_zip", (.03, .02, .62), (-.08, -.205, g.hip + .36), "shoe", arm, "Torso", bevel=0)
    for S, s in (("L", 1), ("R", -1)):
        box(f"{name}_pocket{S}", (.2, .03, .14), (s * .2, -.205, g.hip + .14), dark, arm, "Torso", bevel=.01)
    n = g.neck
    box(f"{name}_scarf", (.78, .48, .16), (0, 0, n - .03), scarf, arm, "Torso", bevel=.05)
    box(f"{name}_scarfRing", (.79, .49, .04), (0, 0, n - .03), white, arm, "Torso", bevel=0)
    box(f"{name}_scarfTail", (.16, .06, .45), (.2, -.23, n - .25), scarf, arm, "Torso", bevel=.03)
    for i, dz in enumerate((.13, .25, .37)):
        box(f"{name}_stripe{i}", (.17, .065, .035), (.2, -.23, n - dz), white, arm, "Torso", bevel=0)
    arm["height"] = z + .2
    arm.location.x = x
    return arm


if __name__ == "__main__":
    char_main(build, "teo", expr34="happy")
