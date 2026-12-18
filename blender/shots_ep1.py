# Episode 1 storyboard: 5 shots per 10 s block (Part 1 = blocks 1-13).
# Stills: blender -b -P shots_ep1.py -> ..\ep1\frames_v2\bXX_sY.png   (SHOTS=b04_s1,... renders only those)
# Clips:  ANIM=1 [PREVIEW=1] -> ..\ep1\blender_anim[_preview]\bXX_sY.mp4  (or use render_all.bat)
import os, sys, time, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy
from mathutils import Matrix, Vector
from bpy_extras.object_utils import world_to_camera_view
import common
from common import mat, box, ball, pose, face, camera, render, R
import town, teo, fisherman, lola, abuela, alcalde, cast2
from common import dup_char

ANIM = os.environ.get("ANIM") == "1"  # ANIM=1: 2 s clips (48 frames @24 fps) instead of stills
PREVIEW = os.environ.get("PREVIEW") == "1"  # 540x960, 8 samples: quick checks on a slow PC
OUT = os.environ.get("OUT_DIR") or os.path.join(os.path.dirname(HERE), "ep1", ("blender_anim_preview" if PREVIEW else "blender_anim") if ANIM else
                   ("frames_preview" if PREVIEW else "frames_v2"))  # v1 stays in ep1\frames
os.makedirs(OUT, exist_ok=True)
scn = None


# ---------------- mist + mirage ----------------
def mist():
    m = bpy.data.materials.new("mist")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    vol, out = nt.nodes.new("ShaderNodeVolumePrincipled"), nt.nodes.new("ShaderNodeOutputMaterial")
    vol.inputs["Color"].default_value = (.8, .86, .97, 1)
    vol.inputs["Density"].default_value = .02
    nt.links.new(vol.outputs["Volume"], out.inputs["Volume"])
    box("Mist", (1600, 1200, 4.2), (0, -602, 1.5), m, bevel=0)
    scn.eevee.volumetric_end = 1300


