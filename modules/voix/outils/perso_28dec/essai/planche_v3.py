"""Planche de contrôle « avant / après » du vécu du survivant (demande du 28/12 : « trop propre, pas assez DayZ »).

    python modules/voix/outils/perso_28dec/essai/planche_v3.py <dossier de travail> [planche.jpg]

Fabrique les quatre mêmes personnages deux fois avec le peintre du jeu (essai.py) : sans le vécu, puis avec, du plus propre qu'on puisse
choisir au plus sale. Écrit maquettes/perso_28dec/planches/perso_v3_dayz.jpg.
"""
import os
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ICI = Path(__file__).resolve().parent
RACINE = ICI.parents[4]
ARGS = ("1024 4 WEAR clean,clean,dusty,dirty HAIR_STYLE short_messy,side_part,shoulder_length,crew SHIRT_STYLE tshirt,flannel,hoodie,jacket "
        "PANTS_STYLE jeans,cargo,jeans,cargo FACIAL_HAIR none,stubble,none,full_beard SKIN_TONE 6,1,3,2").split()
ETATS = ("état : propre (le minimum)", "état : propre (le minimum)", "état : poussiéreux", "état : sale")


def police(taille):
    for p in sorted((RACINE / "modules").glob("*/src/client/resources/assets/*/font/dmsans*.ttf")):
        return ImageFont.truetype(str(p), taille)
    return ImageFont.load_default()


def main():
    travail = Path(sys.argv[1]).resolve()
    sortie = Path(sys.argv[2]).resolve() if len(sys.argv) > 2 else RACINE / "maquettes/perso_28dec/planches/perso_v3_dayz.jpg"
    for nom, env in (("avant", dict(os.environ, PERSO_PROPRE="1")), ("apres", dict(os.environ))):
        env.pop("PERSO_PROPRE", None) if nom == "apres" else None
        subprocess.run([sys.executable, str(ICI / "essai.py"), str(travail / nom), *ARGS], check=True, env=env)
        subprocess.run([sys.executable, str(ICI / "apercu.py"), str(travail / nom), str(travail / f"{nom}.png"), "0", "1", "2", "3"], check=True)
        subprocess.run([sys.executable, str(ICI / "apercu.py"), str(travail / nom), str(travail / f"{nom}_tete.png"), "0", "1", "2", "3", "--zoom", "tete"], check=True)
    corps = [Image.open(travail / f"{n}.png").convert("RGB") for n in ("avant", "apres")]
    tetes = [Image.open(travail / f"{n}_tete.png").convert("RGB") for n in ("avant", "apres")]
    rang = corps[0].height // 4
    vue, vt = corps[0].width // 4, tetes[0].width // 2
    marge, haut = 26, 150
    largeur = marge * 5 + 4 * vue + 2 * vt
    planche = Image.new("RGB", (largeur, haut + 4 * (rang + 44) + 20), (30, 32, 38))
    d = ImageDraw.Draw(planche)
    d.text((marge, 22), "PERSONNAGE V3 : UN SURVIVANT, PLUS UN DESSIN ANIMÉ PROPRE", font=police(44), fill=(240, 236, 226))
    d.text((marge, 82), "Mêmes formes nettes (yeux, nez, coupes). Peau marquée, cernes, terre ; cheveux en bataille ; tissu délavé, taché, recousu ; boue en bas ; couleurs plus sourdes ; grain.",
           font=police(24), fill=(170, 168, 160))
    x = [marge, marge * 2 + 2 * vue, marge * 3 + 4 * vue, marge * 4 + 4 * vue + vt]
    for i in range(4):
        y = haut + i * (rang + 44)
        for k, (titre, couleur) in enumerate((("AVANT", (150, 150, 150)), ("APRÈS, " + ETATS[i], (232, 190, 96)))):
            d.text((x[k], y), titre, font=police(26), fill=couleur)
            d.text((x[2 + k], y), titre.split(",")[0], font=police(26), fill=couleur)
            planche.paste(corps[k].crop((0, i * rang, vue, (i + 1) * rang)), (x[k], y + 38))
            planche.paste(corps[k].crop((3 * vue, i * rang, 4 * vue, (i + 1) * rang)), (x[k] + vue, y + 38))
            planche.paste(tetes[k].crop((0, i * rang, vt, (i + 1) * rang)), (x[2 + k], y + 38))
    sortie.parent.mkdir(parents=True, exist_ok=True)
    planche.save(sortie, quality=88)
    print(sortie, planche.size)


if __name__ == "__main__":
    main()
