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
    porte(v, 49, 79, A, "n", ME, double=True)                                    # hall -> briefing
    porte(v, 50, 58, A, "s", ME, double=True)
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


# ================================================================================================ mobilier : niveau A
def m_couloirs(v, S):
    """Tubes, conduits, sas de sectionnement et quelques obstacles dans les couloirs des trois niveaux."""
    motif = "AEUAADEAUAEADEAAUEADAEUA"
    n = 0
    for cle, f in (("ca", A), ("cb", BB), ("cc", C)):
        for s in S[cle]:
            nz = s.z1 - s.z0 >= s.x1 - s.x0
            lon = (s.z1 - s.z0 if nz else s.x1 - s.x0) + 1
            for p in range(2, lon - 1, 5):
                x, z = (1, p) if nz else (p, 1)
                X, Z = s.x0 + x, s.z0 + z
                if not nz and any(a <= X <= b for a, b in ((33, 35), (64, 66))):
                    continue
                e = motif[n % len(motif)]
                n += 1
                s.tubes([(x, z)], e, "east" if nz else "south")
            # conduit d'aération sous le plafond, contre le mur
            for p in range(lon):
                x, z = (s.x0, s.z0 + p) if nz else (s.x0 + p, s.z0)
                if v.lire(x, f + 4, z) == 1:
                    v.pose(x, f + 4, z, "d:conduit")
    # cloisons de sectionnement : le couloir se resserre à 2, montants rayés
    for f, l in ((A, ((33, 58, "z"), (64, 58, "z"), (33, 75, "z"), (64, 78, "z"))), (BB, ((33, 59, "z"), (64, 59, "z"), (33, 82, "z"), (64, 82, "z"), (47, 55, "x"))),
                 (C, ((33, 59, "z"), (64, 59, "z"), (33, 74, "z"), (64, 74, "z"), (53, 55, "x"), (42, 84, "x"), (57, 84, "x")))):
        for a, b, axe in l:
            c = (a, b) if axe == "z" else (a, b)
            x1, z1 = (a, b) if axe == "z" else (a, b)
            bout = 0 if (a + b) % 2 else 2                                       # le montant passe d'un côté à l'autre
            x, z = (c[0] + bout, c[1]) if axe == "z" else (c[0], c[1] + bout)
            v.boite(x, f + 1, z, x, f + 4, z, BETON)
            v.pose(x, f + 1, z, RAYURES)
            for k in range(3):
                q = (a + k, b) if axe == "z" else (a, b + k)
                v.pose(q[0], f + 4, q[1], BETON)


def m_hall(v, S):
    s = S["hall"]
    for x, z in ((4, 4), (15, 4), (4, 15), (15, 15)):
        v.boite(s.x0 + x, A + 1, s.z0 + z, s.x0 + x, A + 5, s.z0 + z, BETON)
        v.pose(s.x0 + x, A + 1, s.z0 + z, "d:mur_prison_bas")
    for x in range(14, 19):
        s.a(x, 15, "comptoir_accueil", "north")
    s.a(14, 16, "comptoir_accueil", "west")
    s.a(16, 16, "chaise_bureau", "north")
    s.a(17, 17, "chaise_bureau_renversee", "east")
    s.adosse("s", -1, "classeur_metal")
    s.adosse("s", -2, "classeur_ouvert")
    s.adosse("s", -4, "t4_caisses_munitions")
    s.adosse("s", 13, "tableau_liege", haut=2)
    s.adosse("n", 3, "d:carte_murale_tactique", haut=2)
    s.adosse("n", 4, "d:carte_murale_tactique", haut=2)
    s.adosse("n", 9, "horloge_murale", haut=4)
    s.adosse("n", 1, "fontaine_eau")
    s.adosse("n", -2, "plante_morte")
    s.adosse("n", 13, "d:extincteur_mural", haut=2)
    for z in (2, 3, 4, 13, 14, 15):
        s.adosse("o", z, "d:siege_gare")
    s.adosse("e", 3, "t3_sac_secours")
    s.adosse("e", 5, "d:radiateur_mural")
    s.adosse("o", -2, "plante_renversee")
    # dernier barrage de la garnison : une mitrailleuse derrière l'escalier, tournée vers le sas
    for x in range(7, 12):
        s.a(x, 4, "sacs_sable", "south")
    s.a(6, 4, "sacs_sable_angle", "south")
    s.a(12, 4, "sacs_sable_angle", "west")
    s.a(9, 3, "t5_mitrailleuse_trepied", "south")
    s.a(7, 3, "t4_caisse_munitions_bois", "south")
    s.a(12, 13, "papiers_au_sol", "south")
    s.a(3, 9, "papiers_au_sol", "east")
    s.a(6, 16, "d:gravats[taille=petit]")
    s.a(5, 17, "dalle_plafond_tombee", "south")
    s.tubes([(5, 2), (14, 2), (2, 9), (17, 9), (5, 17), (14, 17), (9, 14)], "AEAADAU")


def m_sas(v, S):
    s = S["sas"]
    s.dallage(3, 8, 10, 8, RAYURES)
    s.dallage(3, 0, 10, 0, RAYURES)
    s.dallage(5, 1, 8, 7, LARME)
    for z in (4, 5, 6):
        s.adosse("o", z, "d:armoire_combinaisons")
    s.adosse("o", 7, "t5_kit_decontamination")
    s.adosse("o", 1, "d:panneau_danger", haut=2)
    s.adosse("n", 2, "d:extincteur_mural", haut=2)
    s.adosse("n", 0, "d:combinaison_nrbc")
    s.adosse("n", 11, "t4_cantine_ouverte")
    s.adosse("n", 12, "sacs_sable")
    s.adosse("n", 13, "sacs_sable")
    s.adosse("s", 12, "d:panneau_danger", haut=2)
    s.a(11, 4, "d:masque_gaz_au_sol", "east")
    s.a(4, 6, "d:tache_sang[forme=trainee,pose=sol]", "south")
    for x in (2, 11):
        s.plafond(x, 4, "d:projecteur[pose=plafond]", "south")
    s.tubes([(4, 7), (9, 7), (4, 2), (9, 2)], "UUAE")


def m_vestibule(v, S):
    """Ceux qui sont arrivés trop tard : valises et sacs devant la porte fermée."""
    s = Salle.__new__(Salle)
    s.v, s.x0, s.z0, s.x1, s.z1, s.f, s.h = v, 43, 112, 56, 117, A, 5
    s.dallage(3, 0, 10, 1, RAYURES)
    s.adosse("n", 0, "t2_valises_anciennes")
    s.adosse("n", 1, "t1_valise_ouverte")
    s.adosse("n", 12, "t2_valise")
    s.a(2, 2, "d:sac_mortuaire", "east")
    s.a(11, 2, "d:sac_mortuaire", "south")
    s.adosse("n", 2, "d:tache_sang[forme=main,pose=mur]", haut=2)
    s.adosse("n", 11, "d:tache_sang[forme=main,pose=mur]", haut=2)
    s.a(10, 3, "t1_sac_a_main", "west")
    s.a(4, 4, "papiers_au_sol", "south")
    s.adosse("e", 3, "sacs_sable")
    s.adosse("e", 4, "sacs_sable")
    s.adosse("o", 3, "t4_sacs_sable")
    s.adosse("n", 0, "d:panneau_danger", haut=3)
    s.adosse("n", 13, "d:panneau_danger", haut=3)
    for x in (2, 11):
        s.plafond(x, 1, "d:lampe_rouge_fixe[allume=true,facing=down]")
    s.tubes([(2, 4), (11, 4), (6, 4)], "AEU")


def m_garde(v, S):
    s = S["garde"]
    s.adosse("o", 2, "pupitre_commande")
    s.adosse("o", 4, "pupitre_commande_eteint")
    s.a(1, 3, "chaise_bureau", "west")
    s.a(1, 5, "chaise_bureau", "west")
    s.adosse("s", 2, "console_radar")
    s.adosse("s", 5, "bureau_metal")
    s.a(5, 8, "chaise_bureau_renversee", "south")
    s.adosse("s", 5, "ecran_mural_casse", haut=2)
    s.adosse("s", 8, "classeur_metal")
    for z in (0, 1, 2):
        s.adosse("e", z, "casier_militaire")
    s.adosse("e", 4, "t4_ratelier_campagne")
    s.adosse("e", 7, "t6_armoire_cles")
    s.adosse("n", 3, "t4_gilets_pare_balles")
    s.adosse("n", 1, "d:lit_camp_militaire", recul=1)
    s.adosse("n", 8, "t4_portant_brelages")
    s.a(5, 5, "table_tactique", "south")
    s.a(4, 5, "d:chaise_metal", "east")
    s.tubes([(2, 2), (7, 2), (2, 7), (7, 7)], "AAED")