def ghost_mat(name, alpha, fade=(6, 13)):
    """Pale blue emissive, see-through, with wavy horizontal bands = shimmer.
    fade=(z0, z1): world heights over which it fades in from the mist (None = no fade)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out, mix = nt.nodes.new("ShaderNodeOutputMaterial"), nt.nodes.new("ShaderNodeMixShader")
    tr, em = nt.nodes.new("ShaderNodeBsdfTransparent"), nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (.72, .86, 1, 1)
    em.inputs["Strength"].default_value = 1.3
    geo, wave, ramp = nt.nodes.new("ShaderNodeNewGeometry"), nt.nodes.new("ShaderNodeTexWave"), nt.nodes.new("ShaderNodeValToRGB")
    wave.wave_type, wave.bands_direction = "BANDS", "Z"
    wave.inputs["Scale"].default_value = .6
    wave.inputs["Distortion"].default_value = 8
    e = ramp.color_ramp.elements
    e[0].color, e[1].color = (alpha * .35,) * 3 + (1,), (alpha,) * 3 + (1,)
    nt.links.new(geo.outputs["Position"], wave.inputs["Vector"])
    nt.links.new(wave.outputs["Fac"], ramp.inputs["Fac"])
    # second, finer distorted band layer = heat-haze refraction look
    wave2 = nt.nodes.new("ShaderNodeTexWave")
    wave2.bands_direction = "Z"
    wave2.inputs["Scale"].default_value, wave2.inputs["Distortion"].default_value = 2.2, 15
    nt.links.new(geo.outputs["Position"], wave2.inputs["Vector"])
    haze = nt.nodes.new("ShaderNodeMapRange")
    haze.inputs["To Min"].default_value = .55
    nt.links.new(wave2.outputs["Fac"], haze.inputs["Value"])
    a = nt.nodes.new("ShaderNodeMath")
    a.operation = "MULTIPLY"
    nt.links.new(ramp.outputs["Color"], a.inputs[0])
    nt.links.new(haze.outputs["Result"], a.inputs[1])
    if fade:
        sep, fz, b = nt.nodes.new("ShaderNodeSeparateXYZ"), nt.nodes.new("ShaderNodeMapRange"), nt.nodes.new("ShaderNodeMath")
        nt.links.new(geo.outputs["Position"], sep.inputs[0])
        nt.links.new(sep.outputs["Z"], fz.inputs["Value"])
        fz.inputs["From Min"].default_value, fz.inputs["From Max"].default_value = fade
        fz.inputs["To Min"].default_value = .08
        b.operation = "MULTIPLY"
        nt.links.new(a.outputs[0], b.inputs[0])
        nt.links.new(fz.outputs["Result"], b.inputs[1])
        a = b
        tint = nt.nodes.new("ShaderNodeMix")  # cyan near the sea, lavender higher up
        tint.data_type = "RGBA"
        tint.inputs[6].default_value, tint.inputs[7].default_value = (.62, .86, 1, 1), (.86, .84, 1, 1)
        nt.links.new(fz.outputs["Result"], tint.inputs["Factor"])
        nt.links.new(tint.outputs[2], em.inputs["Color"])
    nt.links.new(a.outputs[0], mix.inputs["Fac"])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    return m


def ghostify(o, gm):
    for s in o.material_slots:
        s.link, s.material = "OBJECT", gm
    o.visible_shadow = False


def mirage():
    """Copy of the town floating over the horizon (+ faint upside-down copy below), facing us."""
    bpy.context.view_layer.update()
    skip = ("Sea", "Land", "Street", "Hill", "Mist", "Foam", "Snow")
    src = [o for o in scn.objects if o.type == "MESH" and not o.name.startswith(skip)]
    roots = {}
    # upright stretched town, faint inverted copy below, and a squashed inverted band on top (Fata Morgana)
    for nm, alpha, k, z in (("MirageUp", .6, 1.7, 6), ("MirageDown", .2, -.45, 6), ("MirageTop", .25, -.5, 6 + 1.7 * 15.5)):
        r = bpy.data.objects.new(nm, None)
        scn.collection.objects.link(r)
        r.location, r.rotation_euler.z, r.scale = (0, -200, z), R(180), (1, 1, k)
        gm = ghost_mat(nm + "_mat", alpha, (6, 13) if nm == "MirageUp" else None)
        for o in src:
            c = o.copy()
            scn.collection.objects.link(c)
            c.parent, c.matrix_parent_inverse = r, Matrix()
            c.matrix_basis = o.matrix_world.copy()
            ghostify(c, gm)
        roots[nm] = r
    return roots


def mirage_pt(local):
    """Town coordinates -> where they appear in the upright mirage."""
    bpy.context.view_layer.update()
    return tuple(bpy.data.objects["MirageUp"].matrix_world @ Vector(local))


# ---------------- shot helpers ----------------
def stash(arm):
    arm.location, arm.rotation_euler.z = (0, 0, -100), 0


def put(arm, x, y, rz=0, z=0.0):
    arm.location, arm.rotation_euler.z = (x, y, z + arm.get("z0", 0)), R(rz)


def rest(arm):
    pose(arm, {b.name: (0, 0, 0) for b in arm.pose.bones})
    if arm.get("sit"):
        pose(arm, cast2.SIT)
    face(arm, "neutral")


WALK_A = {"HipL": (-25, 0, 0), "HipR": (20, 0, 0), "KneeR": (25, 0, 0), "ShoulderL": (20, 0, 0),
          "ShoulderR": (-20, 0, 0), "Neck": (30, 0, 0), "Torso": (6, 0, 0)}
WALK_B = {"HipR": (-25, 0, 0), "HipL": (20, 0, 0), "KneeL": (25, 0, 0), "ShoulderR": (20, 0, 0),
          "ShoulderL": (-20, 0, 0), "Neck": (30, 0, 0), "Torso": (6, 0, 0)}


def hide_cut_boats(cam):
    """Boats only partly in frame get moved away for this shot. Returns them for restoring."""
    bpy.context.view_layer.update()
    moved = []
    for e in [o for o in scn.objects if o.name.startswith("Boat") and o.type == "EMPTY"]:
        pts = [world_to_camera_view(scn, cam, c.matrix_world @ Vector(v)) for c in e.children for v in c.bound_box]
        inside = [0 <= p.x <= 1 and 0 <= p.y <= 1 and p.z > 0 for p in pts]
        if any(inside) and not all(inside):
            moved.append((e, e.location.z))
            e.location.z -= 100
    return moved


def preview_settings():
    if PREVIEW:
        import look
        look.finish(scn)
        scn.eevee.taa_render_samples, scn.render.resolution_percentage = 16, 50


def shot(tag, cam_loc, target, lens, dof=None):
    only = os.environ.get("SHOTS")  # e.g. SHOTS=b03_s5,b02_s4 re-renders just those
    if ANIM and os.environ.get("FORCE") != "1" and os.path.exists(os.path.join(OUT, tag + ".mp4")):
        print(f"SKIP {tag} (already rendered)")
        return
    if only and tag not in only.split(","):
        return
    cam = camera(cam_loc, target, lens)
    cam.data.dof.use_dof = bool(dof)
    if dof:
        cam.data.dof.focus_distance, cam.data.dof.aperture_fstop = dof
    moved = hide_cut_boats(cam)
    if ANIM:
        clip(tag, cam, target)
    else:
        preview_settings()
        render(os.path.join(OUT, tag + ".png"))
    if moved:
        print(f"  {tag}: hid {len(moved)} boat(s) cut by the frame edge")
    for e, z in moved:
        e.location.z = z


# ---------------- animation (ANIM=1) ----------------
FRAMES = 48
FX = {}  # tag -> function adding the shot's own keyframes
HEAVY = {"b02_s2": 128, "b01_s4": 64, "b01_s5": 64, "b02_s4": 64, "b14_s1": 64, "b20_s3": 64}


def walk(arm, dx, dy, phase=0):
    """Walk cycle (step every 12 frames) while sliding the character by (dx, dy)."""
    arm.keyframe_insert("location", frame=1)
    arm.location.x += dx
    arm.location.y += dy
    arm.keyframe_insert("location", frame=FRAMES)
    for i, f in enumerate(range(1, FRAMES + 1, 12)):
        pose(arm, WALK_A if (i + phase) % 2 == 0 else WALK_B, frame=f)


def slide(names, dx, f0, f1):
    for n in names:
        o = bpy.data.objects[n]
        o.keyframe_insert("location", frame=f0)
        o.location.x += dx
        o.keyframe_insert("location", frame=f1)


FX["b01_s2"] = lambda: (pose(T, {"Neck": (-8, 0, 0)}, frame=1), pose(T, {"Neck": (-8, 0, 10)}, frame=FRAMES))
FX["b01_s3"] = lambda: (face(T, "neutral", frame=1), face(T, "neutral", frame=14), face(T, "surprised", frame=16))
FX["b02_s3"] = lambda: (pose(T, {"ShoulderR": (0, 0, 0), "ElbowR": (0, 0, 0), "Neck": (0, 0, 0)}, frame=1),
                        pose(T, {"ShoulderR": (0, 0, 0), "ElbowR": (0, 0, 0), "Neck": (0, 0, 0)}, frame=10),
                        pose(T, {"ShoulderR": (-20, 0, 110), "ElbowR": (0, 0, 45), "Neck": (-5, 0, 0)}, frame=40))
FX["b02_s4"] = lambda: [pose(ghost, {"ShoulderL": (0, 0, -140), "ElbowL": (0, 0, -30 if i % 2 == 0 else -60)}, frame=f)
                        for i, f in enumerate(range(1, FRAMES + 1, 12))]
FX["b02_s5"] = lambda: (face(T, "neutral", frame=1), face(T, "neutral", frame=8), face(T, "scared", frame=10))
FX["b03_s2"] = lambda: slide(("CurtainL", "CurtainHand", "CurtainCuff", "CurtainSleeve"), .12, 1, 40)
FX["b03_s3"] = lambda: (walk(F1, 1.6, 0), walk(F2, 1.6, 0, phase=1))
FX["b03_s4"] = lambda: (walk(F1, 0, -1.6), walk(F2, 0, -1.6, phase=1))
FX["b03_s5"] = lambda: [pose(F1, {"Neck": (30 + (4 if i % 2 else 0), 0, 0)}, frame=f) for i, f in enumerate(range(1, FRAMES + 1, 16))]


def life(cam):
    """Shared ambient motion: breathing, blinks, handheld camera, drifting sea, breathing mirage."""
    for i, a in enumerate(o for o in scn.objects if o.type == "ARMATURE" and o.location.z > -50):
        tb = a.pose.bones.get("Torso")
        if tb:
            tb.rotation_mode = "XYZ"
            base = tb.rotation_euler.x
            for f, d in ((1, 0), (24, 1.5), (FRAMES, 0)):  # one slow breath per clip
                tb.rotation_euler.x = base + R(d)
                tb.keyframe_insert("rotation_euler", index=0, frame=f)
            tb.rotation_euler.x = base
        fb = 18 + (i * 11) % 20  # blink, staggered per character
        for o in a.children_recursive:
            if "_eye" in o.name or "_pupil" in o.name or "_shine" in o.name:
                for f, k in ((fb - 1, 1), (fb + 1, .08), (fb + 3, 1)):
                    o.scale.y = k
                    o.keyframe_insert("scale", index=1, frame=f)
                o.scale.y = 1
    cam.keyframe_insert("location", frame=1)  # make sure fcurves exist for the shake
    for fc in cam.animation_data.action.fcurves if hasattr(cam.animation_data.action, "fcurves") else []:
        n = fc.modifiers.new("NOISE")
        n.scale, n.strength = 30, .015
    sea = bpy.data.objects.get("Sea")
    if sea:
        x0 = sea.location.x
        sea.keyframe_insert("location", index=0, frame=1)
        sea.location.x = x0 + .6
        sea.keyframe_insert("location", index=0, frame=FRAMES)
        sea.location.x = x0
    up = bpy.data.objects.get("MirageUp")
    if up and up.location.z > -500:
        k = up.scale.z
        for f, s in ((1, k), (24, k * 1.06), (FRAMES, k)):
            up.scale.z = s
            up.keyframe_insert("scale", index=2, frame=f)
        up.scale.z = k


def clip(tag, cam, target):
    global FRAMES
    from guiones import shot_frames
    blk, s = int(tag[1:3]), int(tag.split("_s")[1])
    FRAMES = shot_frames("ep1", blk, {14: 3, 20: 3, 21: 2}.get(blk, 5))[s - 1]  # block lasts its voice-over
    """Render one shot as a 2 s mp4: slow push-in, mirage shimmer, bobbing boats + the shot's FX."""
    import look
    look.finish(scn)
    scn.eevee.taa_render_samples = int(os.environ.get("ANIM_SAMPLES", "8" if PREVIEW else "32"))
    if not PREVIEW and tag in HEAVY:  # stacked see-through mirage layers need more samples to stay clean
        scn.eevee.taa_render_samples = min(HEAVY[tag], int(os.environ.get("HEAVY_CAP", "999")))  # cap on slow PCs
    scn.render.resolution_percentage = 50 if PREVIEW else int(os.environ.get("RES_PCT", "100"))  # 67 = 720x1280
    scn.frame_start, scn.frame_end, scn.render.fps = 1, FRAMES, 24
    if os.environ.get("TEST_FRAMES"):  # timing test: render only the first N frames
        scn.frame_end = min(FRAMES, int(os.environ["TEST_FRAMES"]))
    bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"
    loc0 = cam.location.copy()
    cam.keyframe_insert("location", frame=1)
    cam.location = loc0 + (Vector(target) - loc0) * min(.04, 1.5 / max((Vector(target) - loc0).length, .1))
    cam.keyframe_insert("location", frame=FRAMES)
    waves = [n for m in bpy.data.materials if m.name.startswith(("Mirage", "Gemelo")) and m.node_tree
             for n in m.node_tree.nodes if n.type == "TEX_WAVE"]
    for n in waves:
        n.inputs["Phase Offset"].default_value = 0
        n.inputs["Phase Offset"].keyframe_insert("default_value", frame=1)
        n.inputs["Phase Offset"].default_value = 6.28
        n.inputs["Phase Offset"].keyframe_insert("default_value", frame=FRAMES)
    boats = [o for o in scn.objects if o.name.startswith("Boat") and o.type == "EMPTY"]
    for i, b in enumerate(boats):
        z0 = b.location.z
        for f, dz in ((1, 0), (24, .06 if i % 2 else -.06), (FRAMES, 0)):
            b.location.z = z0 + dz
            b.keyframe_insert("location", index=2, frame=f)
        b.location.z = z0
    life(cam)
    expo = scn.view_settings.exposure
    FX.get(tag, lambda: None)()
    r = scn.render
    if hasattr(r.image_settings, "media_type"):
        r.image_settings.media_type = "VIDEO"
    r.image_settings.file_format = "FFMPEG"
    r.ffmpeg.format, r.ffmpeg.codec, r.ffmpeg.constant_rate_factor = "MPEG4", "H264", "HIGH"
    r.filepath = os.path.join(OUT, tag + "_")
    t = time.time()
    bpy.ops.render.render(animation=True)
    made = sorted((f for f in os.listdir(OUT) if f.startswith(tag + "_") and f.endswith(".mp4")),
                  key=lambda f: os.path.getmtime(os.path.join(OUT, f)))
    assert made, "clip not written: " + tag
    final = os.path.join(OUT, tag + ".mp4")
    if os.path.exists(final):
        os.remove(final)
    os.rename(os.path.join(OUT, made[-1]), final)
    print(f"CLIP {tag}.mp4 in {time.time() - t:.1f}s")
    for o in scn.objects:  # back to a static scene for the next shot
        o.animation_data_clear()
    scn.animation_data_clear()
    scn.view_settings.exposure = expo
    for m in bpy.data.materials:
        if m.node_tree:
            m.node_tree.animation_data_clear()
    for n in waves:
        n.inputs["Phase Offset"].default_value = 0
    cam.location = loc0


