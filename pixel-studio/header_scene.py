"""The banner's scene: a rainy night window, a desk, Gaspar at his laptop and the cat beside him.

scene(theme, phase, height) draws one frame: the scene in art pixels, W wide and doubled, with
Gaspar drawn 1.5× larger than that so he reads at the size of the things around him. The floor is
the bottom edge: a taller scene (the phone layout) gets more wall at the top.

Left to right: a wave painting, the window with the city in the rain, and on the desk a plant, a lamp,
the cat, a mug, the laptop with Gaspar behind it and a lantern; on the wall at the right a plant on a
shelf and a shelf of books with a small lantern. Over one loop he types, waves, then looks at the cat,
which slowly blinks as a heart pops up over it.
"""

import importlib.util
import math
from pathlib import Path
import random

from PIL import Image, ImageChops, ImageDraw

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("rainy_options", HERE / "generate-rainy-options.py")
O = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(O)
D = O.D
mix, cyc, colors, paint = O.mix, D.cyc, D.colors, O.paint

W = 282
BASE_H = 146                    # the layout below is drawn for this height
DESK = 115                      # top row of the desk's surface (at BASE_H)

# Window glass, frame and the city behind it.
NIGHT = {
    "dark": {"sky": ((14, 24, 44), (30, 48, 78)), "city": ((10, 17, 31), (17, 27, 45)),
             "lit": (240, 196, 104), "rain": (112, 160, 204),
             "frame": ((26, 35, 51), (42, 56, 76), (68, 86, 110))},
    "light": {"sky": ((112, 142, 172), (156, 182, 202)), "city": ((84, 108, 134), (100, 124, 150)),
              "lit": (250, 226, 156), "rain": (214, 232, 244),
              "frame": ((108, 126, 144), (146, 164, 180), (184, 198, 210))},
}
WOOD = {"dark": ((154, 98, 58), (192, 134, 82), (110, 70, 42), (72, 46, 28)),
        "light": ((170, 114, 70), (210, 156, 104), (130, 86, 52), (94, 62, 38))}
WARM = (255, 196, 110)

rng = random.Random(11)
RAIN = [(rng.randrange(160), rng.random(), rng.randrange(5, 10), rng.randrange(1, 4)) for _ in range(52)]
SKYLINE = [(68, 64, 9), (77, 58, 11), (88, 68, 8), (96, 54, 12), (108, 62, 9), (121, 70, 8),
           (129, 57, 12), (141, 66, 10), (151, 60, 9), (160, 52, 13), (173, 64, 9), (182, 58, 12),
           (194, 67, 8), (202, 55, 11), (213, 62, 12)]

PICTURE_W, PICTURE_H = 22, 28


def lerp(stops, t):
    """The colour at t in [0, 1] along a list of (position, colour) stops."""
    t = min(1., max(0., t))
    for (p0, c0), (p1, c1) in zip(stops, stops[1:]):
        if t <= p1:
            return mix(c0, c1, (t - p0) / (p1 - p0) if p1 > p0 else 0)
    return stops[-1][1]


SKY = [(0, (70, 92, 124)), (.4, (150, 140, 150)), (.75, (240, 160, 104)), (1, (255, 214, 140))]
SEA = [(0, (52, 96, 112)), (.4, (26, 62, 86)), (1, (12, 30, 50))]
FACE = [(0, (170, 238, 228)), (.2, (80, 200, 200)), (.55, (30, 126, 146)), (1, (14, 62, 88))]
HORIZON = .72                   # of the picture's height
SUN = (.66, .70)
ASPECT = PICTURE_W / PICTURE_H  # so the curl is round, not stretched
CURL = (.48 * ASPECT, .50)      # centre of the curl
INNER, OUTER = .19, .46         # the curl's inside and its back, as distances from CURL
LIP_END = -.32                  # angle where the lip stops: up is -pi/2, right is 0


def noise(x, y):
    """A repeatable value in [0, 1) for a point: texture for the water and the spray."""
    return math.modf(math.sin(x * 127.1 + y * 311.7) * 43758.5453)[0] % 1


