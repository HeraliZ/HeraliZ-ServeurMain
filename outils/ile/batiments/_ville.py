"""Aides des bâtiments de ville : plans en lettres (un caractère = un bloc), murs doublés (façade dehors, enduit dedans), fenêtres en retrait, chaînages,
corniches, balcons, combles d'ardoise, terrasses, escaliers à deux volées, meubles rangés tout seuls contre les murs.

Lettres du plan : espace = dehors ; # mur extérieur ; o fenêtre (allège, 2 de vitre) ; O vitrine (3 de haut) ; P baie vitrée ; h fenêtre haute ; D porte d'entrée ;
B porte vitrée de balcon ; G porte de garage ouverte ; + cloison ; d porte intérieure ; _ passage ; i cloison vitrée ; % poteau ; . sol ; s trémie (pas de plancher) ;
toute autre lettre : meuble de la légende, « nom@hauteur>face + autre » (l: conteneur, = bloc brut, sinon prop heraliz_decors)."""
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
for _p in (str(ICI), str(ICI.parent)):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import numpy as np  # noqa: E402

import blocs as B  # noqa: E402
from blocs import avec  # noqa: E402,F401
from registre import batiment as _batiment  # noqa: E402
from volume import CONT, DROITE, GAUCHE, OPP, VEC, Volume, cellule  # noqa: E402,F401



def batiment(*a, **k):
    """Comme registre.batiment ; garde les options (dégâts, végétation) pour la fin du chantier (Ville.finir)."""
    poser = _batiment(*a, **k)

    def deco(f):
        def g(v, alea, o):
            v.o = o
            return f(v, alea, o)
        g.__module__, g.__name__, g.__doc__ = f.__module__, f.__name__, f.__doc__
        poser(g)
        return f
    return deco


ARDOISE = dict(toit="deepslate_tile_stairs", toit_plein="deepslate_tiles", toit_dalle="deepslate_tile_slab")
TUILE = dict(toit="d:tuile_brune_escalier", toit_plein="d:tuile_brune", toit_dalle="d:tuile_brune_dalle")
ZINC = dict(toit="d:panneau_polaire_gris_escalier", toit_plein="d:panneau_polaire_gris", toit_dalle="d:panneau_polaire_gris_dalle")
_C = dict(vitre="glass_pane", porte="dark_oak_door", porte_int="d:porte_motel", dedans="d:enduit_blanc", cloison="d:enduit_blanc", sol="oak_planks", plafond="smooth_stone",
          garde="d:garde_corps", **ARDOISE)
BLANC = dict(cadre="quartz_bricks", angle="quartz_bricks", corniche="quartz_stairs", dalle="quartz_slab", colonne="quartz_pillar")
GRIS = dict(cadre="stone_bricks", angle="stone_bricks", corniche="stone_brick_stairs", dalle="stone_brick_slab", colonne="stone_bricks")
PIERRE = dict(cadre="brown_concrete", angle="brown_concrete", corniche="granite_stairs", dalle="granite_slab", colonne="brown_concrete")
_B = dict(_C, bas="stone_bricks", bas_use="cracked_stone_bricks")
_M = dict(mur="white_concrete", use="d:enduit_blanc_use")
# murs, soubassement, encadrements, toit : chaque palette a trois matières au plus en façade
PAL = {
    "creme_pierre": dict(_B, **_M, **PIERRE),                                    # crépi crème, pierre beige, ardoise
    "creme_blanc": dict(_B, **_M, **BLANC),                                      # crépi crème, pierre blanche, ardoise
    "creme_gris": dict(_B, **_M, **GRIS),                                        # crépi crème, pierre grise, ardoise
    "brique_blanc": dict(_B, mur="gray_terracotta", use="light_blue_terracotta", **BLANC),   # brique rouge-brun, pierre blanche
    "brique_gris": dict(_B, mur="gray_terracotta", use="light_blue_terracotta", **GRIS),
    "beige_blanc": dict(_B, mur="red_terracotta", use="red_terracotta", **BLANC),          # brique beige, pierre blanche
    "blanche_gris": dict(_B, mur="white_terracotta", use="lime_concrete", **GRIS),           # brique blanche, pierre grise
    "sable_blanc": dict(_B, mur="d:enduit_sable", use="d:enduit_sable_use", **BLANC),        # crépi sable, pierre blanche
    "gris_vert": dict(_B, mur="d:mur_prison", use="d:mur_prison", **GRIS),                   # crépi gris vert pâle, pierre grise
    "pierre_grise": dict(_B, mur="stone_bricks", use="cracked_stone_bricks", **BLANC),       # pierre grise, encadrements blancs : bâtiments publics
    "pierre_beige": dict(_B, mur="brown_concrete", use="granite", **BLANC),
    "beton": dict(_B, mur="light_gray_concrete", use="light_gray_wool", cadre="smooth_stone", angle="light_gray_concrete", corniche="d:beton_banche_escalier",
                  dalle="smooth_stone_slab", colonne="smooth_stone", porte="birch_door"),    # béton des années 60
}
PAL["sable_pierre"] = dict(_B, mur="orange_concrete", use="d:enduit_sable_use", **PIERRE)
PAL["sable_pierre"].update(bas="brown_concrete", bas_use="granite", **TUILE)
PAL["terre_blanc"] = dict(_B, mur="d:enduit_terre", use="d:enduit_terre", **BLANC)          # enduit taupe, pierre blanche
PAL["gris_blanc"] = dict(_B, mur="d:enduit_gris", use="d:enduit_gris", **BLANC)             # enduit gris clair, pierre blanche
PAL["claire_gris"] = dict(_B, mur="d:brique_claire", use="d:brique_claire", **GRIS)         # brique beige rosé, pierre grise
PAL["claire_pierre"] = dict(_B, mur="d:brique_claire", use="d:brique_claire", **PIERRE)
TUILE_GRISE = dict(toit="d:tuile_grise_escalier", toit_plein="d:tuile_grise", toit_dalle="d:tuile_grise_dalle")
TUILE_BRUNE = dict(toit="d:tuile_brune_escalier", toit_plein="d:tuile_brune", toit_dalle="d:tuile_brune_dalle")
TOLE = dict(toit="d:tole_grise_escalier", toit_plein="d:tole_grise", toit_dalle="d:tole_grise_dalle")
PAPIERS = ("d:enduit_blanc", "d:papier_peint_fleurs", "d:papier_peint_rayures", "d:papier_peint_vert", "d:enduit_blanc")
PARQUETS = ("d:parquet_clair", "d:parquet_sombre", "oak_planks", "spruce_planks")
ANCIENNES = ("creme_pierre", "creme_blanc", "creme_gris", "brique_blanc", "beige_blanc", "blanche_gris", "sable_blanc", "gris_vert")

LIBRE = ".,s*x"
EXT = set("#oOPBhDG")                    # cases du mur extérieur
DUR = EXT | set("+di%")                  # contre quoi un meuble s'adosse
TABLES = ("table", "bureau", "pupitre", "comptoir", "paillasse", "caisse_super")


# meubles neufs qui se fouillent : prop -> {niveau: nom du conteneur} (même dessin, même encombrement)
_VIEUX = {"t1_table_chevet_lampe": "table_chevet", "t1_bibliotheque_haute": "bibliotheque", "t1_classeur_metal_haut": "classeur_metal", "t1_etagere_garage_double": "etagere_garage"}
FOUILLE = {}
for _n in CONT:
    _p, _, _r = _n.partition("_")
    _r = _VIEUX.get(_n, _r)
    if "heraliz_decors:" + _r in B.PREVUS or "heraliz_decors:" + _r in B.DEFS:
        FOUILLE.setdefault(_r, {})[_p] = _n
SIGNATURE = ("etagere", "classeur", "cartons", "bureau", "baie", "armoire", "bibliotheque", "casier", "rayon", "paillasse", "refrigerateur", "vitrine", "portant", "caisse", "photocopieur", "moniteur")


def _nom(e):
    """'d:x', 'l:x', '=x' -> (genre, nom complet)"""
    if e[0] == "=":
        return "bloc", e[1:]
    if e.startswith("l:"):
        return "loot", e[2:]
    return "prop", "heraliz_decors:" + e.split(":")[-1]


def _case(e):
    """'nom@1>east' -> (genre, nom, hauteur, face ou None)"""
    e = e.strip()
    f = None
    if ">" in e:
        e, f = e.split(">")
        f = {"n": "north", "s": "south", "e": "east", "o": "west"}.get(f, f)
    h = 0
    if "@" in e:
        e, h = e.split("@")
    g, n = _nom(e.strip())
    return g, n, int(h), f


def empreinte(g, n):
    """Cases au sol (x, z) d'un objet, dans son repère (avant vers +z, x à droite de qui le regarde)."""
    if g == "loot":
        return sorted({(c[0], c[2]) for c in CONT[n]["cellules"]})
    if g == "prop":
        t = (B.PREVUS.get(n) or {}).get("taille") or [1, 1, 1]
        return [(i, -k) for k in range(t[2]) for i in range(t[0])]
    return [(0, 0)]


LETTRES = {k: v.split("/") for k, v in {
    "A": "###/#.#/###/#.#/#.#", "B": "##./#.#/##./#.#/##.", "C": "###/#../#../#../###", "D": "##./#.#/#.#/#.#/##.", "E": "###/#../##./#../###", "F": "###/#../##./#../#..", "G": "###/#../#.#/#.#/###",
    "H": "#.#/#.#/###/#.#/#.#", "I": "#/#/#/#/#", "J": "..#/..#/..#/#.#/###", "K": "#.#/#.#/##./#.#/#.#", "L": "#../#../#../#../###", "M": "#...#/##.##/#.#.#/#...#/#...#",
    "N": "#..#/##.#/#.##/#..#/#..#", "O": "###/#.#/#.#/#.#/###", "P": "###/#.#/###/#../#..", "R": "###/#.#/##./#.#/#.#", "S": "###/#../###/..#/###", "T": "###/.#./.#./.#./.#.",
    "U": "#.#/#.#/#.#/#.#/###", "0": "###/#.#/#.#/#.#/###", "1": ".#/##/.#/.#/.#", "2": "###/..#/###/#../###", "3": "###/..#/.##/..#/###", "-": ".../.../###/.../...", "V": "#.#/#.#/#.#/#.#/.#.", "X": "#.#/#.#/.#./#.#/#.#", "Y": "#.#/#.#/.#./.#./.#.", "Z": "###/..#/.#./#../###", " ": ".../.../.../.../..."}.items()}


