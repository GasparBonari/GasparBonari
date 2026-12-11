"""Pixel icons for the stack (16×16) and the link icons, with the theme palette they were drawn for.

Used by generate-room.py (the cartridge shelf) and generate-banner.py (the link menu).
"""

import math

from PIL import Image, ImageDraw

# Same palette as the Rainy Window banner.
THEMES = {
    "dark": {"panel": (23, 43, 59), "edge": (59, 86, 103), "ink": (241, 248, 251),
             "muted": (169, 194, 206), "page": (16, 25, 36), "accent": (159, 230, 208)},
    "light": {"panel": (226, 241, 242), "edge": (179, 203, 207), "ink": (28, 52, 64),
              "muted": (70, 98, 113), "page": (237, 245, 245), "accent": (40, 121, 105)},
}

# ── 16×16 pixel icons ───────────────────────────────────────────────────────

GLYPHS = {
    "T": ["###", ".#.", ".#.", ".#.", ".#."],
    "S": ["###", "#..", "###", "..#", "###"],
    "J": ["..#", "..#", "..#", "#.#", "###"],
}


def blank():
    return Image.new("RGBA", (16, 16))


def text3x5(px, word, x, y, color):
    for i, ch in enumerate(word):
        for r, row in enumerate(GLYPHS[ch]):
            for c, key in enumerate(row):
                if key == "#":
                    px[x + i * 4 + c, y + r] = color + (255,)


def from_map(rows, palette):
    img = blank()
    px = img.load()
    for y, row in enumerate(rows):
        for x, key in enumerate(row):
            if key in palette:
                px[x, y] = palette[key] + (255,)
    return img


def icon_react(_=None):
    img = blank()
    px = img.load()
    cyan = (97, 218, 251, 255)
    for rot in (0, 60, 120):
        r = math.radians(rot)
        for step in range(720):
            t = math.radians(step / 2)
            x = 7.5 + 7.2 * math.cos(t) * math.cos(r) - 2.7 * math.sin(t) * math.sin(r)
            y = 7.5 + 7.2 * math.cos(t) * math.sin(r) + 2.7 * math.sin(t) * math.cos(r)
            px[round(x), round(y)] = cyan
    for x, y in ((7, 7), (8, 7), (7, 8), (8, 8)):
        px[x, y] = cyan
    return img


def icon_typescript(_=None):
    img = blank()
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((0, 0, 15, 15), radius=2, fill=(49, 120, 198))
    text3x5(img.load(), "TS", 7, 9, (255, 255, 255))
    return img


def icon_node(_=None):
    green, dark = (95, 160, 78), (60, 110, 50)
    img = blank()
    d = ImageDraw.Draw(img)
    d.polygon(((7.5, 0), (14.5, 4), (14.5, 11), (7.5, 15), (0.5, 11), (0.5, 4)), fill=green)
    d.line(((7.5, 15), (14.5, 11)), fill=dark)
    text3x5(img.load(), "JS", 4, 5, (255, 255, 255))
    return img


def icon_python(_=None):
    return from_map([
        "................",
        ".....BBBBBB.....",
        "....BwBBBBBB....",
        "....BBBBBBBB....",
        "........BBBB....",
        "..BBBBBBBBBB.YY.",
        ".BBBBBBBBBBB.YYY",
        ".BBBBBBBBBB.YYYY",
        ".BBBB.YYYYYYYYYY",
        ".BBB.YYYYYYYYYYY",
        "..BB.YYYYYYYYYY.",
        "....YYYY........",
        "....YYYYYYYY....",
        "....YYYYYYwY....",
        ".....YYYYYY.....",
        "................",
    ], {"B": (55, 118, 171), "Y": (255, 212, 59), "w": (255, 255, 255)})


def icon_docker(_=None):
    return from_map([
        "................",
        "........cc......",
        "........cc......",
        "....cc.cc.cc....",
        "....cc.cc.cc....",
        ".cc.cc.cc.cc.cc.",
        ".cc.cc.cc.cc.cc.",
        "..............W.",
        "WWWWWWWWWWWWWWWW",
        "WWWWWWWWWWWWWWW.",
        ".WWWWWwWWWWWWW..",
        "..WWWWWWWWWWW...",
        "...WWWWWWWWW....",
        ".....WWWWW......",
        "................",
        "................",
    ], {"W": (36, 150, 237), "c": (36, 150, 237), "w": (255, 255, 255)})


