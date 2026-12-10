"""Where everything lies on the HL flat-lay (canvas px, 2x the email).

    python3 scripts/hl_layout.py OUT.jpg     (a preview; holiday_library.py makes the real thing)

Every necklace lies whole (hl_close.py closed the chains that ran out of their photos), the smaller pieces
lie inside the necklaces' loops or beside them, nothing touches anything else, and the props lie round the
jewellery, never on it. Rows are dropped in one after another: each thing goes as high as it can without
touching what is already down.
"""
import numpy as np
from PIL import Image
import hl_canvas as C
import hl_pieces as P
from hl_canvas import Table, print_card, rgba_cut, bag

W, H = 1200, 12000


def shop(h):
    from holiday_library import P_
    return P_(h)


def TM():
    from holiday_library import TM as tm
    return tm


RINGS = [("14k-yellow-gold-textured-oval-onyx-signet-ring", (200, 960, 480, 1170)),
         ("the-marquise-art-deco-enamel-statement-ring", (480, 850, 690, 1170)),
         ("14k-gold-art-deco-black-and-white-diamond-ring", (690, 740, 960, 1170)),
         ("solid-14k-gold-onyx-triple-oval-statement-ring", (960, 940, 1250, 1170)),
         ("the-marquise-art-deco-enamel-statement-ring-copy", (1250, 900, 1300, 1170))]

L = {   # photo no. -> its links [(product, region in photo px or None for the whole piece)]
    1: RINGS,
    2: [("the-eternal-celestial-timepiece-pendant", (661, 885, 1133, 1608)), ("14k-gold-diamond-oval-compass-pendant", (951, 385, 1386, 1074)),
        ("TM", (208, 493, 819, 1273))],
    3: [("14k-gold-diamond-heart-and-key-charm", (800, 620, 1212, 1391)), ("14k-gold-quilted-high-end-fashion-handbag-locket", (217, 620, 800, 1391))],
    4: [("14k-gold-always-with-you-medallion", None)],
    5: [("14k-gold-diamonds-by-the-yard-station-necklace", None)],
    6: [("14k-gold-praying-hands-serenity-medallion", (812, 742, 1439, 1592)), ("14k-gold-la-vie-est-belle-medallion-charm", (164, 276, 812, 1160))],
    7: [("14k-gold-art-deco-bird-greek-key-medallion", (242, 505, 775, 1156)), ("the-radiant-clover-medallion-charm", (685, 937, 1186, 1574)),
        ("14k-solid-gold-custom-octagon-hardware-medallion", (871, 402, 1251, 908))],
    10: [("the-radiant-sunburst-heart-pendant", (386, 549, 727, 950)), ("solid-14k-gold-and-birthstone-baby-hand-and-footprint-heart-charm", (846, 740, 1180, 1154)),
         ("14k-gold-and-diamond-enamel-art-deco-sunrise-heart-charm", (443, 1152, 832, 1560))],
    8: [("midnight-sky-moon-and-star-pendant", (547, 295, 881, 774)), ("14k-gold-and-diamond-celestial-fluted-charm", (699, 686, 1071, 1185)),
        ("14k-gold-and-diamond-beaded-sun-halo-charm", (212, 621, 658, 1182))],
    9: [("loved-charm", (202, 767, 496, 1207)), ("queen-charm", (697, 835, 1139, 1056)), ("14k-solid-gold-feral-statement-pendant", None)],
    12: [("14k-solid-gold-scattered-diamond-locket", (735, 632, 1028, 1450)), ("14k-solid-gold-personalized-initial-locket-with-detailed-edging", (367, 632, 735, 1450))],
    13: [("bowie-star-charm", (790, 800, 1225, 1395)), ("diamond-and-lapis-compass-charm", None)],
    14: [("14k-gold-scattered-diamond-dog-tag", None)],
    15: [("14k-gold-and-lab-diamond-reimagined-double-strand-tennis-necklace", None)],
    16: [("diamond-initial-talisman-charm", (486, 1240, 956, 1738)), ("14k-gold-and-diamond-hand-push-connector-amp-talisman", None)],
    17: [("14k-gold-art-deco-personalized-number-tag", None)],
    18: [("the-14k-gold-scattered-diamond-oval-necklace", None)],
    19: [("14k-gold-enamel-and-baguette-diamond-initial-pendant", (880, 1300, 979, 1460)), ("14k-gold-and-diamond-lovers-tarot-pendant", None)],
    20: [("14k-gold-custom-enamel-and-diamond-celestial-evil-eye-pendant-copy", (400, 1050, 650, 1660)), ("14k-gold-diamond-art-deco-sunburst-fan-pendant", None)],
    21: [("14k-gold-art-deco-pink-sapphire-and-diamond-necklace", None)],
    111: [("the-celestial-compass-medallion-necklace", None)],
    112: [("the-radiant-star-of-david-necklace", None)],
    # the new photos (Dec 9): the separate pieces in each, left to right ("auto": found from the matte)
    22: [("14k-gold-diamond-horse-pendant", None), ("the-fortune-horseshoe-medallion-charm", (660, 1690, 880, 1900))],
    23: [("scattered-diamond-clara-ring", "auto"), ("14k-gold-art-deco-baguette-panel-ring", "auto"),
         ("14k-gold-three-stone-bezel-ring-in-lab-diamond-or-white-topaz", "auto")],
    24: [("14k-gold-and-diamond-star-tarot-card-ring", "auto"), ("14k-gold-and-diamond-world-tarot-card-ring", "auto"),
         ("14k-gold-moon-tarot-card-ring", "auto"), ("14k-gold-and-diamond-sun-tarot-card-ring-copy", "auto"),
         ("14k-gold-and-diamond-lovers-tarot-card-ring", "auto")],
    25: [("14k-gold-double-butterfly-diamond-ring", "auto"), ("14k-gold-deco-ballerina-oval-lab-diamond-ring", "auto"),
         ("14k-gold-art-deco-vintage-signet-ring", "auto")],
    26: [("RINGS", "auto"), ("the-marquise-art-deco-enamel-statement-ring-copy-1", "auto"),
         ("14k-gold-luxe-pear-cut-emerald-bezel-ring", "auto"), ("14k-gold-and-diamond-fluted-ring", "auto")],
    27: [("14k-solid-gold-mahjong-dragon-tile-pendant-copy", "auto"), ("14k-solid-gold-mahjong-flower-tile-pendant-copy", "auto"),
         ("14k-solid-gold-mahjong-joker-tile-pendant-copy", "auto"), ("14k-solid-gold-mahjong-flower-tile-ring-copy-1", "auto")],
    28: [("pocket-knife", "auto"), ("the-14k-gold-working-scissors-charm", "auto")],
    29: [("14k-gold-holding-hands-necklace", "auto"), ("14k-gold-pinky-promise-necklace", "auto")],
    30: [("large-diamond-heart-necklace", None)],
}
BOXES = {   # photo no. -> its pieces' boxes in photo px, left to right, where the matte alone can't part them
    23: [(290, 781, 680, 1080), (470, 950, 860, 1212), (880, 847, 1309, 1193)],
    24: [(28 + 312 * i, 761, 28 + 312 * (i + 1), 1221) for i in range(5)],
    25: [(265, 814, 690, 1100), (650, 830, 930, 1100), (900, 920, 1268, 1161)],
    26: [(143, 908, 500, 1260), (380, 1040, 730, 1389), (730, 1090, 1060, 1350), (960, 980, 1341, 1340)],
}
SOLO = {  # the separate pieces of a set photo, laid apart: (photo, box, product)
    "bird": (7, (242, 505, 775, 1156), "14k-gold-art-deco-bird-greek-key-medallion"),
    "octagon": (7, (871, 402, 1251, 908), "14k-solid-gold-custom-octagon-hardware-medallion"),
    "clover": (7, (685, 937, 1186, 1574), "the-radiant-clover-medallion-charm"),
    "heart1": (10, (386, 549, 727, 950), "the-radiant-sunburst-heart-pendant"),
    "heart2": (10, (846, 740, 1180, 1154), "solid-14k-gold-and-birthstone-baby-hand-and-footprint-heart-charm"),
    "heart3": (10, (443, 1152, 832, 1560), "14k-gold-and-diamond-enamel-art-deco-sunrise-heart-charm"),
}


