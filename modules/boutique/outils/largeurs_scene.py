"""Largeurs des lettres de la scene du casino (tapis, ecrans des bornes) : Oswald grasse, Onest pour le cyrillique.

    python modules/boutique/outils/largeurs_scene.py              verifie la table de MachineDesign.java
    python modules/boutique/outils/largeurs_scene.py --installer  la recalcule depuis les polices du noyau

Les modeles des machines (Java pur, sans Minecraft) reservent la place des textes avec cette table
(MachineDesign.textUnits et fit) ; le jeu les dessine avec les memes lettres (render/TexteScene). Unite : le millieme de la
hauteur des capitales.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FONT = ROOT / "modules/noyau/src/client/resources/assets/heraliz_noyau/font"
JAVA = ROOT / "modules/boutique/src/client/java/fr/heraliz/casino/client/render/scene/MachineDesign.java"
# hauteur des capitales (par em) ; le cyrillique est dessine avec les memes capitales qu'Oswald
CAP_OSWALD, CAP_ONEST = 0.810, 0.708
AUTRES = "–—‘’“”•…›‹−"


def largeurs():
    from fontTools.ttLib import TTFont
    o, c = TTFont(FONT / "oswald_bold.ttf"), TTFont(FONT / "cyrillique_bold.ttf")
    co, cc, ho, hc = o.getBestCmap(), c.getBestCmap(), o["hmtx"], c["hmtx"]

    def l(n):
        if n in co:
            return round(ho[co[n]][0] / CAP_OSWALD)
        if n in cc:
            return round(hc[cc[n]][0] / CAP_ONEST)
        return 0
    return [l(n) for n in range(0x20, 0x180)], [l(n) for n in range(0x400, 0x460)], [l(ord(x)) for x in AUTRES]


def tableau(nom, v):
    lignes, cur = [], "            "
    for n in v:
        t = "%d, " % n
        if len(cur) + len(t) > 150:
            lignes.append(cur.rstrip())
            cur = "            "
        cur += t
    lignes.append(cur.rstrip().rstrip(","))
    return "    private static final short[] %s = {\n%s};\n" % (nom, "\n".join(lignes))


def main():
    latin, cyr, autres = largeurs()
    bloc = "    // <largeurs> table ecrite par modules/boutique/outils/largeurs_scene.py --installer\n" + tableau("LATIN", latin) + tableau("CYRILLIQUE", cyr) \
        + tableau("SIGNES", autres) + "    // </largeurs>\n"
    s = JAVA.read_text(encoding="utf-8")
    m = re.search(r"    // <largeurs>.*?    // </largeurs>\n", s, re.S)
    if not m:
        raise SystemExit("[largeurs] table introuvable dans %s" % JAVA.name)
    if m.group(0) == bloc:
        print("[largeurs] a jour : %d lettres" % (sum(1 for n in latin + cyr + autres if n)))
        return 0
    if "--installer" in sys.argv:
        JAVA.write_text(s[:m.start()] + bloc + s[m.end():], encoding="utf-8")
        print("[largeurs] table recalculee")
        return 0
    print("[largeurs] table perimee : relancer avec --installer")
    return 1


if __name__ == "__main__":
    sys.exit(main())
