# Generic episode renderer: reads ..\epN\blocks_epN.json (from gen_blocks.py), builds each set once,
# places the cast per block and frames every shot from its size (WS, MS, CU, POV...).
# Called by shots_ep2.py .. shots_ep5.py, so render_all.bat picks the episodes up.
#   stills (default):  ..\epN\frames\bXX_sY.png  + portada_epN_parte1/2.png
#   ANIM=1:            ..\epN\blender_anim[_preview]\bXX_sY.mp4 (2 s clips)
#   PREVIEW=1:         540x960 and few samples (quick checks on a slow PC). SHOTS=b03_s2,... renders only those.
import os, sys, json, math, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy
from mathutils import Vector, Matrix
import common, sets, cast2, town, teo, lola, abuela, alcalde
from common import face, pose, camera, render, R

ROOT = os.path.dirname(HERE)
ANIM = os.environ.get("ANIM") == "1"
PREVIEW = os.environ.get("PREVIEW") == "1"
ONLY = [s for s in os.environ.get("SHOTS", "").split(",") if s]
FRAMES = 48
sets.BUILD_ONLY = True
sets.FINAL = True  # resolution is decided here


def town_scene(ep):
    common.reset()
    town.build()
    town.lighting("day" if ep == "ep5" else "dawn")
    if ep in ("ep2", "ep3", "ep4"):  # night
        sets.world((.06, .09, .2), .9)
        bpy.data.objects["Sun"].data.energy = 1.2
        bpy.data.objects["Sun"].data.color = (.6, .7, 1)
        town._emit("window", 2.0, (1, .78, .4))
        town._emit("lamp", 6)
    if ep == "ep4":  # summer: no snow
        for o in bpy.data.objects:
            if o.type == "MESH" and o.material_slots and o.material_slots[0].material and o.material_slots[0].material.name == "snow":
                o.hide_render = True


def nightify():
    for o in [o for o in bpy.data.objects if o.type == "LIGHT" and o.data.type == "SUN"]:
        bpy.data.objects.remove(o, do_unlink=True)
    sets.night(1.0)


# scene -> (builder, hero xy, focus xyz)
SCENES = {
    "town": (None, (-1.5, 13.5), (0, 20, 1.6)),
    "lake": (sets.ep2_lake, (-3, 4), (10, 27, 1.5)),
    "race": (lambda: (sets.ep2_race(), nightify()), (2.6, -2.2), (0, 7, 2.5)),
    "school": (sets.ep2_town, (-1.3, -1.8), (-3, 1.8, 2.5)),
    "mountain": (sets.ep3_mountain, (0, -30), (0, 60, 25)),
    "plaza": (sets.ep3_plaza, (-2.5, -.5), (0, 6, 2.5)),
    "props": (sets.ep3_props, (1.8, -2.4), (0, 0, .8)),
    "beach": (sets.ep4_beach, (1, 6.5), (0, -10, .3)),
    "doors": (sets.ep4_doors, (.2, -2.4), (0, .8, 1.4)),
    "plain": (sets.ep5_plain, (2, 0), (0, 22, 1)),
    "hideout": (sets.ep5_plain, (-9.6, -8), (-7.6, -5.6, 1.2)),
    "aerial": (sets.ep5_aerial, (12, -40), (0, -5, 0)),
    "plaza5": (sets.ep5_plaza, (5.5, -6), (0, 4, 6)),
}

# story events: objects (name prefixes) shown only in blocks whose voice-over matches
EVENTS = {
    "lake": [(("Crack",), r"grieta|crujió|abrió|agua negra|ojo|hundió|orilla"),
             (("Hole", "Eye"), r"abrió|agua negra|ojo|hundió|Parpadeó|Nos miró"),
             (("GlowLine",), r"canta|sonar|Piu|nota|cantar|canción|nana|miedo|ánimo|cable|láser")],
    "mountain": [(("SoundRing",), r"contest|silb|Silbón|oigo|oír|ensay|cerca|rebota|llega")],
    "beach": [(("Shadow",), r"sombras|debajo|largas|lentas|miraban|siguieron")],
    "doors": [(("Finger1_5",), r"seis dedos|dos")],
    "plaza5": [(("LaAbuela", "CraneCable"), r"grúa|Se llevó|monumento|Piedra Viajera|Foto"),
               (("Pusher", "PushStone"), r"Empujamos|doscientas|deslizó|Cuesta|Sola")],
}
import re


def events(scene, vo):
    for prefixes, rx in EVENTS.get(scene, []):
        on = bool(re.search(rx, vo))
        for o in bpy.data.objects:
            if o.name.startswith(prefixes):
                for x in [o, *o.children_recursive]:
                    x.hide_render = not on


