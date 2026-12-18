# Renders every animated shot of every episode. Resumable: shots whose .mp4 exists are skipped.
#   render_all.bat              -> final quality (1080x1920, 32 samples) into epN\blender_anim\
#   render_all.bat --preview    -> 540x960, 8 samples into epN\blender_anim_preview\
#   render_all.bat --force      -> re-render even if the mp4 exists
#   render_all.bat --ep ep1 --part 1   -> only that episode / only that part (1 or 2)
# Afterwards each episode's clips are joined in shot order into epN\<folder>\episodio_completo.mp4 (needs ffmpeg in PATH).
import os, sys, subprocess, shutil, glob, json

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
EPISODES = sorted(glob.glob(os.path.join(HERE, "shots_ep*.py")))
EPISODES = [e for e in EPISODES if not e.endswith("_v1.py")]

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
preview, force = "--preview" in args, "--force" in args
opt = lambda k: args[args.index(k) + 1] if k in args else None
if opt("--ep"):
    EPISODES = [e for e in EPISODES if os.path.basename(e) == f"shots_{opt('--ep')}.py"]
sys.path.insert(0, HERE)


def part_tags(name, part):
    """Shot tags of one part, for the SHOTS filter."""
    if name == "ep1":
        from guiones import EP1_ORDER
        n = {14: 3, 20: 3, 21: 2}
        return [f"b{b:02d}_s{s}" for b in EP1_ORDER[part] for s in range(1, n.get(b, 5) + 1)]
    blocks = json.load(open(os.path.join(ROOT, name, f"blocks_{name}.json"), encoding="utf-8"))["blocks"]
    return [sh["shot"] for b in blocks if b["part"] == part for sh in b["shots"]]
blender = os.environ.get("BLENDER") or (sys.executable if os.path.basename(sys.executable).lower().startswith("blender")
                                         else shutil.which("blender"))
if not blender or not os.path.exists(blender):
    import bpy  # running inside blender -P: bpy.app.binary_path is the exe
    blender = bpy.app.binary_path

for ep in EPISODES:
    name = os.path.basename(ep)[6:-3]  # shots_ep1.py -> ep1
    env = dict(os.environ, ANIM="1", PREVIEW="1" if preview else "0", FORCE="1" if force else "0")
    if opt("--part"):
        env["SHOTS"] = ",".join(part_tags(name, int(opt("--part"))))
    print(f"=== {name}: {'preview' if preview else 'final'} ===", flush=True)
    r = subprocess.run([blender, "-b", "--python-exit-code", "1", "-P", ep], env=env)
    if r.returncode:
        print(f"!!! {name} failed (exit {r.returncode}); the next run resumes from the missing shots")
        continue
    out = os.path.join(ROOT, name, "blender_anim_preview" if preview else "blender_anim")
    clips = sorted(f for f in os.listdir(out) if f.startswith("b") and f.endswith(".mp4") and "_0" not in f)
    ff = shutil.which("ffmpeg")
    if not (clips and ff):
        print("!!! ffmpeg not in PATH: clips not joined")
        continue
    js = os.path.join(ROOT, name, f"blocks_{name}.json")
    if name == "ep1":  # ep1 is re-cut: its blocks don't play in number order
        from guiones import EP1_ORDER
        seq = EP1_ORDER[1] + EP1_ORDER[2]
        clips.sort(key=lambda c: (seq.index(int(c[1:3])) if int(c[1:3]) in seq else 99, c))
        part_of = {b: p for p, bs in EP1_ORDER.items() for b in bs}
    else:
        part_of = ({b["block"]: b["part"] for b in json.load(open(js, encoding="utf-8"))["blocks"]} if os.path.exists(js) else {})
    groups = {"episodio_completo": clips}
    for p in (1, 2):
        groups[f"parte{p}"] = [c for c in clips if part_of.get(int(c[1:3])) == p]
    for title, cs in groups.items():
        if not cs:
            continue
        lst = os.path.join(out, f"lista_{title}.txt")
        with open(lst, "w") as fh:
            fh.writelines(f"file '{c}'\n" for c in cs)
        subprocess.run([ff, "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy",
                        os.path.join(out, title + ".mp4")])
        print(f"joined {len(cs)} clips -> {out}\\{title}.mp4")