# ---------------- build ----------------
t0 = time.time()
common.reset()
scn = bpy.context.scene
town.build()
town.lighting("dawn")
mist()
mirage()
gm_up = bpy.data.materials["MirageUp_mat"]

ghost = teo.build(name="Gemelo")  # the someone who waves back from the mirage
gm_twin = ghost_mat("Gemelo_mat", 1.0, None)  # brighter than the town so the figure reads
gm_twin.node_tree.nodes["Emission"].inputs["Strength"].default_value = 2.2
for c in ghost.children:
    ghostify(c, gm_twin)
ghost.parent, ghost.matrix_parent_inverse = bpy.data.objects["MirageUp"], Matrix()
ghost.location = (-8, -19, 0)  # same spot as Teo, in town coordinates
pose(ghost, {"ShoulderL": (0, 0, -140), "ElbowL": (0, 0, -30)})

T = teo.build()
F1 = fisherman.build(name="Pescador1", variant=0)
F2 = fisherman.build(name="Pescador2", variant=1)
PIER_END = (-8, -19)

# rest of the cast (blocks 4-13)
B = cast2.BUILDS
LO, AB, AL = lola.build(name="Lola"), abuela.build(name="Abuela"), alcalde.build(name="Alcalde")
ER, MA, PU = B["don_ernesto"][0](), B["mariela"][0](), B["dona_pura"][0]()
FE, AN, NI = B["fermin"][0](), B["anselmo"][0](), B["nico"][0]()
TW, OL, PO = B["gemelos_ruiz"][0](), B["hermanas_olmedo"][0](), B["polvora"][0]()
SB, IN, KO = B["sargento_bermudez"][0](), B["maestra_ines"][0](), B["doctora_kowalski"][0]()
VA, BO = B["vale"][0](), B["bombilla"][0]()
CHARS = [T, F1, F2, LO, AB, AL, ER, MA, PU, FE, AN, NI, TW, OL, PO, SB, IN, KO, VA, BO]
for c in ghost.children_recursive:  # ghost faces keep their real eyes/mouths so the faces read
    if "expr" in c:
        for s in c.material_slots:
            s.link = "DATA"


def begin():
    for a in CHARS:
        rest(a)
        stash(a)


# ---- Block 1: "En este pueblo estÃ¡ prohibido saludar al pueblo del horizonte..."
begin(); put(T, *PIER_END)
shot("b01_s1", (-2, 45, 30), (-1.5, -55, 3.2), 28)                      # wide harbour + mirage
begin(); put(T, *PIER_END); pose(T, {"Neck": (-8, 0, 0)})
shot("b01_s2", (-8, -13.5, 2.6), (-6.5, -100, -6), 35)                  # Teo from behind
begin(); put(T, *PIER_END); face(T, "surprised")
shot("b01_s3", (-8.6, -21.1, 2.0), (-8, -19, 1.95), 50, dof=(1.85, 2.8))                 # close-up surprised
begin()
shot("b01_s4", (-2, -24, -.25), (0, -200, 13), 70)                      # low angle mirage over sea
top = bpy.data.objects["MirageTop"]
top.location.z = -1000  # keep the lighthouse detail readable
shot("b01_s5", (-8, -20, 3), mirage_pt((10, -28, 6.5)), 200)            # mirage lighthouse
top.location.z = 6 + 1.7 * 15.5

# ---- Block 2: "Es igual que el nuestro... alguien de allÃ­ te devuelve el saludo."
begin()
shot("b02_s1", (0, 12.5, 3.2), (0, 22, 2), 24)                          # our plaza
down = bpy.data.objects["MirageDown"]
top = bpy.data.objects["MirageTop"]
down.location.z = top.location.z = -1000  # the extra copies would stack more white layers here
shot("b02_s2", mirage_pt((0, 9, 7.5)), mirage_pt((0, 26, 3.5)), 28)     # mirage plaza
down.location.z, top.location.z = 6, 6 + 1.7 * 15.5
begin(); put(T, *PIER_END); face(T, "scared")
pose(T, {"ShoulderR": (-20, 0, 110), "ElbowR": (0, 0, 45), "Neck": (-5, 0, 0)})
shot("b02_s3", (-6.2, -22.6, 2.0), (-8, -19, 1.5), 35)                  # Teo raises hand
shot("b02_s4", (-7.2, -19.5, 2.3), mirage_pt((-8, -19, 1.3)), 300)      # tiny figure waves back
face(T, "scared")
shot("b02_s5", (-8, -20.4, 2.0), (-8, -19, 2.0), 35, dof=(1.02, 4))                    # ECU scared eyes

# ---- Block 3: "Por eso, en invierno, las ventanas que dan al mar se tapan con cortinas..."
window = bpy.data.materials["window"]
curtain = mat("curtain", (.62, .22, .25), .9)
real_windows = [o for o in scn.objects if o.type == "MESH" and o.material_slots
                and o.material_slots[0].link == "DATA" and o.material_slots[0].material == window]
for o in real_windows:
    o.material_slots[0].material = curtain
begin()
shot("b03_s1", (-18, 1.2, 1.9), (-5, 4.5, 2.4), 28)                     # every window curtained

w = next(o for o in real_windows if o.name.startswith("House-1_") and "_win1" in o.name)
w.material_slots[0].material = window  # this one still shows light through the gap
bpy.context.view_layer.update()
p = w.matrix_world.translation.copy()
box("CurtainL", (.475, .03, .9), (p.x - .137, p.y - .1, p.z), curtain, bevel=.01)
box("CurtainR", (.125, .03, .9), (p.x + .31, p.y - .1, p.z), curtain, bevel=.01)
box("CurtainHand", (.13, .09, .15), (p.x + .12, p.y - .14, p.z - .02), "skin", bevel=.03)
# sleeve reaching out from the lit gap so the hand reads as someone inside pulling the curtain
sleeve = mat("sleeve_wool", (.25, .45, .35), .9)
box("CurtainCuff", (.16, .1, .17), (p.x + .15, p.y - .07, p.z - .04), sleeve, bevel=.03)
box("CurtainSleeve", (.15, .4, .16), (p.x + .19, p.y + .12, p.z - .07), sleeve, bevel=.03, rot=(8, 0, -12))
shot("b03_s2", (p.x + .9, p.y - 2.6, p.z - .4), tuple(p), 50, dof=(2.75, 2.8))            # curtain pulled shut

begin(); put(F1, -12, 2.3, 90); pose(F1, WALK_A); put(F2, -10.6, 3.3, 90); pose(F2, WALK_B)
shot("b03_s3", (-6, -1.5, 1.9), (-11, 2.8, 1.3), 40)                    # fishermen looking down
begin(); put(F1, -8.6, -9.5); pose(F1, WALK_A); put(F2, -7.5, -8.3); pose(F2, WALK_B)
shot("b03_s4", (-8, -14, .3), (-8, -9, .7), 40)                         # low angle feet on pier
begin(); put(F1, -8.4, -17); pose(F1, {"Neck": (30, 0, 0)})
shot("b03_s5", (-7.9, -15.0, 2.9), (-3, -100, -16), 28, dof=(2.1, 1.8))  # OTS, mirage blurred

# ======================= Part 1, blocks 4-13 =======================
for o in real_windows:  # curtains open again after block 3
    o.material_slots[0].material = window
for n in ("CurtainL", "CurtainR", "CurtainHand", "CurtainCuff", "CurtainSleeve"):
    bpy.data.objects[n].location.z -= 100

TEMP = []  # per-shot props, removed by begin2()
WAVE_R = {"ShoulderR": (0, 0, 150), "ElbowR": (0, 0, 25)}
WAVE_L = {"ShoulderL": (0, 0, -150), "ElbowL": (0, 0, -25)}
CROSS = {"ShoulderL": (-55, 0, 25), "ElbowL": (-80, 0, 0), "ShoulderR": (-55, 0, -25), "ElbowR": (-80, 0, 0)}
SHRUG = {"ShoulderL": (0, 0, -35), "ElbowL": (-80, 0, 0), "ShoulderR": (0, 0, 35), "ElbowR": (-80, 0, 0)}
FINGER = {"ShoulderR": (-70, 0, 10), "ElbowR": (-80, 0, 0)}
CARRY = {"ShoulderL": (-60, 0, 0), "ElbowL": (-30, 0, 0), "ShoulderR": (-60, 0, 0), "ElbowR": (-30, 0, 0)}
UP = {"Neck": (-14, 0, 0)}
SNOW = [o for o in scn.objects if o.type == "MESH" and o.material_slots and o.material_slots[0].material
        and o.material_slots[0].material.name == "snow"]


