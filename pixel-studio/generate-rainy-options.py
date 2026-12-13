"""Four Rainy Window variants where the character does something in the room.

Run: python3 generate-rainy-options.py            # renders every option
     python3 generate-rainy-options.py code cat    # renders only these
"""

import importlib.util
import math
from pathlib import Path
import sys

from PIL import Image, ImageChops, ImageDraw

from generate import WAVE, mix

HERE = Path(__file__).resolve().parent

# ── Face details for the character sprite ──────────────────────────────────
# The original face is a pair of 1px lines and two dots. Every frame gets
# redrawn eyes, eyebrows and mouth: a relaxed face, and a happy one (closed
# ^ ^ eyes, open smile, blush) while waving.
_OLD_FEATURES = {(44, 31, 39), (35, 24, 22), (111, 63, 41)}
EYE = (34, 24, 28)
BROW, MOUTH, MOUTH_SOFT = (74, 46, 38), (128, 54, 48), (184, 108, 86)
TONGUE, BLUSH = (228, 112, 106), (240, 158, 138)


def _is_skin(p):
    r, g, b, a = p
    return a > 128 and r > 180 and 120 < g < 215 and b < 175 and (r, g, b) not in _OLD_FEATURES


def refine_face(index, frame):
    out = frame.copy()
    px = out.load()
    for y in range(14, 22):  # paint the old features over with nearby skin
        for x in range(15, 28):
            if px[x, y][3] > 128 and px[x, y][:3] in _OLD_FEATURES:
                for dx in (-1, 1, -2, 2, -3, 3):
                    if _is_skin(px[x + dx, y]):
                        px[x, y] = px[x + dx, y]
                        break
    happy = 4 <= index <= 20
    shift = -1 if happy else 0  # the head leans 1px while waving

    def put(points, color):
        for x, y in points:
            px[x + shift, y] = color + (255,)

    if happy:
        put([(17, 15), (18, 15), (19, 15), (23, 15), (24, 15), (25, 15)], BROW)  # flat, unlike the ^ eyes
        put([(17, 18), (18, 17), (19, 18), (23, 18), (24, 17), (25, 18)], EYE)
        put([(20, 20), (21, 20), (22, 20), (23, 20)], MOUTH)
        put([(21, 21), (22, 21)], TONGUE)
        put([(16, 19), (26, 19)], BLUSH)
    else:
        put([(17, 15), (18, 15), (19, 15), (23, 15), (24, 15), (25, 15)], BROW)
        put([(19, 17), (19, 18), (24, 17), (24, 18)], EYE)  # minimal dot eyes
        put([(20, 20), (23, 20)], MOUTH_SOFT)
        put([(21, 21), (22, 21)], MOUTH)
    return out


WAVE = [refine_face(i, f) for i, f in enumerate(WAVE)]
_spec = importlib.util.spec_from_file_location("desktops", HERE / "generate-desktops.py")
D = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(D)
rgb, colors, cyc, pixel_cat, rainy_room, workstation = (
    D.rgb, D.colors, D.cyc, D.pixel_cat, D.rainy_room, D.workstation)

OUTPUT = HERE / "rainy-options"

# Colours sampled from character-wave.png.
HAIR_D, HAIR, HAIR_L = (61,40,50), (97,66,43), (126,90,58)
SKIN, SKIN_S = (243,195,137), (188,154,126)
SHIRT, SHIRT_S = (255,243,199), (222,205,162)
TEAL, TEAL_D = (32,96,101), (22,66,72)
CHAIR, CHAIR_L = (44,38,52), (74,66,84)
MUG, MUG_L, MUG_D = (208,112,78), (240,160,118), (150,72,52)


def ease(phase, start, end, ramp=.06):
    """0 outside [start,end], 1 inside, with short smooth ramps at both ends."""
    if phase < start - ramp or phase > end + ramp:
        return 0.
    if phase < start:
        return cyc((phase - start + ramp) / ramp / 2)
    if phase > end:
        return cyc((end + ramp - phase) / ramp / 2)
    return 1.


