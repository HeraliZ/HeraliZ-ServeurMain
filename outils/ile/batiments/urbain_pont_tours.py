"""Passerelle de fortune tendue entre les toits de deux tours : planches, chaînes et lianes. Trente-six blocs de vide dessous.
Blocs simples seulement (rien d'animé). x = 0 : parapet de la tour de l'ouest ; x = 22 : parapet de la tour de l'est."""
from diagonales import pas
from registre import batiment

L, H0, LARG = 23, 6, (2, 3, 4)                                         # longueur, niveau où l'on marche au départ, rangs de planches


def hauteurs(monte, creux=2.0):
    """Hauteur où l'on marche à chaque pas, au demi-bloc près ; jamais plus d'un demi-bloc entre deux pas."""
    h = [round(2 * (H0 + monte * x / (L - 1) - creux * 4 * (x / (L - 1)) * (1 - x / (L - 1)))) / 2 for x in range(L)]
    h[0], h[-1] = float(H0), float(H0 + monte)
    for _ in range(4):
        for x in range(1, L):
            h[x] = min(h[x], h[x - 1] + .5)
        for x in range(L - 2, -1, -1):
            h[x] = min(h[x], h[x + 1] + .5)
        h[0], h[-1] = float(H0), float(H0 + monte)
    return h


@batiment("urbain_pont_tours", "petit", (L, 15, 7), niveau=2, zones=("tcherno",), cave=0, variantes=2,
          note="passerelle suspendue entre deux toits ; option monte : écart de hauteur entre les deux toits (-2 à 2)")
def pont_tours(v, al, o):
    monte = int(o.get("monte", 0))
    h = hauteurs(monte)
    v.notes["sol"] = "pilotis"
    trous = set()
    for x in range(3, L - 3):                                          # planches manquantes : une seule par rang, jamais deux rangs de suite au même endroit
        if al.random() < .22:
            z = (2, 4)[int(al.integers(2))]
            if (x - 1, z) not in trous and (x - 1, 6 - z) not in trous:
                trous.add((x, z))
    for x in range(L):
        s = h[x]
        y = int(s) - 1 if s == int(s) else int(s)
        bord = x in (0, L - 1)
        for z in LARG:
            v.vide(x, int(s + .5), z, x, int(s + .5) + 2, z)
            if bord or (x, z) in trous:
                continue
            bois = "spruce_slab" if al.random() < .75 else "dark_oak_slab"
            v.pose(x, y, z, "%s[type=%s]" % (bois, "top" if s == int(s) else "bottom"))
            if al.random() < .30:
                v.pose(x, y - 1, z, "d:mousse_pendante")
        if bord:
            continue
        for z, f in ((1, "south"), (5, "north")):                      # lianes et mousse le long des planches
            if al.random() < .5:
                for k in range(1 + int(al.integers(4))):
                    if y - k >= 0:
                        v.pose(x, y - k, z, "vine[%s=true]" % f)
    # deux cordages lisses à hauteur de main, tenus par des suspentes
    bas = min(h)
    dg, dd = int(round(H0 - bas)), int(round(H0 + monte - bas))
    y0, n1, n2 = int(bas + .5) + 1, 4 * dg, 4 * dd
    for z in (1, 5):
        for face, x0, n, pente in (("west", n1 - 1, n1, "1x4"), ("east", n1, L - n1 - n2, "plate"), ("east", L - n2, n2, "1x4")):
            for i in range(n):
                a_, h_, p_ = pas(pente, i)
                x = x0 + (a_ if face == "east" else -a_)
                if x in (0, L - 1):
                    continue
                s = x % 3 == 1
                v.pose(x, y0 + h_, z, "d:cable_pente[facing=%s,pente=%s,suspente=%s]" % (face, p_, str(s).lower()))
                if s:
                    v.pose(x, y0 + h_ - 1, z, "d:cable_pente[facing=%s,pente=droite,suspente=false]" % face)
    for x, y, dx in ((0, H0, 1), (L - 1, H0 + monte, -1)):               # amarres sur les parapets
        for z in (1, 5):
            v.pose(x, y, z, "spruce_log[axis=y]")
            v.pose(x, y + 1, z, "spruce_log[axis=y]")
            v.pose(x, y + 2, z, "spruce_slab[type=bottom]")
    v.entree(0, 3, "west", H0)
    v.entree(L - 1, 3, "east", H0 + monte, False)
    v.notes["marche"] = [(x, h[x]) for x in range(L)]
