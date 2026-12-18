# Abuela Remedios - elderly lady: round glasses, grey bun, purple shawl, long grey skirt, carved cane.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import humanoid, box, cyl, torus, mat, pose, char_main


def build(x=0, name="Abuela"):
    skirt = mat("abuela_skirt", (.42, .42, .46), .8)
    arm, g = humanoid(name, dict(
        leg_h=.7, leg_w=.26, leg_d=.32, leg_x=.15, torso=(.66, .42, .72), head=(.76, .72, .72),
        arm_w=.2, arm_len=.7, top=mat("abuela_blouse", (.75, .65, .82)),
        legs=skirt, shoes=mat("black_shoe", (.06, .06, .06), .4)))
    hair, shawl = mat("grey_hair", (.78, .78, .8), .8), mat("abuela_shawl", (.42, .16, .55), .95)
    wood, dark = mat("cane_wood", (.35, .19, .07), .5), mat("cane_dark", (.2, .1, .04), .5)
    frame = mat("glasses", (.25, .15, .06), .3)
    t, f, hc, n = g.top, g.front, g.hc, g.neck
    box(f"{name}_skirt", (.76, .52, .62), (0, 0, .46), skirt, arm, "Root")
    box(f"{name}_shawl", (.92, .54, .18), (0, 0, n - .06), shawl, arm, "Torso", bevel=.06)
    box(f"{name}_shawlPoint", (.3, .05, .3), (0, -.22, n - .2), shawl, arm, "Torso", bevel=.03, rot=(0, 45, 0))
    box(f"{name}_hairCap", (.8, .76, .14), (0, 0, t - .03), hair, arm, "Head", bevel=.05)
    cyl(f"{name}_bun", .15, .16, (0, .16, t + .08), hair, arm, "Head", bevel=.04)
    s = g.hs[0] / .8
    ez = hc[2] + .05 * s
    for S, sx in (("L", 1), ("R", -1)):
        torus(f"{name}_glass{S}", .155 * s, .016, (sx * .18 * s, f - .045, ez), frame, arm, "Head")
    box(f"{name}_bridge", (.07, .02, .02), (0, f - .045, ez + .03), frame, arm, "Head", bevel=0)
    # carved cane in the right hand
    hx, hz = -g.sx, g.wrist
    cyl(f"{name}_cane", .03, hz + .02, (hx, -.06, (hz + .02) / 2), wood, arm, "ElbowR", verts=12)
    box(f"{name}_caneHandle", (.05, .18, .05), (hx, -.12, hz + .04), wood, arm, "ElbowR", bevel=.02)
    for i, z in enumerate((.15, .3, .45)):
        cyl(f"{name}_caneRing{i}", .04, .03, (hx, -.06, z), dark, arm, "ElbowR", verts=12)
    pose(arm, {"Torso": (14, 0, 0), "Neck": (-10, 0, 0)})  # slightly hunched
    arm["height"] = t + .16
    arm.location.x = x
    return arm


if __name__ == "__main__":
    char_main(build, "abuela", expr34="happy")
