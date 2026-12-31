"""
ROOM 505 - PG Horror-Comedy | Blender scene builder (original story, no profanity)
Prep only: posting is STOPPED. Default = TEST 3 FRAMES ONLY, never a full render.

Run (on a machine with Blender, e.g. Ronak's laptop later):
  blender -b --python blender_scene.py -- --test
Optional full render is double-locked and must NOT be used yet:
  PG_ALLOW_FULL=1 blender -b --python blender_scene.py -- --full

Builds: detailed PG room + corridor, rain window, flickering lights,
peephole fisheye camera, note-under-door, clock to 12, fan, almirah,
phone (ROHAN CALLING), mirror, doppelganger figure, eye-in-peephole.
Timeline: 24 fps, frames 1-1392 (~58 s), 9:16 vertical.
Test frames: 60 (room wide), 480 (peephole empty corridor), 1180 (doppelganger)
"""
import bpy, math, os, random, sys
from mathutils import Vector

random.seed(505)
HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
OUT_DIR = os.path.join(HERE, "test_frames")
os.makedirs(OUT_DIR, exist_ok=True)
TEST_FRAMES = [60, 480, 1180]
FPS, FRAME_END = 24, 1392

# ---------------------------------------------------------------- clean slate
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.frame_start, scene.frame_end = 1, FRAME_END
scene.render.fps = FPS
scene.render.resolution_x, scene.render.resolution_y = 720, 1280  # test size; final spec 1080x1920
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.film_transparent = False
for engine in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE", "CYCLES"):
    try:
        scene.render.engine = engine
        break
    except Exception:
        continue
try:  # Eevee quality knobs (names differ across versions -> guarded)
    scene.eevee.taa_render_samples = 32
    scene.eevee.use_bloom = True
    scene.eevee.bloom_threshold = 0.85
    scene.eevee.use_ssr = True
except Exception:
    pass
world = bpy.data.worlds.new("NightRainWorld")
scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs[0].default_value = (0.008, 0.014, 0.03, 1)   # deep blue night
bg.inputs[1].default_value = 0.55

# ---------------------------------------------------------------- helpers
def mat(name, color, rough=0.85, metal=0.0, emit=None, emit_strength=1.0, alpha=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*color, 1)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if emit is not None:
        for key in ("Emission Color", "Emission"):
            if key in bsdf.inputs:
                bsdf.inputs[key].default_value = (*emit, 1)
                break
        if "Emission Strength" in bsdf.inputs:
            bsdf.inputs["Emission Strength"].default_value = emit_strength
    if alpha is not None:
        bsdf.inputs["Alpha"].default_value = alpha
        try:
            m.surface_render_method = "BLENDED"
        except Exception:
            try:
                m.blend_method = "BLEND"
            except Exception:
                pass
    return m

def peeling_wall_mat():
    """Procedural damp/peeling PG wall: noise -> ramp (pale green -> stained grey-brown)."""
    m = bpy.data.materials.new("Wall_PeelingPaint")
    m.use_nodes = True
    nt, bsdf = m.node_tree, m.node_tree.nodes["Principled BSDF"]
    tex = nt.nodes.new("ShaderNodeTexCoord"); tex.location = (-900, 0)
    noise = nt.nodes.new("ShaderNodeTexNoise"); noise.location = (-700, 0)
    noise.inputs["Scale"].default_value = 3.2
    noise.inputs["Detail"].default_value = 6.0
    noise.inputs["Roughness"].default_value = 0.85
    ramp = nt.nodes.new("ShaderNodeValToRGB"); ramp.location = (-450, 0)
    ramp.color_ramp.elements[0].position = 0.32
    ramp.color_ramp.elements[0].color = (0.23, 0.30, 0.26, 1)   # damp patch
    ramp.color_ramp.elements[1].position = 0.72
    ramp.color_ramp.elements[1].color = (0.62, 0.66, 0.58, 1)   # faded paint
    bump = nt.nodes.new("ShaderNodeBump"); bump.location = (-250, -260)
    bump.inputs["Strength"].default_value = 0.35
    nt.links.new(tex.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    bsdf.inputs["Roughness"].default_value = 0.94
    return m

def box(name, loc, dims, material=None, rot=(0, 0, 0), bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot)
    o = bpy.context.object; o.name = name; o.dimensions = dims
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel > 0:
        mod = o.modifiers.new("soft", "BEVEL"); mod.width = bevel; mod.segments = 2
    if material: o.data.materials.append(material)
    return o

def cyl(name, loc, radius, depth, material=None, rot=(0, 0, 0), vertices=24):
    bpy.ops.mesh.primitive_cylinder_add(radius=radius, depth=depth, location=loc,
                                        rotation=rot, vertices=vertices)
    o = bpy.context.object; o.name = name
    if material: o.data.materials.append(material)
    return o

def sphere(name, loc, scale, material=None):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0, location=loc, segments=32, ring_count=16)
    o = bpy.context.object; o.name = name; o.scale = scale
    bpy.ops.object.shade_smooth()
    if material: o.data.materials.append(material)
    return o

