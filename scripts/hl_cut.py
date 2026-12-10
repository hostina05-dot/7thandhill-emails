"""Cut Sally's HL piece and prop photos out of their paper with BiRefNet (rembg's birefnet-general), once:
the alpha mattes go to assets/photos/hl-cut/NN.png and assets/photos/hl-props-cut/NAME.png, and
hl_pieces.py lays the pieces with them. A matte already there is kept.

    pip install "rembg[cpu]"        (the model, ~1 GB, downloads on first use)
    python3 scripts/hl_cut.py       (each photo in its own process: the model leaks memory between images)
"""
import subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PIECES, PROPS = ROOT / "assets/photos/hl-pieces", ROOT / "assets/photos/hl-props"
JOBS = [(f, ROOT / "assets/photos/hl-cut" / (f.stem + ".png")) for f in sorted(PIECES.glob("*.jpg"))]
JOBS += [(PROPS / n, ROOT / "assets/photos/hl-props-cut" / (Path(n).stem + ".png")) for n in ("seal.png", "candles.png", "bag.png", "book.jpg")]


def one(src, out):
    from PIL import Image
    from rembg import new_session, remove
    out.parent.mkdir(parents=True, exist_ok=True)
    remove(Image.open(src).convert("RGB"), session=new_session("birefnet-general"), only_mask=True).save(out)


if __name__ == "__main__":
    if len(sys.argv) == 3:
        one(Path(sys.argv[1]), Path(sys.argv[2]))
    else:
        for src, out in JOBS:
            if not out.exists():
                subprocess.run([sys.executable, __file__, str(src), str(out)], check=True)
                print(out.name, flush=True)