def shadow(d, box, theme, glow, edge):
    d.ellipse(box, fill=mix(glow,(0,0,0),.35) if theme == "dark" else mix(glow,edge,.8))


def steam(d, x, y, phase, color, height=5):
    for i in range(2):
        p = (phase * 2 + i * .5) % 1
        top = y - round(p * height)
        sway = round(math.sin(math.tau * (p + i * .3)))
        d.point((x + i * 2 + sway, top), fill=color)
        d.point((x + i * 2 - sway, top - 1), fill=color)


def heart(d, x, y, color):
    d.point((x, y), fill=color); d.point((x + 2, y), fill=color)
    d.line((x - 1, y + 1, x + 3, y + 1), fill=color)
    d.line((x, y + 2, x + 2, y + 2), fill=color)
    d.point((x + 1, y + 3), fill=color)


# ── Option A: coding at the monitor, seen from behind ──────────────────────

CODE = [(0,24),(4,18),(4,29),(8,14),(8,22),(4,9),(0,16),(0,27)]


# Seated character from behind, authored pixel by pixel to match the sprite.
# K hair outline · d/h/H hair shades · L rim light · S/s skin
# O shirt outline · W/w/v shirt shades · C/c/l chair
BACK_HEAD = """
.........K...K........
.......KKhK.KhKK......
.....KKhhhKKhHhhK.....
....KhhHHLhhhhHHhK....
...KhhHLLHhhhHHhhdK...
..KhhHHHhhhdhhhhhhdK..
..KhHhhhhhdhhhhHhhdK..
.KhhhhhhhdhhhhHhhhhdK.
.KhdhhhhdhhhhhHhhdhdK.
.KhdhhhhdhhhhhhhhdhdK.
KShddhhdhhhdhhhhdhddSK
KSsdhhhdhhhdhhhdhhdsSK
.KsddhdhhhhdhhhdhddsK.
..KddhdhhhdhhhdhhddK..
..KKdKddhhdhhddKdKKK..
....K.KKddddddKK......
"""
BACK_HEAD_TURNED = """
.........K...K........
.......KKhK.KhKK......
.....KKhhhKKhHhhK.....
....KhhHHLhhhhHHhK....
...KhhHLLHhhhHHhhdK...
..KhhHHHhhhdhhhhhhdK..
..KhHhhhhhdhhhhHhhdK..
.KhhhhhhhdhhhhHhhhhdK.
.KdhhhhhdhhhhhHhhdhdK.
.KSSdhhhdhhhhhhhhdhdK.
KSKSSdhdhhhdhhhhdhddSK
KSSSSdhdhhhdhhhdhhdsSK
.KsSSsdhhhhdhhhdhddsK.
..KsssdhhhdhhhdhhddK..
..KKdKddhhdhhddKdKKK..
....K.KKddddddKK......
"""
BACK_BODY = """
........ssssss........
...OwWWWWWssWWWWWwO...
..OwWWWWWWWWWWWWWWwO..
.OwWWWWWWWWWWWWWWWWvO.
.OWWWWWWWWwWWWWWWWWvO.
.OWWWWWWWWwWWWWWWWwvO.
.OwWWWWWWWwWWWWWWWwvO.
.OwWWWWWWWWwWWWWWWwvO.
..OwWWWWWWWwWWWWWwvO..
..OwwWWWWWWWWWWWwwvO..
..OvwwwwwwwwwwwwwvvO..
"""
BACK_ARM = """
.O.
OwW
OwW
Ovw
OSs
OSs
.O.
"""
CHAIR_ART = """
....CCCCCCCCCCCCCC....
...ClllllllllllllcC...
...CllccccccccccccC...
...CclccccccccccccC...
...CccccccccccccccC...
....CccccccccccccC....
.....CCCCCCCCCCCC.....
.........CccC.........
CCCCCCCCCCCCCCCCCCCCCC
ClllllllllllllllllllcC
.CCCCCCCCCCCCCCCCCCCC.
.........CcC..........
.........CcC..........
.........CcC..........
.........CcC..........
.........CcC..........
.........CcC..........
..CCCCCCCCCCCCCCCCCC..
..C.......C.......C...
"""


