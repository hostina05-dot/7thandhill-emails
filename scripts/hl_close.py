"""Close a necklace whose chain runs out of the top of its photo (hl_chain.close), once, into
assets/photos/hl-closed/NNN.png (+ -mask.png, .json). hl_pieces.photo() then uses these.

    python3 scripts/hl_close.py [n ...]
"""
import json, sys
import numpy as np
from PIL import Image
import hl_chain, hl_pieces as P

# photo no. -> how to close it (see hl_chain.close); 111/112 are the two necklaces of photo 11
CLOSE = {
    # none: a drawn closure misleads about a necklace's length and clasp; every chain ends in a soft fade instead

}

if __name__ == "__main__":
    P.CLOSED_DIR.mkdir(exist_ok=True)
    for n in [int(a) for a in sys.argv[1:]] or CLOSE:
        out, om, info = hl_chain.close(n, **CLOSE[n])
        Image.fromarray((np.clip(out, 0, 1) * 255 + .5).astype(np.uint8)).save(P.CLOSED_DIR / f"{n:03d}.png", optimize=True)
        Image.fromarray((om * 255).astype(np.uint8)).save(P.CLOSED_DIR / f"{n:03d}-mask.png", optimize=True)
        (P.CLOSED_DIR / f"{n:03d}.json").write_text(json.dumps(dict(pad=int(info["pad"]), kw=CLOSE[n])))
        print(n, {k: (np.round(v, 2).tolist() if not isinstance(v, int) else v) for k, v in info.items()}, flush=True)