def text_obj(name, body, loc, size, material=None, rot=(math.radians(90), 0, 0), align="CENTER"):
    bpy.ops.object.text_add(location=loc, rotation=rot)
    o = bpy.context.object; o.name = name
    o.data.body = body; o.data.size = size; o.data.align_x = align; o.data.align_y = "CENTER"
    o.data.extrude = 0.004
    if material: o.data.materials.append(material)
    return o

def empty(name, loc=(0, 0, 0)):
    o = bpy.data.objects.new(name, None); o.empty_display_size = 0.15
    scene.collection.objects.link(o); o.location = loc
    return o

def key(obj, data_path, frame, value=None):
    if value is not None:
        setattr(obj, data_path, value) if not hasattr(getattr(obj, data_path), "__setitem__") \
            else None
    obj.keyframe_insert(data_path=data_path, frame=frame)

def key_loc(obj, frame, loc):
    obj.location = loc; obj.keyframe_insert("location", frame=frame)

def key_scale(obj, frame, scale):
    obj.scale = scale; obj.keyframe_insert("scale", frame=frame)

def light_obj(name, loc, color, energy, kind="POINT", size=1.0):
    data = bpy.data.lights.new(name, kind)
    data.color, data.energy = color, energy
    if kind == "AREA": data.shape, data.size = "RECTANGLE", size
    if kind == "POINT":
        try: data.shadow_soft_size = 0.25
        except Exception: pass
    o = bpy.data.objects.new(name, data); scene.collection.objects.link(o); o.location = loc
    return o

# ---------------------------------------------------------------- materials
M = {
    "wall": peeling_wall_mat(),
    "wall_corr": mat("CorridorWall", (0.36, 0.40, 0.38), 0.95),
    "floor": mat("RoomTiles", (0.30, 0.32, 0.34), 0.45),
    "floor_wet": mat("CorridorWetFloor", (0.10, 0.13, 0.16), 0.12),   # reflections
    "ceil": mat("Ceiling", (0.55, 0.56, 0.52), 0.95),
    "door": mat("Door505_Wood", (0.30, 0.17, 0.09), 0.7),
    "door_other": mat("DoorOther", (0.22, 0.25, 0.28), 0.75),
    "metal": mat("Metal", (0.55, 0.58, 0.62), 0.3, metal=0.9),
    "mirror": mat("Mirror", (0.85, 0.92, 0.98), 0.03, metal=1.0),
    "bedframe": mat("BedFrame", (0.16, 0.20, 0.24), 0.5, metal=0.4),
    "mattress": mat("Mattress", (0.62, 0.60, 0.52), 0.95),
    "blanket": mat("Blanket", (0.45, 0.12, 0.14), 1.0),
    "pillow": mat("Pillow", (0.78, 0.76, 0.70), 1.0),
    "wood": mat("TableWood", (0.38, 0.24, 0.13), 0.8),
    "almirah": mat("AlmirahSteel", (0.32, 0.38, 0.42), 0.45, metal=0.6),
    "suitcase": mat("Suitcase", (0.10, 0.22, 0.38), 0.6),
    "paper": mat("WetNote", (0.85, 0.82, 0.72), 0.9),
    "ink": mat("Ink", (0.05, 0.05, 0.10), 0.6),
    "glass": mat("WindowGlass", (0.55, 0.75, 0.90), 0.05, alpha=0.22),
    "rain": mat("RainStreak", (0.65, 0.82, 1.0), 0.1, emit=(0.35, 0.55, 0.9), emit_strength=0.7, alpha=0.75),
    "night": mat("NightOutside", (0.015, 0.03, 0.08), 1.0, emit=(0.02, 0.05, 0.13), emit_strength=1.2),
    "bulb": mat("BulbGlow", (1, 0.82, 0.55), 0.4, emit=(1, 0.75, 0.42), emit_strength=6),
    "tube": mat("TubeGlow", (0.85, 0.95, 1), 0.4, emit=(0.75, 0.9, 1), emit_strength=5),
    "screen": mat("PhoneScreen", (0.1, 0.5, 0.9), 0.3, emit=(0.15, 0.55, 1), emit_strength=3.5),
    "skin": mat("Skin", (0.72, 0.50, 0.36), 0.65),
    "hair": mat("Hair", (0.05, 0.04, 0.04), 0.9),
    "shirt": mat("AaravShirt", (0.85, 0.55, 0.12), 0.9),      # same for doppelganger
    "pants": mat("Pants", (0.12, 0.14, 0.22), 0.9),
    "eye_white": mat("EyeWhite", (0.92, 0.90, 0.86), 0.25),
    "eye_iris": mat("EyeIris", (0.08, 0.05, 0.03), 0.2),
    "dark": mat("Dark", (0.02, 0.02, 0.03), 1.0),
    "poster": mat("Poster", (0.75, 0.30, 0.18), 0.9),
    "poster2": mat("Poster2", (0.15, 0.45, 0.55), 0.9),
    "noodle": mat("Noodles", (0.90, 0.68, 0.25), 0.7),
}

