"""Fort du désert (unique) : courtines de 4 d'épaisseur et chemin de ronde continu, quatre tours rondes, porterie, casernement, magasins, prison, donjon, poudrière à carte bleue."""
import math
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import _desert as D  # noqa: E402
from _desert import JARRE, JARRE_M, LAMPE, SABLE, Etage  # noqa: E402
from _degats import mur_ouvert, tas, trou_toit  # noqa: E402
from _salles import porte_a_carte, salle  # noqa: E402
from _desert import batiment  # noqa: E402

M = SABLE
PS, DAL = "d:pierre_sable", "d:pierre_sable_dalle[type=bottom]"
Z = ("mirage",)


def creneaux(v, cases, y, bas=1):
    """Parapet crénelé sur une suite de cases : `bas` rangs pleins, merlons de deux coiffés d'une dalle, un vide tous les trois."""
    for i, (x, z) in enumerate(cases):
        v.boite(x, y, z, x, y + bas - 1, z, M.mur)
        if i % 3 != 2:
            v.pose(x, y + bas, z, M.mur)
            v.pose(x, y + bas + 1, z, DAL)


def _tour(v, cx, cz, cotes, meubler):
    """Tour ronde d'angle (rayon 6,4) : planchers à 0, 4, 8 (chemin de ronde) et 12 (plate-forme). cotes : (vers la cour en x, en z) = +1 ou -1."""
    R, r = 6.4, 4.75
    for x in range(cx - 8, cx + 9):
        for z in range(cz - 8, cz + 9):
            d = math.hypot(x - cx, z - cz)
            if d <= 7.3:
                v.boite(x, -4, z, x, 0, z, PS)
            if R < d <= 7.3 and v.lire(x, 1, z) < 2:
                v.pose(x, 1, z, PS)
                a, b = cx - x, cz - z
                f = ("east" if a > 0 else "west") if abs(a) >= abs(b) else ("south" if b > 0 else "north")
                v.pose(x, 2, z, "d:pierre_sable_escalier[facing=%s,half=bottom]" % f)
            if d <= R:
                v.boite(x, 1, z, x, 2, z, PS if d > r else "air")
                v.boite(x, 3, z, x, 12, z, M.mur if d > r else "air")
                if d <= r:
                    v.pose(x, 0, z, "d:dallage_sable")
                    for y in (4, 8):
                        v.pose(x, y, z, "d:bois_palmier")
                    v.pose(x, 12, z, "d:dallage_sable")
                if d > R - 1.0:
                    v.pose(x, 13, z, M.mur)
                else:
                    v.vide(x, 13, z, x, 15, z)
    bord = [(x, z) for x in range(cx - 7, cx + 8) for z in range(cz - 7, cz + 8) if R - 1.0 < math.hypot(x - cx, z - cz) <= R]
    bord.sort(key=lambda p: math.atan2(p[1] - cz, p[0] - cx))
    for i, (x, z) in enumerate(bord):
        if i % 3 != 2:
            v.pose(x, 14, z, M.mur)
            v.pose(x, 15, z, DAL)
    # meurtrières des niveaux 4 et 8, tournées vers l'extérieur
    sx, sz = cotes
    for y in (6, 10):
        for a, b in ((-sx, 0), (0, -sz), (-sx * 0.72, -sz * 0.72)):
            for k in range(3, 8):
                v.pose(cx + int(round(a * k)), y, cz + int(round(b * k)), "air") if math.hypot(a * k, b * k) > r - 0.6 and math.hypot(a * k, b * k) < R + 0.8 else None
    # escaliers : aller-retour le long de deux cordes
    v.volee(cx - 2, 1, cz + 3, "east", 4, "d:bois_palmier_escalier", sous="d:bois_palmier")
    v.volee(cx + 2, 5, cz - 3, "west", 4, "d:bois_palmier_escalier", sous="d:bois_palmier")
    v.volee(cx - 2, 9, cz + 3, "east", 4, "d:bois_palmier_escalier", sous="d:bois_palmier")
    # porte vers la cour, deux passages vers le chemin de ronde
    zz = cz + sz * 2
    v.boite(cx + sx * 3, 1, zz, cx + sx * 7, 2, zz, "air")
    v.boite(cx + sx * 3, 0, zz, cx + sx * 7, 0, zz, "d:dallage_sable")
    v.porte(cx + sx * 6, 1, zz, "d:porte_cloutee_sombre", "east" if sx > 0 else "west")
    for a, b in ((sx, 0), (0, sz)):
        for k in range(4, 8):
            x, z = cx + a * k, cz + b * k
            v.vide(x, 9, z, x, 10, z)
            v.pose(x, 8, z, "d:dallage_sable")
    v.pose(cx, 3, cz, "d:lanterne_orientale[pose=plafond]"); v.pose(cx, 7, cz, "d:lanterne_orientale[pose=plafond]"); v.pose(cx, 11, cz, "d:lanterne_orientale[pose=plafond]")
    meubler(cx, cz)


@batiment("desert_fort", "militaire", (72, 34, 78), niveau=4, maxi=56, zones=Z, cave=9, variantes=1, unique=True,
          note="fort du désert : tours d'angle, chemin de ronde, porterie, casernement, magasins, prison, donjon, poudrière (salle à carte bleue)")