def m_decontamination(v, S):
    s = S["deshabillage"]
    s.dallage(4, 0, 5, 9, LARME)
    s.adosse("n", 0, "d:fut_radioactif")
    s.adosse("n", 1, "d:fut_radioactif")
    s.adosse("n", 3, "d:combinaison_nrbc")
    s.adosse("n", 6, "t5_caisse_nrbc")
    s.adosse("n", 9, "d:panneau_danger", haut=2)
    for x in (0, 1, 2):
        s.adosse("s", x, "t1_vestiaire" if x == 1 else "casier_militaire")
    s.adosse("s", 4, "t1_tas_vetements")
    s.adosse("s", 6, "d:siege_gare")
    s.adosse("s", 7, "d:siege_gare")
    s.adosse("s", 9, "t1_panier_linge")
    s.a(3, 3, "d:masque_gaz_au_sol", "south")
    s.adosse("e", 2, "d:extincteur_mural", haut=2)
    s.tubes([(2, 4), (7, 4)], "AE")
    s = S["douches"]
    for x in (0, 2, 6, 8):
        s.adosse("n", x, "douche")
    for x in (0, 2, 4, 6, 8):
        s.adosse("s", x, "douche")
    for x in (1, 3, 5, 7):
        v.boite(s.x0 + x, A + 1, s.z1, s.x0 + x, A + 2, s.z1, "white_terracotta")
    for x in (1, 7):
        v.boite(s.x0 + x, A + 1, s.z0, s.x0 + x, A + 2, s.z0, "white_terracotta")
    for x in range(1, 8):
        s.dallage(x, 5, x, 5, LARME)
    s.adosse("o", 4, "t5_kit_decontamination")
    s.tubes([(2, 5), (6, 5)], "UE")
    s = S["habillage"]
    for z in (0, 1, 2, 3):
        s.adosse("o", z, ("casier_militaire", "t1_vestiaire", "casier_militaire", "casiers_ecole_ouverts")[z])
    for x in (1, 2, 3, 4):
        s.adosse("s", x, ("casier_militaire", "casier_militaire", "t1_vestiaire", "casier_militaire")[x - 1])
    s.adosse("n", 1, "etagere_archives_vide")
    s.adosse("n", 4, "t4_paquetage")
    s.adosse("n", 5, "t4_caisse_rangers")
    s.adosse("n", 7, "d:lavabo_sale")
    s.adosse("n", 8, "d:lavabo_sale")
    s.adosse("n", 7, "miroir_mural", haut=2)
    s.adosse("n", 10, "portant_vetements")
    for x in (3, 4, 5, 6, 7):
        s.a(x, 4, "d:siege_gare", "south" if x != 5 else "north")
    s.a(8, 7, "t1_tas_vetements", "west")
    s.tubes([(3, 5), (9, 5)], "AE")


def m_soins(v, S):
    s = S["infirmerie"]
    for i, z in enumerate((0, 3, 6, 9)):
        if i == 2:
            s.adosse("o", z, "lit_hopital_renverse", recul=1)
        else:
            s.adosse("o", z, "lit_hopital")
        s.adosse("o", z + 1, ("pied_perfusion", "table_chevet", "pied_perfusion", "moniteur_medical")[i])
    s.a(3, 2, "paravent_hopital", "south")
    s.adosse("n", 5, "armoire_pharmacie")
    s.adosse("n", 6, "t3_trousse_soins")
    s.adosse("n", 8, "bureau_metal")
    s.a(8, 1, "chaise_bureau", "north")
    s.adosse("n", 11, "classeur_ouvert")
    s.adosse("e", 1, "d:lavabo_sale")
    s.adosse("e", 3, "d:extincteur_mural", haut=2)
    s.adosse("e", 9, "fauteuil_roulant")
    s.adosse("e", 10, "soins2_loot_medical_3")
    s.adosse("s", 9, "plante_morte")
    s.a(7, 8, "fauteuil_roulant_renverse", "south")
    s.a(5, 7, "papiers_au_sol", "south")
    s.tubes([(3, 3), (9, 3), (3, 9), (9, 9)], "AEUA")
    s = S["soins"]
    s.a(5, 4, "t5_table_operations", "south")
    s.plafond(5, 4, "lampe_operation")
    s.plafond(6, 4, "lampe_operation")
    s.a(7, 3, "moniteur_medical", "west")
    s.a(4, 3, "pied_perfusion", "south")
    s.a(5, 5, "d:tache_sang[forme=grande_flaque,pose=sol]", "south")
    s.adosse("o", 1, "armoire_pharmacie")
    s.adosse("o", 2, "armoire_pharmacie")
    s.adosse("o", 3, "t6_chariot_urgence")
    s.adosse("o", 5, "t6_frigo_labo")
    s.adosse("o", 7, "d:lavabo_sale")
    s.adosse("s", 2, "paillasse_labo")
    s.adosse("s", 4, "paillasse_labo_cassee")
    s.adosse("s", 7, "t4_caisse_medicale")
    s.adosse("s", 9, "t3_brancard")
    s.adosse("n", 9, "classeur_metal")
    s.adosse("n", 10, "t5_glaciere_vaccins")
    s.tubes([(2, 2), (9, 2), (2, 7), (9, 7)], "AEEA")


def m_chambree(v, S):
    s = S["chambree"]
    for z in (0, 3):
        lit_superpose(v, s.x0 + 1, A + 1, s.z0 + z, "east")
    lit_superpose(v, s.x0 + 1, A + 1, s.z0 + 6, "east")
    s.adosse("n", 4, "casier_militaire")
    s.adosse("n", 5, "casier_militaire")
    s.adosse("e", 2, "casier_militaire")
    s.adosse("e", 3, "t4_cantine")
    s.adosse("e", 5, "t4_sac_marin")
    s.a(3, 8, "chaise_bois_renversee", "west")
    s.adosse("s", 1, "table_cuisine")
    s.a(1, 9, "d:chaise_metal", "south")
    s.adosse("o", -2, "d:radiateur_mural")
    s.tubes([(3, 2), (3, 7)], "AE")


def m_briefing(v, S):
    s = S["briefing"]
    X, Z = s.x0, s.z0
    v.boite(X + 5, A + 1, Z + 1, X + 18, A + 1, Z + 3, "dark_oak_planks")         # estrade
    v.boite(X + 5, A + 1, Z + 4, X + 18, A + 1, Z + 4, "dark_oak_stairs[facing=north]")
    v.boite(X + 11, A + 1, Z, X + 12, A + 1, Z, "air")
    for x in (6, 8, 14, 16):
        s.adosse("n", x, "ecran_mural" if x != 14 else "ecran_mural_casse", haut=3)
    s.adosse("n", 4, "d:carte_murale_tactique", haut=2)
    s.adosse("n", 3, "d:carte_murale_tactique", haut=2)
    s.adosse("n", 20, "tableau_blanc", haut=2)
    v.pose(X + 9, A + 2, Z + 3, "lectern[facing=south]")
    s.a(14, 2, "t5_poste_commandement", "south", haut=2)
    for r, z in enumerate((7, 9, 12, 14)):
        for x in list(range(3, 9)) + list(range(15, 21)):
            if (x * 7 + z * 5) % 11 == 0:
                s.a(x, z, "chaise_bois_renversee", "east")
            elif (x * 5 + z * 3) % 13 != 0:
                s.a(x, z, "d:chaise_metal", "north")
    s.a(11, 10, "d:gravats[taille=petit]")
    s.a(12, 11, "papiers_au_sol", "south")
    s.a(10, 7, "papiers_au_sol", "east")
    s.adosse("s", 2, "classeur_metal")
    s.adosse("s", 3, "classeur_tombe")
    s.adosse("s", 19, "t4_porte_cartes")
    s.adosse("s", 21, "photocopieur")
    s.adosse("o", 14, "plante_morte")
    s.adosse("e", 14, "t4_cantine_officier")
    s.tubes([(4, 6), (19, 6), (11, 6), (4, 13), (19, 13), (11, 13)], "AEADAU")


