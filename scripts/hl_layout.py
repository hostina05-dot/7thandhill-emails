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
        ("the-unexpected-journey-compass-charm", (208, 493, 819, 1273))],
    3: [("14k-gold-diamond-heart-and-key-charm", (800, 620, 1212, 1391)), ("14k-gold-quilted-high-end-fashion-handbag-locket", (217, 620, 800, 1391))],
    4: [("paperclip-chain", None), ("carabiner-lock-with-diamonds-and-hexagonal-clasp", (430, 975, 690, 1250)),
        ("14k-gold-always-with-you-medallion", (395, 1250, 735, 1675))],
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
    13: [("14k-gold-mini-rope-chain-copy", None), ("diamond-and-lapis-compass-charm", (395, 850, 755, 1305)),
         ("bowie-star-charm", (745, 800, 1225, 1395))],
    14: [("mini-flat-mariner-chain-copy", None), ("14k-gold-7h-signature-toggle-charm-connector", (470, 660, 1020, 1140)),
         ("14k-gold-scattered-diamond-dog-tag", (590, 1140, 915, 1810))],
    15: [("14k-gold-and-lab-diamond-reimagined-double-strand-tennis-necklace", None)],
    16: [("14k-gold-mixed-bar-and-rolo-chain", None), ("14k-gold-and-diamond-hand-push-connector-amp-talisman", (600, 1050, 805, 1350)),
         ("diamond-initial-talisman-charm", (570, 1350, 900, 1720))],
    17: [("14k-gold-push-gate-forzentina-lariat-chain", None), ("14k-gold-custom-gemstone-baguette-diamond-pendant", (625, 1165, 740, 1310)),
         ("14k-gold-and-diamond-yin-yang-koi-fish-talisman", (625, 1540, 830, 1770))],
    18: [("the-14k-gold-scattered-diamond-oval-necklace", None)],
    19: [("14k-yellow-gold-bar-link-pushlock-lariat", None), ("14k-gold-enamel-and-baguette-diamond-initial-pendant", (755, 1325, 870, 1445)),
         ("14k-gold-and-diamond-hand-push-connector-amp-talisman", (675, 1360, 762, 1515)),
         ("14k-gold-and-diamond-lovers-tarot-pendant", (665, 1515, 812, 1790))],
    20: [("medium-paperclip-chain", None), ("the-14k-gold-gilded-legacy-carabiner", (500, 670, 835, 1100)),
         ("14k-gold-custom-enamel-and-diamond-celestial-evil-eye-pendant-copy", (415, 1090, 640, 1430)),
         ("14k-gold-diamond-art-deco-sunburst-fan-pendant", (520, 1105, 975, 1640))],
    21: [("14k-gold-art-deco-pink-sapphire-and-diamond-necklace", None)],
    111: [("the-celestial-compass-medallion-necklace", None)],
    112: [("the-radiant-star-of-david-necklace", None)],
    # the new photos (Dec 9): the separate pieces in each, left to right ("auto": found from the matte)
    22: [("14k-yellow-gold-oval-rolo-pushlock-necklace", None), ("14k-gold-diamond-horse-pendant", (540, 1420, 700, 1605)),
         ("14k-gold-diamond-push-gate-charm-connector-change-photo", (700, 1495, 775, 1695)),
         ("the-fortune-horseshoe-medallion-charm", (650, 1695, 880, 1900))],
    23: [("scattered-diamond-clara-ring", "auto"), ("14k-gold-art-deco-baguette-panel-ring", "auto"),
         ("14k-gold-three-stone-bezel-ring-in-lab-diamond-or-white-topaz", "auto")],
    24: [("14k-gold-and-diamond-star-tarot-card-ring", "auto"), ("14k-gold-and-diamond-world-tarot-card-ring", "auto"),
         ("14k-gold-moon-tarot-card-ring", "auto"), ("14k-gold-and-diamond-sun-tarot-card-ring-copy", "auto"),
         ("14k-gold-and-diamond-lovers-tarot-card-ring", "auto")],
    25: [("14k-gold-double-butterfly-diamond-ring", "auto"), ("14k-gold-deco-ballerina-oval-lab-diamond-ring", "auto"),
         ("14k-gold-art-deco-vintage-signet-ring", "auto")],
    26: [("corie-extra-large-bold-wrap-diamond-ring", "auto"), ("the-marquise-art-deco-enamel-statement-ring-copy-1", "auto"),
         ("14k-gold-luxe-pear-cut-emerald-bezel-ring", "auto"), ("14k-gold-and-diamond-fluted-ring", "auto")],
    27: [("14k-solid-gold-mahjong-dragon-tile-pendant-copy", "auto"), ("14k-solid-gold-mahjong-flower-tile-pendant-copy", "auto"),
         ("14k-solid-gold-mahjong-joker-tile-pendant-copy", "auto"), ("14k-solid-gold-mahjong-flower-tile-ring-copy-1", "auto")],
    28: [("pocket-knife", "auto"), ("the-14k-gold-working-scissors-charm", "auto")],
    29: [("14k-gold-holding-hands-necklace", "auto"), ("14k-gold-pinky-promise-necklace", "auto")],
    30: [("large-diamond-heart-necklace", None)],
    31: [("14k-two-tone-reversible-italian-omega-necklace-2mm", None), ("lab-diamond-oval-shaped-pendant", (665, 1588, 780, 1765))],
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
FR = {4: 980, 5: 1500, 9: 800, 13: 1000, 14: 1040, 15: 1250, 16: 1000, 18: 1000, 20: 800,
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


# the sheer pink flower, peeking in at the page's edges only where the table is bare
FLOWER_N, FLOWER_APART = 4, 1500


# the flower photo's two flowers: (crop box, the side the photo cuts it on, top ramp, bottom ramp (fractions of h))
FLOWER_CROPS = {"A": ((0, 0, 675, 783), "R", 0.12, 0.04), "B": ((0, 783, 675, 1200), "L", 0.03, 0.3)}


def _flower(v, h, side, strength):
    """Flower v's tint (0..1 per channel to take off the linen), h px tall, its cut side at the page's `side`."""
    from holiday_library import PH
    box, cut, top, bot = FLOWER_CROPS[v]
    a = np.asarray(Image.open(PH / "hl-props" / "flowers.jpg").convert("RGB").crop(box)).astype(np.float32) / 255
    f = Image.fromarray((np.clip(a / 0.985, 0, 1) * 255).astype(np.uint8))
    w = int(f.width * h / f.height)
    g = np.asarray(f.resize((w, h), Image.LANCZOS)).astype(np.float32) / 255
    if side != cut:
        g = g[:, ::-1]
    r = np.arange(h)
    ramp = np.minimum(np.clip(r / max(1, top * h), 0, 1), np.clip((h - 1 - r) / max(1, bot * h), 0, 1))
    ramp = (ramp * ramp * (3 - 2 * ramp))[:, None, None]
    return (1 - g) * strength * ramp


def flowers(t, strength=0.6):
    """Lay the flower into the bare paper at the edges, under vellum: multiplied into the linen, never touching
    a piece (nor, later, a number)."""
    from scipy import ndimage
    end = int(np.nonzero(t.who.any(1))[0].max())
    busy = ndimage.binary_dilation(t.who[:end + 1] > 0, iterations=C.GAP * 2)
    tints = {(v, h, side): _flower(v, h, side, strength) for v in FLOWER_CROPS for h in (700, 560, 440) for side in "LR"}
    cands = []
    for (v, h, side), tint in tints.items():
        w = tint.shape[1]
        for vis in (int(w * .8), int(w * .65), int(w * .5)):
            part = tint[:, w - vis:] if side == "L" else tint[:, :vis]
            m = part.max(2) > 0.03
            x0 = 0 if side == "L" else W - vis
            S = busy[:, x0:x0 + vis]
            for y in range(300, end - h, 25):
                if not (S[y:y + h] & m).any():
                    cands.append((vis * h, y, side, h, vis, v))
    cands.sort(reverse=True)
    t.flower = np.zeros(t.who.shape, bool)
    laid = []
    for score, y, side, h, vis, v in cands:
        if len(laid) == FLOWER_N:
            break
        if any(abs((y + h / 2) - (yy + hh / 2)) < FLOWER_APART for yy, hh in laid):
            continue
        tint = tints[(v, h, side)]
        w = tint.shape[1]
        part, x0 = (tint[:, w - vis:], 0) if side == "L" else (tint[:, :vis], W - vis)
        t.a[y:y + h, x0:x0 + vis] *= 1 - part
        t.flower[y:y + h, x0:x0 + vis] |= part.max(2) > 0.03
        laid.append((y, h))
    return laid


def build(note):
    from holiday_library import PH, BG
    t = Table(W, H, BG)

    band = [0]

    def new_band(nest=110):
        """Things after this lie no higher than a little into the band above: each band keeps its own place."""
        band[0] = bottom() - nest

    def put(n, k, x, y=0, num=True, lower=0, **kw):
        """Photo n at scale k, its left at x, dropped in as high as it fits below y (and the band's top), then
        `lower` px further down."""
        kw.setdefault("fade", fade(n))
        m = t.shape(n, k, rot=kw.get("rot", 0), fade=kw["fade"])
        yy = t.drop(m, x, max(y, band[0])) + lower
        t.piece(n, (x, yy), k, links(n), shop=shop, num=num, **kw)
        return t.last

    def place(thing, name, x, depth, y=0):
        """A prop dropped in like a piece, its left at x (it may run off the page there)."""
        m = thing[1] > 0.4
        yy = t.drop(m, x, max(y, band[0]))
        return t.paste(thing, (x, yy), name, depth=depth)

    def solo(name, k, x, y=0, num=True, rot=0):
        n, box, prod = SOLO[name]
        m = t.shape(n, k, box=box, solo=True, rot=rot)
        yy = t.drop(m, x, max(y, band[0]))
        t.piece(n, (x, yy), k, [(prod, None)], box=box, solo=True, rot=rot, name=name, shop=shop, num=num)
        return t.last

    def bottom():
        return int(np.nonzero(t.who.any(1))[0].max())

    def room(m, target, step=10):
        """Top-left for mask m where it keeps 2 GAP clear of everything and the edge, nearest `target`."""
        from scipy import ndimage
        g = C.GAP * 2
        busy = ndimage.binary_dilation(t.who[:bottom() + 1] > 0, iterations=g)
        h, w = m.shape
        Hh = busy.shape[0]
        # an integral image of busy: a window is free if its sum is 0 (the box test first, then the true shape)
        S = np.pad(busy.astype(np.int32).cumsum(0).cumsum(1), ((1, 0), (1, 0)))
        best = []
        for y in range(C.MARGIN, Hh - h - C.MARGIN, step):
            for x in range(C.MARGIN, W - w - C.MARGIN, step):
                if S[y + h, x + w] - S[y, x + w] - S[y + h, x] + S[y, x] == 0:
                    best.append(((x + w / 2 - target[0]) ** 2 + ((y + h / 2 - target[1]) * 0.5) ** 2, x, y))
        if not best:
            ys, xs = np.nonzero(m)
            for y in range(C.MARGIN, Hh - h - C.MARGIN, step):
                for x in range(C.MARGIN, W - w - C.MARGIN, step):
                    if not (busy[y:y + h, x:x + w] & m).any():
                        best.append(((x + w / 2 - target[0]) ** 2 + ((y + h / 2 - target[1]) * 0.5) ** 2, x, y))
        if not best:
            return None
        _, x, y = min(best)
        return (x, y)

    def put_in(host, n, k, fx=.5, fy=.5, num=True, **kw):
        """Photo n laid inside the loop of the laid thing `host` (a necklace), nearest the point (fx, fy) of it."""
        kw.setdefault("fade", fade(n))
        m = t.shape(n, k, fade=kw["fade"])
        at = t.fit_inside(host, m, fx, fy)
        if at is None:
            t.problems.append(f"{n} doesn't fit inside {t.names[host]}")
            return None
        t.piece(n, at, k, links(n), shop=shop, num=num, **kw)
        return t.last

    # 1. the library print; beside it the pink sapphire, the dog tag, the hand-push talisman and the lockets
    card = print_card(PH / "bookbox-library.jpg", (1280, 956), 660, 3, border=16)
    pid = t.paste(card, (-40, 40), "the library print", depth=1.6)
    ys, xs = np.nonzero(t.who == pid)   # the book boxes open the shop's home page
    t.hot.append((int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max()), "https://www.7thandhilljewelry.ca")); t.hot_id.append(pid)
    put(21, .24, 750, 60, fade=(60, 160))
    a = put(16, .45, 570, 40)
    b = put(14, .414, 120, 40)
    # the lockets level with the middle of the dog tag and the hand-push talisman
    ys = np.nonzero(np.isin(t.who, [a, b]).any(1))[0]
    lock = t.shape(12, .36, fade=fade(12))
    put(12, .36, 860, (ys.min() + ys.max()) // 2 - lock.shape[0] // 2)
    # 2. the art deco rings, in the middle, with a little more paper above them; the candles at their side,
    #    running off the page
    new_band(-10)
    put(1, .665, (W - 729) // 2)
    candles = C.prop_cut("candles.png", 0.7)
    place(candles, "the candles", W - int(candles[1].shape[1] * 0.6), 2.0, y=band[0])
    # 3. the medallion on its carabiner, the compass and star
    new_band()
    put(4, .5, 120)
    put(13, .5, 600)
    # 4. a trio of rings, a little in from the edge; the number lariat, large and whole, down the right from here
    #    to the tarot rings, the knife and scissors in its loop; the two medallions under the rings
    new_band()
    put(23, .39, 140, depth=1.4)
    lariat = put(17, 1.25, 730)
    put_in(lariat, 28, .3, fy=.3)
    put(6, .27, 300)
    # 5. down the left of the lariat: the Loved / Feral / Queen tags, the tennis necklace with the handbag locket
    #    and key in its loop, the butterfly rings; the bag by the left edge and the bird, octagon and clover by it
    put(9, .55, 60)
    tennis = put(15, .48, 60, fade=(300, 220))
    put_in(tennis, 3, .33, fy=.45)
    # the tennis necklace's number by the top of its right strand, outside the loop (inside, by the bag, it
    # read as the bag's)
    n_, bb, m_, at_, _ = t.nums[[x[0] for x in t.nums].index(15)]
    own = t.who == tennis
    half = own[:, (bb[0] + bb[2]) // 2:]
    ys = np.nonzero(half.any(1))[0]
    rx = (bb[0] + bb[2]) // 2 + int(np.nonzero(half[ys.min() + 15])[0].max())
    j = [x[0] for x in t.nums].index(15)
    t.nums[j] = (n_, bb, m_, at_, (int(rx + 26 - bb[0]), int(ys.min() + 10 - bb[1])))
    put(25, .52, 120, depth=1.4, lower=30)
    bg_id = place(bag(340), "the bag", 60, 3.0)
    ys = np.nonzero((t.who == bg_id).any(1))[0]
    m7 = t.shape(7, .32)
    put(7, .32, 430, (ys.min() + ys.max()) // 2 - m7.shape[0] // 2)
    # 6. the tarot rings in a row
    new_band()
    put(24, .48, (W - 746) // 2, depth=1.4)
    # 7. the Lovers, long and whole, down the right, with the star of David, the compass and the oval lying in its
    #    loop; down the left the little hands, the hearts, the fan and the four rings
    new_band()
    lovers = put(19, 1.07, W - 50 - int(744 * 1.07 / 1.6))
    put_in(lovers, 112, .5, fy=.22)
    put_in(lovers, 111, .48, fy=.6)
    # down the left in a gentle stair (as Iryna laid it out): the hands, the hearts a step in, the fan a step
    # further by the Lovers, the four rings back at the edge
    top = int(np.nonzero((t.who == lovers).any(1))[0].min())
    put(29, .235, 60, top)
    put(10, .336, 180, top + 300)
    put(20, .367, 330, top + 620, fade=(100, 160))
    put(26, .344, 55, top + 1200, depth=1.4)
    put(18, .29, W - 50 - 300)
    # 8. the diamond station chain, smaller on a longer chain, with the diamond heart layered in its loop
    new_band(900)
    chain = put(5, .45, 60, fade=(380, 220), lower=40)
    put_in(chain, 30, .3, fy=.6, fade=(120, 220))
    # 10. the horse, whole, down the left edge to the end, the moon charms in its loop; the mahjong tiles, the
    #     compass pendants
    new_band(400)
    horse = put(22, 1.0, 50)
    put_in(horse, 8, .36, fy=.4)
    put(27, .375, 600)
    put(2, .324, 640)

    # the note with its seal, beside the foot of the horse if there is room, else under everything
    seal = rgba_cut("seal.png", 0.16)
    nm = np.asarray(note.convert("RGBA"))[..., 3] > 100
    sh, sw = seal[1].shape
    big = np.zeros((nm.shape[0] + sh // 2, nm.shape[1] + sw // 2), bool)
    big[:nm.shape[0], :nm.shape[1]] = nm
    big[nm.shape[0] - sh // 2 - 20:nm.shape[0] + sh // 2 - 20, nm.shape[1] - sw // 2:] = True
    # the round wire collar, by the foot of the horse, with the note and its seal lying inside it
    from scipy import ndimage
    from scipy.signal import fftconvolve
    for k in np.arange(.40, .8, .02):   # the smallest collar the note fits inside
        cm = t.shape(31, k)
        o = ndimage.binary_closing(np.pad(cm, 12), iterations=7)[12:-12, 12:-12]
        inner = ndimage.binary_erosion(ndimage.binary_fill_holes(o) & ~o, iterations=C.GAP + 4)
        if inner.shape[0] > big.shape[0] and inner.shape[1] > big.shape[1] and \
                (fftconvolve((~inner).astype(np.float32), big[::-1, ::-1].astype(np.float32), "valid") < 0.5).any():
            break
    ring = put(31, k, W - C.MARGIN - cm.shape[1])
    # the collar's smooth wire shows every seam between slices (each slice scales on its own on a phone), so the
    # ring is kept in one slice down to just under its wire; the pendant hangs below it in its own
    M = t.who == ring
    ys, xs = np.nonzero(M)
    pb = [h[:4] for h, i in zip(t.hot, t.hot_id) if i == ring and "oval-shaped" in h[4]][0]
    side = np.zeros(W, bool); side[max(0, pb[0] - 40):pb[0] - 10] = True; side[pb[2] + 10:pb[2] + 40] = True
    yb = np.nonzero(M[:, side].any(1))[0].max()
    t.whole = [(xs.min() - 4, ys.min() - 4, xs.max() + 5, yb + 10)]
    # its number just outside the ring, at its top left
    n_, bb, m_, at_, _ = t.nums[-1]
    cx, cy, r = (xs.min() + xs.max()) / 2, (ys.min() + yb) / 2, (xs.max() - xs.min()) / 2
    px, py = cx - (r + 42) * 0.72, cy - (r + 42) * 0.69
    t.nums[-1] = (n_, bb, m_, at_, (int(px - 20 - bb[0]), int(py - 11 - bb[1])))
    at = t.fit_inside(ring, big, .5, .42)
    if at is None:
        t.problems.append("the note doesn't fit inside the collar")
        at = (W - C.MARGIN - big.shape[1], bottom() + 40)
    x, y = at
    t.paste(note, (x, y), "the note", depth=1.6)
    t.paste(seal, (x + note.width - sw // 2, y + note.height - sh // 2 - 20), "wax seal", depth=1.2, check=False)
    flowers(t)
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
