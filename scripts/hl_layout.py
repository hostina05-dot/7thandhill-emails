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
from hl_canvas import Table, print_card, rgba_cut, box_lid, bag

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
    return [(TM() if h == "TM" else h, r) for h, r in L[n]]


def build(note):
    from holiday_library import PH, BG
    t = Table(W, H, BG)

    def put(n, k, x, y, num=True, **kw):
        """Photo n at scale k, its left at x, dropped in as high as it fits below y."""
        m = t.shape(n, k, rot=kw.get("rot", 0))
        yy = t.drop(m, x, y)
        t.piece(n, (x, yy), k, links(n), shop=shop, num=num, **kw)
        return t.last

    def put_in(host, n, k, fx=.5, fy=.5, num=True, solo=None, **kw):
        """Photo n (or one piece of a set) inside the loop of `host`."""
        if solo:
            n, box, prod = SOLO[solo]
            m = t.shape(n, k, box=box, solo=True)
            lk, kw = [(prod, None)], dict(kw, box=box, solo=True, name=solo)
        else:
            m = t.shape(n, k)
            lk = links(n)
        at = t.fit_inside(host, m, fx, fy)
        if at is None:
            t.problems.append(f"{solo or n} doesn't fit inside {t.names[host]}")
            return None
        t.piece(n, at, k, lk, shop=shop, num=num, **kw)
        return t.last

    # the rings across the top
    put(1, .95, 85, 80)
    # the paperclip necklace round the two medallions; the snake chain round the moon charms
    a = put(4, .45, 130, 0)
    put_in(a, 6, .3, fy=.42)
    b = put(21, .55, 640, 0)
    put_in(b, 10, .4, fy=.4)
    # the long diamond chain round the bird, octagon and clover; the curb chain with the compass and star
    a = put(5, .45, 130, 0)
    put_in(a, 7, .38, solo="bird", fy=.2)
    put_in(a, 7, .38, solo="octagon", fy=.5, num=False)
    put_in(a, 7, .38, solo="clover", fy=.8, num=False)
    b = put(13, .55, 600, 0)
    put_in(b, 8, .34, fy=.3)
    # the Lovers necklace round the three hearts; the number lariat; the compass pendants
    a = put(19, .8, 130, 0)
    put_in(a, 12, .32, fy=.3)
    put(17, .75, 480, 0)
    put(2, .36, 730, 0)
    # the tennis necklace round the two lockets; the hand-push necklace; the handbag locket
    a = put(15, .4, 130, 0)
    put_in(a, 3, .4, fy=.45)
    put(16, .55, 640, 0)
    # the oval, the Loved/Feral/Queen tags, the dog tag
    put(18, .5, 130, 0)
    put(9, .5, 470, 0)
    put(14, .36, 890, 0)
    # the compass and Star of David necklaces, the fan pendant
    put(111, .55, 130, 0)
    put(112, .55, 440, 0)
    put(20, .36, 830, 0)

    # the props: a still life at the foot, beside the last necklace, touching nothing
    lid = box_lid(400, -6)
    t.paste(lid, (690, 5760), "7th & Hill box", sh=(12, 18, 16, 0.32))
    nx, ny = 800, 6240
    t.paste(note, (nx, ny), "the note", sh=(10, 16, 16, 0.34))
    seal = rgba_cut("seal.png", 0.12, thr=0.1)
    t.paste(seal, (nx + note.width - seal.width + 40, ny + note.height - seal.height + 46), "wax seal", sh=(4, 8, 6, 0.3), check=False)
    ca, cm = C.prop_cut("candles.png", 0.45, thr=0.12)
    t.lay(ca, cm, (800, ny + note.height + 90), "the candles", fade=40, shadow=0)
    return t


if __name__ == "__main__":
    import sys
    from holiday_library import font, note_rgba
    t = build(note_rgba())
    order = []
    for n, *_ in t.nums:
        if n not in order: order.append(n)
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
