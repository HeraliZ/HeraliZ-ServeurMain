"""Bunker des Bois : poste de commandement de la guerre froide sous une colline boisée.

Trois niveaux (planchers à -4, -10, -16) : A accès et défense, B commandement (serveurs, archives, bureaux, transmissions), C vie et technique ; salle de
commandement sur B et C. Trois descentes : grand escalier (sud), escalier nord-ouest, monte-charge nord-est (échelle). On entre par l'écluse ronde (carte) ; la
galerie de secours part du niveau C et sort au nord de la colline par une bouche à 3 blocs du sol : on en saute, on n'y remonte pas.
L'histoire : l'alerte, les portes fermées sur ceux qui arrivaient trop tard, puis la garnison qui se barricade contre ce qui était déjà dedans."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import blocs as B  # noqa: E402
from registre import batiment  # noqa: E402
from _bunker import (Salle, passage, porte, cadre, garde, lit_superpose, ligne, bruit, butte, couloirs, escalier_droit, objet)  # noqa: E402
from _salles import porte_bunker  # noqa: E402

A, BB, C = -4, -10, -16                      # planchers des trois niveaux
BETON, BRUT, TACHE = "d:beton_banche", "c:beton_bunker", "c:beton_tache"
RAYURES, LARME = "magenta_concrete", "d:tole_larmee"
CARREAU = dict(mur="white_terracotta", bas="white_terracotta", sol="white_wool", plafond="light_gray_wool")
SOIN = dict(mur="quartz_bricks", bas="d:mur_prison_bas", sol="light_gray_concrete", plafond="light_gray_wool")
TECHNIQUE = dict(mur=BRUT, bas=None, sol="smooth_stone", plafond=BRUT)
BUREAU = dict(mur="c:enduit_creme", bas="c:lambris", sol="c:parquet_use", plafond="light_gray_wool")
MARCHE = "polished_deepslate_stairs"


@batiment("bunker_bois", "bunker", (100, 24, 154), niveau=5, zones=("bunker_bois",), cave=18, unique=True, variantes=1,
          note="bunker de commandement sous sa colline ; entrée au sud ; sortie de secours au nord (on en sort, on n'y entre pas)")
def bunker_bois(v, alea, o):
    v.boite(16, -17, 40, 83, 2, 105, BETON)              # la masse : tout est creusé dedans
    v.boite(16, -4, 106, 83, 2, 112, BETON)
    S = {}
    gros_oeuvre(v, S)
    if not o.get("vide"):
        for m in MEUBLES:
            m(v, S)
    colline(v, alea)
    v.notes["sol"] = "enterre"


# ================================================================================================ gros œuvre
def gros_oeuvre(v, S):
    # ---------------------------------------------------------------- couloirs
    S["ca"] = couloirs(v, A, [(33, 42, 35, 96), (64, 42, 66, 96), (33, 55, 66, 57)], nom="Couloir A")
    S["cb"] = couloirs(v, BB, [(33, 42, 35, 86), (64, 42, 66, 86), (33, 55, 66, 57), (33, 84, 66, 86)], nom="Couloir B")
    S["cc"] = couloirs(v, C, [(33, 42, 35, 86), (64, 42, 66, 86), (33, 55, 66, 57), (33, 84, 66, 86)], nom="Couloir C")

    # ---------------------------------------------------------------- niveau A : accès et défense
    S["hall"] = Salle(v, 40, 80, 59, 99, A, 5, mur=BETON, bas="d:mur_prison_bas", sol="smooth_stone", plafond=BETON, nom="Hall d'accueil")
    S["sas"] = Salle(v, 43, 102, 56, 110, A, 5, mur=BETON, bas="c:blindage", sol="d:beton_piste", plafond=BETON, nom="Sas")
    S["garde"] = Salle(v, 59, 101, 68, 110, A, 4, nom="Poste de garde")
    S["deshabillage"] = Salle(v, 31, 99, 40, 108, A, 4, **CARREAU, nom="Contrôle et déshabillage")
    S["douches"] = Salle(v, 20, 99, 28, 108, A, 3, **CARREAU, nom="Douches de décontamination")
    S["habillage"] = Salle(v, 18, 87, 30, 96, A, 4, nom="Vestiaire propre")
    S["soins"] = Salle(v, 18, 75, 30, 84, A, 4, **SOIN, nom="Salle de soins")
    S["infirmerie"] = Salle(v, 18, 60, 30, 72, A, 4, **SOIN, nom="Infirmerie")
    S["chambree"] = Salle(v, 18, 42, 23, 52, A, 4, nom="Chambrée de la garde")
    S["briefing"] = Salle(v, 38, 60, 61, 77, A, 4, mur=BETON, bas="c:lambris", sol="lime_wool", plafond="light_gray_wool", nom="Salle de briefing")
    S["filtres"] = Salle(v, 38, 42, 61, 52, A, 4, mur=BRUT, bas=None, sol=LARME, plafond=BRUT, nom="Filtration de l'air")
    S["armurerie"] = Salle(v, 69, 80, 81, 96, A, 4, mur=BETON, bas="c:blindage", sol="light_blue_wool", plafond=BRUT, nom="Armurerie")
    S["equipement"] = Salle(v, 69, 62, 81, 77, A, 4, mur=BETON, bas="d:mur_prison_bas", sol="smooth_stone", plafond=BETON, nom="Magasin d'équipement")
    S["quai_a"] = Salle(v, 69, 42, 81, 57, A, 4, **TECHNIQUE, nom="Quai du monte-charge A")

    # ---------------------------------------------------------------- niveau B : commandement
    S["palier_b"] = Salle(v, 43, 89, 56, 97, BB, 4, mur=BETON, sol="smooth_stone", plafond=BETON, nom="Palier B")
    S["officiers"] = Salle(v, 20, 95, 40, 96, BB, 3, bas="c:lambris", sol="c:parquet_use", nom="Couloir des officiers")
    S["bur1"] = Salle(v, 18, 89, 27, 92, BB, 3, **BUREAU, nom="Bureau 1")
    S["bur2"] = Salle(v, 30, 89, 40, 92, BB, 3, **BUREAU, nom="Bureau 2")
    S["bur3"] = Salle(v, 18, 99, 30, 103, BB, 4, mur="c:lambris", bas="c:lambris", sol="red_wool", plafond="light_gray_wool", nom="Bureau du commandant")
    S["bur4"] = Salle(v, 33, 99, 40, 103, BB, 3, **BUREAU, nom="Bureau renversé")
    S["conference"] = Salle(v, 59, 89, 70, 103, BB, 4, mur=BETON, bas="c:lambris", sol="brown_wool", plafond="light_gray_wool", nom="Salle de conférence")
    S["secretariat"] = Salle(v, 73, 89, 81, 103, BB, 4, mur="c:enduit_creme", bas="d:mur_prison_bas", sol="d:sol_prison", plafond="light_gray_wool", nom="Secrétariat")
    AR = dict(mur="light_gray_concrete", bas="d:mur_prison_bas", sol="polished_deepslate", plafond="gray_wool")
    S["arch1"] = Salle(v, 18, 55, 30, 70, BB, 4, **AR, nom="Archives 1")
    S["arch2"] = Salle(v, 18, 73, 30, 86, BB, 4, **AR, nom="Archives 2")
    S["microfilms"] = Salle(v, 18, 42, 23, 52, BB, 4, **AR, nom="Microfilms")
    SV = dict(mur="d:panneau_polaire_gris", bas="d:carlingue_grise", sol="d:panneau_polaire_blanc", plafond="gray_wool")
    S["serveurs"] = Salle(v, 69, 55, 81, 77, BB, 4, **SV, nom="Salle des serveurs")
    S["onduleurs"] = Salle(v, 69, 80, 81, 86, BB, 4, **SV, nom="Pupitre des techniciens")
    S["transmissions"] = Salle(v, 38, 42, 51, 52, BB, 4, mur=BETON, bas="c:blindage", sol="lime_wool", plafond="light_gray_wool", nom="Transmissions")
    S["chiffre"] = Salle(v, 54, 42, 61, 52, BB, 4, mur=BETON, bas="c:blindage", sol="lime_wool", plafond="light_gray_wool", nom="Bureau du chiffre")
    S["quai_b"] = Salle(v, 69, 42, 81, 52, BB, 4, **TECHNIQUE, nom="Quai du monte-charge B")

    # ---------------------------------------------------------------- niveau C : vie et technique
    S["foyer"] = Salle(v, 43, 89, 56, 97, C, 4, mur=BETON, sol="smooth_stone", plafond=BETON, nom="Foyer")
    S["refectoire"] = Salle(v, 18, 89, 40, 103, C, 4, sol="white_wool", nom="Réfectoire")
    S["cuisine"] = Salle(v, 18, 77, 30, 86, C, 4, mur="quartz_bricks", bas="quartz_bricks", sol="magenta_wool", plafond="light_gray_wool", nom="Cuisine")
    S["vivres"] = Salle(v, 18, 66, 30, 74, C, 4, mur="d:panneau_polaire_blanc", bas="d:panneau_polaire_blanc", sol=LARME, plafond="d:panneau_polaire_blanc", nom="Réserve de vivres")
    S["effondre"] = Salle(v, 18, 55, 30, 63, C, 4, **TECHNIQUE, nom="Réserve effondrée")
    S["secours"] = Salle(v, 18, 42, 23, 52, C, 4, mur=BRUT, bas=None, sol="smooth_stone", plafond=BRUT, nom="Départ de la galerie de secours")
    S["dortoir1"] = Salle(v, 59, 89, 69, 103, C, 4, sol="light_gray_concrete", nom="Dortoir 1")
    S["dortoir2"] = Salle(v, 72, 89, 81, 103, C, 4, sol="light_gray_concrete", nom="Dortoir 2")
    S["sanitaires"] = Salle(v, 69, 76, 81, 86, C, 3, **CARREAU, nom="Sanitaires")
    S["chambre"] = Salle(v, 69, 66, 81, 73, C, 3, mur="c:enduit_creme", bas="c:lambris", sol="c:parquet_use", plafond="light_gray_wool", nom="Chambre des officiers")
    S["repos"] = Salle(v, 69, 55, 81, 63, C, 4, mur="c:enduit_creme", bas="d:mur_prison_bas", sol="brown_wool", plafond="light_gray_wool", nom="Salle de repos")
    S["quai_c"] = Salle(v, 69, 42, 81, 52, C, 4, **TECHNIQUE, nom="Atelier et fond du monte-charge")
    S["eau"] = Salle(v, 38, 42, 47, 52, C, 4, mur=BRUT, bas=None, sol=LARME, plafond=BRUT, nom="Eau et pompes")
    S["groupe"] = Salle(v, 50, 42, 61, 52, C, 4, mur=BRUT, bas=None, sol="smooth_stone", plafond=BRUT, nom="Groupe électrogène")

    # ---------------------------------------------------------------- salle de commandement : B et C
    q = S["commandement"] = Salle(v, 38, 60, 61, 81, C, 10, mur=BETON, bas="c:blindage", sol="d:sol_prison", plafond=BRUT, nom="Salle de commandement")
    v.murs(37, C + 2, 59, 62, C + 2, 82, "c:blindage")
    v.boite(38, BB - 1, 75, 61, BB, 81, BETON)            # galerie de l'état-major : plancher à BB
    v.boite(38, BB, 75, 61, BB, 81, "lime_wool")
    del q

    escaliers(v)
    portes(v, S)
    monte_charge(v)
    effondrement(v)
    galerie(v, S)
    entree(v)


def escaliers(v):
    # grand escalier : x 48..51, descend vers le nord ; A -> B puis, juste dessous, B -> C
    passage(v, 43, 87, 56, 88, BB, 4, sol="smooth_stone")
    passage(v, 43, 87, 56, 88, C, 4, sol="smooth_stone")
    v.vide(48, BB + 1, 87, 51, A, 92)
    v.vide(48, C + 1, 87, 51, BB, 92)
    escalier_droit(v, 48, 51, 87, 92, C, BB, MARCHE)
    v.boite(48, BB, 87, 51, BB, 87, BETON)
    escalier_droit(v, 48, 51, 87, 92, BB, A, MARCHE)
    for f in (A, BB):
        for z in range(87, 93):
            garde(v, 47, f + 1, z, "e")
            garde(v, 52, f + 1, z, "o")
    for x in range(48, 52):
        garde(v, x, A + 1, 86, "s")
    # escalier nord-ouest : x 26..30, deux volées tête-bêche séparées par un mur
    for f, h in ((A, 4), (BB, 4), (C, 4)):
        Salle(v, 26, 42, 30, 52, f, h, mur=BRUT, bas="d:mur_prison_bas", sol="smooth_stone", plafond=BRUT, nom="")
    v.boite(26, BB, 44, 27, A, 49, "air")
    v.boite(29, C, 44, 30, BB, 49, "air")
    v.boite(26, BB + 1, 44, 27, BB + 1, 49, BETON)
    escalier_droit(v, 26, 27, 44, 49, BB, A, MARCHE)
    v.boite(26, BB + 1, 50, 30, BB + 4, 52, BRUT)          # B : rien derrière la volée
    v.boite(28, BB + 1, 44, 28, BB + 4, 49, BRUT)
    escalier_droit(v, 29, 30, 49, 44, C, BB, MARCHE)
    v.boite(26, C + 1, 42, 28, C + 4, 49, BRUT)            # C : l'autre volée est pleine dessous
    v.boite(26, C + 1, 42, 30, C + 4, 43, BRUT)
    for z in range(44, 50):
        garde(v, 28, A + 1, z, "o")
    for x in (26, 27):
        garde(v, x, A + 1, 43, "s")
    v.vide(26, BB + 1, 42, 30, BB + 4, 43)


def portes(v, S):
    BU, ME, OF = "b:door_bunker", "b:metal_door", "b:door_office"
    G = dict(sol="d:sol_prison")
    # ---- A
    passage(v, 48, 100, 51, 101, A, 3, sol=RAYURES)
    passage(v, 36, 88, 39, 90, A, 3, sol="smooth_stone")
    passage(v, 60, 88, 63, 90, A, 3, sol="smooth_stone")
    porte(v, 50, 79, A, "n", ME, double=True)                                    # hall -> briefing
    porte(v, 49, 58, A, "s", ME, double=True)
    porte(v, 36, 68, A, "e", ME)
    porte(v, 63, 68, A, "o", ME)
    porte(v, 42, 104, A, "o", BU, **G)                                           # sas -> déshabillage
    porte(v, 30, 104, A, "o", BU)
    porte(v, 24, 98, A, "n", BU)
    porte(v, 31, 92, A, "e", BU, cote=1)
    porte(v, 57, 109, A, "e", BU, **G)                                           # sas -> garde
    porte(v, 65, 100, A, "n", BU, prof=4, cote=0, **G)
    porte(v, 32, 66, A, "o", OF)
    porte(v, 32, 80, A, "o", OF)
    porte(v, 24, 73, A, "s", OF)
    porte(v, 32, 51, A, "o", BU)                                                 # escalier nord-ouest
    porte(v, 25, 51, A, "o", ME)
    porte(v, 44, 54, A, "n", BU)
    porte(v, 56, 54, A, "n", BU)
    porte(v, 67, 88, A, "e", BU)
    porte(v, 67, 70, A, "e", ME)
    passage(v, 67, 49, 68, 51, A, 3, sol=RAYURES)
    # vitre du poste de garde
    v.boite(57, A + 2, 103, 57, A + 3, 107, "glass_pane")
    v.vide(58, A + 2, 103, 58, A + 3, 107)
    # ---- B
    passage(v, 41, 95, 42, 96, BB, 3, sol="c:parquet_use")
    porte(v, 23, 94, BB, "n", OF)
    porte(v, 35, 94, BB, "n", OF)
    porte(v, 25, 97, BB, "s", OF)
    porte(v, 36, 97, BB, "s", OF, ouverte=True)
    porte(v, 22, 87, BB, "s", OF)                                                # archives 2 -> bureau 1
    porte(v, 38, 87, BB, "s", OF)                                                # couloir -> bureau 2
    porte(v, 65, 87, BB, "s", ME, double=True)                                   # conférence
    porte(v, 57, 95, BB, "e", ME)
    porte(v, 71, 100, BB, "e", OF)
    porte(v, 77, 87, BB, "s", OF)
    porte(v, 67, 83, BB, "e", ME)
    porte(v, 79, 79, BB, "n", ME)
    passage(v, 67, 65, 68, 67, BB, 3, sol="d:panneau_polaire_blanc")              # serveurs, porte arrachée
    porte(v, 32, 62, BB, "o", ME)
    porte(v, 32, 80, BB, "o", ME)
    passage(v, 24, 71, 25, 72, BB, 3, sol="polished_deepslate")
    porte(v, 20, 54, BB, "n", OF)                                                # archives 1 -> microfilms
    porte(v, 25, 42, BB, "o", ME, cote=0)
    porte(v, 32, 43, BB, "o", BU)
    porte(v, 45, 54, BB, "n", BU)
    porte(v, 58, 54, BB, "n", BU)
    porte(v, 52, 46, BB, "e", ME)
    passage(v, 67, 46, 68, 48, BB, 3, sol=RAYURES)
    porte(v, 36, 79, BB, "e", BU)                                                # galerie de la salle de commandement
    porte(v, 63, 79, BB, "o", BU)
    # ---- C
    porte(v, 49, 83, C, "n", BU, double=True)
    porte(v, 36, 65, C, "e", BU)
    porte(v, 63, 65, C, "o", BU)
    porte(v, 36, 87, C, "s", ME, double=True)                                    # réfectoire
    passage(v, 41, 94, 42, 96, C, 3, sol="smooth_stone")
    porte(v, 28, 88, C, "n", ME)
    v.vide(20, C + 2, 87, 24, C + 2, 88)                                         # passe-plat
    porte(v, 32, 81, C, "o", ME)
    porte(v, 24, 76, C, "n", "d:porte_chambre_froide")
    porte(v, 22, 65, C, "n", ME)
    porte(v, 32, 59, C, "o", ME)
    porte(v, 24, 51, C, "e", ME)                                                 # galerie de secours <- escalier
    porte(v, 32, 51, C, "o", BU)
    porte(v, 64, 87, C, "s", ME)
    porte(v, 57, 95, C, "e", ME)
    porte(v, 70, 96, C, "e", ME)
    porte(v, 77, 87, C, "s", "d:porte_sanitaires")
    porte(v, 67, 81, C, "e", "d:porte_sanitaires")
    porte(v, 67, 70, C, "e", OF)
    porte(v, 67, 59, C, "e", ME)
    passage(v, 67, 46, 68, 48, C, 3, sol=RAYURES)
    porte(v, 43, 54, C, "n", BU)
    porte(v, 55, 54, C, "n", BU, double=True)
    porte(v, 48, 47, C, "e", ME)


def monte_charge(v):
    """Monte-charge : gaine de 4 x 4, x 77..80, z 43..46 ; cabine tombée au fond ; échelle jaune contre le mur est."""
    v.vide(77, C + 1, 43, 80, A + 5, 46)
    v.boite(76, A + 5, 42, 81, A + 5, 47, BRUT)
    for f in (A, BB, C):
        v.murs(76, f + 1, 42, 81, f + 4, 47, BRUT)
        v.vide(77, f + 1, 43, 80, f + 4, 46)
        v.boite(76, f, 48, 81, f, 48, RAYURES)
    for f in (A, BB, C):
        v.vide(77, f + 1, 47, 79, f + 3, 47)                                     # baie palière au sud
        v.boite(77, f, 47, 79, f, 47, RAYURES)
        v.boite(77, f + 4, 47, 79, f + 4, 47, RAYURES)
    for y in range(C + 1, A + 5):
        v.pose(80, y, 45, "d:echelle_jaune[facing=west]")
    for f in (A, BB):                                                             # palier d'un bloc : on passe de la baie à l'échelle
        v.boite(80, f, 46, 80, f, 46, LARME)
        v.boite(79, f, 46, 79, f, 46, LARME)


def effondrement(v):
    """Le plancher des archives 1 est tombé dans la réserve du niveau C : un éboulis que l'on monte et descend."""
    trou = [(20, 57, 27, 61), (21, 56, 26, 56), (19, 58, 19, 60), (28, 58, 28, 60)]
    for x0, z0, x1, z1 in trou:
        v.vide(x0, C + 5, z0, x1, BB, z1)
    # éboulis : monte d'ouest en est, de C jusqu'au bord du trou à l'est
    for i, x in enumerate(range(21, 29)):
        h = min(6, max(0, int(round((i + 0.4) * 0.78))))
        for z in range(57, 62):
            e = h - (1 if z in (57, 61) and h > 1 and (x + z) % 3 else 0)
            if e > 0:
                v.boite(x, C + 1, z, x, C + e, z, "cobblestone")


