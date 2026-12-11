"""The README image: the banner stacked above the room, as one animated picture.

Writes assets/profile-<theme>.webp and assets/profile-phone-<theme>.webp (larger text, for narrow
screens). The README shows it as a single image that links to the portfolio.

Run: python3 generate-profile.py
"""

from pathlib import Path

from PIL import Image, ImageDraw

import banner
import room

OUTPUT = Path(__file__).resolve().parent.parent / "assets"
SCALE = 2                      # screen pixels per art pixel in the room (4× would be ~6.5 MB per image)
FRAMES, FRAME_MS = room.FRAMES, room.FRAME_MS          # 192 × 90ms: the room loops once, the banner twice
BLINK = 6                      # frames per cursor blink (540ms)


def frame(theme, layout, i, top, L):
    """One frame: the banner (drawn at 2 screen pixels per art pixel, so scaled by SCALE/2) directly
    above the room, framed as one card with a trim line where they meet."""
    head = banner.banner(theme, (i % banner.FRAMES) / banner.FRAMES, layout,
                         cursor=(i // BLINK) % 2 == 0, card=False)
    head = head.resize((head.width * SCALE // 2, head.height * SCALE // 2), Image.Resampling.NEAREST)
    sel, lift = room.selector(i)
    body = room.render(theme, (i % 64) / 64, sel, lift, top, L, SCALE, card=False)
    w, h = body.width, head.height + body.height
    out = Image.new("RGBA", (w, h))
    out.alpha_composite(head)
    out.alpha_composite(body, (0, head.height))
    edge = banner.D.colors("window", theme)[4]
    radius, line = 17 * SCALE // 2, SCALE // 2
    d = ImageDraw.Draw(out)
    d.rectangle((0, head.height - SCALE // 2, w - 1, head.height + SCALE // 2 - 1), fill=edge)   # the trim
    mask = Image.new("L", (w, h))
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, w - 1, h - 1), radius=radius, fill=255)
    out.putalpha(mask)
    d.rounded_rectangle((line, line, w - 1 - line, h - 1 - line), radius=radius, outline=edge, width=line)
    return out


def main():
    for layout in ("desktop", "phone"):
        L = room.geometry(layout)
        suffix = "" if layout == "desktop" else "-phone"
        for theme in ("dark", "light"):
            top = room.wall(theme, L)
            frames = [frame(theme, layout, i, top, L) for i in range(FRAMES)]
            path = OUTPUT / f"profile{suffix}-{theme}.webp"
            frames[0].save(path, save_all=True, append_images=frames[1:], duration=FRAME_MS,
                           loop=0, lossless=True, method=6, minimize_size=True, kmax=1000)  # ~4× smaller
            print(path.name, frames[0].size, f"{path.stat().st_size // 1024} KB", flush=True)


if __name__ == "__main__":
    main()
