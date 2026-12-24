"""Planches avant / après : chaque tenue portée, de trois quarts et de dos. Et paires sans texte pour la page de validation."""
import argparse, json
from voir import *
NOMS = json.loads((ICI / "noms.json").read_text())
def compter(r, n, loin=False):
    k = 0
    for f in (r / "armor" / n).glob("*.json"):
        d = json.loads(f.read_text()); k += sum(len(c["faces"]) for v in d.get("parts", {}).values() for c in v if not (loin and c.get("detail"))) + sum(1 for v in d.get("faces", {}).values() for c in v if not (loin and c.get("detail")))
    return k
def ligne(n, racine, W, H, vues=((32, None), (212, None)), nvg=0):
    im = Image.new("RGB", (W * 2 * len(vues) + 8, H)); x = 0
    for r in (AVANT, racine):
        for a, _ in vues: im.paste(carte(tenue(r, n, nvg=nvg), W, H, a), (x, 0)); x += W
        x += 8
    return im
def fond_page(W, H):
    im = fond(W, H, .80); d = ImageDraw.Draw(o := Image.new("L", (W, H), 0)); return im
def paire(n, racine, sortie, W=1280, H=720):
    """Même pose, même cadrage : trois quarts à gauche, dos à droite."""
    sortie.mkdir(parents=True, exist_ok=True); tete_ = n.startswith("nocturne"); f = fond_page(W, H)
    for r, q in ((AVANT, "avant"), (racine, "apres")):
        im = f.copy()
        for k, a in enumerate((32, 208)):
            g = f.crop((k * W // 2, 0, (k + 1) * W // 2, H)); o = dict(dist=46, fov=28, cible=(0, 27.5, 0), ombre=False) if tete_ else dict(dist=76, fov=31, cible=(0, 16.6, 0)); im.paste(carte(tenue(r, n, nvg=(1 if k == 0 else 0) if tete_ else 0, lueur=tete_ and k == 0), W // 2, H, a, f=g, **o), (k * W // 2, 0))
        im.save(sortie / f"{n}_{q}.jpg", quality=85, optimize=True)
def main():
    a = argparse.ArgumentParser(); a.add_argument("sortie"); a.add_argument("noms", nargs="+"); a.add_argument("--racine", default=str(APRES)); a.add_argument("--titre", default="Tenues : avant / après"); a.add_argument("--q", type=int, default=84); a.add_argument("--page"); a = a.parse_args()
    W, H, T, tt = 396, 520, 74, 62; L_ = W * 4 + 8; im = Image.new("RGB", (L_, tt + (H + T) * len(a.noms)), (20, 23, 28)); d = ImageDraw.Draw(im); d.text((20, 14), a.titre, fill=(240, 240, 238), font=police(28)); R = Path(a.racine)
    for i, n in enumerate(a.noms):
        y = tt + i * (H + T); im.paste(ligne(n, R, W, H), (0, y + T)); nom, idee = NOMS[n]; f0, f1 = compter(AVANT, n), compter(R, n); t0, t1 = [Image.open(r / f"textures/models/armor/{n}.png").size for r in (AVANT, R)]; m = lambda t: t[0] * t[1] * 4 / 1048576
        d.text((20, y + 4), nom, fill=(255, 255, 255), font=police(24)); d.text((20 + d.textlength(nom, font=police(24)) + 16, y + 10), idee, fill=(196, 203, 212), font=police(17, False))
        d.text((20, y + 42), f"AVANT : {f0} faces, texture {m(t0):.1f} Mo".replace(".", ","), fill=(232, 150, 120), font=police(17)); d.text((W * 2 + 28, y + 42), f"APRÈS : {f1} faces ({(f1 / f0 - 1) * 100:+.0f} %), texture {m(t1):.1f} Mo".replace(".", ","), fill=(140, 220, 150), font=police(17))
        if a.page: paire(n, R, Path(a.page))
    im.save(a.sortie, quality=a.q, optimize=True, progressive=True); print(a.sortie, im.size, os.path.getsize(a.sortie) // 1024, "Ko")
if __name__ == "__main__": main()