def m_filtres(v, S):
    s = S["filtres"]
    for x in (1, 5, 15, 19):
        s.adosse("n", x, "cuve_inox")
    for x in range(1, 23):
        if v.libre(s.x0 + x, A + 4, s.z0 + 2):
            v.pose(s.x0 + x, A + 4, s.z0 + 2, "d:gaine_calorifugee")
    for x in (3, 7, 17, 21):
        for y in (2, 3, 4):
            if v.libre(s.x0 + x, A + y, s.z0):
                v.pose(s.x0 + x, A + y, s.z0, "d:gaine_calorifugee")
        for z in (0, 1):
            v.pose(s.x0 + x, A + 4, s.z0 + z, "d:gaine_calorifugee")
    for gx in (2, 9, 13, 20):
        for p, dx, dz in (("no", 0, 0), ("ne", 1, 0), ("so", 0, 1), ("se", 1, 1)):
            v.pose(s.x0 + gx + dx, A + 1, s.z0 + 5 + dz, "d:grand_groupe_ventilation[partie=%s]" % p)
    s.adosse("n", 10, "armoire_electrique")
    s.adosse("n", 11, "armoire_electrique_ouverte")
    s.adosse("n", 12, "armoire_electrique")
    s.adosse("o", 6, "vanne_volant")
    s.adosse("o", 8, "t4_caisse_genie")
    s.adosse("e", 4, "d:extincteur_mural", haut=2)
    s.adosse("e", 8, "t5_groupe_electrogene")
    s.adosse("s", 9, "t2_servante")
    s.adosse("s", 11, "touret_cable")
    s.adosse("s", 13, "t4_bobine_cable")
    s.a(16, 8, "gaine_tombee", "south")
    s.tubes([(4, 8), (11, 8), (19, 8)], "AUE")


def m_armurerie(v, S):
    s = S["armurerie"]
    X, Z = s.x0, s.z0
    for z in range(17):                                                        # la cage : comptoir grillagé
        if z in (8,):
            continue
        v.boite(X + 3, A + 1, Z + z, X + 3, A + 4, Z + z, "iron_bars")
    for z in (3, 4, 5, 11, 12, 13):
        v.pose(X + 3, A + 1, Z + z, "c:blindage")
        v.pose(X + 3, A + 2, Z + z, "air")
    v.boite(X + 3, A + 3, Z + 8, X + 3, A + 4, Z + 8, "iron_bars")
    v.porte(X + 3, A + 1, Z + 8, "d:porte_grille", "west", ouverte=True)
    s.adosse("n", 0, "d:siege_gare")
    s.adosse("n", 1, "d:siege_gare")
    s.adosse("o", 3, "tableau_liege", haut=2)
    s.adosse("o", 12, "t3_casier_police")
    s.adosse("o", 14, "poubelle_bureau")
    s.rang("e", 1, ["t5_armoire_armes", "ratelier_vide", "ratelier_vide", "t5_armoire_armes", None, "ratelier_vide", "t6_ratelier_mural", None, "ratelier_vide", "t5_armoire_armes"])
    s.adosse("n", 5, "t4_caisses_munitions")
    s.adosse("n", 6, "t5_caisse_munitions_lourdes")
    s.adosse("n", 8, "t5_caisse_lance_roquettes")
    s.adosse("n", 11, "t4_caisse_grenades")
    s.adosse("s", 5, "etagere_archives_vide")
    s.adosse("s", 8, "t6_cage_munitions")
    s.adosse("s", 9, "t4_caisse_fumigenes")
    s.adosse("s", 11, "t4_caisse_explosifs")
    s.a(7, 4, "t4_table_armurier", "south")
    s.a(8, 4, "d:table_metal", "south")
    s.a(7, 11, "d:table_metal", "south")
    s.a(8, 11, "t4_table_armurier", "south")
    s.a(6, 8, "munitions4_loot_munitions_6", "west")
    s.a(9, 8, "d:gravats[taille=petit]")
    s.tubes([(1, 4), (1, 12), (7, 2), (7, 8), (7, 14)], "AEAUE")


def m_equipement(v, S):
    s = S["equipement"]
    s.rang("e", 0, ["etagere_archives_vide", "t4_paquetage", "t4_paquetage_tente", "etagere_archives", None, "t4_filet_camouflage", None, "etagere_archives_vide"])
    s.adosse("n", 1, "d:combinaison_nrbc")
    s.adosse("n", 2, "d:combinaison_nrbc")
    s.adosse("n", 3, "d:armoire_combinaisons")
    s.adosse("n", 5, "t5_caisse_nrbc")
    s.adosse("n", 8, "d:rack_bouteilles_plongee")
    s.adosse("n", 9, "d:rack_bouteilles_plongee")
    for z in (4, 9):
        for x in (4, 6, 8):
            s.a(x, z, "etagere_archives" if (x + z) % 3 else "etagere_archives_vide", "south")
    s.a(4, 11, "etagere_archives_tombee", "south")
    s.a(7, 12, "cartons_eventres", "south")
    s.adosse("s", 1, "t4_portant_brelages")
    s.adosse("s", 4, "t4_caisse_rangers")
    s.adosse("s", 6, "t5_caisse_optiques")
    s.adosse("s", 9, "t4_caisse_lampes")
    s.adosse("o", 1, "bureau_metal")
    s.a(1, 2, "chaise_bureau", "west")
    s.adosse("o", 12, "t4_sac_a_dos")
    s.tubes([(3, 3), (9, 7), (3, 13), (9, 13)], "AEAD")


def m_quais(v, S):
    for cle, f in (("quai_a", A), ("quai_b", BB), ("quai_c", C)):
        s = S[cle]
        for z in range(43, 47):                                                  # treuil et câble dans la gaine
            pass
    s = S["quai_a"]
    s.a(2, 11, "d:chariot_elevateur", "east")
    s.a(6, 11, "t5_palette_largage", "south")
    s.a(9, 12, "c:palettes")
    s.a(10, 12, "c:palettes")
    s.a(10, 12, "c:palettes", haut=2)
    s.adosse("s", 1, "t4_caisse_bois_longue")
    s.adosse("s", 8, "t2_cartons")
    s.adosse("n", 1, "t4_caisse_filet")
    s.adosse("n", 4, "armoire_electrique_ouverte")
    s.adosse("o", 1, "touret_cable")
    s.adosse("e", 10, "t5_robot_demineur")
    s.adosse("o", 13, "d:extincteur_mural", haut=2)
    s.tubes([(3, 4), (4, 10), (10, 10)], "UAE")
    s = S["quai_b"]
    s.a(2, 8, "transformateur", "south")
    s.adosse("n", 1, "c:palettes")
    s.adosse("n", 2, "t4_caisse_bois_longue")
    s.adosse("s", 6, "touret_cable")
    s.adosse("s", 8, "t2_cartons")
    s.adosse("s", 10, "t5_bloc_batteries")
    s.a(5, 8, "cartons_eventres", "south")
    s.tubes([(3, 3), (9, 8)], "UE")
    s = S["quai_c"]
    s.adosse("s", 1, "t2_etabli")
    s.adosse("s", 3, "t2_servante")
    s.adosse("s", 5, "t2_etabli")
    s.adosse("s", 8, "t1_etagere_garage")
    s.adosse("s", 9, "t4_caisse_genie")
    s.adosse("s", 11, "etagere_archives_vide")
    s.adosse("n", 0, "t1_etagere_garage")
    s.adosse("n", 2, "moteur_diesel")
    s.adosse("n", 5, "d:fut_renverse")
    s.a(3, 7, "d:table_metal", "south")
    s.tubes([(3, 3), (3, 8), (9, 8)], "AEA")
    # cabine tombée au fond de la gaine
    v.boite(77, C + 1, 43, 79, C + 1, 44, "d:tole_larmee_dalle[type=bottom]")
    v.pose(77, C + 2, 43, "d:tole_larmee_mur")
    v.pose(78, C + 1, 45, "d:gravats[taille=moyen]")
    v.pose(79, C + 2, 43, "d:cables_pendants")


