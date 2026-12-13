"""The README image: the banner directly above the room, as one card cut into clickable pieces.

Draws the whole card for every frame, cuts it into the pieces in ROWS, and writes each piece to
assets/profile/<piece>-<theme>.webp and <piece>-phone-<theme>.webp (larger text, for screens up to
600px wide). Then it writes ../README.md, which lays the pieces back together with their links.

Animated pieces use the same frame timing. Pieces that never change are saved as a single frame.

Run: python3 generate-profile.py
"""

from pathlib import Path

from PIL import Image, ImageChops, ImageDraw

import banner
import room

ROOT = Path(__file__).resolve().parent.parent
OUTPUT = ROOT / "assets" / "profile"
SCALE = 2                      # screen pixels per art pixel in the room (4× would be ~6.5 MB per image)
FRAMES, FRAME_MS = room.FRAMES, room.FRAME_MS          # 192 × 90ms: the room loops once, the banner twice

PORTFOLIO = "https://gasparbonari.netlify.app/"
LINKEDIN = "https://www.linkedin.com/in/gaspar-bonari/"
REPO = "https://github.com/GasparBonari/"
TITLES = {PORTFOLIO: "Portfolio ↗ gasparbonari.netlify.app", LINKEDIN: "LinkedIn ↗ in/gaspar-bonari",
          REPO + "A-world-of-my-own": "A World of My Own on GitHub ↗",
          REPO + "SURFBIT": "SURFBIT on GitHub ↗", REPO + "ExoAstroverse": "ExoAstroverse on GitHub ↗"}  # hover tooltips

# The README, row by row from the top: (bottom, pieces), each piece (name, right edge, link, alt).
# Bottoms and right edges are (desktop, phone) pixel pairs, taken from where the banner's buttons
# and the room's paintings are drawn, so the links stay on them. Rows have to stay taller than
# GitHub's 24px line box at the narrowest width each layout is shown at.
LAYOUTS = ("desktop", "phone")
PROJECT_ALTS = [
    "A World of My Own: an explorable 3D pixel-art portfolio. A framed painting of a pixel-art "
    "island with a snowy summit, forest and turquoise shallows.",
    "SURFBIT: a pixel-art surf shop with an explorable beach town. A framed painting of the beach "
    "town plaza in front of the SURFBIT surf shop.",
    "ExoAstroverse: an interactive 3D solar system with time and camera controls. A framed "
    "painting of a 3D planet in space beside its information panels.",
]
PROJECT_LINKS = [REPO + "A-world-of-my-own", REPO + "SURFBIT", REPO + "ExoAstroverse"]


def rows():
    def pair(f):
        return tuple(f(layout) for layout in LAYOUTS)

    def room_y(key):
        return pair(lambda layout: banner.LAYOUTS[layout]["h"] + room.geometry(layout)[key] * SCALE)

    full = (banner.W, banner.W)
    out = [(pair(lambda layout: banner.LAYOUTS[layout]["scene_cut"]), [
        ("top", full, None,
         "Gaspar Bonari, Senior Full-Stack Developer, Remote. Pixel art: at night Gaspar works at a "
         "laptop on a wooden desk under a big rainy window over the lit city. Beside him on the desk are a "
         "plant, a desk lamp, a grey cat, a mug and a lantern; a wave painting hangs on the left, a plant and "
         "a shelf of books on the right. He waves, then looks at the cat as a heart appears over it."),
    ])]
    # One row per button; a row ends halfway to the next button, the last at the banner's foot.
    for i, (name, label) in enumerate(banner.LINKS):
        def bottom(layout, i=i):
            boxes = banner.buttons(layout)
            if i + 1 < len(boxes):
                return (boxes[i][3] + boxes[i + 1][1]) // 2
            return banner.LAYOUTS[layout]["h"]
        link = (PORTFOLIO, LINKEDIN)[i]
        out.append((pair(bottom), [
            (f"{name}-left", pair(lambda layout: banner.buttons(layout)[i][0]), None, ""),
            (name, pair(lambda layout: banner.buttons(layout)[i][2]), link, label),
            # The character, cat and heart play in the Portfolio row.
            (f"{name}-right", full, None, ""),
        ]))
    out.append((room_y("projects"), [("projects-heading", full, None, "Selected projects")]))
    extents = pair(lambda layout: [(a * SCALE, b * SCALE) for a, b in room.painting_extents(room.geometry(layout))])
    pieces = []
    for i, (link, alt) in enumerate(zip(PROJECT_LINKS, PROJECT_ALTS)):
        wall = "wall-left" if i == 0 else f"wall-between-{i}"
        pieces.append((wall, (extents[0][i][0], extents[1][i][0]), None, ""))
        pieces.append((f"project-{i + 1}", (extents[0][i][1], extents[1][i][1]), link, alt))
    pieces.append(("wall-right", full, None, ""))
    out.append((room_y("projects_end"), pieces))
    out.append(((None, None), [
        ("room", full, None,
         "Tech stack, as game cartridges in five panels: languages (JavaScript, TypeScript, Python, "
         "HTML/CSS), frontend (React, Next.js, Vue.js, React Native, Tailwind, Three.js), backend "
         "(Node.js, Express, MongoDB), testing (Jest, Cypress) and devops (Docker, Nginx, Git). One at a "
         "time a cartridge slides out and shows its name. Below, the room after hours: the cat sleeps "
         "on the sill of a rainy night window, the desk lamp lights a stack of books and a mug, and a "
         "surfboard, a snowboard, a travel picture, a suitcase, a TV with a game and a potted plant wait "
         "across the room."),
    ]))
    return out


