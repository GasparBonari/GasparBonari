"""The README banner: name, role and a game-style link menu on the left, the Rainy Window scene on the right.

Only the right half moves, so the banner is cut into pieces that GitHub can show side by side:
  assets/banner/title-<theme>.webp           name and role (left, top)
  assets/banner/link-portfolio-<theme>.webp  menu line, with a blinking cursor; links to the portfolio
  assets/banner/link-linkedin-<theme>.webp   menu line; links to LinkedIn
  assets/banner/base-<theme>.webp            the empty strip under the menu (left, bottom)
  assets/banner/scene-<theme>.webp           the animated scene (right half, full height)
Each also comes as a -phone version with larger text, which the README picks on narrow screens.

Run: python3 generate-banner.py
"""

import importlib.util
from pathlib import Path

from PIL import Image, ImageDraw

import pixelfont
import stack_icons

HERE = Path(__file__).resolve().parent
OUTPUT = HERE.parent / "assets" / "banner"

_spec = importlib.util.spec_from_file_location("desktops", HERE / "generate-desktops.py")
D = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(D)

W = 1024                      # 2 screen pixels per art pixel in the scene
SPLIT = 512                   # the scene is drawn from x=537, so the left half never moves
FRAMES, FRAME_MS = D.FRAME_COUNTS["window"], D.FRAME_MS
BLINK_MS = 530
LINKS = (("portfolio", "Portfolio"), ("linkedin", "LinkedIn"))

# Two layouts. On a phone the banner shrinks to about a third, so the role goes on two lines at
# twice the size and the menu grows; the banner gets taller and the scene is centred beside it.
LAYOUTS = {
    "desktop": {"h": 292, "scene_y": 9, "name": (54, 64), "role": [(56, 119)], "role_scale": 2,
                "role_lines": ["Senior Full-Stack Developer · Remote"],
                "menu": (56, 168, 40, 3), "rows": (0, 160, 206, 250)},
    "phone": {"h": 360, "scene_y": 44, "name": (44, 36), "role": [(46, 100), (46, 136)], "role_scale": 4,
              "role_lines": ["Senior Full-Stack", "Developer · Remote"],
              "menu": (44, 192, 60, 5), "rows": (0, 184, 248, 310)},
}


def banner(theme, phase, layout="desktop", cursor=True):
    """The whole banner for one frame, before it is cut."""
    L = LAYOUTS[layout]
    H = L["h"]
    base, glow, ink, muted, edge, _, accent = D.colors("window", theme)
    image = D.backdrop("window", theme, (W, H)).copy().convert("RGBA")
    art = D.SCENES["window"](theme, phase).resize((444, 272), Image.Resampling.NEAREST)
    image.alpha_composite(art, (537, L["scene_y"]))
    # Name with a one-block shadow, then the role at the scene's pixel size (or larger on a phone).
    nx, ny = L["name"]
    pixelfont.draw_scaled(image, "Gaspar Bonari", nx, ny + 5, edge, 5, bold=True)
    pixelfont.draw_scaled(image, "Gaspar Bonari", nx, ny, ink, 5, bold=True)
    for (rx, ry), text in zip(L["role"], L["role_lines"]):
        pixelfont.draw_scaled(image, text, rx, ry, ink, L["role_scale"])
    # Menu: the first line is selected (cursor, bright, dotted underline); the second is dimmed.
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
    d.rounded_rectangle((1, 1, W - 2, H - 2), radius=17, outline=edge, width=1)
    mask = Image.new("L", (W, H))
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, W - 1, H - 1), radius=17, fill=255)
    image.putalpha(mask)
    return image


def save(frames, path, durations):
    frames[0].save(path, save_all=True, append_images=frames[1:], duration=durations, loop=0, lossless=True, method=5)


def main():
    OUTPUT.mkdir(parents=True, exist_ok=True)
    for layout, L in LAYOUTS.items():
        suffix = "" if layout == "desktop" else "-phone"
        rows = L["rows"] + (L["h"],)
        for theme in ("dark", "light"):
            still = banner(theme, .42, layout)
            blink = banner(theme, .42, layout, cursor=False)
            left = lambda img, r: img.crop((0, rows[r], SPLIT, rows[r + 1]))
            left(still, 0).save(OUTPUT / f"title{suffix}-{theme}.webp", lossless=True)
            save([left(still, 1), left(blink, 1)], OUTPUT / f"link-portfolio{suffix}-{theme}.webp", [BLINK_MS, BLINK_MS])
            left(still, 2).save(OUTPUT / f"link-linkedin{suffix}-{theme}.webp", lossless=True)
            left(still, 3).save(OUTPUT / f"base{suffix}-{theme}.webp", lossless=True)
            scene = [banner(theme, i / FRAMES, layout).crop((SPLIT, 0, W, L["h"])) for i in range(FRAMES)]
            save(scene, OUTPUT / f"scene{suffix}-{theme}.webp", FRAME_MS)
            print(layout, theme)


if __name__ == "__main__":
    main()