# ---------------------------------------------------------------- room shell
# Room: x[-2,2] y[0,4.5] h=3 | Corridor: y[-3.6,0]
box("RoomFloor", (0, 2.25, -0.05), (4, 4.5, 0.1), M["floor"])
# tile grout lines (thin dark strips) for detail
for i in range(-3, 4):
    box(f"GroutX{i}", (i * 0.5, 2.25, 0.002), (0.015, 4.5, 0.004), M["dark"])
    box(f"GroutY{i}", (0, 2.25 + i * 0.5, 0.002), (4, 0.015, 0.004), M["dark"])
box("RoomCeiling", (0, 2.25, 3.05), (4, 4.5, 0.1), M["ceil"])
box("WallLeft", (-2.05, 2.25, 1.5), (0.1, 4.5, 3), M["wall"])
box("WallRight", (2.05, 2.25, 1.5), (0.1, 4.5, 3), M["wall"])
box("WallBack_WindowSide_L", (-1.62, 4.55, 1.5), (0.76, 0.1, 3), M["wall"])
box("WallBack_WindowSide_R", (0.82, 4.55, 1.5), (2.36, 0.1, 3), M["wall"])
box("WallBack_BelowWindow", (-0.8, 4.55, 0.55), (0.9, 0.1, 1.1), M["wall"])
box("WallBack_AboveWindow", (-0.8, 4.55, 2.75), (0.9, 0.1, 0.5), M["wall"])
# door wall (y=0) with opening x[0.32,1.28] for door 505
box("WallDoor_L", (-0.84, 0, 1.5), (2.32, 0.1, 3), M["wall"])
box("WallDoor_R", (1.64, 0, 1.5), (0.72, 0.1, 3), M["wall"])
box("WallDoor_Top", (0.8, 0, 2.58), (0.96, 0.1, 0.84), M["wall"])
# skirting + damp stain strips
for sx in (-1.98, 1.98):
    box("Skirting", (sx, 2.25, 0.07), (0.04, 4.5, 0.14), M["dark"])

# ---------------------------------------------------------------- corridor
box("CorridorFloorWet", (0, -1.8, -0.05), (7, 3.6, 0.1), M["floor_wet"])
box("CorridorCeiling", (0, -1.8, 3.05), (7, 3.6, 0.1), M["ceil"])
box("CorridorFarWall", (0, -3.65, 1.5), (7, 0.1, 3), M["wall_corr"])
box("CorridorEndL", (-3.55, -1.8, 1.5), (0.1, 3.6, 3), M["wall_corr"])
box("CorridorEndR", (3.55, -1.8, 1.5), (0.1, 3.6, 3), M["wall_corr"])
# neighbouring doors on far wall + numbers (peephole view dressing)
for i, num in enumerate(("503", "504", "506", "507")):
    dx = -2.55 + i * 1.7
    box(f"Door{num}", (dx, -3.57, 1.05), (0.95, 0.07, 2.1), M["door_other"], bevel=0.01)
    cyl(f"Peephole{num}", (dx, -3.52, 1.55), 0.022, 0.03, M["metal"], rot=(math.radians(90), 0, 0))
    text_obj(f"Num{num}", num, (dx, -3.52, 1.92), 0.16, M["paper"])
box("PGBoard", (0, -3.56, 2.55), (2.6, 0.05, 0.42), M["poster2"])
text_obj("PGBoardText", "SHARMA PG  •  ROOM 505  Rs.3000", (0, -3.52, 2.55), 0.145, M["paper"])
# corridor fog volume (subtle)
fog = box("CorridorFog", (0, -1.8, 1.4), (6.8, 3.4, 2.7), None)
fm = bpy.data.materials.new("FogVolume"); fm.use_nodes = True
fm.node_tree.nodes.clear()
out = fm.node_tree.nodes.new("ShaderNodeOutputMaterial")
vol = fm.node_tree.nodes.new("ShaderNodeVolumeScatter")
vol.inputs["Color"].default_value = (0.55, 0.68, 0.85, 1)
vol.inputs["Density"].default_value = 0.035
fm.node_tree.links.new(vol.outputs[0], out.inputs["Volume"])
fog.data.materials.append(fm)

