"""The banner: name, role and a game-style menu on the left, the Rainy Window scene on the right.

banner(theme, phase, layout) draws one frame; generate-profile.py stacks it above the room.
Each menu line is cut into its own clickable piece of the README, so both lines carry ↗.
"""

import importlib.util
from pathlib import Path

from PIL import Image, ImageDraw

import pixelfont
import stack_icons

HERE = Path(__file__).resolve().parent

_spec = importlib.util.spec_from_file_location("desktops", HERE / "generate-desktops.py")
D = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(D)

W = 1024
FRAMES, FRAME_MS = D.FRAME_COUNTS["window"], D.FRAME_MS
BLINK_MS = 530
LINKS = (("portfolio", "Portfolio"), ("linkedin", "LinkedIn"))

# On a phone the banner shrinks to about a third, so the role goes on two lines and the menu grows.
LAYOUTS = {
    "desktop": {"h": 292, "scene_top": -10, "scene_cut": 134,
                "name": (54, 64), "role": [(56, 119)], "role_scale": 2,
                "role_lines": ["Senior Full-Stack Developer · Remote"],
                "menu": (56, 168, 40, 3)},
    "phone": {"h": 360, "scene_top": 3, "scene_cut": 164,
              "name": (44, 36), "role": [(46, 100), (46, 136)], "role_scale": 4,
              "role_lines": ["Senior Full-Stack", "Developer · Remote"],
              "menu": (44, 204, 64, 5)},
}


def banner(theme, phase, layout="desktop", cursor=True, card=True):
    """The whole banner for one frame. card=False leaves off the outline and rounded corners."""
    L = LAYOUTS[layout]
    H = L["h"]
    base, glow, ink, muted, edge, _, accent = D.colors("window", theme)
    image = D.backdrop("window", theme, (W, H)).copy().convert("RGBA")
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
    # Name with a one-block shadow, then the role at the scene's pixel size (or larger on a phone).
    nx, ny = L["name"]
    pixelfont.draw_scaled(image, "Gaspar Bonari", nx, ny + 5, edge, 5, bold=True)
    pixelfont.draw_scaled(image, "Gaspar Bonari", nx, ny, ink, 5, bold=True)
    for (rx, ry), text in zip(L["role"], L["role_lines"]):
        pixelfont.draw_scaled(image, text, rx, ry, ink, L["role_scale"])
    # Menu: the first line is selected (cursor, bright, dotted underline); the second is dimmed.
    # Both are links, so both carry ↗.
    mx, my, line, k = L["menu"]
    icon_px = 16 * max(2, k - 2)
    d = ImageDraw.Draw(image)
    icons = (stack_icons.icon_globe(accent), stack_icons.icon_linkedin())
    for i, ((_, label), icon) in enumerate(zip(LINKS, icons)):
        y = my + i * line
        selected = i == 0
        text_y = y + (icon_px - 7 * k) // 2
        if selected and cursor:
            pixelfont.draw_scaled(image, "▶", mx, text_y, accent, k)
        image.alpha_composite(icon.resize((icon_px, icon_px), Image.Resampling.NEAREST), (mx + 9 * k + 1, y))
        lx = mx + 9 * k + 1 + icon_px + 4 * k
        x = pixelfont.draw_scaled(image, label, lx, text_y, ink if selected else muted, k)
        pixelfont.draw_scaled(image, "↗", x + 4 * k, text_y, accent if selected else muted, k)
        if selected:
            for ux in range(lx, x, 2 * k):
                d.rectangle((ux, text_y + 9 * k - 1, ux + k - 1, text_y + 9 * k + k // 2), fill=accent)
    if not card:
        return image
    d.rounded_rectangle((1, 1, W - 2, H - 2), radius=17, outline=edge, width=1)
    mask = Image.new("L", (W, H))
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, W - 1, H - 1), radius=17, fill=255)
    image.putalpha(mask)
    return image
