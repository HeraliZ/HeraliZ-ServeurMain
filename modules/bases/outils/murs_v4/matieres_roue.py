"""matieres_roue.py [--apercu dossier] : images des cinq matières dans la roue du marteau et la fiche technique (textures/gui/tiers),
découpées dans les nouveaux murs (maquettes/bases_v4). Le cadre arrondi reste celui de l'ancienne image."""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

RACINE = Path(__file__).resolve().parents[4]
ANCIEN = RACINE / "modules/bases/src/client/resources/assets/crac/textures/gui/tiers"
NEUF = RACINE / "maquettes/bases_v4/assets/crac/textures"
# coin haut gauche et côté du carré pris dans le mur de 192 x 192 (16 points par quart de bloc)
COUPE = {"twig": (40, 40, 112), "wood": (36, 36, 120), "stone": (30, 34, 128), "metal": (4, 2, 92), "armored": (32, 32, 128)}
BORD, RAYON, S = 8, 6, 8


def faire(palier):
    cadre = Image.open(ANCIEN / (palier + ".png")).convert("RGBA")
    x, y, c = COUPE[palier]
    t = cadre.width - 2 * BORD
    m = Image.open(NEUF / "block/building" / palier / "wall.png").convert("RGB").crop((x, y, x + c, y + c)).resize((t, t), Image.LANCZOS)
    m = m.filter(ImageFilter.UnsharpMask(0.6, 40, 2))
    m = Image.blend(m, m.filter(ImageFilter.GaussianBlur(0.7)), 0.35)      # joints moins durs à petite taille
    masque = Image.new("L", (t * S, t * S), 0)
    ImageDraw.Draw(masque).rounded_rectangle((0, 0, t * S - 1, t * S - 1), RAYON * S, fill=255)
    cadre.paste(m, (BORD, BORD), masque.resize((t, t), Image.LANCZOS))
    return cadre


if __name__ == "__main__":
    sortie = Path(sys.argv[2]) if sys.argv[1:2] == ["--apercu"] else NEUF / "gui/tiers"
    sortie.mkdir(parents=True, exist_ok=True)
    for p in COUPE:
        faire(p).save(sortie / (p + ".png"), optimize=True)
    print("%d images dans %s" % (len(COUPE), sortie))
