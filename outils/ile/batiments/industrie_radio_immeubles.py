"""Ville-dortoir de la centrale : trois immeubles très différents (barre de 5 niveaux à loggias, tour de 7 niveaux au coin effondré, foyer de travailleurs de 6 niveaux en équerre)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _industrie import *  # noqa: F401,F403,E402
from _degats import incendie, lierre, mur_ouvert, plancher_effondre, trou_toit, verdure  # noqa: E402,F401

BET, SOMBRE, CLAIR = "d:beton_banche", "polished_deepslate", "d:beton_piste"
# meubles d'appartement : 0 à 1 conteneur civil par pièce, et ce que les secours ont laissé (niveau 4 à 6)
APPART = dict(LEGENDE, **{
    "u": "cuisine_meuble_bas|cuisine_meuble_bas|cuisine_meuble_casse", "k": "cuisine_meuble_bas + cuisine_meuble_haut@1", "I": "cuisine_evier", "q": "cuisine_plaques + cuisine_hotte@1|cuisine_plaques",
    "F": "refrigerateur|refrigerateur_ouvert", "Q": "l:t1_cuisiniere", "T": "table_cuisine|table_cuisine|table_renversee", "j": "chaise_bois|chaise_bois|chaise_bois_renversee",
    "X": "baignoire", "l": "lavabo_colonne + miroir_mural@1", "t": "toilettes", "M": "machine_a_laver", "m": "table_basse", "S": "canape_use", "J": "fauteuil_use|fauteuil_renverse", "v": "meuble_tele", "b": "bibliotheque",
    "Y": "bibliotheque_renversee", "p": "plante_morte|plante_renversee", "L": "lit_double|lit_defait", "n": "table_chevet", "A": "armoire_chambre", "V": "l:t2_commode", "a": "bureau_chambre", "c": "chaise_bureau",
    "E": "lit_enfant", "g": "l:t1_coffre_jouets", "C": "l:t1_range_chaussures|cadre_mural", "f": "lampadaire_salon", "r": "tapis_salon", "z": "papiers_au_sol|-", "W": "l:t2_valises_anciennes",
    "1": "l:t4_cantine|l:t4_paquetage|l:t4_sac_marin", "2": "l:t5_bidons_eau_onu|l:t5_cantine_onu|l:t4_rations", "3": "l:t4_caisse_medicale|l:t5_glaciere_vaccins|l:t4_sac_infirmier", "4": "l:t4_sac_a_dos|l:t5_sac_radio",
    "5": "l:t5_kit_decontamination|l:t5_cantine_onu", "6": "l:t6_valise_diplomatique|l:t6_coffre_mural|l:t6_mallette_ouverte", "7": "l:t4_caisse_radio|l:t4_poste_radio", "8": "l:t4_lit_picot", "9": "l:munitions4_loot_munitions_6",
    "0": "=campfire[lit=false]", "x": "cartons_archives|cartons_eventres", "N": "l:t1_tas_vetements", "K": "l:t2_armoire", "Z": "l:t1_micro_ondes",
})
SAUTE = {"b": "-", "p": "-", "f": "-", "m": "-", "a": "-"}


def nu(l, *garder):
    """Appartement vidé : on enlève presque tout sauf les lettres gardées."""
    return dict(l, **{k: "-" for k in "SJvmbpfLnAaEgcTjrW" if k not in garder})


def appart_a(etat, r):
    """Deux pièces, 10 x 12 : cuisine et salle de bain au nord, entrée au milieu (porte à l'est, 5e rang), séjour et chambre au sud."""
    ex = {"normal": ("C", "N", "."), "secours": ("1", "3", "2"), "squat": ("9", "4", "0"), "vide": (".", ".", ".")}[etat]
    return """
uIuqF|XX.l
.....|...M
TT.j.|t...
++_+++|&||
..........
%s.........
++d++++d++
bb...+...V
S...v+%s...
S.m.v+..LL
..m..+..LL
pf..%s+AA.n""" % (ex[0], ex[1], ex[2])


def appart_b(etat, r):
    """Trois pièces : le même, plus une chambre d'enfant derrière le palier (elle est collée par l'immeuble)."""
    ex = {"normal": ("C", "K", "."), "secours": ("5", "1", "3"), "squat": ("2", "6", "."), "vide": (".", ".", "N")}[etat]
    return """
FqkIu|l.XX
.....|M...
.j.TT|...t
++_+++|&||
..........
.........%s
++d++++d++
b..JJ+...%s
....v+....
S.m.v+LL..
S.m..+LL..
f...%s+n.AA""" % (ex[0], ex[1], ex[2])


def plan_barre(niv, etats, modules=2):
    """Un étage de la barre : par module, deux appartements autour d'un escalier. 27 cases par module."""
    t = Toile(27 * modules + 1, 14).cadre()
    for m in range(modules):
        o = 27 * m
        if m:
            t.mur(o, 1, o, 12)
        t.mur(o + 11, 1, o + 11, 12).mur(o + 16, 1, o + 16, 12)
        t.colle(o + 1, 1, appart_a(etats[2 * m], niv + m)).colle(o + 17, 1, appart_b(etats[2 * m + 1], niv))
        t.met("d", (o + 11, 5), (o + 16, 5))
        if niv == 0:
            t.met("D", (o + 13, 13), (o + 14, 13)).colle(o + 12, 6, "....\n....\n....\n....\nx...\n....\n....")
        else:
            t.mur(o + 12, 6, o + 15, 6).met("d", (o + 16, 9)).colle(o + 12, 7, "E.aa\nE.c.\n....\ng...\n....\n%s..W" % ("p" if niv % 2 else "."))
            t.met("s", *[(o + x, z) for x in (12, 13, 14, 15) for z in (1, 2, 3)])
            t.met("o", (o + 13, 13), (o + 14, 13))
        t.met("h", (o + 13, 0), (o + 14, 0))
        t.met("o", *[(o + x, 0) for x in (2, 3, 8, 20, 21, 25)], *[(o + x, 13) for x in (8, 9, 24, 25)])
        t.met("o", (o + 2, 13), (o + 4, 13), (o + 18, 13), (o + 20, 13)).met("B", (o + 3, 13), (o + 19, 13))
    t.met("o", (0, 9), (0, 10), (27 * modules, 9), (27 * modules, 10))
    return t


def loggia(v, x0, x1, z, y, plein, face="south"):
    """Loggia en saillie d'un bloc : dalle, allège pleine, joues."""
    dz = 1 if face == "south" else -1
    for x in range(x0, x1 + 1):
        v.pose(x, y, z, "smooth_stone")
        v.pose(x, y, z + dz, "smooth_stone")
        v.pose(x, y + 1, z + dz, plein)
        for q in (1, 2, 3):
            v.pose(x, y + q, z, "air")
        for q in (2, 3):
            v.pose(x, y + q, z + dz, "air")
    for x in (x0 - 1, x1 + 1):
        for q in range(0, 4):
            v.pose(x, y + q, z + dz, plein if q == 1 else "smooth_stone" if q == 0 else "d:enduit_gris")


@batiment("radio_barre", "immeuble", (61, 27, 23), niveau=4, zones=("radio",), cave=3, note="barre de cinq niveaux, deux escaliers, dix-huit appartements complets, loggias, toit accessible")
def radio_barre(v, alea, o):
    b = Bat(v, "panneaux", 3, 4, mur="d:enduit_gris", cadre="smooth_stone", bas=BET, dedans="d:papier_peint_rayures", cloison="d:enduit_blanc", sol="d:parquet_clair", carrele="d:carrelage_blanc", porte="acacia_door",
            porte_int="d:porte_motel", dalle="smooth_stone_slab")
    papiers = ("d:papier_peint_rayures", "d:papier_peint_fleurs", "d:papier_peint_vert", "d:enduit_blanc", "d:papier_peint_fleurs")
    N, D = [], []
    d = o.get("degats", 1)
    for k in range(5):
        y = 4 * k
        et = [("normal", "secours", "squat", "vide")[int(q)] for q in alea.integers(0, 4, 4)]
        if k == 2:
            et[0] = "squat"
        t = plan_barre(k, et)
        sols = []
        for m in (0, 27):
            for a in (1, 17):
                sols += [(m + a, 1, m + a + 4, 3, "d:carrelage_damier", "d:carrelage_blanc/d:enduit_blanc"), (m + a + 6, 1, m + a + 9, 3, "d:carrelage_vert", "d:carrelage_blanc"),
                         (m + a, 5, m + a + 9, 6, "d:linoleum_gris", None)]
            sols += [(m + 12, 1, m + 15, 5 if k else 12, "d:linoleum_vert", "d:beton_peint_vert/d:enduit_blanc")]
            if k:
                sols += [(m + 12, 7, m + 15, 12, "d:parquet_clair", "d:papier_peint_enfant")]
        leg = APPART
        n = b.etage(t.texte(), y, 3, dict(leg, x="l:t2_boite_aux_lettres" if k == 0 else "cartons_archives|cartons_eventres"), dedans=papiers[k], sol="d:parquet_sombre" if k % 2 else "d:parquet_clair", sols=sols, casse=.12, planches=.05,
                    bande="smooth_stone" if k else None, plafond="smooth_stone" if k == 4 else None, soub=1 if k == 0 else 0)
        N.append(n)
    X, Z = b.ox, b.oz
    for m in (0, 27):
        for k in range(4):
            cage(v, X + m + 12, 4 * k, Z + 4, 4, "north", 2, bloc="stone_brick_stairs", palier="smooth_stone")
        for x, z in ((14, 3), (15, 3)):                              # dernier palier : plus de volée au-dessus, garde-corps
            v.pose(X + m + x, 17, Z + z, "d:garde_corps[south=true]")
    # loggias du sud, une sur deux à un autre étage près : même matière partout
    for k in range(1, 5):
        for m in (0, 27):
            for a in (2, 18):
                loggia(v, X + m + a, X + m + a + 2, Z + 14, 4 * k, "blue_concrete")
    # porches des deux entrées
    for m in (0, 27):
        for x in range(12, 16):
            for z in (15, 16, 17):
                v.pose(X + m + x, 0, Z + z, CLAIR)
                v.pose(X + m + x, 4, Z + z, "polished_deepslate_slab[type=bottom]")
        for x in (12, 15):
            v.boite(X + m + x, 1, Z + 17, X + m + x, 3, Z + 17, "d:beton_banche_mur")
        v.meuble(X + m + 11, 1, Z + 16, "banc_eglise", "south") if False else v.pose(X + m + 10, 1, Z + 16, "d:banc_parc%s[facing=south]" % ("_casse" if m else ""))
    # cage d'escalier : verrière étroite au nord
    for m in (0, 27):
        for y in range(3, 20):
            for x in (13, 14):
                v.pose(X + m + x, y, Z - 1, ""), v.pose(X + m + x, y, Z, "d:verriere" if alea.random() > .12 else "air")
    # toit : graviers, sorties d'escalier, antennes, cheminées de ventilation
    b.terrasse(N[4], 21, "gravel", 1, mur="d:enduit_gris")
    for m in (0,):
        cage(v, X + m + 12, 16, Z + 4, 5, "north", 2, bloc="stone_brick_stairs", palier="smooth_stone") if False else None
    for m, ok in ((0, True), (27, False)):
        x0 = X + m + 11
        if ok:                                                       # échelle du dernier palier au toit, dans un édicule
            for y in range(17, 22):
                v.pose(X + m + 12, y, Z + 5, "ladder[facing=east]") if y > 16 else None
            v.vide(X + m + 12, 20, Z + 5, X + m + 12, 20, Z + 5)
            for y in (20, 21):
                v.pose(X + m + 12, y, Z + 5, "ladder[facing=east]")
            v.murs(x0, 22, Z + 3, x0 + 4, 24, Z + 7, "d:enduit_gris"), v.vide(x0 + 1, 22, Z + 4, x0 + 3, 24, Z + 6), v.boite(x0, 25, Z + 3, x0 + 4, 25, Z + 7, "smooth_stone_slab[type=bottom]")
            v.pose(x0 + 1, 22, Z + 5, "ladder[facing=east]")
            v.porte(x0 + 4, 22, Z + 5, "acacia_door", "east", ouverte=True)
            v.boite(x0 + 1, 21, Z + 4, x0 + 3, 21, Z + 6, "smooth_stone"), v.pose(x0 + 1, 21, Z + 5, "ladder[facing=east]")
            for y in range(17, 23):
                v.pose(x0, y, Z + 5, "d:enduit_gris") if v.lire(x0, y, Z + 5) < 2 else None
    for x in (6, 22, 34, 49):
        v.boite(X + x, 22, Z + 2, X + x + 1, 23, Z + 2, "d:enduit_gris"), v.boite(X + x, 24, Z + 2, X + x + 1, 24, Z + 2, "smooth_stone_slab[type=bottom]")
    for x, z in ((18, 9), (20, 10), (44, 9)):
        v.pose(X + x, 22, Z + z, "d:antenne_parabolique[facing=south]")
    v.conteneur(X + 30, 22, Z + 11, "t5_poste_observation", "south"), v.conteneur(X + 32, 22, Z + 11, "t5_caisse_munitions_lourdes", "north")
    # lumières des paliers
    for m in (0, 27):
        for k in range(5):
            if v.libre(X + m + 13, 4 * k + 3, Z + 5):
                v.pose(X + m + 13, 4 * k + 3, Z + 5, "d:lampe_urgence") if k % 2 == 0 else None
    b.user(1, 21, .04, "d:enduit_gris", "light_gray_concrete")
    b.fondations(N[0])
    if d:                                                            # le pignon est, ouvert sur les étages du haut
        mur_ouvert(v, X + 55, 13, Z + 10, "east", 5, 4)
        plancher_effondre(v, X + 46, Z + 8, X + 49, Z + 12, 12, vers="west") if d > 1 else None
    if d > 1:
        incendie(v, X + 17, 8, Z, X + 26, 12, Z + 13, .55)
    if d > 2:
        trou_toit(v, X + 36, Z + 8, 4)
    degager_portes(v)
    eclairer(v, "c:ampoule_fil[lit=true]", maxi=90)
    butin(v, (4, 6), 46)
    moins_t6(v, 2)


# ------------------------------------------------------------------------------------------------ la tour
def coin_tour(etat, r):
    """Appartement d'angle de la tour, 9 x 9 : chambre, coin cuisine, salle de bain, séjour. La porte donne sur la dernière colonne, 8e rang."""
    ex = {"normal": ("V", "C"), "secours": ("3", "1"), "squat": ("6", "2"), "vide": ("N", ".")}[etat]
    return """
LL..%s+uIq
LL...+..F
n..AA+...
.....+.j.
++++d+.TT
X.l+..SS.
X..&.....
t.M+.mm..
...+%svv.p""" % (ex[0], ex[1])


@batiment("radio_tour_logements", "immeuble", (31, 39, 32), niveau=5, zones=("radio",), cave=3, unique=True, note="tour de sept niveaux, quatre appartements par palier ; l'angle nord-est s'est effondré sur trois étages")
def radio_tour_logements(v, alea, o):
    b = Bat(v, "blanche", 4, 4, mur="white_terracotta", use="lime_concrete", cadre="smooth_stone", bas=BET, dedans="d:papier_peint_vert", cloison="d:enduit_blanc", sol="d:parquet_sombre", carrele="d:carrelage_blanc",
            porte="acacia_door", porte_int="d:porte_motel", dalle="smooth_stone_slab")
    # 23 x 23 : quatre appartements de 9 x 9 aux angles, croix centrale (palier de 3 de large, escalier au nord, sas au sud)
    def plan(k, et):
        t = Toile(23, 23).cadre()
        t.mur(10, 1, 10, 21).mur(12 + 0, 0, 12, 0) if False else None
        lignes = [coin_tour(et[i], k + i).strip("\n").split("\n") for i in range(4)]
        g = [[" "] * 9 for _ in range(9)]
        for i, (x0, z0, mx, mz) in enumerate(((1, 1, False, False), (13, 1, True, False), (1, 13, False, True), (13, 13, True, True))):
            l = [q.ljust(9, ".")[:9] for q in lignes[i]]
            if mx:
                l = [q[::-1] for q in l]
            if mz:
                l = l[::-1]
            t.colle(x0, z0, "\n".join(l).replace(" ", "."))
        t.mur(10, 1, 10, 21).mur(12, 1, 12, 21).mur(1, 10, 9, 10).mur(13, 10, 21, 10).mur(1, 12, 9, 12).mur(13, 12, 21, 12)
        return t
    del plan

    def etage(k, et):
        t = Toile(25, 23).cadre()
        t.mur(10, 1, 10, 21).mur(14, 1, 14, 21).mur(1, 10, 9, 10).mur(15, 10, 23, 10).mur(1, 12, 9, 12).mur(15, 12, 23, 12)
        for i, (x0, z0, mx, mz) in enumerate(((1, 1, False, False), (15, 1, True, False), (1, 13, False, True), (15, 13, True, True))):
            l = [q.ljust(9, ".")[:9] for q in coin_tour(et[i], k + i).strip("\n").split("\n")]
            l = [q[::-1] for q in l] if mx else l
            l = l[::-1] if mz else l
            t.colle(x0, z0, "\n".join(l))
        # palier : colonnes 11 à 13 ; galeries techniques entre les appartements (rang 11)
        t.met("d", (10, 8), (14, 8), (10, 14), (14, 14))
        t.mur(1, 11, 9, 11).mur(15, 11, 23, 11)
        if k:
            t.met("s", *[(x, z) for x in (11, 12, 13) for z in (1, 2, 3)])
        for x in (2, 3, 8, 9, 15, 16, 21, 22):
            t.met("o", (x, 0), (x, 22))
        for z in (2, 3, 8, 9, 13, 14, 19, 20):
            t.met("o", (0, z), (24, z))
        t.met("h", (12, 0))
        if k == 0:
            t.met("D", (12, 22)).met("O", (11, 22), (13, 22))
        else:
            t.met("o", (11, 22), (12, 22), (13, 22))
        t.colle(11, 16, "x.x" if k == 0 else "...").colle(11, 19, "..p" if k % 2 else "p..")
        return t
    N = []
    for k in range(7):
        et = [("normal", "secours", "squat", "vide")[int(q)] for q in alea.integers(0, 4, 4)]
        sols = []
        for x0, sx in ((1, 0), (15, 1)):
            for z0, sz in ((1, 0), (13, 1)):
                kx = x0 + (6 if not sx else 0)
                bx = x0 + (0 if not sx else 6)
                sols += [(kx, z0 + (0 if not sz else 5), kx + 2, z0 + (3 if not sz else 8), "d:carrelage_damier", "d:carrelage_blanc/d:enduit_blanc"),
                         (bx, z0 + (5 if not sz else 0), bx + 2, z0 + (8 if not sz else 3), "d:carrelage_vert", "d:carrelage_blanc")]
        sols += [(11, 1, 13, 21, "d:linoleum_gris", "d:beton_peint_bleu/d:enduit_blanc")]
        n = b.etage(etage(k, et).texte(), 4 * k, 3, dict(APPART, x="l:t2_boite_aux_lettres" if k == 0 else "-"), dedans=("d:papier_peint_vert", "d:papier_peint_fleurs", "d:enduit_blanc", "d:papier_peint_rayures")[k % 4],
                    sols=sols, casse=.14, planches=.04, bande="smooth_stone" if k else None, plafond="smooth_stone" if k == 6 else None, soub=1 if k == 0 else 0)
        N.append(n)
    X, Z = b.ox, b.oz
    for k in range(6):                                               # escalier : 3 de large, volées de 1 avec jour au milieu
        cage(v, X + 11, 4 * k, Z + 4, 4, "north", 1, bloc="stone_brick_stairs", palier="smooth_stone", trou=1)
    v.pose(X + 13, 25, Z + 3, "d:garde_corps[south=true]"), v.pose(X + 12, 25, Z + 3, "d:garde_corps[south=true]")
    # façades : bandes verticales de béton aux angles et autour de l'entrée, balcons d'angle
    for x, z in N[0]["coins"]:
        v.boite(X + x, 1, Z + z, X + x, 28, Z + z, BET)
    for x in (10, 14):
        for z in (-2, 24):
            v.boite(X + x, -2, Z + z, X + x, 29, Z + z, BET)
    for k in range(1, 7):
        for a in (7, 15):
            for z, s in ((-1, -1), (23, 1)):
                for x in range(a, a + 3):
                    v.pose(X + x, 4 * k, Z + z + s, "smooth_stone"), v.pose(X + x, 4 * k + 1, Z + z + s, avec("d:garde_corps", **{h: h == ("south" if s > 0 else "north") or x == a and h == "west" or x == a + 2 and h == "east" for h in HOR}))
                x = a + (1 if a == 7 else 1)
                v.vide(X + x, 4 * k + 1, Z + z, X + x, 4 * k + 2, Z + z)
                zi = Z + (0 if z < 0 else 22)
                v.pose(X + x, 4 * k + 3, zi, "smooth_stone") if False else None
                v.porte(X + x, 4 * k + 1, zi, "birch_door", "south" if s > 0 else "north")
    # auvent de l'entrée
    for x in range(9, 16):
        for z in (24, 25, 26):
            v.pose(X + x, 4, Z + z, "polished_deepslate_slab[type=bottom]"), v.pose(X + x, 0, Z + z, CLAIR)
    # toit
    b.terrasse(N[6], 29, "gravel", 1, mur="white_terracotta")
    for x, z in ((4, 4), (18, 17)):
        v.boite(X + x, 30, Z + z, X + x + 1, 31, Z + z, BET)
    v.murs(X + 9, 30, Z + 6, X + 15, 33, Z + 14, "white_terracotta"), v.vide(X + 10, 30, Z + 7, X + 14, 33, Z + 13), v.boite(X + 8, 34, Z + 5, X + 16, 34, Z + 15, "polished_deepslate_slab[type=bottom]")
    for y in range(25, 30):
        v.pose(X + 13, y, Z + 9, "ladder[facing=west]")
    v.pose(X + 13, 28, Z + 9, "ladder[facing=west]"), v.pose(X + 13, 29, Z + 9, "ladder[facing=west]"), v.pose(X + 13, 30, Z + 9, "air")
    for x in range(10, 15):
        for z in range(7, 14):
            v.pose(X + x, 29, Z + z, "smooth_stone") if (x, z) != (13, 9) else None
    v.porte(X + 12, 30, Z + 14, "acacia_door", "south", ouverte=True)
    v.meuble(X + 10, 30, Z + 7, "armoire_electrique", "south"), v.conteneur(X + 10, 30, Z + 12, "t5_caisse_transmissions", "east")
    for y in range(35, 38):
        v.pose(X + 12, y, Z + 10, "u:lampadaire_mat")
    v.pose(X + 12, 38, Z + 10, "lightning_rod[facing=up]")
    b.user(1, 29, .04)
    b.fondations(N[0])
    # l'angle nord-est : effondré du 4e au dernier, gravats en bas
    d = o.get("degats", 2)
    if d:
        r_ = [alea.random() for _ in range(60)]

        def parti(x, y, z):
            t = (x - (X + 15)) + ((Z + 9) - z)
            return y >= 13 and t > 9 - (y - 12) * .28 + 1.6 * math.sin(y * .9) + 1.4 * r_[(x * 3 + z * 5) % 60] and x >= X + 15 and z <= Z + 9
        from _degats import enlever
        touche = set()
        for y in range(13, 32):
            for x in range(X + 15, X + 27):
                for z in range(Z - 3, Z + 10):
                    if v.dedans(x, y, z) and parti(x, y, z) and v.lire(x, y, z) > 0:
                        enlever(v, x, y, z) if B.DEFS[B.base(v.lire(x, y, z))]["dur"] and v.lire(x, y, z) > 1 and not B.DEFS[B.base(v.lire(x, y, z))]["plein"] else None
                        v.pose(x, y, z, "")
                        touche.add((x, z))
        from industrie_radio_centrale import eboulis, relief
        H = {(x, z): max(0, int(5.2 - .55 * math.hypot(x - X - 25, z - Z + 1) + 1.1 * math.sin(x * .9) + .9 * math.cos(z * 1.1))) for x, z in rond(X + 25, Z - 1, 7) if v.dedans(x, 1, z) and (x >= X + 26 or z <= Z - 2)}
        eboulis(v, relief(v, H), 1)
        for x, z in H:
            if H[x, z] > 0 and v.lire(x, 0, z) == 0:
                v.pose(x, 0, z, "gravel")
    if d > 2:
        incendie(v, X, 20, Z + 12, X + 10, 24, Z + 22, .6)
    degager_portes(v)
    eclairer(v, "c:ampoule_fil[lit=true]", maxi=90)
    butin(v, (4, 6), 44)
    moins_t6(v, 2)


# ------------------------------------------------------------------------------------------------ le foyer
@batiment("radio_foyer", "immeuble", (56, 32, 42), niveau=4, zones=("radio",), cave=3, unique=True, note="foyer de travailleurs en équerre : six niveaux, longs couloirs, chambres à lits superposés, cuisines et douches communes ; poste et boulangerie au rez-de-chaussée")
def radio_foyer(v, alea, o):
    b = Bat(v, "brique", 3, 3, mur="gray_terracotta", cadre="smooth_stone", bas=BET, dedans="d:beton_peint_vert/d:enduit_blanc", cloison="d:beton_peint_vert/d:enduit_blanc", sol="d:linoleum_vert", carrele="d:carrelage_blanc",
            porte="birch_door", porte_int="d:porte_motel", dalle="smooth_stone_slab")
    leg = dict(APPART, **{"B_": "", "S": "lit_superpose_bois", "L": "lit_simple", "A": "armoire_chambre", "a": "bureau_chambre", "c": "chaise_bois|chaise_bois_renversee|-", "K": "l:t2_armoire",
                             "R": "comptoir_accueil>s", "v": "l:t1_vestiaire", "x": "cartons_archives", "Q": "cuisine_plaques", "U": "douche", "y": "rayon_magasin_vide", "Y": "rayon_magasin_tombe", "E": "etagere_archives|etagere_archives_vide",
                             "f": "=smoker", "F": "refrigerateur_ouvert", "g": "l:t1_distributeur_snacks", "m": "l:t2_sacoche", "N": "l:t1_tas_vetements|-", "J": "l:t1_paquets_journaux", "C": "comptoir_accueil>s"})
    leg.pop("B_")
    # L : aile longue est-ouest 48 x 14 (rangs 0 à 13), aile courte nord-sud 14 x 34 à l'ouest (colonnes 0 à 13)
    def coque():
        t = Toile(48, 34, " ")
        for z in range(34):
            for x in range(48):
                if z < 14 or x < 14:
                    t.mettre(x, z, ".")
        t.mur(0, 0, 47, 0, "#").mur(47, 0, 47, 13, "#").mur(13, 13, 47, 13, "#").mur(13, 13, 13, 33, "#").mur(0, 33, 13, 33, "#").mur(0, 0, 0, 33, "#")
        return t

    def cloisons(t):
        # couloirs de 2 : rangs 6 et 7 (aile longue), colonnes 6 et 7 (aile courte)
        t.mur(1, 5, 5, 5).mur(8 + 0, 5, 46, 5).mur(8, 8, 46, 8).mur(5, 8, 5, 32).mur(8, 8, 8, 32)
        t.mur(6, 1, 6, 5).mur(11, 1, 11, 5)                           # cage d'escalier : 7 à 10
        t.mur(5, 5, 5, 8)
        t.met(".", (7, 5), (8, 5), (9, 5), (10, 5), (5, 6), (5, 7))
        return t
    N = []
    for k in range(6):
        y = 4 * k + (1 if k else 0)
        h = 4 if k == 0 else 3
        t = cloisons(coque())
        if k:
            t.met("s", *[(x, z) for x in (7, 8, 9, 10) for z in (1, 2, 3)])
        # chambres du nord (aile longue) : 4 x 4 entre 12 et 46
        if k:
            for i, x in enumerate(range(12, 47, 5)):
                l = 4
                if x + 4 <= 46:
                    t.mur(x + 4, 1, x + 4, 5)
                etat = int(alea.integers(5))
                ch = ["S..A\nS..A\n....\n%s..c" % ("a" if False else "."), "L..K\nL..N\n....\n1..p", "S..A\nS..A\n....\n8.88".replace("8.88", "...."), "L.L.\nL.L.\n....\n%s..V" % "x", "....\nx..W\n....\n5..."][etat]
                t.colle(x, 1, ch), t.met("d", (x + (1 if x + 1 < 46 else 0), 5)), t.met("o", (x + 1, 0), (x + 2, 0))
                if i % 7 == 3:                                        # une cuisine commune
                    for a in range(4):
                        for c in range(4):
                            t.mettre(x + a, 1 + c, "uIQF"[a] if c == 0 else "." if c < 3 else "j.TT"[a])
            # chambres du sud (rangs 9 à 12) de 14 à 46
            t.colle(44, 9, "x.x\n...\n...\nx..").met("d", (45, 8)).met("o", (45, 13))
            for i, x in enumerate(range(14, 43, 5)):
                if x + 4 <= 46:
                    t.mur(x + 4, 8, x + 4, 12)
                etat = int(alea.integers(5))
                ch = ["...A\n...A\nS..c\nS..n", "....\n2...\nL..K\nL..N", "...x\n....\nS..S\nS..S", "...V\n....\nLL.p\nLL..".replace("LL", "L."), "....\n....\n4..W\n0..."][etat]
                t.colle(x, 9, ch), t.met("d", (x + 1, 8)), t.met("o", (x + 1, 13), (x + 2, 13))
            # ouest de l'escalier : douches et sanitaires
            t.colle(1, 1, "U|U|t\n&|&|&\n....." if False else "UtUtU\n.....\nl.l.l\n....."), t.met("d", (3, 5)), t.met("h", (2, 0), (4, 0))
            # aile courte : chambres à l'ouest (1 à 4) et à l'est (9 à 12), rangs 9 à 32
            for i, z in enumerate(range(9, 33, 5)):
                if z + 4 <= 32:
                    t.mur(1, z + 4, 5, z + 4).mur(8, z + 4, 12, z + 4)
                e1, e2 = int(alea.integers(4)), int(alea.integers(4))
                ch = ["SS.A\n...A\n....\nac.n".replace("SS", "S.").replace("\n...A", "\nS..A").replace("ac", ".."), "L..K\nL...\n....\nx..1", "S..S\nS..S\n....\n...N", "L.p.\nL...\n....\n3..W"]
                t.colle(1, z, ch[e1]), t.met("d", (5, z + 2)), t.met("o", (0, z + 1), (0, z + 2))
                t.colle(9, z, ch[e2].replace("..", ".."))
                t.met("d", (8, z + 2))
                if z >= 14:
                    t.met("o", (13, z + 1), (13, z + 2))
            t.met("o", (47, 6), (47, 7), (6, 33), (7, 33))
        else:
            # rez-de-chaussée : hall au coin, poste (nord), boulangerie et épicerie sur la rue du sud, foyer-bar dans l'aile courte
            t.met("h", (2, 0), (4, 0), (9, 0)).colle(1, 1, "UtUtU\n.....\nl.l.l\n....."), t.met("d", (3, 5))
            t.mur(24, 1, 24, 5).mur(36, 1, 36, 5)
            t.colle(12, 1, "EEEE.EE..EE.\n............\n............\n.kk..x...bb.".replace("bb", "b.")[:51]) if False else t.colle(12, 1, "EEEE.EEEE.xx\n............\n............\n...c....c...")
            t.met("d", (16, 5), (28, 5), (41, 5)).colle(25, 1, "x.x..EEEEx.\n...........\n...........\n6...Kx..W..".replace("K", "x")).colle(37, 1, "7..4..5..\n..........\n..........\n..........".replace("..........", ".........."))
            t.mur(24, 9, 24, 12).mur(35, 9, 35, 12)
            t.colle(9, 9, "....") if False else None
            t.colle(14, 9, "ff.f...J..\n..........\n.CCCC...y.\n.......yy.".replace("J", "2")).colle(25, 9, "y.y.y.y..F\ny.y.y.y..F\n..........\n.CC......3").colle(36, 9, ".CCCCCC...\n..c..c....\n..........\nJ........m")
            t.met("d", (20, 8), (30, 8), (43, 8)).met("B", (19, 13), (32, 13), (40, 13)).met("O", *[(x, 13) for x in (15, 16, 17, 21, 22, 26, 27, 28, 29, 34, 37, 38, 42, 43, 44)])
            t.met("o", *[(x, 0) for x in (13, 14, 18, 19, 26, 27, 32, 33, 38, 39, 43, 44)])
            for z in range(9, 33):                                    # aile courte : salle commune
                t.mettre(5, z, "."), t.mettre(8, z, ".")
            t.mur(1, 8, 12, 8).met("_", (6, 8), (7, 8)).met("d", (13, 7)) if False else t.met("_", (6, 8), (7, 8))
            t.colle(1, 9, "g.........pF")
            t.colle(1, 12, ".TT...TT.TT.\n.jj...jj.jj.\n............\n............\n.TT...TT.TT.\n.jj...jj.jj.\n............\n............\n.TT...jj.TT.\n.jj......jj.\n............\n............\n4..........1\n............\nuIQQu....CCC\n............\n............\n.F.xx...1...\n............\n............\n............".split("\n............\n............\n............")[0])
            t.met("D", (6, 33), (7, 33)).met("O", *[(0, z) for z in (11, 12, 15, 16, 19, 20, 23, 24)], *[(13, z) for z in (16, 17, 20, 21, 24, 25)]).met("D", (47, 6), (47, 7))
        n = b.etage(t.texte(), y, h, leg, bande="smooth_stone" if k else None, plafond="smooth_stone" if k == 5 else None, soub=1 if k == 0 else 0, casse=.13, planches=.04,
                    sols=[(1, 1, 5, 4, "d:carrelage_blanc", "d:carrelage_blanc")])
        N.append(n)
    X, Z = b.ox, b.oz
    cage(v, X + 7, 0, Z + 5, 5, "north", 2, entree=1, bloc="stone_brick_stairs", palier="smooth_stone")
    for k in range(1, 5):
        cage(v, X + 7, 4 * k + 1, Z + 5, 4, "north", 2, entree=2, bloc="stone_brick_stairs", palier="smooth_stone")
    for k in range(1, 6):
        b.tremie(N[k], sauf={(7, 3), (8, 3)})
    # façades : encadrements clairs en bandes verticales, corniche, auvent des boutiques
    for x, z in N[0]["coins"]:
        v.boite(X + x, 5, Z + z, X + x, 26, Z + z, "smooth_stone")
    for x in range(14, 48):
        for q in (1, 2):
            v.pose(X + x, 5, Z + 14 + q, "polished_deepslate_slab[type=bottom]")
    for x in range(5, 9):
        for q in (1, 2):
            v.pose(X + x, 5, Z + 34 + q, "polished_deepslate_slab[type=bottom]"), v.pose(X + x, 0, Z + 34 + q, CLAIR)
    b.corniche(N[5], 26, "stone_brick_stairs")
    b.terrasse(N[5], 26, "gravel", 1, mur="gray_terracotta")
    # accès au toit
    for y in range(22, 27):
        v.pose(X + 11 - 0, y, Z + 6, "ladder[facing=west]") if v.lire(X + 12, y, Z + 6) > 1 and False else None
    for x, z in ((20, 3), (34, 9), (4, 24)):
        v.boite(X + x, 27, Z + z, X + x + 1, 28, Z + z, "gray_terracotta"), v.boite(X + x, 29, Z + z, X + x + 1, 29, Z + z, "smooth_stone_slab[type=bottom]")
    b.user(1, 26, .05)
    b.fondations(N[0])
    b.lampes([(9, 7), (20, 6), (32, 7), (43, 6), (6, 14), (6, 22), (6, 29), (18, 10), (30, 10), (41, 10)], 4)
    for k in range(1, 6):
        b.lampes([(14, 6), (28, 7), (42, 6), (6, 12), (7, 25)], 4 * k + 4, eteintes=.6)
    d = o.get("degats", 0)
    if d:
        mur_ouvert(v, X + 30, 14, Z - 1, "north", 6, 4), plancher_effondre(v, X + 27, Z + 1, X + 30, Z + 4, 13, vers="east") if d > 1 else None
    if d > 2:
        trou_toit(v, X + 6, Z + 24, 4)
    eclairer(v, maxi=130)
    butin(v, (4, 6), 45)
    moins_t6(v, 0)
