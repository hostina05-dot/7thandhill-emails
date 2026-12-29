"""Images for HL, Sally's Holiday Edit (Thu Dec 10), after the reference Sally liked:
the hero photo with its script title and button, one tall flat-lay of every piece with a small number
beside each, and the handwritten sign-off.

    python3 scripts/holiday_library.py           (--flat: the flat-lay only)

The flat-lay is laid out in layout() from Sally's photos (assets/photos/hl-pieces/NN.jpg, prepared true to
colour by hl_pieces.py), then cut into slices so every piece links to its own page: assets/images/hl-fl-*.jpg
and scripts/hl_flatlay.json (the slice tree and the key, read by compose.py). The whole picture, for review:
assets/photos/hl-flatlay-full.jpg.
"""
import math, sys
from pathlib import Path
import numpy as np
import hl_pieces
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parent.parent
PH = ROOT / "assets" / "photos"
F = ROOT / "assets" / "fonts"
OUT = ROOT / "assets" / "images"
HERO_SRC = PH / "holiday-edit-hero.jpg"   # the model with the coupe by the tree (the user, Dec 10)

CREAM = (248, 246, 241)   # the letter, key and sign-off share the flat-lay's paper
W, H = 1200, 6150

def font(n, s, w=None):
    f = ImageFont.truetype(str(F / n), s)
    if w:
        try: f.set_variation_by_axes([w])
        except Exception: pass
    return f


def note_rgba(rot=-4):
    """Sally's note on cream card with a burgundy border (the velvet's colour), as RGBA."""
    w, h = 320, 420
    c = Image.new("RGB", (w, h), (251, 248, 241)); d = ImageDraw.Draw(c)
    d.rectangle((0, 0, w - 1, h - 1), outline=(112, 20, 32), width=14)
    d.rectangle((22, 22, w - 23, h - 23), outline=(176, 140, 82), width=2)
    hw = font("LaBelleAurore.ttf", 26)
    for i, t in enumerate(["My dearest,", "a little gold for", "the story you're", "still writing.", "", "Merry Christmas", "and all my love,"]):
        d.text((40, 44 + i * 44), t, font=hw, fill=(60, 52, 46))
    f = font("Montserrat[wght].ttf", 15, 500)
    t = "7TH & HILL"
    d.text((w - 44 - d.textlength(t, font=f), h - 58), t, font=f, fill=(112, 20, 32))
    return c.convert("RGBA").rotate(rot, resample=Image.BICUBIC, expand=True)


BG = (248, 246, 241)     # the flat-lay's paper: lighter than the old cream, so the gold keeps its own colour
SHOP = "https://www.7thandhilljewelry.ca"
TM = SHOP + "/collections/talismans-medallions"


def P_(h):
    return h if h.startswith("http") else f"{SHOP}/products/{h}"


