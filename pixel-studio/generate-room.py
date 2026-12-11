"""The README's main scene: the Rainy Window room after hours, now with the projects on the wall.

Three framed paintings (the projects) hang under spotlights. Below them a shelf holds the stack as
game cartridges, one sliding out at a time with its name. The footer's room sits on the floor.

The room is cut into pieces so each painting can link to its repo:
  assets/room/painting-<n>-<theme>.webp  three static slices of the top band (30% · 40% · 30%)
  assets/room/floor-<theme>.webp         the animated rest of the room
Each also comes as a -phone version with larger text, which the README picks on narrow screens.

Run: python3 generate-room.py
"""

from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageEnhance

import after_hours as F    # the room after hours, for the floor
import pixelfont
import stack_icons as B    # stack icons and groups, for the shelf

HERE = Path(__file__).resolve().parent
OUTPUT = HERE.parent / "assets" / "room"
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

W = 480                         # logical pixels
HI, LO = 4, 2                   # paintings export at 4× (sharp screenshots), the animated floor at 2×
CUTS = (0, 144, 336, 480)       # slice edges: 30% · 40% · 30%
FRAMES, FRAME_MS = 192, 90      # three footer loops (64 frames each); the shelf selector walks all 18 tools

# Two layouts. On a phone the room shrinks to about a third, so text there is drawn twice as large:
# nameplates on up to two lines, the cartridge's name label, and no description lines.
LAYOUTS = {
    "desktop": {"top": 136, "cart_y": 156, "footer_gap": 30, "text": 1, "descriptions": True},
    "phone": {"top": 158, "cart_y": 188, "footer_gap": 36, "text": 2, "descriptions": False},
}
PHONE_TITLES = {"A World of My Own": ["A World", "of My Own"], "SURFBIT": ["SURFBIT"],
                "ExoAstroverse": ["Exo", "Astroverse"]}

FRAME_W, FRAME_H, BORDER = 132, 87, 6   # painting frames; the inner picture is 120×75 (16:10)
FRAME_Y = 16
WOOD = {"dark": ((122, 86, 58), (160, 118, 80), (78, 52, 36)),
        "light": ((150, 106, 70), (188, 144, 102), (104, 70, 46))}
BRASS, BRASS_LO, ENGRAVE = (214, 176, 96), (150, 112, 52), (64, 42, 20)
CART = [(92, 104, 120), (64, 118, 126), (104, 86, 134), (140, 96, 76), (76, 116, 88)]
SHORT = ["languages", "frontend", "backend", "testing", "devops"]
TOOLS = [(g, name, make) for g, (_, tools) in enumerate(g for row in B.GROUPS for g in row)
         for name, make in tools]


def geometry(layout):
    """Derived positions for a layout: cartridge tops, the plank, the floor and the full height."""
    L = dict(LAYOUTS[layout])
    L["plank_y"] = L["cart_y"] + 28
    L["footer_y"] = L["plank_y"] + L["footer_gap"]
    L["h"] = L["footer_y"] + F.H
    return L


