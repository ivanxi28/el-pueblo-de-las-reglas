# Cast lineup: all four characters side by side -> cast_lineup.png, cast_lineup.blend
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common, teo, lola, abuela, alcalde

t = time.time()
common.stage()
for mod, x, expr in ((teo, -2.3, "scared"), (lola, -.85, "happy"), (abuela, .55, "neutral"), (alcalde, 2.1, "surprised")):
    common.face(mod.build(x), expr)
common.camera((0, -15, 1.6), (0, 0, 1.3))
common.render("cast_lineup_v2.png")
common.save("cast_lineup_v2.blend")
print(f"DONE lineup total {time.time() - t:.1f}s")