BUILD = {"Teo": teo.build, "Lola": lola.build, "Abuela": abuela.build, "Alcalde": alcalde.build}
for k in ("fermin", "don_ernesto", "bombilla", "gemelos_ruiz", "nico", "hermanas_olmedo", "polvora"):
    BUILD[{"fermin": "Fermin", "don_ernesto": "DonErnesto", "bombilla": "Bombilla", "gemelos_ruiz": "Gemelos",
           "nico": "Nico", "hermanas_olmedo": "Olmedo", "polvora": "Polvora"}[k]] = cast2.BUILDS[k][0]
# where each one stands, in the hero's frame: (sideways, backwards)
OFFSET = {"Teo": (0, 0), "Lola": (1.1, .3), "Abuela": (-1.2, -.2), "Alcalde": (2.4, .9), "Fermin": (3.3, 1.3),
          "DonErnesto": (-2.5, .9), "Bombilla": (.8, -1.1), "Gemelos": (-2.4, 1.8), "Nico": (2.1, -.6),
          "Olmedo": (-4, 3), "Polvora": (1.7, -1.7)}
HELLO = {"ShoulderR": (0, 0, 150), "ElbowR": (0, 0, 25)}


def place(chars, blk, H, F):
    """Puts this block's cast in the set, everyone else away. Returns hero facing f and side vector s."""
    f = (Vector((F[0], F[1])) - Vector(H)).normalized()
    s = Vector((-f.y, f.x))
    rz = math.atan2(f.x, -f.y)
    for name, arm in chars.items():
        if name not in blk["chars"]:
            arm.location.z = -100
            continue
        dx, dy = OFFSET[name]
        p = Vector(H) + s * dx - f * dy
        arm.location = (p.x, p.y, arm.get("z0", 0))
        arm.rotation_euler.z = rz
        pose(arm, {b.name: (0, 0, 0) for b in arm.pose.bones})
        if arm.get("sit"):
            pose(arm, cast2.SIT)
        e = blk["expr"] if name in ("Teo", "Lola") else ("happy" if blk["expr"] == "happy" else "neutral")
        face(arm, e)
    if blk.get("cliffhanger") and "Abuela" in chars:  # grandma turns to Teo for her question
        ab = chars["Abuela"]
        ab.rotation_euler.z = rz + R(80)
        face(ab, "neutral")
    if blk["expr"] == "happy" and "Lola" in chars and "Lola" in blk["chars"]:
        pose(chars["Lola"], HELLO)
    return f, s


def frame_shot(sh, chars, H, F, f, s):
    """Camera for one shot from its size; returns (loc, target, lens, dof)."""
    arm = chars.get(sh["subject"]) or chars["Teo"]
    if arm.location.z < -50:
        arm = chars["Teo"]
    P = Vector((arm.location.x, arm.location.y, 0))
    h = arm.get("height", 2.4) * .86
    if sh["subject"] == "Abuela":  # her facing, not Teo's
        a = arm.rotation_euler.z
        f = Vector((math.sin(a), -math.cos(a)))
        s = Vector((-f.y, f.x))
    f3, s3, Fv = Vector((f.x, f.y, 0)), Vector((s.x, s.y, 0)), Vector(F)
    head = P + Vector((0, 0, h))
    size = sh["size"]
    odd = int(sh["shot"][1:3]) % 2  # alternate sides block to block for variety
    side = s3 * (1 if odd else -1)
    if size == "WS":
        if odd:  # from behind the hero, towards what he looks at
            return P - f3 * 11 + side * 3 + Vector((0, 0, 4.5)), P + f3 * 6 + Vector((0, 0, 1.4)), 24, None
        return P + f3 * 10 + side * 5 + Vector((0, 0, 3)), P + Vector((0, 0, 1.3)), 26, None  # 3/4 front
    if size == "MS":
        c = P + f3 * 5 + side * 1.4 + Vector((0, 0, h * .75))
        return c, P + Vector((0, 0, h * .68)), 35, None
    if size == "MCU":
        c = P + f3 * 3.4 + side * .9 + Vector((0, 0, h - .05))
        return c, head - Vector((0, 0, .25)), 45, ((c - head).length, 2.8)
    if size == "CU":
        c = P + f3 * 2.4 + side * .35 + Vector((0, 0, h - .1))
        return c, head - Vector((0, 0, .12)), 50, ((c - head).length, 2.8)
    if size == "POV":
        return head + f3 * .5 + Vector((0, 0, .1)), Fv, 35, None
    if size == "LOW":
        return P + f3 * 3.4 - side * 1.8 + Vector((0, 0, .35)), head, 24, None
    if size == "HIGH":
        return P + f3 * 5 - side * 2.5 + Vector((0, 0, 7)), P + Vector((0, 0, 1)), 28, None
    if size == "OTS":
        return P - f3 * 2.0 - side * .95 + Vector((0, 0, h + .45)), Fv, 30, None
    if size == "INSERT":
        return Fv - f3 * 3.2 + side * 1.0 + Vector((0, 0, 1.0)), Fv, 45, None
    raise ValueError(size)