def painting_spots():
    """Centre x of each painting: the middle of its slice."""
    return [(CUTS[i] + CUTS[i + 1]) // 2 for i in range(3)]


def nameplate(img, d, cx, y, title, L):
    """A brass plate with the title engraved and a ↗ to say the painting is a link."""
    if L["text"] == 1:
        label = title + " ↗"
        tw = pixelfont.width(label) + 10
        px = cx - tw // 2
        d.rectangle((px, y, px + tw - 1, y + 10), fill=BRASS, outline=BRASS_LO)
        pixelfont.draw(img, label, px + 5, y + 2, ENGRAVE)
        return
    lines = PHONE_TITLES[title]
    text_w = max(pixelfont.width(line) for line in lines) * 2
    tw = 3 + text_w + 6 + 10 + 3
    th = 4 + len(lines) * 18 + 1
    px = cx - tw // 2
    d.rectangle((px, y, px + tw - 1, y + th - 1), fill=BRASS, outline=BRASS_LO)
    for k, line in enumerate(lines):
        lw = pixelfont.width(line) * 2
        pixelfont.draw_scaled(img, line, px + 3 + (text_w - lw) // 2, y + 4 + k * 18, ENGRAVE, 2)
    pixelfont.draw_scaled(img, "↗", px + tw - 13, y + th // 2 - 7, ENGRAVE, 2)


def wall(theme, L):
    """The static top band: ceiling rail, spotlights, framed paintings and brass nameplates."""
    _, glow, _, muted, edge, _, _ = colors("window", theme)
    wood, wood_hi, wood_lo = WOOD[theme]
    img = Image.new("RGBA", (W, L["h"]), glow + (255,))
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, W, 2), fill=mix(glow, edge, .7))  # ceiling rail
    light = Image.new("RGB", img.size)
    ld = ImageDraw.Draw(light)
    for cx, (title, line, *_rest) in zip(painting_spots(), PROJECTS):
        # Spotlight on the rail and the warm pool it throws onto the painting.
        d.rectangle((cx - 1, 3, cx + 1, 4), fill=mix(glow, edge, .8))
        d.rectangle((cx - 4, 5, cx + 4, 7), fill=(58, 64, 78))
        d.line((cx - 2, 8, cx + 2, 8), fill=(255, 232, 178))
        for k in range(48):
            spread = 4 + k * 1.7
            level = max(0, int((38 if theme == "dark" else 22) * (1 - k / 48)))
            ld.line((cx - spread, 9 + k, cx + spread, 9 + k), fill=(level, round(level * .8), round(level * .5)))
        x = cx - FRAME_W // 2
        # Frame with a bevel: light top-left, dark bottom-right, a dark inner lip.
        d.rectangle((x, FRAME_Y, x + FRAME_W - 1, FRAME_Y + FRAME_H - 1), fill=wood)
        d.line((x, FRAME_Y, x + FRAME_W - 1, FRAME_Y), fill=wood_hi)
        d.line((x, FRAME_Y, x, FRAME_Y + FRAME_H - 1), fill=wood_hi)
        d.line((x + 1, FRAME_Y + FRAME_H - 1, x + FRAME_W - 1, FRAME_Y + FRAME_H - 1), fill=wood_lo)
        d.line((x + FRAME_W - 1, FRAME_Y + 1, x + FRAME_W - 1, FRAME_Y + FRAME_H - 1), fill=wood_lo)
        d.rectangle((x + BORDER - 1, FRAME_Y + BORDER - 1, x + FRAME_W - BORDER, FRAME_Y + FRAME_H - BORDER), fill=wood_lo)
        # A soft shadow on the wall under the frame.
        d.line((x + 2, FRAME_Y + FRAME_H, x + FRAME_W + 1, FRAME_Y + FRAME_H), fill=mix(glow, (0, 0, 0), .25))
        d.line((x + FRAME_W, FRAME_Y + 2, x + FRAME_W, FRAME_Y + FRAME_H), fill=mix(glow, (0, 0, 0), .25))
        y = FRAME_Y + FRAME_H + 5
        nameplate(img, d, cx, y, title, L)
        if L["descriptions"]:
            pixelfont.draw(img, line, cx - pixelfont.width(line) // 2, y + 14, muted)
    lit = ImageChops.screen(img.convert("RGB"), light)
    return lit.convert("RGBA")


def shelf(img, theme, sel, lift, L):
    """Cartridges on a wall shelf; the selected one is pulled up and named."""
    t = B.THEMES[theme]
    _, glow, _, muted, edge, _, accent = colors("window", theme)
    wood, wood_hi, wood_lo = WOOD[theme]
    cart_y, plank_y, k = L["cart_y"], L["plank_y"], L["text"]
    d = ImageDraw.Draw(img)
    total = 18 * 22 + 17 * 2 + 4 * 6
    x = (W - total) // 2
    spots = []
    for i, (g, name, make) in enumerate(TOOLS):
        if i and g != TOOLS[i - 1][0]:
            x += 6
        body = CART[g]
        dark, light = mix(body, (0, 0, 0), .35), mix(body, (255, 255, 255), .25)
        y = cart_y - (lift if i == sel else 0)
        d.rectangle((x, y, x + 21, plank_y - 1), fill=body)
        d.line((x, y, x + 21, y), fill=light)
        d.line((x, y, x, plank_y - 1), fill=light)
        d.line((x + 21, y + 1, x + 21, plank_y - 1), fill=dark)
        for gx in range(x + 4, x + 18, 3):  # grip ridges
            d.line((gx, y + 2, gx, y + 4), fill=dark)
        d.rectangle((x + 2, y + 7, x + 19, y + 25), fill=t["page"])
        img.alpha_composite(make(t), (x + 3, y + 9))
        spots.append(x)
        x += 24
    # The plank and the group captions under it.
    d.rectangle((4, plank_y, W - 5, plank_y + 3), fill=wood)
    d.line((4, plank_y, W - 5, plank_y), fill=wood_hi)
    d.line((4, plank_y + 3, W - 5, plank_y + 3), fill=wood_lo)
    for g, word in enumerate(SHORT):
        members = [spots[i] for i, tool in enumerate(TOOLS) if tool[0] == g]
        mid = (members[0] + members[-1] + 22) // 2
        pixelfont.draw(img, word, mid - pixelfont.width(word) // 2, plank_y + 6,
                       accent if g == TOOLS[sel][0] else muted)
    if lift == 4:
        label = TOOLS[sel][1].lower()
        mid = spots[sel] + 11
        tw = pixelfont.width(label) * k + 8 * k
        tx = max(2, min(W - tw - 2, mid - tw // 2))
        box_h = 7 * k + 4 * k
        top = cart_y - lift - box_h - 3
        d.rectangle((tx, top, tx + tw - 1, top + box_h - 1), fill=t["ink"])
        d.line((mid - 1, top + box_h, mid + 1, top + box_h), fill=t["ink"])
        pixelfont.draw_scaled(img, label, tx + 4 * k, top + 2 * k, t["page"], k)


def room(theme, phase, sel, lift, top, L):
    """The whole room at logical size for one frame."""
    img = top.copy()
    _, glow, *_ = colors("window", theme)
    ImageDraw.Draw(img).rectangle((0, L["top"], W, L["h"]), fill=glow)
    img.alpha_composite(F.scene(theme, phase), (0, L["footer_y"]))
    shelf(img, theme, sel, lift, L)
    return img


def finish(art, theme, scale):
    """Upscale, round the corners and add the thin outline, like the banner."""
    edge = colors("window", theme)[4]
    size = (art.width * scale, art.height * scale)
    out = art.resize(size, Image.Resampling.NEAREST)
    mask = Image.new("L", size)
    radius = 17 * scale // 2
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, size[0] - 1, size[1] - 1), radius=radius, fill=255)
    out.putalpha(mask)
    ImageDraw.Draw(out).rounded_rectangle((scale // 2, scale // 2, size[0] - 1 - scale // 2, size[1] - 1 - scale // 2),
                                          radius=radius, outline=edge, width=scale // 2)
    return out


def paintings(theme, top, L):
    """The top band at 4×, with each screenshot pasted at full resolution, cut into three slices."""
    art = top.copy()
    ImageDraw.Draw(art).rectangle((0, L["top"], W, L["h"]), fill=colors("window", theme)[1])
    big = finish(art, theme, HI)
    for cx, (_, _, source, box, letterbox) in zip(painting_spots(), PROJECTS):
        inner_w, inner_h = FRAME_W - 2 * BORDER, FRAME_H - 2 * BORDER + 1
        shot = picture(source, box, letterbox, (inner_w * HI, inner_h * HI))
        big.paste(shot, ((cx - FRAME_W // 2 + BORDER) * HI, (FRAME_Y + BORDER) * HI))
    return [big.crop((CUTS[i] * HI, 0, CUTS[i + 1] * HI, L["top"] * HI)) for i in range(3)]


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


def main():
    OUTPUT.mkdir(parents=True, exist_ok=True)
    for layout in LAYOUTS:
        L = geometry(layout)
        suffix = "" if layout == "desktop" else "-phone"
        for theme in ("dark", "light"):
            top = wall(theme, L)
            for n, piece in enumerate(paintings(theme, top, L), 1):
                piece.save(OUTPUT / f"painting-{n}{suffix}-{theme}.webp", quality=90, method=6)
            frames = []
            for i in range(FRAMES):
                sel, lift = selector(i)
                full = finish(room(theme, (i % 64) / 64, sel, lift, top, L), theme, LO)
                frames.append(full.crop((0, L["top"] * LO, W * LO, L["h"] * LO)))
            frames[0].save(OUTPUT / f"floor{suffix}-{theme}.webp", save_all=True, append_images=frames[1:],
                           duration=FRAME_MS, loop=0, lossless=True, method=5)
            print(layout, theme)


if __name__ == "__main__":
    main()