# ---------------------------------------------------------------- door 505 + peephole
door = box("Door505", (0.8, 0, 1.06), (0.94, 0.06, 2.12), M["door"], bevel=0.012)
for pz in (0.55, 1.55):  # recessed panels (thin frames)
    box("DoorPanel", (0.8, 0.045, pz), (0.66, 0.02, 0.78), M["wood"])
text_obj("Num505_Inside", "505", (0.8, 0.06, 1.94), 0.20, M["paper"])
text_obj("Num505_Outside", "505", (0.8, -0.06, 1.94), 0.20, M["paper"],
         rot=(math.radians(90), 0, math.radians(180)))
cyl("PeepholeRing", (0.8, 0.045, 1.55), 0.035, 0.03, M["metal"], rot=(math.radians(90), 0, 0))
cyl("PeepholeGlass", (0.8, 0.0, 1.55), 0.024, 0.08, M["glass"], rot=(math.radians(90), 0, 0))
sphere("DoorKnob", (0.42, 0.09, 1.02), (0.045, 0.045, 0.045), M["metal"])
box("DoorBolt", (0.8, 0.07, 1.32), (0.34, 0.03, 0.05), M["metal"])
box("DoorGapShadow", (0.8, 0, 0.012), (0.94, 0.07, 0.024), M["dark"])  # note slides through here
# knock shake: door jitters on each knock (frames ~288/312/336 and almirah beat handled below)
for f, dy in [(1, 0), (287, 0), (290, 0.012), (294, 0), (311, 0), (314, 0.016), (318, 0),
              (335, 0), (338, 0.02), (344, 0), (FRAME_END, 0)]:
    key_loc(door, f, (0.8, dy, 1.06))

# eye that appears outside the peephole (Shot 7)
eye = empty("PeepholeEye", (0.8, -0.16, 1.55))
eye_ball = sphere("EyeBall", (0, 0, 0), (0.085, 0.06, 0.085), M["eye_white"]); eye_ball.parent = eye
iris = sphere("EyeIris", (0, 0.045, 0), (0.038, 0.02, 0.038), M["eye_iris"]); iris.parent = eye
key_scale(eye, 1, (0.001, 0.001, 0.001)); key_scale(eye, 1020, (0.001, 0.001, 0.001))
key_scale(eye, 1055, (1, 1, 1)); key_scale(eye, 1075, (1, 1, 0.12))   # blink
key_scale(eye, 1090, (1, 1, 1)); key_scale(eye, 1120, (0.001, 0.001, 0.001))
key_scale(eye, FRAME_END, (0.001, 0.001, 0.001))

# ---------------------------------------------------------------- window + rain
box("WindowFrame", (-0.8, 4.52, 1.8), (0.98, 0.08, 1.48), M["wood"])
box("WindowGlass", (-0.8, 4.56, 1.8), (0.86, 0.02, 1.36), M["glass"])
box("WindowBarV", (-0.8, 4.50, 1.8), (0.045, 0.05, 1.36), M["metal"])
box("WindowBarH", (-0.8, 4.50, 1.8), (0.86, 0.05, 0.045), M["metal"])
box("NightBackdrop", (-0.8, 5.6, 1.9), (3.4, 0.1, 3.2), M["night"])
sphere("MoonGlow", (-1.25, 5.45, 2.55), (0.16, 0.05, 0.16),
       mat("Moon", (0.9, 0.95, 1), 1, emit=(0.8, 0.9, 1), emit_strength=2.5))
# streaks ON the glass
for i in range(46):
    sx, sz = -0.8 + random.uniform(-0.4, 0.4), random.uniform(1.2, 2.42)
    cyl(f"GlassStreak{i}", (sx, 4.545, sz), 0.0045, random.uniform(0.08, 0.34),
        M["rain"], vertices=8)
# falling rain outside (one animated group, loops every 18 frames)
rain_grp = empty("RainGroup", (0, 0, 0))
for i in range(110):
    r = cyl(f"Rain{i}", (-0.8 + random.uniform(-1.3, 1.3), random.uniform(4.75, 5.35),
                         random.uniform(0.2, 3.1)), 0.0035, random.uniform(0.16, 0.34),
            M["rain"], rot=(math.radians(7), 0, 0), vertices=6)
    r.parent = rain_grp