EQUIV = {"t1_vestiaire": "casiers_ecole", "t1_classeur_metal": "classeur_metal", "t1_fauteuil": "fauteuil_use", "t1_canape": "canape_use", "t1_bibliotheque": "bibliotheque", "t1_lave_linge": "machine_a_laver",
         "t2_frigo": "refrigerateur", "t1_table_chevet": "table_chevet", "t1_meuble_vasque": "lavabo_colonne", "t1_cuisiniere": "cuisine_plaques", "t1_element_cuisine": "cuisine_meuble_bas",
         "t1_meuble_tv": "meuble_tele", "t1_chariot_menage": "=air", "t1_distributeur_snacks": "=air", "t2_buffet": "=air", "t1_poubelle_cuisine": "poubelle_bureau", "t1_cartons_demenagement": "cartons_archives",
         "t1_cartons_ecrases": "cartons_eventres", "t2_cartons": "cartons_archives", "t1_etagere_garage": "=air", "t2_commode": "=air", "t2_armoire": "=air", "t1_matelas": "=air", "t1_bureau_ecolier": "pupitre_ecole",
         "t1_range_chaussures": "=air", "t1_tas_vetements": "=air", "t1_sacs_poubelle": "=air", "t2_valises_anciennes": "=air", "t1_coffre_jouets": "=air", "t1_poussette": "=air", "t2_etagere_conserves": "=air",
         "t1_panier_linge": "=air", "t1_valise_ouverte": "=air"}


# vieux conteneur -> meubles neufs qui racontent la même chose (essayés dans un ordre tiré au sort ; le premier qui tient est posé)
RENOUVEAU = {k: v.split() for k, v in {
    "t1_classeur_metal": "t1_classeur_metal_haut t1_classeur_ouvert t2_classeur_ouvert", "t1_bibliotheque": "t1_bibliotheque_haute t2_bibliotheque", "t1_vestiaire": "t1_casiers_ecole t1_casiers_ecole_ouverts t2_casiers_ecole_ouverts",
    "t1_etagere_garage": "t1_etagere_garage_double t2_etagere_garage_penchee t2_etagere_garage_tombee t1_rayon_magasin", "t1_table_chevet": "t1_table_chevet_lampe", "t1_cartons_demenagement": "t1_cartons_archives t1_cartons_eventres",
    "t1_cartons_ecrases": "t1_cartons_eventres", "t1_lave_linge": "t1_machine_a_laver", "t1_meuble_vasque": "soins1_lavabo_colonne", "t1_bureau_ecolier": "t1_pupitre_ecole",
    "t1_frigo_boissons": "nourriture1_refrigerateur_ouvert nourriture2_refrigerateur", "t1_element_cuisine": "t1_cuisine_meuble_bas nourriture1_cuisine_meuble_bas", "t1_cuisiniere": "t1_cuisine_meuble_casse",
    "t1_canape": "t1_canape_use", "t1_meuble_tv": "t1_meuble_tele", "t1_etal_marche": "nourriture1_etal_bois nourriture2_etal_bois t1_etal_bois", "t1_caddie_renverse": "nourriture1_chariot_courses t1_chariot_courses",
    "t1_poubelle_metal": "t1_poubelle_ville", "t1_poubelle_cuisine": "t1_poubelle_bureau", "t1_palette_cartons": "t1_cartons_archives t1_cartons_eventres", "t2_armoire": "t2_armoire_chambre t2_armoire_renversee",
    "t2_frigo": "nourriture3_refrigerateur nourriture2_refrigerateur_ouvert", "t2_etagere_conserves": "nourriture2_etagere_conserves nourriture2_etagere_conserves_penchee nourriture2_etagere_conserves_tombee nourriture2_rayon_magasin",
    "t2_cartons": "t2_cartons_archives t2_cartons_eventres", "t2_commode": "t2_table_chevet", "t2_buffet": "t2_meuble_tele", "t2_vaisselier": "t2_etagere_poteries", "t2_etabli": "t2_etabli_outils",
    "t2_servante": "t2_etagere_atelier t2_etagere_atelier_penchee t2_etabli_outils", "t2_caisse_outils": "t2_etagere_atelier_penchee t2_cartons_eventres", "t2_sacoche": "t2_classeur_ouvert", "t2_trousse_secours": "soins2_cartons_medicaux_eventres",
    "t2_boites_chaussures": "t2_etagere_vetements t2_etagere_vetements_penchee", "t2_malle": "t2_cartons_eventres", "t3_casier_police": "t3_casiers_ecole_ouverts t3_casiers_ecole t3_casier_militaire_ouvert",
    "t3_cage_scelles": "t3_etagere_scelles t3_etagere_scelles_penchee", "t3_caisse_preuves": "t3_cartons_archives t3_cartons_eventres", "t3_caisse_police": "t3_cartons_eventres", "t3_bureau_police": "t3_bureau_travail",
    "t3_armoire_fusils": "t3_armoire_fusils_ouverte", "t3_ratelier_chasse": "t3_armoire_fusils_ouverte", "t3_trousse_soins": "soins3_cartons_medicaux_eventres", "t3_sac_secours": "soins3_cartons_medicaux_eventres",
    "t3_caisse_securite_civile": "t3_etagere_atelier t3_etagere_atelier_penchee", "t3_malle_pompier": "t3_etabli_outils t3_etagere_garage", "t3_malle_balisage": "t3_etagere_garage_tombee t3_etagere_garage",
    "soins1_loot_medical_1": "soins1_cartons_medicaux_eventres", "soins2_loot_medical_3": "soins2_armoire_pharmacie soins2_cartons_medicaux_eventres", "nourriture1_loot_nourriture_10": "nourriture1_cuisine_meuble_casse nourriture1_cuisine_meuble_bas",
    "nourriture2_loot_nourriture_4": "nourriture2_cuisine_meuble_bas", "t1_cagettes_marche": "nourriture1_sacs_epices nourriture2_sacs_epices"}.items()}
EQUIV.update({"t1_pneus": "pneu", "t1_pots_peinture": "=air"})


def butin(leg, alea, garder=0.4):
    """Légende d'un étage où une partie des meubles à fouiller deviennent du simple mobilier (sinon tout se fouille)."""
    r = {}
    for k, e in leg.items():
        n = e[2:].split("@")[0].split(">")[0].split(" ")[0] if e.startswith("l:") else ""
        q = EQUIV.get(n)
        r[k] = (q + e[2 + len(n):] if not q.startswith("=") else q) if q and alea.random() > garder else e
    return r


def plan_forme(texte, dedans):
    """Donne une forme quelconque à un plan : dedans(x, z) dit si la case en fait partie. Le bord devient du mur (les fenêtres dessinées au bord restent)."""
    g = [list(l) for l in texte.strip("\n").split("\n")]
    W = max(map(len, g))
    g = [l + [" "] * (W - len(l)) for l in g]
    f = lambda x, z: 0 <= x < W and 0 <= z < len(g) and g[z][x] != " " and dedans(x, z)  # noqa: E731
    r = []
    for z in range(len(g)):
        l = ""
        for x in range(W):
            c = g[z][x]
            if not f(x, z):
                l += " "
            elif all(f(x + a, z + b) for a, b in VEC.values()):
                l += "." if c in "#oOPhDBG" else c
            else:
                l += c if c in "#oOPhDBG" else "#"
        r.append(l)
    return "\n".join(r)


def barre(nord, sud, gauche, droite, larg=6, couloir=3, prof=5, fn="##", fs="##"):
    """Plan d'une barre à couloir central, à partir de modules : {"l": [prof lignes de `larg`], "p": cloison côté couloir, "f": fenêtres}.
    Une ligne 0 de module est contre la fenêtre. gauche, droite : (façade nord, lignes nord (prof + 1), couloir, lignes sud, façade sud) des bouts, chacune d'une largeur fixe."""
    def m(l, c):
        return "+".join(q[c] for q in l)
    o = ["#" + gauche["fn"] + "#" + "#".join(q.get("f", "##oo##"[:larg]) for q in nord) + "#" + droite["fn"] + "#"]
    for i in range(prof):
        o.append("#" + gauche["n"][i] + "+" + "+".join(q["l"][i] for q in nord) + "+" + droite["n"][i] + "#")
    o.append("#" + gauche["n"][prof] + "+" + "+".join(q["p"] for q in nord) + "+" + droite["n"][prof] + "#")
    L = len("+".join(q["p"] for q in nord))
    for i in range(couloir):
        c = gauche["c"][i] + "." + ("." * L) + "." + droite["c"][i]
        if i == couloir // 2:
            c = "".join("*" if k % 9 == 6 else q for k, q in enumerate(c))
        o.append(gauche.get("bc", "###")[i] + c + droite.get("bc", "###")[i])
    o.append("#" + gauche["s"][0] + "+" + "+".join(q["p"] for q in sud) + "+" + droite["s"][0] + "#")
    for i in range(prof):
        o.append("#" + gauche["s"][i + 1] + "+" + "+".join(q["l"][prof - 1 - i] for q in sud) + "+" + droite["s"][i + 1] + "#")
    o.append("#" + gauche["fs"] + "#" + "#".join(q.get("f", "##oo##"[:larg]) for q in sud) + "#" + droite["fs"] + "#")
    return o


