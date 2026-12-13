# Pixel studio

Scripts that draw the README art. They need Python 3 with Pillow. Run them from this folder.

`python3 generate-profile.py` draws the README art, the banner directly above the room in one card,
and cuts it into pieces so the Portfolio and LinkedIn buttons and the three project paintings
link to their destinations. It writes the pieces to `assets/profile/` (with `-phone`
versions with larger text, for screens up to 600px wide) and rewrites `../README.md` to lay them back
together. `rows()` in the script defines the cuts and links for each layout, taken from where
`banner.buttons()` and `room.painting_extents()` say things are drawn, so moving a button or a painting
moves its link with it. Animated pieces use the same timing. The strong WebP compression is slow but makes the files about 4× smaller.

The pieces:

- `banner.py` draws the banner: name, role and the two link buttons, beside the scene.
- `header_scene.py` draws the banner's scene: a rainy night window over the city, a wave painting, the desk with a plant, lamp, the cat, a mug, the laptop, Gaspar and a lantern, and a plant and book shelf on the right wall.
- `room.py` draws the room: the Selected projects heading and paintings (screenshots in `sources/`), the Tech stack heading and its five panels of cartridges, and the floor.
- `after_hours.py` draws the room after hours, used on the room's floor.
- `stack_icons.py` holds the 16×16 stack icons, the link icons and the stack groups.
- `pixelfont.py` is the hand-drawn pixel font used for all text in the art.
- `generate-desktops.py` draws the banner's backdrop (and, run on its own, the original looping desktops in `desktop-loops/`).
- `generate-rainy-options.py` holds sprites the scene reuses: the character's face, the cat, the mug, the plant's leaves, the hearts.
- `generate.py` loads the character sprite, `character-wave.png`.
