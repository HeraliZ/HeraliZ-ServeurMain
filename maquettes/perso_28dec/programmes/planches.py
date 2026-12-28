"""Les trois planches du 28/12.   python3 planches.py [zombies] [perso] [pnj]

Export.java est compilé au premier lancement avec les classes du créateur (modules/voix, lues sur place). TRAVAIL (variable d'environnement) : dossier
de travail, hors du dépôt. Demande Java 17 ou plus, Python 3, numpy et Pillow.
"""
import os
import subprocess
import sys
from pathlib import Path

from moteur import *

ICI = Path(__file__).resolve().parent
OUT = ICI.parent / "planches"
W_ = Path(os.environ.get("TRAVAIL", "/tmp/perso_28dec"))
CLAIR, GRIS, OR = (238, 240, 244), (160, 167, 180), (232, 195, 106)
ZT = RACINE / "modules/monde/src/client/resources/assets/heralisz_utils/textures/entity/zombies"
MENTION = "Rendus de programme (pas des captures du jeu). Aujourd'hui et proposé : même moteur, même lumière, même cadrage, pixels non lissés."


def exporter(nom, a):
    from perso import choix
    (W_ / "avant").mkdir(parents=True, exist_ok=True)
    if not (W_ / "cls/Export.class").exists():
        v = RACINE / "modules/voix/src"
        src = [f for f in (v / "commun/java/com/caracrea/character").glob("*.java") if "Codec" not in f.name]
        src += [f for q in ("model", "paint") for f in (v / "client/java/com/caracrea" / q).glob("*.java")]
        subprocess.run(["javac", "-encoding", "UTF-8", "-d", str(W_ / "cls"), *map(str, src), str(ICI / "Export.java")], check=True, stderr=subprocess.DEVNULL)
    subprocess.run(["java", "-cp", str(W_ / "cls"), "Export", str(W_ / "avant"), nom, choix(a)], check=True, stderr=subprocess.DEVNULL)


def tete_de(im, titre, sous):
    d = ImageDraw.Draw(im)
    d.text((40, 26), titre, font=pol(46, True), fill=CLAIR)
    for i, l in enumerate(sous):
        d.text((40, 88 + 32 * i), l, font=pol(24), fill=GRIS)
    return d


def bande(im, x, y, w, h, **k):
    im.paste(fond(w, h, **k), (x, y))


def poser_(im, r, x, y):
    im.alpha_composite(r, (x, y))


