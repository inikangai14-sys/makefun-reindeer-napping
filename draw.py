#!/usr/bin/env python3
"""Wordless gag: a giant reindeer fast asleep on a snowy rooftop, harness
half on, while a tiny Santa taps his boot in the waiting sleigh.
Rendered with PIL at supersample, downscaled to 1024x1024. No text at all:
sleep is told with snore bubbles, never letters."""
import math
import random
from PIL import Image, ImageDraw, ImageFilter

S = 3                      # supersample factor
W = 1024 * S
img = Image.new("RGB", (W, W), (16, 24, 64))
d = ImageDraw.Draw(img, "RGBA")

def P(x, y):
    return (x * S, y * S)

def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))

# ---------- sky: smooth vertical gradient (anti-banding via dither) ----------
top, mid, low = (13, 20, 58), (38, 52, 110), (122, 84, 112)
rng = random.Random(20261220)
for y in range(W):
    t = y / W
    c = lerp(top, mid, t / 0.55) if t < 0.55 else lerp(mid, low, (t - 0.55) / 0.45)
    d.line([(0, y), (W, y)], fill=c)
# fine dither to break banding
px = img.load()
for _ in range(26000):
    x, y = rng.randrange(W), rng.randrange(W)
    r, g, b = px[x, y]
    n = rng.choice((-3, -2, 2, 3))
    px[x, y] = (max(0, r + n), max(0, g + n), max(0, b + n))

# stars
for _ in range(130):
    x, y = rng.uniform(10, 1010), rng.uniform(10, 520)
    r = rng.uniform(1.2, 3.2)
    a = rng.randint(90, 230)
    d.ellipse([P(x - r, y - r), P(x + r, y + r)], fill=(255, 246, 214, a))
for x, y in [(150, 120), (420, 80), (640, 170), (300, 250), (760, 70)]:
    for dx, dy, ln in [(0, -1, 16), (0, 1, 16), (-1, 0, 16), (1, 0, 16)]:
        d.line([P(x, y), P(x + dx * ln, y + dy * ln)], fill=(255, 240, 200, 200), width=3 * S)

# crescent moon + soft blurred glow, top right
_glow = Image.new("RGBA", (W, W), (0, 0, 0, 0))
ImageDraw.Draw(_glow).ellipse([P(872 - 120, 138 - 120), P(872 + 120, 138 + 120)],
                              fill=(255, 224, 150, 110))
img.paste(Image.alpha_composite(img.convert("RGBA"),
          _glow.filter(ImageFilter.GaussianBlur(46 * S))).convert("RGB"), (0, 0))
d = ImageDraw.Draw(img, "RGBA")
d.ellipse([P(872 - 58, 138 - 58), P(872 + 58, 138 + 58)], fill=(255, 233, 176))
d.ellipse([P(872 - 58 + 40, 138 - 58 - 16), P(872 + 58 + 40, 138 + 58 - 16)], fill=(27, 37, 88))

OUT = (43, 30, 44)          # warm dark outline
def poly(pts, fill, outline=OUT, w=6):
    d.polygon([P(x, y) for x, y in pts], fill=fill)
    if outline:
        d.line([P(x, y) for x, y in pts] + [P(*pts[0])], fill=outline,
               width=w * S, joint="curve")

def ell(cx, cy, rx, ry, fill, outline=OUT, w=6, rot=0):
    pts = []
    for i in range(72):
        a = 2 * math.pi * i / 72
        ex, ey = rx * math.cos(a), ry * math.sin(a)
        ca, sa = math.cos(math.radians(rot)), math.sin(math.radians(rot))
        pts.append((cx + ex * ca - ey * sa, cy + ex * sa + ey * ca))
    poly(pts, fill, outline, w)
    return pts

