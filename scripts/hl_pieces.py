"""Sally's piece photos for the HL flat-lay, kept true to colour.

Each photo is divided by a smooth fit of its own paper (so the studio vignette goes but the gold, enamel
and stones keep the photo's own colours), then laid on the flat-lay with multiply: the paper vanishes
into the background and the photo's soft contact shadows stay. No whitening, no tinting.
"""
from functools import lru_cache
import json
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage   # pip install scipy

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "assets" / "photos" / "hl-pieces"


def _paper_fit(a):
    """A smooth (2nd-order) fit of the photo's paper, per channel, from pixels far from any piece."""
    h, w, _ = a.shape
    lum = a.mean(2)
    small = lum[::8, ::8]
    thr = np.percentile(small, 40)
    ink = ndimage.binary_dilation(small < thr - 0.06, iterations=6)
    ys, xs = np.nonzero(~ink)
    yy, xx = ys * 8 / h - 0.5, xs * 8 / w - 0.5
    A = np.stack([np.ones_like(xx), xx, yy, xx * xx, yy * yy, xx * yy], 1)
    Y, X = np.mgrid[0:h, 0:w]
    Y = Y / h - 0.5; X = X / w - 0.5
    B = np.stack([np.ones_like(X), X, Y, X * X, Y * Y, X * Y], -1)
    out = np.empty_like(a)
    for c in range(3):
        v = a[::8, ::8, c][ys, xs]
        coef, *_ = np.linalg.lstsq(A, v, rcond=None)
        out[..., c] = B @ coef
    return out


# Two necklaces shot side by side in one photo, taken apart: virtual photo no. -> (photo, crop box)
VIRTUAL = {111: (11, (0, 0, 720, 2000)), 112: (11, (720, 0, 1496, 2000))}
GREY_SHADOW = set()
CLEAR = {26: [(1150, 0, 1497, 900)], 28: [(0, 0, 260, 220)]}   # photo no. -> boxes dropped from its matte (another piece peeking in)


@lru_cache(None)
def raw_photo(n):
    """Photo n as shot, flattened: paper = 1.0, colours as shot. Float32 HxWx3 in 0..1."""
    if n in VIRTUAL:
        src, (x0, y0, x1, y1) = VIRTUAL[n]
        return raw_photo(src)[y0:y1, x0:x1]
    a = np.asarray(Image.open(SRC / f"{n:02d}.jpg").convert("RGB")).astype(np.float32) / 255
    a = np.clip(a / _paper_fit(a), 0, 1)
    lum = a.min(2, keepdims=True)
    a = a + (1 - a) * np.clip((lum - 0.955) / 0.03, 0, 1)   # only paper noise -> paper; pieces untouched
    return _extend(n, a, 1.0) if n in EXTEND else a


# A chain that runs out of the top of its photo, carried on upward along its own straight run with the photo's
# own links: photo no. -> (rows added, [(side x range, slope dx/dy, period rows)]). Not closed, just longer.
EXTEND = {21: (600, [((0, 750), 0.298, 162), ((750, 1500), -0.29, 122)])}


