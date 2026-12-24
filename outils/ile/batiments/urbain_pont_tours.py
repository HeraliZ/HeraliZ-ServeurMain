"""Passerelle de fortune tendue entre les toits de deux tours : planches et cordes nouées à des poteaux plantés sur les deux terrasses (passerelle.py), lianes. Trente-six blocs de vide dessous.
Blocs simples seulement (rien d'animé). x = 0 : parapet de la tour de l'ouest ; x = 22 : parapet de la tour de l'est."""
from passerelle import tendre
from registre import batiment

L, H0, LARG = 23, 6, (2, 3, 4)                                         # longueur, niveau où l'on marche au départ, rangs de planches


@batiment("urbain_pont_tours", "petit", (L, 15, 7), niveau=2, zones=("tcherno",), cave=0, variantes=2,
          note="passerelle suspendue entre deux toits ; option monte : écart de hauteur entre les deux toits (-2 à 2)")
def pont_tours(v, al, o):
    monte = int(o.get("monte", 0))
    v.notes["sol"] = "pilotis"
    for x, y in ((0, H0), (L - 1, H0 + monte)):                        # le parapet est ouvert : on passe entre les deux poteaux
        v.vide(x, y, LARG[0], x, y + 2, LARG[-1])
    c = tendre(v, (1, H0, LARG[0]), (L - 2, H0 + monte, LARG[0]), 1.8, len(LARG), 0.16)
    for x, y, z, niv, _ in c:                                          # lianes le long des planches, mousse dessous : accrochées aux planches, jamais dans le vide
        if niv <= 2 and al.random() < .55:
            v.pose(x, y - 1, z, "d:mousse_pendante")
    v.entree(0, 3, "west", H0)
    v.entree(L - 1, 3, "east", H0 + monte, False)
    haut = {x: h for x, _, _, _, h in c}
    v.notes["marche"] = [(0, float(H0))] + [(x, round(haut[x] * 2) / 2) for x in sorted(haut)] + [(L - 1, float(H0 + monte))]
