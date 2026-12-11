"""The README image: the banner stacked above the room, as one animated picture.

Writes assets/profile-<theme>.webp and assets/profile-phone-<theme>.webp (larger text, for narrow
screens). The README shows it as a single image that links to the portfolio.

Run: python3 generate-profile.py
"""

from pathlib import Path

from PIL import Image

import banner
import room

OUTPUT = Path(__file__).resolve().parent.parent / "assets"
SCALE = 2                      # screen pixels per art pixel in the room (4× would be ~6.5 MB per image)
GAP = 10                       # art pixels between the banner and the room
FRAMES, FRAME_MS = room.FRAMES, room.FRAME_MS          # 192 × 90ms: the room loops once, the banner twice
BLINK = 6                      # frames per cursor blink (540ms)


def frame(theme, layout, i, top, L):
    """One frame: banner (drawn at 2 screen pixels per art pixel, so scaled by SCALE/2), gap, room."""
    head = banner.banner(theme, (i % banner.FRAMES) / banner.FRAMES, layout, cursor=(i // BLINK) % 2 == 0)
    head = head.resize((head.width * SCALE // 2, head.height * SCALE // 2), Image.Resampling.NEAREST)
    sel, lift = room.selector(i)
    body = room.render(theme, (i % 64) / 64, sel, lift, top, L, SCALE)
    out = Image.new("RGBA", (body.width, head.height + GAP * SCALE + body.height))
    out.alpha_composite(head)
    out.alpha_composite(body, (0, head.height + GAP * SCALE))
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