def begin2():
    begin()
    for o in TEMP:
        bpy.data.objects.remove(o, do_unlink=True)
    TEMP.clear()


def face_to(arm, x, y):
    """Turn a placed character to look at (x, y)."""
    arm.rotation_euler.z = math.atan2(x - arm.location.x, -(y - arm.location.y))


def P_(arm, x, y, rz=0, expr="neutral", rots=None, z=0.0, at=None):
    put(arm, x, y, rz, z)
    if at:
        face_to(arm, *at)
    face(arm, expr)
    if rots:
        pose(arm, rots)
    return arm


def txt(body, loc, size, m="black", rz=0, extrude=.02):
    cu = bpy.data.curves.new("txt", "FONT")
    cu.body, cu.size, cu.align_x, cu.align_y, cu.extrude = body, size, "CENTER", "CENTER", extrude
    o = bpy.data.objects.new("Txt_" + body[:10], cu)
    scn.collection.objects.link(o)
    o.location, o.rotation_euler = loc, (R(90), 0, R(rz))
    o.data.materials.append(m if isinstance(m, bpy.types.Material) else mat(m))
    return o


def tmp(o):
    TEMP.append(o)
    return o


def carry(arm):
    """A fish crate held in front of the chest (temporary prop for this shot)."""
    bpy.context.view_layer.update()
    h = arm["height"]
    p = arm.matrix_world @ Vector((0, -.55, h * .45))
    return tmp(box(f"carry_{arm.name}", (.6, .45, .35), p, "crate_wood", bevel=.03, rot=(0, 0, math.degrees(arm.rotation_euler.z))))


def ghost_of(src, name, local, rz=0, rots=None, expr="happy"):
    """Ghostly copy of a character standing in the mirage town at `local` (town coordinates)."""
    g = dup_char(src, name)
    for c in g.children_recursive:
        if c.type == "MESH" and "expr" not in c:
            ghostify(c, gm_twin)
    g.parent, g.matrix_parent_inverse = bpy.data.objects["MirageUp"], Matrix()
    g.location, g.rotation_euler.z = (local[0], local[1], g.get("z0", 0)), R(rz)
    pose(g, {b.name: (0, 0, 0) for b in g.pose.bones})
    if rots:
        pose(g, rots)
    face(g, expr)
    return tmp(g)


def hide_snow(on):
    for o in SNOW:
        o.hide_render = on


# ---- crate tower behind the lighthouse (112 crates) + ticket booth
random.seed(5)
TOWER = (12.5, -31.5)
box("TowerRock", (5.5, 5.5, 1.6), (TOWER[0], TOWER[1], -.8), "stone", bevel=.1)
crates, n, z = [], 0, 0
for k, reps in ((4, 5), (3, 2), (2, 3)):
    for _ in range(reps):
        for i in range(k):
            for j in range(k):
                crates.append(box(f"TowerCrate{n}", (.58, .58, .58),
                                  (TOWER[0] + (i - (k - 1) / 2) * .6, TOWER[1] + (j - (k - 1) / 2) * .6, z + .3),
                                  "crate_wood", bevel=.03, rot=(0, 0, random.uniform(-6, 6))))
                n += 1
        z += .6
for i in range(2):  # 110 + 2 = 112
    crates.append(box(f"TowerCrate{n}", (.58, .58, .58), (TOWER[0] - 1.5 + i * .6, TOWER[1] + 1.5, 3.3), "crate_wood", bevel=.03))
    n += 1
TOWER_TOP = z
assert n == 112, n


def tower(height):
    """Show only the crates below `height` (the tower being built)."""
    for c in crates:
        c.hide_render = c.location.z > height


tower(-1)  # not built yet before block 10
booth = []
BOOTH = (10.4, -20.5)
wood = mat("booth_wood", (.75, .2, .15), .6)
booth += [box("BoothBack", (2.2, .15, 2.6), (BOOTH[0], BOOTH[1] - .7, 1.3), wood),
          box("BoothCounter", (2.2, .7, 1.1), (BOOTH[0], BOOTH[1], .55), wood),
          box("BoothRoof", (2.6, 1.6, .15), (BOOTH[0], BOOTH[1] - .2, 2.7), mat("booth_roof", (.95, .9, .8), .6)),
          box("BoothSignBoard", (2.4, .08, .7), (BOOTH[0], BOOTH[1] + .45, 3.15), mat("sign_cream", (.98, .93, .75), .6))]
booth += [txt("MIRADOR DEL DOBLE", (BOOTH[0], BOOTH[1] + .5, 3.3), .26, "black", rz=180),
          txt("2 €", (BOOTH[0], BOOTH[1] + .5, 3.0), .3, mat("sign_red", (.8, .05, .05), .5), rz=180)]
for o in booth:
    o.location.z -= 100  # appears from block 11
SHOP_SIGN = txt("CARNICERÍA", (-9.3, 4.93, 3.25), .42, mat("sign_red", (.8, .05, .05), .5))


def show_booth():
    for o in booth:
        if o.location.z < -50:
            o.location.z += 100


# ---- block 7 diagram set, high above the sea at (300, 0, 200)
D0 = Vector((300, 0, 200))
emit = lambda nm, c, s=.6: mat(nm, c, .7, emit=s)
box("DiagWater", (14, 1, 12), D0 + Vector((0, 0, -4)), emit("diag_water", (.1, .35, .65)), bevel=0)
box("DiagCold", (14, 1, 3.5), D0 + Vector((0, 0, 3.75)), emit("diag_cold", (.65, .85, 1)), bevel=0)
box("DiagWarm", (14, 1, 10.5), D0 + Vector((0, 0, 10.75)), emit("diag_warm", (1, .65, .38)), bevel=0)
txt("AIRE CALIENTE", D0 + Vector((0, -.6, 10)), .8, "black")
txt("aire frío", D0 + Vector((-3.8, -.6, 2.3)), .45, "black")
txt("AGUA HELADA", D0 + Vector((0, -.6, -1.5)), .8, "white")
txt("FATA MORGANA", D0 + Vector((0, -.6, 13.5)), 1.1, "white")
ray = emit("diag_ray", (1, .9, .1), 3)
a, b = Vector((-5, -.6, 2.9)), Vector((5.3, -.6, 3.0))
for dz in (-.25, 0, .25):
    ctrl = Vector((0, -.6, 7.85 + dz * 2))
    pts = [D0 + a * (1 - t) ** 2 + ctrl * 2 * (1 - t) * t + b * t * t + Vector((0, 0, dz)) for t in [i / 24 for i in range(25)]]
    cu = bpy.data.curves.new("ray", "CURVE")
    cu.dimensions, cu.bevel_depth = "3D", .06
    sp = cu.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for p_, v in zip(sp.points, pts):
        p_.co = (*v, 1)
    o = bpy.data.objects.new("DiagRay", cu)
    scn.collection.objects.link(o)
    o.data.materials.append(ray)
end_dir = (b - Vector((0, -.6, 7.85))).normalized()  # arriving direction at the eye
for i in range(1, 14):  # dashed "where the eye thinks it comes from"
    p_ = D0 + b - end_dir * i * .8
    box(f"DiagDash{i}", (.35, .05, .08), p_, emit("diag_dash", (1, 1, 1), 2), bevel=0,
        rot=(0, -math.degrees(math.atan2(end_dir.z, end_dir.x)), 0))
boat0 = bpy.data.objects["Boat0"]
for nm, loc, gm in (("DiagBoat", D0 + Vector((-5.6, -.1, 2.25)), None),
                    ("DiagBoatGhost", D0 + b - end_dir * 12.5 + Vector((0, .5, -.3)), gm_up)):
    e = bpy.data.objects.new(nm, None)
    scn.collection.objects.link(e)
    e.location, e.scale = loc, (.35, .35, .35)
    for c in boat0.children:
        cc = c.copy()
        scn.collection.objects.link(cc)
        cc.parent, cc.matrix_parent_inverse = e, Matrix()
        cc.matrix_basis = boat0.matrix_world.inverted() @ c.matrix_world
        if gm:
            ghostify(cc, gm)
ball("DiagEye", .45, D0 + b + Vector((.5, 0, 0)), "white")
ball("DiagPupil", .2, D0 + b + Vector((.15, -.32, 0)), "black")

