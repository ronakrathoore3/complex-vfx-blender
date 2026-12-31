"""Storyboard preview frames (PIL) - composition check ONLY.
These are NOT Blender renders. Real test frames come from blender_scene.py
on a machine with Blender: test_frames/blender_0060.png etc.
"""
import math, os, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter

random.seed(505)
W, H = 720, 1280
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "test_frames"); os.makedirs(OUT, exist_ok=True)
FD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
def font(s, bold=True): return ImageFont.truetype(FD if bold else FR, s)
def grad(img, top, bottom):
    d = ImageDraw.Draw(img)
    for y in range(H):
        t = y / H
        d.line([(0, y), (W, y)], fill=tuple(int(top[i] + (bottom[i]-top[i])*t) for i in range(3)))
def caption(d, text, sub=""):
    d.rectangle([0, H-118, W, H], fill=(0, 0, 0))
    d.text((W//2, H-82), text, font=font(30), fill=(255, 235, 190), anchor="mm")
    if sub: d.text((W//2, H-38), sub, font=font(19, False), fill=(170, 190, 210), anchor="mm")
def rain(d, box, n=130):
    x0, y0, x1, y1 = box
    for _ in range(n):
        x, y = random.uniform(x0, x1), random.uniform(y0, y1)
        ln = random.uniform(14, 42)
        d.line([(x, y), (x-4, y+ln)], fill=(150, 190, 235), width=2)
def figure(d, cx, cy, s=1.0, shirt=(215, 140, 30), smile=False):
    # stylized Aarav: head/hair/torso/arms
    d.ellipse([cx-52*s, cy-150*s, cx+52*s, cy-46*s], fill=(185, 128, 92))
    d.pieslice([cx-56*s, cy-162*s, cx+56*s, cy-58*s], 180, 360, fill=(18, 15, 15))
    for ex in (-20, 20):
        d.ellipse([cx+ex*s-6*s, cy-108*s, cx+ex*s+6*s, cy-96*s], fill=(10, 10, 12))
    if smile: d.arc([cx-24*s, cy-92*s, cx+24*s, cy-58*s], 15, 165, fill=(60, 25, 20), width=max(2, int(4*s)))
    else: d.ellipse([cx-9*s, cy-78*s, cx+9*s, cy-60*s], fill=(70, 30, 25))
    d.rounded_rectangle([cx-78*s, cy-42*s, cx+78*s, cy+150*s], 34*s, fill=shirt)
    d.line([(cx-72*s, cy), (cx-118*s, cy+120*s)], fill=shirt, width=int(34*s))
    d.line([(cx+72*s, cy), (cx+118*s, cy+120*s)], fill=shirt, width=int(34*s))

# ---------- FRAME 60: room wide ----------
img = Image.new("RGB", (W, H)); grad(img, (38, 52, 48), (14, 20, 22)); d = ImageDraw.Draw(img, "RGBA")
d.rectangle([0, 880, W, 1162], fill=(42, 46, 50))                       # floor
for i in range(8): d.line([(i*100, 880), (i*70-60, 1162)], fill=(24, 27, 30), width=3)
# rain window
d.rectangle([52, 150, 300, 540], fill=(10, 24, 52), outline=(90, 60, 35), width=14)
d.ellipse([205, 185, 262, 242], fill=(225, 238, 255))
rain(d, (62, 160, 290, 530), 170)
d.line([(176, 150), (176, 540)], fill=(70, 78, 85), width=8); d.line([(52, 345), (300, 345)], fill=(70, 78, 85), width=8)
# clock 12:00
d.ellipse([338, 150, 452, 264], fill=(235, 230, 215), outline=(20, 20, 22), width=10)
d.line([(395, 207), (395, 168)], fill=(15, 15, 18), width=7); d.line([(395, 207), (395, 160)], fill=(200, 40, 40), width=4)
d.text((395, 292), "12:00", font=font(30), fill=(255, 210, 120), anchor="mm")
# door 505 + peephole
d.rectangle([492, 190, 682, 900], fill=(96, 55, 30), outline=(55, 32, 18), width=8)
d.rectangle([522, 300, 652, 560], outline=(60, 36, 20), width=6)
d.rectangle([522, 610, 652, 850], outline=(60, 36, 20), width=6)
d.text((587, 248), "505", font=font(52), fill=(245, 235, 210), anchor="mm")
d.ellipse([572, 408, 602, 438], fill=(200, 205, 215), outline=(40, 40, 45), width=4)
d.ellipse([524, 628, 556, 660], fill=(205, 210, 220))
d.rectangle([492, 892, 682, 904], fill=(160, 205, 255))                 # light under door
# bed + blanket, almirah+mirror, table+phone
d.rectangle([30, 760, 330, 900], fill=(120, 118, 104)); d.rectangle([30, 820, 330, 900], fill=(140, 36, 42))
d.rounded_rectangle([48, 742, 168, 806], 18, fill=(225, 220, 205))
d.rectangle([338, 560, 462, 900], fill=(82, 96, 106), outline=(45, 55, 62), width=5)
d.rectangle([356, 600, 428, 820], fill=(150, 180, 200))
d.rectangle([300, 880, 470, 906], fill=(110, 70, 40))
d.rounded_rectangle([368, 812, 420, 886], 8, fill=(25, 90, 190), outline=(10, 10, 14), width=4)
d.text((394, 840), "ROHAN", font=font(15), fill=(255, 255, 255), anchor="mm")
# flicker bulb glow
glow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(glow)
gd.ellipse([250, -60, 470, 220], fill=(255, 200, 110, 95)); img.paste(Image.alpha_composite(img.convert("RGBA"), glow.filter(ImageFilter.GaussianBlur(45))).convert("RGB"), (0, 0)); d = ImageDraw.Draw(img, "RGBA")
d.line([(360, 0), (360, 74)], fill=(15, 15, 15), width=5); d.ellipse([338, 74, 382, 122], fill=(255, 220, 150))
figure(d, 392, 760, 0.92)
caption(d, "Teen hazaar me poora room?", "ROOM 505  •  preview frame 60  •  rain + flicker + clock 12")
img.save(os.path.join(OUT, "preview_0060_room_wide.png"))

# ---------- FRAME 480: peephole empty corridor ----------
img = Image.new("RGB", (W, H), (0, 0, 0)); d = ImageDraw.Draw(img, "RGBA")
cx, cy, R = W//2, 560, 338
d.ellipse([cx-R, cy-R, cx+R, cy+R], fill=(52, 66, 66))
# corridor perspective: far wall, floor, ceiling
d.rectangle([cx-150, cy-190, cx+150, cy+120], fill=(86, 100, 98))
d.polygon([(cx-R, cy+R), (cx-150, cy+120), (cx+150, cy+120), (cx+R, cy+R)], fill=(28, 38, 46))
d.polygon([(cx-R, cy-R), (cx-150, cy-190), (cx+150, cy-190), (cx+R, cy-R)], fill=(66, 72, 70))
for i, num in enumerate(["503", "504", "506"]):
    x = cx - 128 + i*92
    d.rectangle([x, cy-120, x+72, cy+118], fill=(58, 68, 78), outline=(30, 36, 42), width=4)
    d.text((x+36, cy-92), num, font=font(25), fill=(230, 230, 215), anchor="mm")
    d.ellipse([x+30, cy-38, x+42, cy-26], fill=(190, 198, 208))
# side doors (fisheye stretch)
d.polygon([(cx-R+18, cy-210), (cx-168, cy-150), (cx-168, cy+110), (cx-R+30, cy+250)], fill=(70, 48, 30))
d.polygon([(cx+R-18, cy-210), (cx+168, cy-150), (cx+168, cy+110), (cx+R-30, cy+250)], fill=(70, 48, 30))
d.text((cx-258, cy-70), "505", font=font(34), fill=(240, 230, 205), anchor="mm")
# flickering tube + wet reflection
d.rounded_rectangle([cx-120, cy-252, cx+120, cy-232], 9, fill=(215, 240, 255))
d.rectangle([cx-90, cy+150, cx+90, cy+168], fill=(140, 185, 225, 120))
for i in range(26):
    x = random.uniform(cx-260, cx+260); y = random.uniform(cy+140, cy+300)
    d.line([(x, y), (x+random.uniform(18, 60), y)], fill=(120, 165, 205, 110), width=3)
# fisheye rim / vignette rings
for r, a in [(R, 255), (R-14, 150), (R-34, 70)]:
    d.ellipse([cx-r, cy-r, cx+r, cy+r], outline=(0, 0, 0, a), width=26)
mask=Image.new("L",(W,H),0); ImageDraw.Draw(mask).ellipse([cx-R,cy-R,cx+R,cy+R],fill=255)
img.paste(Image.new("RGB",(W,H),(0,0,0)),(0,0),Image.eval(mask,lambda a:255-a)); d=ImageDraw.Draw(img,"RGBA")
d.ellipse([cx-R,cy-R,cx+R,cy+R],outline=(35,42,48),width=10)
d.text((cx, 108), "PEEPHOLE", font=font(30), fill=(170, 200, 225), anchor="mm")
caption(d, "Koi nahi hai... toh knock kisne kiya?", "preview frame 480  •  peephole fisheye, empty corridor")
img.save(os.path.join(OUT, "preview_0480_peephole.png"))

# ---------- FRAME 1180: doppelganger ----------
img = Image.new("RGB", (W, H)); grad(img, (26, 34, 40), (8, 12, 16)); d = ImageDraw.Draw(img, "RGBA")
d.rectangle([0, 900, W, 1162], fill=(34, 38, 42))
d.rectangle([36, 140, 330, 560], fill=(10, 24, 52), outline=(90, 60, 35), width=12); rain(d, (46, 150, 320, 550), 140)
# bed with Dusra Aarav seated, smiling at camera
d.rectangle([36, 800, 470, 950], fill=(112, 110, 98)); d.rectangle([36, 880, 470, 950], fill=(140, 36, 42))
figure(d, 250, 700, 1.05, smile=True)
d.line([(205, 850), (205, 960)], fill=(30, 34, 56), width=42); d.line([(300, 850), (300, 960)], fill=(30, 34, 56), width=42)
# mirror with steam text
d.rectangle([500, 250, 680, 760], fill=(128, 160, 182), outline=(70, 82, 92), width=8)
d.text((590, 420), "505 me\ndo log\nrehte hain", font=font(26), fill=(245, 250, 255), anchor="mm", align="center")
figure(d, 590, 660, 0.62, smile=True)
# note on floor
d.polygon([(120, 1010), (330, 985), (355, 1085), (145, 1115)], fill=(232, 226, 205))
d.text((238, 1048), "usko mat kholna\n- Rohan", font=font(20), fill=(25, 25, 45), anchor="mm", align="center")
# foreground: back of real Aarav head (phone POV)
d.ellipse([500, 900, 720, 1180], fill=(20, 16, 15))
d.ellipse([545, 985, 585, 1055], fill=(185, 128, 92))
d.rounded_rectangle([430, 760, 560, 1010], 16, fill=(12, 12, 16), outline=(90, 100, 115), width=5)
d.rectangle([444, 782, 546, 955], fill=(40, 70, 90)); figure(d, 495, 890, 0.34, smile=True)
d.ellipse([484, 962, 506, 984], outline=(220, 225, 235), width=3)
caption(d, "Dusra kaun?  —  Tum.", "preview frame 1180  •  doppelganger + mirror + note")
img.save(os.path.join(OUT, "preview_1180_doppelganger.png"))
print("preview frames written to", OUT)
