"""Casques de profil et de trois quarts, au plus près : origine | corrigé (élastiques, velcros, vis)."""
import sys
from eclats import *
S_ = Path('TRAVAIL/armures'); R = []
for n, la, ha in (("vipere", 90, 4), ("vipere", 200, 10), ("siberie", 45, -8), ("gardien", 180, 4), ("ranger", 30, 10), ("vipere", 20, 20)):
    for L in (AVANT, S_ / "dix/livraison/assets/heraliz_armory"): voir._ims.clear(); R.append(rendu(prep(L, n), n, la, ha, W=900, H=1800)[0:480, 200:700])
Image.fromarray(np.vstack([np.hstack(R[:6]), np.hstack(R[6:])]).astype(np.uint8)).save(sys.argv[1])