for start in range(1, FRAME_END, 18):
    key_loc(rain_grp, start, (0, 0, 0.55))
    key_loc(rain_grp, min(start + 17, FRAME_END), (0.06, 0, -0.55))

# ---------------------------------------------------------------- furniture / dressing
# bed (left) + blanket + pillow
box("BedFrame", (-1.35, 3.35, 0.28), (1.05, 2.0, 0.16), M["bedframe"])
for bx, by in [(-1.8, 2.45), (-0.9, 2.45), (-1.8, 4.25), (-0.9, 4.25)]:
    cyl("BedLeg", (bx, by, 0.12), 0.03, 0.24, M["metal"])
box("Mattress", (-1.35, 3.35, 0.43), (0.98, 1.92, 0.16), M["mattress"], bevel=0.04)
box("Blanket", (-1.35, 3.02, 0.53), (1.0, 1.25, 0.07), M["blanket"], bevel=0.03)
box("Pillow", (-1.35, 4.08, 0.56), (0.62, 0.38, 0.13), M["pillow"], bevel=0.05)
# study table + chair + books + noodles + phone
box("TableTop", (1.35, 3.9, 0.76), (1.1, 0.62, 0.05), M["wood"])
for tx, ty in [(0.88, 3.66), (1.82, 3.66), (0.88, 4.14), (1.82, 4.14)]:
    box("TableLeg", (tx, ty, 0.37), (0.05, 0.05, 0.74), M["wood"])
box("ChairSeat", (1.35, 3.25, 0.46), (0.44, 0.42, 0.05), M["wood"])
box("ChairBack", (1.35, 3.06, 0.78), (0.44, 0.05, 0.62), M["wood"])
for i, c in enumerate([(0.7, 0.2, 0.2), (0.2, 0.35, 0.7), (0.25, 0.55, 0.3)]):
    box(f"Book{i}", (1.68, 4.05, 0.82 + i * 0.045), (0.30, 0.22, 0.04),
        mat(f"BookMat{i}", c, 0.85), rot=(0, 0, random.uniform(-0.15, 0.15)))
bowl = cyl("NoodleBowl", (1.05, 3.85, 0.83), 0.085, 0.07, M["poster2"])
cyl("NoodlesTop", (1.05, 3.85, 0.868), 0.075, 0.012, M["noodle"])
phone = box("Phone", (1.32, 3.78, 0.80), (0.075, 0.15, 0.012), M["dark"],
            rot=(math.radians(-68), 0, math.radians(12)))
box("PhoneScreenMesh", (1.32, 3.765, 0.815), (0.065, 0.135, 0.004), M["screen"],
    rot=(math.radians(-68), 0, math.radians(12)))
text_obj("PhoneText", "ROHAN\nCALLING...", (1.32, 3.752, 0.83), 0.021, M["paper"],
         rot=(math.radians(22), 0, math.radians(12)))
# almirah (right wall) with mirror + door that creaks open at the end
box("AlmirahBody", (1.72, 1.55, 1.05), (0.52, 1.05, 2.1), M["almirah"], bevel=0.015)
box("AlmirahMirror", (1.45, 1.32, 1.35), (0.02, 0.52, 1.15), M["mirror"])
text_obj("MirrorText", "505 me do\nlog rehte hain", (1.435, 1.32, 1.42), 0.055, M["paper"],
         rot=(math.radians(90), 0, math.radians(-90)))
alm_door = box("AlmirahDoor", (1.45, 1.86, 1.05), (0.03, 0.46, 1.95), M["almirah"])
for f, rz in [(1, 0), (1310, 0), (1360, math.radians(-38)), (FRAME_END, math.radians(-42))]:
    alm_door.rotation_euler = (0, 0, rz); alm_door.keyframe_insert("rotation_euler", frame=f)
box("AlmirahDarkInside", (1.60, 1.86, 1.05), (0.30, 0.40, 1.9), M["dark"])
for ex in (-0.07, 0.07):  # two eyes in the almirah dark (Part 2 hook)
    e = sphere("AlmirahEye", (1.47, 1.86 + ex, 1.45), (0.018, 0.018, 0.018),
               mat("AlmEyeGlow", (1, 0.9, 0.6), 1, emit=(1, 0.85, 0.5), emit_strength=3))
    key_scale(e, 1, (0.001,) * 3); key_scale(e, 1330, (0.001,) * 3)
    key_scale(e, 1370, (0.018,) * 3); key_scale(e, FRAME_END, (0.018,) * 3)