def garder(im, nom):
    OUT.mkdir(exist_ok=True)
    f = OUT / nom
    im.convert("RGB").save(f, quality=90, subsampling=0)
    print(f, im.size, os.path.getsize(f) // 1024, "ko")


def planche_zombies():
    from peinture import atlas_de
    from zombies import TOUS
    LW, n = 410, 6
    W = 40 + n * LW + 60
    h1, h2, h3 = 640, 640, 640
    im = Image.new("RGBA", (W, 170 + 96 + h1 + h2 + h3 + 3 * 40 + 150), (20, 22, 27, 255))
    d = tete_de(im, "Zombies : cinq silhouettes cassées, toujours en blocs", [MENTION, "Le premier est un zombie du jeu, avec sa vraie peau (ville_0.png). Les autres : mêmes articulations, mêmes 4 pixels par unité, même taille de texture (256 x 256)."])
    actuel = peau_de_joueur(ZT / "ville_0.png") + [machoire_du_jeu(ZT / "machoire_ville_0.png", .2)]
    L = [("AUJOURD'HUI", actuel, dict(pose={"right_arm": (-1.40, -.10, .05), "left_arm": (-1.40, .10, -.05)}))]
    L += [(t, *f()) for t, f in TOUS]
    notes = ["Capuche et seconde couche", "Mâchoire démise, œil nu", "Ventre vide, côtes à jour", "Tête sur l'épaule, moignon", "Bras trop longs, un œil", "Moitié de crâne, tibia nu"]
    ay = faces(actuel)
    y0 = 170
    for i, (t, B, k) in enumerate(L):
        x = 40 + i * LW
        c = GRIS if i == 0 else OR
        etiquette(d, (x + LW / 2, y0), t if i == 0 else t, pol(28, True), c, True)
        etiquette(d, (x + LW / 2, y0 + 36), notes[i], pol(21), GRIS, True)
        nb = faces(B)
        if i:
            assert atlas_de(B, 256) is not None and nb <= ay, (t, nb)
        etiquette(d, (x + LW / 2, y0 + 62), f"{nb} faces" + ("" if i == 0 else f"  (aujourd'hui {ay})"), pol(22, True), CLAIR, True)
        print(t, nb)
    y = y0 + 106
    for titre, h, yaw, lum in (("Trois quarts", h1, -30, JOUR), ("De face", h2, 0, JOUR), ("La nuit, lune seule", h3, -16, NUIT)):
        nuit = lum is NUIT
        bande(im, 40, y, n * LW + 20, h, **(dict(haut=(17, 20, 30), bas=(9, 10, 15)) if nuit else {}), ombres=[(LW * (i + .5), h - 42, 130) for i in range(n)])
        for i, (t, B, k) in enumerate(L):
            poser_(im, rendre(B, LW + 160, h, yaw, 6, 37.5, (0, 7.6, 0), lum=lum, **k), 40 + i * LW - 80, y)
        d.text((56, y + 12), titre, font=pol(22, True), fill=CLAIR)
        y += h + 24
    for i, l in enumerate(("Comment ils restent légers : la seconde couche de la peau (36 faces aujourd'hui, en grande partie transparentes) disparaît ; ses faces paient les blocs en relief (mâchoire, côtes, os, doigts, casque).",
                           "Seuls les points brillants des yeux gardent leur lumière la nuit, comme les yeux des araignées de Minecraft. Le nombre de faces est calculé ; le coût en jeu n'est pas mesuré.")):
        d.text((40, y + 6 + 32 * i), l, font=pol(23), fill=GRIS)
    garder(im.crop((0, 0, W, y + 90)), "planche_zombies.jpg")


def planche_perso():
    from donnees import JOUEURS
    from peinture import atlas_de
    from perso import personnage
    LW, W = 400, 2480
    im = Image.new("RGBA", (W, 2700), (20, 22, 27, 255))
    d = tete_de(im, "Le personnage du joueur : aujourd'hui / proposé", [MENTION, "Mêmes choix du créateur de part et d'autre (visage, coiffure, barbe, vêtements, couleurs). Même squelette de blocs, même taille de texture (512 x 512)."])
    L = []
    for i, (t, a) in enumerate(JOUEURS):
        exporter(f"j{i}", a)
        L.append((t, perso_du_jeu(W_ / "avant", f"j{i}"), personnage(a)))
        assert atlas_de(L[-1][2], 512) is not None
    y, h = 180, 900
    bande(im, 40, y + 74, 2400, h, ombres=[(LW * (i + .5), h - 52, 135) for i in range(6)])
    for i, (t, A, P) in enumerate(L):
        x = 40 + 800 * i
        etiquette(d, (x + 400, y - 8), t, pol(30, True), CLAIR, True)
        for k, (B, nom, c) in enumerate(((A, "aujourd'hui", GRIS), (P, "proposé", OR))):
            etiquette(d, (x + 200 + 400 * k, y + 34), f"{nom} : {faces(B)} faces", pol(24, True), c, True)
            pose = {"right_arm": (.14, 0, .05), "left_arm": (-.14, 0, -.05), "right_leg": (-.12, 0, 0), "left_leg": (.12, 0, 0)}
            poser_(im, rendre(B, 440, h, -28, 6, 41, (0, 6.2, 0), pose=pose), x + 400 * k - 20, y + 74)
            print(t, nom, faces(B))
        if i:
            d.line((x, y + 90, x, y + 58 + h), fill=(70, 76, 88), width=2)
    y += 74 + h + 24
    d.text((40, y), "Les deux visages, de près", font=pol(28, True), fill=CLAIR)
    y += 46
    h = 560
    bande(im, 40, y, 2400, h)
    for i, j in enumerate((0, 1)):
        for k, B in enumerate(L[j][1:]):
            poser_(im, rendre(B, 600, h, -20 if k in (0, 1) else 0, 4, 17.2, (0, -4.3, 0)), 40 + 1200 * i + 600 * k, y)
            d.text((40 + 1200 * i + 600 * k + 18, y + 12), ("aujourd'hui", "proposé")[k], font=pol(22, True), fill=(GRIS, OR)[k])
    y += h + 24
    d.text((40, y), "De dos", font=pol(28, True), fill=CLAIR)
    y += 46
    h = 640
    bande(im, 40, y, 2400, h, ombres=[(LW * (i + .5), h - 44, 100) for i in range(6)])
    for i, (t, A, P) in enumerate(L):
        for k, B in enumerate((A, P)):
            poser_(im, rendre(B, 400, h, 152, 6, 39, (0, 6.6, 0)), 40 + 800 * i + 400 * k, y)
            d.text((40 + 800 * i + 400 * k + 16, y + h - 36), ("aujourd'hui", "proposé")[k], font=pol(20, True), fill=(GRIS, OR)[k])
    y += h + 20
    for i, l in enumerate(("En relief : nez, oreilles, barbe, mèches, col, capuche, revers de manche, bas en côtes, poche de cuisse, bout des chaussures. Ombres froides et lumières chaudes, en tons francs au lieu d'un flou.",
                           "Dessinés ici : 2 visages et 3 tenues. Les autres choix du créateur restent à peindre de la même façon.")):
        d.text((40, y + 32 * i), l, font=pol(23), fill=GRIS)
    garder(im.crop((0, 0, W, y + 84)), "planche_perso.jpg")


def planche_pnj():
    from donnees import pnj as app
    from peinture import atlas_de
    from pnj import PNJ
    W, h, LW = 2920, 720, 394
    im = Image.new("RGBA", (W, 3000), (20, 22, 27, 255))
    d = tete_de(im, "Les PNJ : Varga, Mila et Le Guide avec le nouveau personnage", [MENTION, "« Aujourd'hui » : leur vraie peau, peinte par le créateur d'après leur fichier du serveur, sur le modèle plat de Minecraft. Mêmes visage, coiffure et habits, plus quelques accessoires de métier."])
    y = 176
    for k, nom, f, P in PNJ:
        exporter(k, app(k))
        A, B = peau_de_joueur(W_ / "avant" / f"{k}_peau.png"), f()
        print(nom, faces(A), faces(B))
        d.text((40, y), nom, font=pol(32, True), fill=CLAIR)
        etiquette(d, (40 + 190, y + 46), f"aujourd'hui : {faces(A)} faces", pol(22, True), GRIS, True)
        etiquette(d, (440 + 190, y + 46), f"proposé, de dos : {faces(B)} faces", pol(22, True), OR, True)
        etiquette(d, (840 + LW * 2.5, y + 8), "Animation d'attente (cinq poses, en boucle lente)", pol(24, True), CLAIR, True)
        yy = y + 82
        bande(im, 40, yy, 380, h, ombres=[(190, h - 50, 120)])
        bande(im, 440, yy, 380, h, ombres=[(190, h - 50, 120)])
        bande(im, 840, yy, LW * 5 + 70, h, ombres=[(LW * (i + .5), h - 50, 115) for i in range(5)])
        poser_(im, rendre(A, 380, h, -24, 6, 38.5, (0, 6.5, 0)), 40, yy)
        poser_(im, rendre(B, 380, h, 150, 6, 38.5, (0, 6.5, 0)), 440, yy)
        for i, (t, pose, acc) in enumerate(P):
            poser_(im, rendre(B + (acc() if acc else []), LW + 160, h, -24, 6, 38.5, (0, 6.5, 0), **pose), 840 + LW * i - 80, yy)
            etiquette(d, (840 + LW * (i + .5), yy + h + 6), f"{i + 1}. {t}", pol(21), CLAIR, True)
        y = yy + h + 52
    for i, l in enumerate(("Poses faites avec les articulations du modèle de joueur (tête, buste, deux bras, deux jambes) : pas de coude ni de genou, rien d'impossible en jeu. Les objets tenus sont de petites boîtes accrochées au bras.",
                           "Aujourd'hui, les PNJ regardent seulement le joueur qui passe ; ces gestes n'existent pas encore.")):
        d.text((40, y + 32 * i), l, font=pol(23), fill=GRIS)
    garder(im.crop((0, 0, W, y + 84)), "planche_pnj.jpg")


if __name__ == "__main__":
    q = sys.argv[1:] or ["zombies", "perso", "pnj"]
    for n in q:
        globals()["planche_" + n]()