BACKPACK = """
..BBBBBBBB
.BtTTTTTTB
.BTTTTTTtB
BTttttttttB
BTTTTbTTTtB
BTTTTTTTTtB
.BtTTTTTtB.
..BBBBBBB..
"""


def paint(d, art, x, y, palette):
    for row, line in enumerate(art.strip("\n").split("\n")):
        for col, key in enumerate(line):
            if key in palette:
                d.point((x + col, y + row), fill=palette[key])


def back_view(d, ox, oy, phase, rim, look, theme):
    """Seated character and chair from behind; (ox,oy) is the top-left of the head."""
    rim_hair = mix(HAIR_L, rim, .45 if theme == "dark" else .15)
    pal = {"K": (35,24,22), "d": (63,42,31), "h": HAIR, "H": HAIR_L, "L": rim_hair,
           "S": SKIN, "s": SKIN_S, "O": (122,100,84), "W": SHIRT, "w": SHIRT_S, "v": (182,160,128),
           "C": (28,24,34), "c": CHAIR, "l": CHAIR_L,
           "B": (14,44,48), "T": TEAL, "t": TEAL_D, "b": (210,190,140)}
    bob = int(cyc(phase, 4) > .75)
    tap = int(cyc(phase, 16) > .5)
    paint(d, BACK_BODY, ox, oy + 15, pal)
    paint(d, BACK_ARM, ox - 1, oy + 18 + tap, pal)
    mirrored = "\n".join(line[::-1] for line in BACK_ARM.strip().split("\n"))
    paint(d, mirrored, ox + 20, oy + 19 - tap, pal)
    paint(d, BACK_HEAD_TURNED if look > .5 else BACK_HEAD, ox - (1 if look > .5 else 0), oy + bob, pal)
    paint(d, CHAIR_ART, ox, oy + 25, pal)
    paint(d, BACKPACK, ox + 6, oy + 25, pal)


def option_code(theme, phase):
    base, glow, _, _, edge, _, accent = colors("window", theme)
    mint = rgb("#8cddc6") if theme == "dark" else rgb("#2f7f6c")
    scene = rainy_room(theme, phase)
    d = ImageDraw.Draw(scene)
    look = ease(phase, .6, .74)
    scene.alpha_composite(pixel_cat("sit", "slate", phase), (70, 57))

    # Bigger monitor whose code scrolls one line per eighth of the loop.
    display = mix(base, glow, .22)
    if theme == "dark":
        d.rectangle((128, 34, 202, 82), fill=mix(glow, accent, .08))
    d.rectangle((134, 38, 197, 76), fill=mix(glow, edge, .55), outline=edge)
    d.rectangle((137, 41, 194, 72), fill=display)
    t = phase * 8
    typed = 0 if look > 0 else t % 1
    for row in range(7):
        line = math.floor(t) - (6 - row)
        indent, length = CODE[line % 8]
        if row == 6:
            length = round(length * (min(1, typed * 1.4) if look == 0 else 1))
        y = 44 + row * 4
        x = 158 + indent
        color = mix(display, accent if line % 3 else mint, .55)
        if length:
            d.line((x, y, x + length, y), fill=color)
        if row == 6 and cyc(phase, 8) > .4:
            d.rectangle((x + length + 2, y - 1, x + length + 3, y + 1), fill=accent)
    d.rectangle((162, 77, 167, 84), fill=edge)
    # Desk and mug.
    d.polygon(((104, 84), (200, 84), (206, 90), (100, 90)), fill=mix(glow, edge, .69))
    d.line((101, 90, 205, 90), fill=accent)
    d.rectangle((106, 91, 110, 110), fill=edge)
    d.rectangle((194, 91, 200, 110), fill=edge)
    d.rectangle((182, 79, 187, 85), fill=mix(SHIRT, glow, .2))
    d.point((188, 81), fill=mix(SHIRT, glow, .2))
    steam(d, 183, 77, phase, mix(glow, SHIRT, .45))
    # Chair and character.
    shadow(d, (132, 110, 162, 116), theme, glow, edge)
    back_view(d, 136, 66, phase, accent, look, theme)
    return scene


