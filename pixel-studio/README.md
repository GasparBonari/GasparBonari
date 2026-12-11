# Pixel studio

Scripts that draw the README art. They need Python 3 with Pillow. Run them from this folder.

`python3 generate-profile.py` draws the README art, the banner directly above the room in one card,
and cuts it into pieces so the Portfolio and LinkedIn menu items and the three project paintings
link to their destinations. It writes the pieces to `assets/profile/` (with `-phone`
versions with larger text, for screens up to 600px wide) and rewrites `../README.md` to lay them back
together. `ROWS` at the top of the script defines the cuts and links for each layout. Animated pieces
use the same timing. The strong WebP compression is slow but makes the files about 4× smaller.

The pieces:

- `banner.py` draws the banner: name, role, the link menu and the Rainy Window scene.
- `room.py` draws the room: the project paintings (screenshots in `sources/`), the stack shelf and the floor.
- `after_hours.py` draws the room after hours, used on the room's floor.
- `stack_icons.py` holds the 16×16 stack icons, the link icons and the stack groups.
- `pixelfont.py` is the hand-drawn pixel font used for all text in the art.
- `generate-desktops.py` draws the banner's backdrop and scene (and, run on its own, the original looping desktops in `desktop-loops/`).
- `generate-rainy-options.py` holds the banner scene, the character's face and the cat.
- `generate.py` loads the character sprite, `character-wave.png`.
