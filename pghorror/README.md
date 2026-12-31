# ROOM 505 — PG Horror-Comedy (prep only)

**Status:** Story + storyboard + Blender scene script + 3 preview frames DONE.
**NOT done (by order):** no full render, no posting (posting stopped 22 Dec).
**Blender on this VM:** not installed — script is ready to run where Blender exists
(e.g. Ronak's laptop later; do not install now per standing note).

## Files
- `STORY.md` — original Hindi horror-comedy script, timed, no profanity, Part 2 hook
- `STORYBOARD.md` — 9 shots, cameras, VFX checklist, SFX cue sheet
- `blender_scene.py` — detailed procedural scene (see below), test-only by default
- `preview_frames.py` — PIL composition previews (NOT Blender renders)
- `test_frames/preview_0060_room_wide.png` — room, rain window, flicker, door 505, clock 12
- `test_frames/preview_0480_peephole.png` — peephole fisheye, empty corridor
- `test_frames/preview_1180_doppelganger.png` — Dusra Aarav, mirror text, note

## Run the real 3 test frames (when Blender is available)
```bash
cd complex-vfx/pghorror
blender -b --python blender_scene.py -- --test
# -> test_frames/blender_0060.png, blender_0480.png, blender_1180.png
# -> pghorror_room505.blend (saved scene)
```
Full render is double-locked (`--full` + `PG_ALLOW_FULL=1`) and must stay off
until Ronak explicitly approves render + posting again.

## Scene contents (blender_scene.py)
Detailed PG room (peeling procedural walls, tile grout, bed/blanket/pillow,
study table/books/noodles/phone "ROHAN CALLING", almirah+mirror, suitcase,
posters, switchboard, bucket, wiring) + corridor (503/504/506/507, PG board
"ROOM 505 Rs.3000", wet reflective floor, fog volume, flickering tube).
Rain: glass streaks + 110 animated rain streaks outside window + moon/lightning.
Flicker: room bulb + corridor tube keyframed (dip at 12:00, blackout beats).
Peephole: fisheye panoramic camera + eye that scales in and blinks (Shot 7).
Animation: clock 11:59→12:00 (+loop), fan spin/slow, door knock shake,
note slides under door, Aarav recoil/turn, doppelganger reveal on bed,
almirah door creaks open with two eyes (Part 2 hook).
Cameras bound to timeline markers: Corridor / Room_Wide / Door_Mid /
Peephole_Fisheye / Door_Low_Note / Mirror_Doppel. 24fps, 1–1392, 9:16.
Eevee, glare compositor (guarded). Test size 720×1280; final spec 1080×1920.

## Next steps (need Ronak's go)
1. Run 3 Blender test frames, compare vs previews, fix composition/light.
2. Voice (Aarav/Rohan/mimic) + SFX mix per cue sheet in STORYBOARD.md.
3. Character polish (figures are stylized placeholders), lip-sync if needed.
4. Full render + posting — only after he lifts the posting stop.
