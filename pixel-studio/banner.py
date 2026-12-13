"""The banner: name, role and two link buttons on the left, the night-desk scene on the right.

The scene (header_scene.py) comes at screen size; scene_x is where it starts.

banner(theme, phase, layout) draws one frame; generate-profile.py stacks it above the room.
Each button is cut into its own clickable piece of the README (buttons(layout) gives their boxes),
so both carry ↗.
"""

import importlib.util
from pathlib import Path

from PIL import Image, ImageDraw

import header_scene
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

# scene_cut is the foot of the README's first row, above the buttons.
# On a phone the banner shrinks to about a third, so the role goes on two lines and the buttons grow.
# "menu" is (left, top, gap between the buttons, text scale).
LAYOUTS = {
    "desktop": {"h": 292, "scene_x": 446, "scene_cut": 134,
                "name": (54, 54), "role": [(56, 112)], "role_scale": 2,
                "role_lines": ["Senior Full-Stack Developer · Remote"],
                "menu": (54, 158, 14, 3)},
    "phone": {"h": 360, "scene_x": 458, "scene_cut": 164,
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


def banner(theme, phase, layout="desktop", card=True):
    """The whole banner for one frame. card=False leaves off the outline and rounded corners."""
    L = LAYOUTS[layout]
    H = L["h"]
    base, glow, ink, muted, edge, _, accent = D.colors("window", theme)
    image = D.backdrop("window", theme, (W, H)).copy().convert("RGBA")
    image.alpha_composite(header_scene.scene(theme, phase, H // 2), (L["scene_x"], 0))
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