NIGHT = {"lake", "race", "mountain", "plaza", "beach", "doors"}


def key_light(loc, tgt, scene, ep=None):
    """Soft light from just above the camera so faces read (stronger at night)."""
    o = bpy.data.objects.get("CamKey") or common.light("CamKey", "AREA", 1, (0, 0, 0), (0, 0, 0), 4)
    o.location = Vector(loc) + Vector((0, 0, 1.2))
    o.rotation_euler = (Vector(tgt) - o.location).to_track_quat("-Z", "Y").to_euler()
    dist = (Vector(tgt) - o.location).length
    night = scene in NIGHT or (scene == "town" and CUR_EP in ("ep2", "ep3", "ep4"))
    o.data.energy = (90 if night else 30) * max(1, dist / 4) ** 2
    o.data.color = (.8, .88, 1) if night else (1, .95, .9)


CUR_EP = None


def _clear(loc, tgt, subject):
    """True if nothing blocks the view from loc to tgt (the subject itself may be hit)."""
    dg = bpy.context.evaluated_depsgraph_get()
    d = Vector(tgt) - Vector(loc)
    hit, p, n, i, ob, m = bpy.context.scene.ray_cast(dg, Vector(loc), d.normalized(), distance=d.length * .97)
    if not hit:
        return True
    ob = ob.original if hasattr(ob, "original") else ob
    return subject is not None and (ob == subject or ob in subject.children_recursive) or (p - Vector(loc)).length > d.length * .8


def unblock(loc, tgt, subject):
    """Swing the camera around the target (and lift it) until the line of sight is clear."""
    loc, tgt = Vector(loc), Vector(tgt)
    v = loc - tgt
    for dz in (0, 1.2, 2.5):
        for a in (0, 30, -30, 60, -60, 100, -100, 150, -150):
            for k in (1, .75, .5):
                w = Matrix.Rotation(R(a), 3, "Z") @ v * k + Vector((0, 0, dz))
                if _clear(tgt + w, tgt, subject):
                    return tgt + w
    print("  (no clear view found, keeping the camera)")
    return loc


def clip(path, cam, target, frames=48):
    """One shot as a clip (frames from blocks_epN.json so each block lasts its voice-over): push-in, breathing, blink."""
    global FRAMES
    FRAMES = frames
    scn = bpy.context.scene
    scn.frame_start, scn.frame_end, scn.render.fps = 1, FRAMES, 24
    loc0 = cam.location.copy()
    cam.keyframe_insert("location", frame=1)
    cam.location = loc0 + (Vector(target) - loc0) * min(.04, 1.5 / max((Vector(target) - loc0).length, .1))
    cam.keyframe_insert("location", frame=FRAMES)
    for i, a in enumerate(o for o in scn.objects if o.type == "ARMATURE" and o.location.z > -50):
        tb = a.pose.bones.get("Torso") or a.pose.bones.get("Body")
        if tb:
            b0 = tb.rotation_euler.x
            for fr, d in ((1, 0), (24, 1.5), (FRAMES, 0)):
                tb.rotation_euler.x = b0 + R(d)
                tb.keyframe_insert("rotation_euler", index=0, frame=fr)
            tb.rotation_euler.x = b0
        fb = 18 + (i * 11) % 20
        for o in a.children_recursive:
            if "_eye" in o.name or "_pupil" in o.name or "_shine" in o.name:
                for fr, k in ((fb - 1, 1), (fb + 1, .08), (fb + 3, 1)):
                    o.scale.y = k
                    o.keyframe_insert("scale", index=1, frame=fr)
                o.scale.y = 1
    r = scn.render
    if hasattr(r.image_settings, "media_type"):
        r.image_settings.media_type = "VIDEO"
    r.image_settings.file_format = "FFMPEG"
    r.ffmpeg.format, r.ffmpeg.codec, r.ffmpeg.constant_rate_factor = "MPEG4", "H264", "HIGH"
    r.filepath = path[:-4] + "_"
    bpy.ops.render.render(animation=True)
    out = os.path.dirname(path)
    tag = os.path.basename(path)[:-4]
    made = sorted((f for f in os.listdir(out) if f.startswith(tag + "_") and f.endswith(".mp4")),
                  key=lambda f: os.path.getmtime(os.path.join(out, f)))
    assert made, "clip not written: " + tag
    if os.path.exists(path):
        os.remove(path)
    os.rename(os.path.join(out, made[-1]), path)
    for o in scn.objects:
        o.animation_data_clear()
    cam.location = loc0


