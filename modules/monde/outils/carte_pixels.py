"""Signes de la carte du monde (touche M), en vrais pixels de Minecraft (24/12, choix du propriétaire : « rester dans un truc MC »).
Un caractère = un pixel de l'interface ; dessins à nous, rien de repris de Minecraft. Écrit assets/heraliz_carte/textures/gui/carte.png,
lu par fr.heraliz.carte.client.Pixels : cases de 12 x 12, dans l'ordre de SIGNES (dix par ligne), dessin au milieu.
Les signes en blanc et gris sont teintés dans le jeu (couleur d'un clan, d'un ping).

    python modules/monde/outils/carte_pixels.py            écrit l'image
    python modules/monde/outils/carte_pixels.py --verifier dit si elle est à jour (code 1 sinon)
"""
import sys
from pathlib import Path
from PIL import Image

SORTIE = Path(__file__).resolve().parent.parent / "src/client/resources/assets/heraliz_carte/textures/gui/carte.png"
CASE = 12
K, B, S = (18, 12, 11), (255, 255, 255), (196, 196, 196)
SORTIE_9 = [".KKKKKKK.", "KGGGGGGGK", "KGGGWGGGK", "KGGWWWGGK", "KGWWWWWGK", "KGGGWGGGK", "KGGGWGGGK", "KgggggggK", ".KKKKKKK."]
SORTIE_7 = [".KKKKK.", "KGGWGGK", "KGWWWGK", "KWWWWWK", "KGGWGGK", "KggWggK", ".KKKKK."]
OUVERTE, FERMEE = {"G": (52, 178, 92), "g": (34, 124, 62), "W": (244, 252, 246)}, {"G": (92, 104, 96), "g": (66, 76, 70), "W": (170, 178, 172)}
BLEU = {"C": (74, 138, 196), "c": (48, 96, 144), "W": (240, 244, 248)}
TRAIN = {"R": (150, 74, 54), "r": (108, 50, 38), "W": (208, 226, 236), "Y": (246, 214, 112)}
OR = {"Y": (236, 196, 92), "y": (190, 146, 54)}
SIGNES = [
    ("sortie", SORTIE_9, OUVERTE), ("sortie_fermee", SORTIE_9, FERMEE),
    ("recycleur", ["..KKKKK..", ".KCCCCCK.", "KCCWWCCCK", "KCWCCCWCK", "KCWCCCWCK", "KCCCWWCCK", "KcCCCCCcK", ".KcccccK.", "..KKKKK.."], BLEU),
    ("gare", [".KKKKKKK.", "KRRRRRRRK", "KRWWRWWRK", "KRWWRWWRK", "KRRRRRRRK", "KrYrrrYrK", ".KKKKKKK.", ".K.K.K.K.", "K..K.K..K"], TRAIN),
    ("drapeau", [".KKKKKK..", ".KBBBBBK.", ".KBBBBBBK", ".KSBBBBK.", ".KKKKKK..", ".K.......", ".K.......", ".K.......", "KKK......"], {}),
    ("maison", ["....K....", "...KTK...", "..KTTTK..", ".KTTTTTK.", "KTTTTTTTK", ".KMMMMMK.", ".KMMDDMK.", ".KMMDDMK.", ".KKKKKKK."], {"T": (166, 92, 58), "M": (226, 212, 186), "D": (92, 62, 44)}),
    ("point", [".........", "....K....", "...KYK...", "..KYYYK..", ".KYYYYYK.", "..KyYyK..", "...KyK...", "....K....", "........."], OR),
    ("membre", ["..KKKKK..", ".KPPPPPK.", ".KPKPKPK.", ".KPPPPPK.", "..KKKKK..", ".KVVVVVK.", "KVVVVVVVK", "KVVVVVVVK", "KKKKKKKKK"], {"P": (222, 178, 140), "V": (86, 134, 206)}),
    ("grille", ["K..K..K..", "KKKKKKKKK", "K..K..K..", "K..K..K..", "KKKKKKKKK", "K..K..K..", "K..K..K..", "KKKKKKKKK", "K..K..K.."], {"K": (214, 208, 196)}),
    ("mur", ["KKKKKKKKK", "KbbKbbbbK", "KKKKKKKKK", "KbbbbKbbK", "KKKKKKKKK", "KbbKbbbbK", "KKKKKKKKK", "KbbbbKbbK", "KKKKKKKKK"], {"b": (170, 84, 66)}),
    ("fleche", ["....K....", "...KBK...", "...KBK...", "..KBBBK..", "..KBBBK..", ".KBBBBBK.", ".KBBKBBK.", "KBBK.KBBK", "KKK...KKK"], {}),
    ("avion", ["....K....", "...KBK...", "..KKBKK..", ".KBBBBBK.", "KBBBBBBBK", "KKKKBKKKK", "..KBBBK..", "..KKBKK..", "....K...."], {"B": (217, 222, 232)}),
    ("militaire", [".KKKKKKK.", "KOOOOOOOK", "KOOOKOOOK", "KOOKKKOOK", "KOKKKKKOK", "KOOKKKOOK", "KOKOOOKOK", "KoooooooK", ".KKKKKKK."], {"O": (214, 112, 58), "o": (158, 76, 36)}),
    ("eclair", ["....KKKK.", "...KYYYK.", "..KYYYK..", ".KYYYKKK.", ".KYYYYYK.", ".KKKYYK..", "..KYYK...", "..KYK....", "..KK....."], OR),
    ("usine", [".KK......", ".KGK.....", ".KGK.K..K", ".KGKKGKKG", ".KGGGGGGG", "KGGGGGGGK", "KGYGYGYGK", "KGGGGGGGK", "KKKKKKKKK"], {"G": (150, 146, 138), "Y": (246, 214, 112)}),
    ("ancre", ["...KKK...", "..KBKBK..", "...KBK...", ".KKKBKKK.", ".KBBBBBK.", ".KKKBKKK.", "KBKKBKKBK", "KBBBBBBBK", ".KKKKKKK."], {"B": (127, 196, 255)}),
    ("croix", [".KKKKKKK.", "KBBBBBBBK", "KBBBRBBBK", "KBBBRBBBK", "KBRRRRRBK", "KBBBRBBBK", "KBBBRBBBK", "KBBBBBBBK", ".KKKKKKK."], {"R": (206, 58, 52)}),
    ("ping", ["....K....", "...KBK...", "..KBBBK..", ".KBBBBBK.", "KBBBBBBBK", ".KBBBBBK.", "..KSSSK..", "...KSK...", "....K...."], {}),
    ("helico", ["K.......K", ".K..K..K.", "..KKBKK..", "..KBBBK..", ".KKBBBKK.", "..KBBBK..", ".K.KBK.K.", "K..KBK..K", "...KKK..."], {}),
    ("epave", ["KK.....KK", "KFK...KFK", ".KFK.KFK.", "..KFKFK..", "...KFK...", "..KFKFK..", ".KFK.KFK.", "KFK...KFK", "KK.....KK"], {"F": (232, 160, 62)}),
    ("sortie_p", SORTIE_7, OUVERTE), ("sortie_fermee_p", SORTIE_7, FERMEE),
    ("recycleur_p", ["..KKK..", ".KCWCK.", "KCWCCCK", "KWCCCWK", "KCCCWCK", ".KcWcK.", "..KKK.."], BLEU),
    ("gare_p", [".KKKKK.", "KRRRRRK", "KWWRWWK", "KRRRRRK", "KYrrrYK", ".KKKKK.", "K.K.K.K"], TRAIN),
    ("allie", ["..KKK..", ".KBBBK.", "KBBBBBK", "KBBBBBK", "KBBBBBK", ".KSSSK.", "..KKK.."], {}),
    ("plus", ["...B...", "...B...", "...B...", "BBBBBBB", "...B...", "...B...", "...B..."], {}),
    ("moins", [".......", ".......", ".......", "BBBBBBB", ".......", ".......", "......."], {}),
    ("plein", ["BBBBB"] * 5, {}),
    # événements (26/12, MarquesEvenement) : convoi militaire (camion de profil), navire, plateforme en mer
    ("convoi", [".........", ".KKKKKK..", "KBBBBBBKK", "KBSBSBBKK", "KBBBBBBBB", "KSSSSSSSS", "KKKKKKKKK", ".KBK..KBK", "..K....K."], {}),
    ("navire", ["....K....", "...KBK...", "..KBBBK..", "..KSBSK..", "KKKBBBKKK", "KBBBBBBBK", ".KSSSSSK.", "..KSSSK..", "...KKK..."], {}),
    ("plateforme", ["...K.K...", "...KBK...", "...KBK.K.", "..KBSBKBK", "KKKKKKKKK", "KBBBBBBBK", "KKKKKKKKK", ".KSK.KSK.", ".KSK.KSK."], {}),
]


def image():
    im = Image.new("RGBA", (128, 48), (0, 0, 0, 0))
    for n, (nom, dessin, pal) in enumerate(SIGNES):
        pal = dict({"K": K, "B": B, "S": S}, **pal)
        x, y = n % 10 * CASE + (CASE - len(dessin[0])) // 2, n // 10 * CASE + (CASE - len(dessin)) // 2
        assert len({len(l) for l in dessin}) == 1, nom
        for j, l in enumerate(dessin):
            for i, c in enumerate(l):
                if c != ".":
                    im.putpixel((x + i, y + j), pal[c] + (255,))
    return im


if __name__ == "__main__":
    im = image()
    if "--verifier" in sys.argv:
        pareil = SORTIE.is_file() and Image.open(SORTIE).convert("RGBA").tobytes() == im.tobytes()
        print("[carte_pixels] %s" % ("à jour" if pareil else "PAS À JOUR : relancer sans --verifier"))
        sys.exit(0 if pareil else 1)
    SORTIE.parent.mkdir(parents=True, exist_ok=True)
    im.save(SORTIE, optimize=True)
    print("[carte_pixels] %d signes, %d octets" % (len(SIGNES), SORTIE.stat().st_size))
