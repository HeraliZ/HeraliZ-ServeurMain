"""Planche avant / après d'une reprise fidèle : de face, de dos, de près, en marche. Et paires sans texte pour la page."""
import argparse
from voir import *
import planche as pl
VUES = [("de face", "debout", 28, dict(dist=76, fov=33, cible=(0, 16.8, 0))), ("de dos", "debout", 205, dict(dist=76, fov=33, cible=(0, 16.8, 0))), ("de près", "debout", 24, dict(dist=46, fov=25, cible=(0, 23.6, 0), haut=6)), ("en marche", "marche", 58, dict(dist=78, fov=34, cible=(0, 16.6, 0)))]
def main():
    a = argparse.ArgumentParser(); a.add_argument("sortie"); a.add_argument("noms", nargs="+"); a.add_argument("--racine", default=str(APRES)); a.add_argument("--titre", default="Même armure, en mieux : avant / après"); a.add_argument("--page"); a.add_argument("--q", type=int, default=83); a = a.parse_args(); R = Path(a.racine)
    W, H, T, tt = 394, 470, 48, 60; L_ = W * 4 + 24; B = T + 2 * H + 10; im = Image.new("RGB", (L_, tt + B * len(a.noms)), (20, 23, 28)); d = ImageDraw.Draw(im); d.text((18, 13), a.titre, fill=(240, 240, 238), font=police(27))
    for i, n in enumerate(a.noms):
        y = tt + i * B; f0, f1 = pl.compter(AVANT, n), pl.compter(R, n); t0, t1 = [Image.open(r / f"textures/models/armor/{n}.png").size for r in (AVANT, R)]; m = lambda t: t[0] * t[1] * 4 / 1048576; nom = pl.NOMS[n][0]
        d.text((18, y + 10), f"{nom}   AVANT", fill=(236, 156, 126), font=police(21)); d.text((18 + d.textlength(f"{nom}   AVANT", font=police(21)) + 14, y + 15), f"{f0} faces, image {m(t0):.1f} Mo".replace(".", ","), fill=(190, 196, 204), font=police(16, False))
        x1 = W * 2 + 24; d.text((x1 + 8, y + 10), f"{nom}   APRÈS", fill=(146, 224, 156), font=police(21)); d.text((x1 + 8 + d.textlength(f"{nom}   APRÈS", font=police(21)) + 14, y + 15), f"{f1} faces ({(f1 / f0 - 1) * 100:+.0f} %), image {m(t1):.1f} Mo".replace(".", ","), fill=(190, 196, 204), font=police(16, False))
        for c, r in ((0, AVANT), (x1, R)):
            for k, (t, ps, an, o) in enumerate(VUES):
                q = carte(tenue(r, n, ps), W, H, an, **o); xx, yy = c + (k % 2) * W, y + T + (k // 2) * (H + 4); im.paste(q, (xx, yy)); d.text((xx + 10, yy + H - 26), t, fill=(255, 255, 255), font=police(15), stroke_width=2, stroke_fill=(20, 30, 20))
        if a.page: pl.paire(n, R, Path(a.page))
    im.save(a.sortie, quality=a.q, optimize=True, progressive=True); print(a.sortie, im.size, os.path.getsize(a.sortie) // 1024, "Ko")
if __name__ == "__main__": main()
