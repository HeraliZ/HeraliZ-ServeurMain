"""Images des bâtiments repris de l'ancienne carte (à lancer depuis outils/ile).

  python anciennes/planches.py genre <genre> <milieu> [n] sortie.jpg       vignettes des bâtiments d'un genre et d'un milieu (recolorés)
  python anciennes/planches.py couleurs sortie.jpg ident…                   chaque bâtiment avec ses couleurs d'origine, puis recoloré
"""
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
sys.path[:0] = [str(ICI.parent), str(ICI)]
import apercu as AP  # noqa: E402
import catalogue as C  # noqa: E402
import reprise  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402


def vue(v, L=640, H=420, la=215, ta=17):
    sc = AP.scene(v)
    b = AP.utile(v)
    return AP.vue(sc, AP.cadrer(b, la, ta, 55, L / H, 1.08), la, ta, L, H, 55, 6000, 14)


def _image(x):
    return x if isinstance(x, Image.Image) else Image.fromarray(x)


def vignettes(noms, sortie, colonnes=4, L=480, H=320, titre=""):
    lignes = (len(noms) + colonnes - 1) // colonnes
    im = Image.new("RGB", (colonnes * L, lignes * (H + 22) + (34 if titre else 0)), (24, 24, 26))
    d = ImageDraw.Draw(im)
    if titre:
        d.text((10, 6), titre, fill=(255, 255, 255), font=AP.police(20))
    F = C.fiches()
    for i, n in enumerate(noms):
        f = F[n]
        x, y = (i % colonnes) * L, (i // colonnes) * (H + 22) + (34 if titre else 0)
        im.paste(_image(vue(reprise.volume(n), L, H)).convert("RGB"), (x, y))
        d.text((x + 6, y + H + 3), "%s  %s/%s  %dx%d h%d  %s, %d étage(s), ×%d" % (n, f["genre"], f["milieu"], *reprise.taille(f)[::2], f["h"], f["lieu"], f["etages"], f["copies"]), fill=(230, 230, 230), font=AP.police(13, False))
    im.save(sortie, quality=88)
    print(sortie, im.size)


def couleurs(noms, sortie, L=640, H=420, titre="Bâtiments de l'ancienne carte : à gauche ses couleurs d'origine, à droite ses couleurs revues (table anciennes/couleurs.json)"):
    """Chaque bâtiment deux fois, côte à côte : tel qu'il était, puis recoloré pour son milieu. Deux bâtiments par ligne."""
    F = C.fiches()
    lignes = (len(noms) + 1) // 2
    im = Image.new("RGB", (4 * L + 36, lignes * (H + 34) + 52), (24, 24, 26))
    d = ImageDraw.Draw(im)
    d.text((12, 10), titre, fill=(255, 255, 255), font=AP.police(26))
    for i, n in enumerate(noms):
        f = F[n]
        x, y = (i % 2) * (2 * L + 30), 52 + (i // 2) * (H + 34)
        for j, c in enumerate((False, True)):
            im.paste(_image(vue(reprise.volume(n, couleurs=c), L, H, 215, 24)).convert("RGB"), (x + j * (L + 3), y))
        d.text((x + 8, y + H + 5), "%d. %s d'origine « %s » (%s), %d × %d, %d de haut" % (i + 1, f["genre"].capitalize(), f["milieu"], f["lieu"].replace("_", " ").title(), *reprise.taille(f)[::2], f["h"]),
               fill=(235, 235, 235), font=AP.police(17, False))
        d.text((x + 8, y + 6), "avant", fill=(255, 255, 255), font=AP.police(18))
        d.text((x + L + 11, y + 6), "après", fill=(255, 255, 255), font=AP.police(18))
    Path(sortie).parent.mkdir(parents=True, exist_ok=True)
    im.save(sortie, quality=90)
    print(sortie, im.size)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["genre"]:
        l = reprise.choix(a[1].split(","), a[2].split(","))
        n = int(a[3]) if len(a) > 4 else 16
        vignettes(l[:n], a[-1], titre="%s / %s : %d sur %d" % (a[1], a[2], min(n, len(l)), len(l)))
    elif a[:1] == ["couleurs"]:
        couleurs(a[2:], a[1])
    else:
        print(__doc__)