def _extend(n, arr, fill):
    E, sides = EXTEND[n]
    h, w = arr.shape[:2]
    out = np.full((h + E,) + arr.shape[1:], fill, np.float32)
    out[E:] = arr
    for (x0, x1), slope, L in sides:
        for y in range(E - 1, -1, -1):       # extended row y is photo row y - E (< 0)
            r = y - E
            k = -(r // L)                    # whole periods to go down to a row inside the photo
            sy = r + k * L
            sh = int(round(slope * k * L))
            src = arr[sy, x0:x1]
            # feather each seam: near a period boundary mix with the copy one period further down
            t = (sy % L) / 8.0 if sy % L < 8 else 1.0
            if t < 1.0 and sy + L < h:
                sh2 = int(round(slope * (k + 1) * L))
                src2 = np.roll(arr[sy + L], -(sh2 - sh), axis=0)[x0:x1]
                src = t * src + (1 - t) * src2
            seg = np.roll(arr[:, :][sy], -sh, axis=0)[x0:x1] if t >= 1.0 else np.roll(np.pad(src, [(x0, w - x1)] + [(0, 0)] * (arr.ndim - 2)), -sh, axis=0)[x0:x1]
            out[y, x0:x1] = seg
    return out


def pad(n):
    return 0


def photo(n):
    return raw_photo(n)


CUT = ROOT / "assets" / "photos" / "hl-cut"        # each photo's alpha matte (BiRefNet, see hl_cut.py)


@lru_cache(None)
def alpha(n):
    """How much of each pixel of photo n is jewellery (0..1), from its BiRefNet matte."""
    if n in VIRTUAL:
        src, (x0, y0, x1, y1) = VIRTUAL[n]
        return alpha(src)[y0:y1, x0:x1]
    a = np.asarray(Image.open(CUT / f"{n:02d}.png").convert("L")).astype(np.float32) / 255
    for x0, y0, x1, y1 in CLEAR.get(n, ()):   # bits of other things at the photo's edge
        a[y0:y1, x0:x1] = 0
    return _extend(n, a, 0.0) if n in EXTEND else a


@lru_cache(None)
def fg(n):
    """Photo n's jewellery colours with the paper taken out of its soft edge pixels (un-mixed from white),
    so an edge laid on any ground keeps the metal's colour instead of a pale halo."""
    if n in VIRTUAL:
        src, (x0, y0, x1, y1) = VIRTUAL[n]
        return fg(src)[y0:y1, x0:x1]
    a = raw_photo(n)
    al = alpha(n)[..., None]
    f = np.clip((a - (1 - al)) / np.maximum(al, 0.05), 0, 1)
    return np.where(al > 0.04, f, a)


@lru_cache(None)
def ink(n):
    return alpha(n) > 0.4


def ink_box(n, pad=10):
    ys, xs = np.nonzero(ink(n))
    h, w = ink(n).shape
    return max(0, xs.min() - pad), max(0, ys.min() - pad), min(w, xs.max() + pad), min(h, ys.max() + pad)


def components(n, min_frac=0.01, join=12):
    """Bounding boxes (x0, y0, x1, y1) of the separate pieces in photo n, biggest first."""
    m = ndimage.binary_dilation(ink(n), iterations=join)
    lab, k = ndimage.label(m)
    boxes = []
    tot = m.sum()
    for i, sl in enumerate(ndimage.find_objects(lab), 1):
        area = (lab[sl] == i).sum()
        if area > tot * min_frac:
            boxes.append((area, (sl[1].start, sl[0].start, sl[1].stop, sl[0].stop)))
    return [b for _, b in sorted(boxes, reverse=True)]


def wave_fade(shape, row, F, soft=28):
    """The chain cut along a gently waving line half way down [row, row + F]: 1 below it, 0 above, with only a
    `soft` px edge, so the chain ends in a clean soft wave rather than a blur."""
    Y, X = np.mgrid[0:shape[0], 0:shape[1]]
    line = row + 0.5 * F + 0.12 * F * np.sin(X / 47.0) + 0.08 * F * np.sin(X / 113.0 + 1.3)
    f = np.clip((Y - line) / soft, 0, 1)
    return f * f * (3 - 2 * f)


def scale_planes(chans, rot=0, k=None, height=None, width=None):
    """Float planes turned and resized together (Lanczos); returns (HxWxC, scale)."""
    ims = [Image.fromarray(np.ascontiguousarray(c, np.float32), "F") for c in chans]
    if rot:
        ims = [i.rotate(rot, resample=Image.BICUBIC, expand=True) for i in ims]
    w, h = ims[0].size
    k = k or (height / h if height else width / w)
    size = (max(1, round(w * k)), max(1, round(h * k)))
    return np.stack([np.asarray(i.resize(size, Image.LANCZOS)) for i in ims], -1), k


def render(n, height=None, width=None, rot=0, box=None, solo=False, k=None, fade=None):
    """Photo n cut out along its matte (or the part `box` of it), turned rot degrees, sized (k: scale, or
    height/width). Returns (premultiplied RGB float HxWx3, alpha HxW, scale).
    solo: only the biggest piece in the box. fade=(row, length): the chain above `row` is let go and fades
    out over `length` px below it along a gently waving line (a necklace too long for the page ends softly)."""
    F = fg(n)
    al = alpha(n)
    if fade:
        row, L = fade
        al = al * wave_fade(al.shape, row, L)
        x0, y0, x1, y1 = box or ink_box(n)
        box = (x0, max(y0, int(row + 0.25 * L)), x1, y1)
    x0, y0, x1, y1 = box or ink_box(n)
    F = F[y0:y1, x0:x1]; al = al[y0:y1, x0:x1]
    if solo:
        lab, k_ = ndimage.label(ndimage.binary_dilation(al > 0.3, iterations=12))
        if k_ > 1:
            big = np.argmax(ndimage.sum(np.ones_like(lab), lab, range(1, k_ + 1))) + 1
            al = al * ndimage.binary_dilation(lab == big, iterations=20)
    P = F * al[..., None]
    arr, k = scale_planes([P[..., 0], P[..., 1], P[..., 2], al], rot, k, height, width)
    al = np.clip(arr[..., 3], 0, 1)
    P = arr[..., :3]
    P = P + 0.55 * (P - ndimage.gaussian_filter(P, (0.9, 0.9, 0)))      # the photo's own crispness back
    return np.clip(P, 0, al[..., None]), al, k


PROP_CUT = ROOT / "assets" / "photos" / "hl-props-cut"   # props' BiRefNet mattes


def prop_rgba(name, height=None, width=None, k=None, rot=0, box=None):
    """A prop photo cut out along its BiRefNet matte, as (premultiplied RGB, alpha) at the given size."""
    im = Image.open(PROPS / name).convert("RGB")
    a = np.asarray(im).astype(np.float32) / 255
    al = np.asarray(Image.open(PROP_CUT / (Path(name).stem + ".png")).convert("L")).astype(np.float32) / 255
    if box:
        x0, y0, x1, y1 = box
        a, al = a[y0:y1, x0:x1], al[y0:y1, x0:x1]
    ys, xs = np.nonzero(al > 0.1)
    sl = (slice(max(0, ys.min() - 4), ys.max() + 5), slice(max(0, xs.min() - 4), xs.max() + 5))
    a, al = a[sl], al[sl]
    P = a * al[..., None]
    arr, k = scale_planes([P[..., 0], P[..., 1], P[..., 2], al], rot, k, height, width)
    al = np.clip(arr[..., 3], 0, 1)
    return np.clip(arr[..., :3], 0, al[..., None]), al


PROPS = ROOT / "assets" / "photos" / "hl-props"


@lru_cache(None)
def prop(name):
    """A prop photo (seal, bow, candles, bag...) shot on a light ground, flattened like the pieces: ground = 1.0."""
    a = np.asarray(Image.open(PROPS / name).convert("RGB")).astype(np.float32) / 255
    a = np.clip(a / _paper_fit(a), 0, 1)
    lum = a.min(2, keepdims=True)
    return a + (1 - a) * np.clip((lum - 0.93) / 0.05, 0, 1)


def render_prop(name, box=None, height=None, width=None, rot=0, fade=0):
    """The prop cut to box, sized and turned, ready to multiply onto the flat-lay. fade (px, at the prop's own
    scale) softens the cut edges into the paper, for a box that crosses a shadow."""
    a = prop(name)
    x0, y0, x1, y1 = box or (0, 0, a.shape[1], a.shape[0])
    a = a[y0:y1, x0:x1].copy()
    if fade:
        h, w = a.shape[:2]
        yy, xx = np.mgrid[0:h, 0:w]
        d = np.minimum.reduce([xx, yy, w - 1 - xx, h - 1 - yy]).astype(np.float32)
        t = np.clip(d / fade, 0, 1)[..., None]
        a = 1 - (1 - a) * t
    im = Image.fromarray((a * 255 + 0.5).astype(np.uint8))
    if rot:
        im = im.rotate(rot, resample=Image.BICUBIC, expand=True, fillcolor=(255, 255, 255))
    k = height / im.height if height else width / im.width
    im = im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS)
    return im.filter(ImageFilter.UnsharpMask(radius=1.0, percent=50, threshold=2))