# ---- ghost boat floating in the sky + far-away city (block 8)
SKYBOATS = []
for i, (x, y, zz, s) in enumerate(((-30, -160, 14, 2.2), (25, -175, 18, 2.6))):
    e = bpy.data.objects.new(f"SkyBoat{i}", None)
    scn.collection.objects.link(e)
    e.location, e.scale = (x, y, zz - 200), (s, s, s)
    for c in bpy.data.objects[f"Boat{i + 1}"].children:
        cc = c.copy()
        scn.collection.objects.link(cc)
        cc.parent, cc.matrix_parent_inverse = e, Matrix()
        cc.matrix_basis = bpy.data.objects[f"Boat{i + 1}"].matrix_world.inverted() @ c.matrix_world
        ghostify(cc, gm_up)
    SKYBOATS.append(e)
city = bpy.data.objects.new("FarCity", None)
scn.collection.objects.link(city)
city.location = (60, -260, -200)
for i in range(16):
    h = random.uniform(8, 30)
    o = box(f"FarTower{i}", (random.uniform(3, 6), 3, h), (i * 7 - 52, 0, h / 2), "white", bevel=0)
    o.parent = city
    ghostify(o, gm_up)


def sky_things(on):
    for e in SKYBOATS:
        e.location.z += 200 if on else -200
    city.location.z = 4 if on else -200


def flash(on):
    """Flashback look: warmer, softer image."""
    scn.view_settings.look = "AgX - Base Contrast" if on else "AgX - Punchy"
    scn.view_settings.exposure = 1.1 if on else .8


# ---------------- Block 4: Don Ernesto never greets anyone, not even in summer
ERN = (-9.3, 4.2)
begin2()
P_(ER, *ERN, expr="angry", rots=CROSS)
P_(MA, -6.2, 2.1, expr="happy", rots=WAVE_R, at=ERN)
P_(PU, -12.3, 2.0, expr="happy", rots=WAVE_L, at=ERN)
P_(PO, -11.0, 4.6, rz=-30)  # the cat, sitting by the shop door
shot("b04_s1", (-5.5, -6.5, 2.8), (-9.2, 3.5, 1.9), 30)                       # WS shop, neighbours wave
shot("b04_s2", (-8.7, 1.4, 2.5), (-9.3, 4.2, 2.15), 45, dof=(2.9, 2.8))       # MCU grumpy, arms crossed
put(PO, 0, 0, 0, -100)
shot("b04_s3", (-9.9, 5.6, 2.9), (-6.2, 2.1, 1.7), 40, dof=(4.2, 4))         # OTS from Ernesto: Mariela waves
shot("b04_s4", (-9.3, 2.75, 2.75), (-9.3, 4.2, 2.8), 45, dof=(1.45, 2.8))   # ECU bushy brows
town.lighting("day"); hide_snow(True)
begin2()
P_(ER, *ERN, expr="angry", rots=CROSS)
P_(TW, -6.5, 2.2, expr="happy", rots=WAVE_R, at=ERN)
shot("b04_s5", (-4.6, -1.8, .7), (-8.6, 3.8, 2.1), 26)                         # summer: still not greeting
town.lighting("dawn"); hide_snow(False)

# ---------------- Block 5: Teo sees more than the others
begin2()
P_(T, *PIER_END, expr="surprised", rots=UP)
P_(FE, -9.4, -17.6, expr="neutral", rots={"Neck": (-10, 0, 0)}, at=(-8, -200))
P_(AN, -6.7, -17.2, expr="neutral", rots={"Neck": (-10, 0, 0)}, at=(-8, -200))
P_(MA, -7.4, -16.3, expr="neutral", at=(-8, -200))
shot("b05_s1", (-11.5, -24, 1.6), (-8, -17.5, 1.8), 30)                         # three-quarter group gazing
shot("b05_s2", (-8, -19.6, 2.25), mirage_pt((0, 10, 4)), 85, dof=(1.0, 1.2))  # what they see: a blur
shot("b05_s3", (-8, -21.1, 2.05), (-8, -19, 2.0), 55, dof=(2.1, 2.8))         # Teo's eyes focus
shot("b05_s4", (-7.6, -19.8, 2.3), mirage_pt((-8, -19, 2.0)), 420)          # what Teo sees: the twin's face
pose(FE, SHRUG); pose(AN, SHRUG)
shot("b05_s5", (-8.1, -13.5, 2.2), (-8, -17.4, 2.0), 32)                       # neighbours shrug, Teo stares

# ---------------- Block 6: flashback, Teo aged seven
flash(True)
begin2()
kid = tmp(dup_char(T, "TeoNino", (-8, -19.3, 0)))
kid.scale = (.75, .75, .75)
face(kid, "surprised"); pose(kid, UP)
P_(AB, -9.1, -18.4, expr="happy", at=(-8, -200))
ghost.location.z = -100
gkid = ghost_of(T, "GemeloNino", (-8, -19.3), 0, UP, "neutral")
gkid.scale = (.75, .75, .75)
P_(PO, -6.8, -16, rz=150)
shot("b06_s1", (-4.5, -10, 4.5), (-8, -22, 1), 28)                             # high wide: grandma + little Teo
put(PO, 0, 0, 0, -100)
shot("b06_s2", (-7.6, -21.4, .5), (-8, -19.3, 1.6), 24)                        # low angle, small boy looks up
shot("b06_s3", (-7.6, -19.8, 1.8), mirage_pt((-8, -19.3, 1.5)), 420)         # the twin boy stares back
shot("b06_s4", (-8, -20.75, 1.6), (-8, -19.3, 1.6), 50, dof=(1.4, 2.8))       # ECU little Teo
shot("b06_s5", (-8.6, -14.5, 1.5), (-8.3, -40, 2), 35)                          # backs: the hand of grandma
ghost.location.z = 0
flash(False)

# ---------------- Block 7: Fata Morgana explained
begin2()
P_(AB, -8.8, -18.2, expr="neutral", rots=FINGER, at=(-7.6, -19.6))
P_(T, -7.6, -19.6, expr="neutral", at=(-8.8, -18.2))
P_(LO, -7.0, -18.8, expr="surprised", at=(-8.8, -18.2))
shot("b07_s1", (-5.2, -22.5, 1.8), (-8.2, -18.6, 1.6), 30)                       # grandma explains
shot("b07_s2", tuple(D0 + Vector((0, -22, 3.6))), tuple(D0 + Vector((0, 0, 4.2))), 30)  # diagram wide
shot("b07_s3", tuple(D0 + Vector((2.5, -8, 4))), tuple(D0 + Vector((2.5, 0, 4.4))), 35)  # rays bending
shot("b07_s4", (-8.0, -20.1, 2.3), (-8.8, -18.2, 2.1), 50, dof=(2.06, 2.8))    # CU grandma, finger up
shot("b07_s5", (-9.6, -20.6, 1.6), (-7.3, -19.2, 1.4), 40, dof=(2.6, 3.5))    # Teo + Lola listen

# ---------------- Block 8: boats in the sky, faraway cities
sky_things(True)
begin2()
shot("b08_s1", (-6, -22, 1.4), (-10, -160, 12), 35)                             # ghost boat floating in the sky
shot("b08_s2", (-6, -22, 1.4), (-30, -160, 14), 160)                            # tele on the floating boat
shot("b08_s3", (-6, -22, 1.6), (60, -260, 10), 110)                             # a city hundreds of km away
P_(AB, -8.8, -18.2, expr="neutral", rots=SHRUG, at=(-7.6, -21))
P_(PO, -10.4, -17.2, rz=60)
shot("b08_s4", (-7.9, -20.6, 2.1), (-8.8, -18.2, 1.9), 45, dof=(2.6, 2.8))     # "it's only a reflection"
put(PO, 0, 0, 0, -100)
P_(T, *PIER_END, expr="neutral", at=(-8, -200))
pose(T, {"Neck": (0, 0, 12)})
shot("b08_s5", (-8.4, -20.3, 2.05), (-8, -19, 2.1), 40, dof=(1.3, 2))          # Teo doubts it
sky_things(False)

# ---------------- Block 9: Lola's question
begin2()
P_(LO, -8.5, -18.6, expr="surprised", rots=UP, at=(-8.5, -200))
P_(T, -7.4, -18.8, expr="neutral", at=(-8.5, -18.6))
shot("b09_s1", (-8.3, -21.4, 1.3), (-8.4, -18.6, 1.15), 35, dof=(2.8, 2.8))    # MS Lola asks
shot("b09_s2", (-10.5, -17.2, 1.2), (-7.8, -18.8, 1.4), 32)                      # two-shot, Lola looks up at Teo
gl = ghost_of(LO, "LolaGhost", (-8.5, -18.6), 0, None, "neutral")
shot("b09_s3", (-7.6, -19.8, 1.6), mirage_pt((-8.5, -18.6, 1.0)), 420)        # is there another Lola?
pose(LO, {"ShoulderR": (-10, 0, 70), "ElbowR": (0, 0, 40)}); face(LO, "happy")
shot("b09_s4", (-9.6, -21.2, .9), (-8.5, -18.6, 1.3), 30)                        # she wants to say hello
face(T, "scared")
shot("b09_s5", (-7.25, -19.9, 2.0), (-7.4, -18.8, 2.0), 45, dof=(1.1, 2.8))    # Teo worried

