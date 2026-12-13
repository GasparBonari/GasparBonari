"""The room after hours, drawn as a 480×64 strip; room.py puts it on the floor of the card.

The cat sleeps on the sill of a rainy night window, the desk lamp still lights a stack of books and a
mug, and the surfboard, snowboard, suitcase, a small TV and a plant stand for life away from the keyboard.
"""

import importlib.util
import math
from pathlib import Path
import random

from PIL import Image, ImageChops, ImageDraw

import header_scene as S    # the banner's window colours, wood and mug

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("rainy_options", HERE / "generate-rainy-options.py")
O = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(O)
D = O.D
rgb, colors, cyc, mix, paint = D.rgb, D.colors, D.cyc, O.mix, O.paint

W, H = 480, 64                    # logical pixels
FLOOR = 58
K = (30, 30, 44)

rng = random.Random(7)
RAIN = [(rng.randrange(74), rng.random(), rng.randrange(3, 6), rng.randrange(1, 4)) for _ in range(16)]

SLEEPING_CAT = """
..K..K..............
.KpKKpK.KKKKKKK.....
KmmmmmKKmmsmmsmKK...
KLmmmmmmmmmmmmmmmK..
KmKKmmmmmsmmmmsmmmK.
KmmmmwwmmmmmmmmmmmK.
.KwwwwmmmmmmmmmmmdK.
..KKKwwmmmmmmmmmdKK.
....KKddddddddddKmmK
......KKKKKKKKKKmmK.
...............KKK..
"""
Z = """
zzz
.z.
zzz
"""
CONTROLLER = """
..KKKKKKKKKKK..
.KhhhhhhhhhhhK.
KggdggggggggYgK
KgdddgSgSggBgRK
KggdggggggggGgK
KgggKKKKKKKgggK
.KggK.....KggK.
..KK.......KK..
"""