ROWS = rows()


def frame(theme, layout, i, top, L):
    """One frame: the banner (drawn at 2 screen pixels per art pixel, so scaled by SCALE/2) directly
    above the room, framed as one card with an inset trim line where they meet."""
    head = banner.banner(theme, (i % banner.FRAMES) / banner.FRAMES, layout, card=False)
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
    d.rectangle((24, head.height - SCALE // 2, w - 25, head.height + SCALE // 2 - 1), fill=edge)   # the trim
    mask = Image.new("L", (w, h))
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, w - 1, h - 1), radius=radius, fill=255)
    out.putalpha(mask)
    d.rounded_rectangle((line, line, w - 1 - line, h - 1 - line), radius=radius, outline=edge, width=line)
    return out


def boxes(layout, height):
    """(name, crop box) for every piece of a layout, row by row."""
    phone = layout == "phone"
    out, y0 = [], 0
    for bottoms, pieces in ROWS:
        y1 = bottoms[phone] or height
        x0 = 0
        for name, right_edges, *_ in pieces:
            x1 = right_edges[phone]
            out.append((name, (x0, y0, x1, y1)))
            x0 = x1
        y0 = y1
    return out


def save(frames, path):
    """One piece: a single frame if it never changes, otherwise the whole animation."""
    first = frames[0].convert("RGB")      # compare colours: an RGBA getbbox() only looks at alpha
    if all(not ImageChops.difference(first, f.convert("RGB")).getbbox() for f in frames[1:]):
        frames[0].save(path, lossless=True, method=6)
        return False
    frames[0].save(path, save_all=True, append_images=frames[1:], duration=FRAME_MS,
                   loop=0, lossless=True, method=6, minimize_size=True, kmax=1000)  # ~4× smaller
    return True


def readme():
    """The README: the pieces in one paragraph, with links on the menu and paintings.

    GitHub pads left/right-aligned images, and whitespace between images becomes a gap, so the
    pieces are inline, align="top", with no spaces between tags and each row at 99.9% wide."""
    def percent(width):
        # Round down so a row of adjacent images fits without wrapping.
        return f"{int(width / banner.W * 99.9 * 1000) / 1000:g}%"

    def piece(name, desktop_width, phone_width, link, alt):
        src = f"assets/profile/{name}"
        sources = "".join(
            f'<source media="(max-width: 600px) and (prefers-color-scheme: {theme})" '
            f'srcset="{src}-phone-{theme}.webp" width="{percent(phone_width)}">'
            for theme in ("dark", "light"))
        sources += f'<source media="(prefers-color-scheme: dark)" srcset="{src}-dark.webp">'
        picture = (f'<picture>{sources}<img src="{src}-light.webp" align="top" '
                   f'width="{percent(desktop_width)}" alt="{alt}"></picture>')
        if link is None:
            return picture
        return f'<a href="{link}" title="{TITLES[link]}">{picture}</a>'

    rows = []
    for _, pieces in ROWS:
        desktop_left, phone_left = 0, 0
        cells = []
        for name, (desktop_right, phone_right), link, alt in pieces:
            cells.append(piece(name, desktop_right - desktop_left, phone_right - phone_left, link, alt))
            desktop_left, phone_left = desktop_right, phone_right
        rows.append("".join(cells))
    return ("<!--\n"
            "  Drawn and written by pixel-studio/generate-profile.py: edit that, not this file.\n"
            "  One pixel-art card cut into pieces so each link can be clicked. Keep it all on one line\n"
            "  with no spaces between tags. Screens up to 600px wide get the -phone pieces, with larger text.\n"
            "-->\n"
            f'<p align="center">{"<br>".join(rows)}</p>\n')


def main():
    OUTPUT.mkdir(exist_ok=True)
    for layout in ("desktop", "phone"):
        L = room.geometry(layout)
        suffix = "" if layout == "desktop" else "-phone"
        for theme in ("dark", "light"):
            top = room.wall(theme, L)
            frames = [frame(theme, layout, i, top, L) for i in range(FRAMES)]
            for name, box in boxes(layout, frames[0].height):
                path = OUTPUT / f"{name}{suffix}-{theme}.webp"
                moving = save([f.crop(box) for f in frames], path)
                print(path.name, box, "animated" if moving else "still",
                      f"{path.stat().st_size // 1024} KB", flush=True)
    (ROOT / "README.md").write_text(readme())


if __name__ == "__main__":
    main()