def icon_javascript(_):
    img = blank()
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, 15, 15), fill=(247, 223, 30))
    text3x5(img.load(), "JS", 7, 9, (20, 20, 20))
    return img


def icon_html(_):
    """HTML/CSS: an orange shield with a white </>."""
    img = from_map([
        "................",
        ".OOOOOOOOOOOOOO.",
        ".OOOOOOOOOOOOOO.",
        ".OOOOOOOOOOOOOO.",
        ".OOOOOOOOOwOOOO.",
        ".OOOOwOOOOwOOOO.",
        ".OOOwOOOOwOwOOO.",
        ".OOwOOOOOwOOwOO.",
        ".OOOwOOOwOOwOOO.",
        ".OOOOwOOwOOOOOO.",
        "..OOOOOOwOOOOO..",
        "..OOOOOOOOOOOO..",
        "...OOOOOOOOOO...",
        "....OOOOOOOO....",
        "......OOOO......",
        "................",
    ], {"O": (227, 76, 38), "w": (255, 255, 255)})
    return img


def icon_next(t):
    """Next.js: a dark disc with a white N, ringed so it shows on dark pages."""
    img = blank()
    d = ImageDraw.Draw(img)
    d.ellipse((0, 0, 15, 15), fill=(0, 0, 0), outline=t["muted"])
    white = (255, 255, 255)
    d.line((5, 4, 5, 11), fill=white)
    d.line((5, 4, 10, 11), fill=white)
    d.line((10, 4, 10, 8), fill=white)
    return img


def icon_vue(_):
    return from_map([
        "................",
        "................",
        "GGGGGG....GGGGGG",
        ".GGGGGDDDDGGGGG.",
        ".GGGGGGDDGGGGGG.",
        "..GGGDGDDGDGGG..",
        "..GGGDDGGDDGGG..",
        "...GGDDGGDDGG...",
        "...GGGDDDDGGG...",
        "....GGDDDDGG....",
        "....GGGDDGGG....",
        ".....GGDDGG.....",
        ".....GGGGGG.....",
        "......GGGG......",
        "......GGGG......",
        "................",
    ], {"G": (65, 184, 131), "D": (53, 73, 94)})


def icon_react_native(_):
    """React Native: a small atom inside a phone outline."""
    img = blank()
    d = ImageDraw.Draw(img)
    cyan = (97, 218, 251)
    d.rounded_rectangle((3, 0, 12, 15), radius=2, outline=cyan)
    d.line((6, 13, 9, 13), fill=cyan)
    px = img.load()
    for rot in (0, 60, 120):
        r = math.radians(rot)
        for step in range(360):
            u = math.radians(step)
            x = 7.5 + 3.6 * math.cos(u) * math.cos(r) - 1.4 * math.sin(u) * math.sin(r)
            y = 6.5 + 3.6 * math.cos(u) * math.sin(r) + 1.4 * math.sin(u) * math.cos(r)
            px[round(x), round(y)] = cyan + (255,)
    return img


def icon_tailwind(_):
    """Tailwind: two cyan waves, upper left and lower right."""
    return from_map([
        "................",
        "................",
        "................",
        "......CCCC......",
        "....CCCCCCCC....",
        "..CCC.....CCCC.C",
        "CCC.........CCC.",
        "................",
        "................",
        "......CCCC......",
        "....CCCCCCCC....",
        "..CCC.....CCCC.C",
        "CCC.........CCC.",
        "................",
        "................",
        "................",
    ], {"C": (56, 189, 248)})


def icon_three(t):
    """Three.js: a right triangle split into smaller triangles."""
    return from_map([
        "#...............",
        "##..............",
        "#.#.............",
        "#..#............",
        "#...#...........",
        "#....#..........",
        "#.....#.........",
        "########........",
        "##.....##.......",
        "#.#....#.#......",
        "#..#...#..#.....",
        "#...#..#...#....",
        "#....#.#....#...",
        "#.....##.....#..",
        "###############.",
        "................",
    ], {"#": t["ink"]})


def icon_express(t):
    """Express: its "ex" wordmark."""
    return from_map([
        "................",
        "................",
        "................",
        "................",
        "................",
        "..###...#...#...",
        ".#...#...#.#....",
        ".#####....#.....",
        ".#........#.....",
        ".#...#...#.#....",
        "..###...#...#...",
        "................",
        "................",
        "................",
        "................",
        "................",
    ], {"#": t["ink"]})