# ================================================================================================ mobilier : niveau B
def m_palier_b(v, S):
    s = S["palier_b"]
    s.adosse("s", 1, "d:siege_gare")
    s.adosse("s", 2, "d:siege_gare")
    s.adosse("s", 4, "plante_morte")
    s.adosse("s", 6, "d:carte_murale_tactique", haut=2)
    s.adosse("s", 7, "d:carte_murale_tactique", haut=2)
    s.adosse("s", 10, "t1_distributeur_snacks")
    s.adosse("s", 11, "fontaine_eau")
    s.adosse("s", 12, "poubelle_bureau")
    s.adosse("e", 1, "t4_sacs_sable")
    s.adosse("o", 1, "d:extincteur_mural", haut=2)
    s.a(3, 6, "bureau_renverse", "west")                                         # barricade du palier
    s.a(10, 6, "papiers_au_sol", "south")
    s.tubes([(2, 2), (11, 2), (3, 7), (10, 7)], "AUEA")


def m_bureaux(v, S):
    # chef d'état-major : bureau, classeurs, salon
    s = S["bur1"]
    s.bureau(1, 1, "west")
    s.adosse("o", 0, "bibliotheque")
    s.adosse("o", 3, "bibliotheque")
    s.adosse("n", 1, "cadre_mural", haut=2)
    s.adosse("n", 6, "classeur_metal")
    s.adosse("n", 7, "classeur_ouvert")
    s.adosse("e", 0, "t1_fauteuil")
    s.adosse("e", 2, "t6_coffre_code")
    s.adosse("s", 7, "plante_pot")
    s.adosse("s", 1, "tableau_liege", haut=2)
    s.a(5, 1, "papiers_au_sol", "south")
    s.tubes([(2, 2), (7, 2)], "AE")
    s = S["bur2"]
    s.bureau(1, 2, "north")
    s.bureau(6, 2, "north")
    s.a(3, 1, "photocopieur", "south")
    s.adosse("n", 0, "classeur_metal")
    s.adosse("n", 5, "tableau_blanc", haut=2)
    s.adosse("n", 10, "classeur_metal")
    s.adosse("e", 2, "t1_classeur_metal")
    s.adosse("o", 1, "horloge_murale", haut=2)
    s.adosse("s", 9, "poubelle_bureau")
    s.tubes([(2, 1), (7, 1)], "EA")
    # commandant : boiseries, tapis rouge, coffre ouvert
    s = S["bur3"]
    s.bureau(2, 1, "west", "bureau_travail")
    s.adosse("o", 0, "bibliotheque")
    s.adosse("o", 1, "bibliotheque")
    s.adosse("o", 3, "bibliotheque")
    s.adosse("o", 4, "bibliotheque")
    s.adosse("s", 2, "cadre_mural", haut=2)
    s.adosse("s", 4, "t6_coffre_fort_grand")
    s.adosse("s", 5, "ecran_mural", haut=2)
    s.adosse("s", 9, "t1_canape")
    s.adosse("s", 12, "lampadaire_salon")
    s.adosse("e", 1, "t6_valise_diplomatique")
    s.a(9, 2, "table_basse", "north")
    s.adosse("n", 10, "canape_use")
    s.adosse("n", 3, "d:carte_murale_tactique", haut=2)
    s.adosse("n", 4, "d:carte_murale_tactique", haut=2)
    s.a(5, 3, "papiers_au_sol", "south")
    s.tubes([(3, 2), (9, 2)], "EE")
    # le bureau mis à sac
    s = S["bur4"]
    s.a(3, 2, "bureau_renverse", "north")
    s.a(6, 1, "chaise_bureau_renversee", "south")
    s.a(1, 1, "classeur_tombe", "south")
    s.adosse("o", 3, "bibliotheque_renversee")
    s.adosse("s", 4, "cartons_eventres")
    s.a(2, 3, "papiers_au_sol", "south")
    s.a(5, 3, "papiers_au_sol", "east")
    s.a(5, 1, "d:tache_sang[forme=petite_flaque,pose=sol]", "south")
    s.adosse("e", 3, "t4_porte_cartes")
    s.adosse("e", 1, "classeur_ouvert")
    s.plafond(1, 2, "faux_plafond_casse")
    s.tubes([(5, 2)], "D")
    s = S["officiers"]
    s.adosse("o", 0, "plante_renversee")
    s.adosse("n", 8, "d:extincteur_mural", haut=2)
    s.adosse("s", 10, "cadre_mural", haut=2)
    s.tubes([(3, 0), (9, 1), (15, 0)], "AEU")


def m_conference(v, S):
    s = S["conference"]
    X, Z = s.x0, s.z0
    v.boite(X + 5, BB + 1, Z + 3, X + 6, BB + 1, Z + 11, "dark_oak_slab[type=top]")
    v.boite(X + 5, BB + 1, Z + 4, X + 6, BB + 1, Z + 4, "dark_oak_planks")
    v.boite(X + 5, BB + 1, Z + 10, X + 6, BB + 1, Z + 10, "dark_oak_planks")
    for z in (3, 5, 7, 9, 11):
        s.a(4, z, "chaise_bureau" if z != 7 else "chaise_bureau_renversee", "east")
        s.a(7, z, "chaise_bureau" if z != 5 else "chaise_bureau_renversee", "west")
    s.a(5, 12, "chaise_bureau", "north")
    s.adosse("s", 4, "ecran_mural", haut=2)
    s.adosse("s", 6, "ecran_mural_casse", haut=2)
    s.adosse("s", 2, "tableau_blanc", haut=2)
    s.adosse("s", 9, "d:carte_murale_tactique", haut=2)
    s.adosse("s", 10, "d:carte_murale_tactique", haut=2)
    s.adosse("s", 0, "plante_morte")
    s.adosse("s", 11, "meuble_tele") if False else None
    s.adosse("o", 1, "classeur_metal")
    s.adosse("o", 9, "t2_sacoche")
    s.adosse("e", 2, "fontaine_eau")
    s.adosse("e", 4, "t6_valise_drone")
    s.adosse("e", 7, "table_basse")
    s.a(2, 2, "papiers_au_sol", "south")
    s.a(9, 10, "papiers_au_sol", "east")
    for x, z in ((3, 3), (4, 3), (8, 10)):
        s.plafond(x, z, "faux_plafond_casse")
    s.a(9, 3, "dalle_plafond_tombee", "south")
    s.tubes([(3, 5), (8, 5), (3, 11), (8, 11)], "AEDA")


def m_secretariat(v, S):
    s = S["secretariat"]
    for z in (3, 7):
        s.bureau(1, z, "east")
        s.bureau(6, z, "west")
    s.adosse("s", 1, "photocopieur")
    s.adosse("s", 2, "photocopieur")
    s.adosse("s", 4, "etagere_archives")
    s.adosse("s", 6, "etagere_archives_vide")
    s.adosse("s", 8, "poubelle_bureau")
    s.adosse("e", 1, "classeur_metal")
    s.adosse("e", 2, "classeur_ouvert")
    s.adosse("e", 10, "classeur_metal")
    s.adosse("e", 11, "t1_classeur_metal")
    s.adosse("n", 1, "horloge_murale", haut=2)
    s.adosse("n", 6, "plante_morte")
    s.adosse("o", 1, "tableau_liege", haut=2)
    s.adosse("o", 13, "cartons_archives")
    s.a(4, 6, "papiers_au_sol", "south")
    s.a(4, 10, "papiers_au_sol", "west")
    s.tubes([(4, 2), (4, 7), (4, 12)], "AEA")


