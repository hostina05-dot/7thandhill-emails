"""Close a necklace whose chain runs out of the top of its product photo into a whole necklace lying flat.

Each strand that leaves the photo is followed down for a stretch, straightened into a strip of its own chain,
and its repeat (the link pattern's period) measured. A smooth path then carries both strands on up and round
until they meet, and the path is dressed with each strand's own chain, repeated at its own period, so the
links run on unbroken from the photo; the two meet at the top of the loop, where a necklace's clasp would be.
Nothing is drawn: every pixel of the new chain is a pixel of that strand's chain.
"""
from functools import lru_cache
import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree
import hl_pieces as P
LT = 1.1


def strand_path(m, r0, x_start, length):
    """Centre line of the strand that crosses row r0 near x_start, followed down `length` rows. Open links
    (a paperclip's two rails) count as one strand: the mask is closed across first."""
    mc = ndimage.binary_closing(m, structure=np.ones((5, 41), bool))
    pts, x = [], x_start
    for r in range(r0, min(r0 + length, m.shape[0])):
        lab, k = ndimage.label(mc[r])
        best = None
        for i in range(1, k + 1):
            seg = np.nonzero(lab == i)[0]
            c = (seg.min() + seg.max()) / 2
            if best is None or abs(c - x) < abs(best[0] - x):
                best = (c, seg.max() - seg.min() + 1)
        if best is None or abs(best[0] - x) > 12 + best[1] * 0.5:
            break
        x = best[0]
        pts.append((r, x, best[1]))
    a = np.array(pts, np.float32)
    cf = np.polyfit(a[:, 0], a[:, 1], 2)
    return a[:, 0], np.polyval(cf, a[:, 0]), float(np.percentile(a[:, 2], 75)), cf


def strip(img, msk, cf, r0, r1, hw, step=0.5):
    """The strand between rows r0 and r1 straightened: arrays [s, t] of colour and mask; s by arc length
    downward from r0, t across the strand from -hw to hw."""
    rr = np.arange(r0, r1, 0.25)
    xx = np.polyval(cf, rr)
    d = np.hypot(np.diff(rr), np.diff(xx)); s = np.concatenate([[0], np.cumsum(d)])
    S = np.arange(0, s[-1], step)
    r_s = np.interp(S, s, rr); x_s = np.interp(S, s, xx)
    dr = np.gradient(r_s); dx = np.gradient(x_s); n = np.hypot(dr, dx)
    tr, tx = dr / n, dx / n                 # tangent (down the strand)
    nr, nx = -tx, tr                         # normal
    T = np.arange(-hw, hw + step, step)
    R = r_s[:, None] + nr[:, None] * T[None]
    X = x_s[:, None] + nx[:, None] * T[None]
    col = np.stack([ndimage.map_coordinates(img[..., c], [R, X], order=1, mode="nearest") for c in range(3)], -1)
    mk = ndimage.map_coordinates(msk.astype(np.float32), [R, X], order=1, mode="nearest")
    top = np.array([r_s[0], x_s[0]]); up = -np.array([tr[0], tx[0]])
    return col, mk, top, up, step, r_s


def _autocorr(v):
    v = v - v.mean(0, keepdims=True)
    n = v.shape[0]
    cs = [(v[:-L] * v[L:]).sum() / (np.sqrt((v[:-L] ** 2).sum() * (v[L:] ** 2).sum()) + 1e-6) for L in range(1, int(n * 0.6))]
    return np.array(cs)


