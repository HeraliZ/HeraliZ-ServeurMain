import sys
from voir import *
S3 = ICI.parent / "sortie3"
import voir
def buste(base, casque=None, racine=S3, visage=True, ps="debout"):
    """Buste actuel de la tenue « base », avec le casque neuf (ou celui d'aujourd'hui)."""
    voir.EXCLURE = "demineur_col" if casque else None
    return tenue(AVANT, base, ps, sauf=("head",) + (() if visage else ("face",)), plus=[(racine, casque, "head")] if casque else [(AVANT, base, "head")])
def vues(base, casque, W, H, tours=(0, 38, 90, 180), visage=True, **k):
    im = Image.new("RGB", (W * len(tours), H)); o = dict(dist=60, fov=25, cible=(0, 26.6, 0), haut=4, ombre=False); o.update(k); f = Image.new("RGB", (W, H)); g = np.linspace(0, 1, H)[:, None, None]; f = Image.fromarray(((np.array([.72, .80, .90]) * (1 - g) + np.array([.90, .93, .96]) * g) * 255 * np.ones((1, W, 1))).astype(np.uint8))
    for i, a in enumerate(tours): im.paste(carte(buste(base, casque, visage=visage), W, H, a, f=f, **o), (i * W, 0))
    return im
if __name__ == "__main__":
    c, base = sys.argv[1], sys.argv[2]; vues(base, c, 620, 640, dist=44, cible=(0, 27.8, 0)).save(S3 / f"v_{c}.png")