# ── Option B: coffee break by the window ───────────────────────────────────

def mug_sprite(sip):
    f = WAVE[0].copy()
    px = f.load()
    for y in range(23, 38):
        for x in range(29, 34):
            px[x, y] = (0, 0, 0, 0)
    d = ImageDraw.Draw(f)
    d.rectangle((28, 24, 31, 28), fill=SHIRT)
    d.line((31, 25, 31, 28), fill=SHIRT_S)
    # Hand and mug move from chest height to the mouth.
    hx, hy = round(26 - sip * 1), round(31 - sip * 10)
    ex, ey = 30, round(30 - sip * 3)
    d.line((ex, 29, ex, ey), fill=SKIN, width=2)
    d.line((ex, ey, hx, hy), fill=SKIN, width=2)
    mx, my = hx - 6, hy - 4
    d.rectangle((mx, my, mx + 4, my + 5), fill=MUG)
    d.line((mx, my, mx + 4, my), fill=MUG_L)
    d.line((mx + 5, my + 1, mx + 5, my + 3), fill=MUG_D)
    d.rectangle((hx - 1, hy - 1, hx, hy), fill=SKIN)
    return f, (mx, my)


def option_coffee(theme, phase):
    _, glow, _, _, edge, _, accent = colors("window", theme)
    scene = rainy_room(theme, phase)
    d = ImageDraw.Draw(scene)
    scene.alpha_composite(pixel_cat("sit", "slate", phase), (62, 57))
    workstation(d, theme, phase)
    sip = ease(phase, .45, .62, .08)
    sprite, (mx, my) = mug_sprite(sip)
    ox, oy = 86, 63
    shadow(d, (ox + 12, 112, ox + 36, 117), theme, glow, edge)
    scene.alpha_composite(sprite, (ox, oy))
    if sip < .1:
        steam(d, ox + mx + 1, oy + my - 2, phase, mix(glow, SHIRT, .6))
    return scene


# ── Option C: a break to pet the cat ───────────────────────────────────────

PET = [4, 5, 18, 19, 20, 19, 18, 5]


def option_cat(theme, phase):
    _, glow, _, _, edge, _, accent = colors("window", theme)
    scene = rainy_room(theme, phase)
    d = ImageDraw.Draw(scene)
    workstation(d, theme, phase)
    # The cat has moved from the sill onto the desk next to the keyboard.
    scene.alpha_composite(pixel_cat("loaf", "slate", phase), (113, 66))
    ox, oy = 92, 63
    shadow(d, (ox + 12, 112, ox + 36, 117), theme, glow, edge)
    scene.alpha_composite(WAVE[PET[int(phase * 16) % 8]], (ox, oy))
    pink = rgb("#f39bb0") if theme == "dark" else rgb("#d0607e")
    for i in range(2):
        p = (phase * 2 + i * .5) % 1
        if p < .8:
            heart(d, 135 + i * 6 + round(math.sin(math.tau * p) * 1.5), 66 - round(p * 14),
                  mix(glow, pink, min(1, (.8 - p) * 3)))
    return scene