def room(theme, phase):
    """Wall, skirting and floor, and the window: night sky over the lit city, rain, a deep sill."""
    base, glow, _, muted, edge, _, accent = colors("window", theme)
    n = S.NIGHT[theme]
    image = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(image)
    floor = mix(glow, base, .45) if theme == "dark" else mix(glow, edge, .35)
    d.rectangle((0, 0, W, FLOOR), fill=glow)
    d.rectangle((0, FLOOR, W, H), fill=floor)
    d.rectangle((0, FLOOR - 2, W, FLOOR - 1), fill=mix(glow, edge, .55))       # skirting board
    d.line((0, FLOOR, W, FLOOR), fill=mix(floor, (0, 0, 0), .3))
    for x in range(6, W, 18):                                                # floorboards, every 18px
        d.line((x, FLOOR + 3, x + 5, FLOOR + 3), fill=mix(floor, edge, .6))

    frame_lo, frame, frame_hi = n["frame"]
    d.rectangle((13, 6, 95, 43), fill=frame_lo)
    d.rectangle((14, 7, 94, 42), fill=frame)
    d.line((14, 7, 94, 7), fill=frame_hi)
    gx0, gy0, gx1, gy1 = 17, 10, 91, 39
    top, bottom = n["sky"]
    for y in range(gy0, gy1 + 1):
        d.line((gx0, y, gx1, y), fill=mix(top, bottom, (y - gy0) / (gy1 - gy0)))
    far, near = n["city"]
    for i, (x, y, w) in enumerate(((18, 29, 9), (27, 26, 10), (37, 21, 8), (45, 28, 11), (56, 23, 9),
                                   (65, 30, 8), (73, 19, 10), (83, 27, 8))):
        d.rectangle((x - 2, y - 3, x + w - 3, gy1), fill=far)
        d.rectangle((x, y, min(gx1, x + w), gy1), fill=near)
        for row, wy in enumerate(range(y + 2, gy1 - 1, 3)):
            for col, wx in enumerate(range(x + 2, min(gx1, x + w) - 1, 3)):
                seed = (i * 7 + row * 3 + col * 5) % 9
                if seed < 3 and (seed or cyc(phase * 2 + i * .17) > .4):
                    d.point((wx, wy), fill=n["lit"])
    for bx, offset, length, speed in RAIN:
        p = (phase * speed + offset) % 1
        x = gx0 + (bx + 20 - int(p * 20)) % (gx1 - gx0)
        y = gy0 + int(p * (gy1 - gy0 + length)) - length
        tint = mix(n["rain"], top, .4 - .3 * math.sin(math.pi * p))
        for k in range(length):
            if gy0 <= y + k <= gy1 and gx0 <= x - k // 3 <= gx1:
                d.point((x - k // 3, y + k), fill=tint)
    for mx in (53,):
        d.rectangle((mx, gy0, mx + 1, gy1), fill=frame)
    d.rectangle((gx0, 24, gx1, 25), fill=frame)
    d.line((gx0, 24, gx1, 24), fill=frame_hi)
    d.rectangle((10, 43, 98, 45), fill=frame)                                 # the sill the cat sleeps on
    d.line((10, 43, 98, 43), fill=frame_hi)
    d.line((11, 46, 97, 46), fill=frame_lo)
    return image, d


def sleeping_cat(d, x, y, phase, theme):
    pal = {"K": K, "d": (62, 70, 96), "m": (104, 116, 146), "L": (146, 160, 188), "s": (74, 82, 110),
           "w": (214, 220, 230), "p": (236, 160, 160)}
    breathe = int(cyc(phase, 2) > .5)
    paint(d, SLEEPING_CAT, x, y + 1 - breathe, pal) if breathe else paint(d, SLEEPING_CAT, x, y, pal)
    if breathe:  # the back rises a pixel, the base stays on the sill
        d.line((x + 4, y + 10, x + 17, y + 10), fill=K)
    zc = (200, 214, 230) if theme == "dark" else (96, 112, 140)
    for i in range(2):
        p = (phase * 2 + i * .5) % 1
        if p < .85:
            paint(d, Z, x - 2 - round(p * 3) + i, y - 4 - round(p * 10), {"z": mix(zc, colors("window", theme)[1], p)})


def desk(d, theme, phase):
    """The wooden desk: the lamp still on, a stack of books and a mug. Returns the lamp's opening."""
    wood, wood_hi, wood_lo, wood_dk = S.WOOD[theme]
    d.rectangle((118, 40, 226, 41), fill=wood_hi)
    d.line((118, 40, 226, 40), fill=mix(wood_hi, (255, 255, 255), .2))
    d.rectangle((117, 42, 227, 44), fill=wood)
    d.line((117, 44, 227, 44), fill=wood_lo)
    for x in (121, 220):
        d.rectangle((x, 45, x + 3, FLOOR - 1), fill=wood_lo)
        d.line((x, 45, x, FLOOR - 1), fill=wood)
    # A black lamp, its shade tipped down over the books.
    k, k_hi = (34, 34, 44), (84, 86, 104)
    d.rectangle((124, 38, 133, 39), fill=k)
    d.line((125, 38, 132, 38), fill=k_hi)
    d.line((128, 38, 126, 27), fill=k, width=2)
    d.line((126, 27, 137, 19), fill=k, width=2)
    d.line((127, 37, 125, 28), fill=k_hi)
    d.polygon(((134, 18), (139, 15), (145, 17), (150, 23), (143, 26)), fill=k)
    d.line(((135, 17), (139, 15), (144, 17)), fill=k_hi)
    bulb = mix((255, 214, 120), (255, 244, 200), cyc(phase, 3))
    d.line((143, 26, 150, 23), fill=bulb, width=2)
    # Three books, stacked crooked.
    for x0, x1, y, color in ((150, 172, 37, (60, 96, 150)), (152, 170, 34, (64, 128, 104)),
                             (149, 168, 31, (176, 76, 70))):
        d.rectangle((x0, y, x1, y + 2), fill=color)
        d.line((x0, y, x1, y), fill=mix(color, (255, 255, 255), .3))
        d.line((x1 - 1, y + 1, x1, y + 1), fill=(236, 228, 206))           # pages
    paint(d, S.MUG, 196, 32, {"K": (70, 36, 30), "c": (92, 58, 40), "M": O.MUG, "L": O.MUG_L, "m": O.MUG_D})
    return (143, 26), (150, 23)


def chair(d):
    """Side view of the empty office chair, pushed back from the desk."""
    c, l = O.CHAIR, O.CHAIR_L
    d.rounded_rectangle((247, 27, 252, 44), radius=2, fill=c, outline=K)   # backrest
    d.line((249, 29, 249, 41), fill=l)
    d.rectangle((234, 43, 252, 46), fill=c, outline=K)                     # seat
    d.line((235, 44, 250, 44), fill=l)
    d.rectangle((242, 47, 244, 53), fill=K)                                # post
    d.line((233, 54, 253, 54), fill=K)                                     # base
    for x in (233, 243, 253):
        d.rectangle((x - 1, 55, x + 1, 56), fill=K)                        # wheels


def shortboard(d, cx, floor):
    """An upright shortboard against the wall: pointed nose, widest just above
    the middle, squash tail with a traction pad, wooden stringer, fin and leash."""
    length, half_max = 44, 5
    deck, shade, shine = (242, 236, 218), (204, 196, 176), (255, 252, 242)
    stringer, nose = (190, 150, 104), (54, 158, 150)
    pad, groove = (52, 56, 70), (88, 94, 112)
    top = floor - length - 1
    halves = []
    for i in range(length):
        t = i / (length - 1)
        w = (t / .42) ** .6 if t < .42 else 1 - ((t - .42) / .58) ** 2 * .4
        halves.append(max(0, round(half_max * w)))
    for i, h in enumerate(halves):
        y = top + i
        if h == 0:
            d.point((cx, y), fill=K)
            continue
        left, right = cx - h, cx + h
        fill = deck
        if 1 <= i <= 8:                                   # sprayed nose
            fill = mix(deck, nose, .85 - i * .07)
        d.line((left, y, right, y), fill=fill)
        if i >= length - 7:                               # traction pad
            d.line((left + 1, y, right - 1, y), fill=groove if i % 2 else pad)
        else:
            d.point((left + 1, y), fill=mix(fill, shine, .7))
            d.point((right - 1, y), fill=mix(fill, shade, .8))
            if i > 1:
                d.point((cx, y), fill=stringer)
        d.point((left, y), fill=K)
        d.point((right, y), fill=K)
        if i and halves[i - 1] < h - 1:                   # keep the outline closed near the nose
            d.line((cx - h, y, cx - halves[i - 1] - 1, y), fill=K)
            d.line((cx + halves[i - 1] + 1, y, cx + h, y), fill=K)
    tail_y, tail_h = top + length, halves[-1]
    d.line((cx - tail_h, tail_y, cx + tail_h, tail_y), fill=K)       # squash tail
    d.line((cx - tail_h + 1, tail_y - 7, cx + tail_h - 1, tail_y - 7), fill=K)  # kick
    # Side fin peeking out by the tail, and the leash coiled on the floor.
    fy = tail_y - 6
    fr = cx + halves[-6]
    d.polygon(((fr + 1, fy), (fr + 3, fy + 3), (fr + 1, fy + 3)), fill=(44, 50, 66), outline=K)
    cord = (40, 44, 58)
    for x, y in ((cx + 1, tail_y + 1), (cx + 3, floor), (cx + 4, floor), (cx + 5, floor - 1),
                 (cx + 6, floor - 1), (cx + 7, floor), (cx + 8, floor), (cx + 9, floor - 1)):
        d.point((x, y), fill=cord)


def snowboard(d, cx, floor):
    """Upright twin-tip snowboard: rounded tips, slight waist, metal edges,
    a mountain-and-chevron graphic and two bindings with straps."""
    length, half_max = 40, 5
    deck, deck_dark, edge = (44, 50, 84), (34, 38, 66), (150, 158, 178)
    orange, snow = (238, 142, 72), (240, 244, 250)
    plate, strap = (22, 22, 28), (64, 170, 160)
    top = floor - length - 1
    halves = []
    for i in range(length):
        t = i / (length - 1)
        e = min(t, 1 - t)
        if e < .1:
            w = math.sqrt(max(0, 1 - ((.1 - e) / .1) ** 2))
        else:
            w = 1 - .2 * math.sin(math.pi * (t - .1) / .8)
        halves.append(max(1, round(half_max * w)))
    for i, h in enumerate(halves):
        y = top + i
        left, right = cx - h, cx + h
        d.line((left, y, right, y), fill=deck if i % 6 else deck_dark)
        d.point((left + 1, y), fill=edge)
        d.point((right - 1, y), fill=mix(edge, deck, .5))
        d.point((left, y), fill=K)
        d.point((right, y), fill=K)
        if i and halves[i - 1] < h:
            d.line((cx - h, y, cx - halves[i - 1], y), fill=K)
            d.line((cx + halves[i - 1], y, cx + h, y), fill=K)
    d.line((cx - halves[0], top, cx + halves[0], top), fill=K)
    d.line((cx - halves[-1], top + length - 1, cx + halves[-1], top + length - 1), fill=K)
    # Graphic: a little snowy peak near the nose and chevrons between the bindings.
    d.polygon(((cx - 3, top + 9), (cx, top + 5), (cx + 3, top + 9)), fill=orange)
    d.polygon(((cx - 1, top + 6), (cx, top + 5), (cx + 1, top + 6)), fill=snow)
    for y in (top + 17, top + 20, top + 23):
        for dx in range(-2, 3):
            d.point((cx + dx, y + abs(dx)), fill=orange)
    # Bindings: dark base plate with two teal straps.
    for y in (top + 11, top + 26):
        d.rectangle((cx - 4, y, cx + 4, y + 4), fill=plate)
        d.line((cx - 4, y + 1, cx + 4, y + 1), fill=strap)
        d.line((cx - 4, y + 3, cx + 4, y + 3), fill=mix(strap, plate, .3))
        d.point((cx + 4, y + 2), fill=(90, 90, 100))  # buckle


def boards(image, d, theme):
    shortboard(d, 298, FLOOR - 1)
    snowboard(d, 316, FLOOR - 1)


def poster(d, theme):
    """Small framed travel poster above the suitcase: sun, snowy peak and sea."""
    ox = 337
    wood, wood_hi, wood_lo, _ = S.WOOD[theme]
    d.rectangle((ox - 1, 9, ox + 27, 29), fill=wood_lo)
    d.rectangle((ox, 10, ox + 26, 28), fill=wood)
    d.line((ox, 10, ox + 26, 10), fill=wood_hi)
    d.rectangle((ox + 2, 12, ox + 24, 26), fill=(250, 214, 168))
    d.ellipse((ox + 16, 13, ox + 21, 18), fill=(244, 150, 90))
    d.polygon(((ox + 2, 23), (ox + 10, 15), (ox + 18, 23)), fill=(96, 112, 150))
    d.polygon(((ox + 8, 17), (ox + 10, 15), (ox + 12, 17)), fill=(246, 248, 252))
    d.rectangle((ox + 2, 23, ox + 24, 26), fill=(64, 150, 170))
    d.line((ox + 4, 24, ox + 8, 24), fill=(200, 236, 240))
    d.line((ox + 14, 25, ox + 19, 25), fill=(200, 236, 240))


def suitcase(d):
    body, dark, light = (170, 110, 70), (120, 74, 48), (206, 150, 104)
    d.rectangle((345, 37, 349, 39), outline=K)  # handle
    d.rounded_rectangle((338, 40, 362, FLOOR - 2), radius=3, fill=body, outline=K)
    for x in (344, 350, 356):
        d.line((x, 42, x, FLOOR - 4), fill=dark)
    d.line((340, 41, 360, 41), fill=light)
    # Stickers: a little plane and a round one.
    d.rectangle((340, 45, 345, 49), fill=(236, 240, 246))
    for x, y in ((341, 47), (342, 47), (343, 47), (344, 47), (342, 46), (342, 48), (343, 46)):
        d.point((x, y), fill=(70, 140, 200))
    d.ellipse((353, 49, 358, 54), fill=(240, 196, 80), outline=(160, 110, 30))
    for x in (341, 359):
        d.rectangle((x, FLOOR - 1, x + 1, FLOOR), fill=K)


def tv(image, d, theme, phase):
    """Low cabinet with a console, a small CRT playing a platformer, and a
    gamepad on the floor wired to the console."""
    base, glow, _, _, edge, _, accent = colors("window", theme)
    wood, wood_dark, wood_light = mix(glow, edge, .65), mix(glow, edge, .9), mix(glow, edge, .35)
    # Cabinet with an open shelf holding the console.
    d.rectangle((382, 46, 448, FLOOR - 2), fill=wood, outline=K)
    d.line((383, 47, 447, 47), fill=wood_light)
    d.rectangle((386, 50, 414, FLOOR - 5), fill=wood_dark)               # open shelf
    d.rectangle((390, 51, 410, FLOOR - 6), fill=(50, 50, 62), outline=K)  # console
    d.line((391, 52, 409, 52), fill=(86, 86, 102))
    d.point((407, 53), fill=mix((40, 60, 50), (120, 255, 170), cyc(phase, 2)))
    d.line((418, 50, 418, FLOOR - 5), fill=K)                            # door
    d.rectangle((417, 49, 444, FLOOR - 4), outline=K)
    d.line((421, 53, 422, 53), fill=wood_light)
    for x in (385, 445):
        d.line((x, FLOOR - 1, x, FLOOR), fill=K)

    # CRT: rounded body, bezel, side grille and knobs, rabbit ears.
    antenna = (118, 122, 138)
    d.line((414, 22, 407, 14), fill=antenna)
    d.line((416, 22, 423, 13), fill=antenna)
    d.point((406, 13), fill=(150, 156, 170))
    d.point((424, 12), fill=(150, 156, 170))
    d.rounded_rectangle((392, 21, 438, 45), radius=3, fill=(88, 84, 100), outline=K)
    d.line((394, 22, 436, 22), fill=(124, 120, 138))
    d.rounded_rectangle((394, 24, 428, 43), radius=3, fill=(36, 34, 44))   # bezel
    sx0, sy0, sx1, sy1 = 396, 26, 426, 41                                   # screen
    for y in range(sy0, sy1 + 1):                                           # sky
        d.line((sx0, y, sx1, y), fill=mix((22, 30, 66), (54, 84, 150), (y - sy0) / (sy1 - sy0)))
    t = phase * 2 % 1
    for cx, cy in ((400, 29), (416, 28)):                                   # clouds
        x = sx0 + (cx - sx0 - round(phase * 30)) % 31
        d.line((x, cy, min(sx1, x + 3), cy), fill=(200, 214, 240))
        if x + 1 <= sx1:
            d.point((x + 1, cy - 1), fill=(200, 214, 240))
    for i in range(0, 34, 1):                                               # hills
        x = sx0 + (i - round(phase * 15)) % 31
        hgt = 2 + round(1.5 + 1.5 * math.sin(i / 5))
        d.line((x, sy1 - 3 - hgt, x, sy1 - 3), fill=(40, 96, 98))
    d.line((sx0, sy1 - 2, sx1, sy1 - 2), fill=(108, 206, 110))              # grass
    d.rectangle((sx0, sy1 - 1, sx1, sy1), fill=(126, 84, 56))               # dirt
    for i in range(0, 31, 4):
        x = sx0 + (i - round(phase * 62)) % 31
        d.point((x, sy1), fill=(98, 62, 40))
    bx = sx1 - round(t * 34) + 2                                            # brick
    if sx0 <= bx <= sx1 - 2:
        d.rectangle((bx, sy1 - 5, bx + 2, sy1 - 3), fill=(222, 112, 72))
        d.point((bx + 1, sy1 - 4), fill=(150, 64, 40))
    jump = max(0, math.sin(math.pi * min(1, max(0, (t - .62) / .26))))
    px, py = 402, sy1 - 6 - round(jump * 5)                                 # hero
    d.line((px, py, px + 2, py), fill=(232, 72, 72))                        # cap
    d.point((px + 1, py + 1), fill=(244, 196, 140))
    d.line((px, py + 2, px + 2, py + 2), fill=(70, 120, 220))
    d.point((px + (int(t * 16) % 2) * 2, py + 3), fill=(40, 40, 60))        # running feet
    for y in range(sy0, sy1 + 1, 2):                                        # scanlines
        for x in range(sx0, sx1 + 1):
            r, g, b, a = image.getpixel((x, y))
            image.putpixel((x, y), (round(r * .9), round(g * .9), round(b * .9), a))
    d.line((sx0 + 1, sy0 + 1, sx0 + 3, sy0 + 1), fill=(150, 170, 210))     # glare
    d.point((sx0 + 1, sy0 + 2), fill=(150, 170, 210))
    for y in range(26, 34, 2):                                              # speaker grille
        d.line((431, y, 435, y), fill=(60, 58, 72))
    d.ellipse((431, 35, 434, 38), fill=(58, 56, 70), outline=K)             # knobs
    d.ellipse((431, 39, 434, 42), fill=(58, 56, 70), outline=K)
    d.point((436, 43), fill=mix((80, 30, 30), (255, 80, 80), .6 + .4 * cyc(phase, 4)))

    # Gamepad on the floor, cable running back to the console.
    cord = (36, 36, 48)
    d.line((449, FLOOR - 1, 455, FLOOR - 1), fill=cord)
    d.line((446, FLOOR - 4, 449, FLOOR - 1), fill=cord)
    paint(d, CONTROLLER, 455, FLOOR - 8, {"K": K, "h": (226, 230, 240), "g": (196, 200, 214),
                                          "d": (54, 56, 70), "S": (84, 86, 100),
                                          "Y": (240, 200, 70), "B": (80, 140, 230),
                                          "R": (232, 90, 90), "G": (90, 190, 110)})


def plant_stand(d, theme, x):
    """A potted plant with broad leaves on a little wooden stand, at the far right."""
    wood, wood_hi, wood_lo, _ = S.WOOD[theme]
    top = FLOOR - 14
    d.rectangle((x, top, x + 13, top + 1), fill=wood_hi)
    d.rectangle((x, top + 2, x + 13, top + 2), fill=wood_lo)
    for lx in (x + 1, x + 11):
        d.rectangle((lx, top + 3, lx + 1, FLOOR - 1), fill=wood_lo)
    d.line((x + 2, top + 9, x + 11, top + 9), fill=wood_lo)
    front = {"g": (66, 146, 90), "G": (132, 204, 124), "d": (30, 78, 54)}
    back = {"g": (44, 104, 70), "G": (70, 142, 92), "d": (24, 60, 44)}
    stem = (46, 104, 64)
    leaves = [((x - 3, top - 20), O.LEAF_FLIP, back), ((x + 10, top - 22), O.LEAF, back),
              ((x + 3, top - 27), O.LEAF_SMALL, back), ((x - 4, top - 13), O.LEAF_FLIP, front),
              ((x + 11, top - 14), O.LEAF, front), ((x + 1, top - 22), O.LEAF_FLIP, front),
              ((x + 7, top - 20), O.LEAF, front), ((x + 4, top - 14), O.LEAF_DROOP, front)]
    for (lx, ly), art, pal in leaves:
        d.line(((x + 6, top - 8), (lx + 3, ly + 4)), fill=stem)
    for (lx, ly), art, pal in leaves:
        paint(d, art, lx, ly, pal)
    paint(d, O.POT, x + 1, top - 8, {"K": (70, 36, 30), "o": (58, 40, 32), "R": (236, 140, 96),
                                     "r": (180, 90, 62), "T": (200, 104, 70), "t": (156, 74, 52)})


def scene(theme, phase):
    dark = theme == "dark"
    image, d = room(theme, phase)
    sleeping_cat(d, 34, 32, phase, theme)
    a, b = desk(d, theme, phase)
    chair(d)
    # The right side, moved left as one group to leave room for the plant at the end.
    group = Image.new("RGBA", (W, H))
    gd = ImageDraw.Draw(group)
    boards(group, gd, theme)
    poster(gd, theme)
    suitcase(gd)
    tv(group, gd, theme, phase)
    image.alpha_composite(group, (-16, 0))
    plant_stand(d, theme, 462)

    # Light, screen-blended: the lamp's cone and pool on the desk, the TV's glow on the floor.
    light = Image.new("RGB", image.size)
    ld = ImageDraw.Draw(light)
    strength = (.42 if dark else .18) * (.88 + .12 * cyc(phase, 3))
    tone = lambda k: tuple(round(c * strength * k) for c in S.WARM)
    for grow, k in ((6, .25), (3, .4), (0, .6)):
        ld.polygon(((a[0] - grow // 2, a[1]), (b[0] + grow // 2, b[1] - grow // 3),
                    (176 + grow, 40), (138 - grow, 40)), fill=tone(k))
    ld.ellipse((134, 37, 182, 43), fill=tone(.9))
    if dark:
        S.radial(light, 395, FLOOR + 1, 22, .2)
        px = light.load()
        for x in range(368, 424):                       # cool, not warm: tint the TV's pool blue
            for y in range(FLOOR - 4, H):
                r, g, bl = px[x, y]
                px[x, y] = (r // 3, round(g * .7), round(r * .9))
    lit = ImageChops.screen(image.convert("RGB"), light)
    lit.putalpha(image.getchannel("A"))
    return lit
