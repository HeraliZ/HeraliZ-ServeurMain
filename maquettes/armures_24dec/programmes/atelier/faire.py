import importlib, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "tenues"))
from pathlib import Path
from monter import monter
import voir
def main():
    import argparse
    a = argparse.ArgumentParser(); a.add_argument("noms", nargs="+"); a.add_argument("--ss", type=int, default=2); a.add_argument("--sortie", default=str(Path(__file__).parent.parent / "sortie")); a.add_argument("--vue", action="store_true"); a.add_argument("--tours", default="35,215"); a = a.parse_args()
    for n in a.noms:
        t = importlib.import_module(n).faire(); monter(t, Path(a.sortie), a.ss)
        if a.vue:
            W, H = 520, 760; ts = [int(x) for x in a.tours.split(",")]; im = voir.Image.new("RGB", (W * len(ts), H)); voir._ims.clear()
            for j, k in enumerate(ts): im.paste(voir.carte(voir.tenue(Path(a.sortie), n), W, H, k, dist=62), (j * W, 0))
            im.save(Path(a.sortie) / f"vue_{n}.png")
if __name__ == "__main__": main()