class Ville:
    """Un bâtiment posé dans le volume v ; le coin haut gauche des plans est en (ox, oz)."""

    def __init__(self, v, pal="creme_blanc", ox=3, oz=3):
        self.v, self.P, self.ox, self.oz, self.alea = v, dict(PAL[pal] if isinstance(pal, str) else pal), ox, oz, v.alea
        self.niv, self.props = [], []

    # ------------------------------------------------------------------ étages
    def etage(self, texte, y, h=4, leg=None, sol=None, dedans=None, cloison=None, plafond=None, mur=None, bas=0, bande=None, linteau=None, retrait=True, casse=0.06,
              planches=0.02, enseigne=None, volet=None, dessous=0, allege=None, lampe=None, fenetre=(2, 3)):
        v, P, ox, oz = self.v, self.P, self.ox, self.oz
        g = [l for l in texte.strip("\n").split("\n")]
        W = max(map(len, g))
        for i, l in enumerate(g):                                    # faute de frappe dans un plan : une ligne qui finit par un mur au mauvais endroit
            if l.strip() and len(l) < W <= len(l) + 2 and l[0] == "#" and len(g[0]) == W and l[-1] in "#oh":
                print("  ! plan (plancher %d) ligne %d : %d lettres au lieu de %d : %s" % (y, i, len(l), W, l))
        g = [l.ljust(W) for l in g]
        sol, dedans, cloison, mur = sol or P["sol"], dedans or P["dedans"], cloison or P["cloison"], mur or P["mur"]
        linteau, allege = linteau or mur, allege or mur
        car = lambda x, z: g[z][x] if 0 <= z < len(g) and 0 <= x < W else " "  # noqa: E731
        N = dict(g=g, y=y, h=h, car=car, coque={}, coins=[], W=W, D=len(g))
        # coque : une case dehors contre chaque case de bord
        for z in range(len(g)):
            for x in range(W):
                if g[z][x] == " ":
                    continue
                for n, (dx, dz) in VEC.items():
                    if car(x + dx, z + dz) == " ":
                        N["coque"].setdefault((x + dx, z + dz), []).append((n, g[z][x], (x, z)))
        for z in range(len(g)):
            for x in range(W):
                if g[z][x] == " ":
                    continue
                for dx, dz in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
                    if car(x + dx, z + dz) == " " and (x + dx, z + dz) not in N["coque"]:
                        N["coins"].append((x + dx, z + dz))
        N["coins"] = sorted(set(N["coins"]))
        # plancher et vide
        for z in range(len(g)):
            for x in range(W):
                c = g[z][x]
                if c == " ":
                    continue
                X, Z = ox + x, oz + z
                v.pose(X, y, Z, "air" if c in "sx" else sol)
                for k in range(1, h + 1):
                    v.pose(X, y + k, Z, "air")
                if plafond:
                    v.pose(X, y + h + 1, Z, plafond)
        # coque pleine
        for (x, z), l in list(N["coque"].items()) + [(c, []) for c in N["coins"]]:
            X, Z = ox + x, oz + z
            for k in range(-dessous, h + 1):
                v.pose(X, y + k, Z, P["bas"] if k <= bas and (bas or k < 0) else (bande if k == 0 and bande else mur))
            if plafond:
                v.pose(X, y + h + 1, Z, bande or mur)
        # murs, baies, portes
        for z in range(len(g)):
            for x in range(W):
                c = g[z][x]
                X, Z = ox + x, oz + z
                if c in "#+oOPBhDGdi_%":
                    for k in range(1, h + 1):
                        v.pose(X, y + k, Z, dedans if c in "#oOPBhDG" else P.get("poteau", P["cadre"]) if c == "%" else cloison)
        for (x, z), l in N["coque"].items():
            if len(l) != 1:
                continue
            n, c, (a, b) = l[0]
            if c not in "oOPBhDG":
                continue
            S, I = (ox + x, oz + z), (ox + a, oz + b)
            haut = {"o": fenetre[1], "O": 3, "P": 3, "B": 3, "h": min(h, 3), "D": 3, "G": min(4, h)}[c]
            bas_ = {"o": fenetre[0], "O": 1, "P": 1, "B": 1, "h": min(h, 3), "D": 1, "G": 1}[c]
            for k in range(bas_, haut + 1):
                v.pose(S[0], y + k, S[1], "air")
                v.pose(I[0], y + k, I[1], "air")
            if haut < h:
                for k in range(haut + 1, h + 1):
                    v.pose(S[0], y + k, S[1], linteau if k == haut + 1 else mur)
            if c in "oh":
                v.pose(S[0], y + bas_ - 1, S[1], P["bas"] if bas_ - 1 <= bas and bas else allege)
            ou = I if retrait and c != "O" else S
            if c in "oOPh":
                for k in range(bas_, haut + 1):
                    if self.alea.random() > casse:
                        q = P["vitre"]
                        v.pose(ou[0], y + k, ou[1], q if isinstance(q, str) else q[(k + ou[0] + ou[1]) % len(q)])
                if self.alea.random() < planches and c in "oO":
                    v.pose(S[0] if ou == I else S[0] + VEC[n][0], y + bas_, S[1] if ou == I else S[1] + VEC[n][1], "d:barricade[facing=%s]" % n)
            elif c == "G":
                pass
        self._portes(N, g, car, y, h)
        lampe = lampe or P.get("lampe", "d:lampe_suspendue")
        for z in range(len(g)):
            for x in range(W):
                if g[z][x] == "*":
                    self.lampe(x, z, y + h, lampe)
        if leg:
            self._meubler(N, g, car, y, leg)
        self.niv.append(N)
        return N

    def _portes(self, N, g, car, y, h):
        v, P, ox, oz = self.v, self.P, self.ox, self.oz
        vus = set()
        for z in range(N["D"]):
            for x in range(N["W"]):
                c = g[z][x]
                if c not in "DBd_i" or (x, z) in vus:
                    continue
                horiz = car(x - 1, z) in DUR | {c, "_"} and car(x + 1, z) in DUR | {c, "_"} or c in "DB" and (car(x, z + 1) == " " or car(x, z - 1) == " ")
                dx, dz = (1, 0) if horiz else (0, 1)
                run = [(x, z)]
                while car(run[-1][0] + dx, run[-1][1] + dz) == c:
                    run.append((run[-1][0] + dx, run[-1][1] + dz))
                vus.update(run)
                if c == "_":
                    for a, b in run:
                        for k in range(1, min(3, h) + 1):
                            v.pose(ox + a, y + k, oz + b, "air")
                    continue
                if c == "i":
                    for a, b in run:
                        for k in range(2, min(3, h) + 1):
                            v.pose(ox + a, y + k, oz + b, P["vitre"])
                    continue
                if horiz:
                    face = "south" if car(x, z + 1) == " " or (c == "d" and car(x, z - 1) not in DUR) else "north"
                else:
                    face = "east" if car(x + 1, z) == " " or (c == "d" and car(x - 1, z) not in DUR) else "west"
                bloc = P["porte"] if c == "D" else "birch_door" if c == "B" else P["porte_int"]
                for i, (a, b) in enumerate(run):
                    # deux battants : charnières aux deux bouts
                    der = DROITE[face]
                    pas = (dx, dz) == VEC[der]
                    charn = "left"
                    if len(run) >= 2:
                        q = i if pas else len(run) - 1 - i
                        charn = "left" if q % 2 == 0 else "right"
                    for k in (1, 2):
                        v.pose(ox + a, y + k, oz + b, "air")
                    v.porte(ox + a, y + 1, oz + b, bloc, face, charn, c == "d" and self.alea.random() < 0.35)
                    if c in "DB":
                        v.pose(ox + a, y + 3, oz + b, P["vitre"] if isinstance(P["vitre"], str) else P["vitre"][a % len(P["vitre"])])
                        if c == "D" and y == 0:
                            n = VEC[face]
                            v.entree(ox + a + 2 * n[0], oz + b + 2 * n[1], face, y + 1, principale=i == 0)

    # ------------------------------------------------------------------ meubles
    def _meubler(self, N, g, car, y, leg):
        v, ox, oz = self.v, self.ox, self.oz
        par = {}
        for z in range(N["D"]):
            for x in range(N["W"]):
                if g[z][x] in leg:
                    par.setdefault(g[z][x], []).append((x, z))
        tables = {(x, z) for c, l in par.items() if any(t in leg[c] for t in TABLES) for x, z in l}
        pris = set()
        porte = lambda x, z: any(car(x + a, z + b) in "dDB_" for a, b in VEC.values())  # noqa: E731
        for c in sorted(par, key=lambda k: any(t in leg[k] for t in ("chaise", "tabouret"))):
            specs = [_case(e) for e in leg[c].split(" + ")]
            reste = set(par[c])
            for p in par[c]:
                if p not in reste:
                    continue
                gen, nom, hh, face = specs[0]
                emp = empreinte(gen, nom)
                mieux = None
                assis = any(t in nom for t in ("chaise", "tabouret", "fauteuil_roulant")) and "renvers" not in nom
                for large, f in [(g_, f_) for g_ in ((False, True) if len(emp) > 1 else (False,)) for f_ in ((face,) if face else ("south", "north", "east", "west"))]:
                    if large and mieux:
                        break
                    for o in emp:
                        d = cellule((o[0], 0, o[1]), f)
                        a = (p[0] - d[0], p[1] - d[2])
                        cel = [(a[0] + cellule((q[0], 0, q[1]), f)[0], a[1] + cellule((q[0], 0, q[1]), f)[2]) for q in emp]
                        if not all(q in reste or large and car(*q) == "." and q not in pris and not porte(*q) for q in cel):
                            continue
                        n = 0.0
                        av, ar = VEC[f], VEC[OPP[f]]
                        for q in cel:
                            r = (q[0] + ar[0], q[1] + ar[1])
                            if r not in cel:
                                n += 2.0 / len({(t[0], t[1]) for t in cel}) ** 0.5 if car(*r) in DUR else 0
                            r = (q[0] + av[0], q[1] + av[1])
                            if r not in cel:
                                k = car(*r)
                                n += -4 if k in DUR and k not in "d" else 1 if k in LIBRE or k in "d_" else 0.1
                                if assis and r in tables:
                                    n += 6
                            for s in (VEC[DROITE[f]], VEC[GAUCHE[f]]):
                                r = (q[0] + s[0], q[1] + s[1])
                                if r not in cel and car(*r) in "d_DB":
                                    n -= 0.3
                        if mieux is None or n > mieux[0] + 1e-6:
                            mieux = (n, f, a, cel)
                    if mieux and len(emp) == 1 and face:
                        break
                if mieux is None:
                    v.avis.append("plan : « %s » (%s) ne tient pas en %s" % (c, nom, p))
                    reste.discard(p)
                    continue
                _, f, a, cel = mieux
                reste -= set(cel)
                pris |= set(cel)
                for gen, nom, hh, face in specs:
                    X, Y, Z = ox + a[0], y + 1 + hh, oz + a[1]
                    ff = face or f
                    if gen == "loot":
                        v.conteneur(X, Y, Z, nom, ff)
                    elif gen == "prop":
                        if v.meuble(X, Y, Z, nom, ff):
                            self.props.append((X, Y, Z, nom.split(":")[1], ff))
                    else:
                        n, pr = B.decouper(nom)
                        if "facing" in B.DEFS[n]["p"] and "facing" not in pr:
                            nom = B.ecrire(n, dict(pr, facing=ff))
                        v.pose(X, Y, Z, nom)

    # ------------------------------------------------------------------ façade
    def anneau(self, N):
        """Cases tout autour de la coque d'un étage : [(X, Z, normale)] ; les coins ont une des deux normales."""
        pleins = set(N["coque"]) | set(N["coins"]) | {(x, z) for z in range(N["D"]) for x in range(N["W"]) if N["g"][z][x] != " "}
        r = {}
        for x, z in list(N["coque"]) + N["coins"]:
            for n, (dx, dz) in VEC.items():
                q = (x + dx, z + dz)
                if q not in pleins:
                    r.setdefault(q, n)
        for x, z in N["coins"]:
            for dx, dz in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
                q = (x + dx, z + dz)
                if q not in pleins and q not in r:
                    r[q] = "south" if dz > 0 else "north"
        return [(self.ox + x, self.oz + z, n) for (x, z), n in r.items()]

    def coque(self, N):
        return [(self.ox + x, self.oz + z, l[0][0], l[0][1]) for (x, z), l in N["coque"].items()] + [(self.ox + x, self.oz + z, None, "a") for x, z in N["coins"]]

    def libre(self, X, y, Z):
        return self.v.dedans(X, y, Z) and self.v.libre(X, y, Z)

    def corniche(self, N, y, bloc=None, dessus=None, faces=None):
        """Corniche en saillie d'un bloc : escaliers renversés, et une dalle au-dessus si demandé."""
        for X, Z, n in self.anneau(N):
            if faces and n not in faces:
                continue
            if self.libre(X, y, Z):
                self.v.pose(X, y, Z, avec(bloc or self.P["corniche"], facing=OPP[n], half="top"))
            if dessus and self.libre(X, y + 1, Z):
                self.v.pose(X, y + 1, Z, avec(dessus, type="bottom"))

    def appuis(self, N, faces=None, dalle=None, haut=None, lettres="o"):
        """Appui en saillie sous chaque fenêtre ; haut : dalle de linteau en saillie au-dessus."""
        for (x, z), l in N["coque"].items():
            n, c, _ = l[0]
            if len(l) == 1 and c in lettres and (faces is None or n in faces):
                X, Z = self.ox + x + VEC[n][0], self.oz + z + VEC[n][1]
                y = N["y"] + (1 if c in "oB" else 0)
                if self.libre(X, y, Z) and c == "o":
                    self.v.pose(X, y, Z, avec(dalle or self.P["dalle"], type="top"))
                if haut and self.libre(X, N["y"] + 4, Z):
                    self.v.pose(X, N["y"] + 4, Z, avec(haut, type="bottom"))

    def bandeau(self, N, y, dalle=None, type="top", faces=None):
        for X, Z, n in self.anneau(N):
            if (faces is None or n in faces) and self.libre(X, y, Z):
                self.v.pose(X, y, Z, avec(dalle or self.P["dalle"], type=type))

    def chainage(self, N, y0, y1, bloc=None, harpe=False):
        """Chaînage d'angle : pierres longues et courtes."""
        b = bloc or self.P["angle"]
        c0 = {(self.ox + x, self.oz + z) for x, z in N["coque"]}
        for x, z in N["coins"]:
            X, Z = self.ox + x, self.oz + z
            for y in range(y0, y1 + 1):
                self.v.pose(X, y, Z, b)
                if harpe and (y - y0) // 2 % 2 == 0:
                    for dx, dz in VEC.values():
                        q = (X + dx, Z + dz)
                        if q in c0 and self.v.lire(q[0], y, q[1]) > 1 and "glass" not in self.v.nom_de(q[0], y, q[1]):
                            self.v.pose(q[0], y, q[1], b)

    def matiere(self, N, y0, y1, ancien, neuf, faces=None):
        """Change une matière de la coque entre deux hauteurs."""
        a = B.base(ancien)
        for X, Z, n, c in self.coque(N):
            if faces is None or n in faces:
                for y in range(y0, y1 + 1):
                    i = self.v.lire(X, y, Z)
                    if i > 1 and B.base(i) == a:
                        self.v.pose(X, y, Z, neuf)

    def colonne(self, X, Z, y0, y1, bloc, pied=None, tete=None):
        for y in range(y0, y1 + 1):
            self.v.pose(X, y, Z, bloc)
        if pied:
            self.v.pose(X, y0, Z, pied)
        if tete:
            self.v.pose(X, y1, Z, tete)

    def balcon(self, x0, x1, y, z, face, prof=1, dalle=None, garde=True):
        """Balcon de x0 à x1 (ou z0 à z1 pour une façade est ou ouest) devant la coque dont la ligne est z ; y : plancher de l'étage."""
        dx, dz = VEC[face]
        lat = VEC[DROITE[face]]
        for i in range(x0, x1 + 1):
            for p in range(1, prof + 1):
                X, Z = (i, z + dz * p) if dz else (z + dx * p, i)
                self.v.pose(X, y, Z, dalle or self.P["cadre"])
                self.v.pose(X, y + 1, Z, "air")
                self.v.pose(X, y + 2, Z, "air")
                if garde:
                    c = {}
                    if p == prof:
                        c[face] = "true"
                    if i in (x0, x1):
                        s = 1 if i == x1 else -1
                        c["east" if s > 0 else "west"] = "true" if dz else "false"
                        if not dz:
                            c.pop("east", None), c.pop("west", None)
                            c["south" if s > 0 else "north"] = "true"
                    if p == prof:
                        c[face] = "true"
                    if c:
                        self.v.pose(X, y + 1, Z, avec("d:garde_corps", **c))
        return lat

    # ------------------------------------------------------------------ toits
    def masque(self, N, marge=1):
        """Emprise de l'étage (coque comprise) en grille du volume, élargie de marge - 1."""
        m = np.zeros((self.v.p, self.v.l), bool)
        for z in range(N["D"]):
            for x in range(N["W"]):
                if N["g"][z][x] != " ":
                    m[self.oz + z, self.ox + x] = True
        for _ in range(marge):
            q = np.pad(m, 1)
            m = q[1:-1, 1:-1] | q[:-2, 1:-1] | q[2:, 1:-1] | q[1:-1, :-2] | q[1:-1, 2:] | q[:-2, :-2] | q[:-2, 2:] | q[2:, :-2] | q[2:, 2:]
        return m

    @staticmethod
    def eroder(m, mitoyen=False):
        q = np.pad(m, 1, mode="edge") if mitoyen else np.pad(m, 1)
        return q[1:-1, 1:-1] & q[:-2, 1:-1] & q[2:, 1:-1] & q[1:-1, :-2] & q[1:-1, 2:] & q[:-2, :-2] & q[:-2, 2:] & q[2:, :-2] & q[2:, 2:]

    def croupes(self, m, y, rangs=99, escalier=None, plein=None, raide=False, dessus=None, vider=True, mitoyen=False):
        """Toit à pans (toute forme de plan) : anneaux d'escaliers qui rentrent. raide : deux de haut pour un de profondeur. rangs : nombre d'anneaux, puis plat « dessus »."""
        e, p = escalier or self.P["toit"], plein or self.P["toit_plein"]
        v = self.v
        k = 0
        while m.any() and k < rangs:
            s = self.eroder(m, mitoyen)
            bord = m & ~s
            q = np.pad(m, 1, mode="edge") if mitoyen else np.pad(m, 1)
            for z, x in np.argwhere(bord):
                n = None
                for d, (dx, dz) in VEC.items():
                    if not q[z + 1 + dz, x + 1 + dx]:
                        n = d
                        break
                yy = y
                if raide:
                    v.pose(x, yy, z, p)
                    yy += 1
                if n is None:                                        # angle rentrant
                    for (dx, dz), d in (((1, 1), "south"), ((-1, 1), "south"), ((1, -1), "north"), ((-1, -1), "north")):
                        if not q[z + 1 + dz, x + 1 + dx]:
                            n = d
                seul = not s.any() and bord.sum() and not q[z + 1, x + 2] == q[z + 1, x] and False
                v.pose(x, yy, z, avec(e, facing=OPP[n or "south"], half="bottom") if not seul else p)
            if vider:
                for z, x in np.argwhere(s):
                    for yy in range(y, y + (2 if raide else 1)):
                        if v.lire(x, yy, z) == 0:
                            v.pose(x, yy, z, "air")
            m = s
            y += 2 if raide else 1
            k += 1
        if m.any() and dessus:
            for z, x in np.argwhere(m):
                v.pose(x, y, z, dessus)
        return y, m

    def terrasse(self, N, y, sol="smooth_stone", acrotere=1, cap=None, mur=None, corniche=True):
        """Toit plat : béton clair (vu de dessous, c'est le plafond), acrotère d'un ou deux blocs coiffé d'une dalle, corniche."""
        v = self.v
        for z in range(N["D"]):
            for x in range(N["W"]):
                if N["g"][z][x] != " ":
                    v.pose(self.ox + x, y, self.oz + z, sol)
        for X, Z, n, c in self.coque(N):
            for k in range(0, acrotere + 1):
                v.pose(X, y + k, Z, mur or self.P["mur"])
            v.pose(X, y + acrotere + 1, Z, avec(cap or self.P["dalle"], type="bottom"))
        if corniche:
            self.corniche(N, y)

    def fauteuil(self, X, y, Z, face="north", casse=0.08):
        """Fauteuil de spectacle en velours (coordonnées du volume), un sur douze cassé."""
        return self.v.meuble(X, y, Z, "fauteuil_spectacle_casse" if self.alea.random() < casse else "fauteuil_spectacle", face)

    def fermer_pignons(self, xs, z0, z1, y, bloc=None):
        """Murs pignons montés jusque sous le toit (volume) : aucune fente entre le mur et la couverture."""
        v = self.v
        for X in xs:
            for Z in range(z0, z1 + 1):
                h = [k for k in range(y, min(v.h, y + 16)) if v.lire(X, k, Z) > 1]
                for k in range(y, max(h) if h else y):
                    if v.lire(X, k, Z) < 2:
                        v.pose(X, k, Z, bloc or self.P["mur"])

    def pilastres(self, N, y0, y1, pas=5, faces=("west", "east", "north"), bloc=None):
        """Relief sur les longs murs aveugles : pilastres d'un bloc de saillie, là où il n'y a ni porte ni fenêtre."""
        v, P = self.v, self.P
        bloc = bloc or P["cadre"]
        for f in faces:
            dx, dz = VEC[f]
            L = N["W"] if dz else N["D"]
            k = max(1, round(L / pas))
            for i in range(1, k):
                u = round(i * L / k)
                for d in (0, 1, -1):
                    x, z = (self.ox + u + d, self.oz + (N["D"] + 1 if dz > 0 else -2)) if dz else (self.ox + (N["W"] + 1 if dx > 0 else -2), self.oz + u + d)
                    if not v.dedans(x, 0, z):
                        break
                    if all(v.libre(x, y, z) and v.lire(x - dx, y, z - dz) > 1 and B.DEFS[B.base(v.nom_de(x - dx, y, z - dz))]["plein"] for y in range(y0, y1 + 1)):
                        v.boite(x, y0, z, x, y1, z, bloc)
                        v.pose(x, y0 - 1, z, P["bas"])
                        break

    def toit_rue(self, N, y, rangs=4, dessus=None, cheminees=True):
        """Comble mitoyen : N est l'étage sous les toits (murs avant et arrière rentrés d'un bloc). Versants raides devant et derrière, puis pente douce et plat ; murs coupe-feu
        sur les côtés, souches de cheminée. y : plancher des combles."""
        v, P = self.v, self.P
        h = N["h"]
        zs = [z for z in range(N["D"]) if N["g"][z].strip()]
        z0, z1 = self.oz + zs[0] - 1, self.oz + zs[-1] + 1              # lignes de coque avant et arrière des combles
        x0, x1 = self.ox - 1, self.ox + N["W"]
        for x in range(x0, x1 + 1):
            cote = x in (x0, x1)
            for z, f in ((z0 - 1, "south"), (z1 + 1, "north")):
                if v.dedans(x, y + 1, z) and v.lire(x, y + 1, z) < 2:
                    v.pose(x, y + 1, z, P["mur"] if cote else avec(P["toit"], facing=f, half="bottom"))
            for k in range(rangs):
                for z, f in ((z0 + k, "south"), (z1 - k, "north")):
                    v.pose(x, y + h + 1 + k, z, P["mur"] if cote else avec(P["toit"], facing=f, half="bottom"))
                for z in range(z0 + k + 1, z1 - k):
                    if cote:
                        v.pose(x, y + h + 1 + k, z, P["mur"])
                    elif k < rangs - 1 and v.lire(x, y + h + 1 + k, z) < 2:
                        v.pose(x, y + h + 1 + k, z, "air" if k else P["sol"])
                    elif k == rangs - 1:
                        v.pose(x, y + h + 1 + k, z, dessus or P["toit_plein"])
        haut = y + h + rangs + 1
        if cheminees:
            for x in (x0, x1):
                for c in (z0 + 4, z1 - 5):
                    self.souche(x, c, "z", P["mur"])
        return haut

    def souche(self, X, Z, axe="z", mur=None, petite=False):
        """Souche de cheminée modelée (3 de long, ou 1 si petite) posée au-dessus de ce qui est déjà bâti : (X, Z) = première case (volume), axe = sens de la longueur. Les creux dessous sont maçonnés."""
        v = self.v
        n = 1 if petite else 3
        L = [(X, Z + i) if axe == "z" else (X + i, Z) for i in range(n)]
        if not all(v.dedans(a, 0, b) for a, b in L):
            return False
        haut = [max([k for k in range(0, v.h) if v.lire(a, k, b) > 1], default=-1) for a, b in L]
        base = max(haut) + 1
        for (a, b), h in zip(L, haut):
            plein = h >= 0 and B.DEFS[B.base(v.nom_de(a, h, b))]["plein"] and "type=bottom" not in v.nom_de(a, h, b)
            for k in range(h if h >= 0 and not plein else h + 1, base):      # une dalle ou une marche sous la souche : remplacée par de la maçonnerie
                v.pose(a, k, b, mur or self.P["mur"])
        nom = "cheminee_brique_petite" if petite else "cheminee_brique"
        return v.meuble(L[-1][0], base, L[-1][1], nom, "east") if axe == "z" else v.meuble(L[0][0], base, L[0][1], nom, "south")

    def lucarne(self, x, z, y, face, large=1):
        """Lucarne maçonnée sur le versant raide : fenêtre de `large` cases à partir de x (plan), z = ligne du mur des combles."""
        v, P = self.v, self.P
        dz = VEC[face][1]
        X, Z = self.ox + x, self.oz + z + dz
        for d in (0, 1):
            for k in range(-1, large + 1):
                for q in range(1, 4):
                    ouv = 0 <= k < large and q > 1
                    v.pose(X + k, y + q, Z + dz * d, "air" if ouv else P["cadre"])
            for k in range(-1, large + 1):
                e = P["toit_plein"] if 0 <= k < large and large > 1 else avec(P["toit"], facing="east" if k < 0 else "west", half="bottom") if k in (-1, large) else P["toit_plein"]
                v.pose(X + k, y + 4, Z + dz * d, e)
            if large == 1:
                v.pose(X, y + 5, Z + dz * d, avec(P["toit_dalle"], type="bottom"))

    # ------------------------------------------------------------------ escaliers
    def escalier(self, x, z, y, h, sens="north", large=2, bloc="stone_brick_stairs", palier="smooth_stone", trou=0, premier=True, fond=0):
        """Escalier à deux volées dans une cage de (2 x large + trou) sur (volée + 4) : (x, z) du plan = case avant gauche en regardant vers `sens`, sur le palier d'entrée
        (2 de profond). h : hauteur d'un plancher au suivant. Première volée à droite, seconde à gauche. L'étage d'au-dessus doit avoir des « s » au-dessus des volées."""
        v = self.v
        f, r = VEC[sens], VEC[DROITE[sens]]
        nA = (h + 1) // 2
        nB = h - nA
        X = lambda i, k: (self.ox + x + r[0] * i + f[0] * k, self.oz + z + r[1] * i + f[1] * k)  # noqa: E731

        def libre(a, b, c0, c1):
            for c in range(c0, c1 + 1):
                if v.dedans(a, c, b):
                    v.pose(a, c, b, "air")
        L = 2 * large + trou
        for j in range(nA):                                          # volée A, à droite
            for i in range(large + trou, L):
                a, b = X(i, 2 + j)
                libre(a, b, y + 2 + j, y + 4 + j)
                v.pose(a, y + 1 + j, b, avec(bloc, facing=sens, half="bottom"))
                if premier:
                    for q in range(y + 1, y + 1 + j):
                        v.pose(a, q, b, palier)
        for k in range(2 + nA, 4 + nA + fond):                              # palier du milieu
            for i in range(L):
                a, b = X(i, k)
                libre(a, b, y + nA + 1, y + nA + 3)
                v.pose(a, y + nA, b, palier)
        for j in range(nB):                                          # volée B, à gauche, en revenant
            for i in range(large):
                a, b = X(i, 1 + nA - j)
                libre(a, b, y + nA + 2 + j, y + nA + 4 + j)
                v.pose(a, y + nA + 1 + j, b, avec(bloc, facing=OPP[sens], half="bottom"))
        return nA, nB

    def ascenseur(self, x, z, niveaux, haut, cabine=None, face="south", porte="iron_door"):
        """Cage de 2 x 2 (coin nord-ouest en (x, z) du plan) avec échelle de service ; portes « dd » du plan côté `face`. niveaux : planchers desservis ; haut : dernière case d'air."""
        v = self.v
        X, Z = self.ox + x, self.oz + z
        v.vide(X, niveaux[0] + 1, Z, X + 1, haut, Z + 1)
        dz = {"south": 0, "north": 1}[face]
        for y in range(niveaux[0] + 1, haut + 1):
            v.pose(X, y, Z + dz, "ladder[facing=%s]" % face)
        for n in niveaux[1:]:
            pass
        if cabine is not None:
            for a in (0, 1):
                for c in (0, 1):
                    if not (a == 0 and c == dz):
                        v.pose(X + a, cabine, Z + c, "d:tole_larmee_dalle[type=top]")
        for a in (0, 1):
            for y in range(niveaux[0], haut):
                if self.v.lire(X + a, y, Z + 1 - dz) == 0:
                    v.pose(X + a, y, Z + 1 - dz, "air")

    # ------------------------------------------------------------------ finitions
    def user(self, y0, y1, part=0.08, ancien=None, neuf=None):
        v = self.v
        v.usure(0, y0, 0, v.l - 1, y1, v.p - 1, ancien or self.P["mur"], neuf or self.P["use"], part)

    def fondations(self, N, prof=3, bloc=None):
        for X, Z, n, c in self.coque(N):
            for k in range(1, prof + 1):
                if self.v.lire(X, -k, Z) == 0:
                    self.v.pose(X, -k, Z, bloc or self.P["bas"])
        for z in range(N["D"]):
            for x in range(N["W"]):
                if N["g"][z][x] != " " and self.v.lire(self.ox + x, -1, self.oz + z) == 0:
                    self.v.pose(self.ox + x, -1, self.oz + z, "stone")

    def lampe(self, x, z, y, bloc="d:lampe_suspendue", panne=0.4):
        """Lampe sous le plafond (y : dernière case d'air) ; panne : part de lampes éteintes ou absentes."""
        n = B.decouper(bloc)[0]
        p = B.DEFS[n]["p"]
        if "lit" in p:
            bloc = avec(bloc, lit=self.alea.random() > panne)
        elif self.alea.random() < panne * 0.5:
            return
        self.v.pose(self.ox + x, y, self.oz + z, bloc)

    def garde(self, cotes):
        """Garde-corps : {(x, z): "nsew"} au-dessus du plancher y donné en premier : garde({"y": 5, (3, 4): "n"})."""
        y = cotes.pop("y")
        L = dict(n="north", s="south", e="east", o="west")
        for (x, z), c in cotes.items():
            self.v.pose(self.ox + x, y + 1, self.oz + z, avec("d:garde_corps", **{L[k]: "true" for k in c}))

    def ventilation(self, x, z, y):
        """Gros groupe de ventilation de toit (2 x 2), coin nord-ouest en (x, z) du plan."""
        for (dx, dz), q in {(0, 0): "no", (1, 0): "ne", (0, 1): "so", (1, 1): "se"}.items():
            self.v.pose(self.ox + x + dx, y, self.oz + z + dz, "d:grand_groupe_ventilation[partie=%s]" % q)

    def enseigne(self, mot, x, y, z, lettre="snow_block", fond=None, marge=1):
        """Lettres de 5 de haut en blocs, sur un panneau (fond) : (x, y) coin bas gauche du mot, z : plan du panneau, lu depuis le sud."""
        L = 0
        for c in mot:
            L += len(LETTRES[c][0]) + 1
        L -= 1
        if fond:                                                     # panneau de deux d'épaisseur : le dos reste uni
            self.v.boite(self.ox + x - marge, y - marge, self.oz + z - 1, self.ox + x + L - 1 + marge, y + 4 + marge, self.oz + z, fond)
        a = x
        for c in mot:
            for i, l in enumerate(LETTRES[c]):
                for j, q in enumerate(l):
                    if q == "#":
                        self.v.pose(self.ox + a + j, y + 4 - i, self.oz + z + (0 if fond else 0), lettre)
            a += len(LETTRES[c][0]) + 1
        return L

    def sol(self, x0, z0, x1, z1, y, bloc):
        """Change le sol d'une pièce (coordonnées du plan), sans toucher aux trémies."""
        for z in range(z0, z1 + 1):
            for x in range(x0, x1 + 1):
                if self.v.lire(self.ox + x, y, self.oz + z) > 1:
                    self.v.pose(self.ox + x, y, self.oz + z, bloc)

    def peindre(self, x0, z0, x1, z1, y0, y1, bloc):
        """Repeint les cloisons et doublages (pas les vitres, portes ni meubles) d'une pièce, murs compris."""
        d = {B.base(self.P["dedans"]), B.base(self.P["cloison"])} | {B.base(q) for q in ("d:enduit_blanc", "d:enduit_sable")}
        for z in range(z0, z1 + 1):
            for x in range(x0, x1 + 1):
                for y in range(y0, y1 + 1):
                    i = self.v.lire(self.ox + x, y, self.oz + z)
                    if i > 1 and B.base(i) in d:
                        self.v.pose(self.ox + x, y, self.oz + z, bloc)

    def carte_verte(self, nom, boite, porte, face, modele="qe_sliding_door", lecteur=None):
        """Salle à carte verte (option {"salle": "verte"}) : porte (maître, volume), lecteur dehors. La boîte (intérieur de la salle, volume) est mise à part : la répartition du butin n'y touche pas.
        La note de l'assembleur est écrite à la toute fin, par finir()."""
        from _salles import porte_a_carte
        porte_a_carte(self.v, *porte, modele, face, lecteur=lecteur)
        self.a_part = (nom, boite)

    def _a_part(self, p):
        """La case est-elle dans la salle à carte ?"""
        s = getattr(self, "a_part", None)
        return bool(s) and all(s[1][i] <= p[i] <= s[1][i + 3] for i in range(3))

    def _cases(self, x, y, z, n, f):
        return [(x + d[0], y + d[1], z + d[2]) for d in (cellule(c, f) for c in CONT[n]["cellules"])]

    def _calme(self, x, y, z):
        """Aucune porte ni marche autour : un meuble posé là ne gêne personne."""
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                k = self.v.nom_de(x + i, y, z + j) if self.v.dedans(x + i, y, z + j) else ""
                k = B.base(k) if k else ""
                if "door" in k or "porte_" in k or k.endswith("_stairs") or k.endswith("_escalier"):
                    return False
        return self.v.lire(x, y - 1, z) > 1

    def renouveler(self, l):
        """Remplace un vieux conteneur par un meuble neuf de même sens, au même endroit. Vrai si c'est fait."""
        v = self.v
        x, y, z, n = l
        noms = RENOUVEAU.get(n)
        if not noms:
            return False
        f = B.decouper(v.nom_de(x, y, z))[1].get("facing", "south")
        vieilles = self._cases(x, y, z, n, f)
        garde = [int(v.a[c[1] + v.cave, c[2], c[0]]) for c in vieilles]
        for c in vieilles:
            v.pose(*c, "air")
        for m in [noms[int(i)] for i in self.alea.permutation(len(noms))]:
            for k in range(max(c[0] for c in CONT[m]["cellules"]) + 1):
                e = cellule((-k, 0, 0), f)
                places = self._cases(x + e[0], y, z + e[2], m, f)
                if all(v.dedans(*c) and v.libre(*c) for c in places) and all(self._calme(*c) for c in places if c[1] == y and c not in vieilles):
                    v.loot.remove(l)
                    v.conteneur(x + e[0], y, z + e[2], m, f)
                    if len({(c[0], c[2]) for c in places}) > len({(c[0], c[2]) for c in vieilles}):
                        self.larges.append((l, f, (x + e[0], y, z + e[2], m)))
                    return True
        for c, i in zip(vieilles, garde):
            v.a[c[1] + v.cave, c[2], c[0]] = i
        return False

    def repartir(self, total, niveau=2, soin=False):
        """Butin du bâtiment : `total` conteneurs, la moitié au moins dans les meubles neufs (étagères, classeurs, bureaux, armoires, rayons…), le reste dans nos conteneurs d'avant.
        Les vieux conteneurs civils en trop deviennent du simple mobilier, puis les autres laissent la place au meuble neuf de même sens. niveau : 1 à 3 (danger du lieu)."""
        v, al = self.v, self.alea
        v.loot[:] = [l for l in v.loot if B.base(v.nom_de(*l[:3]) or "") == "heraliz_loot:" + l[3]]      # écrasés depuis (échelle, mur) : oubliés
        salle_ = [l for l in v.loot if self._a_part(l)]
        for l in salle_:                                             # salle à carte : son butin est compté à part, on n'y touche pas
            v.loot.remove(l)
        deja = [l for l in v.loot if "prop" in CONT[l[3]]]
        vieux = [l for l in v.loot if l not in deja]
        moitie = max(1, total // 2)
        surplus = len(v.loot) - total
        self.larges = []
        # 1. trop de conteneurs : les vieux conteneurs civils redeviennent des meubles (ou disparaissent)
        ordre = [vieux[i] for i in al.permutation(len(vieux))]
        ordre.sort(key=lambda l: (l[3] not in EQUIV, l[3][:2] in ("t3", "t4", "t5")))
        for x, y, z, n in ordre:
            if (surplus <= 0 and len(vieux) <= moitie + 4) or n not in EQUIV:
                break
            f = B.decouper(v.nom_de(x, y, z))[1].get("facing", "south")
            for c in self._cases(x, y, z, n, f):
                v.pose(*c, "air")
            v.loot.remove((x, y, z, n))
            vieux.remove((x, y, z, n))
            surplus -= 1
            q = EQUIV[n].split(" ")[0]
            if not q.startswith("="):
                if v.meuble(x, y, z, q, f):
                    self.props.append((x, y, z, q, f))
        for i in al.permutation(len(vieux)):
            if len(v.loot) - len(deja) <= moitie:
                break
            avant = len(v.loot)
            if self.renouveler(vieux[int(i)]) and len(v.loot) == avant:
                deja.append(v.loot[-1])
        # un meuble plus large qui couperait un passage : l'ancien conteneur reprend sa place
        import re
        for _ in range(6):
            q = [re.search(r"\((-?\d+), (-?\d+), (-?\d+)\)", k) for k in v.controler(False) if "atteinte" in k or "sans accès" in k] if self.larges else []
            q = [tuple(map(int, k.groups())) for k in q if k]
            if not q:
                break
            w = min(self.larges, key=lambda k: abs(k[2][0] - q[0][0]) + 2 * abs(k[2][1] - q[0][1]) + abs(k[2][2] - q[0][2]))
            self.larges.remove(w)
            for c in self._cases(*w[2], w[1]):
                v.pose(*c, "air")
            v.loot.remove(w[2])
            deja.remove(w[2])
            v.conteneur(*w[0], w[1])
        vieux = [l for l in v.loot if l not in deja]
        # 2. une partie des meubles neufs se fouille : d'abord ce qui raconte (étagères, tombés, ouverts), bien répartis entre les pièces
        reste = total - len(vieux) - len(deja)
        cand = [p for p in self.props if p[3] in FOUILLE and not self._a_part(p) and v.lire(p[0], p[1], p[2]) > 1 and B.base(v.lire(p[0], p[1], p[2])) == "heraliz_decors:" + p[3]]
        note = {p: al.random() + 0.9 * any(k in p[3] for k in ("penchee", "tombe", "ouvert", "renvers", "eventre", "casse")) + 0.5 * any(k in p[3] for k in SIGNATURE) - 0.8 * (p[3] in ("cuisine_meuble_haut", "cuisine_evier",
                "lavabo_colonne", "table_chevet", "comptoir_accueil", "poubelle_bureau")) for p in cand}
        pris = [l[:3] for l in deja]
        while cand and reste > 0:
            p = max(cand, key=lambda q: note[q] - sum(0.55 for r in pris if abs(r[1] - q[1]) < 2 and abs(r[0] - q[0]) + abs(r[2] - q[2]) < 5))
            cand.remove(p)
            d = FOUILLE[p[3]]
            k = [q for q in d if (int(q[-1]) if q[0] == "t" else int(q[-1]) - (0 if q[:-1] != "soins" else 1)) <= niveau] or sorted(d, key=lambda q: int(q[-1]))[:1]
            if int(k[0][-1]) > 4:                                    # rien de labo ni de secret (t5, t6) en ville
                continue
            w = np.array([{1: 1.0, 2: 1.0, 3: 0.55, 4: 0.3}.get(int(q[-1]), 0.15) for q in k])
            n = d[k[int(al.choice(len(k), p=w / w.sum()))]]
            t = (B.PREVUS.get("heraliz_decors:" + p[3]) or {}).get("taille") or [1, 1, 1]
            for i in range(t[0]):
                for j in range(t[1]):
                    for q in range(t[2]):
                        e = cellule((i, j, -q), p[4])
                        v.pose(p[0] + e[0], p[1] + e[1], p[2] + e[2], "air")
            if v.conteneur(p[0], p[1], p[2], n, p[4]):
                pris.append(p[:3])
                self.props.remove(p)
                reste -= 1
            else:
                v.meuble(*p[:3], p[3], p[4], forcer=True)
        v.loot.extend(salle_)

    # ------------------------------------------------------------------ dégâts (option {"degats": 1 à 3} ; "vegetal": 0 à 1)
    def _zones(self, N, larg, prof):
        """Rectangles du plan de l'étage, loin des escaliers, contre un mur extérieur : [(note, x0, z0, x1, z1, faces)]."""
        esc = {(x, z) for M in self.niv for z in range(M["D"]) for x in range(M["W"]) if M["g"][z][x] in "sx"}
        car, r = N["car"], []
        for z in range(N["D"] - prof + 1):
            for x in range(N["W"] - larg + 1):
                c = [(a, b) for a in range(x, x + larg) for b in range(z, z + prof)]
                if any(car(*q) == " " for q in c) or any((a + i, b + j) in esc for a, b in c for i in (-1, 0, 1) for j in (-1, 0, 1)):
                    continue
                f = [n for n, t_ in (("west", car(x - 1, z + 1) == " "), ("east", car(x + larg, z + 1) == " "), ("north", car(x + 1, z - 1) == " "), ("south", car(x + 1, z + prof) == " ")) if t_]
                if f:
                    r.append((len(f) + self.alea.random() * 0.9, x, z, x + larg - 1, z + prof - 1, f))
        return sorted(r, reverse=True)

    def coin_effondre(self, D, niv, rayon, bas, veg):
        """Un angle du bâtiment s'est écroulé : du toit jusqu'à `bas` (part de la hauteur), planchers en porte-à-faux, gravats au pied. Rend (x, z) de l'angle."""
        v, al, ox, oz = self.v, self.alea, self.ox, self.oz
        N = niv[0]
        esc = [(ox + x, oz + z) for M in self.niv for z in range(M["D"]) for x in range(M["W"]) if M["g"][z][x] in "sx"]
        W, P_ = max(M["W"] for M in niv), max(M["D"] for M in niv)
        top = int(np.argwhere((v.a > 1).any((1, 2))).max()) - v.cave
        sommet = min(top, niv[-1]["y"] + niv[-1]["h"] + 8)
        choix = [(ox - 1, oz + P_, 1.0), (ox + W, oz + P_, 1.0), (ox - 1, oz - 1, 0.35), (ox + W, oz - 1, 0.35)]
        w = np.array([c[2] for c in choix])
        for i in al.choice(4, 4, replace=False, p=w / w.sum()):
            cx, cz, _ = choix[int(i)]
            if any((cx - a) ** 2 + (cz - b) ** 2 < (rayon * 0.95) ** 2 for a, b in esc) or v.lire(cx, niv[-1]["y"] - 1, cz) < 2:
                continue
            y0 = max(niv[0]["y"] + 2, round(niv[-1]["y"] * bas))
            planchers = {M["y"] for M in niv}
            f1, f2, f3 = al.random(3) * 6.28
            for y in range(sommet, y0 - 1, -1):
                k = min(1.0, (y - y0 + 1.5) / max(4, niv[-1]["y"] + 2 - y0))
                R = rayon * k ** 0.75 - (1.6 if y in planchers else 0)
                for x in range(int(cx - rayon - 2), int(cx + rayon + 3)):
                    for z in range(int(cz - rayon - 2), int(cz + rayon + 3)):
                        if not v.dedans(x, y, z) or v.lire(x, y, z) < 2:
                            continue
                        d = np.hypot(x - cx, z - cz)
                        t_ = np.arctan2(z - cz, x - cx)
                        if d < R * (1 + 0.16 * np.sin(3 * t_ + f1) + 0.10 * np.sin(7 * t_ + f2 + y * 0.9) + 0.07 * np.sin(y * 1.7 + f3)):
                            D.casser(v, x, y, z)
            sx, sz = (1 if cx < ox + W / 2 else -1), (1 if cz < oz + P_ / 2 else -1)
            for dx, dz, r, h in ((3, 3, 4.2, 2.6), (1, 6, 2.6, 1.6), (6, 1, 2.6, 1.6), (-2, 2, 2.4, 1.4), (2, -2, 2.4, 1.4)):
                x, z = int(cx + sx * dx), int(cz + sz * dz)
                if v.dedans(x, y0, z):
                    D.tas(v, x, y0 + 1, z, rayon=r, haut=h, matiere=self.P["mur"], vegetal=veg)
            return cx, cz
        return None

    def abimer(self, o):
        """Toit percé ou effondré, façade ouverte, plancher tombé, incendie, lierre et mousse, selon {"degats": 1..3, "vegetal": 0..1}."""
        n = int(o.get("degats", 0) or 0)
        if n <= 0 or not self.niv:
            return
        import _degats as D
        v, al, ox, oz = self.v, self.alea, self.ox, self.oz
        veg = float(o.get("vegetal", (0, 0.1, 0.3, 0.45)[n]))
        niv = [N for N in self.niv if N["y"] >= 0]
        haut = niv[-1]
        verre = [int(i) for i in np.unique(v.a) if i > 1 and "glass" in B.NOMS[i]]
        m = np.isin(v.a, verre)
        m &= al.random(m.shape) < (0, 0.2, 0.4, 0.6)[n]
        v.a[m] = 1
        mat = self.P["mur"]
        coin = None
        if n >= 2:
            coin = self.coin_effondre(D, niv, 7.5 if n == 2 else 10.5, 0.5 if n == 2 else 0.22, veg)
        z_ = self._zones(haut, 6, 5) or self._zones(haut, 4, 4)
        if coin:
            z_ = [e for e in z_ if abs(ox + (e[1] + e[3]) / 2 - coin[0]) + abs(oz + (e[2] + e[4]) / 2 - coin[1]) > 14] or z_
        if z_:
            _, x0, z0, x1, z1, f = z_[0]
            D.trou_toit(v, ox + (x0 + x1) // 2, oz + (z0 + z1) // 2, rayon=2.4 + 0.5 * n, vegetal=veg, percer=2 if n == 3 and len(niv) > 1 else 1)
        if n >= 3 and len(niv) > 2 and veg < 0.7 and al.random() < 0.7:
            k = niv[len(niv) // 2]
            q = self._zones(k, 7, 6)
            if q:
                _, a0, b0, a1, b1, g = q[-1]
                D.incendie(v, ox + a0, k["y"], oz + b0, ox + a1, k["y"] + k["h"], oz + b1, force=0.55)
        self.sans_flottants(D)
        if veg > 0:
            self.envahir(D, niv, veg, n, coin)

    def sans_flottants(self, D):
        """Retire ce qui ne tient plus à rien : tout ce qui n'est pas relié au sol, de proche en proche."""
        v = self.v
        plein = v.a > 1
        tenu = np.zeros_like(plein)
        k = v.cave + 1
        tenu[:k] = plein[:k]
        while True:
            q = tenu.copy()
            for ax in range(3):
                i, j = [slice(None)] * 3, [slice(None)] * 3
                i[ax], j[ax] = slice(1, None), slice(None, -1)
                i, j = tuple(i), tuple(j)
                r = q.copy()                                         # par un angle aussi : les marches d'un escalier ne se touchent que par une arête
                q[i] |= r[j]
                q[j] |= r[i]
            q &= plein
            if (q == tenu).all():
                break
            tenu = q
        for y, z, x in np.argwhere(plein & ~tenu):
            if v.a[y, z, x] > 1:
                D.enlever(v, int(x), int(y) - v.cave, int(z))

    def degager_portes(self):
        """Les décombres ne bouchent jamais une porte ni un passage : on les ôte devant et derrière."""
        v = self.v
        for N in self.niv:
            for z in range(N["D"]):
                for x in range(N["W"]):
                    if N["g"][z][x] not in "dD_":
                        continue
                    for dx, dz in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
                        if N["car"](x + dx, z + dz) not in "._*dD":
                            continue
                        X, Z = self.ox + x + dx, self.oz + z + dz
                        for y in (N["y"] + 1, N["y"] + 2):
                            k = v.nom_de(X, y, Z)
                            if k and v.lire(X, y, Z) > 1 and (B.DEFS[B.base(k)]["plein"] or "slab" in k or "dalle" in k or "stairs" in k or "escalier" in k or "leaves" in k):
                                v.pose(X, y, Z, "air")

    def envahir(self, D, niv, veg, n, coin=None):
        """Végétation sans régularité : quelques étages verts, la plupart presque nus ; une façade couverte de lierre, une autre à peine ; de grandes coulées qui tombent du toit
        d'un seul côté ; un arbre qui a poussé dans un étage ouvert."""
        v, al, ox, oz = self.v, self.alea, self.ox, self.oz
        for N in niv:
            f = 0.55 if N["y"] == 0 else float(al.choice((0.0, 0.12, 0.4, 0.95), p=(0.42, 0.28, 0.2, 0.1)))
            if f * veg > 0.04:
                D.verdure(v, 0, N["y"], 0, v.l - 1, N["y"] + N["h"], v.p - 1, densite=f * veg * 0.8, arbustes=0.03)
        W, P_ = max(M["W"] for M in niv), max(M["D"] for M in niv)
        faces = ["south", "north", "west", "east"]
        if coin:                                                     # le côté écroulé d'abord
            pres = "south" if coin[1] > oz + P_ / 2 else "north"
            cote = "west" if coin[0] < ox + W / 2 else "east"
            faces = [cote, pres] if al.random() < 0.2 else [pres, cote]
        else:
            faces = [faces[int(i)] for i in al.permutation(4)[:2]]
        D.lierre(v, faces[1], densite=0.12 + 0.35 * veg, y1=niv[min(len(niv) - 1, 1 + len(niv) // 2)]["y"])
        # coulées depuis le toit, serrées du même côté de la façade
        L = W if faces[0] in ("south", "north") else P_
        gauche = (coin[0] < ox + W / 2) if coin and faces[0] in ("south", "north") else (coin[1] < oz + P_ / 2) if coin else al.random() < 0.5
        haut = niv[-1]["y"] + niv[-1]["h"]
        for i in range(1 + int(round(3.4 * veg))):
            u = (0.08 + 0.42 * al.random() ** 1.2) * L
            u = u if gauche else L - u
            self.coulee(faces[0], u, float(al.uniform(3.0, 4.5 + 4.5 * veg)), haut * float(al.uniform(0.35, 0.95)) * (0.6 + 0.5 * veg))
        if veg >= 0.3 and n >= 2 and len(niv) > 2:
            self.arbre_facade(D, niv, faces[0], gauche, veg)

    def _bord(self, face, u, y):
        """(case de coque, case devant, propriété de liane) à la position u le long d'une façade."""
        ox, oz = self.ox, self.oz
        N = max(self.niv, key=lambda M: M["W"] * M["D"])
        if face in ("south", "north"):
            z = oz + N["D"] if face == "south" else oz - 1
            return (ox + u, z), (ox + u, z + (1 if face == "south" else -1))
        x = ox + N["W"] if face == "east" else ox - 1
        return (x, oz + u), (x + (1 if face == "east" else -1), oz + u)

    def coulee(self, face, u0, demi, longueur):
        """Rideau de lianes qui tombe du haut du mur : long au milieu, court aux bords ; herbe et fougères sur le parapet."""
        import _degats as D
        v, al = self.v, self.alea
        att = OPP[face]
        f1, f2 = al.random(2) * 6.28
        for u in range(int(u0 - demi) - 1, int(u0 + demi) + 2):
            t = (u - u0) / (demi + 0.01)
            if abs(t) > 1:
                continue
            (sx, sz), (dx, dz) = self._bord(face, u, 0)
            if not v.dedans(dx, 0, dz) or not v.dedans(sx, 0, sz):
                continue
            c = v.a[:, sz, sx]
            p = np.flatnonzero(c > 1)
            if not len(p):
                continue
            y = int(p[-1]) - v.cave
            l = int(longueur * (1 - abs(t) ** 1.7) * (0.78 + 0.22 * np.sin(u * 1.1 + f1) + 0.16 * np.sin(u * 2.9 + f2)) + al.integers(0, 3))
            if v.dedans(sx, y + 1, sz) and v.libre(sx, y + 1, sz) and al.random() < 0.7 and B.DEFS[B.base(v.nom_de(sx, y, sz))]["plein"]:
                D.touffe_sol(v, sx, y + 1, sz)
            vide = 0
            for k in range(l):
                yy = y - k
                if yy < 1:
                    break
                if not v.libre(dx, yy, dz):
                    vide = 99                                        # corniche, balcon : le rideau repart dessous s'il y a un mur
                    continue
                mur = v.lire(sx, yy, sz) > 1 and B.DEFS[B.base(v.lire(sx, yy, sz))]["plein"]
                if vide == 99 and not mur:
                    continue
                vide = 0
                v.pose(dx, yy, dz, "vine[%s=true]" % att)

    def arbre_facade(self, D, niv, face, gauche, veg):
        """Arbres modelés qui ont pris racine (aucun cube de feuilles) : un jeune bouleau penché qui sort d'un étage, dès que la forme existe ; de petits chênes là où le ciel est libre, au bord d'un toit
        ou d'un plancher écroulé."""
        import _arbres3d as T
        v, al = self.v, self.alea
        nx, nz = VEC[face]
        q = {"north": 0, "east": 1, "south": 2, "west": 3}[face]
        L = niv[0]["W"] if face in ("south", "north") else niv[0]["D"]
        if "jeune_bouleau" in T.FICHES and len(niv) > 1:
            F = T.FICHES["jeune_bouleau"]
            for _ in range(40):
                N = niv[1 + int(al.integers(len(niv) - 1))]
                u = int(al.uniform(0.08, 0.6) * L)
                (sx, sz), _d = self._bord(face, u if gauche else L - 1 - u, N["y"])
                x, y, z = sx - 2 * nx, N["y"] + 1, sz - 2 * nz
                if not v.dedans(x, y - 1, z) or not v.libre(x, y, z) or v.lire(x, y - 1, z) < 2 or not B.DEFS[B.base(v.nom_de(x, y - 1, z))]["plein"] or N["car"](x - self.ox, z - self.oz) in "sx":
                    continue
                forme = int(al.integers(len(F)))
                c = [(x + a, y + b, z + d) for a, b, d, _e in T.blocs("jeune_bouleau", forme, q)]
                pris = [p for p in c if not v.dedans(*p) or v.lire(*p) > 1]
                vitres = [p for p in pris if v.dedans(*p) and "glass" in v.nom_de(*p)]
                if len(pris) - len(vitres) > 0.08 * len(c):          # il sort par une fenêtre ou une brèche, jamais à travers une dalle ou un balcon
                    continue
                for p in vitres:
                    D.casser(v, *p)
                if T.arbre(v, x, y, z, "jeune_bouleau", forme, q):
                    break
        # petits arbres : dessus des colonnes, bloc plein, au bord d'un vide d'au moins trois blocs
        A = v.a > 1
        haut = np.where(A.any(0), A.shape[0] - 1 - np.argmax(A[::-1], 0), -1)
        cand = []
        for z in range(3, v.p - 3):
            for x in range(3, v.l - 3):
                h = int(haut[z, x])
                if h - v.cave < 5 or not B.DEFS[B.base(v.nom_de(x, h - v.cave, z))]["plein"]:
                    continue
                if haut[z - 2:z + 3, x - 2:x + 3].min() < h - 3:
                    cand.append((x, h - v.cave + 1, z))
        poses = []
        gene = lambda: sum("atteinte" in k or "sans accès" in k for k in v.controler(False))  # noqa: E731
        avant, essais = gene(), 0
        for i in al.permutation(len(cand)):
            x, y, z = cand[int(i)]
            if len(poses) >= 1 + int(round(2 * veg)) or essais > 8:
                break
            if any(abs(x - a) + abs(z - c) < 9 for a, b, c in poses) or not self._calme(x, y, z):
                continue
            garde = v.a.copy()
            if D.petit_arbre(v, x, y, z, al, ("chene", "bouleau", "hetre", "tilleul") if not poses or al.random() < 0.6 else ("arbuste", "jeune_tordu"), 9):
                v.pose(x, y - 1, z, "d:mousse_sol")
                essais += 1
                if gene() > avant:                                   # il barre un escalier ou une coursive : on l'ôte
                    v.a[:] = garde
                    continue
                poses.append((x, y, z))
                for a, c in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    if v.dedans(x + a, y, z + c) and v.libre(x + a, y, z + c) and v.lire(x + a, y - 1, z + c) > 1 and B.DEFS[B.base(v.nom_de(x + a, y - 1, z + c))]["plein"]:
                        D.touffe_sol(v, x + a, y, z + c)
        # arbustes penchés dans le vide, au ras d'un plancher écroulé ou d'un toit crevé
        if "arbuste_penche" in T.FICHES:
            n = 0
            for i in al.permutation(len(cand)):
                x, y, z = cand[int(i)]
                if n >= int(round(3 * veg)):
                    break
                if not v.libre(x, y, z) or any(abs(x - a) + abs(z - c) < 4 for a, b, c in poses) or not self._calme(x, y, z):
                    continue
                vides = [d for d, (dx, dz) in VEC.items() if haut[z + dz, x + dx] < y - 1 + v.cave - 2]
                if not vides:
                    continue
                d = vides[int(al.integers(len(vides)))]
                garde = v.a.copy()
                if T.arbre(v, x, y, z, "arbuste_penche", int(al.integers(len(T.FICHES["arbuste_penche"]))), {"north": 0, "east": 1, "south": 2, "west": 3}[d]):
                    if gene() > avant:
                        v.a[:] = garde
                        continue
                    n += 1
                    poses.append((x, y, z))
        return bool(poses)

    def finir(self, detail=True, total=0, niveau=2):
        """À la fin (total : nombre de conteneurs voulu, voir repartir) : pièces des plans encore fermées signalées ; les creux où personne ne va (toits, dessus de meubles) redeviennent « rien »."""
        v = self.v
        if total:
            self.repartir(total, niveau)
        self.abimer(getattr(v, "o", {}))
        if int(getattr(v, "o", {}).get("degats", 0) or 0):
            self.degager_portes()
            import _degats as D
            for y, z, x in np.argwhere(np.isin(v.a, [i for i, n in enumerate(B.NOMS) if n.startswith("heraliz_decors:cheminee_brique")])):
                p = (int(x), int(y) - v.cave - 1, int(z))            # une souche encore debout garde un appui plein : la dalle dessous redevient un bloc
                if "type=bottom" in v.nom_de(*p):
                    v.pose(*p, D.variantes(v.nom_de(*p))[0])
        if int(getattr(v, "o", {}).get("degats", 0) or 0):            # butin devenu hors d'atteinte sous les décombres : retiré
            import re
            import _degats as D
            for q in v.controler(False):
                w = re.match(r"(loot hors d'atteinte|flotte) : \S+ en \((-?\d+), (-?\d+), (-?\d+)\)", q)
                if w:
                    D.enlever(v, *map(int, w.groups()[1:]))
        v.controler(False)
        vu = v.vu
        for N in self.niv:
            y = N["y"] + 1 + v.cave
            perdu = [(x, z) for z in range(N["D"]) for x in range(N["W"]) if N["g"][z][x] in ".*" and v.a[y, self.oz + z, self.ox + x] == 1 and not vu[y, self.oz + z, self.ox + x]]
            if len(perdu) > 2:
                print("  ! plancher %d : %d cases du plan jamais atteintes, dont %s" % (N["y"], len(perdu), perdu[:6]))
        A = v.a
        bas = np.zeros(A.shape, bool)
        bas[1:] = A[:-1] > 1
        t = (A == 1) & bas & ~vu
        for y, z, x in np.argwhere(t):
            if y - v.cave < 2:
                continue
            k = y
            while k < A.shape[0] and A[k, z, x] == 1 and not vu[k, z, x]:
                A[k, z, x] = 0
                k += 1
        if getattr(self, "a_part", None):                            # salle à carte : note pour l'assembleur, une fois tout posé
            from _salles import salle
            salle(v, *self.a_part)
