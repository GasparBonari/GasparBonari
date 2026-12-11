"""The Rainy Window room after hours, drawn as a 480×64 strip; generate-room.py puts it on the floor.

The laptop is closed, the lamp is off and the cat sleeps on the sill, while the
surfboard, snowboard, suitcase and a small TV stand for life away from the keyboard.
"""

import importlib.util
import math
from pathlib import Path
import random

from PIL import Image, ImageDraw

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
    base, glow, _, muted, edge, _, accent = colors("window", theme)
    dusk = rgb("#213647") if theme == "dark" else rgb("#91aec0")
    lights = rgb("#d8e6e2") if theme == "dark" else rgb("#e3f7f0")
    image = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(image)
    d.rectangle((0, 0, W, FLOOR), fill=glow)
    d.rectangle((0, FLOOR, W, H), fill=mix(glow, edge, .35))
    d.line((0, FLOOR, W, FLOOR), fill=edge)
    for x in range(6, W, 18):
        d.line((x, FLOOR + 3, x + 5, FLOOR + 4), fill=mix(glow, edge, .7))

    # Window with skyline and rain, like the banner's.
    d.rectangle((14, 7, 94, 43), fill=mix(base, glow, .57), outline=edge, width=2)
    d.rectangle((17, 10, 91, 40), fill=dusk)
    for x, y, w in ((18, 30, 9), (27, 27, 10), (37, 22, 8), (45, 29, 11), (56, 24, 9), (65, 31, 8), (73, 20, 10), (83, 28, 8)):
        d.rectangle((x, y, min(91, x + w), 40), fill=mix(dusk, base, .54))
        for i in range(2):
            if x + 2 + i * 4 <= 89:
                d.point((x + 2 + i * 4, y + 3), fill=mix(dusk, lights, .35 + .3 * cyc(phase + (x + i) * .03)))
    for bx, offset, length, speed in RAIN:
        loc = (phase * speed + offset) % 1
        x = 19 + (bx + 20 - int(loc * 20)) % 72
        y = 10 + int(loc * 28)
        d.line((x, y, max(18, x - 1), min(40, y + length)), fill=mix(dusk, accent, .3 + .3 * math.sin(math.pi * loc)))
    d.line((54, 10, 54, 40), fill=edge, width=2)
    d.line((17, 25, 91, 25), fill=edge)
    d.line((13, 41, 95, 41), fill=accent)
    d.rectangle((12, 42, 96, 44), fill=mix(glow, edge, .49))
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
    base, glow, _, _, edge, _, accent = colors("window", theme)
    top = mix(glow, edge, .69)
    d.rectangle((118, 40, 226, 42), fill=top)
    d.line((118, 40, 226, 40), fill=accent)
    d.rectangle((122, 43, 125, FLOOR - 1), fill=edge)
    d.rectangle((219, 43, 222, FLOOR - 1), fill=edge)
    # Lamp switched off.
    metal = {"m": (92, 98, 112), "M": (132, 140, 156), "s": (60, 64, 76)} if theme == "dark" else \
            {"m": (126, 134, 150), "M": (170, 178, 192), "s": (96, 104, 120)}
    paint(d, O.LAMP_BASE, 124, 37, metal | {"K": K})
    d.line((128, 37, 125, 28), fill=K, width=3)
    d.line((128, 37, 125, 28), fill=metal["m"])
    d.line((126, 27, 135, 21), fill=K, width=3)
    d.line((126, 27, 135, 21), fill=metal["M"])
    paint(d, O.LAMP_SHADE, 133, 19, {"K": K, "y": (186, 142, 66), "Y": (214, 176, 100), "s": (146, 104, 46), "b": (92, 80, 70)})
    # Closed laptop with a breathing sleep light.
    lid = O.laptop_palette(theme)
    d.rectangle((150, 37, 182, 39), fill=lid["m"])
    d.line((150, 37, 182, 37), fill=lid["H"])
    d.line((150, 39, 182, 39), fill=lid["O"])
    d.point((166, 39), fill=mix(lid["O"], (140, 255, 210), cyc(phase, 2)))
    paint(d, O.MUG_ART, 196, 33, {"K": (70, 36, 30), "c": (92, 58, 40), "M": O.MUG, "L": O.MUG_L, "m": O.MUG_D})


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
    d.rectangle((ox, 10, ox + 26, 28), fill=(236, 228, 210), outline=K)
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
    d.line((414, 22, 407, 14), fill=K)
    d.line((416, 22, 423, 13), fill=K)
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

    if theme == "dark":  # screen glow on the floor
        glowc = (120, 170, 255)
        for x in range(388, 444):
            for y in (FLOOR + 1, FLOOR + 2, FLOOR + 3):
                r, g, b, a = image.getpixel((x, y))
                k = .2 * (1 - abs(x - 411) / 30) * (1 - (y - FLOOR - 1) * .3)
                if k > 0:
                    image.putpixel((x, y), mix((r, g, b), glowc, k) + (a,))

    # Gamepad on the floor, cable running back to the console.
    cord = (36, 36, 48)
    d.line((449, FLOOR - 1, 455, FLOOR - 1), fill=cord)
    d.line((446, FLOOR - 4, 449, FLOOR - 1), fill=cord)
    paint(d, CONTROLLER, 455, FLOOR - 8, {"K": K, "h": (226, 230, 240), "g": (196, 200, 214),
                                          "d": (54, 56, 70), "S": (84, 86, 100),
                                          "Y": (240, 200, 70), "B": (80, 140, 230),
                                          "R": (232, 90, 90), "G": (90, 190, 110)})


def scene(theme, phase):
    image, d = room(theme, phase)
    sleeping_cat(d, 34, 32, phase, theme)
    desk(d, theme, phase)
    chair(d)
    poster(d, theme)
    boards(image, d, theme)
    suitcase(d)
    tv(image, d, theme, phase)
    return image