def m_archives(v, S):
    """Rayonnages en enfilade ; une travée tombée en domino ; dossiers partout ; le plancher de la première salle s'est ouvert."""
    P, V, L, T = "etagere_archives", "etagere_archives_vide", "etagere_archives_penchee", "etagere_archives_tombee"
    s = S["arch1"]
    # colonne : (x, côté regardé, liste de travées de 2 à partir de z)
    plan1 = [(3, "west", {10: P, 12: P}), (4, "east", {8: P, 10: V, 12: P}),
             (9, "west", {8: L, 10: L, 12: P}), (12, "west", {0: P, 2: V, 4: P, 9: P, 11: P, 13: P})]
    for x, face, d in plan1:
        for z, n in d.items():
            s.a(x, z, n, face)
    s.adosse("o", 8, P)
    s.adosse("o", 10, V)
    s.adosse("o", 12, P)
    s.a(7, 8, T, "west") if False else None
    s.a(10, 13, T, "north") if False else None
    s.adosse("n", 11, "cartons_archives")
    s.adosse("s", 0, "cartons_archives")
    s.a(1, 8, "papiers_au_sol", "south")
    s.a(6, 8, "papiers_au_sol", "east")
    s.a(7, 11, "papiers_au_sol", "south")
    s.a(10, 7, "cartons_eventres", "west")
    s.a(10, 11, "papiers_au_sol", "west")
    s.a(5, 14, "cartons_eventres", "north")
    s.adosse("s", 9, "t4_porte_cartes")
    s.a(11, 1, "gaine_tombee", "south") if False else None
    s.tubes([(6, 9), (11, 3), (11, 12), (2, 11), (6, 13)], "UADEA")
    s = S["arch2"]
    plan2 = [(3, "west", {1: P, 3: P, 5: V, 9: P, 11: P}), (4, "east", {1: P, 3: V, 9: P, 11: P}),
             (8, "west", {1: P, 3: P, 9: L, 11: L}), (9, "east", {1: P, 3: P, 5: P, 11: V}),
             (12, "west", {0: P, 2: P, 4: V, 9: P, 11: P})]
    for x, face, d in plan2:
        for z, n in d.items():
            s.a(x, z, n, face)
    for z, n in ((1, P), (3, P), (5, P), (7, V), (9, P), (11, P)):
        s.adosse("o", z, n)
    s.a(5, 5, T, "east")                                                         # tombée dans l'allée
    s.a(9, 8, T, "south")
    s.a(6, 9, "papiers_au_sol", "south")
    s.a(7, 4, "papiers_au_sol", "east")
    s.a(10, 7, "papiers_au_sol", "south")
    s.a(2, 6, "papiers_au_sol", "west")
    s.a(6, 11, "cartons_eventres", "south")
    s.adosse("s", 9, "cartons_archives")
    s.adosse("s", 0, "t6_coffre_code")
    s.adosse("n", 11, "t2_cartons") if False else None
    s.tubes([(6, 2), (6, 7), (6, 12), (1, 9), (11, 7)], "AEAUE")
    s = S["microfilms"]
    s.bureau(0, 2, "east", "bureau_travail")
    s.bureau(0, 5, "east", "bureau_travail")
    s.adosse("s", 4, "etagere_archives")
    s.adosse("n", 0, "classeur_metal")
    s.adosse("n", 1, "classeur_metal")
    s.adosse("n", 2, "classeur_ouvert")
    s.adosse("e", 3, "etagere_archives")
    s.adosse("e", 5, "etagere_archives_vide")
    s.adosse("e", 8, "t6_mallette_ouverte")
    s.a(3, 8, "papiers_au_sol", "south")
    s.tubes([(2, 3), (3, 8)], "AE")


def m_serveurs(v, S):
    """Six rangées de baies, allées de deux ; la cinquième est couchée ; le faux plafond a cédé au-dessus."""
    s = S["serveurs"]
    H, M, O = "baie_serveurs", "baie_serveurs_eteinte", "baie_serveurs_ouverte"
    rangs = {1: ("south", [H, M, H, H, M, O, H, H]), 4: ("north", [M, H, H, M, H, H, M, H]), 7: ("south", [H, H, O, M, H, M, M, H]),
             15: ("north", [M, M, O, None, None, H, M, H]), 18: ("south", [H, M, None, None, None, None, M, M]), 21: ("north", [H, H, M, H, H, M, None, None])}
    for z, (face, l) in rangs.items():
        for i, n in enumerate(l):
            if n:
                s.a(2 + i, z, n, face)
    s.a(4, 18, "baie_serveurs_tombee", "south")                                  # la travée couchée : une rangée tombée sur l'autre
    s.a(5, 15, "baie_serveurs_tombee", "north")
    s.a(7, 18, "baie_serveurs_tombee", "south")
    s.a(6, 16, "t6_baie_serveurs", "south") if False else None
    s.adosse("e", 4, "t6_baie_serveurs")
    s.adosse("e", 8, "t6_baie_serveurs")
    s.adosse("n", 11, "t6_terminal_biometrique")
    s.adosse("e", 14, "armoire_electrique")
    s.adosse("e", 15, "armoire_electrique_ouverte")
    s.adosse("n", 0, "d:extincteur_mural", haut=2)
    s.adosse("o", 15, "t2_servante")
    s.adosse("o", 19, "touret_cable")
    for x, z in ((3, 16), (6, 17), (8, 16), (9, 19), (5, 20), (2, 17), (4, 10), (10, 12), (9, 10), (6, 3)):
        s.a(x, z, "cables_au_sol", "south" if (x + z) % 2 else "east")
    for x, z in ((7, 16), (3, 19), (8, 11)):
        s.a(x, z, "dalle_plafond_tombee", "south" if x % 2 else "west")
    casses = {(3, 16), (4, 15), (8, 17), (6, 19), (9, 16), (2, 18), (7, 14)}
    trous = {(x, z) for x in range(3, 9) for z in range(14, 21)} - casses
    luminaires = {(2, 2): "A", (8, 2): "E", (5, 6): "A", (10, 6): "A", (2, 9): "E", (6, 11): "A", (10, 11): "A", (1, 13): "A", (11, 17): "A", (2, 22): "E", (7, 22): "D", (11, 21): "A"}
    s.tubes(list(luminaires), "".join(luminaires.values()))
    for x in range(13):
        for z in range(23):
            if (x, z) in luminaires or not v.libre(s.x0 + x, BB + 4, s.z0 + z):
                continue
            if (x, z) in casses:
                s.plafond(x, z, "faux_plafond_casse", "south" if x % 2 else "east")
            elif (x, z) not in trous:
                s.plafond(x, z, "faux_plafond")
    for x, z in ((5, 17), (7, 18), (4, 19), (6, 15)):
        s.plafond(x, z, "d:cables_pendants")
    s = S["onduleurs"]
    s.adosse("n", 1, "pupitre_commande")
    s.adosse("n", 3, "pupitre_commande_eteint")
    s.adosse("n", 5, "pupitre_commande")
    for x in (2, 4, 6):
        s.a(x, 1, "chaise_bureau" if x != 4 else "chaise_bureau_renversee", "north")
    v.boite(70, BB + 3, 78, 76, BB + 3, 78, "glass_pane")                        # vitre sur les baies
    v.vide(70, BB + 3, 79, 76, BB + 3, 79)
    s.adosse("s", 1, "armoire_electrique")
    s.adosse("s", 2, "armoire_electrique")
    s.adosse("s", 3, "t5_bloc_batteries")
    s.adosse("s", 5, "classeur_metal")
    s.adosse("e", 2, "t6_poste_securite")
    s.adosse("e", 5, "poubelle_bureau")
    s.adosse("o", 5, "t1_distributeur_snacks") if False else None
    s.tubes([(3, 3), (9, 3)], "AE")


def m_transmissions(v, S):
    s = S["transmissions"]
    s.rang("n", 0, ["d:console_sonar", "d:console_navigation", "d:console_navigation", "t4_poste_radio", "d:console_sonar", "d:console_navigation", None, "armoire_electrique"])
    for x in (0, 1, 2, 4, 5):
        s.a(x, 1, "d:chaise_metal" if x != 4 else "chaise_bois_renversee", "north")
    s.adosse("n", 9, "console_radar")
    s.adosse("n", 11, "console_radar")
    s.a(10, 1, "chaise_bureau", "north")
    s.a(12, 1, "chaise_bureau", "north")
    s.adosse("o", 3, "t5_sac_radio")
    s.adosse("o", 4, "t5_caisse_transmissions")
    s.adosse("o", 6, "etagere_archives_vide")
    s.adosse("o", 8, "t4_caisse_radio")
    s.adosse("e", 7, "armoire_electrique")
    s.adosse("e", 8, "armoire_electrique_ouverte")
    s.a(5, 5, "table_tactique", "south")
    s.a(7, 5, "table_tactique", "south")
    s.a(5, 6, "d:chaise_metal", "north")
    s.a(8, 6, "d:chaise_metal", "north")
    s.a(5, 4, "d:chaise_metal", "south")
    s.adosse("s", 1, "tableau_blanc", haut=2)
    s.adosse("s", 4, "horloge_murale", haut=3)
    s.adosse("s", 5, "horloge_murale", haut=3)
    s.adosse("s", 9, "t6_station_satellite")
    s.adosse("s", 11, "t6_brouilleur")
    s.a(3, 7, "cables_au_sol", "south")
    s.a(9, 4, "papiers_au_sol", "south")
    s.tubes([(3, 3), (10, 3), (3, 8), (10, 8)], "AUEA")
    s = S["chiffre"]
    s.bureau(1, 1, "west") if False else None
    s.bureau(2, 2, "south")
    s.bureau(5, 2, "south")
    s.adosse("n", 0, "classeur_metal")
    s.adosse("n", 1, "classeur_metal")
    s.adosse("n", 3, "d:carte_murale_tactique", haut=2)
    s.adosse("n", 6, "t6_coffres_banque")
    s.adosse("n", 7, "t6_armoire_forte")
    s.adosse("e", 4, "t6_valise_diplomatique")
    s.adosse("e", 6, "etagere_archives")
    s.a(2, 6, "c:baril_feu[lit=false]") if False else None
    s.a(2, 7, "t1_fut_brule", "south")                                           # dossiers brûlés dans un fût avant de partir
    s.a(3, 7, "papiers_au_sol", "south")
    s.a(2, 8, "papiers_au_sol", "east")
    s.adosse("s", 6, "cartons_eventres")
    s.adosse("s", 1, "tableau_liege", haut=2)
    s.tubes([(2, 4), (5, 8)], "EA")