def picture_colour(u, v):
    """Colour of the wave picture at (u, v), both in [0, 1] from the top left: a wave rising on the left,
    curling over the top and breaking into spray at the upper right, open on the right to the sunset."""
    # Behind: the sunset sky with warm clouds, the sun on the horizon, the sea and the sun's path.
    sun = math.hypot((u - SUN[0]) * ASPECT, v - SUN[1])
    if v < HORIZON:
        colour = lerp(SKY, v / HORIZON)
        for cy, cx, w, tint in ((.18, .86, .20, (236, 150, 110)), (.30, .80, .16, (244, 170, 116)),
                                (.42, .90, .14, (250, 186, 120))):
            if abs(v - cy) < .025 + .01 * math.sin(u * 30) and abs(u - cx) < w:
                colour = mix(colour, tint, .55)
        colour = mix(colour, (255, 228, 168), max(0., 1 - sun / .28) ** 1.5)
    else:
        depth = (v - HORIZON) / (1 - HORIZON)
        colour = lerp(SEA, depth)
        ray = abs(u - SUN[0]) < .03 + depth * .3 and math.sin(v * 140 + u * 20) > .75
        if ray:
            colour = mix(colour, (252, 206, 136), .85 - depth * .4)
        elif noise(round(u * 44), round(v * 56)) > .9:
            colour = mix(colour, (110, 170, 186), .5)
    if sun < .06:
        colour = mix((255, 250, 220), colour, (sun / .06) ** 2)
    # The wave, laid out around the curl: covering the left and the top, the lip thinning to its end.
    x, y = u * ASPECT - CURL[0], v - CURL[1]
    r = math.hypot(x, y)
    angle = math.atan2(y, x)                                # -pi/2 up, 0 right, pi/2 down
    sweep = angle if angle <= LIP_END else angle - 2 * math.pi   # from the lip end back round
    if sweep < -math.pi / 2:                                # left and lower left: full thickness
        outer = OUTER
    else:                                                   # top right: the lip thins toward its end
        t = (sweep + math.pi / 2) / (LIP_END + math.pi / 2)
        outer = OUTER + (INNER + .025 - OUTER) * t ** .8
    covered = sweep >= -2 * math.pi + math.pi / 2 - .05 and INNER < r < outer and v < HORIZON + .06
    # Spray: droplets flung off the lip's end and off the crest.
    near_end = LIP_END - .1 < angle < LIP_END + .9 and INNER - .04 < r < INNER + .12
    crest = outer <= r < outer + .05 and -2.6 < angle < LIP_END
    if (near_end and not covered) or crest:
        fall = (angle - LIP_END) / .9 if near_end else 0
        if noise(round(u * 66), round(v * 84)) > (.55 + .4 * fall if near_end else .75):
            return mix(colour, (236, 248, 246), .85)
        return colour
    if not covered:
        return colour
    depth = (r - INNER) / (OUTER - INNER)
    water = lerp(FACE, depth)
    if math.sin(r * 70 + angle * 2) > .7:                   # streaks following the curl
        water = mix(water, (200, 246, 240), .25)
    fleck = noise(round(u * 44), round(v * 56))
    if fleck > .72:                                         # warm sunset flecks on the face
        water = mix(water, (236, 158, 92), .55)
    elif fleck < .12:
        water = mix(water, (230, 246, 244), .4)
    if depth < .25:                                         # the sun shining through thin water
        water = mix(water, (250, 214, 150), .45 * (1 - depth / .25))
    if outer - r < .04:                                     # white along the crest
        water = mix(water, (246, 250, 248), .7)
    if v > HORIZON:                                         # the foot sinks into the sea
        water = mix(water, colour, (v - HORIZON) / .06)
    return water


def wave_picture():
    """The wave picture, PICTURE_W × PICTURE_H, each pixel the average of 4×4 samples."""
    img = Image.new("RGB", (PICTURE_W, PICTURE_H))
    px = img.load()
    n = 4
    for y in range(PICTURE_H):
        for x in range(PICTURE_W):
            samples = [picture_colour((x + (i + .5) / n) / PICTURE_W, (y + (j + .5) / n) / PICTURE_H)
                       for i in range(n) for j in range(n)]
            px[x, y] = tuple(round(sum(c[k] for c in samples) / len(samples)) for k in range(3))
    return img


WAVE = wave_picture()


