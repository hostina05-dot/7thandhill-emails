"""Sally's Edit, the book box, variant B: animated cells of Sally's picks (Dec 15), no frames.

Each cell cuts cleanly between two to four pieces of one theme. The site's photos are on pure white;
multiplying them by the letter's cream turns the white into the page itself, so the pieces lie on the paper.
Writes assets/images/ec-<key>.gif (540x540, shown at 270) and scripts/edit_cells.json (names and links).
"""
import json
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
NEW = ROOT / "assets" / "products" / "new"
OUT = ROOT / "assets" / "images"
SITE = "https://www.7thandhilljewelry.ca/products/"
CREAM = np.array([248, 246, 241], np.float32) / 255     # HL_CREAM, the letter's paper

# key: (title, [(handle, short name)], lead frames so neighbouring cells never change together)
CELLS = {
    "luck":   ("For luck", [("14k-gold-fluted-mother-of-pearl-good-luck-charm", "Good Luck Charm"),
                            ("lucky-diamond-talisman", "Lucky Talisman"),
                            ("diamond-king-of-diamonds-charm", "King of Diamonds"),
                            ("copy-of-diamond-and-mother-of-pearl-mushroom-charm", "Mushroom Charm")], 0),
    "love":   ("For love", [("14k-gold-fluted-love-heart-charm-20mm", "Fluted Heart"),
                            ("large-diamond-heart-necklace", "Diamond Heart Necklace"),
                            ("14k-solid-gold-interlocking-heart-earrings", "Heart Earrings")], 12),
    "hers":   ("Hers alone", [("large-diamond-letter-charm", "Letter Charm"),
                              ("dog-tags-with-black-or-white-diamonds", "Dog Tag"),
                              ("the-7h-18k-gold-luxury-safety-pin", "Safety Pin"),
                              ("14k-two-tone-gold-architectural-toggle-charm", "Toggle Charm")], 18),
    "wink":   ("With a wink", [("14k-gold-take-as-needed-pill-charm", "Pill Charm"),
                               ("14k-gold-and-diamond-fish-charm-copy", "Fish Charm"),
                               ("mini-skull-with-diamonds", "Skull Charm"),
                               ("copy-of-diamond-shield-charm", "Anchor Charm")], 6),
    "colour": ("A little colour", [("14k-gold-mini-amethyst-bezel-charm", "Amethyst"),
                                   ("14k-gold-mini-amethyst-bezel-charm-copy", "Peridot"),
                                   ("14k-gold-mini-yellow-peridot-charm-copy", "Citrine")], 9),
    "long":   ("Worn long", [("14k-solid-gold-beaded-drop-lariat-necklace", "Beaded Lariat"),
                             ("14k-gold-and-diamond-toggle-lariat-necklace", "Toggle Lariat")], 21),
    "yard":   ("Diamonds by the yard", [("14k-gold-floating-lab-diamond-station-necklace", "Floating Station"),
                                        ("14k-gold-diamonds-by-the-yard-station-necklace", "By the Yard"),
                                        ("graduated-delicate-diamond-necklace-copy", "Duchess Necklace")], 3),
    "state":  ("To be noticed", [("14k-gold-and-lab-diamond-reimagined-double-strand-tennis-necklace", "Double Tennis"),
                                 ("the-interlocking-onyx-and-diamond-necklace", "Onyx Interlocking"),
                                 ("emerald-cut-topaz-with-diamond-surround-necklace-with-cuban-chain", "Topaz on Cuban")], 15),
}
SIZE, HOLD, FPS = 540, 24, 10


def photo(handle):
    f = next(p for p in NEW.glob(handle + ".*") if p.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp"))
    return Image.open(f).convert("RGB")


def tile(handle):
    """The piece fitted to the square with an even margin, its white turned to the letter's cream."""
    im = photo(handle)
    a = np.asarray(im).astype(np.float32)
    ink = (255 - a.min(2)) > 14                       # anything that is not paper
    ys, xs = np.nonzero(ink)
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    w, h = x1 - x0 + 1, y1 - y0 + 1
    side = int(max(w, h) / 0.80)                       # the piece fills 80% of the cell
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    box = (int(cx - side / 2), int(cy - side / 2), int(cx - side / 2) + side, int(cy - side / 2) + side)
    canvas = Image.new("RGB", (side, side), (255, 255, 255))
    canvas.paste(im.crop((max(0, box[0]), max(0, box[1]), min(im.width, box[2]), min(im.height, box[3]))),
                 (max(0, -box[0]), max(0, -box[1])))
    t = canvas.resize((SIZE, SIZE), Image.LANCZOS)
    a = np.asarray(t).astype(np.float32)
    # near-white studio backdrops (some are 250, some carry a faint gradient) become pure white first,
    # so every cell melts into the paper with no square showing
    lift = np.clip((a.min(2, keepdims=True) - 228) / 20, 0, 1) ** 1.5
    a = (a * (1 - lift) + 255 * lift) * CREAM
    a[lift[..., 0] > .97] = CREAM * 255                # the paper exactly, so dithering has nothing to spread there
    return Image.fromarray(np.clip(a + .5, 0, 255).astype(np.uint8))


def main():
    meta = {}
    for key, (title, items, lead) in CELLS.items():
        imgs = [tile(h) for h, _ in items]
        name = f"ec-{key}.gif"
        # one shared palette, with the paper's cream as an exact entry, so the cell's ground is the page itself
        sheet = Image.new("RGB", (SIZE * len(imgs), SIZE))
        for i, im in enumerate(imgs):
            sheet.paste(im, (i * SIZE, 0))
        pal = sheet.quantize(colors=127, method=Image.Quantize.MEDIANCUT).getpalette()[:127 * 3]
        pal += [round(v * 255) for v in CREAM]
        pimg = Image.new("P", (1, 1))
        pimg.putpalette(pal + [0] * (768 - len(pal)))
        frames = []
        paper = np.array([round(v * 255) for v in CREAM])
        for im in imgs:
            q = im.quantize(palette=pimg, dither=Image.Dither.FLOYDSTEINBERG)
            idx = np.asarray(q).copy()
            idx[(np.asarray(im) == paper).all(2)] = 127      # Pillow's lookup is approximate: the paper gets its own entry
            q2 = Image.fromarray(idx, "P")
            q2.putpalette(pimg.getpalette())
            frames.append(q2)
        durs = [(HOLD + (lead if i == 0 else 0)) * 1000 // FPS for i in range(len(imgs))]
        frames[0].save(OUT / name, save_all=True, append_images=frames[1:], duration=durs, loop=0, optimize=False, disposal=1)
        meta[key] = {"title": title, "img": name, "items": [{"name": n, "url": SITE + h} for h, n in items]}
        print(f"{name:16} {len(items)} pieces  {(OUT / name).stat().st_size // 1024} KB")
    json.dump(meta, open(ROOT / "scripts" / "edit_cells.json", "w"), indent=1)


if __name__ == "__main__":
    main()
