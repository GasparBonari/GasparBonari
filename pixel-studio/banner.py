"""The banner: name, role and two link buttons on the left, the Rainy Window scene on the right.

banner(theme, phase, layout) draws one frame; generate-profile.py stacks it above the room.
Each button is cut into its own clickable piece of the README (buttons(layout) gives their boxes),
so both carry ↗.
"""

import importlib.util
import math
from pathlib import Path

from PIL import Image, ImageDraw

import pixelfont
import stack_icons

HERE = Path(__file__).resolve().parent

_spec = importlib.util.spec_from_file_location("desktops", HERE / "generate-desktops.py")
D = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(D)
mix = D.mix

W = 1024
FRAMES, FRAME_MS = D.FRAME_COUNTS["window"], D.FRAME_MS
LINKS = (("portfolio", "Portfolio"), ("linkedin", "LinkedIn"))
LINKEDIN_BLUE = {"dark": (88, 166, 240), "light": (10, 102, 194)}

# On a phone the banner shrinks to about a third, so the role goes on two lines and the buttons grow.
# "menu" is (left, top, gap between the buttons, text scale).
LAYOUTS = {
    "desktop": {"h": 292, "scene_top": -10, "scene_cut": 134,
                "name": (54, 54), "role": [(56, 112)], "role_scale": 2,
                "role_lines": ["Senior Full-Stack Developer · Remote"],
                "menu": (54, 158, 14, 3)},
    "phone": {"h": 360, "scene_top": 3, "scene_cut": 164,
              "name": (44, 36), "role": [(46, 100), (46, 136)], "role_scale": 4,
              "role_lines": ["Senior Full-Stack", "Developer · Remote"],
              "menu": (44, 194, 18, 5)},
}


def buttons(layout):
    """Box (left, top, right, bottom) of each link button, top to bottom, all the same width."""
    mx, my, gap, k = LAYOUTS[layout]["menu"]
    icon_px = 16 * max(2, k - 2)
    widest = max(pixelfont.width(label) for _, label in LINKS) * k
    w = 6 * k + icon_px + 6 * k + widest + 6 * k + pixelfont.width("↗") * k + 6 * k
    w += -w % (k - 1)                           # whole border blocks, so the corners stay crisp
    h = icon_px + 2 * (k + 3)
    h += -h % (k - 1)
    return [(mx, my + i * (h + gap), mx + w, my + i * (h + gap) + h) for i in range(len(LINKS))]