# suitcase, posters, wiring, switchboard, bucket (PG dressing)
box("Suitcase", (-1.55, 0.75, 0.34), (0.55, 0.24, 0.68), M["suitcase"], bevel=0.04)
box("Poster1", (-1.99, 2.2, 1.95), (0.02, 0.62, 0.85), M["poster"], rot=(0, 0, math.radians(2)))
box("Poster2", (-1.99, 3.15, 2.05), (0.02, 0.55, 0.75), M["poster2"], rot=(0, 0, math.radians(-3)))
box("Switchboard", (0.05, 0.07, 1.35), (0.26, 0.03, 0.16), M["pillow"])
cyl("Bucket", (1.72, 0.45, 0.17), 0.17, 0.34, M["poster2"])
cyl("WireRun", (0, 0.09, 2.72), 0.012, 3.9, M["dark"], rot=(0, math.radians(90), 0), vertices=8)

# wall clock (back wall) - hands run 11:59 -> 12:00, loop at end
cyl("ClockBody", (1.25, 4.47, 2.42), 0.21, 0.045, M["dark"], rot=(math.radians(90), 0, 0))
cyl("ClockFace", (1.25, 4.44, 2.42), 0.19, 0.02, M["paper"], rot=(math.radians(90), 0, 0))
for a in range(12):
    ang = math.radians(a * 30)
    box(f"ClockTick{a}", (1.25 + 0.155 * math.sin(ang), 4.425, 2.42 + 0.155 * math.cos(ang)),
        (0.012, 0.01, 0.035 if a % 3 == 0 else 0.02), M["ink"], rot=(0, 0, -ang))
min_hand = empty("MinuteHandPivot", (1.25, 4.42, 2.42))
mh = box("MinuteHand", (0, 0, 0.075), (0.016, 0.01, 0.16), M["ink"]); mh.parent = min_hand
sec_hand = empty("SecondHandPivot", (1.25, 4.415, 2.42))
sh = box("SecondHand", (0, 0, 0.08), (0.007, 0.008, 0.17),
         mat("SecHandRed", (0.8, 0.1, 0.1), 0.6)); sh.parent = sec_hand
for f, deg in [(1, -28), (264, -6), (288, 0), (1272, 0), (1300, -28), (1340, 0), (FRAME_END, 0)]:
    min_hand.rotation_euler = (0, math.radians(deg), 0)
    min_hand.keyframe_insert("rotation_euler", frame=f)
for f, deg in [(1, 0), (264, 350), (288, 360), (FRAME_END, 360 * 9)]:
    sec_hand.rotation_euler = (0, math.radians(deg), 0)
    sec_hand.keyframe_insert("rotation_euler", frame=f)

# ceiling fan (spins, slows at knock)
fan = empty("FanHub", (0, 2.25, 2.78))
cyl("FanRod", (0, 2.25, 2.92), 0.025, 0.22, M["metal"])
hub = cyl("FanMotor", (0, 0, 0), 0.11, 0.09, M["almirah"]); hub.parent = fan
for i in range(3):
    blade = box(f"FanBlade{i}", (0.42, 0, 0), (0.72, 0.17, 0.015), M["almirah"])
    holder = empty(f"BladeHolder{i}", (0, 0, 0)); holder.parent = fan
    holder.rotation_euler = (0, 0, math.radians(i * 120)); blade.parent = holder
for f, turns in [(1, 0), (264, 22), (408, 23.2), (900, 40), (FRAME_END, 52)]:
    fan.rotation_euler = (0, 0, math.radians(360 * turns))
    fan.keyframe_insert("rotation_euler", frame=f)

# ---------------------------------------------------------------- note under door
note = box("WetNoteMesh", (0.8, -0.28, 0.018), (0.30, 0.20, 0.004), M["paper"],
           rot=(0, 0, math.radians(-7)))
note_text = text_obj("NoteText", "usko mat\nkholna. -Rohan", (0, 0, 0.006), 0.042, M["ink"],
                     rot=(0, 0, 0))
note_text.parent = note
for f, y in [(1, -0.28), (745, -0.28), (830, 0.52), (900, 0.58), (FRAME_END, 0.58)]:
    key_loc(note, f, (0.8, y, 0.018))