def desert_fort(v, alea, o):
    mur = M.mur
    # ------------------------------------------------------------------ courtines : socle en pierre taluté, enduit, chemin de ronde
    cour = "d:sable_tasse"
    v.boite(9, 0, 9, 62, 0, 62, cour)
    v.boite(9, 1, 9, 62, 14, 62, "air")
    for a, b, c, d in ((5, 5, 66, 8), (5, 63, 66, 66), (5, 5, 8, 66), (63, 5, 66, 66)):
        v.boite(a, -4, b, c, 2, d, PS)
        v.boite(a, 3, b, c, 7, d, mur)
        v.boite(a, 8, b, c, 8, d, "d:dallage_sable")
        v.vide(a, 9, b, c, 14, d)
    for k in range(5, 67):
        for x, z, f in ((k, 4, "south"), (k, 67, "north"), (4, k, "east"), (67, k, "west")):
            v.boite(x, -4, z, x, 1, z, PS)
            v.pose(x, 2, z, "d:pierre_sable_escalier[facing=%s,half=bottom]" % f)
    v.boite(5, 7, 5, 66, 7, 5, "d:pierre_sable_frise"); v.boite(5, 7, 66, 66, 7, 66, "d:pierre_sable_frise")
    v.boite(5, 7, 5, 5, 7, 66, "d:pierre_sable_frise"); v.boite(66, 7, 5, 66, 7, 66, "d:pierre_sable_frise")
    creneaux(v, [(x, 5) for x in range(13, 59)], 9); creneaux(v, [(x, 66) for x in range(13, 59)], 9)
    creneaux(v, [(5, z) for z in range(13, 59)], 9); creneaux(v, [(66, z) for z in range(13, 59)], 9)

    com = {"d": ("porte", "dark_oak_door"), "D": ("porte", "d:porte_cloutee_sombre"), "G": ("porte", "d:porte_grille"), "C": ("porte", "d:cellule_door"), "K": ("fen", "claustra", 1, 2), "M": ("fen", "claustra", 2, 1),
           "W": ("arc", "sable"), "A": ("arc2", "sable"), "P": ("bloc_mur", PS, 1, 3), "V": ("vide", 2), "L": LAMPE, "l": ("h", "c:ampoule_fil[lit=true]"), "J": JARRE, "j": JARRE_M,
           "R": ("b", "d:balustrade_bois"), "O": ("col", "stripped_spruce_log"), "Q": ("b", "d:tapis_berbere")}
    arc = lambda r: "P" if r % 3 == 0 else "A"  # noqa: E731
    haut = lambda r: "O" if r % 6 == 0 else "R"  # noqa: E731

    def aile(ouest, rdc, y):
        """Complète un plan de 9 de large par la courtine, le mur de façade et la galerie."""
        L = rdc.strip("\n").split("\n")
        if len(L) != 44 or any(len(q) != 10 for q in L):
            raise ValueError("aile : %d lignes, longueurs %s" % (len(L), [(k, q) for k, q in enumerate(L) if len(q) != 10]))
        out = []
        for r, q in enumerate(L):
            corps, porte = q[:9], q[9]
            g = "#" if r == 43 else (arc(r) if y == 0 else haut(r))
            s = "#" if r == 43 else ","
            out.append("#" + corps + porte + s + g if ouest else g + s + porte + corps + "#")
        return "\n".join(out)
    # ------------------------------------------------------------------ casernement (ouest)
    Etage(v, 8, 14, 0, 3, aile(True, """
##########
.........#
S.S.S.S.c#
.........M
....L....#
.........W
.........#
S.S.S.S.c#
.........M
f..t....c#
.........#
%%%%%%%%%#
1.1.1%7.7#
.....%...#
2..L.d..LM
2....%...W
3.3.3%..4#
.....%...#
%%%%%%%%%#
.........#
S.S.....c#
.........M
....X....#
.........W
.........#
S.S...S.c#
.........M
...s....c#
.........#
%%%%%%%%%#
b.L..u.v.#
.........M
a..e...L.W
..g....w.#
.........#
%%%%%%%%%#
h.h..x.xx#
.........M
..t..t...#
...L.....W
..t..t...#
.........M
y....z..k#
##########
""", 0), dict(com, **{
        "S": ("m", "lit_superpose_bois", "south"), "c": ("m", "casier_militaire", "west"), "f": ("c", "t4_cantine", "east"), "t": ("m", "table_cuisine", "south"), "s": ("m", "table_renversee", "south"),
        "1": ("m", "douche", "south"), "2": ("m", "lavabo_colonne", "east"), "3": ("m", "toilettes", "north"), "7": ("m", "machine_a_laver", "south"), "4": ("c", "t1_lave_linge", "north"), "X": ("b", "d:gravats[taille=grand]"),
        "a": ("m", "table_chevet", "east"), "b": ("m", "bureau_metal", "south"), "u": ("c", "t3_casier_police", "south"),
        "v": ("m", "classeur_metal", "south"), "e": ("m", "chaise_bureau_renversee", "south"), "g": ("m", "lit_defait", "east"), "w": ("c", "t4_cantine_ouverte", "west"),
        "h": ("m", "banc_eglise", "south"), "x": ("m", "comptoir_accueil", "south"), "y": ("m", "cartons_archives", "north"), "z": ("m", "chaise_bois_renversee", "south"), "k": ("c", "t1_frigo_boissons", "north"),
    }), mur=mur, cloison="d:enduit_blanc", sols=("d:carreaux_terre_cuite", "d:dallage_sable"), plafond="d:bois_palmier")
    Etage(v, 8, 14, 4, 3, aile(True, """
##########
.........#
S.S.S.S.c#
.........M
....L....#
.........W
.........#
S.S.S.S.c#
.........M
...t....f#
.........#
%%%%%%%%%#
p.p..q...#
.........M
...t...L.#
r........W
..i.i..o.#
%%%%%%%%%#
%%%%%%%%%#
T.....m.n#
.........M
.c.c.c.c.#
....L....#
.c.c.c.c.W
.........M
.c.c.c.c.#
.........#
j...e...J#
%%%%%%%%%#
%%%%%%%%%#
b.L..u.v.#
.........M
..g......W
....w....#
.........#
%%%%%%%%%#
........4#
1.2.1.2..M
....L....#
.........W
1.2.1.2.3#
.........M
.........#
##########
""", 4), dict(com, **{
        "S": ("m", "lit_superpose_bois", "south"), "c": ("m", "casier_militaire", "west"), "t": ("m", "table_cuisine", "south"), "f": ("c", "t4_sac_marin", "west"),
        "p": ("m", "etagere_archives", "south"), "q": ("c", "t4_paquetage", "south"), "r": ("c", "t4_caisse_rangers", "east"), "i": ("m", "portant_vetements", "north"), "o": ("c", "t4_gilets_pare_balles", "north"),
        "T": ("m", "tableau_blanc", "south"), "m": ("m", "pupitre_ecole", "south"), "n": ("m", "etagere_archives_vide", "west"), "e": ("c", "t1_cartons_ecrases", "north"),
        "b": ("m", "bureau_travail", "south"), "u": ("m", "classeur_ouvert", "south"), "v": ("c", "t3_valise_scientifique", "south"), "g": ("m", "lit_double", "east"), "w": ("m", "chaise_bureau", "north"),
        "1": ("m", "lit_hopital", "south"), "2": ("m", "pied_perfusion", "south"), "4": ("c", "soins2_loot_medical_3", "west"), "3": ("m", "armoire_pharmacie", "west"),
    } | {"c": ("m", "casier_militaire", "west")}), mur=mur, cloison="d:enduit_blanc", sols=("d:bois_palmier", "d:bois_palmier"), plafond="d:bois_palmier")
    # ------------------------------------------------------------------ magasins, atelier, armurerie, prison (est)
    Etage(v, 51, 14, 0, 3, aile(False, """
##########
=.a.+.b..#
.........M
...&.....#
=.<..a.a.#
.}.>..}.}#
....L....W
....&....#
..(..)..f#
.........M
g.hh...i.#
%%%%%%%%%#
k.l..m..n#
.........M
.........#
.........V
...L.....V
.........V
o........#
.........M
p.q...r..#
%%%%%%%%%#
s.t.t..u.#
.........M
....L...v#
.........G
w..x.....#
.........#
y.....z.{#
%%%%%%%%%#
2....%..1#
.....C...#
..3..%%%%M
.....%..1#
..L..C...W
.....%%%%#
4....%..1#
.....C...M
.....%%%%#
.....%..1#
..5..C...M
7....%...#
8.6..%...#
##########
""", 0), dict(com, **{
        "a": ("m", "etagere_militaire", "south"), "b": ("m", "etagere_archives_vide", "south"), "=": ("c", "t4_etagere_militaire", "south"), "+": ("c", "munitions4_etagere_militaire", "south"), "<": ("c", "t4_etagere_militaire_penchee", "south"), ">": ("c", "t4_etagere_militaire", "north"), "}": ("m", "etagere_militaire", "north"),
        "(": ("c", "munitions4_etagere_militaire_tombee", "south"), ")": ("c", "t4_caisses_militaires_renversees", "south"), "&": ("m", "papiers_au_sol", "south"), "f": ("c", "t4_rations", "west"),
        "g": ("c", "t4_caisse_conserves", "north"), "h": ("b", "barrel[facing=up]"), "i": ("c", "t2_sacs_grain", "north"),
        "k": ("c", "t2_etabli", "south"), "l": ("m", "etagere_atelier", "south"), "m": ("m", "etagere_atelier_penchee", "south"), "n": ("c", "t2_servante", "west"), "o": ("m", "touret_cable", "east"),
        "p": ("c", "t3_jerricans_essence", "north"), "q": ("c", "t1_pneus", "north"), "r": ("m", "moteur_diesel", "north"),
        "s": ("c", "t4_table_armurier", "south"), "t": ("m", "ratelier_vide", "south"), "u": ("m", "casier_militaire", "south"), "v": ("c", "t4_ratelier_campagne", "west"), "w": ("m", "ratelier_vide", "south"), "{": ("m", "ratelier_vide", "north"),
        "x": ("m", "table_cuisine", "south"), "y": ("c", "t4_caisses_munitions", "north"), "z": ("c", "munitions3_loot_munitions_4", "north"),
        "1": lambda v, x, y, z: [v.pose(x, y + 1, z + k, "d:lit_prison[facing=west,cote=%s]" % c) for k, c in enumerate(("gauche", "droite"))],
        "2": ("m", "bureau_metal", "south"), "3": ("m", "chaise_bois_renversee", "south"), "4": ("m", "classeur_metal", "east"),
        "5": ("m", "table_renversee", "south"), "6": ("c", "t3_loot_police_1", "north"), "7": ("c", "t3_caisse_police", "east"), "8": ("m", "casier_militaire", "east"),
    }), mur=mur, cloison="d:enduit_blanc", sols=("d:dallage_sable", "d:dallage_sable"), plafond="d:bois_palmier")
    Etage(v, 51, 14, 4, 3, aile(False, """
##########
........c#
S.S.S.S..M
....L....#
S.S.S.S.c#
.........W
f..t....c#
.........M
S.S.S....#
.........#
S.S.S...g#
%%%%%%%%%#
a..a...b.#
.........M
...e.....#
....L....W
h........#
.........M
i.k...m.n#
.........#
%%%%%%%%%#
%%%%%%%%%#
p.L.q..rs#
.........M
.........#
....QQQ..W
t..u.....M
.......w.#
%%%%%%%%%#
%%%%%%%%%#
1....2...#
.........M
..3.3....#
....L....W
..3.3....#
.........M
4.......5#
%%%%%%%%%#
6.6.6.77.#
.........M
....8....W
.........#
9..<.<..0#
##########
""", 4), dict(com, **{
        "S": ("m", "lit_superpose_bois", "south"), "c": ("m", "casier_militaire", "west"), "t": ("m", "table_cuisine", "south"), "f": ("c", "t4_cantine", "east"), "g": ("c", "t4_sac_a_dos", "west"),
        "a": ("m", "console_radar", "south"), "b": ("c", "t4_caisse_radio", "south"), "e": ("m", "table_tactique", "south"), "h": ("c", "t4_poste_radio", "east"), "i": ("b", "d:radio_militaire[facing=north]"),
        "k": ("m", "classeur_tombe", "south"), "m": ("m", "bureau_renverse", "north"), "n": ("m", "baie_serveurs_eteinte", "west"),
        "p": ("m", "armoire_chambre", "south"), "q": ("m", "bureau_chambre", "south"), "r": ("c", "t4_cantine_officier", "south"), "s": ("m", "bibliotheque", "west"), "u": ("m", "lit_double", "west"), "w": ("m", "fauteuil_use", "north"),
        "1": ("m", "bureau_travail", "south"), "2": ("m", "classeur_metal", "south"), "3": ("m", "etagere_archives", "south"), "4": ("m", "cartons_eventres", "north"), "5": ("m", "classeur_tombe", "south") if False else ("m", "cartons_archives", "north"),
        "6": ("m", "etagere_archives_vide", "south"), "<": ("m", "etagere_archives_vide", "north"), "7": ("b", "hay_block"), "8": ("m", "table_renversee", "south"), "9": ("c", "t2_sacs_grain", "north"), "0": ("m", "sacs_sable", "north"),
    }), mur=mur, cloison="d:enduit_blanc", sols=("d:bois_palmier", "d:bois_palmier"), plafond="d:bois_palmier")
    # terrasses au-dessus des deux ailes, garde-corps sur la cour
    for x0, x1, b in ((8, 20, 20), (51, 63, 51)):
        v.boite(x0, 8, 14, x1, 8, 57, "d:dallage_sable")
        for z in range(14, 58):
            v.pose(b, 9, z, M.muret)
    for x0, x1 in ((9, 20), (51, 62)):
        for z in (14, 57):
            v.boite(x0, 9, z, x1, 9, z, M.muret)
    # escaliers de maçonnerie dans la cour : galerie haute, puis terrasse
    for x0, xg in ((21, 20), (49, 51)):
        v.volee(x0, 1, 37, "north", 4, M.esc, largeur=2, sous=PS)
        v.boite(x0, 1, 31, x0 + 1, 4, 33, PS)
        v.volee(x0, 5, 30, "north", 4, M.esc, largeur=2, sous=PS)
        v.boite(x0, 1, 27, x0 + 1, 4, 30, PS)
        v.boite(x0, 1, 25, x0 + 1, 8, 26, PS)
        v.vide(x0, 5, 31, x0 + 1, 7, 33); v.vide(x0, 9, 25, x0 + 1, 11, 26)
        v.vide(xg, 5, 31, xg, 7, 33); v.vide(xg, 9, 25, xg, 9, 26)
        cote = x0 + 1 if x0 == 21 else x0
        for z in range(25, 27):
            v.pose(cote + (1 if x0 == 21 else -1), 8, z, "air")
    return _suite(v, alea, o, com)