# The key under the flat-lay: one entry per photo Sally sent (photo no. -> name, the page the name opens).
NAMES = {
    1: ("Art Deco Enamel &amp; Onyx Rings", SHOP + "/collections/rings"),
    2: ("Compass Pendants &amp; Celestial Timepiece", "14k-gold-diamond-oval-compass-pendant"),
    3: ("Quilted Handbag Locket &amp; Heart and Key Charm", "14k-gold-quilted-high-end-fashion-handbag-locket"),
    4: ("I Want to Be With You Always Medallion &amp; Carabiner", "14k-gold-always-with-you-medallion"),
    5: ("Diamonds by the Yard Necklace", "14k-gold-diamonds-by-the-yard-station-necklace"),
    6: ("Life Is Beautiful &amp; Praying Hands Medallions", "14k-gold-la-vie-est-belle-medallion-charm"),
    7: ("Bird, Octagon &amp; Clover Medallions", "14k-gold-art-deco-bird-greek-key-medallion"),
    8: ("Sun Halo, Midnight Sky &amp; Moon Charms", "14k-gold-and-diamond-beaded-sun-halo-charm"),
    9: ("Loved, Feral &amp; Queen Pendants", "loved-charm"),
    10: ("Sunburst, Footprint &amp; Sunrise Hearts", "the-radiant-sunburst-heart-pendant"),
    11: ("Celestial Compass &amp; Star of David Necklaces", "the-celestial-compass-medallion-necklace"),
    12: ("Initial &amp; Scattered Diamond Lockets", "14k-solid-gold-personalized-initial-locket-with-detailed-edging"),
    13: ("Compass &amp; Offset Star Charms", "diamond-and-lapis-compass-charm"),
    14: ("Scattered Diamond Dog Tag &amp; 7H Toggle", "14k-gold-scattered-diamond-dog-tag"),
    15: ("Double-Strand Tennis Necklace", "14k-gold-and-lab-diamond-reimagined-double-strand-tennis-necklace"),
    16: ("Hand Push Connector &amp; Sunburst Initial", "14k-gold-and-diamond-hand-push-connector-amp-talisman"),
    17: ("Lariat with Onyx Number &amp; Koi Fish Talisman", "14k-gold-and-diamond-yin-yang-koi-fish-talisman"),
    18: ("Scattered Diamond Oval Necklace", "the-14k-gold-scattered-diamond-oval-necklace"),
    19: ("Lovers Tarot &amp; Enamel Initial", "14k-gold-and-diamond-lovers-tarot-pendant"),
    20: ("Sunburst Fan, Striped Initial &amp; Legacy Carabiner", "14k-gold-diamond-art-deco-sunburst-fan-pendant"),
    21: ("Art Deco Pink Sapphire Necklace", "14k-gold-art-deco-pink-sapphire-and-diamond-necklace"),
    22: ("Diamond Horse &amp; Fortune Horseshoe", "14k-gold-diamond-horse-pendant"),
    23: ("Pavé, Baguette Panel &amp; Three-Stone Rings", "scattered-diamond-clara-ring"),
    24: ("Tarot Card Rings", "14k-gold-and-diamond-star-tarot-card-ring"),
    25: ("Butterfly, Ballerina &amp; Deco Signet Rings", "14k-gold-double-butterfly-diamond-ring"),
    26: ("Zoe Bold Wrap, Marquise Muse, Emerald &amp; Fluted Rings", "the-marquise-art-deco-enamel-statement-ring-copy-1"),
    27: ("Mahjong Tile Pendants", "14k-solid-gold-mahjong-joker-tile-pendant-copy"),
    28: ("Pocket Knife &amp; Working Scissors Charms", "pocket-knife"),
    29: ("Holding Hands &amp; Pinky Promise Necklaces", "14k-gold-holding-hands-necklace"),
    30: ("Large Diamond Heart Necklace", "large-diamond-heart-necklace"),
    31: ("Italian Omega Collar &amp; Oval Lab Diamond Pendant", "14k-two-tone-reversible-italian-omega-necklace-2mm"),
    111: ("Celestial Compass Necklace", "the-celestial-compass-medallion-necklace"),
    112: ("Star of David Necklace", "the-radiant-star-of-david-necklace"),
}