# ---------------------------------------------------------------- figures (stylized placeholders)
def figure(name, loc, seated=False, rot_z=0.0):
    g = empty(name, loc); g.rotation_euler = (0, 0, rot_z)
    hip_z = 0.62 if seated else 0.92
    torso = sphere(f"{name}_Torso", (0, 0, hip_z + 0.28), (0.20, 0.13, 0.30), M["shirt"]); torso.parent = g
    head = sphere(f"{name}_Head", (0, 0, hip_z + 0.72), (0.115, 0.11, 0.135), M["skin"]); head.parent = g
    hair = sphere(f"{name}_Hair", (0, -0.015, hip_z + 0.79), (0.12, 0.115, 0.10), M["hair"]); hair.parent = g
    for sx in (-0.045, 0.045):
        eye_s = sphere(f"{name}_Eye", (sx, 0.105, hip_z + 0.73), (0.013,) * 3, M["dark"]); eye_s.parent = g
    for sx in (-0.26, 0.26):  # arms
        arm = cyl(f"{name}_Arm", (sx, 0, hip_z + 0.28), 0.045, 0.52, M["shirt"],
                  rot=(0, math.radians(14 if sx > 0 else -14), 0)); arm.parent = g
    if seated:
        for sx in (-0.11, 0.11):
            thigh = cyl(f"{name}_Thigh", (sx, 0.20, hip_z - 0.02), 0.065, 0.42, M["pants"],
                        rot=(math.radians(88), 0, 0)); thigh.parent = g
            shin = cyl(f"{name}_Shin", (sx, 0.40, hip_z - 0.30), 0.05, 0.52, M["pants"]); shin.parent = g
    else:
        for sx in (-0.11, 0.11):
            leg = cyl(f"{name}_Leg", (sx, 0, 0.46), 0.065, 0.92, M["pants"]); leg.parent = g
    return g

aarav = figure("Aarav", (0.35, 1.15, 0), seated=False, rot_z=math.radians(178))  # facing door
# Aarav recoils at peephole-eye beat, turns toward bed at doppelganger beat
for f, loc, rz in [(1, (0.35, 1.15, 0), 178), (408, (0.55, 0.75, 0), 182),
                   (744, (0.45, 1.05, 0), 175), (912, (0.62, 0.62, 0), 180),
                   (1104, (0.30, 1.45, 0), 140), (1272, (0.10, 1.85, 0), 55),
                   (FRAME_END, (0.10, 1.85, 0), 55)]:
    key_loc(aarav, f, loc)
    aarav.rotation_euler = (0, 0, math.radians(rz))
    aarav.keyframe_insert("rotation_euler", frame=f)

doppel = figure("DusraAarav", (-1.35, 3.55, 0.02), seated=True, rot_z=math.radians(168))
# hidden until phone/mirror reveal (scale pop = camera-only apparition; refine in comp later)
for f, s in [(1, 0.001), (1104, 0.001), (1130, 1.0), (1272, 1.0), (1300, 0.001),
             (FRAME_END, 0.001)]:
    key_scale(doppel, f, (s, s, s))

# ---------------------------------------------------------------- lights + flicker
bulb_mesh = sphere("RoomBulbMesh", (0, 2.25, 2.62), (0.05, 0.05, 0.065), M["bulb"])
cyl("BulbCord", (0, 2.25, 2.82), 0.008, 0.3, M["dark"], vertices=8)
room_light = light_obj("RoomBulbLight", (0, 2.25, 2.55), (1.0, 0.78, 0.52), 26)
window_light = light_obj("WindowMoonRain", (-0.8, 4.9, 2.0), (0.45, 0.62, 1.0), 14, kind="AREA", size=1.4)
window_light.rotation_euler = (math.radians(90), 0, 0)
tube_mesh = box("CorridorTubeMesh", (0, -1.8, 2.92), (1.25, 0.09, 0.05), M["tube"])
corr_light = light_obj("CorridorTubeLight", (0, -1.8, 2.80), (0.78, 0.90, 1.0), 30)
door_spill = light_obj("UnderDoorSpill", (0.8, -0.25, 0.12), (0.7, 0.85, 1.0), 2.2)

def flicker(light, base, pattern):
    for f, mult in pattern:
        light.data.energy = base * mult
        light.data.keyframe_insert("energy", frame=f)

# room bulb: calm -> dip at 12 -> nervous flicker -> blackout-ish at doppelganger
flicker(room_light, 26, [(1, 1), (250, 1), (258, 0.25), (266, 1), (284, 1), (290, 0.1),
                         (298, 0.9), (340, 0.9), (348, 0.3), (356, 0.95), (700, 0.95),
                         (712, 0.2), (724, 0.9), (1050, 0.9), (1062, 0.05), (1080, 0.75),
                         (1240, 0.75), (1255, 0.15), (1272, 0.6), (FRAME_END, 0.45)])
# corridor tube: classic PG flicker, worse in peephole shots
corr_pattern = [(1, 1)]
f = 30
while f < FRAME_END - 40:
    corr_pattern += [(f, random.choice([0.15, 0.4, 1.0])), (f + random.randint(2, 7), 1.0)]
    f += random.randint(45, 130)