def galerie(v, S):
    """Galerie de secours : x 19..21, part du niveau C et monte vers le nord jusqu'à la bouche de sortie (plancher à 3, sol dehors à 0)."""
    f, z = C, 41
    etapes = [(41, 37, 0), (36, 32, 5), (31, 29, 0), (28, 24, 5), (23, 21, 0), (20, 16, 5), (15, 14, 0), (13, 10, 4), (9, 6, 0)]
    for z0, z1, dh in etapes:
        for k, z in enumerate(range(z0, z1 - 1, -1)):
            y = f + (k + 1 if dh else 0)
            v.boite(17, y - 1, z, 23, y + 5, z, BRUT)
            v.vide(18, y + 1, z, 22, y + 3 + (1 if dh == 0 else 0), z)
            v.boite(18, y, z, 22, y, z, "smooth_stone")
            if dh:
                v.boite(18, y, z, 22, y, z, "c:beton_bunker")
                v.boite(19, y, z, 21, y, z, "%s[facing=north,half=bottom]" % MARCHE)
                v.vide(19, y + 4, z, 21, y + 4, z)
        f += dh
    v.boite(17, C + 1, 40, 23, C + 4, 41, BRUT)
    passage(v, 19, 40, 21, 41, C, 3, sol="smooth_stone")
    v.notes["sortie_secours"] = {"p": [20, 4, 5], "face": "north"}