def run(ep):
    global CUR_EP
    CUR_EP = ep
    t0 = time.time()
    data = json.load(open(os.path.join(ROOT, ep, f"blocks_{ep}.json"), encoding="utf-8"))
    out = os.path.join(ROOT, ep, ("blender_anim_preview" if PREVIEW else "blender_anim") if ANIM else
                       ("frames_preview" if PREVIEW else "frames"))
    os.makedirs(out, exist_ok=True)
    ext = ".mp4" if ANIM else ".png"
    by_scene = {}
    for b in data["blocks"]:
        by_scene.setdefault(b["scene"], []).append(b)
    cover_blocks = {1: next(b for b in data["blocks"] if b.get("cliffhanger")),
                    2: max((b for b in data["blocks"] if b["part"] == 2), key=lambda b: b["expr"] in ("scared", "surprised"))}
    for scene, blocks in by_scene.items():
        todo = [sh for b in blocks for sh in b["shots"] if (not ONLY or sh["shot"] in ONLY)
                and (os.environ.get("FORCE") == "1" or not os.path.exists(os.path.join(out, sh["shot"] + ext)))]
        covers = [p for p, cb in cover_blocks.items() if cb in blocks and not ANIM and not ONLY]
        if not todo and not covers:
            print(f"SKIP scene {scene} (all rendered)")
            continue
        builder, H, F = SCENES[scene]
        town_scene(ep) if builder is None else builder()
        scn = bpy.context.scene
        r = scn.render
        r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 50 if PREVIEW else 100
        import look
        look.finish(scn)
        scn.eevee.taa_render_samples = (8 if ANIM else 16) if PREVIEW else (32 if ANIM else 64)
        for o in bpy.data.objects:  # El Silbón only when the script calls him
            if o.name.startswith("Silbon"):
                o.hide_render = not any("Silbon" in b["chars"] for b in blocks)
        names = sorted({c for b in blocks for c in b["chars"]})
        chars = {n: BUILD[n]() for n in names if n in BUILD}
        for b in blocks:
            f, s = place(chars, b, H, F)
            events(scene, b["vo_line"])
            if any("Silbon" in bb["chars"] for bb in blocks):
                for o in bpy.data.objects:
                    if o.name.startswith("Silbon"):
                        o.hide_render = "Silbon" not in b["chars"]
            for sh in b["shots"]:
                if sh not in todo:
                    continue
                loc, tgt, lens, dof = frame_shot(sh, chars, H, F, f, s)
                subj = chars.get(sh["subject"]) if sh["size"] not in ("POV", "OTS", "INSERT") else None
                if sh["size"] not in ("POV",):  # POV is the hero's own eyes
                    old = Vector(loc)
                    loc = unblock(loc, tgt, subj)
                    if dof and (loc - old).length > .01:
                        dof = ((loc - Vector(tgt)).length, dof[1])
                cam = camera(tuple(loc), tuple(tgt), lens)
                key_light(loc, tgt, scene)
                cam.data.dof.use_dof = bool(dof)
                if dof:
                    cam.data.dof.focus_distance, cam.data.dof.aperture_fstop = dof
                t = time.time()
                path = os.path.join(out, sh["shot"] + ext)
                clip(path, cam, tgt, sh.get("frames", 48)) if ANIM else render(path)
                print(f"SHOT {ep} {sh['shot']} {sh['size']} {scene} {time.time() - t:.1f}s")
            for part in [p for p in covers if cover_blocks[p] is b]:
                # key art: hero faces camera, strong expression, top ~30% left clean for the title
                hero = chars["Teo"]
                face(hero, "scared" if part == 1 else "surprised")
                P = hero.location.copy()
                h = hero["height"] * .86
                c = Vector((P.x, P.y, 0)) + Vector((f.x, f.y, 0)) * 2.3 + Vector((s.x, s.y, 0)) * .5 + Vector((0, 0, h - .35))
                cam = camera(tuple(c), (P.x, P.y, h + .25), 28)
                cam.data.dof.use_dof = True
                cam.data.dof.focus_distance, cam.data.dof.aperture_fstop = (c - Vector((P.x, P.y, h))).length, 2.8
                render(os.path.join(ROOT, ep, f"portada_{ep}_parte{part}.png"))
    print(f"DONE {ep} total {time.time() - t0:.1f}s")