def flatlay():
    """The flat-lay (hl_layout.build), its links [(x0, y0, x1, y1, url)] and the key [(name, url)] in the
    order numbered."""
    import hl_layout
    t = hl_layout.build(note_rgba())
    order = hl_layout.reading_order(t)
    im = t.number(font("Montserrat[wght].ttf", 26, 500), order)
    if t.problems:
        print("flat-lay problems:\n  " + "\n  ".join(t.problems))
    end = (int(np.nonzero(t.who.any(1))[0].max()) + 80 + 19) // 20 * 20
    im = im.crop((0, 0, im.width, end))
    G, urls = t.link_grid(20)
    WHOLE[:] = [(x0 // 20, y0 // 20, -(-x1 // 20), -(-y1 // 20)) for x0, y0, x1, y1 in getattr(t, "whole", [])]
    key = [(NAMES[n][0], P_(NAMES[n][1])) for n in order]
    return im, (G[:end // 20], urls), key


WHOLE = []   # boxes (in cells) that no cut may run through: a thing whose every seam would show


def cut_grid(G, urls, default, cell=20, tol=0.1, small=80, cap=6, whole=()):
    """Cut the flat-lay into nested columns and rows so each piece is its own link (image maps don't work in
    Gmail). G says which link each cell belongs to (Table.link_grid). Each cut is the straight line, across or
    down, that best keeps the links apart; a rectangle stops being cut once (all but a sliver of) its pieces
    share one link. Returns a tree: leaf {box, url} or {split: "v"|"h", box, kids} (box in canvas px)."""
    TOTAL = np.bincount(G[G > 0].ravel(), minlength=len(urls) + 1)
    CAP = cap   # and never more than this many cells of a long chain to a neighbour

    def node(y0, y1, x0, x1):
        sub = G[y0:y1, x0:x1]
        lab = sub[sub > 0]
        box = (x0 * cell, y0 * cell, x1 * cell, y1 * cell)
        if not lab.size:
            return dict(box=box, url=None)   # bare paper: joins whichever neighbour it lies by
        cnt = np.bincount(lab, minlength=len(urls) + 1)
        top = cnt.argmax()
        # one link here, unless another link would lose more than `tol` of its own whole area (and a couple of
        # cells) to it: every piece keeps (nearly) all of itself clickable, however small it is
        lose = [j for j in np.nonzero(cnt)[0] if j != top and cnt[j] > max(2, min(tol * TOTAL[j], CAP))]
        if not lose or (y1 - y0) * (x1 - x0) <= small:
            return dict(box=box, url=urls[top - 1])
        ids = np.unique(lab)
        oh = (sub[None] == ids[:, None, None])                 # one plane per link
        cands = []
        for split, ax in (("v", 2), ("h", 1)):
            prof = oh.sum(axis=3 - ax)                          # link x position along the cut axis
            cum = np.cumsum(prof, 1)
            L, R = cum[:, :-1], cum[:, -1:] - cum[:, :-1]
            imp = (L.sum(0) - L.max(0)) + (R.sum(0) - R.max(0))
            n = prof.shape[1]
            for c in range(1, n):
                if any((bx0 < x0 + c < bx1 and by0 < y1 and by1 > y0) if split == "v" else
                       (by0 < y0 + c < by1 and bx0 < x1 and bx1 > x0) for bx0, by0, bx1, by1 in whole):
                    continue
                cross = min(prof[:, c - 1].sum(), prof[:, c].sum())   # piece cells the cut runs through
                cands.append((imp[c - 1], cross, abs(c - n / 2) / n, split, c))
        if not cands:
            return dict(box=box, url=urls[top - 1])
        lo = min(x[0] for x in cands)
        # the cuts that part the links best (within a few cells), then the one through the barest paper
        best = min((x for x in cands if x[0] <= lo + max(2, 0.02 * lab.size)), key=lambda x: (x[1], x[2]))
        *_, split, c = best
        if split == "v":
            kids = [node(y0, y1, x0, x0 + c), node(y0, y1, x0 + c, x1)]
        else:
            kids = [node(y0, y0 + c, x0, x1), node(y0 + c, y1, x0, x1)]
        return dict(split=split, box=box, kids=kids)

    def tidy(n):
        if "kids" not in n:
            return n
        kids = []
        for k in (tidy(k) for k in n["kids"]):
            kids += k["kids"] if k.get("split") == n["split"] else [k]
        out = []
        for k in kids:   # neighbours with one link become one image (bare paper goes with either)
            if out and "url" in k and "url" in out[-1] and (k["url"] == out[-1]["url"] or k["url"] is None or out[-1]["url"] is None):
                k = dict(k, url=k["url"] or out[-1]["url"])
                a, b = out[-1]["box"], k["box"]
                out[-1] = dict(box=(min(a[0], b[0]), min(a[1], b[1]), max(a[2], b[2]), max(a[3], b[3])), url=k["url"])
            else:
                out.append(k)
        return out[0] if len(out) == 1 else dict(n, kids=out)

    return tidy(node(0, G.shape[0], 0, G.shape[1]))


def save_tree(im, tree, default):
    """Write each leaf of the cut tree as its own JPEG; sizes in the tree become email px (canvas / 2)."""
    for f in OUT.glob("hl-fl-*.jpg"):
        f.unlink()
    count = [0]

    def walk(n):
        x0, y0, x1, y1 = n["box"]
        out = dict(w=(x1 - x0) // 2, h=(y1 - y0) // 2)
        if "kids" in n:
            return dict(out, split=n["split"], kids=[walk(k) for k in n["kids"]])
        name = f"hl-fl-{count[0]:03d}.jpg"; count[0] += 1
        im.crop(n["box"]).save(OUT / name, quality=86, subsampling=0, optimize=True, progressive=True)
        return dict(out, src=name, url=n["url"] or default)

    t = walk(tree)
    return t, count[0]


def hero():
    im = Image.open(HERO_SRC).convert("RGB")
    Wh, Hh = 1200, 1500
    k = max(Wh / im.width, Hh / im.height)
    im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    x0 = (im.width - Wh) // 2
    im = im.crop((x0, 0, x0 + Wh, Hh))
    # a touch cooler: a little red out and blue in, most in the mid-tones and shadows, so skin stays warm
    a = np.asarray(im).astype(np.float32) / 255
    w = (1 - a.mean(2, keepdims=True)) ** 0.7
    a = np.clip(a * (1 + w * np.array([-0.035, -0.005, 0.045], np.float32)), 0, 1)
    im = Image.fromarray((a * 255 + 0.5).astype(np.uint8))
    yy = np.linspace(0, 1, Hh)[:, None, None]
    veil = np.clip(1 - yy / 0.26, 0, 1) ** 1.6 * 0.5 + np.clip((yy - 0.8) / 0.2, 0, 1) ** 1.5 * 0.25
    im = Image.fromarray((np.asarray(im).astype(np.float32) * (1 - veil)).astype(np.uint8))
    d = ImageDraw.Draw(im)
    f = font("PinyonScript-Regular.ttf", 136); t = "Sally’s Holiday Edit"
    im = im.filter(ImageFilter.GaussianBlur(0))
    sh = Image.new("L", im.size, 0); ImageDraw.Draw(sh).text(((Wh - d.textlength(t, font=f)) / 2 + 3, 62), t, font=f, fill=150)
    im = Image.composite(Image.new("RGB", im.size, (20, 14, 10)), im, sh.filter(ImageFilter.GaussianBlur(8)))
    d = ImageDraw.Draw(im)
    d.text(((Wh - d.textlength(t, font=f)) / 2, 58), t, font=f, fill=(248, 242, 230))
    # the button on the photo (the whole image links to the edit)
    # Sally, Dec 10: the offer on the button (the 20% is applied automatically at checkout)
    f = font("Montserrat[wght].ttf", 24, 500); label = "SHOP 20% OFF"; tr = 7
    tw = sum(d.textlength(c, font=f) for c in label) + tr * (len(label) - 1)
    bw, bh = tw + 150, 86; bx, by = (Wh - bw) / 2, Hh - 190
    d.rectangle((bx, by, bx + bw, by + bh), fill=(34, 62, 46))
    d.rectangle((bx + 6, by + 6, bx + bw - 6, by + bh - 6), outline=(201, 169, 106), width=2)
    x = bx + 75
    for c in label:
        d.text((x, by + 28), c, font=f, fill=(247, 242, 230)); x += d.textlength(c, font=f) + tr
    im.save(OUT / "hl-hero.jpg", quality=86, optimize=True, progressive=True)


def sign():
    w, h = 900, 300
    im = Image.new("RGB", (w, h), CREAM); d = ImageDraw.Draw(im)
    f = font("LaBelleAurore.ttf", 82)
    d.text((40, 20), "With love,", font=f, fill=(30, 26, 22))
    d.text((170, 112), "Sally", font=f, fill=(30, 26, 22))
    diff = ImageChops.difference(im, Image.new("RGB", im.size, CREAM)).convert("L").point(lambda v: 255 if v > 20 else 0)
    x0, y0, x1, y1 = diff.getbbox()
    im.crop((x0 - 12, y0 - 12, x1 + 12, y1 + 12)).save(OUT / "hl-sign.png", optimize=True)


def signoff():
    """The whole sign-off row as one picture, 600 wide at 2x: Sally's photo and hl-sign.png on cream.
    Gmail's dark mode repaints background colours but leaves pictures alone, so as two images on a cream cell
    the signature showed as a pale box on a dark band; as one picture the row stays cream, like the flat-lay."""
    s, sw, gap, aw = 2, 150, 18, 72
    sg = Image.open(OUT / "hl-sign.png").convert("RGB")
    sh = round(sw * sg.height / sg.width)
    im = Image.new("RGB", (600 * s, (8 + sh + 40) * s), CREAM)
    av = Image.open(OUT / "sally-avatar.png").convert("RGBA").resize((aw * s, aw * s), Image.LANCZOS)
    x0 = (600 - (aw + gap + sw)) // 2
    im.paste(av, (x0 * s, round((8 + (sh - aw) / 2) * s)), av)
    im.paste(sg.resize((sw * s, sh * s), Image.LANCZOS), ((x0 + aw + gap) * s, 8 * s))
    im.save(OUT / "hl-signoff.jpg", quality=88, optimize=True, progressive=True)


if __name__ == "__main__":
    import json
    fl, (G, urls), key = flatlay()
    fl.save(PH / "hl-flatlay-full.jpg", quality=92, subsampling=0)        # the whole picture, for review
    for f in OUT.glob("hl-flatlay*"):
        f.unlink()
    tree, k = save_tree(fl, cut_grid(G, urls, None, tol=0.1, small=4, cap=10, whole=WHOLE), SHOP + "/collections/all")
    # the whole flat-lay, small and soft, under the slices: a hair of a gap between two slices (each scales on its
    # own on a phone or a zoomed screen) shows the same picture instead of a pale line
    from PIL import ImageFilter
    fl.resize((300, round(fl.height * 300 / fl.width)), Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.6)).convert("RGB") \
        .save(OUT / "hl-fl-bg.jpg", quality=55, optimize=True)
    (ROOT / "scripts" / "hl_flatlay.json").write_text(json.dumps(dict(tree=tree, key=key), indent=1))
    print(k, "slices")
    if "--flat" not in sys.argv:
        hero(); sign(); signoff()
    print("hl-hero.jpg, hl-fl-*.jpg, hl-sign.png, hl-signoff.jpg ->", OUT)
