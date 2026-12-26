"""Images de la vie, de la nourriture et de la barre d'objets, en vrais pixels de Minecraft (24/12, choix du propriétaire : « rester dans un truc MC »).
Un caractère = un pixel de l'interface ; dessins à nous, rien de repris de Minecraft. Écrit assets/dayzhotbar/textures/gui/hud.png, lu par
com.dayzhotbar.client.Pixels (mêmes places : CASES et BARRE ci-dessous).

    python modules/interface/outils/hud_pixels.py            écrit l'image
    python modules/interface/outils/hud_pixels.py --verifier dit si elle est à jour (code 1 sinon)
"""
import sys
from pathlib import Path
from PIL import Image

SORTIE = Path(__file__).resolve().parent.parent / "src/main/resources/assets/dayzhotbar/textures/gui/hud.png"
COEUR = [".KK...KK.", "KLMK.KMMK", "KSLMKMMDK", "KLMMMMMDK", "KMMMMMDDK", ".KMMMDDK.", "..KMMDK..", "...KDK...", "....K...."]
BOITE = ["..KKKKK..", ".KWWWGGK.", ".KgGGGdK.", ".KOOOooK.", ".KOCCooK.", ".KOCCooK.", ".KOOOooK.", ".KWWGGdK.", "..KKKKK.."]
GILET = [".KK...KK.", "KAaK.KabK", "KAaaKaabK", "KAaaaaabK", ".KaPPPbK.", ".KaPPPbK.", ".KAaaabK.", ".KaPPPbK.", "..KKKKK.."]
BULLE = [".........", "..NNNNN..", ".NUUUUuN.", ".NUWWUuN.", ".NUWUUuN.", ".NUUUuuN.", ".NUuuuqN.", "..NNNNN..", "........."]
ECLAT = [".........", "..U...U..", "...N.N...", ".U.....U.", "....U....", ".U.....U.", "...N.N...", "..U...U..", "........."]
CHIFFRES = ["###,#.#,#.#,#.#,###", ".#.,##.,.#.,.#.,###", "###,..#,###,#..,###", "###,..#,.##,..#,###", "#.#,#.#,###,..#,..#",
            "###,#..,###,..#,###", "###,#..,###,#.#,###", "###,..#,..#,.#.,.#.", "###,#.#,###,#.#,###", "###,#.#,###,..#,###"]
NOIR, BLANC = (18, 11, 11), (244, 239, 233)
BASE = {"K": NOIR, "N": (22, 50, 74), "W": (218, 221, 224), "G": (155, 161, 168), "g": (185, 190, 196), "d": (102, 108, 116), "O": (190, 134, 48), "o": (142, 95, 31),
        "C": (234, 217, 174), "A": (185, 191, 198), "a": (133, 141, 150), "b": (89, 96, 104), "P": (67, 74, 82), "U": (134, 200, 230), "u": (95, 166, 204), "q": (62, 124, 166)}
# plein, clair, sombre, reflet : vie, poison, flétri, gelé, saignement, vie en plus, vie qu'on vient de perdre
VIES = [((166, 33, 27), (203, 58, 45), (116, 19, 18), (239, 165, 147)), ((113, 134, 42), (148, 171, 60), (70, 85, 26), (217, 227, 154)), ((74, 70, 73), (107, 102, 107), (43, 40, 43), (169, 164, 169)),
        ((127, 188, 217), (169, 218, 238), (79, 139, 176), (242, 252, 255)), ((138, 21, 18), (174, 38, 32), (82, 10, 11), (217, 138, 124)), ((208, 158, 48), (238, 200, 92), (150, 104, 24), (255, 240, 190)),
        ((231, 185, 174), (243, 211, 203), (201, 143, 132), (255, 255, 255))]
MALADE = {"O": (127, 138, 53), "o": (93, 102, 38), "C": (201, 206, 150)}


