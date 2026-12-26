"""Vue rapprochée d'une tenue avec la lumière de la planche."""
import sys
from planche3 import *
n = sys.argv[1]; ang = [float(x) for x in sys.argv[2].split(",")]; cy, h = float(sys.argv[3]), float(sys.argv[4]); W, H = 700, 900; im = Image.new("RGB", (W * len(ang), H)); sc = perso(n)
for i, a in enumerate(ang):
    c, al, r = rendre([sc], [(0, 0, 0, a)], W, H, 0, float(sys.argv[5]) if len(sys.argv) > 5 else 5, 230, math.degrees(2 * math.atan(h / 2 / 230)), (0, cy, 0)); z = composer(fondre(W, H, 2), c, al, r); im.paste(Image.fromarray((np.clip(z, 0, 1) * 255).astype(np.uint8)), (i * W, 0))
im.save(S4 / f"g_{n}.png")