def wave_painting(img, d, x, y, theme):
    """The wave picture in a bevelled wooden frame with a cream mat, and its shadow on the wall."""
    base, glow, *_ = colors("window", theme)
    w, h = PICTURE_W + 10, PICTURE_H + 10
    x1, y1 = x + w - 1, y + h - 1
    wood, wood_hi, wood_lo, wood_dk = (112, 78, 52), (150, 108, 72), (82, 56, 38), (46, 32, 24)
    d.rectangle((x + 2, y1 + 1, x1 + 1, y1 + 2), fill=mix(glow, (0, 0, 0), .4))     # shadow below
    d.rectangle((x1 + 1, y + 2, x1 + 2, y1 + 1), fill=mix(glow, (0, 0, 0), .4))     # and to the right
    d.rectangle((x, y, x1, y1), fill=wood_dk)
    d.rectangle((x + 1, y + 1, x1 - 1, y1 - 1), fill=wood)
    d.line((x + 1, y + 1, x1 - 1, y + 1), fill=wood_hi)                             # light from above
    d.line((x + 1, y + 1, x + 1, y1 - 1), fill=wood_hi)
    d.line((x + 2, y1 - 1, x1 - 1, y1 - 1), fill=wood_lo)
    d.line((x1 - 1, y + 2, x1 - 1, y1 - 1), fill=wood_lo)
    d.rectangle((x + 3, y + 3, x1 - 3, y1 - 3), fill=wood_dk)                       # inner lip
    d.rectangle((x + 4, y + 4, x1 - 4, y1 - 4), fill=(232, 224, 204))               # the mat
    img.paste(WAVE, (x + 5, y + 5))




def lid():
    """The laptop lid seen from behind, 40×20: a bevelled grey shell with a </> logo."""
    w, h = 40, 20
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
    g[0][0] = g[0][w - 1] = g[h - 1][0] = g[h - 1][w - 1] = "."
    for y, row in enumerate(["...P....P...P...", "..P....P.....P..", ".P....P.......P.",
                             "..P..P.......P..", "...PP.......P..."]):
        for x, key in enumerate(row):
            if key == "P":
                g[7 + y][12 + x] = "P"
    return "\n".join("".join(row) for row in g)


LID = lid()


def leaf(d, x, y, side, lo, hi):
    """A 3×2 leaf pointing left (side=-1) or right (side=1) from a vine at (x, y)."""
    d.line((x + side, y, x + 3 * side, y), fill=lo)
    d.line((x + side, y - 1, x + 2 * side, y - 1), fill=hi)


def window(img, d, theme, phase, dy):
    n = NIGHT[theme]
    frame_lo, frame, frame_hi = n["frame"]
    x0, y0, x1, y1 = 64, 8 + dy, 228, 92 + dy
    gx0, gy0, gx1, gy1 = x0 + 4, y0 + 4, x1 - 4, y1 - 4
    d.rectangle((x0 - 1, y0 - 1, x1 + 1, y1 + 1), fill=frame_lo)
    d.rectangle((x0, y0, x1, y1), fill=frame)
    d.line((x0, y0, x1, y0), fill=frame_hi)
    d.line((x0, y0, x0, y1), fill=frame_hi)
    top, bottom = n["sky"]
    for y in range(gy0, gy1 + 1):
        d.line((gx0, y, gx1, y), fill=mix(top, bottom, (y - gy0) / (gy1 - gy0)))
    # The city: two rows of buildings, their windows lit, a few flickering.
    far, near = n["city"]
    for i, (x, y, w) in enumerate(SKYLINE):
        d.rectangle((x - 3, y - 5 + dy, x + w - 5, gy1), fill=far)
    for i, (x, y, w) in enumerate(SKYLINE):
        d.rectangle((x, y + dy, min(gx1, x + w), gy1), fill=near)
        for row, wy in enumerate(range(y + 3 + dy, gy1 - 1, 4)):
            for col, wx in enumerate(range(x + 2, min(gx1, x + w) - 1, 3)):
                seed = (i * 7 + row * 3 + col * 5) % 11
                if seed < 4:
                    on = seed != 0 or cyc(phase * 2 + i * .13) > .4
                    if on:
                        d.point((wx, wy), fill=n["lit"])
                        d.point((wx, wy + 1), fill=mix(n["lit"], near, .45))
    # Rain, falling a little to the left.
    for bx, offset, length, speed in RAIN:
        p = (phase * speed * 2 + offset) % 1
        x = gx0 + (bx + 20 - int(p * 20)) % (gx1 - gx0)
        y = gy0 + int(p * (gy1 - gy0 + length)) - length
        tint = mix(n["rain"], top, .4 - .3 * math.sin(math.pi * p))
        for k in range(length):
            yy, xx = y + k, x - k // 3
            if gy0 <= yy <= gy1 and gx0 <= xx <= gx1:
                d.point((xx, yy), fill=tint)
    # Mullions: three panes across, two down; then the sill.
    for mx in (117, 170):
        d.rectangle((mx, gy0, mx + 2, gy1), fill=frame)
        d.line((mx, gy0, mx, gy1), fill=frame_hi)
    d.rectangle((gx0, y0 + 41, gx1, y0 + 43), fill=frame)
    d.line((gx0, y0 + 41, gx1, y0 + 41), fill=frame_hi)
    d.rectangle((x0 - 4, y1 + 1, x1 + 4, y1 + 4), fill=frame)
    d.line((x0 - 4, y1 + 1, x1 + 4, y1 + 1), fill=frame_hi)
    d.line((x0 - 3, y1 + 5, x1 + 3, y1 + 5), fill=frame_lo)