# ================================================================================================ mobilier : niveau C
def m_commandement(v, S):
    """Mur d'écrans, trois rangs de pupitres, table tactique ; dessus, la galerie de l'état-major derrière sa vitre."""
    s = S["commandement"]
    X, Z = s.x0, s.z0
    # galerie : garde-corps, cabine vitrée, deux volées le long des murs
    for x in range(40, 60):
        garde(v, x, BB + 1, 75, "n")
    for x0, x1 in ((38, 39), (60, 61)):
        escalier_droit(v, x0, x1, 69, 74, C, BB, MARCHE, None)
        for i in range(6):
            v.boite(x0, C + 1, 69 + i, x1, C + i, 69 + i, BETON) if i else None
    v.boite(44, BB + 1, 77, 55, BB + 1, 77, "c:blindage")
    v.boite(44, BB + 2, 77, 55, BB + 3, 77, "glass_pane")
    v.boite(44, BB + 4, 77, 55, BB + 4, 77, BETON)
    for x in (44, 55):
        v.boite(x, BB + 1, 77, x, BB + 4, 81, BETON)
        v.vide(x, BB + 1, 79, x, BB + 2, 79)
    v.porte(44, BB + 1, 79, "b:door_office", "west", ouverte=True)
    v.porte(55, BB + 1, 79, "b:door_office", "east")
    v.pose(47, BB + 3, 77, "air")                                                # une vitre tombée
    # sous la galerie : quatre poteaux
    for x in (42, 47, 52, 57):
        v.boite(x, C + 1, 75, x, C + 4, 75, BETON)
    # mur d'écrans : 8 x 3 dalles
    for j, y in enumerate((3, 4, 5, 6)):
        for i in range(8):
            casse = (i * 3 + j * 5) % 7 == 0
            s.adosse("n", 4 + 2 * i, "ecran_mural_casse" if casse else "ecran_mural", haut=y)
    v.boite(X + 3, C + 1, Z, X + 20, C + 1, Z + 1, "polished_deepslate")
    v.boite(X + 3, C + 1, Z + 2, X + 20, C + 1, Z + 2, "polished_deepslate_stairs[facing=north]")
    # rangs de pupitres, face aux écrans
    for r, z in enumerate((6, 9, 12)):
        for i, x in enumerate((2, 5, 8, 14, 17, 20)):
            if r == 2 and i in (0, 5):
                continue
            allume = (i + r * 2) % 3 != 0
            s.a(x, z, "pupitre_commande" if allume else "pupitre_commande_eteint", "south")
            c = (i * 5 + r * 3) % 7
            s.a(x, z + 1, "chaise_bureau_renversee" if c == 0 else "chaise_bureau", "north")
    s.a(11, 4, "table_tactique", "south")
    s.a(11, 9, "table_tactique", "south")
    s.a(11, 12, "t6_pupitre_lancement", "south")
    s.a(10, 7, "papiers_au_sol", "south")
    s.a(13, 10, "papiers_au_sol", "east")
    s.a(4, 8, "papiers_au_sol", "west")
    s.a(18, 11, "d:gravats[taille=moyen]")
    s.a(19, 8, "gaine_tombee", "south")
    s.adosse("o", 1, "armoire_electrique")
    s.adosse("o", 2, "armoire_electrique_ouverte")
    s.adosse("e", 1, "armoire_electrique")
    s.adosse("e", 2, "armoire_electrique")
    s.adosse("o", 7, "d:carte_murale_tactique", haut=2)
    s.adosse("o", 8, "d:carte_murale_tactique", haut=2)
    s.adosse("e", 7, "tableau_blanc", haut=2)
    # sous la galerie : postes d'opérateurs
    s.adosse("s", 1, "d:console_sonar")
    s.adosse("s", 2, "d:console_navigation")
    s.adosse("s", 3, "d:console_navigation")
    s.adosse("s", 4, "t5_poste_commandement")
    s.adosse("s", 7, "classeur_metal")
    s.adosse("s", 8, "classeur_ouvert")
    s.adosse("s", 14, "t5_sac_radio")
    s.adosse("s", 15, "t4_porte_cartes")
    s.adosse("s", 17, "d:console_navigation")
    s.adosse("s", 18, "d:console_sonar")
    s.adosse("s", 20, "t6_poste_securite")
    for x in (2, 17):
        s.a(x, 20, "d:chaise_metal", "south")
    # cabine de l'état-major
    s.a(8, 18, "t5_table_operations", "north", haut=7)
    s.a(12, 18, "bureau_travail", "south", haut=7)
    s.a(12, 19, "chaise_bureau", "north", haut=7)
    s.a(9, 19, "chaise_bureau_renversee", "west", haut=7)
    s.adosse("s", 8, "t6_valise_diplomatique", haut=7)
    s.adosse("s", 10, "bibliotheque", haut=7)
    s.adosse("s", 14, "classeur_metal", haut=7)
    s.adosse("s", 15, "t6_armoire_forte", haut=7)
    # lumière
    for x in (3, 8, 15, 20):
        for z in (4, 9, 14):
            e = {(3, 4): "A", (8, 4): "E", (15, 4): "A", (20, 4): "E", (3, 9): "E", (8, 9): "A", (15, 9): "D", (20, 9): "A", (3, 14): "A", (8, 14): "E", (15, 14): "A", (20, 14): "E"}[(x, z)]
            s.tubes([(x, z)], e)
    for x, z, e in ((3, 18, "U"), (9, 19, "A"), (14, 19, "E"), (20, 18, "U")):
        s.tubes([(x, z)], e)
    for x, e in ((3, "A"), (9, "E"), (14, "A"), (20, "E")):
        objet(v, X + x, C + 4, Z + 18, {"A": "d:neon_plafonnier", "E": "d:neon_plafonnier_eteint"}[e], "south")


def m_foyer(v, S):
    s = S["foyer"]
    for z, n in ((87, 0), (88, 1), (89, 2), (90, 3), (91, 4), (92, 5)):          # plein sous la dernière volée
        if n:
            v.boite(48, C + 1, z, 51, C + n, z, BETON)
    s.adosse("s", 1, "t1_distributeur_snacks")
    s.adosse("s", 2, "d:siege_gare")
    s.adosse("s", 3, "d:siege_gare")
    s.adosse("s", 5, "tableau_liege", haut=2)
    s.adosse("s", 7, "tableau_ecole", haut=2) if False else None
    s.adosse("s", 9, "table_basse")
    s.adosse("s", 12, "t2_sac_sport")
    s.adosse("e", 1, "casier_militaire")
    s.adosse("e", 2, "casier_militaire")
    s.adosse("o", 1, "casier_militaire")
    s.adosse("o", 2, "t1_vestiaire")
    s.a(5, 5, "sacs_sable", "south")
    s.a(6, 5, "sacs_sable", "south")
    s.a(7, 5, "t4_caisses_munitions", "south")
    s.a(3, 7, "papiers_au_sol", "south")
    s.tubes([(2, 2), (11, 2), (3, 7), (10, 7)], "AEAU")