# ── A detailed slate tabby, sitting and facing right ───────────────────────
# K outline · d/m/L coat shades · s stripe · w/W chest · p ear pink · n nose
# E eye (iris) · e pupil · h eye shine
CAT_BODY = """
..........K........K..
..........KpK....KpK..
..........KppKKKKppK..
..........KmsmsmmsmK..
..........KLmmmmmmmmK.
.........KLmEemmmEemK.
.........KmmEemmmEemK.
.........KmmmmmmmmwnK.
..........KmmmmmwwwwK.
..........KdmmmwwwwK..
.......KKKKKdmmwwwK...
.....KKmmmsmmmmwWwK...
....KmmmsmmmmmmwWWwK..
...KmLmmsmmmmmmwWWwK..
...KmLmmmsmmmmmwWwwK..
...KmmmmmsmmmmmmwwwK..
...KmmmmmmmmmmdmwwwK..
...KdmmmmmmmmmdmmwwK..
...KddmmmmmmmdKwwKwwK.
....KKKKKKKKKKKKKKKKK.
"""
CAT_TAILS = [
"""
.KK.
KmmK
KmK.
KmK.
KmK.
.KmK
.KmmK
..KmmKKK
...KmmmmK
....KKKK.
""",
"""
....
.KK.
KmmK
KmK.
KmK.
.KmK
.KmmK
..KmmKKK
...KmmmmK
....KKKK.
""",
]


def cat(d, x, y, phase, theme, slow_blink=0.):
    """Sitting cat; slow_blink in [0,1] narrows then closes the eyes."""
    pal = {"K": (30, 30, 44), "d": (62, 70, 96), "m": (104, 116, 146), "L": (146, 160, 188),
           "s": (74, 82, 110), "w": (214, 220, 230), "W": (244, 246, 250),
           "p": (236, 160, 160), "n": (232, 128, 140), "E": (104, 196, 64), "e": (16, 20, 18),
           "h": (240, 255, 230)}
    tail = CAT_TAILS[int(cyc(phase, 3) > .5)]
    paint(d, tail, x, y + 10, pal)
    blink = slow_blink > .5 or .40 < phase % 1 < .42
    art = CAT_BODY
    if blink:  # closed eyes: a dark line
        art = art.replace("KLmEemmmEemK", "KLmmmmmmmmmK").replace("KmmEemmmEemK", "KmmKKmmmKKmK")
    elif slow_blink > .2:  # half-closed eyes
        art = art.replace("KLmEemmmEemK", "KLmKKmmmKKmK")
    paint(d, art, x + 2, y, pal)
    # Whiskers on both sides of the muzzle.
    whisker = (138, 146, 164) if theme == "dark" else (112, 120, 140)
    d.line((x + 22, y + 7, x + 24, y + 6), fill=whisker)
    d.line((x + 22, y + 9, x + 24, y + 10), fill=whisker)
    d.line((x + 11, y + 7, x + 9, y + 6), fill=whisker)
    d.line((x + 12, y + 9, x + 10, y + 10), fill=whisker)


# ── Option D: laptop, a wave, then a look back at the cat ──────────────────

def _laptop_lid():
    """28×12 lid seen from behind: bevel, shading and two stickers."""
    w, h = 28, 12
    g = [["m"] * w for _ in range(h)]
    for x in range(w):
        g[0][x] = g[h - 1][x] = "O"
        g[1][x] = "H"
        g[h - 2][x] = "s"
    for y in range(h):
        g[y][0] = g[y][w - 1] = "O"
        if 0 < y < h - 1:
            g[y][1] = "H"
            g[y][w - 2] = "s"
    g[0][0] = g[0][w - 1] = "."
    glyph = [".P...P.P.", "P...P...P", ".P.P...P."]  # </>
    for x in range(4, 15):
        g[3][x] = g[7][x] = "G"
    for y in range(4, 7):
        g[y][3] = g[y][15] = "G"
        for x in range(4, 15):
            g[y][x] = "g"
        for i, key in enumerate(glyph[y - 4]):
            if key == "P":
                g[y][5 + i] = "P"
    wave = ["..yyy..", ".yYYYy.", "yYYYPYy", "yPPbbPy", "ybbbbby", ".ybbby.", "..yyy.."]
    for y, row in enumerate(wave):
        for x, key in enumerate(row):
            if key != ".":
                g[2 + y][18 + x] = key
    return "\n".join("".join(row) for row in g)


