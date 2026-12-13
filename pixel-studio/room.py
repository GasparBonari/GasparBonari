"""The room: the Rainy Window room after hours, with the projects on the wall.

A "Selected projects" heading over three framed paintings (the projects) under picture lamps. Below
them a "Tech stack" heading over five panels, one per group, holding the stack as game cartridges;
one at a time a cartridge slides out and its name pops up under the panel. The after-hours room
sits on the floor. render(...) draws one frame; generate-profile.py stacks it under the banner.
"""

from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageEnhance

import after_hours as F    # the room after hours, for the floor
import pixelfont
import stack_icons as B    # stack icons and groups, for the panels

HERE = Path(__file__).resolve().parent
SOURCES = HERE / "sources"
mix, colors = F.mix, F.colors

# (title on the nameplate, the line under it, screenshot, crop box, letterbox instead of crop)
# The README links each painting to its repo, in this order.
PROJECTS = [
    ("A World of My Own", "3D pixel-art portfolio", "island.webp", (106, 0, 932, 516), False),
    ("SURFBIT", "surf shop & beach town", "surfbit.webp", (60, 0, 610, 344), False),
    # Mostly black space: show the whole screen, padded with black, and lift it a little.
    ("ExoAstroverse", "3D solar system", "exoastroverse.webp", (0, 0, 660, 367), True),
]

W, MARGIN = 512, 16             # logical pixels; the after-hours strip (480 wide) sits MARGIN in
FRAMES, FRAME_MS = 192, 90      # three footer loops (64 frames each); the selector walks all 18 tools

# Two layouts. On a phone the room shrinks to about a third, so text there is drawn twice as large:
# headings, nameplates on up to two lines and the cartridge's name label, and no description lines.
# `projects` is where the clickable paintings start: the heading row above them has to stay taller
# than GitHub's 24px line box at the narrowest width each layout is shown at.
LAYOUTS = {
    "desktop": {"text": 1, "descriptions": True, "heading": 16, "projects": 30},
    "phone": {"text": 2, "descriptions": False, "heading": 18, "projects": 42},
}
PHONE_TITLES = {"A World of My Own": ["A World", "of My Own"], "SURFBIT": ["SURFBIT"],
                "ExoAstroverse": ["Exo", "Astroverse"]}

FRAME_W, FRAME_H, BORDER = 132, 87, 6   # painting frames; the inner picture is 120×75 (16:10)
WOOD = {"dark": ((122, 86, 58), (160, 118, 80), (78, 52, 36)),
        "light": ((150, 106, 70), (188, 144, 102), (104, 70, 46))}
BRASS, BRASS_HI, BRASS_LO, ENGRAVE = (222, 184, 102), (246, 214, 140), (150, 112, 52), (64, 42, 20)
SHADE, BULB = (58, 64, 78), (255, 232, 178)
CART = [(92, 104, 120), (64, 118, 126), (104, 86, 134), (140, 96, 76), (76, 116, 88)]
SHORT = ["LANGUAGES", "FRONTEND", "BACKEND", "TESTING", "DEVOPS"]
TOOLS = [(g, name, make) for g, (_, tools) in enumerate(g for row in B.GROUPS for g in row)
         for name, make in tools]
CART_W, CART_GAP, PANEL_GAP, PANEL_MIN = 22, 2, 4, 64
PANEL_H = 54                    # header 15, then the cartridges standing on a ledge

# Small icons beside the headings and panel captions, drawn in the accent colour.
ICONS = {
    "gamepad": ["..#######..", ".#.......#.", "#..#...#..#", "#.###.#.#.#",
                "#..#...#..#", "#..#####..#", ".##.....##."],
    "monitor": ["#########", "#.......#", "#.......#", "#.......#", "#########", "...###...", "..#####.."],
    "database": [".#####.", "#.....#", ".#####.", "#.....#", ".#####.", "#.....#", ".#####."],
    "flask": [".#####.", "..#.#..", "..#.#..", ".#...#.", "#.....#", "#.###.#", ".#####."],
    "gear": ["..#.#..", ".#####.", "##...##", ".#...#.", "##...##", ".#####.", "..#.#.."],
}
GROUP_ICONS = ["code", "monitor", "database", "flask", "gear"]