# ---------------- Block 10: the tower of 112 fish crates
begin2()
tower(1.3)
P_(T, TOWER[0] - 2.2, TOWER[1] + 1.6, at=TOWER, rots=CARRY, expr="happy"); carry(T)
P_(LO, TOWER[0] + 2, TOWER[1] + 2.2, at=TOWER, rots=CARRY, expr="happy"); carry(LO)
P_(NI, TOWER[0] - .4, TOWER[1] + 3.6, at=TOWER, expr="happy")
shot("b10_s1", (4.5, -18.5, 3.5), (12, -31, 1.2), 30)                              # WS: they start the tower
tower(4.0)
shot("b10_s2", (TOWER[0] - 1.6, TOWER[1] + 6.3, 1.3), (TOWER[0] - .4, TOWER[1] + 3.6, 1.0), 38)  # Nico + his gadgets
tower(99)
P_(T, TOWER[0] - .3, TOWER[1], z=TOWER_TOP, expr="happy", at=(0, -200))
P_(LO, TOWER[0] + .35, TOWER[1] + .2, z=TOWER_TOP, expr="happy", at=(0, -200), rots=WAVE_R)
P_(NI, TOWER[0] - 2, TOWER[1] + 3.8, at=TOWER, expr="surprised", rots=UP)
shot("b10_s3", (TOWER[0] + 3.5, TOWER[1] + 8, .4), (TOWER[0], TOWER[1], 5.2), 24)   # low angle: the finished tower
shot("b10_s4", (TOWER[0] - .5, TOWER[1] + 1.6, TOWER_TOP + 2.7), (0, -200, 6), 24)  # from the top you see everything
P_(PO, TOWER[0] + 1.25, TOWER[1] + 1.2, z=1.8, rz=200)
shot("b10_s5", (TOWER[0] + 2.6, TOWER[1] + 4.2, 2.3), (TOWER[0] + 1.2, TOWER[1] + 1.2, 2.0), 45, dof=(3.2, 2.8))  # the cat on the crates

# ---------------- Block 21 ("10b", end of Part 1): "Y desde allí arriba, por primera vez, vi algo que nadie más había visto."
P_(T, TOWER[0] - .3, TOWER[1], z=TOWER_TOP, expr="neutral", at=(TOWER[0] + 5, TOWER[1] + 6))
P_(LO, 0, 0, z=-100)
def turn_to_horizon():  # Teo turns slowly from the camera to the horizon
    T.keyframe_insert("rotation_euler", index=2, frame=1)
    T.rotation_euler.z = math.atan2(0 - T.location.x, -(-200 - T.location.y))
    T.keyframe_insert("rotation_euler", index=2, frame=FRAMES)


FX["b21_s1"] = turn_to_horizonshot("b21_s1", (TOWER[0] + 2.4, TOWER[1] + 2.6, TOWER_TOP + 2.2), (TOWER[0] - .3, TOWER[1], TOWER_TOP + 1.6), 35)
P_(T, TOWER[0] - .3, TOWER[1], z=TOWER_TOP, expr="surprised", at=(0, -200))


def fade_out():  # surprised face, push-in, then cut to black on the last beat
    v = scn.view_settings
    v.keyframe_insert("exposure", frame=FRAMES - 6)
    e0 = v.exposure
    v.exposure = -12
    v.keyframe_insert("exposure", frame=FRAMES)
    v.exposure = e0


FX["b21_s2"] = fade_out
fwd = Vector((0 - TOWER[0], -200 - TOWER[1], 0)).normalized()
HEAD = Vector((TOWER[0] - .3, TOWER[1], TOWER_TOP + 2.0))
shot("b21_s2", tuple(HEAD + fwd * 2.2 + Vector((0, 0, -.1))), tuple(HEAD), 50, dof=(2.2, 2.8))
# ---------------- Block 11: Mirador del Doble, 2 euros
begin2()
tower(99)
show_booth()
P_(FE, BOOTH[0], BOOTH[1] - .35, rz=180, expr="neutral")
P_(AL, BOOTH[0] - 1.6, BOOTH[1] + .4, expr="happy", at=(BOOTH[0] - 1.6, 0))
queue = [P_(SB, BOOTH[0] + .2, BOOTH[1] + 1.6, rz=180), P_(IN, BOOTH[0] - .2, BOOTH[1] + 2.8, rz=180),
         P_(KO, BOOTH[0] + .3, BOOTH[1] + 4.0, rz=180), P_(VA, BOOTH[0] - .1, BOOTH[1] + 5.2, rz=180)]
for i, src in enumerate((F1, F2, MA, PU, AN)):
    d = tmp(dup_char(src, f"Visitor{i}"))
    put(d, BOOTH[0] + random.uniform(-.3, .3), BOOTH[1] + 6.4 + i * 1.2, 180)
    face(d, "neutral")
shot("b11_s1", (6.2, -12, 3.2), (10.6, -22, 2.0), 28)                             # WS queue to the booth
shot("b11_s2", (BOOTH[0] + 1.2, BOOTH[1] + 2.8, 2.2), (BOOTH[0], BOOTH[1] - .35, 2.0), 45, dof=(3.1, 2.8))  # Fermín takes tickets
shot("b11_s3", (BOOTH[0] - .4, BOOTH[1] + 3.2, 3.1), (BOOTH[0], BOOTH[1] + .5, 3.15), 50)  # the sign
P_(AL, BOOTH[0] - 1.6, BOOTH[1] + .4, expr="happy", at=(BOOTH[0] + 2, BOOTH[1] + 3),
   rots={"ShoulderR": (-60, 0, -10), "ElbowR": (-60, 0, 0)})