def niveau_tunnel(z):
    """Tunnel : (dessus du sol plein, demi-dalle posée dessus ?) ; 0 dehors, -4 devant l'écluse, une demi-marche par bloc."""
    if z <= 122:
        return A, False
    if z >= 130:
        return 0, False
    k = z - 122
    return A + k // 2, bool(k % 2)


def entree(v):
    """Vestibule devant l'écluse, tunnel en pente à nervures, portail dans le talus, cour en tranchée."""
    Salle(v, 43, 112, 56, 117, A, 5, mur=BETON, bas=None, sol="d:beton_piste", plafond=BETON, nom="Vestibule de l'écluse")
    porte_bunker(v, 50, A + 1, 111, "south", "bois")
    for z in range(118, 139):
        s, demi = niveau_tunnel(z)
        v.boite(45, s - 1, z, 54, s + 7, z, BETON)
        v.vide(47, s + 1, z, 52, s + 5, z)
        v.boite(47, s, z, 52, s, z, "smooth_stone" if not demi else BETON)
        if demi:
            v.boite(47, s + 1, z, 52, s + 1, z, "smooth_stone_slab[type=bottom]")
        if z in (120, 125, 130, 135):                                            # nervures
            v.boite(47, s + 1, z, 47, s + 5, z, BRUT)
            v.boite(52, s + 1, z, 52, s + 5, z, BRUT)
            v.boite(48, s + 5, z, 51, s + 5, z, BRUT)
    # portail
    v.boite(38, -3, 137, 61, 9, 138, BETON)
    v.vide(47, 1, 137, 52, 5, 138)
    v.boite(47, 0, 137, 52, 0, 138, RAYURES)
    v.boite(44, 7, 139, 55, 7, 140, BETON)                                       # casquette
    v.boite(45, 1, 139, 46, 6, 139, BRUT)
    v.boite(53, 1, 139, 54, 6, 139, BRUT)
    # cour en tranchée entre deux murs qui descendent avec le talus
    v.vide(40, 1, 139, 59, 13, 153)
    v.boite(44, 7, 139, 55, 7, 140, BETON)
    v.boite(45, 1, 139, 46, 6, 139, BRUT)
    v.boite(53, 1, 139, 54, 6, 139, BRUT)
    v.boite(40, 0, 139, 59, 0, 153, "black_wool")
    for z in range(139, 152):
        h = max(1, 9 - (z - 138) * 2 // 3)
        for x in (38, 39, 60, 61):
            v.boite(x, -3, z, x, h, z, BETON)
    v.entree(49, 150, "south")


def relief(v, alea):
    """Hauteur du dessus de la colline (dernier bloc), [z, x] ; 0 et moins : terrain laissé tel quel."""
    z, x = np.mgrid[0:v.p, 0:v.l].astype(float)
    dx = np.maximum(np.maximum(22 - x, x - 77), 0) / 22
    dz = np.maximum(np.maximum(46 - z, 0) / 22, np.maximum(z - 128, 0) / 24)
    d = np.sqrt(dx ** 2 + dz ** 2)
    k = np.clip(1 - d, 0, 1)
    h = 12.5 * k * k * (3 - 2 * k)
    d2 = np.sqrt(((x - 20) / 19) ** 2 + ((z - 18) / 17) ** 2)                    # avancée de la galerie de secours
    k = np.clip(1.15 - d2, 0, 1)
    h = np.maximum(h, 8.5 * k * k * (3 - 2 * k))
    h += (bruit(alea, h.shape, 17) * 1.1 + bruit(alea, h.shape, 7) * 0.45) * np.clip(h / 4, 0, 1)
    return np.round(h).astype(int)


def colline(v, alea):
    h = relief(v, alea)
    h[:5, 14:27] = np.minimum(h[:5, 14:27], 0)                                   # devant la bouche de sortie : le sol du dehors
    for x in range(100):                                                         # derrière les murs de la cour, le talus affleure
        if 28 <= x <= 71:
            for z in range(136, 153):
                lim = max(0, 8 - (z - 138) * 2 // 3)
                e = max(0, (38 - x) if x < 38 else (x - 61) if x > 61 else 0)
                h[z, x] = min(max(h[z, x], lim - e // 2), lim + e // 3)
    h[139:, 38:62] = 0
    butte(v, h)


MEUBLES = []