def m_refectoire(v, S):
    s = S["refectoire"]
    X, Z = s.x0, s.z0
    for x, z in ((7, 7), (15, 7)):
        v.boite(X + x, C + 1, Z + z, X + x, C + 4, Z + z, "d:mur_prison")
        v.pose(X + x, C + 1, Z + z, "d:mur_prison_bas")
    # tables de quatre, bancs de chaises des deux côtés
    for ix, x in enumerate((2, 9, 16)):
        for iz, z in enumerate((5, 9, 12)):
            if (ix, iz) == (1, 1):
                s.a(x, z, "table_renversee", "south")
                s.a(x + 3, z, "chaise_bois_renversee", "east")
                s.a(x + 2, z + 1, "chaise_bois_renversee", "south")
                continue
            for k in range(4):
                s.a(x + k, z, "d:table_metal", "south")
                if (ix * 3 + iz * 5 + k) % 6:
                    s.a(x + k, z - 1, "d:chaise_metal", "south")
                if (ix * 2 + iz * 3 + k * 5) % 7:
                    s.a(x + k, z + 1, "d:chaise_metal", "north")
    # passe-plat et desserte
    s.adosse("n", 0, "d:chariot_repas")
    s.adosse("n", 7, "d:chariot_repas")
    s.adosse("n", 8, "t1_poubelle_cuisine")
    s.adosse("n", 12, "fontaine_eau")
    s.adosse("n", 13, "t1_distributeur_snacks")
    s.adosse("n", 14, "plante_morte")
    s.adosse("n", 20, "meuble_tele")
    s.adosse("e", 9, "tableau_liege", haut=2)
    s.adosse("e", 12, "t4_rations")
    s.adosse("o", 3, "horloge_murale", haut=3)
    s.adosse("o", 6, "d:radiateur_mural")
    s.adosse("o", 11, "nourriture3_loot_nourriture_1")
    s.a(6, 3, "papiers_au_sol", "south")
    s.a(14, 10, "d:gravats[taille=petit]")
    s.tubes([(4, 3), (12, 3), (19, 3), (4, 10), (12, 10), (19, 10)], "AEAEAD")


def m_cuisine(v, S):
    s = S["cuisine"]
    s.rang("o", 0, ["cuisine_meuble_bas", "cuisine_evier", "cuisine_evier", "cuisine_meuble_bas", "cuisine_meuble_casse", "t1_element_cuisine", "cuisine_meuble_bas", None, "refrigerateur", "refrigerateur_ouvert"])
    for z in (0, 3, 4, 6):
        s.adosse("o", z, "cuisine_meuble_haut", haut=3)
    for x in (5, 6, 7, 8):                                                       # îlot de cuisson sous sa hotte
        s.a(x, 4, "cuisine_plaques" if x in (6, 7) else "cuisine_meuble_bas", "south")
        s.a(x, 3, "cuisine_plaques" if x in (5, 8) else "cuisine_meuble_bas", "north")
    for x in (6, 7):
        s.a(x, 4, "cuisine_hotte", "south", haut=4)
        s.a(x, 3, "cuisine_hotte", "north", haut=4)
    s.adosse("n", 0, "t2_congelateur_coffre") if False else None
    s.adosse("n", 2, "t4_norvegiens_cuisine")
    s.adosse("n", 3, "etagere_archives_vide")
    s.adosse("n", 9, "t2_etagere_conserves")
    s.adosse("n", 10, "t2_etagere_conserves")
    s.adosse("e", 1, "t1_element_cuisine")
    s.adosse("e", 7, "machine_a_laver") if False else None
    s.adosse("e", 7, "t1_poubelle_cuisine")
    s.adosse("s", 7, "cuisine_meuble_bas")
    s.a(3, 6, "chaise_bois_renversee", "south")
    s.tubes([(3, 5), (10, 5), (7, 8)], "AEA")


def m_vivres(v, S):
    s = S["vivres"]
    s.rang("o", 0, ["rayon_magasin", "rayon_magasin_vide", "rayon_magasin", "rayon_magasin_vide", None, "rayon_magasin", "rayon_magasin_vide"])
    for z in (2, 3, 4, 5):
        s.a(4, z, ("rayon_magasin_vide", "rayon_magasin", "rayon_magasin_vide", "rayon_magasin")[z - 2], "west")
        s.a(8, z, ("rayon_magasin", "rayon_magasin_vide", "rayon_magasin_vide", "rayon_magasin")[z - 2], "east")
    s.a(6, 3, "rayon_magasin_tombe", "south")
    s.adosse("e", 1, "t4_caisse_conserves")
    s.adosse("e", 3, "t4_rations")
    s.adosse("e", 5, "t2_congelateur_coffre")
    s.adosse("n", 8, "nourriture4_loot_nourriture_3")
    s.adosse("n", 11, "t4_rations")
    s.adosse("s", 9, "nourriture3_loot_nourriture_2")
    s.adosse("s", 11, "vitrine_refrigeree") if False else None
    s.tubes([(2, 4), (6, 6), (10, 4)], "EUA")


def m_effondre(v, S):
    s = S["effondre"]
    for x, z, t in ((1, 1, "moyen"), (2, 4, "petit"), (3, 7, "moyen"), (11, 2, "petit"), (10, 7, "moyen"), (7, 7, "petit")):
        s.a(x, z, "d:gravats[taille=%s]" % t)
    s.a(1, 5, "etagere_archives_tombee", "south")
    s.a(2, 2, "cartons_eventres", "south")
    s.a(1, 3, "papiers_au_sol", "south")
    s.adosse("o", 0, "t4_caisse_genie")
    s.adosse("n", 11, "t5_caisse_pieces_blinde")
    s.adosse("s", 9, "t2_etagere_conserves") if False else None
    s.adosse("s", 11, "t4_caisse_bois_longue")
    s.tubes([(11, 7)], "A")


def m_secours(v, S):
    s = S["secours"]
    s.adosse("o", 1, "casier_militaire")
    s.adosse("o", 2, "casier_militaire")
    s.adosse("o", 4, "t4_caisse_lampes")
    s.adosse("o", 6, "d:rack_bouteilles_plongee")
    s.adosse("o", 7, "d:rack_bouteilles_plongee")
    s.adosse("s", 1, "t5_caisse_nrbc")
    s.adosse("e", 2, "d:extincteur_mural", haut=2)
    s.adosse("e", 4, "d:panneau_danger", haut=2)
    s.adosse("e", 6, "t4_sac_a_dos")
    s.tubes([(3, 3), (3, 8)], "UA")
    # la galerie : lampes d'urgence, racines, éboulement qui la resserre, dépôt oublié
    for z, y, e in ((39, C + 4, "A"), (30, C + 9, "U"), (22, C + 14, "E"), (15, C + 19, "U"), (8, 7, "E")):
        objet(v, 20, y, z, {"A": "d:neon_plafonnier", "E": "d:neon_plafonnier_eteint", "U": "d:lampe_urgence"}[e], "east")
    for x, z, y, t in ((18, 22, -5, "moyen"), (18, 21, -5, "petit"), (22, 15, 0, "moyen"), (22, 14, 0, "grand"), (18, 30, -10, "petit")):
        objet(v, x, y, z, "d:gravats[taille=%s]" % t)
    for x, z, y in ((19, 22, -2), (21, 21, -2), (20, 14, 3), (19, 15, 3)):
        if v.libre(x, y, z):
            v.pose(x, y, z, "hanging_roots")
    objet(v, 22, C + 6, 30, "t5_caisse_munitions_lourdes", "west")
    objet(v, 18, C + 11, 23, "t4_sac_a_dos", "east")
    objet(v, 22, 4, 8, "t4_rations", "west")
    objet(v, 18, 4, 9, "d:lit_camp_militaire", "south")