def period(col, mk, step, lo=6, hi=None, min_lag=0):
    """The chain's repeat along the strip, in strip samples. Candidates are the peaks of the strip's match
    with itself; of those, the one where the chain just below the join (the strip's top) comes round again
    most exactly. Returns (lag, match)."""
    v = mk * 0.5 + (1 - col.mean(2)) * 0.5
    cs = _autocorr(v)
    peaks = [i + 1 for i in range(1, len(cs) - 1) if cs[i] > cs[i - 1] and cs[i] >= cs[i + 1]
             and cs[i] > 0.25 and (i + 1) * step >= max(lo, min_lag)]
    if not peaks:
        return int(np.argmax(cs[int(max(lo, min_lag) / step):]) + max(lo, min_lag) / step) + 1, 0.0
    top = max(cs[p - 1] for p in peaks)
    peaks = [p for p in peaks if cs[p - 1] > top * 0.75][:4]
    win = int(min(60 / step, v.shape[0] // 4))
    def err(L):
        return np.abs(v[L:L + win] - v[:win]).mean()
    best = min(peaks, key=err)
    # refine by a few samples either side
    best = min(range(best - 4, best + 5), key=err)
    return best, float(cs[best - 1])


def bezier(p0, p1, p2, p3, n=4000):
    t = np.linspace(0, 1, n)[:, None]
    return (1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * p1 + 3 * (1 - t) * t ** 2 * p2 + t ** 3 * p3


def mirror_point(v, step, lo, hi, k=30):
    """The strip sample in lo..hi about which the chain is most nearly symmetric (a link's middle)."""
    k = int(k / step)
    best = None
    for c in range(max(lo, k), min(hi, v.shape[0] - k)):
        e = np.abs(v[c - k:c][::-1] - v[c:c + k]).mean()
        if best is None or e < best[0]:
            best = (e, c)
    return best[1]


@lru_cache(None)
def close(n, r0=None, track=420, rise=None, spread=1.0, strands=None, min_period=0, mode="shift", extra_hw=12, circle=False, radius=None, tex=None):
    """Photo n with its chain closed above: (flattened colour, mask, info).
    r0: the photo row the new chain starts from (default: a little below the top).
    rise: how far the loop's top rises above r0 (default from the strands' spread).
    strands: x positions on row r0 of the two strands, when there are more than two chains at the top.
    mode: "shift" repeats each strand's chain at its own period; "mirror" turns it back on itself at a link's
    middle (for chains whose pattern doesn't repeat cleanly)."""
    img = P.raw_photo(n); m = P.raw_ink(n)
    r0 = r0 or 30
    rt = tex[0] if tex else r0        # the rows the chain's texture is taken from (a long straight stretch)
    if strands is None:
        xs = np.nonzero(m[rt])[0]
        lab, k = ndimage.label(ndimage.binary_dilation(m[rt], iterations=20))
        segs = sorted(((xs[lab[xs] == i].min() + xs[lab[xs] == i].max()) / 2) for i in range(1, k + 1))
        strands = (segs[0], segs[-1])
    S = []
    for xs0 in strands:
        rr, xx, w, cf = strand_path(m, rt, xs0, (tex[1] - tex[0]) if tex else track)
        hw = w / 2 + extra_hw
        r_start = rt
        col, mk, top, up, step, r_s = strip(img, m, cf, r_start, int(rr[-1]) - 2, hw)
        i0 = 0.0
        if tex:   # the circle starts lower, at r0: its point, direction and place in the texture
            i0 = float(np.interp(r0, r_s, np.arange(len(r_s))))
            dx = np.polyval(np.polyder(cf), r0); u_ = -np.array([1.0, dx]) / np.hypot(1, dx)
            top, up = np.array([float(r0), float(np.polyval(cf, r0))]), u_
        v = mk * 0.5 + (1 - col.mean(2)) * 0.5
        if mode == "mirror":
            c0 = mirror_point(v, step, 0, int(90 / step))
            r_start = float(r_s[c0])
            col, mk, top, up, step, r_s = strip(img, m, cf, r_start, int(rr[-1]) - 2, hw)
            v = mk * 0.5 + (1 - col.mean(2)) * 0.5
            E = mirror_point(v, step, int(v.shape[0] * 0.55), int(v.shape[0] * 0.95))
            L, c = E, 1.0
        else:
            L, c = period(col, mk, step, min_lag=min_period)
        S.append(dict(tracked=len(rr), col=col, mk=mk, top=top, up=up, L=L, hw=hw, step=step, corr=c, r0=r0 if tex else r_start, i0=i0))

    def idx(st, d):
        u = d / st["step"]
        if mode == "mirror":
            u = np.mod(u, 2 * st["L"])
            return np.where(u > st["L"], 2 * st["L"] - u, u)
        return np.mod(st["i0"] - u, st["L"])

    A, B = S[0]["top"], S[1]["top"]
    gap = np.linalg.norm(A - B)
    rise = rise or gap * 0.55 + 120
    h = rise * 1.25 * spread
    path = bezier(A, A + S[0]["up"] * h, B + S[1]["up"] * h, B)
    if circle:   # round over the top: the circle that meets both strands along their own direction
        nA = np.array([-S[0]["up"][1], S[0]["up"][0]]); nB = np.array([-S[1]["up"][1], S[1]["up"][0]])
        M = np.stack([nA, -nB], 1)
        ta, tb = np.linalg.solve(M, B - A)
        cen = A + nA * ta
        rad = (np.linalg.norm(A - cen) + np.linalg.norm(B - cen)) / 2
        if radius:   # a set size: the circle through both strand ends, centred above them
            mid_ = (A + B) / 2; half = np.linalg.norm(B - A) / 2
            cen = mid_ + np.array([-np.sqrt(max(radius ** 2 - half ** 2, 0)), 0])
            rad = radius
        a0 = np.arctan2(A[0] - cen[0], A[1] - cen[1]); a1 = np.arctan2(B[0] - cen[0], B[1] - cen[1])
        # go the long way round, over the top (rows decrease)
        cands = [np.linspace(a0, a1 + 2 * np.pi, 4000) if a1 < a0 else np.linspace(a0, a1, 4000),
                 np.linspace(a0, a1 - 2 * np.pi, 4000) if a1 > a0 else np.linspace(a0, a1, 4000)]
        arcs = [np.stack([cen[0] + rad * np.sin(t), cen[1] + rad * np.cos(t)], 1) for t in cands]
        path = min(arcs, key=lambda p: p[:, 0].min())
        if radius:   # ease from each strand's own direction into the circle, so the chain bends, never kinks
            sl_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))])
            Lt = LT * rad
            for end, P0, u in ((sl_, A, S[0]["up"]), (sl_[-1] - sl_, B, S[1]["up"])):
                w = np.clip(end / Lt, 0, 1); w = w * w * (3 - 2 * w)
                path = (1 - w)[:, None] * (P0 + u * end[:, None]) + w[:, None] * path
    seg = np.linalg.norm(np.diff(path, axis=0), axis=1)
    sl = np.concatenate([[0], np.cumsum(seg)])
    total = sl[-1]
    hwmax = max(s["hw"] for s in S)
    pad = int(max(0, -(path[:, 0].min() - hwmax - 20)))
    H, W = img.shape[:2]
    out = np.ones((H + pad, W, 3), np.float32); om = np.zeros((H + pad, W), np.float32)
    rmin = int(min(s["r0"] for s in S))
    keep = np.ones(H, bool); keep[:rmin] = False
    out[pad:][keep] = img[keep]; om[pad:][keep] = m[keep]
    path_c = path + [pad, 0]
    r_lo, r_hi = int(path_c[:, 0].min() - hwmax - 2), int(path_c[:, 0].max() + hwmax + 2)
    c_lo, c_hi = int(path_c[:, 1].min() - hwmax - 2), int(path_c[:, 1].max() + hwmax + 2)
    gr, gc = np.mgrid[r_lo:r_hi, c_lo:c_hi]
    q = np.stack([gr.ravel(), gc.ravel()], 1).astype(np.float32)
    dist, ix = cKDTree(path_c).query(q)
    tang = np.gradient(path_c, axis=0); tang /= np.linalg.norm(tang, axis=1, keepdims=True)
    nrm = np.stack([-tang[:, 1], tang[:, 0]], 1)
    t_off = ((q - path_c[ix]) * nrm[ix]).sum(1)
    s_here = sl[ix]
    # where the two strands' chains meet: the point near the top where they look most alike
    def tex(st, d):
        si = idx(st, d)
        T = st["mk"].shape[1]
        return ndimage.map_coordinates(st["mk"], [np.repeat(si[:, None], T, 1), np.tile(np.arange(T)[None], (len(si), 1))], order=1)
    Pm = max(S[0]["L"] * S[0]["step"], S[1]["L"] * S[1]["step"])
    best = None
    for mid_s in np.arange(total / 2 - min(Pm, total / 3) / 2, total / 2 + min(Pm, total / 3) / 2, 1.0):
        win = np.arange(-8, 9, 1.0)
        a = tex(S[0], mid_s + win); b = tex(S[1], total - mid_s - win)
        wa, wb = a.shape[1], b.shape[1]; wmin = min(wa, wb)
        a = a[:, (wa - wmin) // 2:(wa - wmin) // 2 + wmin]; b = b[:, (wb - wmin) // 2:(wb - wmin) // 2 + wmin][:, ::-1]
        err = np.abs(a - b).mean()
        if best is None or err < best[0]:
            best = (err, mid_s)
    mid_s = best[1]
    acc = np.zeros((q.shape[0], 3), np.float32); accm = np.zeros(q.shape[0], np.float32); wsum = np.zeros(q.shape[0], np.float32)
    fade = 10.0
    for side, st in enumerate(S):
        d_from = s_here if side == 0 else total - s_here
        lim = mid_s if side == 0 else total - mid_s
        wgt = np.clip((lim - d_from) / fade + 0.5, 0, 1)
        tt = -(t_off if side == 0 else -t_off)
        si = idx(st, d_from)
        ti = (tt + st["hw"]) / st["step"]
        ok = (np.abs(tt) <= st["hw"]) & (wgt > 0) & (gr.ravel() < pad + st["r0"] + 0.5) | (np.abs(tt) <= st["hw"]) & (wgt > 0) & (d_from < 0)
        coords = [si[ok], ti[ok]]
        for c in range(3):
            acc[ok, c] += wgt[ok] * ndimage.map_coordinates(st["col"][..., c], coords, order=1, mode="nearest")
        accm[ok] += wgt[ok] * ndimage.map_coordinates(st["mk"], coords, order=1, mode="nearest")
        wsum[ok] += wgt[ok]
    good = wsum > 0.01
    sub = out[r_lo:r_hi, c_lo:c_hi].reshape(-1, 3); subm = om[r_lo:r_hi, c_lo:c_hi].ravel()
    sub[good] = acc[good] / wsum[good, None]
    subm[good] = accm[good] / wsum[good]
    out[r_lo:r_hi, c_lo:c_hi] = sub.reshape(r_hi - r_lo, c_hi - c_lo, 3)
    om[r_lo:r_hi, c_lo:c_hi] = subm.reshape(r_hi - r_lo, c_hi - c_lo)
    info = dict(tracked=[s['tracked'] for s in S], pad=pad, periods=[s["L"] * s["step"] for s in S], corr=[s["corr"] for s in S])
    return out, om > 0.5, info