def icon(name, color, scale=1):
    """A heading icon. "code" is </> in the font, "code-box" the same inside a frame."""
    if name.startswith("code"):
        boxed = name == "code-box"
        pad = 2 if boxed else 0
        img = Image.new("RGBA", (pixelfont.width("</>") + 2 * pad, 7 + 2 * pad))
        pixelfont.draw(img, "</>", pad, pad, color)
        if boxed:
            ImageDraw.Draw(img).rectangle((0, 0, img.width - 1, img.height - 1), outline=color)
            img.putpixel((0, 0), (0, 0, 0, 0))
            img.putpixel((img.width - 1, 0), (0, 0, 0, 0))
            img.putpixel((0, img.height - 1), (0, 0, 0, 0))
            img.putpixel((img.width - 1, img.height - 1), (0, 0, 0, 0))
    else:
        rows = ICONS[name]
        img = Image.new("RGBA", (len(rows[0]), len(rows)))
        for y, row in enumerate(rows):
            for x, cell in enumerate(row):
                if cell == "#":
                    img.putpixel((x, y), tuple(color[:3]) + (255,))
    return img.resize((img.width * scale, img.height * scale), Image.Resampling.NEAREST)


def nameplate_size(title, k):
    """(width, height) of a painting's nameplate."""
    if k == 1:
        label = title + " ↗"
        return pixelfont.width(label) + len(label) + 20, 17     # bold text, room for the rivets
    lines = PHONE_TITLES[title]
    lines = lines[:-1] + [lines[-1] + " ↗"]
    return 9 + max(pixelfont.width(line) for line in lines) * 2 + 9, 6 + len(lines) * 18 + 3


def geometry(layout):
    """Derived positions for a layout, top to bottom, and the full height."""
    L = dict(LAYOUTS[layout])
    k = L["text"]
    L["frame_y"] = L["projects"] + 14                       # the picture lamp hangs above the frame
    L["plate_y"] = L["frame_y"] + FRAME_H + 6
    plate_h = max(nameplate_size(title, k)[1] for title, *_ in PROJECTS)
    bottom = L["plate_y"] + plate_h + (13 if L["descriptions"] else 0)
    L["projects_end"] = bottom + 5                          # where the clickable paintings stop
    L["stack_heading"] = L["projects_end"] + 18             # a clear gap between the sections
    L["top"] = L["stack_heading"] - 2                       # everything from here down is redrawn each frame
    L["panel_y"] = L["stack_heading"] + 7 * k + 12
    L["cart_y"] = L["panel_y"] + 21
    L["plank_y"] = L["cart_y"] + 28
    L["tip_y"] = L["panel_y"] + PANEL_H + 4
    L["footer_y"] = L["tip_y"] + 11 * k + 16
    L["h"] = L["footer_y"] + F.H
    return L