def button(image, box, icon, label, color, theme, k):
    """A pixel button: a thin outline with stepped round corners on a dark face, the icon,
    the label and ↗. Drawn in blocks the size of the border, then scaled up, so the corners stay
    pixel-art steps."""
    base, glow, ink, *_ = D.colors("window", theme)
    x0, y0, x1, y1 = box
    b = k - 1                                   # one block: the border thickness
    face = mix(base, color, .07 if theme == "dark" else .06)
    small = Image.new("RGBA", ((x1 - x0) // b, (y1 - y0) // b))
    sd = ImageDraw.Draw(small)
    sd.rounded_rectangle((0, 0, small.width - 1, small.height - 1), radius=4, fill=face, outline=color)
    # A faint inner line under the top edge, like light catching the bevel.
    sd.line((3, 1, small.width - 4, 1), fill=mix(face, color, .22))
    image.alpha_composite(small.resize((small.width * b, small.height * b), Image.Resampling.NEAREST), (x0, y0))
    icon_px = 16 * max(2, k - 2)
    image.alpha_composite(icon.resize((icon_px, icon_px), Image.Resampling.NEAREST),
                          (x0 + 6 * k, (y0 + y1 - icon_px) // 2))
    text_y = (y0 + y1 - 7 * k) // 2
    pixelfont.draw_scaled(image, label, x0 + 6 * k + icon_px + 6 * k, text_y, ink, k)
    arrow = pixelfont.width("↗") * k
    pixelfont.draw_scaled(image, "↗", x1 - 6 * k - arrow, text_y, D.colors("window", theme)[6], k)


# ── Wall props around the scene, in art pixels (drawn at 2× on the banner) ──

def leaf(d, x, y, side, leaf_lo, leaf_hi):
    """A 3×2 leaf pointing left (side=-1) or right (side=1) from the vine at (x, y)."""
    d.line((x + side, y, x + 3 * side, y), fill=leaf_lo)
    d.line((x + side, y - 1, x + 2 * side, y - 1), fill=leaf_hi)


def hanging_plant(theme):
    """A pot hung from the ceiling on three strings, vines trailing down. Art pixels, 24×64."""
    base, glow, _, _, edge, *_ = D.colors("window", theme)
    lo, hi = ((76, 140, 84), (134, 194, 116)) if theme == "dark" else ((56, 124, 70), (100, 168, 92))
    img = Image.new("RGBA", (24, 64))
    d = ImageDraw.Draw(img)
    string = mix(edge, glow, .2)
    for x in (4, 12, 19):
        d.line((12, 0, x, 14), fill=string)
    # Foliage spilling over the rim, behind the pot's front.
    for x, y, side in ((5, 13, -1), (8, 11, -1), (11, 10, 1), (15, 11, 1), (18, 13, 1), (13, 12, -1)):
        leaf(d, x, y, side, lo, hi)
    pot, pot_hi, pot_lo = (196, 112, 76), (226, 146, 104), (140, 74, 52)
    d.rectangle((3, 14, 20, 15), fill=pot_lo)
    d.rectangle((4, 16, 19, 21), fill=pot)
    d.line((5, 16, 5, 21), fill=pot_hi)
    d.line((18, 16, 18, 21), fill=pot_lo)
    d.rectangle((6, 22, 17, 23), fill=pot_lo)
    # Vines: (start x, start y, length, phase of the sway).
    for x0, y0, length, offset in ((3, 15, 34, 0), (7, 22, 46, 2), (12, 23, 28, 4), (16, 22, 40, 1), (20, 15, 22, 3)):
        for k in range(length):
            y = y0 + k
            x = x0 + round(math.sin(k / 5 + offset))
            d.point((x, y), fill=lo)
            if k % 4 == 2:
                leaf(d, x, y, -1 if (k // 4 + offset) % 2 else 1, lo, hi)
        d.point((x, y + 1), fill=hi)
    return img


def shelf(theme, phase):
    """A wall shelf: a row of books, one leaning, and a lantern glowing softly. Art pixels, 52×24."""
    base, glow, _, _, edge, *_ = D.colors("window", theme)
    img = Image.new("RGBA", (52, 24))
    d = ImageDraw.Draw(img)
    books = [(2, 3, 13, (176, 76, 70)), (5, 4, 15, (64, 128, 104)), (9, 3, 12, (214, 168, 84)),
             (12, 4, 14, (80, 116, 168)), (16, 3, 11, (150, 96, 140))]
    for x, w, h, color in books:
        top = 17 - h
        d.rectangle((x, top, x + w - 1, 16), fill=color)
        d.line((x, top, x, 16), fill=mix(color, (255, 255, 255), .3))
        d.line((x, top + 2, x + w - 1, top + 2), fill=mix(color, (0, 0, 0), .3))
        d.line((x, 14, x + w - 1, 14), fill=mix(color, (0, 0, 0), .3))
    d.polygon(((20, 16), (23, 16), (31, 6), (28, 5)), fill=(90, 150, 170))
    d.line((21, 15, 28, 6), fill=mix((90, 150, 170), (255, 255, 255), .3))
    # The lantern: a ring and cap, glowing glass in a frame, a base.
    flame = .5 + .5 * math.sin(math.tau * phase * 2)
    warm = mix((246, 186, 92), (255, 232, 168), flame)
    metal = mix(edge, base, .25)
    x = 38
    d.point((x + 3, 1), fill=metal)
    d.rectangle((x + 1, 2, x + 5, 3), fill=metal)
    d.rectangle((x, 4, x + 6, 14), fill=metal)
    d.rectangle((x + 1, 5, x + 5, 13), fill=warm)
    d.rectangle((x + 2, 7, x + 4, 11), fill=mix(warm, (255, 252, 236), .7))
    d.line((x + 3, 5, x + 3, 13), fill=mix(metal, warm, .4))
    d.rectangle((x - 1, 15, x + 7, 16), fill=metal)
    # The plank on two brackets.
    wood, wood_hi, wood_lo = (122, 86, 58), (160, 118, 80), (78, 52, 36)
    d.rectangle((0, 17, 51, 19), fill=wood)
    d.line((0, 17, 51, 17), fill=wood_hi)
    d.line((0, 19, 51, 19), fill=wood_lo)
    for bx in (6, 44):
        d.line((bx, 20, bx, 23), fill=metal)
        d.line((bx + 1, 20, bx + 3, 20), fill=metal)
    return img, warm, flame


def props(image, theme, phase):
    """A book shelf and a hanging plant, right of the window."""
    art, warm, flame = shelf(theme, phase)
    sx, sy = 852, 70
    halo = Image.new("RGBA", image.size)
    hd = ImageDraw.Draw(halo)
    cx, cy = sx + 41 * 2, sy + 9 * 2
    for r, a in ((30, 14), (20, 22), (12, 34)):
        hd.ellipse((cx - r, cy - r, cx + r, cy + r), fill=warm + (round(a * (.75 + .25 * flame)),))
    image.alpha_composite(halo)
    image.alpha_composite(art.resize((art.width * 2, art.height * 2), Image.Resampling.NEAREST), (sx, sy))
    plant = hanging_plant(theme)
    image.alpha_composite(plant.resize((plant.width * 2, plant.height * 2), Image.Resampling.NEAREST), (954, -2))


def banner(theme, phase, layout="desktop", card=True):
    """The whole banner for one frame. card=False leaves off the outline and rounded corners."""
    L = LAYOUTS[layout]
    H = L["h"]
    base, glow, ink, muted, edge, _, accent = D.colors("window", theme)
    image = D.backdrop("window", theme, (W, H)).copy().convert("RGBA")
    props(image, theme, phase)
    art = D.SCENES["window"](theme, phase)
    # Give the upper window more height to center the scene on the text and links.
    # The character and cat stay below the window's crossbar in the Portfolio row.
    window_bar = 53
    scene_x, scene_width = 523, 472
    scene_top, scene_cut = L["scene_top"], L["scene_cut"]
    lower_height = round(scene_width * (art.height - window_bar) / art.width)
    upper = art.resize((scene_width, scene_cut - scene_top), Image.Resampling.NEAREST,
                       box=(0, 0, art.width, window_bar))
    lower = art.resize((scene_width, lower_height), Image.Resampling.NEAREST,
                       box=(0, window_bar, art.width, art.height))
    image.alpha_composite(upper, (scene_x, scene_top))
    image.alpha_composite(lower, (scene_x, scene_cut))
    # The name with a one-block shadow, then the role.
    nx, ny = L["name"]
    d = ImageDraw.Draw(image)
    pixelfont.draw_scaled(image, "Gaspar Bonari", nx, ny + 5, edge, 5, bold=True)
    pixelfont.draw_scaled(image, "Gaspar Bonari", nx, ny, ink, 5, bold=True)
    for (rx, ry), text in zip(L["role"], L["role_lines"]):
        pixelfont.draw_scaled(image, text, rx, ry, ink, L["role_scale"])
    # The links, as two buttons: Portfolio in the accent colour, LinkedIn in its blue.
    k = L["menu"][3]
    icons = (stack_icons.icon_globe(accent), stack_icons.icon_linkedin())
    tints = (accent, LINKEDIN_BLUE[theme])
    for box, (_, label), icon, tint in zip(buttons(layout), LINKS, icons, tints):
        button(image, box, icon, label, tint, theme, k)
    if not card:
        return image
    d.rounded_rectangle((1, 1, W - 2, H - 2), radius=17, outline=edge, width=1)
    mask = Image.new("L", (W, H))
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, W - 1, H - 1), radius=17, fill=255)
    image.putalpha(mask)
    return image
