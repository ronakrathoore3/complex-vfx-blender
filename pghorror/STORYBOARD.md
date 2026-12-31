# STORYBOARD — ROOM 505 (9:16, 24fps, ~58s = 1392 frames)

| # | Time | Frames | Shot / Camera | Visual (complex VFX) | Audio / SFX | Subtitle (small, bottom) |
|---|------|--------|---------------|----------------------|-------------|--------------------------|
| 1 | 0:00-0:05 | 1-120 | CAM_Corridor dolly-in | Rain corridor, flicker tube, board ROOM 505 ₹3,000, wet floor reflection, fog | Rain, thunder, buzz | Teen hazaar me poora room? |
| 2 | 0:05-0:11 | 121-264 | CAM_Room_Wide slow push | Detailed PG room: bed/table/almirah/fan/window rain streaks/clock 11:59/noodles steam/phone glow | Fan, slurp, tick | Kal subah aaunga. Ab so ja. |
| 3 | 0:11-0:17 | 265-408 | CAM_Door_Mid, door shake | Clock hits 12, light flicker-out-in, door vibrates per knock, dust falls | KNOCK x3 + sub, heartbeat | Kaun...? |
| 4 | 0:17-0:23 | 409-552 | CAM_Peephole_Fisheye | Fisheye empty corridor 503-506, flicker, wet reflection, vignette; cut window knock | Peephole whoosh, window KNOCK | Hawa hogi...? |
| 5 | 0:23-0:31 | 553-744 | CAM_Door_Mid + phone insert | Bahar Rohan voice, phone ROHAN CALLING glow, Aarav freeze | Ring cut, mimic echo | Toh phir main kaun hoon? |
| 6 | 0:31-0:38 | 745-912 | CAM_Door_Low_Note | Geela note slide under door, ink line ubharti hai, cold fog under door | Paper slide, wet ink | उसको मत खोलना। — रोहन |
| 7 | 0:38-0:46 | 913-1104 | CAM_Peephole_Fisheye #2 | Empty corridor -> giant eye fills peephole, blink; fall, bowl crash | Mimic repeat, sting, crash | Main darwaza nahi kholunga. |
| 8 | 0:46-0:53 | 1105-1272 | CAM_Mirror_Doppel / phone POV | Phone front-cam: Dusra Aarav bed par, palatne par khaali, mirror bhaap text | Shutter, mirror squeak, piano | 505 me do log rehte hain. |
| 9 | 0:53-0:58 | 1273-1392 | CAM_Room_Wide -> almirah push | Clock loop 12, almirah andar se knock, darwaza khulta, do aankhein, black | Almirah knock, creak, sting | PART 2? Comment: 505 |

## Test frames (ONLY these 3 — no full render)
- **Frame 60 (Shot 1/2 boundary look):** room wide, rain window, flicker light, door 505, clock ~12
- **Frame 480 (Shot 4):** peephole fisheye empty corridor
- **Frame 1180 (Shot 8):** doppelganger on bed + mirror/note mood

## Complex VFX checklist (in Blender script)
- [x] Procedural peeling-paint walls, tile floor, wet corridor reflection (low roughness)
- [x] Rain: window streak curves + animated rain particle planes outside window, splash rings skip
- [x] Flicker: tube light + room bulb keyframed energy (buzz pattern, 12 baje dip)
- [x] Peephole fisheye camera (panoramic, FOV 180) + eye sphere reveal keyframed
- [x] Volumetric-ish fog: corridor fog cube (volume scatter, low density)
- [x] Note slide animation + Devanagari text texture (generated PNG in script folder note.png if present, else text object)
- [x] Clock hands animated 11:59->12:00, loop at end
- [x] Fan rotation, door knock shake, almirah door creak-open
- [x] Doppelganger stylized figure (capsule body/head) seated, visibility keyframed for phone/mirror shot
- [x] Phone screen emissive + ROHAN CALLING text, mirror plane (metallic low-rough)
- [x] Compositor: glare (flicker tube), vignette, slight chromatic feel via lens distortion node (optional, guarded)
- [ ] Character acting / lip-sync / final voice / SFX mix — next stage, after test frames approved
- [ ] Full render / posting — **STOPPED, do not do**

## SFX cue sheet (har action par clear sound)
Rain loop, thunder (0:04, 0:22), tube buzz, clock tick (loud 0:10+), knock x3 deep (0:12, 0:53 almirah), window knock (0:21), phone ring (0:26), paper slide (0:32), mimic echo (0:39+), eye blink (0:44), bowl crash (0:45), camera shutter (0:47), mirror squeak (0:50), piano single note (0:52), final sting (0:57).