def _suite(v, alea, o, com):
    mur = M.mur
    com = dict(com)
    # ------------------------------------------------------------------ bâtiment du commandement (nord) et donjon
    Etage(v, 22, 8, 0, 3, """
############################
#1232435.%........%aa..b..c#
#........%........%........#
#........%........%..$.....#
#..t..t..d........d..e...f.#
#...L....%...L....%....L...#
#........%........%g......h#
#%%%VV%%%%........%%%%d%%%%#
#........%........%i.j.k...#
#..t..t..%........%........#
#..t..t..d........d...l....#
#...L....%...L....%m...L..n#
###MM##MM####DD####MM##MM###
,,,L,,,,,,,L,,,,,L,,,,,,,L,,
PAAPAAPAAPAAPAAPAAPAAPAAPAAP
""", dict(com, **{
        "1": ("c", "t2_congelateur_coffre", "south") if False else ("m", "refrigerateur_ouvert", "south"), "2": ("m", "cuisine_meuble_bas", "south"), "3": ("m", "cuisine_evier", "south"), "4": ("c", "t4_norvegiens_cuisine", "south"),
        "5": ("m", "etagere_poteries", "south"), "t": ("m", "table_cuisine", "south"), "a": ("m", "bibliotheque", "south"), "b": ("m", "carte_murale" if D.connu("carte_murale") else "tableau_liege", "south"),
        "c": ("c", "t3_armoire_fusils", "south"), "$": ("m", "chaise_bureau", "south"), "e": ("m", "bureau_travail", "north"), "f": ("m", "fauteuil_use", "west"), "g": ("c", "t4_porte_cartes", "north"), "h": ("m", "plante_morte", "north"),
        "i": ("m", "etagere_archives", "south"), "j": ("m", "etagere_archives_vide", "south") if False else ("m", "classeur_metal", "south"), "k": ("m", "etagere_archives_vide", "south"), "l": ("m", "bureau_renverse", "south"),
        "m": ("m", "classeur_ouvert", "north"), "n": ("m", "cartons_eventres", "north"),
    }), mur=mur, cloison="d:enduit_blanc", sols=("d:carreaux_terre_cuite", "d:dallage_sable"), plafond="d:bois_palmier")
    Etage(v, 22, 8, 4, 3, """
############################
#a.a.a..c%........%b....(.h#
#........%........%..l.....#
#...L....%...L....%....L...#
#........D........D.QQ.....#
#a.a.a..c%........%.QQ...rs#
#........%........%%%%%d%%%#
#%%%%%%%%%........%1..2..3.#
#k.k...m.%........%........#
#...tt...%........%4..L..5.#
#...L....D........D........#
#n......g%..q.....%6.....7.#
###MM##MM####DD####MM##MM###
~~~~~~~~~~~~~~~~~~~~~~~~~~~~
RRRRRRRRRRRRRRRRRRRRRRRRRRRR
""", dict(com, **{
        "a": ("m", "table_chevet", "south"), "c": ("m", "casier_militaire", "south"), "b": ("m", "table_chevet", "south"), "(": ("c", "t2_armoire", "south"), "l": ("m", "lit_double", "south"), "h": ("m", "armoire_forte", "west") if D.connu("armoire_forte") else ("m", "bibliotheque", "west"),
        "r": ("m", "bureau_chambre", "north"), "s": ("m", "fauteuil_use", "west"), "1": ("m", "baignoire", "south"), "2": ("m", "lavabo_colonne", "south"), "3": ("m", "toilettes", "south"), "4": ("m", "machine_a_laver", "east"),
        "5": ("c", "t1_panier_linge", "west"), "6": ("m", "douche", "east"), "7": ("m", "porte_serviettes", "west"), "k": ("m", "etagere_archives", "south"), "m": ("m", "console_radar", "south"), "t": ("m", "table_tactique", "south") if False else ("m", "tabouret_bar", "south"),
        "n": ("c", "t4_cantine_officier", "north"), "g": ("m", "classeur_ouvert", "north"), "q": ("m", "table_tactique", "south"),
    }), mur=mur, cloison="d:enduit_blanc", sols=("d:bois_palmier",), dehors="d:carreaux_terre_cuite", plafond="d:bois_palmier")
    # terrasse du commandement, donjon de 10 x 10 au milieu
    v.boite(22, 8, 8, 49, 8, 20, "d:dallage_sable")
    for x in list(range(22, 31)) + list(range(41, 50)):
        v.pose(x, 9, 20, M.muret)
    for z in range(9, 21):
        v.pose(22, 9, z, M.muret); v.pose(49, 9, z, M.muret)
    for y, h in ((8, 3), (12, 3), (16, 3)):
        Etage(v, 31, 11, y, h, """
##########
#........#
#........#
K........K
D........D
#...L....#
K........K
K........K
#........#
###K##K###
""" if y == 8 else """
###K##K###
#........#
#........#
K........K
K........K
#...L....#
K........K
K........K
#........#
###K##K###
""" if y == 12 else """
#MM#MM#MM#
M........M
M........M
#........#
M...L....M
M........M
#........#
M........M
M........M
#MM#MM#MM#
""", com, mur=mur, sols=("d:bois_palmier",), plafond="d:bois_palmier")
    v.boite(30, 20, 10, 41, 20, 21, PS)
    v.boite(31, 20, 11, 40, 20, 20, "d:dallage_sable")
    anneau = [(x, 10) for x in range(30, 42)] + [(41, z) for z in range(11, 22)] + [(x, 21) for x in range(40, 29, -1)] + [(30, z) for z in range(20, 10, -1)]
    creneaux(v, anneau, 21)
    for x, z in ((31, 10), (33, 10), (35, 10), (37, 10), (39, 10)):                   # mâchicoulis : consoles sous la plate-forme
        for a, b, f in ((x, 10, "south"), (x + 1, 21, "north")):
            v.pose(a, 19, b, "d:pierre_sable_escalier[facing=%s,half=top]" % f)
        for a, b, f in ((30, x - 20, "east"), (41, x - 19, "west")):
            v.pose(a, 19, b, "d:pierre_sable_escalier[facing=%s,half=top]" % f)
    for y in (12, 16):
        D.bande(v, 31, 11, 40, 20, y, M, "d:pierre_sable_frise")
    v.volee(39, 1, 16, "north", 4, M.esc, sous=PS)
    v.volee(32, 5, 13, "south", 4, "d:bois_palmier_escalier", sous="d:bois_palmier")
    v.volee(39, 9, 16, "north", 4, "d:bois_palmier_escalier", sous="d:bois_palmier")
    v.volee(32, 13, 13, "south", 4, "d:bois_palmier_escalier", sous="d:bois_palmier")
    v.volee(39, 17, 16, "north", 4, "d:bois_palmier_escalier", sous="d:bois_palmier")
    for x, y, z, n, f in ((35, 9, 12, "etagere_archives_vide", "south"), (34, 9, 18, "table_cuisine", "south"), (34, 13, 12, "console_radar", "south"), (36, 13, 18, "bureau_metal", "north"), (34, 17, 18, "table_tactique", "north")):
        v.meuble(x, y, z, n, f)
    v.conteneur(37, 9, 12, "t4_caisse_grenades", "south"); v.conteneur(36, 13, 12, "t4_poste_radio", "south"); v.conteneur(38, 17, 19, "t4_caisse_fumigenes", "north")
    v.pose(36, 21, 15, "u:drapeau_armee[facing=south]"); v.pose(33, 21, 19, "d:projecteur[facing=south,pose=sol]"); v.pose(38, 21, 19, "d:projecteur[facing=south,pose=sol]")
    v.meuble(33, 21, 12, "antenne_mobile", "south")
    for a in ("t4_sacs_sable",):
        v.conteneur(35, 21, 20, a, "north")
    D.tapis(v, 35, 13, 37, 17, 1, "berbere")                                          # hall du commandement
    v.meuble(33, 1, 14, "comptoir_accueil", "east"); v.meuble(33, 1, 15, "comptoir_accueil", "east"); v.meuble(32, 1, 16, "classeur_tombe", "south"); v.meuble(35, 1, 9, "banc_eglise", "south")
    v.pose(32, 2, 16, "d:carte_murale_tactique[facing=east]"); v.meuble(37, 1, 18, "chaise_bois_renversee", "north"); v.pose(39, 1, 18, "d:jarre[taille=grand]")
    v.meuble(33, 5, 18, "bibliotheque", "north"); v.meuble(36, 5, 18, "canape_use", "north"); D.tapis(v, 35, 15, 36, 17, 5, "kilim")
    # ------------------------------------------------------------------ poudrière : escalier sous le hall, antichambre, porte à carte bleue
    v.boite(12, -7, 6, 40, -1, 16, PS)
    v.vide(31, -4, 9, 34, -2, 11)
    v.vide(26, -4, 8, 30, -2, 12)
    v.vide(13, -4, 7, 24, -2, 15)
    v.boite(13, -5, 7, 24, -5, 15, "d:dallage_sable"); v.boite(26, -5, 8, 34, -5, 12, "d:dallage_sable")
    v.volee(35, -4, 9, "east", 5, M.esc, largeur=2, sous=PS)
    for x in (35, 36, 37, 38):
        v.vide(x, -4 + (x - 35) + 1, 9, x, 1, 10)
    v.vide(35, 0, 9, 38, 3, 10)
    v.boite(34, 0, 9, 34, 0, 10, "d:dallage_sable")
    for x in range(35, 39):
        v.pose(x, 1, 11, M.muret)
    v.pose(39, 0, 9, "d:dallage_sable"); v.pose(39, 0, 10, "d:dallage_sable")
    porte_a_carte(v, 25, -4, 10, "water_door", "east")
    for x in (16, 20):                                                                # doubleaux de la voûte, tonneaux, caisses
        v.boite(x, -4, 7, x, -2, 7, PS); v.boite(x, -4, 15, x, -2, 15, PS)
        for z, f in ((8, "north"), (14, "south")):
            v.pose(x, -2, z, "d:pierre_sable_escalier[facing=%s,half=top]" % f)
    v.conteneur(13, -4, 13, "t4_caisse_fusils", "east"); v.conteneur(17, -4, 7, "t5_armoire_armes", "south"); v.conteneur(18, -4, 7, "t4_caisse_munitions_bois", "south"); v.conteneur(21, -4, 7, "t5_caisse_munitions_lourdes", "south")
    v.conteneur(23, -4, 7, "t4_caisse_explosifs", "south"); v.conteneur(15, -4, 15, "t4_caisse_obus", "north"); v.conteneur(18, -4, 15, "t5_caisse_optiques", "north"); v.conteneur(22, -4, 15, "t4_ratelier_campagne", "north")
    v.conteneur(15, -4, 8, "munitions4_loot_munitions_6", "east"); v.conteneur(24, -4, 14, "t4_caisse_medicale", "west")
    for x, z in ((15, 7), (13, 15), (19, 15)):
        if v.libre(x, -4, z):
            v.pose(x, -4, z, "barrel[facing=up]")
    for x, z, n, f in ((15, 10, "etagere_militaire", "north"), (18, 10, "etagere_militaire", "north"), (14, 11, "etagere_militaire", "south"), (17, 11, "etagere_militaire_penchee", "south"),
                       (21, 12, "etagere_militaire_tombee", "south"), (18, 14, "caisses_militaires_renversees", "south"), (16, 13, "papiers_au_sol", "south"), (21, 9, "caisses_militaires_renversees", "south"), (23, 15, "sacs_sable", "north")):
        v.meuble(x, -4, z, n, f)
    v.pose(18, -2, 11, "d:lampe_urgence"); v.pose(22, -2, 11, "d:lampe_urgence"); v.pose(28, -2, 10, "d:lampe_urgence")
    v.meuble(29, -4, 8, "table_renversee", "south"); v.pose(26, -4, 8, "d:gravats[taille=petit]")
    salle(v, "Poudrière du fort", (13, -4, 7, 24, -2, 15))
    # ------------------------------------------------------------------ porterie (sud)
    v.boite(27, -4, 58, 44, 13, 70, mur)
    v.boite(27, -4, 58, 44, 2, 70, PS)
    for x in (27, 44):
        v.boite(x, 3, 58, x, 13, 70, mur)
    v.boite(33, 0, 58, 38, 0, 70, "d:dallage_sable")
    v.vide(33, 1, 58, 38, 6, 70)
    for z in range(58, 71):
        for x, f in ((33, "west"), (38, "east")):
            v.pose(x, 6, z, "d:pierre_sable_escalier[facing=%s,half=top]" % f)
    for z in (58, 70):
        for x in (32, 39):
            v.boite(x, 0, z, x, 6, z, PS)
        v.boite(33, 7, z, 38, 7, z, PS)
    v.boite(32, 8, 70, 39, 8, 70, "d:pierre_sable_frise")
    for x0, porte_x, f in ((28, 32, "east"), (40, 39, "west")):                       # corps de garde de chaque côté
        v.boite(x0, 0, 59, x0 + 3, 0, 68, "d:dallage_sable")
        v.vide(x0, 1, 59, x0 + 3, 4, 68)
        v.boite(x0, 5, 59, x0 + 3, 5, 68, "d:bois_palmier")
        v.vide(porte_x, 1, 61, porte_x, 2, 61)
        v.porte(porte_x, 1, 61, "d:porte_cloutee_sombre", f)
        v.pose(porte_x, 3, 66, "iron_bars"); v.pose(porte_x, 2, 66, "iron_bars")
        v.pose(x0 + 1, 4, 64, "d:lanterne_orientale[pose=plafond]")
    v.boite(28, 8, 59, 43, 8, 69, "d:bois_palmier")
    v.vide(28, 9, 59, 43, 12, 69)
    v.boite(28, 13, 59, 43, 13, 69, "d:bois_palmier")
    v.volee(28, 1, 68, "north", 8, M.esc, sous=PS)                                    # escalier ouest, jusqu'au chemin de ronde
    v.boite(29, 9, 61, 29, 9, 68, M.muret)
    for x in (27, 44):
        v.vide(x, 9, 64, x, 10, 65)
        v.boite(x, 8, 64, x, 8, 65, "d:dallage_sable")
    v.meuble(42, 1, 60, "lit_superpose_bois", "south"); v.meuble(42, 1, 64, "lit_superpose_bois", "south"); v.conteneur(43, 1, 68, "t3_boucliers", "north")
    v.meuble(41, 1, 66, "table_cuisine", "south") if v.libre(41, 1, 66) else None
    v.conteneur(30, 1, 59, "t4_caisses_munitions", "south"); v.meuble(31, 1, 68, "ratelier_vide", "north")
    v.pose(33, 9, 67, "d:treuil_cable[facing=north]"); v.pose(38, 9, 67, "d:treuil_cable[facing=north]")
    v.meuble(35, 9, 60, "table_tactique", "south"); v.conteneur(41, 9, 60, "t4_lit_picot", "south"); v.meuble(38, 9, 60, "chaise_bois_renversee", "south")
    v.pose(35, 12, 64, "d:lanterne_orientale[pose=plafond]")
    for x in (30, 32, 35, 36, 39, 41):                                                # meurtrières de la chambre haute
        D.fenetre(v, x, 10, 70, "south", "claustra", 1)
        v.pose(x, 10, 69, "air")
        D.fenetre(v, x, 10, 58, "north", "claustra", 1)
    for x in (33, 35, 37):                                                            # assommoirs au-dessus du passage
        v.pose(x, 8, 65, "iron_trapdoor[half=top,open=false]")
        v.pose(x, 7, 65, "air")
    v.boite(26, 14, 57, 45, 14, 71, PS)
    v.boite(27, 14, 58, 44, 14, 70, "d:dallage_sable")
    creneaux(v, [(x, 57) for x in range(26, 46)] + [(45, z) for z in range(58, 72)] + [(x, 71) for x in range(44, 25, -1)] + [(26, z) for z in range(70, 57, -1)], 15)
    v.volee(43, 9, 59, "south", 6, "d:bois_palmier_escalier", sous="d:bois_palmier")
    v.vide(43, 13, 62, 43, 17, 65); v.vide(43, 14, 65, 43, 17, 66)
    for x in range(27, 45, 2):
        v.pose(x, 13, 71, "d:pierre_sable_escalier[facing=north,half=top]"); v.pose(x, 13, 57, "d:pierre_sable_escalier[facing=south,half=top]")
    v.boite(33, 5, 68, 38, 7, 68, "iron_bars")                                        # herse à moitié relevée, un vantail debout, l'autre par terre
    v.boite(33, 1, 64, 33, 5, 67, "dark_oak_planks")
    v.boite(35, 1, 61, 37, 1, 65, "dark_oak_slab[type=bottom]")
    v.pose(36, 1, 62, "air"); v.pose(35, 1, 65, "air")
    # escaliers des remparts contre la courtine sud
    v.volee(22, 1, 61, "west", 8, M.esc, largeur=1, sous=PS)
    v.volee(22, 1, 62, "west", 8, M.esc, largeur=1, sous=PS)
    v.volee(49, 1, 61, "east", 8, M.esc, largeur=1, sous=PS)
    v.volee(49, 1, 62, "east", 8, M.esc, largeur=1, sous=PS)
    v.boite(13, 1, 61, 14, 8, 62, PS); v.boite(57, 1, 61, 58, 8, 62, PS)
    # ------------------------------------------------------------------ tours d'angle
    def nw(cx, cz):
        v.conteneur(cx - 3, 1, cz, "t4_bobine_cable", "east"); v.meuble(cx - 1, 1, cz - 4, "etagere_archives_vide", "south"); v.meuble(cx, 9, cz + 1, "table_tactique", "south"); v.meuble(cx + 3, 5, cz + 1, "touret_cable", "west")

    def ne(cx, cz):
        for x, z in ((cx - 1, cz - 4), (cx, cz - 4), (cx + 1, cz - 4), (cx + 3, cz - 2)):
            v.pose(x, 1, z, "barrel[facing=up]")
        v.conteneur(cx + 3, 1, cz, "t4_caisse_filet", "west"); v.conteneur(cx + 3, 9, cz + 1, "t4_caisse_claymore", "west")

    def so(cx, cz):
        v.meuble(cx - 1, 1, cz - 3, "lit_simple", "south"); v.conteneur(cx + 2, 1, cz - 3, "t3_caisse_preuves", "south"); v.meuble(cx - 3, 5, cz + 1, "casier_militaire", "east"); v.conteneur(cx + 3, 9, cz + 1, "t3_sac_carabine", "west")

    def se(cx, cz):
        v.conteneur(cx - 1, 1, cz - 4, "t2_tonneau", "south"); v.meuble(cx + 3, 5, cz, "etagere_poteries", "west"); v.conteneur(cx + 3, 9, cz + 1, "t4_sac_eau", "west")
    _tour(v, 7, 7, (1, 1), nw); _tour(v, 64, 7, (-1, 1), ne); _tour(v, 7, 64, (1, -1), so); _tour(v, 64, 64, (-1, -1), se)
    # ------------------------------------------------------------------ cour : puits, place d'armes, mât, sacs de sable, camion, tente
    v.boite(21, 0, 23, 50, 0, 23, "d:dallage_sable")
    v.boite(34, 0, 23, 37, 0, 57, "d:dallage_sable")
    v.boite(23, 0, 42, 48, 0, 44, "d:dallage_sable")
    D.puits(v, 29, 0, 47, SABLE, 4)
    v.boite(34, 0, 32, 37, 1, 35, PS); v.murs(33, 1, 31, 38, 1, 36, "d:pierre_sable_dalle[type=bottom]"); v.boite(35, 2, 33, 36, 2, 34, "d:pierre_sable_dalle[type=bottom]")
    v.pose(35, 2, 33, "u:drapeau_armee[facing=south]")
    for x, z, f in ((30, 27, "south"), (31, 27, "south"), (32, 27, "south"), (40, 27, "south"), (41, 27, "south"), (31, 54, "north"), (32, 54, "north"), (39, 54, "north"), (40, 54, "north"), (41, 54, "north")):
        v.meuble(x, 1, z, "sacs_sable", f)
    v.conteneur(41, 1, 50, "vehicules_camionnette_verte", "south")
    v.conteneur(45, 1, 44, "t4_futs", "south"); v.conteneur(26, 1, 40, "t4_caisse_filet", "east")
    v.pose(38, 1, 40, "u:herisson[facing=south]"); v.pose(30, 1, 39, "u:herisson[facing=east]")
    for x in (24, 27):                                                                # abri de toile contre l'aile ouest
        for z in (50, 55):
            v.boite(x, 1, z, x, 3, z, "dark_oak_fence")
    v.boite(23, 4, 49, 28, 4, 56, "d:bache_kaki")
    v.meuble(25, 1, 52, "table_tactique", "south"); v.meuble(26, 1, 54, "table_cuisine", "south"); v.conteneur(24, 1, 53, "t4_lit_picot", "east")
    v.boite(23, 5, 49, 28, 7, 56, "")
    # brèche dans la courtine nord, entre le commandement et la tour nord-est
    mur_ouvert(v, 54, 1, 5, "north", 6, 7, 4, matiere="d:enduit_sable")
    tas(v, 54, 1, 11, 3, 2, "d:enduit_sable")
    # abords : rampe pavée, chevaux de frise, char détruit
    v.boite(32, 0, 71, 39, 0, 77, "d:dallage_sable")
    for x in (31, 40):
        v.boite(x, -2, 72, x, 1, 77, PS); v.boite(x, 2, 72, x, 2, 77, DAL)
    v.pose(34, 1, 74, "u:herisson[facing=south]"); v.pose(38, 1, 75, "u:herisson[facing=east]")
    v.conteneur(50, 1, 73, "vehicules_char_t_34_detruit", "east")
    for x in (31, 40):
        v.pose(x, 5, 71, "air")
        v.pose(x, 5, 71, "d:lanterne_orientale_murale[facing=south]")
    D.user(v, 4, 3, 4, 67, 20, 71, M, 0.07)
    v.entree(35, 77); v.entree(36, 77)
    v.entree(54, 2, "north", principale=False)
    return v
