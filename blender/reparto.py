# Whole cast together in the plaza: ..\reparto_completo.png (1920x1080) and ..\reparto_completo_vertical.png (1080x1920).
# Run: blender -b -P reparto.py [-- --preview]
import os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy
import common, town, teo, lola, abuela, alcalde, fisherman, cast2
from common import face, camera, render, R

t0 = time.time()
PREVIEW = "--preview" in sys.argv
OUT = os.path.dirname(HERE)
common.reset()
town.build()
town.lighting("day")
scn = bpy.context.scene

back = [(cast2.BUILDS[k][0], e) for k, e in (("fermin", "neutral"), ("maestra_ines", "happy"), ("don_ernesto", "angry"),
                                               ("sargento_bermudez", "neutral"), ("dona_pura", "happy"), ("anselmo", "happy"),
                                               ("doctora_kowalski", "surprised"), ("mariela", "happy"))]
back[3:3] = [(alcalde.build, "happy"), (lambda: fisherman.build(name="Pescador1", variant=0), "neutral"),
             (lambda: fisherman.build(name="Pescador2", variant=1), "happy")]
front = [(cast2.BUILDS["hermanas_olmedo"][0], "happy"), (abuela.build, "happy"), (cast2.BUILDS["vale"][0], "happy"),
         (teo.build, "happy"), (lola.build, "happy"), (cast2.BUILDS["nico"][0], "happy"), (cast2.BUILDS["gemelos_ruiz"][0], "happy")]
pets = [(cast2.BUILDS["bombilla"][0], "happy", (2.2, 11.6)), (cast2.BUILDS["polvora"][0], "surprised", (-2.6, 11.4))]

y0 = 13.0  # in front of the fountain (0, 20), facing the camera at -Y
for row, y, gap in ((back, y0 + 2.2, 1.55), (front, y0, 1.75)):
    widths = [2.2 if fn in (cast2.BUILDS["hermanas_olmedo"][0], cast2.BUILDS["gemelos_ruiz"][0]) else 1 for fn, _ in row]
    total = sum(w * gap for w in widths)
    x = -total / 2
    for (fn, e), w in zip(row, widths):
        a = fn()
        cx = x + w * gap / 2
        a.location.x += cx  # builders already offset pairs so x is their centre
        a.location.y = y
        face(a, e)
        x += w * gap
for fn, e, (x, y) in pets:
    a = fn()
    a.location.x, a.location.y, a.rotation_euler.z = x, y, R(-20 if x > 0 else 20)
    face(a, e)

r = scn.render
if PREVIEW:
    r.resolution_percentage = 50
r.resolution_x, r.resolution_y = 1920, 1080
camera((0, -1.5, 2.8), (0, 14, 1.75), 30)
render(os.path.join(OUT, "reparto_completo.png"))
r.resolution_x, r.resolution_y = 1080, 1920
camera((0, -7, 4.5), (0, 14, 2.4), 26)
render(os.path.join(OUT, "reparto_completo_vertical.png"))
common.save("reparto_completo.blend")
print(f"DONE reparto total {time.time() - t0:.1f}s")
