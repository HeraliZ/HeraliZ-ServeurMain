"""Chèche et bandana vus d'en dessous et d'au-dessus : origine | livré."""
import sys
from eclats import *
S_ = Path('TRAVAIL/armures'); R = []
for n, la, ha in (("vipere", 255, -12), ("vipere", 30, 25), ("citadin", 345, 25), ("siberie", 165, 4), ("siberie", 345, 4), ("citadin", 60, -12)):
    for L in (AVANT, S_ / "dix/livraison/assets/heraliz_armory"): voir._ims.clear(); R.append(rendu(prep(L, n), n, la, ha, W=900, H=1800)[0:560, 200:700])
Image.fromarray(np.vstack([np.hstack(R[:6]), np.hstack(R[6:])]).astype(np.uint8)).save(sys.argv[1])