LAPTOP_LID = _laptop_lid()
LAPTOP_BASE = """
OHHHHHHHHHHHHHHHHHHHHHHHHHHHHHO
OmmmmmmmmmmmmmmmmmmmmmmmmmmmmmO
.OOOOOOOOOOOOssssOOOOOOOOOOOOO.
"""
HEART = """
.KKK.KKK.
KWWRKRRRK
KWRRRRRRK
KRRRRRRrK
.KRRRRrK.
..KRRrK..
...KrK...
....K....
"""
HEART_SMALL = """
.KK.KK.
KWRKRRK
KRRRRrK
.KRRrK.
..KrK..
...K...
"""


def laptop_palette(theme):
    if theme == "dark":
        lid = {"O": (22,27,37), "H": (126,140,162), "m": (84,96,118), "s": (60,70,90)}
    else:
        lid = {"O": (92,106,126), "H": (226,232,240), "m": (184,196,212), "s": (154,168,188)}
    return lid | {"G": (22,74,80), "g": TEAL, "P": (236,244,226),
                  "y": (40,60,96), "Y": (126,196,236), "b": (70,140,200)}


def turn_head(frame, shift):
    """Turn the head toward the viewer's left (the cat) by sliding the face
    inside the head's outline; more side hair shows on the far side."""
    if not shift:
        return frame
    out = frame.copy()
    px, src = out.load(), frame.load()
    for y in range(13, 23):
        for x in range(13, 30):
            if src[x, y][3] < 128:
                continue
            moved = src[x + shift, y]
            px[x, y] = moved if moved[3] >= 128 else src[x, y]
        for x in range(29 - shift, 29):
            if src[x, y][3] >= 128:
                px[x, y] = HAIR_D + (255,) if y < 17 else SKIN_S + (255,)
    return out


def option_laptop(theme, phase):
    base, glow, _, _, edge, _, accent = colors("window", theme)
    mint = rgb("#8cddc6") if theme == "dark" else rgb("#2f7f6c")
    scene = rainy_room(theme, phase, rain=2, open_wall=True)
    d = ImageDraw.Draw(scene)
    # Timeline: sit at the laptop → wave → glance at the cat with a heart.
    cat(d, 50, 63, phase, theme, slow_blink=ease(phase, .66, .76, .04))

    ox, oy = 104, 48
    if .30 <= phase < .56:
        frame = WAVE[min(23, 1 + int((phase - .30) / .26 * 23))]
    elif .56 <= phase < .88:
        turn = 2 if .59 <= phase < .85 else 1
        frame = turn_head(WAVE[0], turn)
    else:
        frame = WAVE[0]
    scene.alpha_composite(frame.crop((0, 0, 48, 38)), (ox, oy))
    if .62 <= phase < .84:
        t = (phase - .62) / .22
        art = HEART_SMALL if t < .08 else HEART
        hx = ox - (20 if art is HEART else 19)
        hy = oy + 9 - round(t * 4)
        if not (t > .85 and int(t * 40) % 2):
            paint(d, art, hx, hy, {"K": (110,24,48), "R": (238,72,96), "r": (186,42,70), "W": (255,206,214)})

    # Deep desk top in front hides everything below the chest.
    desk_top = mix(glow, edge, .69)
    d.polygon(((76, 84), (198, 84), (206, 95), (66, 95)), fill=desk_top)
    d.line((76, 84, 198, 84), fill=mix(desk_top, glow, .5))
    d.rectangle((66, 95, 206, 99), fill=mix(glow, edge, .5))
    d.line((66, 95, 206, 95), fill=accent)
    # Legs down to the floor, and a drawer unit under the right end.
    d.rectangle((72, 100, 77, 135), fill=edge)
    cabinet, lip = mix(glow, edge, .62), mix(glow, edge, .85)
    d.rectangle((168, 100, 200, 135), fill=cabinet, outline=edge)
    for y in (100, 112, 124):
        d.line((169, y + 11, 199, y + 11), fill=edge)
        d.line((169, y + 1, 199, y + 1), fill=lip)
        d.rectangle((182, y + 5, 186, y + 6), fill=accent)

    # Laptop seen from behind: lid with stickers, base and screen light.
    pal = laptop_palette(theme)
    lx, ly = 114, 78
    if theme == "dark":
        light = .22 + .06 * cyc(phase, 6)
        for x in range(lx + 3, lx + 25):
            for y, k in ((ly - 1, light), (ly - 2, light * .5)):
                r, g, b, a = scene.getpixel((x, y))
                if a and (r, g, b) != tuple(base):
                    scene.putpixel((x, y), mix((r, g, b), mint, k) + (a,))
    d.line((lx - 1, ly + 14, lx + 29, ly + 14), fill=mix(desk_top, (0, 0, 0), .25))
    paint(d, LAPTOP_BASE, lx - 2, ly + 11, pal)
    paint(d, LAPTOP_LID, lx, ly, pal)

    desk_props(scene, d, theme, phase, desk_top)
    return scene