def cutout_prop(name, height=None, width=None, rot=0, dark=0.30, quad=None, out=(600, 600)):
    """A dark prop on a busy ground (the bag; a box cut from a room photo), cut out as RGBA.
    quad: four corners (TL, TR, BR, BL) of a flat face to straighten into an out-sized rectangle."""
    im = Image.open(PROPS / name).convert("RGB")
    if quad:
        (x0, y0), (x1, y1), (x2, y2), (x3, y3) = quad
        im = im.transform(out, Image.QUAD, (x0, y0, x3, y3, x2, y2, x1, y1), Image.BICUBIC)
        mk = Image.new("L", im.size, 255)
    else:
        a = np.asarray(im).astype(np.float32) / 255
        m = a.max(2) < dark
        lab, k = ndimage.label(m)
        big = np.argmax(ndimage.sum(np.ones_like(lab), lab, range(1, k + 1))) + 1
        core = ndimage.binary_closing(lab == big, iterations=4)
        m = ndimage.binary_fill_holes(core)
        hl, hk = ndimage.label(m & ~core)          # holes: gold foil, inner flap, and floor seen through the handle
        ys, xs = np.nonzero(m); ybot = ys.max(); yh = ybot - ys.min()
        for i in range(1, hk + 1):
            hy, hx = np.nonzero(hl == i)
            sat = (a[hy, hx].max(1) - a[hy, hx].min(1)).mean()
            if hy.mean() > ybot - 0.2 * yh and sat < 0.08:
                m[hy, hx] = False
        ys, xs = np.nonzero(m)
        box = (xs.min() - 4, ys.min() - 4, xs.max() + 5, ys.max() + 5)
        im = im.crop(box)
        mk = Image.fromarray((m[box[1]:box[3], box[0]:box[2]] * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))
    im = im.convert("RGBA"); im.putalpha(mk)
    if rot:
        im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    k = height / im.height if height else width / im.width
    im = im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS)
    return im