def curve(pts, fill, w=7):
    """Thick smooth stroke through control points (Catmull-Rom)."""
    pts = [pts[0]] + list(pts) + [pts[-1]]
    out = []
    for i in range(len(pts) - 3):
        p0, p1, p2, p3 = pts[i:i + 4]
        for j in range(24):
            t = j / 24
            out.append(tuple(
                0.5 * ((2 * p1[k]) + (-p0[k] + p2[k]) * t +
                       (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * t * t +
                       (-p0[k] + 3 * p1[k] - 3 * p2[k] + p3[k]) * t ** 3)
                for k in range(2)))
    out.append(pts[-2])
    d.line([P(x, y) for x, y in out], fill=fill, width=w * S, joint="curve")
    for x, y in (out[0], out[-1]):
        d.ellipse([P(x - w / 2, y - w / 2), P(x + w / 2, y + w / 2)], fill=fill)
    return out

def limb(pts, fill, w=44):
    curve(pts, OUT, w + 11)
    curve(pts, fill, w)

# ---------- distant rooftops ----------
for x0, y0, x1, y1, peak in [(-40, 700, 300, 1024, 560), (640, 720, 1080, 1024, 600)]:
    poly([(x0, y1), (x0, y0), ((x0 + x1) / 2, peak), (x1, y0), (x1, y1)],
         (34, 40, 82), outline=None)
    curve([(x0 + 6, y0 + 4), ((x0 + x1) / 2, peak + 4), (x1 - 6, y0 + 4)],
          (196, 214, 240), 13)
for x, y in [(90, 760), (180, 800), (930, 800), (1010, 750)]:
    d.rounded_rectangle([P(x, y), P(x + 34, y + 44)], radius=6 * S,
                        fill=(255, 196, 96), outline=OUT, width=4 * S)
    d.line([P(x + 17, y), P(x + 17, y + 44)], fill=OUT, width=3 * S)

# (no chimney: its smoke read as a second set of snore bubbles)

# ---------- main snowy rooftop (foreground stage) ----------
poly([(-20, 800), (240, 738), (560, 706), (820, 690), (1044, 716),
      (1044, 1044), (-20, 1044)], (238, 244, 252), outline=None)
curve([(-10, 798), (240, 738), (560, 706), (820, 690), (1034, 714)],
      (255, 255, 255), 16)
# soft blue shadow drifts on the snow
for cx, cy, rx, ry in [(300, 920, 330, 62), (820, 880, 260, 52), (560, 990, 420, 60)]:
    ell(cx, cy, rx, ry, (196, 216, 242, 120), outline=None)
for _ in range(90):
    x, y = rng.uniform(20, 1000), rng.uniform(740, 1000)
    d.ellipse([P(x, y), P(x + 4, y + 4)], fill=(255, 255, 255, 210))

# ---------- sleigh + tiny impatient Santa (right, waiting) ----------
# gift sack in the sleigh, behind Santa
ell(920, 568, 46, 64, (44, 122, 74), rot=10)
curve([(898, 512), (920, 494), (944, 514)], (32, 92, 54), 14)
ell(894, 530, 20, 20, (214, 58, 66))          # bauble peeking out
ell(950, 544, 17, 17, (246, 178, 62))
# Santa: small on purpose -- the scale contrast is the timing joke
ell(838, 612, 44, 52, (198, 40, 48))                       # coat
curve([(838, 566), (838, 656)], (250, 248, 244), 13)       # fur trim
poly([(800, 618), (876, 618), (876, 640), (800, 640)], (52, 38, 44))  # belt
d.rounded_rectangle([P(826, 620), P(850, 638)], radius=4 * S,
                    outline=(246, 190, 72), width=5 * S)
ell(838, 528, 36, 34, (250, 205, 168))                     # face
poly([(806, 540), (870, 540), (862, 606), (838, 626), (814, 606)],
     (250, 248, 244))                                      # beard
ell(838, 548, 13, 9, (244, 150, 138), outline=None)        # nose
for ex in (822, 854):                                      # flat, unimpressed eyes
    d.line([P(ex - 8, 524), P(ex + 8, 524)], fill=OUT, width=5 * S)
    d.line([P(ex - 9, 510), P(ex + 9, 516)], fill=(250, 248, 244), width=7 * S)
poly([(802, 508), (874, 508), (852, 452), (824, 452)], (198, 40, 48))  # hat
curve([(800, 506), (838, 496), (876, 506)], (250, 248, 244), 15)
curve([(852, 456), (892, 478), (896, 512)], (198, 40, 48), 17)
ell(896, 520, 15, 15, (250, 248, 244))
# arms crossed tight: a clear X over the coat, skin hands tucked in
limb([(800, 580), (856, 622)], (214, 52, 58), 27)
limb([(876, 580), (820, 622)], (186, 36, 46), 27)
ell(858, 623, 12, 12, (250, 205, 168))
ell(818, 623, 12, 12, (250, 205, 168))
# sleigh body in front of Santa's legs
poly([(706, 640), (730, 706), (790, 734), (918, 734), (962, 700),
      (968, 626), (924, 650), (760, 652), (716, 618)], (178, 34, 44))
curve([(716, 624), (800, 656), (924, 654), (966, 630)], (246, 190, 72), 11)
curve([(726, 700), (830, 730), (946, 706)], (140, 24, 36), 12)
ell(838, 694, 17, 17, (246, 190, 72))                      # medallion
# runners
curve([(690, 762), (800, 788), (950, 778), (986, 736)], (246, 190, 72), 11)
curve([(690, 762), (672, 724), (690, 700)], (246, 190, 72), 11)
for x in (760, 900):
    d.line([P(x, 726), P(x, 776)], fill=(246, 190, 72), width=9 * S)
# tapping boot kicked up over the front rail + bold motion arcs
limb([(816, 654), (764, 632), (738, 606)], (52, 38, 44), 23)
poly([(700, 582), (750, 590), (746, 622), (696, 614), (694, 598)], (36, 28, 36))
for r in (34, 56):
    d.arc([P(716 - r, 606 - r), P(716 + r, 606 + r)], start=100, end=215,
          fill=(255, 214, 120), width=7 * S)

# ---------- slack reins: sagging loops from harness to sleigh ----------
curve([(540, 624), (618, 742), (700, 756), (730, 662)], OUT, 17)
curve([(540, 624), (618, 742), (700, 756), (730, 662)], (150, 52, 44), 10)
curve([(528, 656), (600, 792), (694, 800), (724, 692)], OUT, 14)
curve([(528, 656), (600, 792), (694, 800), (724, 692)], (124, 42, 38), 8)

# ---------- gift sack pillow under the head ----------
ell(196, 692, 128, 76, (178, 40, 52), rot=-6)
ell(150, 640, 40, 34, (246, 178, 62))          # present spilling out
poly([(118, 640), (182, 640), (182, 654), (118, 654)], (178, 40, 52), outline=None)
ell(262, 646, 30, 30, (64, 150, 96))
curve([(110, 716), (200, 744), (292, 714)], (140, 28, 40), 12)

BROWN, DARK, CREAM = (146, 94, 56), (104, 64, 38), (240, 214, 178)

# far legs sprawled on the snow
limb([(560, 726), (626, 776), (684, 780)], DARK, 46)       # hind leg kicked out
poly([(672, 758), (720, 762), (718, 796), (674, 796)], (58, 40, 36))
limb([(330, 742), (240, 788), (140, 792)], DARK, 42)       # front leg stretched
poly([(96, 772), (148, 772), (148, 806), (98, 806)], (58, 40, 36))

# ---------- giant body, sprawled on its side ----------
ell(428, 648, 268, 148, BROWN, rot=-7)
ell(452, 700, 210, 96, CREAM, rot=-7)                       # belly
for cx, cy, r in [(560, 566, 26), (618, 606, 20), (520, 540, 16)]:  # spots
    ell(cx, cy, r, r * 0.72, (196, 150, 104, 170), outline=None, rot=-10)
poly([(664, 548), (706, 574), (668, 600), (646, 574)], CREAM)  # small tail flag

# near hind leg, bent, hoof up in the air
limb([(566, 700), (640, 690), (676, 626)], BROWN, 52)
poly([(652, 588), (700, 596), (696, 634), (650, 630)], (58, 40, 36))

# ---------- harness: half on ----------
# fitted chest strap with bells
poly([(318, 540), (372, 528), (452, 740), (392, 756)], (198, 40, 48))
poly([(330, 544), (358, 538), (434, 738), (406, 746)], (226, 70, 66), outline=None)
for bx, by in [(352, 592), (378, 648), (402, 702)]:
    ell(bx, by, 19, 19, (250, 196, 76))
    d.line([P(bx - 10, by + 8), P(bx + 10, by + 8)], fill=OUT, width=4 * S)
# the other strap: undone, hanging open in a narrow U, buckle swinging free
curve([(468, 574), (552, 636), (578, 738), (528, 806)], OUT, 31)
curve([(468, 574), (552, 636), (578, 738), (528, 806)], (198, 40, 48), 21)
for bx, by in [(560, 682), (572, 744)]:
    ell(bx, by, 17, 17, (250, 196, 76))
    d.line([P(bx - 9, by + 7), P(bx + 9, by + 7)], fill=OUT, width=4 * S)
d.rounded_rectangle([P(502, 792), P(550, 830)], radius=8 * S,
                    outline=(246, 190, 72), width=8 * S)   # open buckle, mid-swing
# motion ticks: the loose strap is still swinging
for x0, y0, x1, y1 in [(592, 760, 622, 748), (588, 800, 620, 800)]:
    d.line([P(x0, y0), P(x1, y1)], fill=(255, 214, 120), width=6 * S)

# red loop still caught around the raised hind hoof
d.ellipse([P(638, 578), P(714, 650)], outline=(198, 40, 48), width=12 * S)
ell(712, 642, 14, 14, (250, 196, 76))
d.line([P(705, 649), P(719, 649)], fill=OUT, width=4 * S)

# near front leg draped over the gift sack, hugging its pillow
limb([(366, 712), (292, 756), (224, 744)], BROWN, 46)
poly([(182, 722), (230, 720), (232, 756), (184, 758)], (58, 40, 36))

# ---------- head resting on the sack ----------
# far antler (behind head)
curve([(268, 478), (330, 396), (392, 340)], (196, 156, 106), 20)
curve([(336, 392), (392, 388), (424, 352)], (196, 156, 106), 14)
curve([(372, 360), (420, 330), (452, 292)], (196, 156, 106), 13)
ell(452, 290, 13, 13, (250, 248, 244))                      # snow cap on tip
# skull + muzzle
ell(226, 574, 128, 104, BROWN, rot=-12)
# flopped ear over the skull, pink inner showing
ell(318, 556, 56, 28, DARK, rot=42)
ell(318, 558, 34, 15, (232, 170, 150), outline=None, rot=42)
ell(140, 622, 84, 60, CREAM, rot=-10)
ell(84, 606, 30, 26, (206, 62, 62))                         # nose
ell(74, 596, 10, 7, (255, 180, 170), outline=None)
# tongue lolling out
poly([(120, 668), (164, 662), (168, 700), (150, 722), (126, 706)], (244, 130, 148))
curve([(146, 676), (148, 704)], (214, 96, 118), 5)
# closed eye: one blissful curve + lashes
d.arc([P(196, 536), P(268, 596)], start=15, end=165, fill=OUT, width=9 * S)
for lx, ly in [(208, 578), (232, 588), (256, 578)]:
    d.line([P(lx, ly), P(lx - 4, ly + 15)], fill=OUT, width=6 * S)
ell(196, 622, 26, 17, (244, 160, 140, 150), outline=None)  # cheek blush
curve([(150, 656), (186, 668), (216, 656)], OUT, 6)        # sleepy smile
# near antler, tangled in a string of lights
curve([(240, 486), (262, 392), (300, 306), (352, 248)], (214, 172, 118), 22)
curve([(268, 386), (322, 368), (356, 322)], (214, 172, 118), 15)
curve([(300, 308), (356, 296), (388, 254)], (214, 172, 118), 14)
curve([(252, 430), (206, 402), (188, 356)], (214, 172, 118), 14)
curve([(232, 452), (300, 420), (330, 356), (316, 300), (356, 262)],
      (40, 90, 60), 6)                                      # the wire
for bx, by, c in [(268, 432, (255, 92, 92)), (318, 388, (255, 206, 92)),
                  (330, 330, (110, 220, 160)), (340, 282, (120, 190, 255))]:
    d.ellipse([P(bx - 26, by - 26), P(bx + 26, by + 26)], fill=c + (70,))
    ell(bx, by, 13, 16, c)
    ell(bx - 4, by - 5, 4, 5, (255, 255, 255), outline=None)
ell(356, 244, 14, 14, (250, 248, 244))                      # snow on antler tip

# ---------- snore bubbles rising from the nose (no letters, ever) ----------
for cx, cy, r in [(66, 540, 15), (52, 482, 21), (66, 408, 29), (104, 322, 39)]:
    d.ellipse([P(cx - r, cy - r), P(cx + r, cy + r)],
              fill=(200, 226, 255, 70), outline=(235, 246, 255), width=5 * S)
    d.arc([P(cx - r * 0.62, cy - r * 0.62), P(cx + r * 0.62, cy + r * 0.62)],
          start=120, end=215, fill=(255, 255, 255), width=5 * S)

# ---------- foreground reins + boot arcs (drawn last so they read) ----------
curve([(452, 748), (592, 836), (706, 788), (734, 684)], OUT, 18)
curve([(452, 748), (592, 836), (706, 788), (734, 684)], (150, 52, 44), 11)
curve([(470, 772), (596, 862), (700, 820), (728, 716)], OUT, 14)
curve([(470, 772), (596, 862), (700, 820), (728, 716)], (124, 42, 38), 8)
for r in (36, 58):   # Santa's boot is still tapping
    d.arc([P(712 - r, 602 - r), P(712 + r, 602 + r)], start=95, end=220,
          fill=(255, 214, 120), width=7 * S)
curve([(84, 706), (150, 736), (224, 730)], (246, 190, 72), 10)  # sack tie

# ---------- foreground: the snoozed alarm clock + spilled presents ----------
# twin-bell alarm clock on the snow, hands near midnight, one bell drooping
ell(322, 912, 56, 56, (250, 246, 236))
d.ellipse([P(322 - 56, 912 - 56), P(322 + 56, 912 + 56)],
          outline=(198, 40, 48), width=13 * S)
for a in range(0, 360, 30):
    x0 = 322 + 40 * math.cos(math.radians(a)); y0 = 912 + 40 * math.sin(math.radians(a))
    x1 = 322 + 47 * math.cos(math.radians(a)); y1 = 912 + 47 * math.sin(math.radians(a))
    d.line([P(x0, y0), P(x1, y1)], fill=OUT, width=4 * S)
d.line([P(322, 912), P(322, 876)], fill=OUT, width=7 * S)          # minute hand up
d.line([P(322, 912), P(348, 896)], fill=OUT, width=7 * S)          # hour hand near 12
ell(322, 912, 7, 7, (198, 40, 48), outline=None)
curve([(288, 866), (268, 838)], OUT, 8)
ell(262, 830, 24, 17, (250, 196, 76), rot=-32)                     # bell, still up
curve([(356, 866), (384, 856)], OUT, 8)
ell(396, 858, 24, 17, (250, 196, 76), rot=58)                      # bell drooping
for x0, x1 in [(292, 282), (352, 362)]:
    d.line([P(x0, 962), P(x1, 986)], fill=OUT, width=8 * S)
# presents spilled in the snow, bottom right
for x, y, s, c, rc in [(806, 918, 74, (64, 150, 96), (246, 178, 62)),
                       (896, 946, 58, (214, 58, 66), (250, 248, 244)),
                       (742, 962, 48, (84, 120, 200), (255, 214, 120))]:
    d.rounded_rectangle([P(x, y), P(x + s, y + s * 0.82)], radius=8 * S,
                        fill=c, outline=OUT, width=5 * S)
    d.line([P(x + s / 2, y), P(x + s / 2, y + s * 0.82)], fill=rc, width=9 * S)
    d.line([P(x, y + s * 0.3), P(x + s, y + s * 0.3)], fill=rc, width=7 * S)
    ell(x + s / 2 - 13, y - 8, 13, 9, rc, rot=-24)
    ell(x + s / 2 + 13, y - 8, 13, 9, rc, rot=24)
# candy cane stuck in the snow, bottom left
curve([(118, 986), (118, 918), (118, 884), (146, 866), (170, 884), (166, 912)],
      OUT, 27)
curve([(118, 986), (118, 918), (118, 884), (146, 866), (170, 884), (166, 912)],
      (250, 248, 244), 18)
for cy in (896, 932, 968):
    d.line([P(108, cy + 10), P(128, cy - 10)], fill=(214, 58, 66), width=10 * S)

# warm vignette glow low in frame
glow = Image.new("RGBA", (W, W), (0, 0, 0, 0))
gd = ImageDraw.Draw(glow)
gd.ellipse([P(-260, 560), P(760, 1180)], fill=(255, 170, 90, 46))
glow = glow.filter(ImageFilter.GaussianBlur(90 * S))
img = Image.alpha_composite(img.convert("RGBA"), glow).convert("RGB")

img = img.resize((1024, 1024), Image.LANCZOS)
img.save("entry.png", optimize=True)
img.resize((300, 300), Image.LANCZOS).save("preview-300.png")
print("rendered entry.png + preview-300.png")