def links(n):
    out, autos = [], [i for i, (h, r) in enumerate(L[n]) if r == "auto"]
    if autos:
        boxes = BOXES.get(n) or sorted(P.components(n, min_frac=0.02), key=lambda b: (b[0] + b[2]) / 2)
        if len(boxes) != len(autos):
            raise ValueError(f"photo {n}: {len(boxes)} pieces found, {len(autos)} links")
    for i, (h, r) in enumerate(L[n]):
        h = TM() if h == "TM" else ("https://www.7thandhilljewelry.ca/collections/rings" if h == "RINGS" else h)
        out.append((h, boxes[autos.index(i)] if r == "auto" else r))
    return out


# where each necklace's pendant (or, for a plain chain, the part worth showing) begins, in photo rows: the chain
# above it is let go in a soft wave, keeping the bail and a good run of chain. The necklaces shot whole (FULL) lie
# whole, as photographed.
FR = {4: 1100, 5: 1500, 9: 800, 13: 1000, 14: 1040, 15: 1250, 16: 1000, 18: 1000, 20: 800,
      21: 780, 29: 950, 30: 730, 111: 850, 112: 950}
FULL = {17, 19, 22}


def fade(n):
    return (FR[n] - 480, 220) if n in FR else None


def reading_order(t):
    """The photos in the order the eye meets them: by bands down the page, left to right in a band."""
    first = {}
    for n, bb, *_ in t.nums:
        key = (bb[1] // 160, bb[0])
        first[n] = min(first.get(n, key), key)
    return sorted(first, key=first.get)


def build(note):
    from holiday_library import PH, BG
    t = Table(W, H, BG)

    band = [0]

    def new_band(nest=110):
        """Things after this lie no higher than a little into the band above: each band keeps its own place."""
        band[0] = bottom() - nest

    def put(n, k, x, y=0, num=True, **kw):
        """Photo n at scale k, its left at x, dropped in as high as it fits below y (and the band's top)."""
        kw.setdefault("fade", fade(n))
        m = t.shape(n, k, rot=kw.get("rot", 0), fade=kw["fade"])
        yy = t.drop(m, x, max(y, band[0]))
        t.piece(n, (x, yy), k, links(n), shop=shop, num=num, **kw)
        return t.last

    def solo(name, k, x, y=0, num=True, rot=0):
        n, box, prod = SOLO[name]
        m = t.shape(n, k, box=box, solo=True, rot=rot)
        yy = t.drop(m, x, max(y, band[0]))
        t.piece(n, (x, yy), k, [(prod, None)], box=box, solo=True, rot=rot, name=name, shop=shop, num=num)
        return t.last

    def bottom():
        return int(np.nonzero(t.who.any(1))[0].max())

    # 1. the library print (the first slide's photo), the hand-push talisman and the pink sapphire beside it
    card = print_card(PH / "bookbox-library.jpg", (1280, 956), 660, 3, border=16)
    t.paste(card, (-40, 40), "the library print", depth=1.6)
    put(21, .6, 690, 60)
    put(16, .5, 560, 40)
    put(14, .46, 110, 40)
    # 2. the art deco rings
    new_band(60)
    put(1, .95, 85)
    # 3. the medallion on its carabiner, the compass and star
    new_band()
    put(4, .52, 110)
    put(13, .5, 600)
    # 4. two trios of rings
    new_band()
    put(23, .52, 60, depth=1.4)
    put(25, .52, 600, depth=1.4)
    # 5. the number lariat, whole, down the right; beside it the two medallions and the Loved / Feral / Queen
    #    tags, then the tennis necklace and the handbag locket and key
    new_band()
    put(17, .5, 880)
    put(6, .33, 60)
    put(9, .46, 470)
    put(15, .55, 60)
    put(3, .36, 600)
    # 6. the tarot rings in a row
    new_band()
    put(24, .64, 80, depth=1.4)
    # 7. the Lovers, whole, down the right; the hearts and the fan pendant, then the bird, octagon and clover
    new_band()
    put(19, .5, 830)
    solo("bird", .32, 70)
    solo("octagon", .32, 330, num=False)
    solo("clover", .32, 560, num=False)
    put(10, .36, 70)
    put(20, .45, 440)
    # 8. the four rings; the oval; the knife and scissors; the diamond heart
    new_band()
    put(26, .55, 60, depth=1.4)
    put(18, .48, 800)
    put(28, .45, 80)
    put(30, .5, 420)
    # 9. the diamond station chain; the compass and star of David necklaces
    new_band()
    put(5, .55, 60)
    put(111, .6, 520)
    put(112, .6, 820)
    # 10. the horse, whole, down the left; the mahjong tiles, the hands, the moon charms
    new_band()
    put(22, .5, 50)
    put(27, .5, 560)
    put(29, .5, 470)
    put(8, .36, 600)
    # 11. the lockets, the compass pendants
    new_band()
    put(12, .4, 80)
    put(2, .36, 560)

    # 15. the props at the foot: the note with its seal, the candles, the bag leaning in from the right edge
    y = bottom() + 70
    t.paste(note, (90, y), "the note", depth=1.6)
    seal = rgba_cut("seal.png", 0.16)
    t.paste(seal, (90 + note.width - seal[1].shape[1] // 2, y + note.height - seal[1].shape[0] // 2 - 20), "wax seal", depth=1.2, check=False)
    t.paste(C.prop_cut("candles.png", 0.48), (520, y + 130), "the candles", depth=2.0)
    b = bag(520)
    t.paste(b, (W - int(b[1].shape[1] * 0.55), y - 40), "the bag", depth=3.0)
    return t


if __name__ == "__main__":
    import sys
    from holiday_library import font, note_rgba
    t = build(note_rgba())
    order = reading_order(t)
    im = t.number(font("Montserrat[wght].ttf", 26, 500), order)
    print("\n".join(t.problems) or "no problems")
    ys = np.nonzero(t.who.any(1))[0]
    print("content ends at", ys.max())
    im.crop((0, 0, W, ys.max() + 100)).save(sys.argv[1], quality=88)
    # bare paper: distance to the nearest thing, on a coarse grid
    from scipy import ndimage
    d = ndimage.distance_transform_edt(t.who[:ys.max() + 100] == 0)
    for y in range(100, ys.max(), 100):
        row = "".join(" " if d[y, x] < 90 else ("." if d[y, x] < 150 else "#") for x in range(25, 1200, 50))
        print(f"{y:5d} {row}")