def m_dortoirs(v, S):
    s = S["dortoir1"]
    for z in (1, 4, 9, 12):
        lit_superpose(v, s.x0 + 1, C + 1, s.z0 + z, "east") if z != 4 else None
        lit_superpose(v, s.x1 - 1, C + 1, s.z0 + z, "west")
        if z != 4:
            s.adosse("o", z + 1, "casier_militaire" if z != 9 else "t1_vestiaire")
        s.adosse("e", z + 1, "casier_militaire" if z != 12 else "t4_cantine") if z != 9 else s.adosse("e", z + 1, "t4_cantine_ouverte")
    s.a(1, 3, "c:matelas") if False else None
    s.a(4, 5, "table_cuisine", "south")
    s.a(4, 4, "d:chaise_metal", "south")
    s.a(5, 6, "chaise_bois_renversee", "north")
    s.adosse("s", 5, "d:radiateur_mural")
    s.adosse("s", 3, "tableau_liege", haut=2)
    s.a(6, 11, "t1_tas_vetements", "south")
    s.adosse("n", 2, "t4_paquetage")
    s.adosse("n", 8, "t4_sac_marin")
    s.a(5, 9, "papiers_au_sol", "south")
    s.tubes([(5, 2), (5, 7), (5, 12)], "AEA")
    s = S["dortoir2"]
    for z in (1, 4, 10, 13):
        if z != 10:
            lit_superpose(v, s.x0 + 1, C + 1, s.z0 + z, "east")
        lit_superpose(v, s.x1 - 1, C + 1, s.z0 + z, "west") if z != 13 else None
    s.adosse("o", 2, "casier_militaire")
    s.adosse("o", 3, "casier_militaire")
    s.adosse("e", 2, "casier_militaire")
    s.adosse("e", 3, "t4_cantine_ouverte")
    s.adosse("e", 5, "casier_militaire")
    s.adosse("e", 11, "t4_cantine_officier")
    s.adosse("e", 12, "casier_militaire")
    s.adosse("s", 4, "table_cuisine")
    s.adosse("s", 7, "t4_sac_a_dos")
    s.a(4, 12, "d:chaise_metal", "south")
    s.a(3, 8, "bureau_renverse", "east") if False else None
    s.a(4, 7, "d:tache_sang[forme=trainee,pose=sol]", "south")
    s.adosse("n", 2, "t2_sac_sport")
    s.adosse("n", 7, "d:radiateur_mural")
    s.tubes([(4, 3), (4, 8), (4, 12)], "EAU")


def m_sanitaires(v, S):
    s = S["sanitaires"]
    X, Z = s.x0, s.z0
    for x in (3, 5, 7, 9):                                                       # toilettes : cabines sur le mur nord
        s.adosse("n", x, "toilettes" if x != 7 else "d:toilettes_sales")
    for x in (2, 4, 6, 8, 10):
        v.boite(X + x, C + 1, Z, X + x, C + 2, Z + 1, "white_terracotta")
    for x in (3, 5, 9):
        v.porte(X + x, C + 1, Z + 1, "d:porte_sanitaires", "south", ouverte=x == 5)
    for x in (1, 3, 5):                                                          # douches sur le mur sud
        s.adosse("s", x, "douche")
    for x in (0, 2, 4, 6):
        v.boite(X + x, C + 1, Z + 10, X + x, C + 2, Z + 10, "white_terracotta")
    for z in (3, 4, 5, 6, 7):                                                    # lavabos à l'est
        s.adosse("e", z, "lavabo_colonne" if z != 5 else "d:lavabo_sale")
        s.adosse("e", z, "miroir_mural", haut=2)
    s.adosse("e", 9, "t1_panier_linge")
    s.adosse("n", 11, "machine_a_laver")
    s.adosse("n", 12, "machine_a_laver")
    s.adosse("o", 2, "porte_serviettes", haut=2)
    s.adosse("o", 8, "t1_chariot_menage")
    s.a(6, 5, "d:siege_gare", "south")
    s.a(7, 5, "d:siege_gare", "south")
    s.tubes([(3, 4), (9, 4), (6, 8)], "AUE")


def m_chambre(v, S):
    s = S["chambre"]
    s.adosse("n", 1, "lit_simple")
    s.adosse("n", 3, "table_chevet")
    s.adosse("n", 5, "lit_simple")
    s.adosse("n", 7, "table_chevet")
    s.adosse("n", 9, "lit_defait")
    s.adosse("n", 12, "table_chevet")
    s.adosse("s", 1, "armoire_chambre")
    s.adosse("s", 3, "t2_commode")
    s.adosse("s", 5, "bureau_chambre")
    s.a(5, 6, "d:chaise_metal", "south")
    s.adosse("s", 8, "armoire_renversee")
    s.adosse("s", 11, "t2_valise")
    s.adosse("s", 12, "t4_cantine_officier")
    s.adosse("s", 5, "cadre_mural", haut=2)
    s.adosse("e", 4, "d:lavabo_sale")
    s.adosse("e", 4, "miroir_mural", haut=2)
    s.tubes([(3, 4), (9, 4)], "EA")


def m_repos(v, S):
    s = S["repos"]
    s.adosse("n", 1, "t1_canape")
    s.adosse("n", 4, "canape_use")
    s.a(2, 2, "table_basse", "south")
    s.adosse("n", 7, "bibliotheque")
    s.adosse("n", 8, "bibliotheque")
    s.adosse("n", 9, "bibliotheque")
    s.a(8, 1, "bibliotheque_renversee", "south") if False else None
    s.adosse("n", 11, "t1_fauteuil")
    s.adosse("s", 2, "meuble_tele")
    s.adosse("s", 5, "plante_morte")
    s.adosse("s", 7, "c:juke_box") if False else None
    s.adosse("s", 9, "t1_distributeur_snacks")
    s.adosse("s", 10, "t2_casier_vin")
    v.boite(s.x0 + 7, C + 1, s.z0 + 4, s.x0 + 9, C + 1, s.z0 + 5, "dark_oak_slab[type=top]")      # billard
    v.boite(s.x0 + 7, C + 1, s.z0 + 4, s.x0 + 9, C + 1, s.z0 + 5, "lime_wool")
    s.adosse("e", 2, "tableau_liege", haut=2)
    s.adosse("e", 6, "t2_buffet")
    s.a(11, 5, "tabouret_bar", "south")
    s.tubes([(3, 4), (9, 4)], "AE")


def m_machines(v, S):
    """Eau (cuves, pompes) et groupe électrogène (deux moteurs, tableau, gazole)."""
    s = S["eau"]
    for x in (0, 3, 6):
        s.adosse("n", x, "cuve_inox")
    for x in range(0, 9):
        v.pose(s.x0 + x, C + 3, s.z0, "d:conduit") if v.libre(s.x0 + x, C + 3, s.z0) else None
    s.adosse("o", 5, "pompe_industrielle")
    s.adosse("o", 6, "pompe_industrielle")
    s.adosse("o", 8, "vanne_volant")
    s.a(3, 5, "d:pompe_hydraulique", "south")
    s.a(6, 5, "d:pompe_hydraulique", "south")
    for x in (3, 6):
        v.boite(s.x0 + x, C + 1, s.z0 + 3, s.x0 + x, C + 1, s.z0 + 4, "u:tuyau[axis=z]")
        v.pose(s.x0 + x, C + 2, s.z0 + 4, "u:vanne[facing=south]")
    s.adosse("s", 1, "t2_caisse_outils")
    s.adosse("s", 7, "t2_servante")
    s.adosse("e", 1, "t5_reservoir_souple")
    s.adosse("e", 8, "d:extincteur_mural", haut=2)
    s.tubes([(2, 7), (7, 7), (4, 3)], "AEU")
    s = S["groupe"]
    s.adosse("n", 1, "moteur_diesel")
    s.adosse("n", 4, "moteur_diesel")
    s.a(8, 2, "u:generateur", "south")
    s.adosse("e", 4, "transformateur")
    for z in (7, 8, 9):
        s.adosse("e", z, "armoire_electrique" if z != 8 else "armoire_electrique_ouverte")
    s.adosse("o", 1, "t5_groupe_electrogene")
    s.adosse("o", 7, "t4_futs")
    s.adosse("o", 9, "t4_jerricans")
    s.adosse("s", 1, "d:fut_renverse")
    s.adosse("s", 3, "t2_etabli")
    s.adosse("s", 9, "t3_extincteurs")
    s.dallage(1, 3, 10, 3, RAYURES)
    s.a(4, 6, "cables_au_sol", "south")
    s.a(6, 5, "cables_au_sol", "east")
    s.tubes([(2, 5), (9, 5), (5, 8)], "AEA")


MEUBLES = [m_couloirs, m_hall, m_sas, m_vestibule, m_garde, m_decontamination, m_soins, m_chambree, m_briefing, m_filtres, m_armurerie, m_equipement, m_quais,
           m_palier_b, m_bureaux, m_conference, m_secretariat, m_archives, m_serveurs, m_transmissions,
           m_commandement, m_foyer, m_refectoire, m_cuisine, m_vivres, m_effondre, m_secours, m_dortoirs, m_sanitaires, m_chambre, m_repos, m_machines]
