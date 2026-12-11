"""The README banner: name, role and a game-style link menu on the left, the Rainy Window scene on the right.

Only rows 63–201 move, so the banner is cut into rows that GitHub can show stacked:
  assets/banner/top-<theme>.webp             name, role and the animated scene (full width)
  assets/banner/link-portfolio-<theme>.webp  menu line, with a blinking cursor; links to the portfolio
  assets/banner/side-1-<theme>.webp          the still scene beside it
  assets/banner/link-linkedin-<theme>.webp   menu line; links to LinkedIn
  assets/banner/side-2-<theme>.webp          the still scene beside it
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

# Two layouts with the same pieces. Only rows 63–201 animate, so the animated top piece ends at row 204;
# below it each row holds one menu line (a link) and the still lower part of the scene.
# On a phone the banner shrinks to about a third, so the role and menu are drawn larger.
# Every row must stay taller than a line of text (24px on GitHub) at the narrowest screen it serves,
# or the line shows as a gap: desktop rows ≥ 52px (screens from 601px), phone rows ≥ 100px (from 320px).
LAYOUTS = {
    "desktop": {"h": 316, "scene_y": 9, "name": (54, 96), "role": [(56, 153)], "role_scale": 2,
                "role_lines": ["Senior Full-Stack Developer · Remote"],
                "menu": (56, 216, 56, 3), "rows": (0, 204, 260)},
    "phone": {"h": 412, "scene_y": 9, "name": (44, 36), "role": [(46, 100), (46, 136)], "role_scale": 4,
              "role_lines": ["Senior Full-Stack", "Developer · Remote"],
              "menu": (44, 232, 104, 5), "rows": (0, 204, 308)},
}
# (piece, row, left edge, right edge); the README lays them out in this order, row by row.
PIECES = [("top", 0, 0, W), ("link-portfolio", 1, 0, SPLIT), ("side-1", 1, SPLIT, W),
          ("link-linkedin", 2, 0, SPLIT), ("side-2", 2, SPLIT, W)]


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
            frames = [banner(theme, i / FRAMES, layout) for i in range(FRAMES)]
            blink = banner(theme, .42, layout, cursor=False)
            for name, r, x0, x1 in PIECES:
                box = (x0, rows[r], x1, rows[r + 1])
                path = OUTPUT / f"{name}{suffix}-{theme}.webp"
                if name == "top":
                    save([f.crop(box) for f in frames], path, FRAME_MS)
                elif name == "link-portfolio":
                    save([frames[0].crop(box), blink.crop(box)], path, [BLINK_MS, BLINK_MS])
                else:
                    frames[0].crop(box).save(path, lossless=True)
            print(layout, theme)


if __name__ == "__main__":
    main()