def right_wall(img, d, theme, phase, dy):
    """A plant on a high shelf, its vines trailing down, and below it a shelf of books and a lantern."""
    wood, wood_hi, wood_lo, _ = WOOD[theme]
    base, glow, _, _, edge, *_ = colors("window", theme)
    lo, hi = ((70, 140, 84), (128, 194, 112)) if theme == "dark" else ((56, 124, 70), (100, 168, 92))
    metal = mix(edge, base, .3)
    # High shelf with the pot.
    sy = 40 + dy
    d.rectangle((238, sy, 279, sy + 2), fill=wood)
    d.line((238, sy, 279, sy), fill=wood_hi)
    d.line((238, sy + 2, 279, sy + 2), fill=wood_lo)
    for bx in (242, 274):
        d.line((bx, sy + 3, bx, sy + 6), fill=metal)
        d.line((bx, sy + 3, bx + 2, sy + 3), fill=metal)
    for x, y, side in ((252, sy - 14, -1), (256, sy - 16, 1), (260, sy - 15, 1), (249, sy - 12, -1),
                       (264, sy - 13, 1), (255, sy - 18, -1), (259, sy - 19, 1), (266, sy - 11, 1)):
        d.line((x, y + 1, x, sy - 10), fill=lo)
        leaf(d, x, y, side, lo, hi)
    pot, pot_hi, pot_lo = (196, 112, 76), (226, 146, 104), (140, 74, 52)
    d.rectangle((248, sy - 11, 268, sy - 10), fill=pot_lo)
    d.rectangle((249, sy - 9, 267, sy - 1), fill=pot)
    d.line((250, sy - 9, 250, sy - 1), fill=pot_hi)
    d.line((266, sy - 9, 266, sy - 1), fill=pot_lo)
    # Vines over the shelf's front: (start x, length, phase of the sway).
    for x0, length, offset in ((248, 52, 0), (252, 38, 2), (244, 30, 4), (262, 22, 1), (270, 14, 3)):
        for k in range(length):
            y = sy - 2 + k
            x = x0 + round(math.sin(k / 6 + offset) * 1.4)
            d.point((x, y), fill=lo)
            if k % 4 == 1:
                leaf(d, x, y, -1 if (k // 4 + offset) % 2 else 1, lo, hi)
    # Lower shelf: books, one leaning, and a lantern.
    by = 72 + dy
    books = [(255, 3, 13, (176, 76, 70)), (258, 4, 15, (64, 128, 104)), (262, 3, 12, (214, 168, 84)),
             (265, 3, 14, (80, 116, 168))]
    for x, w, h, color in books:
        d.rectangle((x, by - h, x + w - 1, by - 1), fill=color)
        d.line((x, by - h, x, by - 1), fill=mix(color, (255, 255, 255), .3))
        d.line((x, by - h + 2, x + w - 1, by - h + 2), fill=mix(color, (0, 0, 0), .3))
        d.line((x, by - 3, x + w - 1, by - 3), fill=mix(color, (0, 0, 0), .3))
    lantern(d, 270, by - 13, phase, theme, small=True)
    d.rectangle((252, by, 280, by + 2), fill=wood)
    d.line((252, by, 280, by), fill=wood_hi)
    d.line((252, by + 2, 280, by + 2), fill=wood_lo)
    for bx in (256, 276):
        d.line((bx, by + 3, bx, by + 6), fill=metal)
        d.line((bx, by + 3, bx + 2, by + 3), fill=metal)


def flame(phase, shift=0.):
    return .5 + .5 * math.sin(math.tau * (phase * 2 + shift))


def lantern(d, x, y, phase, theme, small=False):
    """A brass lantern with a glowing window grid. Small: 7×13; otherwise 11×17. (x, y) is the top."""
    f = flame(phase, .3 if small else 0)
    glass = mix((246, 168, 72), (255, 226, 150), f)
    hot = mix(glass, (255, 250, 230), .6)
    metal, metal_hi = (70, 52, 40), (120, 92, 66)
    w, h = (7, 13) if small else (11, 17)
    cx = x + w // 2
    d.point((cx, y), fill=metal)
    d.rectangle((cx - 1, y + 1, cx + 1, y + 1), fill=metal)
    d.rectangle((x + 1, y + 2, x + w - 2, y + 3), fill=metal_hi)
    d.rectangle((x, y + 4, x + w - 1, y + h - 3), fill=metal)
    d.rectangle((x + 1, y + 5, x + w - 2, y + h - 4), fill=glass)
    d.rectangle((x + 2, y + 6 + (0 if small else 1), x + w - 3, y + h - 5 - (0 if small else 1)), fill=hot)
    d.line((cx, y + 5, cx, y + h - 4), fill=metal)
    if not small:
        d.line((x + 1, y + 8, x + w - 2, y + 8), fill=metal)
        d.line((x + 1, y + 11, x + w - 2, y + 11), fill=metal)
    d.rectangle((x - 1, y + h - 2, x + w, y + h - 1), fill=metal_hi)
    return (cx, y + h // 2), glass


def desk(d, theme, dy):
    wood, wood_hi, wood_lo, wood_dk = WOOD[theme]
    t = DESK + dy
    d.rectangle((12, t, 266, t + 3), fill=wood_hi)          # the surface, seen from a little above
    d.line((12, t, 266, t), fill=mix(wood_hi, (255, 255, 255), .2))
    d.rectangle((10, t + 4, 268, t + 9), fill=wood)          # the front edge
    d.line((10, t + 9, 268, t + 9), fill=wood_lo)
    # Drawers at both ends; between them the open knee space.
    for x0, x1 in ((16, 50), (222, 262)):
        d.rectangle((x0, t + 10, x1, BASE_H + dy), fill=wood_lo)
        d.line((x0, t + 10, x0, BASE_H + dy), fill=wood)
        for y in (t + 12, t + 22):
            d.rectangle((x0 + 3, y, x1 - 3, y + 7), fill=wood)
            d.line((x0 + 3, y, x1 - 3, y), fill=wood_hi)
            d.line((x0 + 3, y + 7, x1 - 3, y + 7), fill=wood_dk)
            mid = (x0 + x1) // 2
            d.rectangle((mid - 2, y + 3, mid + 2, y + 4), fill=(214, 176, 96))
    d.rectangle((52, t + 10, 220, t + 11), fill=wood_dk)     # shadow under the desktop


def plant(d, dy):
    """The desk plant: broad leaves on stems of different lengths, in a terracotta pot."""
    front = {"g": (66, 146, 90), "G": (132, 204, 124), "d": (30, 78, 54)}
    back = {"g": (44, 104, 70), "G": (70, 142, 92), "d": (24, 60, 44)}
    stem = (46, 104, 64)
    t = DESK + dy
    leaves = [((16, t - 25), O.LEAF_FLIP, back), ((30, t - 26), O.LEAF, back), ((23, t - 31), O.LEAF_SMALL, back),
              ((10, t - 18), O.LEAF_FLIP, back), ((37, t - 18), O.LEAF, back),
              ((12, t - 13), O.LEAF_FLIP, front), ((35, t - 12), O.LEAF, front),
              ((19, t - 21), O.LEAF_FLIP, front), ((29, t - 20), O.LEAF, front),
              ((24, t - 27), O.LEAF_SMALL, front), ((22, t - 15), O.LEAF_DROOP, front),
              ((31, t - 13), O.LEAF_SIDE, front), ((15, t - 9), O.LEAF_SIDE, front)]
    for (x, y), art, pal in leaves:
        root = (max(23, min(31, x + 3)), t - 8)
        d.line((root, (x + 3, y + 4)), fill=stem)
    for (x, y), art, pal in leaves:
        paint(d, art, x, y, pal)
    paint(d, O.POT, 21, t - 7, {"K": (70, 36, 30), "o": (58, 40, 32), "R": (236, 140, 96),
                                "r": (180, 90, 62), "T": (200, 104, 70), "t": (156, 74, 52)})


def lamp(d, theme, phase, dy):
    """A black desk lamp, its shade tipped toward the cat. Returns the glowing opening's ends."""
    t = DESK + dy
    k, k_hi = (34, 34, 44), (84, 86, 104)
    d.rectangle((52, t - 2, 64, t + 1), fill=k)
    d.line((53, t - 2, 63, t - 2), fill=k_hi)
    d.line((58, t - 2, 55, t - 18), fill=k, width=2)
    d.line((55, t - 18, 70, t - 30), fill=k, width=2)
    d.line((57, t - 3, 54, t - 17), fill=k_hi)
    d.line((56, t - 19, 69, t - 29), fill=k_hi)
    d.rectangle((54, t - 20, 56, t - 18), fill=k_hi)
    d.polygon(((66, t - 31), (72, t - 35), (79, t - 32), (85, t - 25), (77, t - 21)), fill=k)
    d.line(((67, t - 32), (72, t - 35), (78, t - 32)), fill=k_hi)
    bulb = mix((255, 214, 120), (255, 244, 200), cyc(phase, 3))
    d.line((77, t - 21, 85, t - 25), fill=bulb, width=2)
    return (77, t - 21), (85, t - 25)


MUG = """
.KKKKKKKK...
KccccccccK..
KMLMMMMMmKK.
KMLMMMMMmK.K
KMLMMMMMmK.K
KMLMMMMMmK.K
KMLMMMMMmKK.
KMMMMMMMmK..
.KKKKKKKK...
"""


def mug(d, phase, theme, dy):
    """A white mug of coffee on the desk, 12×9, still steaming."""
    t = DESK + dy
    x, y = 127, t - 7
    d.line((x - 1, t + 2, x + 12, t + 2), fill=mix(WOOD[theme][1], (0, 0, 0), .25))
    paint(d, MUG, x, y, {"K": (70, 36, 30), "c": (92, 58, 40), "M": (226, 222, 212),
                         "L": (250, 248, 240), "m": (176, 170, 160)})
    O.steam(d, x + 4, y - 2, phase, (196, 206, 214), height=7)


def radial(light, cx, cy, r, strength):
    """Add a warm glow around (cx, cy) to the light layer, fading to nothing at radius r."""
    px = light.load()
    for y in range(max(0, cy - r), min(light.height, cy + r + 1)):
        for x in range(max(0, cx - r), min(light.width, cx + r + 1)):
            k = max(0., 1 - math.hypot(x - cx, y - cy) / r) ** 2 * strength
            if k > 0:
                old = px[x, y]
                px[x, y] = tuple(min(255, o + round(c * k)) for o, c in zip(old, WARM))


CHARACTER_SCALE = 3             # screen pixels per sprite pixel: 1.5× the scene's 2, so Gaspar reads
                                # at the size of the things around him while his pixels stay square


def character(phase):
    """Gaspar from the waist up for this moment of the loop: typing, waving, or looking at the cat."""
    if .30 <= phase < .56:
        frame = O.WAVE[min(23, 1 + int((phase - .30) / .26 * 23))]
    elif .56 <= phase < .88:
        frame = O.turn_head(O.WAVE[0], 2 if .59 <= phase < .85 else 1)
    else:
        frame = O.WAVE[0]
    frame = frame.crop((0, 0, 48, 40))
    return frame.resize((48 * CHARACTER_SCALE, 40 * CHARACTER_SCALE), Image.Resampling.NEAREST)


def scene(theme, phase, height=BASE_H):
    """One frame at screen size (2 screen pixels per art pixel), W*2 × height*2."""
    base, glow, ink, muted, edge, _, accent = colors("window", theme)
    dark = theme == "dark"
    dy = height - BASE_H
    t = DESK + dy
    # Two layers in art pixels: behind Gaspar (wall, window, chair) and in front (desk and things on it).
    back = Image.new("RGBA", (W, height))
    d = ImageDraw.Draw(back)
    front = Image.new("RGBA", (W, height))
    fd = ImageDraw.Draw(front)
    light = Image.new("RGB", back.size)
    ld = ImageDraw.Draw(light)

    wave_painting(back, d, 28, 33 + dy, theme)
    window(back, d, theme, phase, dy)
    right_wall(back, d, theme, phase, dy)
    chair, chair_hi = (40, 36, 50), (70, 64, 84)
    d.rounded_rectangle((200, t - 38, 224, t + 2), radius=5, fill=chair)
    d.line((204, t - 37, 220, t - 37), fill=chair_hi)

    desk(fd, theme, dy)
    plant(fd, dy)
    a, b = lamp(fd, theme, phase, dy)
    O.cat(fd, 92, t - 18, phase, theme, slow_blink=O.ease(phase, .66, .76, .04))
    mug(fd, phase, theme, dy)
    # The laptop, lid toward us, on a thin base.
    fd.line((144, t + 2, 189, t + 2), fill=mix(WOOD[theme][1], (0, 0, 0), .3))
    pal = O.laptop_palette(theme)
    fd.rectangle((143, t, 188, t + 1), fill=pal["O"])
    paint(fd, LID, 146, t - 20, pal | {"P": (110, 214, 190)})
    (lx, ly), glass = lantern(fd, 236, t - 15, phase, theme)

    # A heart pops up over the cat while Gaspar looks at it.
    if .62 <= phase < .84:
        s = (phase - .62) / .22
        art = O.HEART_SMALL if s < .08 else O.HEART
        if not (s > .85 and int(s * 40) % 2):
            hx = 105 if art is O.HEART else 106          # centred over the cat's head
            paint(fd, art, hx, t - 30 - round(s * 4),
                  {"K": (110, 24, 48), "R": (238, 72, 96), "r": (186, 42, 70), "W": (255, 206, 214)})

    # Light: the lamp's cone and pool on the desk, the lanterns' halos. Screen-blended at the end.
    strength = (.42 if dark else .18) * (.88 + .12 * cyc(phase, 3))
    tone = lambda k: tuple(round(c * strength * k) for c in WARM)
    for grow, k in ((8, .25), (4, .4), (0, .6)):
        ld.polygon(((a[0] - grow // 2, a[1]), (b[0] + grow // 2, b[1] - grow // 3),
                    (124 + grow, t + 1), (70 - grow, t + 1)), fill=tone(k))
    ld.ellipse((68, t - 3, 128, t + 5), fill=tone(.8))
    ld.ellipse((80, t - 1, 118, t + 3), fill=tone(1.2))
    for (cx, cy), r, f in (((lx, ly), 22, flame(phase)), ((273, 72 + dy - 7), 15, flame(phase, .3))):
        radial(light, cx, cy, r, (.42 if dark else .16) * (.8 + .2 * f))

    # Put it together at screen size: the back, Gaspar at 1.5×, the front; then the light.
    size = (W * 2, height * 2)
    img = back.resize(size, Image.Resampling.NEAREST)
    gaspar = character(phase)
    # His face (sprite column 23) centred at art x 192; his waist just below the desk's surface.
    img.alpha_composite(gaspar, (2 * 192 - 23 * CHARACTER_SCALE, 2 * (t + 3) - gaspar.height))
    img.alpha_composite(front.resize(size, Image.Resampling.NEAREST))
    light = light.resize(size, Image.Resampling.NEAREST)
    lit = ImageChops.screen(img.convert("RGB"), light)
    # Light falls on the wall too, so the pools show beyond the drawn things.
    out = Image.new("RGBA", size)
    out.paste(lit, mask=img.getchannel("A"))
    glow_layer = Image.new("RGBA", size, WARM + (0,))
    glow_layer.putalpha(light.convert("L").point(lambda v: min(255, v * 3) // 3))
    under = Image.new("RGBA", size)
    under.alpha_composite(glow_layer)
    under.alpha_composite(out)
    return under