def image():
    im = Image.new("RGBA", (256, 64), (0, 0, 0, 0))

    def poser(dessin, x, y, pal, garde=lambda c, i: True):
        for j, l in enumerate(dessin):
            for i, c in enumerate(l):
                if c != "." and garde(c, i):
                    im.putpixel((x + i, y + j), tuple(pal[c]) + ((255,) if len(pal[c]) == 3 else ()))

    def fond(dessin, x, bord):
        """Signe vide : contour, puis un creux sombre."""
        pal = {c: (56, 46, 48, 224) if c in "LSWACg" else (39, 32, 34, 224) for l in dessin for c in l}
        poser(dessin, x, 0, dict(pal, K=bord))
    # ligne 0 : fonds (cœur, cœur au coup reçu, boîte, gilet), puis bulles
    fond(COEUR, 0, NOIR), fond(COEUR, 9, BLANC), fond(BOITE, 18, NOIR), fond(GILET, 27, NOIR)
    poser(BULLE, 36, 0, BASE), poser(ECLAT, 45, 0, BASE)
    # lignes 9 (entiers) et 18 (moitiés) : sans contour, posés sur les fonds
    for y, moitie in ((9, False), (18, True)):
        g, d = (lambda c, i: c != "K" and (not moitie or i <= 4)), (lambda c, i: c != "K" and (not moitie or i >= 4))
        for n, (m, l, s, r) in enumerate(VIES):
            poser(COEUR, 9 * n, y, {"M": m, "L": l, "D": s, "S": r}, g)
        poser(BOITE, 63, y, BASE, d), poser(BOITE, 72, y, dict(BASE, **MALADE), d), poser(GILET, 81, y, BASE, g)
    for i, l in enumerate([(122, 16, 16), (122, 16, 16), (122, 16, 16), (166, 33, 27), (166, 33, 27)]):   # goutte de sang
        im.putpixel((90, 9 + i), l + (255,))
    im.putpixel((90, 12), (203, 58, 45, 255)), im.putpixel((91, 12), (166, 33, 27, 255)), im.putpixel((91, 13), (166, 33, 27, 255))
    # numéros des cases (3 x 5) et leur ombre
    for n, c in enumerate(CHIFFRES):
        for j, l in enumerate(c.split(",")):
            for i, p in enumerate(l):
                if p == "#":
                    im.putpixel((100 + 4 * n + i, 9 + j), (255, 255, 255, 255))
    # une case (20 x 22), le bout droit de la barre (1), la case de l'autre main (22 x 22), le cadre de la case choisie (24 x 24)
    def rect(x, y, w, h, c):
        im.paste(Image.new("RGBA", (w, h), c + ((255,) if len(c) == 3 else ())), (x, y))

    def case(x, y):
        rect(x, y, 20, 20, (107, 106, 104)), rect(x, y, 20, 1, (143, 142, 139)), rect(x, y, 1, 20, (143, 142, 139)), rect(x, y + 19, 20, 1, (67, 66, 64)), rect(x + 19, y, 1, 20, (67, 66, 64))
        rect(x + 2, y + 2, 16, 16, (45, 44, 43, 235)), rect(x + 2, y + 2, 16, 1, (28, 27, 26, 240)), rect(x + 2, y + 2, 1, 16, (28, 27, 26, 240))
    B = (18, 15, 15)
    rect(0, 32, 20, 22, B), case(0, 33), rect(20, 32, 1, 22, B)
    rect(24, 32, 22, 22, B), case(25, 33)
    for q, c in enumerate(((18, 15, 15), (241, 238, 232), (169, 166, 160))):
        for x, y, w, h in ((q, q, 24 - 2 * q, 1), (q, 23 - q, 24 - 2 * q, 1), (q, q, 1, 24 - 2 * q), (23 - q, q, 1, 24 - 2 * q)):
            rect(48 + x, 32 + y, w, h, c)
    return im


if __name__ == "__main__":
    im = image()
    if "--verifier" in sys.argv:
        bon = SORTIE.exists() and Image.open(SORTIE).convert("RGBA").tobytes() == im.tobytes()
        print("[hud_pixels]", "à jour" if bon else "à refaire")
        sys.exit(0 if bon else 1)
    SORTIE.parent.mkdir(parents=True, exist_ok=True)
    im.save(SORTIE, optimize=True)
    print("[hud_pixels]", SORTIE.name, im.size, SORTIE.stat().st_size, "octets")