shot("b11_s4", (BOOTH[0] + .6, BOOTH[1] + 2.4, 2.2), (BOOTH[0] - 1.6, BOOTH[1] + .4, 2.1), 40, dof=(2.9, 2.8))  # mayor delighted
for i, src in enumerate((F1, F2, MA, PU)):
    d = tmp(dup_char(src, f"TopVisitor{i}"))
    put(d, TOWER[0] - .3 + (i % 2) * .6, TOWER[1] - .3 + (i // 2) * .6, 0, TOWER_TOP)
    face(d, "neutral")
shot("b11_s5", (TOWER[0] + 2.5, TOWER[1] - 6, TOWER_TOP + 1.5), (TOWER[0], TOWER[1], TOWER_TOP + 1.2), 32)  # visitors stare, nobody waves

# ---------------- Block 12: the mayor announces the big greeting
begin2()
town.lighting("day")
P_(AL, 0, 29.6, expr="happy", rots=WAVE_R)
crowd_src = (F1, F2, MA, PU, AN, SB, IN, KO, VA, FE, ER)
for i in range(34):
    d = tmp(dup_char(crowd_src[i % len(crowd_src)], f"Crowd{i}"))
    put(d, -7 + (i % 9) * 1.7 + random.uniform(-.3, .3), 25.5 - (i // 9) * 1.7 + random.uniform(-.3, .3))
    face_to(d, 0, 30)
    face(d, random.choice(("surprised", "happy", "neutral")))
P_(OL, -9.5, 19.5, rz=-60, expr="surprised")
P_(T, .6, 19.0, at=(0, 30), expr="scared")
P_(LO, -.4, 19.2, at=(0, 30), expr="surprised")
P_(PO, 3.2, 27.4, rz=200)
shot("b12_s1", (0, 9.5, 7.5), (0, 27, 2), 24)                                       # WS plaza from above the crowd
put(PO, 0, 0, 0, -100)
shot("b12_s2", (1.2, 26.6, .7), (0, 29.6, 2.6), 28)                                # low angle: the mayor announces
shot("b12_s3", (-7.6, 17.0, 1.6), (-10, 19.6, 1.3), 40, dof=(3.4, 2.8))            # the Olmedo sisters gossip
shot("b12_s4", (.1, 16.3, 1.9), (.1, 19.1, 1.7), 40, dof=(2.75, 2.8))              # Teo + Lola worried
poster = tmp(box("Poster", (1.6, .03, 2.1), (-5.6, 4.96, 2.2), mat("poster", (.98, .95, .82), .7), bevel=0))
for i, (s, line) in enumerate(((.24, "¡SALUDO GENERAL!"), (.15, "EL DÍA MÁS FRÍO DEL AÑO"), (.15, "TODO EL PUEBLO"), (.2, "¡FOTO!"))):
    tmp(txt(line, (-5.6, 4.93, 2.9 - i * .42), s, "sign_red" if i in (0, 3) else "black"))
shot("b12_s5", (-5.6, 2.6, 2.2), (-5.6, 4.96, 2.2), 40)                            # insert: the poster
town.lighting("dawn")

# ---------------- Block 13: "who told you the reflection is them?"
begin2()
P_(T, *PIER_END, expr="neutral", at=(-8, -200))
P_(AB, -8.9, -18.4, expr="neutral", at=PIER_END, rots={"ShoulderL": (-55, 0, 20), "ElbowL": (-20, 0, 0)})
shot("b13_s1", (-5.6, -20.6, 1.9), (-8.4, -18.7, 1.6), 32)                        # grandma takes his arm
shot("b13_s2", (-8.0, -20.4, 1.3), (-8.4, -18.85, 1.35), 50, dof=(1.6, 2.8))       # CU the hand on the arm
shot("b13_s3", (-8.3, -20.2, 2.2), (-8.9, -18.4, 2.0), 50, dof=(1.9, 2.8))         # CU grandma: the question
face(T, "scared")
shot("b13_s4", (-8, -20.55, 2.05), (-8, -19, 2.05), 45, dof=(1.55, 2.8))            # CU Teo
for i, (src, loc) in enumerate(((AB, (-8.9, -18.4)), (LO, (-7.1, -18.6)), (MA, (-9.6, -17.2)), (FE, (-6.6, -17.4)))):
    ghost_of(src, f"GhostSmile{i}", loc, 0, None, "happy")
face(ghost, "happy")
shot("b13_s5", (-7.6, -19.8, 2.3), mirage_pt((-8.2, -18.2, 1.6)), 260)           # in the mirage, everyone smiles
face(ghost, "neutral")

# ======================= Part 2, blocks 14-20 =======================
def root(o):
    while o.parent:
        o = o.parent
    return o


SOLID_GROUND = ("Sea", "Mist", "Land", "Street", "Hill", "Plaza", "Txt", "Diag", "Far", "Poster")
TOWN_SRC = [o for o in scn.objects if o.type == "MESH" and root(o).type != "ARMATURE"
            and not root(o).name.startswith(("Mirage", "Diag", "SkyBoat", "FarCity"))
            and not o.name.startswith(SOLID_GROUND)]
gm_ours = ghost_mat("Ours_mat", .45, None)  # our town fading away (blocks 17-18)
gm_ours.node_tree.nodes["Emission"].inputs["Color"].default_value = (1, .9, .8, 1)

# the crate tower inside the mirage (built once Lola is up there)
mtower = []
for c in crates:
    cc = c.copy()
    scn.collection.objects.link(cc)
    cc.parent, cc.matrix_parent_inverse = bpy.data.objects["MirageUp"], Matrix()
    cc.matrix_basis = c.matrix_world.copy()
    cc.hide_render = True
    ghostify(cc, gm_up)
    mtower.append(cc)


def mirage_tower(on):
    for c in mtower:
        c.hide_render = not on


def ghost_town(on):
    """Our town turns see-through and wavy like a mirage."""
    for o in TOWN_SRC:
        for s in o.material_slots:
            if on:
                s.link, s.material = "OBJECT", gm_ours
            else:
                s.link = "DATA"


def solid_mirage(on):
    """The mirage stops being a reflection: real materials, sharp."""
    for o in [c for c in bpy.data.objects["MirageUp"].children_recursive if c.type == "MESH" and "expr" not in c]:
        for s in o.material_slots:
            s.link = "DATA" if on else "OBJECT"
            if not on:
                s.material = gm_up


def ghost_char(arm, on, parts=None):
    """Make a character (or only the meshes whose name contains one of `parts`) see-through."""
    for c in arm.children_recursive:
        if c.type == "MESH" and "expr" not in c and (parts is None or any(p in c.name for p in parts)):
            for s in c.material_slots:
                if on:
                    s.link, s.material = "OBJECT", gm_ours
                else:
                    s.link = "DATA"


def solid_person(src, name, local, rz=0, rots=None, expr="happy", z=0.0):
    """A real-looking person standing in the (stretched) mirage town; undoes the vertical stretch."""
    g = dup_char(src, name)
    up = bpy.data.objects["MirageUp"]
    g.parent, g.matrix_parent_inverse = up, Matrix()
    g.location, g.rotation_euler.z = (local[0], local[1], z + g.get("z0", 0)), R(rz)
    g.scale.z = 1 / up.scale.z
    pose(g, {b.name: (0, 0, 0) for b in g.pose.bones})
    if rots:
        pose(g, rots)
    face(g, expr)
    return tmp(g)


# ---- the 200 people on the quay and the pier (about 70 visible copies)
CROWD = []


def crowd(on, wave=False, expr=None, ghost=False):
    global CROWD
    if on and not CROWD:
        random.seed(8)
        spots = [(x + random.uniform(-.25, .25), y + random.uniform(-.25, .25))
                 for y in (.8, 2.2, 3.6) for x in [i * 1.45 - 20 for i in range(28)] if not -9.9 < x < -6.1]
        spots += [(x + random.uniform(-.15, .15), y) for y in [-5 - i * 1.25 for i in range(9)] for x in (-8.8, -7.2)]
        for i, (x, y) in enumerate(spots[:96]):
            d = dup_char(crowd_src[i % len(crowd_src)], f"Harbour{i}", (x, y, 0), random.uniform(-15, 15))
            d.scale = (1, 1, random.uniform(.92, 1.06))
            CROWD.append(d)
    for i, d in enumerate(CROWD):
        d.location.z = 0 if on else -100
        if on:
            pose(d, {b.name: (0, 0, 0) for b in d.pose.bones})
            if wave:
                pose(d, WAVE_R if i % 3 else WAVE_L)
            face(d, expr or ("neutral", "happy", "surprised")[i % 3])
            ghost_char(d, ghost)


def mirage_crowd(rots, expr="happy"):
    """Ghost copies of the crowd standing on the mirage quay, facing us."""
    random.seed(9)
    for i in range(40):
        x, y = random.uniform(-18, 18), random.uniform(.6, 4)
        if -9.9 < x < -6.1:
            continue
        ghost_of(crowd_src[i % len(crowd_src)], f"MirageCrowd{i}", (x, y), 0, rots, expr)


PODIUM = (-8, -3.2)
box("Podium", (1.1, 1.1, .7), (PODIUM[0], PODIUM[1], .35), "crate_wood", bevel=.04).location.z -= 100


def podium(on):
    bpy.data.objects["Podium"].location.z = .35 if on else -99.65


# ---------------- Block 14 ("14r", Part 2 opening): "Parte dos. Desde lo alto de la torre lo vi: en el pueblo del horizonte también había una torre de cajas."
begin2()
tower(99)
mirage_tower(True)
P_(T, TOWER[0] - .3, TOWER[1], z=TOWER_TOP, expr="surprised", at=(0, -200))
twin_top = ghost_of(T, "TowerTwin", (TOWER[0], TOWER[1]), rz=180, expr="surprised")  # tiny figure on the far tower (sets up block 19)
twin_top.location.z = TOWER_TOP
FAR_TOP = mirage_pt((TOWER[0], TOWER[1], TOWER_TOP + 1.2))
HEAD = Vector((TOWER[0] - .3, TOWER[1], TOWER_TOP + 2.0))
shot("b14_s1", tuple(HEAD + Vector((.45, .6, .25))), (0, -200, 6), 28)                    # POV over his shoulder: the shimmering horizon town
shot("b14_s2", tuple(HEAD + Vector((0, -.3, 0))), FAR_TOP, 300)                            # zoom: a matching crate tower, someone on top
fwd = Vector((0 - TOWER[0], -200 - TOWER[1], 0)).normalized()
shot("b14_s3", tuple(HEAD + fwd * 2.4 + Vector((0, 0, -.15))), tuple(HEAD), 45, dof=(2.4, 2.8))  # Teo stares
mirage_tower(False)
bpy.data.objects.remove(twin_top, do_unlink=True)
TEMP[:] = [o for o in TEMP if o.name in bpy.data.objects]
crowd(True)  # the harbour for block 15 on
P_(T, *PIER_END, expr="scared", rots=UP)
P_(LO, -7.0, -18.8, expr="surprised", at=(-8, -200))
# ---------------- Block 15: 200 people, the mayor counts to three, hands up
podium(True)
P_(AL, PODIUM[0], PODIUM[1], rz=180, z=.7, expr="happy", rots={"ShoulderR": (0, 0, 120), "ElbowR": (0, 0, 10)})
P_(OL, -13.2, 4.6, expr="happy", at=(-13.2, -50))
shot("b15_s1", (6, -16, 7), (-6, 0, 1), 26)                                            # high WS: the packed harbour
shot("b15_s2", (-7.4, -5.6, 2.2), (PODIUM[0], PODIUM[1], 2.9), 40, dof=(2.6, 2.8))    # mayor counts "one, two, three"
shot("b15_s3", (-11.6, 1.0, .9), (-13.2, 4.6, 1.1), 35, dof=(3.9, 2.8))              # the sisters on their bench
pose(T, {"ShoulderR": (-20, 0, 110), "ElbowR": (0, 0, 45)}); face(T, "neutral")
pose(LO, WAVE_R); face(LO, "happy")
shot("b15_s4", (-7.1, -16.2, 1.9), (-7.6, -19, 1.7), 35)                              # Teo + Lola raise their hands
crowd(True, wave=True, expr="happy")
pose(T, WAVE_R)
shot("b15_s5", (-8, 6, 3.4), (-8, -40, 3.0), 24)                                         # from behind: every hand up

# ---------------- Block 16: the horizon waves back... and lowers its hands. We can't.
mirage_crowd(WAVE_L)
shot("b16_s1", (-7.6, -19.8, 2.8), mirage_pt((-4, 2, 2.0)), 230)                    # the mirage waves back, all at once
shot("b16_s2", (-1, 6.5, 2.6), (-6, -200, 8), 30)                                      # both towns waving
for o in [o for o in TEMP if o.name.startswith("MirageCrowd")]:
    pose(o, {b.name: (0, 0, 0) for b in o.pose.bones})
shot("b16_s3", (-7.6, -19.8, 2.8), mirage_pt((-4, 2, 2.0)), 230)                    # ...and they lower them
crowd(True, wave=True, expr="scared")
shot("b16_s4", (-3.5, -4, 2.0), (-8, 2, 1.9), 32)                                      # we can't lower ours
face(T, "scared"); pose(T, {**WAVE_R, "Torso": (-6, 0, 8), "ShoulderL": (-40, 0, -50)})
shot("b16_s5", (-7.4, -20.7, 2.3), (-8, -19, 2.4), 35, dof=(1.8, 2.8))                # Teo pulls at his own arm

# ---------------- Block 17: we turn transparent
ghost_char(T, True, ("_armR", "_handR", "_thumbR"))
shot("b17_s1", (-8.9, -20.3, 3.0), (-8.55, -19.0, 2.95), 40, dof=(1.4, 2.4))        # the sea through his arm
shot("b17_s2", (-7.7, -20.6, 2.05), (-8.1, -19, 2.1), 45, dof=(1.65, 2.8))          # he stares at it
ghost_town(True)
shot("b17_s3", (2, -18, 2.5), (10, -28, 6), 28)                                          # the lighthouse fading
shot("b17_s4", (-18, 1.2, 1.9), (-5, 4.5, 2.4), 28)                                    # houses wobbling like hot air
shot("b17_s5", (-2, 45, 30), (-1.5, -55, 3.2), 28)                                      # the whole town see-through

# ---------------- Block 18: they become sharp, we become blurry; Lola is gone
solid_mirage(True)
for o in [o for o in TEMP if o.name.startswith("MirageCrowd")]:
    bpy.data.objects.remove(o, do_unlink=True)
TEMP[:] = [o for o in TEMP if o.name in bpy.data.objects]
random.seed(10)
for i in range(30):
    x, y = random.uniform(-18, 18), random.uniform(.6, 4)
    if not -9.9 < x < -6.1:
        solid_person(crowd_src[i % len(crowd_src)], f"SolidCrowd{i}", (x, y), 0, None, "happy")
solid_person(T, "SolidTwin", PIER_END, 0, None, "happy")
ghost.location.z = -100
shot("b18_s1", (-7.6, -19.8, 2.8), mirage_pt((-4, 2, 2.0)), 230)                    # they smile, sharp and solid
shot("b18_s2", (-7.6, -19.8, 2.3), mirage_pt((-8, -19, 2.1)), 600)                  # the twin smiles
crowd(True, wave=True, expr="scared", ghost=True)
ghost_char(T, True)
shot("b18_s3", (-8, 6, 3.4), (-8, -40, 3.0), 24)                                         # we are the blurry ones now
put(LO, 0, 0, 0, -100)
face(T, "surprised"); pose(T, {"Neck": (0, 0, -35), "Torso": (0, 0, -20)})
shot("b18_s4", (-7.4, -21.5, 1.9), (-7.4, -19, 1.6), 28)                               # Lola's spot is empty
shot("b18_s5", (-8, -19.2, 2.3), (-8, 3, 1.4), 32, dof=(8, 2))                          # searching the crowd

# ---------------- Block 19: Lola on a crate tower above the sea, holding a twin's hand
mirage_tower(True)
for o in [o for o in TEMP if o.name.startswith("SolidCrowd")]:
    o.location.z = -100
HAND_L, HAND_R = {"ShoulderL": (0, 0, -35)}, {"ShoulderR": (0, 0, 35)}
lola_real = solid_person(LO, "LolaUp", (TOWER[0] - .35, TOWER[1]), 0, HAND_L, "happy", TOWER_TOP)  # reach toward each other
lola_twin = solid_person(LO, "LolaTwin", (TOWER[0] + .35, TOWER[1]), 0, HAND_R, "happy", TOWER_TOP)
TOP = mirage_pt((TOWER[0], TOWER[1], TOWER_TOP + 1.2))
shot("b19_s1", (-7.6, -19.8, 2.8), TOP, 130)                                           # there she is, on a tower over the sea
shot("b19_s2", (-7.6, -19.8, 2.8), TOP, 520)                                           # with a girl with yellow bows
shot("b19_s3", (-7.6, -19.8, 2.8), mirage_pt((TOWER[0], TOWER[1], TOWER_TOP + .65)), 1400)  # their joined hands
face(T, "scared"); pose(T, {"Neck": (-12, 0, 0)})
shot("b19_s4", (-8.1, -20.5, 1.7), (-8, -19, 2.2), 40, dof=(1.5, 2.8))                # Teo
shot("b19_s5", (-8.3, -13, 2.6), TOP, 50)                                               # from behind Teo, the tower far away

# ---------------- Block 20: both of them were waving at me (3 shots)
pose(lola_real, {**HAND_L, **WAVE_R}); pose(lola_twin, {**HAND_R, **WAVE_L})  # free hands wave
shot("b20_s1", (-7.6, -19.8, 2.8), TOP, 480)                                           # two Lolas waving
face(T, "scared")
shot("b20_s2", (-8, -20.5, 2.05), (-8, -19, 2.05), 45, dof=(1.5, 2.8))                # Teo, frozen
shot("b20_s3", (-2, -24, -.25), TOP, 80)                                                # hold on the tower over the sea

# ======================= TikTok covers (stills only; top ~30% left clean for the title)
COVER_OUT = os.path.join(os.path.dirname(HERE), "ep1")


def cover(tag, cam_loc, target, lens, dof=None):
    only = os.environ.get("SHOTS")
    if ANIM or (only and tag not in only.split(",")):
        return
    cam = camera(cam_loc, target, lens)
    cam.data.dof.use_dof = bool(dof)
    if dof:
        cam.data.dof.focus_distance, cam.data.dof.aperture_fstop = dof
    preview_settings()
    render(os.path.join(COVER_OUT, tag + ("_preview" if PREVIEW else "") + ".png"))


ghost_town(False); solid_mirage(False); mirage_tower(False); crowd(False); ghost_char(T, False)
begin2()
ghost.location.z = 0
face(ghost, "neutral")
P_(T, -7.75, -17.45, rz=168, expr="scared", rots={"Neck": (-4, 0, 28), "ShoulderL": (-25, 0, -10)})
cover("portada_parte1", (-8.05, -15.55, 1.95), (-8.25, -40, 3.6), 26, dof=(1.75, 2.2))

ghost_char(T, True)
P_(T, -7.75, -17.45, rz=168, expr="surprised", rots={"Neck": (-4, 0, 28)})
mini = (-10.2, -42)
for i in range(3):
    for j in range(2):
        for k in range(2):
            o = tmp(box(f"CoverCrate{i}{j}{k}", (.58, .58, .58), (mini[0] + (j - .5) * .6, mini[1] + (k - .5) * .6, 2.6 + i * .6),
                        "crate_wood", bevel=.03))
            ghostify(o, gm_up)
for nm, x, rots in (("CoverLolaA", -.35, {"ShoulderR": (0, 0, 35), **WAVE_L}), ("CoverLolaB", .35, {"ShoulderL": (0, 0, -35), **WAVE_R})):
    d = tmp(dup_char(LO, nm, (mini[0] + x, mini[1], 4.4)))
    pose(d, {b.name: (0, 0, 0) for b in d.pose.bones}); pose(d, rots); face(d, "happy")
    d.rotation_euler.z = R(180)  # facing us across the sea
cover("portada_parte2", (-8.05, -15.55, 1.95), (-8.6, -40, 3.6), 26, dof=(1.75, 3.5))

print(f"DONE ep1 shots total {time.time() - t0:.1f}s")