# ── Desk props for option D ────────────────────────────────────────────────

LAMP_SHADE = """
....KKK....
..KKyYYK...
.KyYYyyyK..
KyYyyyyysK.
KyyyyyyyssK
KKKKKKKKKKK
..KbbbbbK..
"""
LAMP_BASE = """
..KKKKKK..
.KmMmmmmsK
KKKKKKKKKK
"""
POT = """
KooooooooooK
KRRRRRRRRRrK
KKKKKKKKKKKK
.KtTTTTTttK.
.KtTTTTTttK.
.KtTTTTTttK.
..KtTTTttK..
..KKKKKKKK..
"""
LEAF = """
.ggg...
gGGGg..
gGgGGg.
dgGggGg
.dgggg.
..ddd..
"""
LEAF_FLIP = "\n".join(line[::-1] for line in LEAF.strip().split("\n"))
LEAF_SMALL = """
.gg.
gGgg
.ddg
"""
LEAF_DROOP = """
gg...
gGg..
.gGg.
.dgGg
..ddd
"""
LEAF_SIDE = """
..ggg.
gGGgGd
.dddd.
"""


MUG_ART = """
.KKKKKK...
KccccccK..
KMLMMMmKK.
KMLMMMmK.K
KMLMMMmK.K
KMMMMMmKK.
.KKKKKK...
"""


