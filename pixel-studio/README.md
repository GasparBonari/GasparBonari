# Pixel studio

Scripts that draw the README art. They need Python 3 with Pillow and the DejaVu fonts. Run them from this folder.

| Script | Output |
| --- | --- |
| `generate-banner.py` | Banner with the name, role and link menu → `assets/banner/` |
| `generate-room.py` | The room with the project paintings, the stack shelf and the after-hours furniture → `assets/room/` (screenshots in `sources/`) |

Both are cut into pieces so the links can be clicked; the README floats the pieces so they sit flush. Each piece also has a `-phone` version with larger text, which the README picks on screens up to 600px wide.

Shared pieces:

- `generate-desktops.py` draws the banner's backdrop and scene (and, run on its own, the original looping desktops in `desktop-loops/`).
- `generate-rainy-options.py` holds the banner scene, the character's face and the cat.
- `generate.py` loads the character sprite, `character-wave.png`.
- `after_hours.py` draws the room after hours, used on the room's floor.
- `stack_icons.py` holds the 16×16 stack icons, the link icons and the stack groups.
- `pixelfont.py` is the hand-drawn pixel font used for all text in the art.