def icon_mongodb(_):
    """MongoDB: a green leaf with a light stem."""
    return from_map([
        ".......s........",
        "......GsG.......",
        ".....GGsGG......",
        ".....GGsGGG.....",
        "....GGGsGGG.....",
        "....GGGsGGGG....",
        "....GGGsGGGG....",
        "....GGGsGGGG....",
        "....GGGsGGG.....",
        ".....GGsGGG.....",
        ".....GGsGG......",
        "......GsG.......",
        ".......s........",
        ".......s........",
        ".......s........",
        "................",
    ], {"G": (77, 179, 61), "s": (180, 220, 160)})


def icon_jest(_):
    """Jest: three dots above a J."""
    return from_map([
        "................",
        "..RR..RR..RR....",
        "..RR..RR..RR....",
        "................",
        "..........RR....",
        "..........RR....",
        "..........RR....",
        "..........RR....",
        "..........RR....",
        "..RR......RR....",
        "..RR......RR....",
        "..RRR....RRR....",
        "...RRRRRRRR.....",
        "....RRRRRR......",
        "................",
        "................",
    ], {"R": (194, 19, 83)})


def icon_cypress(t):
    """Cypress: "cy" in a ring."""
    img = blank()
    d = ImageDraw.Draw(img)
    d.ellipse((0, 0, 15, 15), outline=t["ink"])
    px = img.load()
    green = (105, 211, 167, 255)
    for x, y in ((4, 6), (5, 5), (6, 5), (3, 7), (3, 8), (4, 9), (5, 10), (6, 10)):
        px[x, y] = green
    for x, y in ((9, 5), (9, 6), (10, 7), (11, 8), (13, 5), (13, 6), (12, 7), (11, 9), (10, 10), (9, 11)):
        px[x, y] = green
    return img


def icon_nginx(_):
    img = blank()
    d = ImageDraw.Draw(img)
    d.polygon(((7.5, 0), (14.5, 4), (14.5, 11), (7.5, 15), (0.5, 11), (0.5, 4)), fill=(0, 150, 57))
    white = (255, 255, 255)
    d.line((5, 4, 5, 11), fill=white)
    d.line((5, 4, 10, 11), fill=white)
    d.line((10, 4, 10, 11), fill=white)
    return img


def icon_git(_):
    """Git: an orange diamond with a white branch."""
    img = blank()
    d = ImageDraw.Draw(img)
    d.polygon(((7.5, 0), (15, 7.5), (7.5, 15), (0, 7.5)), fill=(240, 80, 50))
    white = (255, 255, 255)
    d.line((5, 4, 10, 9), fill=white)
    d.line((7, 6, 7, 11), fill=white)
    for x, y in ((5, 4), (10, 9), (7, 11)):
        d.rectangle((x - 1, y - 1, x, y), fill=white)
    return img


def icon_globe(color):
    img = blank()
    d = ImageDraw.Draw(img)
    d.ellipse((1, 1, 14, 14), outline=color)
    d.ellipse((5, 1, 10, 14), outline=color)
    d.line((1, 7, 14, 7), fill=color)
    d.line((2, 4, 13, 4), fill=color)
    d.line((2, 11, 13, 11), fill=color)
    return img


def icon_linkedin():
    img = blank()
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((0, 0, 15, 15), radius=2, fill=(10, 102, 194))
    white = (255, 255, 255)
    d.rectangle((3, 3, 4, 4), fill=white)
    d.rectangle((3, 6, 4, 12), fill=white)
    d.rectangle((6, 6, 7, 12), fill=white)
    d.rectangle((8, 6, 11, 7), fill=white)
    d.rectangle((11, 8, 12, 12), fill=white)
    return img


# ── The stack, in groups ────────────────────────────────────────────────────

GROUPS = [
    [("Languages", [("JavaScript", icon_javascript), ("TypeScript", icon_typescript),
                    ("Python", icon_python), ("HTML/CSS", icon_html)]),
     ("Frontend", [("React", icon_react), ("Next.js", icon_next), ("Vue.js", icon_vue),
                   ("React Native", icon_react_native), ("Tailwind", icon_tailwind), ("Three.js", icon_three)])],
    [("Backend and data", [("Node.js", icon_node), ("Express", icon_express), ("MongoDB", icon_mongodb)]),
     ("Testing", [("Jest", icon_jest), ("Cypress", icon_cypress)]),
     ("DevOps and tools", [("Docker", icon_docker), ("Nginx", icon_nginx), ("Git", icon_git)])],
]