def lamp_light(scene, theme, phase):
    """Warm cone and pool of light under the lamp, gently breathing."""
    warm = (255, 172, 84)
    strength = (.34 if theme == "dark" else .16) * (.85 + .15 * cyc(phase, 3))
    glow = Image.new("RGB", scene.size)
    gd = ImageDraw.Draw(glow)
    tone = lambda k: tuple(round(c * strength * k) for c in warm)
    for grow, k in ((6, .25), (3, .4), (0, .55)):
        gd.polygon(((97 - grow // 2, 67), (106 + grow // 2, 67), (121 + grow, 91), (86 - grow, 91)), fill=tone(k))
    gd.ellipse((82, 85, 126, 95), fill=tone(.8))
    gd.ellipse((88, 87, 120, 93), fill=tone(1.3))
    gd.ellipse((92, 62, 110, 72), fill=tone(.9))
    gd.ellipse((96, 65, 106, 70), fill=tone(1.6))
    lit = ImageChops.screen(scene.convert("RGB"), glow)
    lit.putalpha(scene.getchannel("A"))
    scene.paste(lit)


def desk_props(scene, d, theme, phase, desk_top):
    dark = theme == "dark"
    metal = {"m": (92, 98, 112), "M": (132, 140, 156), "s": (60, 64, 76)} if dark else \
            {"m": (126, 134, 150), "M": (170, 178, 192), "s": (96, 104, 120)}
    K = (35, 30, 34)

    # Desk lamp: base, two arms with a joint, dome shade and a glowing bulb.
    paint(d, LAMP_BASE, 80, 87, metal | {"K": K})
    d.line((84, 87, 81, 72), fill=K, width=3)
    d.line((84, 87, 81, 72), fill=metal["m"])
    d.line((82, 71, 97, 61), fill=K, width=3)
    d.line((82, 71, 97, 61), fill=metal["M"])
    for x, y in ((83, 82), (82, 77)):  # spring coils
        d.point((x, y), fill=metal["M"])
    for x, y in ((80, 71), (81, 70), (82, 71), (81, 72)):
        d.point((x, y), fill=K)
    d.point((81, 71), fill=metal["M"])
    bulb = mix((255, 206, 130), (255, 246, 210), cyc(phase, 3))
    shade = {"K": K, "y": (214, 164, 74), "Y": (244, 206, 120), "s": (168, 120, 52), "b": bulb}
    paint(d, LAMP_SHADE, 95, 60, shade)
    lamp_light(scene, theme, phase)
    if dark:  # dust drifting through the light
        for i, (x0, speed) in enumerate(((99, 1), (106, 2), (111, 1))):
            p = (phase * speed + i * .37) % 1
            x = x0 + round(math.sin(math.tau * (p + i * .2)) * 2) - round(p * 4)
            y = 70 + round(p * 18)
            d.point((x, y), fill=mix((255, 230, 180), desk_top, p * .8))

    # Coffee mug on a coaster, still steaming.
    d.line((154, 91, 165, 91), fill=mix(desk_top, (0, 0, 0), .25))
    d.line((155, 90, 164, 90), fill=(120, 86, 62) if dark else (176, 132, 98))
    paint(d, MUG_ART, 155, 83, {"K": (70, 36, 30), "c": (92, 58, 40), "M": MUG, "L": MUG_L, "m": MUG_D})
    steam(d, 158, 80, phase, mix(desk_top, SHIRT, .55))

    # An untidy plant: stems of different lengths and leaves at odd angles.
    # The two long stems sway slightly, out of step with each other.
    front = {"g": (66, 146, 90), "G": (132, 204, 124), "d": (30, 78, 54)}
    back = {"g": (44, 104, 70), "G": (70, 142, 92), "d": (24, 60, 44)}
    stem = (46, 104, 64)
    tall = round(math.sin(math.tau * phase * 2))
    arch = round(math.sin(math.tau * (phase * 2 + .35)))
    d.line(((182, 83), (183, 77), (184, 71)), fill=stem)  # short, behind
    paint(d, LEAF_SMALL, 184, 68, back)
    d.line(((180, 83), (179, 76), (176 + tall, 69), (175 + tall, 66)), fill=stem)
    paint(d, LEAF_FLIP, 169 + tall, 61, front)
    paint(d, LEAF_SIDE, 172, 72, back)  # halfway up the tall stem
    d.line(((183, 83), (187, 78), (191 + arch, 75), (193 + arch, 77)), fill=stem)
    paint(d, LEAF_DROOP, 192 + arch, 76, front)
    d.line(((181, 83), (182, 79)), fill=stem)
    paint(d, LEAF, 182, 75, front)
    paint(d, POT, 175, 83, {"K": (70, 36, 30), "o": (58, 40, 32), "R": (236, 140, 96),
                            "r": (180, 90, 62), "T": (200, 104, 70), "t": (156, 74, 52)})
    d.line((176, 91, 187, 91), fill=mix(desk_top, (0, 0, 0), .25))
    # One leaf flopped over the rim.
    d.line(((177, 84), (174, 85)), fill=stem)
    paint(d, LEAF_SIDE, 169, 84, front)


FRAMES = {"laptop": 96}


OPTIONS = {"code": option_code, "coffee": option_coffee, "cat": option_cat, "laptop": option_laptop}


def main(only):
    OUTPUT.mkdir(exist_ok=True)
    for name in only or OPTIONS:
        D.SCENES["window"] = OPTIONS[name]
        for theme in ("dark", "light"):
            count = FRAMES.get(name, D.FRAME_COUNT)
            frames = [D.cover("window", theme, "desktop", i / count) for i in range(count)]
            frames[0].save(OUTPUT / f"{name}-{theme}.webp", save_all=True, append_images=frames[1:],
                           duration=D.FRAME_MS, loop=0, lossless=True, method=4)
            if theme == "dark":
                D.export_gif(OUTPUT / f"{name}-dark.gif", frames)
            print(name, theme, flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