corr_pattern.append((FRAME_END, 0.7))
flicker(corr_light, 30, corr_pattern)
# lightning flashes through window
flicker(window_light, 14, [(1, 1), (95, 1), (100, 5.5), (106, 1), (112, 4.2), (120, 1),
                           (520, 1), (526, 6.0), (534, 1), (FRAME_END, 1)])

# ---------------------------------------------------------------- cameras + shot markers
def camera(name, loc, rot_deg, lens=32, fisheye=False):
    data = bpy.data.cameras.new(name)
    if fisheye:
        data.type = "PANO"
        try:
            data.panorama_type = "FISHEYE_EQUISOLID"
            data.fisheye_fov = math.radians(185)
            data.fisheye_lens = 10.5
        except Exception:
            data.lens = 12
    else:
        data.lens = lens
    data.clip_start, data.clip_end = 0.03, 40
    o = bpy.data.objects.new(name, data); scene.collection.objects.link(o)
    o.location = loc; o.rotation_euler = tuple(math.radians(a) for a in rot_deg)
    return o

cams = {
    "CAM_Corridor": camera("CAM_Corridor", (0.8, -3.1, 1.55), (90, 0, 0), lens=28),
    "CAM_Room_Wide": camera("CAM_Room_Wide", (1.72, 0.35, 2.05), (84, 0, -24), lens=24),
    "CAM_Door_Mid": camera("CAM_Door_Mid", (-0.55, 2.15, 1.62), (90, 0, 148), lens=30),
    "CAM_Peephole_Fisheye": camera("CAM_Peephole_Fisheye", (0.8, -0.02, 1.55),
                                   (90, 0, 180), fisheye=True),
    "CAM_Door_Low_Note": camera("CAM_Door_Low_Note", (0.15, 1.55, 0.42), (102, 0, 158), lens=26),
    "CAM_Mirror_Doppel": camera("CAM_Mirror_Doppel", (0.55, 1.15, 1.58), (90, 0, -38), lens=30),
}
# slow push-in on room wide (hook -> normal -> almirah hook reuse)
for f, loc in [(1, (1.72, 0.35, 2.05)), (264, (1.58, 0.62, 1.95)),
               (1273, (1.72, 0.35, 2.05)), (FRAME_END, (1.30, 0.95, 1.80))]:
    key_loc(cams["CAM_Room_Wide"], f, loc)
for frame, cam_name in [(1, "CAM_Corridor"), (121, "CAM_Room_Wide"), (265, "CAM_Door_Mid"),
                        (409, "CAM_Peephole_Fisheye"), (553, "CAM_Door_Mid"),
                        (745, "CAM_Door_Low_Note"), (913, "CAM_Peephole_Fisheye"),
                        (1105, "CAM_Mirror_Doppel"), (1273, "CAM_Room_Wide")]:
    marker = scene.timeline_markers.new(cam_name, frame=frame)
    marker.camera = cams[cam_name]
scene.camera = cams["CAM_Room_Wide"]

# ---------------------------------------------------------------- compositor (guarded)
try:
    scene.use_nodes = True
    nt = scene.node_tree; nt.nodes.clear()
    rl = nt.nodes.new("CompositorNodeRLayers")
    glare = nt.nodes.new("CompositorNodeGlare")
    glare.glare_type = "FOG_GLOW"; glare.threshold = 0.82
    try: glare.size = 7
    except Exception: pass
    comp = nt.nodes.new("CompositorNodeComposite")
    nt.links.new(rl.outputs["Image"], glare.inputs["Image"])
    nt.links.new(glare.outputs["Image"], comp.inputs["Image"])
except Exception as exc:
    print(f"[pghorror] compositor skipped: {exc}")

# ---------------------------------------------------------------- save + render (test only by default)
blend_path = os.path.join(HERE, "pghorror_room505.blend")
bpy.ops.wm.save_as_mainfile(filepath=blend_path)
print(f"[pghorror] saved {blend_path} | objects={len(bpy.data.objects)} frames=1-{FRAME_END}")

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
if "--full" in args:
    if os.environ.get("PG_ALLOW_FULL") != "1":
        print("[pghorror] REFUSED full render: posting/render stopped. "
              "Set PG_ALLOW_FULL=1 only after explicit approval.")
        sys.exit(2)
    scene.render.filepath = os.path.join(HERE, "full_render", "frame_")
    bpy.ops.render.render(animation=True)
else:
    for fr in TEST_FRAMES:  # exactly 3 test frames
        scene.frame_set(fr)
        scene.render.filepath = os.path.join(OUT_DIR, f"blender_{fr:04d}.png")
        bpy.ops.render.render(write_still=True)
        print(f"[pghorror] test frame {fr} -> {scene.render.filepath}")
print("[pghorror] DONE (test-only, nothing posted)")