def painting_spots():
    """Centre x of each painting."""
    return [W // 2 - 168, W // 2, W // 2 + 168]


def painting_extents(L):
    """(left, right) of each painting with its nameplate and description, for the clickable pieces."""
    out = []
    for cx, (title, line, *_rest) in zip(painting_spots(), PROJECTS):
        half = max(FRAME_W, nameplate_size(title, L["text"])[0] + 2,
                   pixelfont.width(line) if L["descriptions"] else 0) // 2 + 1
        out.append((cx - half, cx + half))
    return out


def heading(img, text, icon_name, y, k, theme):
    """A section heading: icon and spaced caps in the middle, a thin rule out to each side."""
    _, glow, ink, _, edge, _, accent = colors("window", theme)
    mark = icon(icon_name, accent, k)
    gap = 5 * k
    total = mark.width + gap + pixelfont.spaced_width(text, k, 2)
    x = (W - total) // 2
    img.alpha_composite(mark, (x, y + (7 * k - mark.height) // 2))
    end = pixelfont.draw_spaced(img, text, x + mark.width + gap, y, ink, k, 2)
    d = ImageDraw.Draw(img)
    rule = mix(glow, edge, .9)
    mid = y + 7 * k // 2
    d.line((24, mid, x - 8 * k, mid), fill=rule)
    d.line((end + 8 * k, mid, W - 25, mid), fill=rule)


def nameplate(img, d, cx, y, title, L, theme):
    """A brass plate with the title engraved, and ↗ because the painting links to the project:
    rounded corners, a bevel (light along the top, dark along the bottom), a rivet in each corner."""
    k = L["text"]
    tw, th = nameplate_size(title, k)
    px = cx - tw // 2
    x1, y1 = px + tw - 1, y + th - 1
    _, glow, *_ = colors("window", theme)
    rim = mix(BRASS_LO, (0, 0, 0), .25)
    d.rectangle((px + 2, y1 + 1, x1 - 1, y1 + 2), fill=mix(glow, (0, 0, 0), .35))      # drop shadow
    d.rectangle((px + 1, y, x1 - 1, y1), fill=rim)                                   # rim, corners cut
    d.rectangle((px, y + 1, x1, y1 - 1), fill=rim)
    d.rectangle((px + 1, y + 1, x1 - 1, y1 - 1), fill=BRASS_LO)                     # bevel
    d.rectangle((px + 1, y + 1, x1 - 2, y1 - 2), fill=BRASS_HI)
    d.rectangle((px + 2, y + 2, x1 - 2, y1 - 2), fill=BRASS)
    d.line((px + 2, y1 - 2, x1 - 2, y1 - 2), fill=mix(BRASS, BRASS_LO, .5))
    for rx, ry in ((px + 3, y + 3), (x1 - 3, y + 3), (px + 3, y1 - 3), (x1 - 3, y1 - 3)):
        d.point((rx, ry), fill=BRASS_LO)
        d.point((rx - 1, ry - 1), fill=BRASS_HI)
    if k == 1:
        label = title + " ↗"
        lw = pixelfont.width(label) + len(label)
        pixelfont.draw_scaled(img, label, cx - lw // 2, y + 5, ENGRAVE, 1, bold=True)
        return
    lines = PHONE_TITLES[title][:-1] + [PHONE_TITLES[title][-1] + " ↗"]
    for i, line in enumerate(lines):
        lw = pixelfont.width(line) * 2
        pixelfont.draw_scaled(img, line, cx - lw // 2, y + 6 + i * 18, ENGRAVE, 2)


def lamp_glow(light, cx, top, strength, rows=56):
    """The warm pool under a picture lamp, widening as it falls and fading to the sides and the foot."""
    px = light.load()
    for k in range(rows):
        spread = 5 + k * 1.6
        fall = 1 - k / rows
        for x in range(int(cx - spread), int(cx + spread) + 1):
            side = 1 - abs(x - cx) / spread
            level = int(strength * fall * min(1, side * 2.5))
            if level > 0 and 0 <= x < light.width:
                px[x, top + k] = (level, round(level * .8), round(level * .5))


def wall(theme, L):
    """The static top: the projects heading, picture lamps, framed paintings and their nameplates."""
    _, glow, _, muted, edge, _, _ = colors("window", theme)
    wood, wood_hi, wood_lo = WOOD[theme]
    img = Image.new("RGBA", (W, L["h"]), glow + (255,))
    d = ImageDraw.Draw(img)
    heading(img, "SELECTED PROJECTS", "gamepad", L["heading"], L["text"], theme)
    light = Image.new("RGB", img.size)
    fy = L["frame_y"]
    for cx, (title, line, *_rest) in zip(painting_spots(), PROJECTS):
        # A picture lamp: a little mount, a hood, the bulb line and the warm pool it throws down.
        ly = fy - 10
        d.rectangle((cx - 1, ly, cx + 1, ly + 1), fill=mix(SHADE, edge, .5))
        d.polygon(((cx - 3, ly + 2), (cx + 3, ly + 2), (cx + 6, ly + 5), (cx - 6, ly + 5)), fill=SHADE)
        d.line((cx - 2, ly + 2, cx + 2, ly + 2), fill=mix(SHADE, (255, 255, 255), .25))
        d.line((cx - 5, ly + 6, cx + 5, ly + 6), fill=BULB)
        lamp_glow(light, cx, ly + 7, 44 if theme == "dark" else 24)
        x = cx - FRAME_W // 2
        # Frame with a bevel: light top-left, dark bottom-right, a dark inner lip.
        d.rectangle((x, fy, x + FRAME_W - 1, fy + FRAME_H - 1), fill=wood)
        d.line((x, fy, x + FRAME_W - 1, fy), fill=wood_hi)
        d.line((x, fy, x, fy + FRAME_H - 1), fill=wood_hi)
        d.line((x + 1, fy + FRAME_H - 1, x + FRAME_W - 1, fy + FRAME_H - 1), fill=wood_lo)
        d.line((x + FRAME_W - 1, fy + 1, x + FRAME_W - 1, fy + FRAME_H - 1), fill=wood_lo)
        d.rectangle((x + BORDER - 1, fy + BORDER - 1, x + FRAME_W - BORDER, fy + FRAME_H - BORDER), fill=wood_lo)
        # A soft shadow on the wall under the frame.
        d.line((x + 2, fy + FRAME_H, x + FRAME_W + 1, fy + FRAME_H), fill=mix(glow, (0, 0, 0), .25))
        d.line((x + FRAME_W, fy + 2, x + FRAME_W, fy + FRAME_H), fill=mix(glow, (0, 0, 0), .25))
        nameplate(img, d, cx, L["plate_y"], title, L, theme)
        if L["descriptions"]:
            th = nameplate_size(title, 1)[1]
            pixelfont.draw(img, line, cx - pixelfont.width(line) // 2, L["plate_y"] + th + 5, muted)
    lit = ImageChops.screen(img.convert("RGB"), light)
    return lit.convert("RGBA")


def panels():
    """(left, width, tools) of each group's panel, in the order of SHORT."""
    groups = []
    for g in range(len(SHORT)):
        members = [i for i, tool in enumerate(TOOLS) if tool[0] == g]
        groups.append((max(PANEL_MIN, len(members) * (CART_W + CART_GAP) - CART_GAP + 12), members))
    x = (W - sum(w for w, _ in groups) - PANEL_GAP * (len(groups) - 1)) // 2
    out = []
    for w, members in groups:
        out.append((x, w, members))
        x += w + PANEL_GAP
    return out


def cartridge(img, d, x, y, plank_y, g, make, page):
    """A game cartridge standing on the ledge, its icon on the label."""
    body = CART[g]
    dark, light = mix(body, (0, 0, 0), .35), mix(body, (255, 255, 255), .25)
    d.rectangle((x, y, x + CART_W - 1, plank_y - 1), fill=body)
    d.line((x, y, x + CART_W - 1, y), fill=light)
    d.line((x, y, x, plank_y - 1), fill=light)
    d.line((x + CART_W - 1, y + 1, x + CART_W - 1, plank_y - 1), fill=dark)
    for gx in range(x + 4, x + 18, 3):  # grip ridges
        d.line((gx, y + 2, gx, y + 4), fill=dark)
    d.rectangle((x + 2, y + 7, x + 19, y + 25), fill=page)
    img.alpha_composite(make, (x + 3, y + 9))


def shelf(img, theme, sel, lift, L):
    """The tech stack: a heading, then a panel per group with its cartridges; the selected one is
    pulled up and its name pops up under the panel."""
    t = B.THEMES[theme]
    base, glow, _, muted, edge, _, accent = colors("window", theme)
    wood, wood_hi, wood_lo = WOOD[theme]
    k = L["text"]
    heading(img, "TECH STACK", "code-box", L["stack_heading"], k, theme)
    d = ImageDraw.Draw(img)
    py, ph = L["panel_y"], PANEL_H
    fill = mix(glow, base, .4)
    spots = {}
    for g, (px, pw, members) in enumerate(panels()):
        on = TOOLS[sel][0] == g
        d.rounded_rectangle((px, py, px + pw - 1, py + ph - 1), radius=3, fill=fill,
                            outline=mix(edge, accent, .55) if on else edge)
        # Caption: icon and spaced caps, centred, over a thin divider.
        color = accent if on else muted
        mark = icon(GROUP_ICONS[g], color)
        tw = mark.width + 4 + pixelfont.spaced_width(SHORT[g])
        tx = px + (pw - tw) // 2
        img.alpha_composite(mark, (tx, py + 4))
        pixelfont.draw_spaced(img, SHORT[g], tx + mark.width + 4, py + 4, color)
        d.line((px + 3, py + 14, px + pw - 4, py + 14), fill=mix(fill, edge, .7))
        # The cartridges on a little wooden ledge.
        x = px + (pw - (len(members) * (CART_W + CART_GAP) - CART_GAP)) // 2
        for i in members:
            _, _, make = TOOLS[i]
            y = L["cart_y"] - (lift if i == sel else 0)
            cartridge(img, d, x, y, L["plank_y"], g, make(t), t["page"])
            spots[i] = x
            x += CART_W + CART_GAP
        d.rectangle((px + 3, L["plank_y"], px + pw - 4, L["plank_y"] + 2), fill=wood)
        d.line((px + 3, L["plank_y"], px + pw - 4, L["plank_y"]), fill=wood_hi)
        d.line((px + 3, L["plank_y"] + 2, px + pw - 4, L["plank_y"] + 2), fill=wood_lo)
    if lift == 4:
        label = TOOLS[sel][1].lower()
        mid = spots[sel] + CART_W // 2
        tw = pixelfont.width(label) * k + 8 * k
        tx = max(4, min(W - tw - 4, mid - tw // 2))
        top = L["tip_y"]
        d.rectangle((tx, top, tx + tw - 1, top + 11 * k - 1), fill=t["ink"])
        d.line((mid - 1, top - 1, mid + 1, top - 1), fill=t["ink"])
        d.point((mid, top - 2), fill=t["ink"])
        pixelfont.draw_scaled(img, label, tx + 4 * k, top + 2 * k, t["page"], k)


def floor_strip(theme, phase):
    """The after-hours strip, widened to W: plain wall at the sides, and the floor carried on."""
    scene = F.scene(theme, phase)
    _, glow, *_ = colors("window", theme)
    strip = Image.new("RGBA", (W, F.H), glow + (255,))
    strip.alpha_composite(scene, (MARGIN, 0))
    top = F.FLOOR - 2                                       # the skirting board, then the floor
    floor = scene.crop((2, top, 2 + MARGIN, F.H))           # the floor repeats every 18px
    strip.alpha_composite(floor, (0, top))
    # The right end carries the boards on from x 480; x 12 is the same spot in the pattern, clear of the plant.
    strip.alpha_composite(scene.crop((480 % 18, top, 480 % 18 + MARGIN, F.H)), (W - MARGIN, top))
    return strip


def room(theme, phase, sel, lift, top, L):
    """The whole room at logical size for one frame."""
    img = top.copy()
    _, glow, *_ = colors("window", theme)
    ImageDraw.Draw(img).rectangle((0, L["top"], W, L["h"]), fill=glow)
    img.alpha_composite(floor_strip(theme, phase), (0, L["footer_y"]))
    shelf(img, theme, sel, lift, L)
    return img


def finish(art, theme, scale, card=True):
    """Upscale, round the corners and add the thin outline, like the banner (card=False: upscale only)."""
    edge = colors("window", theme)[4]
    size = (art.width * scale, art.height * scale)
    out = art.resize(size, Image.Resampling.NEAREST)
    if not card:
        return out
    mask = Image.new("L", size)
    radius = 17 * scale // 2
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, size[0] - 1, size[1] - 1), radius=radius, fill=255)
    out.putalpha(mask)
    ImageDraw.Draw(out).rounded_rectangle((scale // 2, scale // 2, size[0] - 1 - scale // 2, size[1] - 1 - scale // 2),
                                          radius=radius, outline=edge, width=scale // 2)
    return out


def render(theme, phase, sel, lift, top, L, scale, card=True):
    """One frame of the room at `scale`, with each screenshot pasted at full resolution."""
    image = finish(room(theme, phase, sel, lift, top, L), theme, scale, card)
    inner_w, inner_h = FRAME_W - 2 * BORDER, FRAME_H - 2 * BORDER + 1
    for cx, (_, _, source, box, letterbox) in zip(painting_spots(), PROJECTS):
        shot = picture(source, box, letterbox, (inner_w * scale, inner_h * scale))
        image.paste(shot, ((cx - FRAME_W // 2 + BORDER) * scale, (L["frame_y"] + BORDER) * scale))
    return image


@lru_cache(maxsize=None)
def picture(source, box, letterbox, size):
    """The screenshot for a painting: cropped to fill, or fitted on black and brightened."""
    shot = Image.open(SOURCES / source).convert("RGB").crop(box)
    if not letterbox:
        return shot.resize(size, Image.Resampling.LANCZOS)
    scale = min(size[0] / shot.width, size[1] / shot.height)
    shot = shot.resize((round(shot.width * scale), round(shot.height * scale)), Image.Resampling.LANCZOS)
    shot = ImageEnhance.Brightness(shot).enhance(1.35)
    canvas = Image.new("RGB", size, (0, 0, 0))
    canvas.paste(shot, ((size[0] - shot.width) // 2, (size[1] - shot.height) // 2))
    return canvas


def selector(index):
    """Which tool is out, and how far: frames split evenly over the 18 tools, easing up and down."""
    sel = index * len(TOOLS) // FRAMES
    start = -(-sel * FRAMES // len(TOOLS))
    end = -(-(sel + 1) * FRAMES // len(TOOLS)) - 1
    lift = 2 if index in (start, end) else 4
    return sel, lift
