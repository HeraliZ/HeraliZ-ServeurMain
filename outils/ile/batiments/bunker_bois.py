"""Bunker des Bois : poste de commandement de la guerre froide sous une colline boisée.

Trois niveaux (planchers à -4, -10, -16) : A accès et défense, B commandement (serveurs, archives, bureaux, transmissions), C vie et technique ; salle de
commandement sur B et C. Trois descentes : grand escalier (sud), escalier nord-ouest, monte-charge nord-est (échelle). On entre par l'écluse ronde (carte) ; la
galerie de secours part du niveau C et sort au nord de la colline par une bouche à 3 blocs du sol : on en saute, on n'y remonte pas.
L'histoire : l'alerte, les portes fermées sur ceux qui arrivaient trop tard, puis la garnison qui se barricade contre ce qui était déjà dedans."""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import blocs as B  # noqa: E402
from registre import batiment  # noqa: E402
from volume import VEC  # noqa: E402
from _bunker import (Salle, passage, porte, garde, lit_superpose, bruit, butte_fine, couloirs, escalier_droit, objet, ossature, grille, vitre, planter, nervures, panneau, suspension, rallumer, eclairer_noirs, alleger, clarte)  # noqa: E402
from _salles import porte_bunker  # noqa: E402
from _degats import plancher_effondre, tas  # noqa: E402

A, BB, C = -4, -10, -16                      # planchers des trois niveaux
BETON, BRUT = "d:beton_banche", "c:beton_bunker"
RAYURES, LARME = "magenta_concrete", "d:tole_larmee"
CLAIR, BLANC, VERT, BLEU = "d:enduit_blanc_use", "d:enduit_blanc", "d:beton_peint_vert", "d:beton_peint_bleu"          # murs clairs ; soubassement peint : vert aux niveaux 1 et 3, bleu au niveau 2
DALLES = "d:plafond_dalles"
MARCHE = "polished_deepslate_stairs"
CARREAU = dict(mur="d:carrelage_blanc", bas="d:carrelage_blanc", sol="d:carrelage_vert", plafond=DALLES)
SOIN = dict(mur=BLANC, bas="d:carrelage_blanc", sol="d:carrelage_vert", plafond=DALLES)
TECHNIQUE = dict(mur=BRUT, bas=None, sol="smooth_stone", plafond=BRUT)
BUREAU = dict(mur=BLANC, bas="c:lambris", sol="d:parquet_sombre", plafond="d:plafond_dalles")
ARCHIVE = dict(mur=CLAIR, bas=BLEU, sol="d:linoleum_gris", plafond=DALLES)
SOMBRES = ("Armurerie", "Réserve effondrée", "Départ de la galerie de secours", "Galerie de secours", "Chambrée de la garde", "Microfilms")
CLAIRES = ("Hall d'accueil", "Salle des serveurs", "Archives 1", "Archives 2", "Salle de commandement", "Palier B", "Foyer")
SERVEUR = dict(mur="d:mur_serveurs", bas=None, sol="d:sol_technique", plafond=DALLES)


@batiment("bunker_bois", "bunker", (100, 40, 154), niveau=5, zones=("bunker_bois",), cave=18, unique=True, variantes=1,
          note="bunker de commandement sous sa colline boisée ; entrée au sud (carte) ; sortie de secours au nord : on en sort, on n'y entre pas")
def bunker_bois(v, alea, o):
    v.boite(16, -17, 40, 83, 2, 105, BETON)              # la masse : tout est creusé dedans
    v.boite(16, -4, 106, 83, 2, 112, BETON)
    S = {}
    gros_oeuvre(v, S)
    if not o.get("vide"):
        for m in MEUBLES:
            m(v, S)
        for m in FINITIONS:
            m(v, S)
        scenes(v, S)
        alleger(v, 87, garder=("t6",))                                           # le butin reste le même quoi que posent les scènes communes
        for p in v.notes["pieces"]:                       # pannes de courant : jamais au point de ne plus rien lire là où l'on passe
            if p["nom"] and p["nom"] not in SOMBRES:
                rallumer(v, (*p["p"], p["q"][0], max(p["q"][1], p["p"][1] + 5), p["q"][2]), 4.0 if p["nom"] in CLAIRES else 5.0)

        def tube(x, y, z, h):
            v.pose(x, y, z, "d:neon_plafonnier[facing=%s]" % ("east" if (x + z) % 2 else "south"))
            return True
        v.notes["lampes_ajoutees"] = eclairer_noirs(v, 3, tube, boite=(17, -17, 41, 82, 2, 118))
    dehors(v, alea)
    colline(v, alea, arbres=not o.get("nue"))
    if not o.get("vide"):
        clarte(v, CLARTES)
    v.notes["sol"] = "enterre"


# clarté d'ambiance entre les lampes : le laboratoire et les soins blancs, les bureaux et l'armurerie bien lisibles, les serveurs et les dortoirs plus sombres (8 ailleurs)
CLARTES = {"Laboratoire": 12, "Infirmerie": 12, "Salle de soins": 12, "Douches": 12, "Sanitaires": 11, "Cuisine": 11, "Hall": 11, "Salle de commandement": 11, "Bureau mis à sac": 9, "Bureau": 10,
           "Contrôle": 10, "Vestiaire": 10, "Poste de garde": 10, "Salle de briefing": 10, "Armurerie": 10, "Magasin": 10, "Salle de conférence": 10, "Secrétariat": 10, "Archives": 10,
           "Pupitre": 10, "Transmissions": 10, "Foyer": 10, "Réfectoire": 10, "Réserve de vivres": 10, "Chambre des": 10, "Salle de repos": 10, "Atelier": 10, "Sas": 10,
           "Couloir": 9, "Microfilms": 9, "Salle des serveurs": 9, "Dortoir": 9, "Chambrée": 9, "Quai": 9, "Palier": 9, "Eau": 9, "Groupe": 9, "Vestibule": 9, "Filtration": 9}


def scenes(v, S):
    """Pièces encore nues, remplies par les scènes communes (elles respectent ce qui est déjà posé et laissent une allée)."""
    from _scenes import archives, dortoir, piece_de, reserve
    c = lambda k: ((S[k].x0 + S[k].x1) // 2, S[k].f + 1, (S[k].z0 + S[k].z1) // 2)  # noqa: E731

    def boite(k):
        s = S[k]
        return s.x0, s.f + 1, s.z0, s.x1 - s.x0 + 1, s.z1 - s.z0 + 1
    del c, piece_de
    dortoir(v, *boite("chambree"), niveau=4, style="militaire", butin=1, vider=True)
    reserve(v, *boite("effondre"), themes=("conserves", "atelier"), niveau=4, butin=1)
    archives(v, *boite("secours"), theme="militaire", niveau=4, butin=1, desordre=2, dense=0.7)
    reserve(v, *boite("quai_a"), themes=("militaire", "atelier"), niveau=4, butin=1, dense=0.7)


# ================================================================================================ gros œuvre
def gros_oeuvre(v, S):
    # ---------------------------------------------------------------- couloirs
    S["ca"] = couloirs(v, A, [(33, 42, 35, 96), (64, 42, 66, 96), (33, 55, 66, 57)], mur=CLAIR, bas=VERT, sol="d:linoleum_gris", plafond=BETON, nom="Couloir A")
    S["cb"] = couloirs(v, BB, [(33, 42, 35, 86), (64, 42, 66, 86), (33, 55, 66, 57), (33, 84, 66, 86)], mur=CLAIR, bas=BLEU, sol="d:linoleum_gris", plafond=DALLES, nom="Couloir B")
    S["cc"] = couloirs(v, C, [(33, 42, 35, 86), (64, 42, 66, 86), (33, 55, 66, 57), (33, 84, 66, 86)], mur=CLAIR, bas=VERT, sol="d:linoleum_gris", plafond=BETON, nom="Couloir C")

    # ---------------------------------------------------------------- niveau A : accès et défense
    S["hall"] = Salle(v, 40, 80, 59, 99, A, 5, mur=CLAIR, bas=VERT, sol="smooth_stone", plafond=BETON, nom="Hall d'accueil")
    S["sas"] = Salle(v, 43, 102, 56, 110, A, 5, mur=BETON, bas="c:blindage", sol="d:beton_piste", plafond=BETON, nom="Sas")
    S["garde"] = Salle(v, 59, 101, 68, 110, A, 4, mur=CLAIR, bas=VERT, sol="d:linoleum_gris", plafond=BETON, nom="Poste de garde")
    S["deshabillage"] = Salle(v, 31, 102, 40, 110, A, 4, **CARREAU, nom="Contrôle et déshabillage")
    S["douches"] = Salle(v, 20, 102, 28, 110, A, 3, **CARREAU, nom="Douches de décontamination")
    S["habillage"] = Salle(v, 18, 90, 30, 99, A, 4, sol="d:linoleum_gris", mur=BLANC, bas="d:carrelage_vert", plafond=DALLES, nom="Vestiaire propre")
    S["soins"] = Salle(v, 18, 75, 30, 84, A, 4, **SOIN, nom="Salle de soins")
    S["infirmerie"] = Salle(v, 18, 60, 30, 72, A, 4, **SOIN, nom="Infirmerie")
    S["chambree"] = Salle(v, 18, 42, 23, 52, A, 4, sol="d:linoleum_vert", mur=CLAIR, bas=VERT, plafond=BETON, nom="Chambrée de la garde")
    S["briefing"] = Salle(v, 38, 60, 61, 77, A, 4, mur=BLANC, bas="c:lambris", sol="d:moquette_grise", plafond="d:plafond_dalles", nom="Salle de briefing")
    S["filtres"] = Salle(v, 38, 42, 47, 52, A, 4, mur=BRUT, bas=None, sol=LARME, plafond=BRUT, nom="Filtration de l'air")
    S["labo"] = Salle(v, 50, 42, 61, 52, A, 4, mur="d:panneau_polaire_blanc", bas="d:carrelage_blanc", sol="d:carrelage_blanc", plafond="d:panneau_polaire_blanc", nom="Laboratoire d'analyse")
    S["armurerie"] = Salle(v, 69, 80, 81, 96, A, 4, mur=CLAIR, bas=VERT, sol="light_blue_wool", plafond=BETON, nom="Armurerie")
    S["equipement"] = Salle(v, 69, 62, 81, 77, A, 4, mur=CLAIR, bas=VERT, sol="smooth_stone", plafond=BETON, nom="Magasin d'équipement")
    S["quai_a"] = Salle(v, 69, 42, 81, 57, A, 4, **TECHNIQUE, nom="Quai du monte-charge A")

    # ---------------------------------------------------------------- niveau B : commandement
    S["palier_b"] = Salle(v, 43, 89, 56, 97, BB, 4, mur=CLAIR, sol="smooth_stone", plafond=BETON, bas=BLEU, nom="Palier B")
    S["officiers"] = Salle(v, 20, 95, 40, 96, BB, 3, bas="c:lambris", sol="d:parquet_sombre", mur=BLANC, plafond=DALLES, nom="Couloir des officiers")
    S["bur1"] = Salle(v, 18, 89, 27, 92, BB, 3, **BUREAU, nom="Bureau du chef d'état-major")
    S["bur2"] = Salle(v, 30, 89, 40, 92, BB, 3, **BUREAU, nom="Bureau des officiers")
    S["bur3"] = Salle(v, 18, 99, 30, 103, BB, 4, mur="d:papier_peint_rayures", bas="c:lambris", sol="red_wool", plafond="d:plafond_dalles", nom="Bureau du commandant")
    S["bur4"] = Salle(v, 33, 99, 40, 103, BB, 3, **BUREAU, nom="Bureau mis à sac")
    S["conference"] = Salle(v, 59, 89, 70, 103, BB, 4, mur=BLANC, bas="c:lambris", sol="d:moquette_grise", plafond=DALLES, nom="Salle de conférence")
    S["secretariat"] = Salle(v, 73, 89, 81, 103, BB, 4, mur=BLANC, bas=BLEU, sol="d:linoleum_vert", plafond="d:plafond_dalles", nom="Secrétariat")
    S["arch1"] = Salle(v, 18, 55, 30, 70, BB, 4, **ARCHIVE, nom="Archives 1")
    S["arch2"] = Salle(v, 18, 73, 30, 86, BB, 4, **ARCHIVE, nom="Archives 2")
    S["microfilms"] = Salle(v, 18, 42, 23, 52, BB, 4, **ARCHIVE, nom="Microfilms")
    S["serveurs"] = Salle(v, 69, 55, 81, 77, BB, 4, **SERVEUR, nom="Salle des serveurs")
    S["onduleurs"] = Salle(v, 69, 80, 81, 86, BB, 4, **SERVEUR, nom="Pupitre des techniciens")
    S["transmissions"] = Salle(v, 38, 42, 51, 52, BB, 4, mur=CLAIR, bas=BLEU, sol="d:sol_technique", plafond=DALLES, nom="Transmissions")
    S["chiffre"] = Salle(v, 54, 42, 61, 52, BB, 4, mur=CLAIR, bas=BLEU, sol="d:sol_technique", plafond=DALLES, nom="Bureau du chiffre")
    S["quai_b"] = Salle(v, 69, 42, 81, 52, BB, 4, **TECHNIQUE, nom="Quai du monte-charge B")

    # ---------------------------------------------------------------- niveau C : vie et technique
    S["foyer"] = Salle(v, 43, 89, 56, 97, C, 4, mur=CLAIR, sol="smooth_stone", plafond=BETON, bas=VERT, nom="Foyer")
    S["refectoire"] = Salle(v, 18, 89, 40, 103, C, 4, sol="d:linoleum_gris", mur=BLANC, bas=VERT, plafond=DALLES, nom="Réfectoire")
    S["cuisine"] = Salle(v, 18, 77, 30, 86, C, 4, mur="d:carrelage_blanc", bas="d:carrelage_blanc", sol="d:carrelage_vert", plafond=DALLES, nom="Cuisine")
    S["vivres"] = Salle(v, 18, 66, 30, 74, C, 4, mur="d:panneau_polaire_blanc", bas="d:panneau_polaire_blanc", sol=LARME, plafond="d:panneau_polaire_blanc", nom="Réserve de vivres")
    S["effondre"] = Salle(v, 18, 55, 30, 63, C, 4, **TECHNIQUE, nom="Réserve effondrée")
    S["secours"] = Salle(v, 18, 42, 23, 52, C, 4, mur=BRUT, bas=None, sol="smooth_stone", plafond=BRUT, nom="Départ de la galerie de secours")
    S["dortoir1"] = Salle(v, 59, 89, 69, 103, C, 4, sol="d:linoleum_vert", mur=CLAIR, bas=BLEU, plafond=BETON, nom="Dortoir 1")
    S["dortoir2"] = Salle(v, 72, 89, 81, 103, C, 4, sol="d:linoleum_vert", mur=CLAIR, bas=BLEU, plafond=BETON, nom="Dortoir 2")
    S["sanitaires"] = Salle(v, 69, 76, 81, 86, C, 3, **CARREAU, nom="Sanitaires")
    S["chambre"] = Salle(v, 69, 66, 81, 73, C, 3, **BUREAU, nom="Chambre des officiers")
    S["repos"] = Salle(v, 69, 55, 81, 63, C, 4, mur=BLANC, bas="c:lambris", sol="d:moquette_grise", plafond=DALLES, nom="Salle de repos")
    S["quai_c"] = Salle(v, 69, 42, 81, 52, C, 4, **TECHNIQUE, nom="Atelier et fond du monte-charge")
    S["eau"] = Salle(v, 38, 42, 47, 52, C, 4, mur=BRUT, bas=None, sol=LARME, plafond=BRUT, nom="Eau et pompes")
    S["groupe"] = Salle(v, 50, 42, 61, 52, C, 4, mur=BRUT, bas=None, sol="smooth_stone", plafond=BRUT, nom="Groupe électrogène")

    # ---------------------------------------------------------------- salle de commandement : B et C
    S["commandement"] = Salle(v, 38, 60, 61, 81, C, 10, mur=CLAIR, bas=BLEU, sol="d:linoleum_gris", plafond=BETON, nom="Salle de commandement")
    v.murs(37, C + 2, 59, 62, C + 2, 82, "c:blindage")
    v.boite(38, BB - 1, 75, 61, BB, 81, BETON)            # galerie de l'état-major : plancher à BB
    v.boite(38, BB, 76, 61, BB, 81, "lime_wool")

    escaliers(v)
    portes(v, S)
    monte_charge(v)
    galerie(v)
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
    for z, n in ((88, 1), (89, 2), (90, 3), (91, 4), (92, 5)):                   # plein sous la dernière volée
        v.boite(48, C + 1, z, 51, C + n, z, BETON)
    # escalier nord-ouest : x 26..30, deux volées tête-bêche séparées par un mur
    for f, h in ((A, 4), (BB, 4), (C, 4)):
        Salle(v, 26, 42, 30, 52, f, h, mur=BRUT, bas="d:mur_prison_bas", sol="smooth_stone", plafond=BRUT, nom="")
    v.boite(26, BB, 44, 27, A, 49, "air")
    v.boite(29, C, 44, 30, BB, 49, "air")
    v.boite(26, BB + 1, 44, 27, BB + 1, 49, BETON)
    escalier_droit(v, 26, 27, 44, 49, BB, A, MARCHE)
    v.boite(26, BB + 1, 50, 30, BB + 4, 52, BRUT)          # B : rien derrière la volée
    v.boite(28, BB + 1, 44, 28, BB + 4, 49, BRUT)
    for i, z in enumerate(range(44, 50)):                  # plein sous les volées
        if i:
            v.boite(26, BB, z, 27, BB + i, z, BETON)
        v.boite(29, C, z, 30, C + 5 - i, z, BETON)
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
    porte(v, 30, 106, A, "o", BU)
    porte(v, 24, 101, A, "n", BU)
    porte(v, 31, 92, A, "e", BU, cote=1)
    porte(v, 57, 109, A, "e", BU, **G)                                           # sas -> garde
    porte(v, 65, 100, A, "n", BU, prof=4, cote=0, **G)
    porte(v, 32, 66, A, "o", OF)
    porte(v, 32, 80, A, "o", OF)
    porte(v, 24, 73, A, "s", OF)
    porte(v, 32, 51, A, "o", BU)                                                 # escalier nord-ouest
    porte(v, 25, 51, A, "o", ME)
    porte(v, 44, 54, A, "n", BU)
    porte(v, 57, 54, A, "n", BU)
    porte(v, 48, 49, A, "e", BU)                                                 # filtration -> labo
    vitre(v, 51, 53, 55, 54, A + 2, A + 3)                                       # le labo se voit du couloir
    porte(v, 67, 88, A, "e", BU)
    porte(v, 67, 70, A, "e", ME)
    passage(v, 67, 49, 68, 51, A, 3, sol=RAYURES)
    vitre(v, 57, 103, 58, 107, A + 2, A + 3)                                     # le poste de garde surveille le sas
    vitre(v, 31, 62, 32, 64, A + 2, A + 3)                                       # infirmerie
    # ---- B
    passage(v, 41, 95, 42, 96, BB, 3, sol="d:parquet_sombre")
    porte(v, 23, 94, BB, "n", OF)
    porte(v, 35, 94, BB, "n", OF)
    porte(v, 25, 97, BB, "s", OF)
    porte(v, 36, 97, BB, "s", OF, ouverte=True)
    porte(v, 22, 87, BB, "s", OF)                                                # archives 2 -> bureau 1
    porte(v, 38, 87, BB, "s", OF)                                                # couloir -> bureau 2
    porte(v, 65, 87, BB, "s", ME, double=True)                                   # conférence
    porte(v, 57, 95, BB, "e", ME)
    vitre(v, 57, 90, 58, 93, BB + 2, BB + 3)
    porte(v, 71, 100, BB, "e", OF)
    porte(v, 77, 87, BB, "s", OF)
    porte(v, 67, 83, BB, "e", ME)
    porte(v, 79, 79, BB, "n", ME)
    vitre(v, 70, 78, 76, 79, BB + 2, BB + 3)                                     # les techniciens voient les baies
    passage(v, 67, 65, 68, 67, BB, 3, sol="d:sol_technique")                     # serveurs, porte arrachée
    porte(v, 32, 64, BB, "o", ME)
    porte(v, 32, 80, BB, "o", ME)
    passage(v, 23, 71, 25, 72, BB, 3, sol="polished_deepslate")
    porte(v, 20, 54, BB, "n", OF)                                                # archives 1 -> microfilms
    porte(v, 25, 42, BB, "o", ME, cote=0)
    porte(v, 32, 43, BB, "o", BU)
    porte(v, 45, 54, BB, "n", BU)
    vitre(v, 47, 53, 50, 54, BB + 2, BB + 3)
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
        v.vide(77, f + 1, 47, 79, f + 3, 47)                                     # baie palière au sud
        v.boite(77, f, 47, 79, f, 47, RAYURES)
        v.boite(77, f + 4, 47, 79, f + 4, 47, RAYURES)
    for y in range(C + 1, A + 5):
        v.pose(80, y, 45, "d:echelle_jaune[facing=west]")
    for f in (A, BB):                                                             # palier d'un bloc : on passe de la baie à l'échelle
        v.boite(79, f, 46, 80, f, 46, LARME)
    for y in range(BB - 1, A + 5):                                                # les câbles de la cabine
        v.pose(77, y, 43, "chain[axis=y]")


GALERIE = [(41, 37, 0), (36, 32, 5), (31, 29, 0), (28, 24, 5), (23, 21, 0), (20, 16, 5), (15, 14, 0), (13, 10, 4), (9, 6, 0)]


def galerie(v):
    """Galerie de secours : x 19..21, part du niveau C et monte vers le nord jusqu'à la bouche de sortie (plancher à 3, sol dehors à 0)."""
    f = C
    for z0, z1, dh in GALERIE:
        for k, z in enumerate(range(z0, z1 - 1, -1)):
            y = f + (k + 1 if dh else 0)
            v.boite(17, y - 1, z, 23, y + 5, z, BRUT)
            v.vide(18, y + 1, z, 22, y + 3 + (1 if dh == 0 else 0), z)
            v.boite(18, y, z, 22, y, z, "smooth_stone" if not dh else BRUT)
            if dh:
                v.boite(19, y, z, 21, y, z, "%s[facing=north,half=bottom]" % MARCHE)
                v.vide(19, y + 4, z, 21, y + 4, z)
        f += dh
    v.boite(17, C + 1, 40, 23, C + 4, 41, BRUT)
    passage(v, 19, 40, 21, 41, C, 3, sol="smooth_stone")
    # bouche de sortie : un bloc de béton qui dépasse du talus, grille arrachée
    v.boite(16, -3, 5, 24, 8, 5, BETON)
    v.vide(19, 4, 5, 21, 6, 5)
    v.boite(18, 7, 3, 22, 7, 4, BETON)                                           # auvent : on n'y entre pas non plus par le dessus
    v.pose(18, 6, 4, BETON); v.pose(22, 6, 4, BETON)
    v.pose(19, 6, 5, "iron_bars")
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
    v.boite(46, A + 1, 111, 53, A + 5, 111, BRUT)                                # l'écluse est prise dans un cadre de béton boulonné
    porte_bunker(v, 50, A + 1, 111, "south", "bois")
    for z in range(118, 139):
        s, demi = niveau_tunnel(z)
        v.boite(45, s - 1, z, 54, s + 7, z, BETON)
        v.vide(47, s + 1, z, 52, s + 5, z)
        v.boite(47, s, z, 52, s, z, "smooth_stone" if not demi else BETON)
        if demi:
            v.boite(47, s + 1, z, 52, s + 1, z, "smooth_stone_slab[type=bottom]")
    for z in (120, 125, 130, 135):                                               # nervures
        s, demi = niveau_tunnel(z)
        for x in (47, 52):
            v.boite(x, s + 1, z, x, s + 5, z, BRUT)
        v.boite(48, s + 5, z, 51, s + 5, z, BRUT)
    # portail
    v.boite(38, -3, 137, 61, 9, 138, BETON)
    v.vide(47, 1, 137, 52, 5, 138)
    v.boite(47, 0, 137, 52, 0, 138, RAYURES)
    v.vide(40, 1, 139, 59, 13, 153)
    v.boite(43, 7, 139, 56, 7, 141, BETON)                                       # casquette
    v.boite(43, 8, 139, 56, 8, 139, BETON)
    for x0, x1 in ((45, 46), (53, 54)):
        v.boite(x0, 1, 139, x1, 6, 139, BRUT)
    # cour en tranchée entre deux murs qui descendent avec le talus
    v.boite(40, 0, 139, 59, 0, 153, "black_wool")
    for z in range(139, 152):
        h = max(1, 9 - (z - 138) * 2 // 3)
        for x in (38, 39, 60, 61):
            v.boite(x, -3, z, x, h, z, BETON)
        if z % 4 == 1:                                                           # contreforts
            for x in (40, 59):
                v.boite(x, 1, z, x, max(1, h - 1), z, BETON)
    v.entree(49, 150, "south")


# ================================================================================================ dehors
def dehors(v, alea):
    """Cour : guérite, barrière, sacs de sable, projecteurs, véhicule abandonné ; portail blindé resté entrouvert ; cheminées d'aération sur la colline."""
    # portail blindé coulissant : deux vantaux sur leur rail, écartés
    v.boite(41, 6, 139, 58, 6, 139, "d:tole_larmee")
    for x0, x1 in ((42, 44), (55, 57)):
        v.boite(x0, 1, 139, x1, 5, 139, "c:blindage")
    for x in (44, 55):
        pass
    for x in (45, 54):
        v.pose(x, 5, 140, "c:lampe_grillagee[facing=south,lit=true]")
        v.pose(x, 3, 140, "d:panneau_danger[facing=south]")
    # guérite
    v.piece(54, 0, 146, 58, 4, 150, mur=BETON, sol="smooth_stone", plafond=BETON)
    v.boite(54, 2, 147, 54, 3, 149, "air")
    v.boite(54, 2, 147, 54, 2, 149, "glass_pane")
    v.boite(55, 2, 146, 57, 2, 146, "glass_pane")
    v.boite(53, 4, 145, 59, 4, 151, "smooth_stone_slab[type=bottom]")
    v.boite(54, 4, 146, 58, 4, 150, BETON)
    v.porte(56, 1, 150, "b:metal_door", "south", ouverte=True)
    objet(v, 55, 1, 147, "bureau_metal", "south")
    objet(v, 57, 1, 149, "t4_poste_radio", "west")
    objet(v, 56, 1, 148, "chaise_bureau_renversee", "east")
    # barrière et chicane
    for x in (46, 47, 48, 49):
        objet(v, x, 1, 148, "d:barrage_routier", "south") if x != 48 else None
    for x, z, f in ((42, 143, "south"), (43, 143, "south"), (44, 143, "south"), (52, 142, "south"), (53, 142, "south"), (51, 142, "south")):
        objet(v, x, 1, z, "sacs_sable", f)
    for x, z in ((41, 150), (43, 151), (57, 143)):
        objet(v, x, 1, z, "u:herisson", "south")
    objet(v, 43, 1, 147, "vehicules_pick_up", "north")
    objet(v, 50, 1, 151, "d:gravats[taille=petit]")
    for x in (41, 58):
        v.pose(x, 1, 141, "u:lampadaire_pied[facing=south]")
        for y in (2, 3, 4):
            v.pose(x, y, 141, "u:lampadaire_mat[facing=south]")
        v.pose(x, 5, 141, "u:lampadaire_tete[facing=south]")
    # grillage le long des murs de la cour, là où l'on tomberait
    for z in range(139, 150):
        for x in (39, 60):
            y = max(1, 9 - (z - 138) * 2 // 3) + 1
            v.pose(x, y, z, "d:grillage")
    for x in range(39, 61):
        v.pose(x, 10, 138, "d:grillage")
    # cheminées d'aération : fermées, on ne passe pas
    for x, z in ((43, 47), (74, 70)):
        v.boite(x - 1, 3, z - 1, x + 1, 15, z + 1, BETON)
        v.boite(x - 1, 14, z - 1, x + 1, 14, z + 1, "iron_bars")
        v.boite(x, 14, z, x, 14, z, BRUT)
        v.boite(x - 1, 16, z - 1, x + 1, 16, z + 1, "smooth_stone_slab[type=bottom]")
    # antenne
    v.boite(64, 3, 49, 66, 13, 51, BETON)
    v.pose(65, 14, 50, "u:mat_antenne[facing=south]")


def relief(v, alea):
    """Hauteur du dessus de la colline (1.0 : le sol d'autour), [z, x]."""
    z, x = np.mgrid[0:v.p, 0:v.l].astype(float)
    ond = bruit(alea, (v.p, v.l), 26) * 5.0 + bruit(alea, (v.p, v.l), 12) * 1.8       # le pied de la colline ondule
    dx = np.maximum(np.maximum(24 - x, x - 75) + ond, 0) / 25
    dz = np.maximum(np.maximum(46 - z + ond, 0) / 25, np.maximum(z - 128, 0) / 24)
    k = np.clip(1 - np.sqrt(dx ** 2 + dz ** 2), 0, 1)
    h = 11.5 * k * k * (3 - 2 * k)
    d2 = np.sqrt(((x - 20) / 17) ** 2 + ((z - 20) / 17) ** 2) + ond / 40             # avancée de la galerie de secours
    k = np.clip(1.12 - d2, 0, 1)
    h = np.maximum(h, 8.5 * k * k * (3 - 2 * k))
    sommet = np.exp(-(((x - 58) / 26) ** 2 + ((z - 74) / 30) ** 2)) * 3.6 + np.exp(-(((x - 36) / 15) ** 2 + ((z - 100) / 17) ** 2)) * 1.8
    h += (sommet + bruit(alea, h.shape, 19) * 1.0 + bruit(alea, h.shape, 8) * 0.4) * np.clip(h / 6, 0, 1)
    bord = np.minimum(np.minimum(x, v.l - 1 - x), np.minimum(z, v.p - 1 - z))        # rien ne dépasse au bord du volume
    return 1 + h * np.clip(bord / 5, 0, 1)


def colline(v, alea, arbres=True):
    s = relief(v, alea)
    # la cour et la bouche de sortie sont taillées dans le talus
    z, x = np.mgrid[0:v.p, 0:v.l]
    mur = np.maximum(1.0, 9.6 - (z - 138) * 2 / 3)                               # dessus des murs de la cour
    e = np.maximum(0, np.maximum(38 - x, x - 61))
    zone = (z >= 137) & (e < 14)
    lim = np.maximum(1.0, mur - e * 0.12)
    s = np.where(zone, np.minimum(np.maximum(s, np.where(e < 6, mur - 0.4 - e * 0.45, 0)), lim), s)
    s[139:, 38:62] = 0
    devant = (z <= 6) & (np.abs(x - 20) <= 5)
    s = np.where(devant, np.minimum(s, 1.0), s)
    s = np.where((z <= 8) & (np.abs(x - 20) <= 8), np.minimum(s, 1.0 + np.maximum(0, z - 3) * 0.9 + np.maximum(0, np.abs(x - 20) - 5) * 0.7), s)
    couvre = (z >= 40) & (z <= 112) & (x >= 16) & (x <= 83)                      # au moins trois blocs de terre sur le béton
    s = np.where(couvre, np.maximum(s, 6.2), s)
    pente = np.hypot(*np.gradient(s))
    g = bruit(alea, s.shape, 9) + bruit(alea, s.shape, 4) * 0.4
    mat = np.where(g > 0.35, 1, np.where(g < -1.15, 2, 0))
    mat = np.where((pente > 0.95) & (g < 0.2), 3, mat)
    dessus = butte_fine(v, s, mat, fond=-9)
    if not arbres:
        return
    permis = np.ones(s.shape, bool)
    permis[134:, 30:70] = False                                                  # l'entrée reste dégagée
    permis[:14, 8:33] = False                                                    # la sortie aussi
    permis &= (pente < 1.3)
    for cx, cz, r in ((43, 47, 4), (74, 70, 4), (65, 50, 4)):
        permis &= (x - cx) ** 2 + (z - cz) ** 2 > r * r
    v.notes["arbres"] = planter(v, alea, dessus, permis, {"chene": 5, "hetre": 4, "bouleau": 1.6, "pin": 2.2, "sapin": 1.5}, espace=4.4)


# ================================================================================================ mobilier : niveau A
def m_hall(v, S):
    s = S["hall"]
    for x, z in ((4, 4), (15, 4), (4, 14), (15, 14)):
        v.boite(s.x0 + x, A + 1, s.z0 + z, s.x0 + x, A + 5, s.z0 + z, BETON)
        v.pose(s.x0 + x, A + 1, s.z0 + z, "d:mur_prison_bas")
    for x in range(14, 19):
        s.a(x, 16, "comptoir_accueil", "north")
    s.a(14, 17, "comptoir_accueil", "west")
    s.a(16, 17, "chaise_bureau", "north")
    s.a(17, 18, "chaise_bureau_renversee", "east")
    s.adosse("s", -1, "classeur_metal")
    s.adosse("s", -4, "classeur_metal")
    s.adosse("s", 13, "tableau_liege", haut=2)
    for x in (2, 3, 4, 5):
        s.adosse("n", x, "d:carte_murale_tactique", haut=2)
        s.adosse("n", x, "d:carte_murale_tactique", haut=3)
    s.adosse("n", 9, "horloge_murale", haut=4)
    s.adosse("n", 1, "fontaine_eau")
    s.adosse("n", -2, "plante_morte")
    s.adosse("n", 13, "d:extincteur_mural", haut=2)
    for z in (2, 3, 4, 13, 14, 15):
        s.adosse("o", z, "d:siege_gare")
    s.adosse("e", 3, "d:siege_gare")
    s.adosse("e", 4, "d:siege_gare")
    s.adosse("e", 6, "d:radiateur_mural")
    s.adosse("e", 13, "photocopieur")
    s.adosse("s", 1, "plante_renversee")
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
    s.a(9, 14, "d:tache_sang[forme=trainee,pose=sol]", "south")
    panneau(s, "o", 2, 5, 2, 4, "d:panneau_synoptique")
    panneau(s, "e", 13, 17, 2, 4, "d:panneau_cadrans")
    s.adosse("e", 15, "d:chariot_repas")
    s.a(13, 6, "papiers_au_sol", "west")
    # au sol : allées claires du sas à l'escalier et vers les deux couloirs, seuils rayés
    s.dallage(8, 13, 11, 19, "d:beton_piste")
    s.dallage(0, 8, 6, 10, "d:beton_piste")
    s.dallage(13, 8, 19, 10, "d:beton_piste")
    s.dallage(7, 0, 12, 6, "d:beton_piste")
    s.dallage(8, 13, 11, 13, RAYURES)
    s.dallage(7, 6, 12, 6, RAYURES)
    for z in (7, 8, 9):
        for x, f in ((3, "west"), (4, "east")):
            pass
    for x, f in ((5, "north"), (6, "north"), (13, "north"), (14, "north")):
        s.a(x, 14 if x < 10 else 13, "d:siege_gare", f) if v.libre(s.x0 + x, A + 1, s.z0 + (14 if x < 10 else 13)) else None
    s.a(5, 12, "t2_valise", "south")
    # l'évacuation : brancards au nord-est, bagages et caisses abandonnés à l'ouest ; les allées claires restent libres
    for x, z, n, f in ((15, 5, "brancard_renverse", "east"), (18, 5, "pied_perfusion", "south"), (16, 6, "cartons_medicaux_eventres", "south"), (2, 5, "caisses_militaires_renversees", "south"),
                       (4, 6, "cartons_eventres", "west"), (2, 17, "cartons_archives", "south"), (4, 17, "chariot_linge", "south"), (3, 16, "t2_malle", "east"), (15, 11, "fauteuil_roulant_renverse", "west"),
                       (18, 11, "d:masque_gaz_au_sol", "south"), (1, 11, "chaise_bois_renversee", "south")):
        s.a(x, z, n, f)
    s.tubes([(2, 2), (6, 2), (10, 1), (13, 2), (17, 2), (2, 7), (17, 7), (6, 9), (13, 9), (2, 12), (17, 12), (2, 17), (6, 17), (10, 16), (13, 17), (17, 16)], "AAEADAEAEAAAAAEA")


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
    s.adosse("n", 11, "sacs_sable")
    s.adosse("n", 12, "sacs_sable")
    s.adosse("n", 13, "sacs_sable")
    s.adosse("s", 12, "d:panneau_danger", haut=2)
    s.adosse("s", 1, "d:panneau_danger", haut=2)
    s.a(11, 4, "d:masque_gaz_au_sol", "east")
    s.a(4, 5, "d:tache_sang[forme=trainee,pose=sol]", "south")
    for x in (2, 11):
        s.plafond(x, 4, "d:projecteur[pose=plafond]", "south")
    s.tubes([(4, 7), (9, 7), (4, 2), (9, 2), (2, 1), (11, 1), (4, 5)], "AUAAEAA")
    # l'écluse vue du dedans : montants rayés
    for x in (3, 10):
        pass


def m_vestibule(v, S):
    """Ceux qui sont arrivés trop tard : valises et sacs devant la porte fermée."""
    s = Salle.__new__(Salle)
    s.v, s.x0, s.z0, s.x1, s.z1, s.f, s.h = v, 43, 112, 56, 117, A, 5
    s.dallage(3, 0, 10, 1, RAYURES)
    s.adosse("n", 0, "t2_valises_anciennes")
    s.adosse("n", 1, "d:tache_sang[forme=main,pose=mur]", haut=2)
    s.adosse("n", 12, "d:tache_sang[forme=main,pose=mur]", haut=2)
    s.a(1, 1, "t1_valise_ouverte", "south")
    s.a(2, 3, "d:sac_mortuaire", "east")
    s.a(11, 2, "d:sac_mortuaire", "south")
    s.a(12, 2, "d:sac_mortuaire", "south")
    s.a(4, 4, "papiers_au_sol", "south")
    s.adosse("n", 13, "d:panneau_danger", haut=3)
    s.adosse("n", 0, "d:panneau_danger", haut=3)
    s.adosse("o", 4, "sacs_sable")
    s.adosse("o", 5, "sacs_sable")
    s.adosse("e", 5, "sacs_sable")
    for x in (2, 11):
        s.plafond(x, 1, "d:lampe_urgence")                                       # pas de lampe d'alarme ici : elle rougit tout l'écran jusqu'à 20 blocs
    s.tubes([(2, 4), (11, 4), (6, 4), (4, 0), (9, 0)], "AAUAA")                    # deux réglettes blanches contre la porte : le lecteur se lit toujours
    # le tunnel : un tube sur deux, un conduit le long de la voûte
    for z, e in ((119, "A"), (122, "E"), (126, "A"), (131, "R"), (137, "E")):
        n, d = niveau_tunnel(z)
        objet(v, 49, n + 5, z, {"A": "d:neon_plafonnier", "E": "d:neon_plafonnier_eteint", "R": "d:lampe_rouge_fixe[allume=true,facing=down]"}[e], "south")
    for z in range(118, 137):
        n, d = niveau_tunnel(z)
        if v.libre(52, n + 4, z):
            v.pose(52, n + 4, z, "d:conduit")
    objet(v, 48, 1, 134, "d:barrage_routier", "south")
    objet(v, 51, 1, 133, "chaise_bois_renversee", "south")
    objet(v, 52, A + 1, 119, "d:gravats[taille=petit]")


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
    s.adosse("e", 4, "ratelier_vide")
    s.adosse("e", 5, "ratelier_vide")
    s.adosse("e", 7, "t5_casier_militaire_ouvert")
    s.adosse("n", 3, "t4_gilets_pare_balles")
    s.adosse("n", 1, "d:lit_camp_militaire", recul=1)
    s.adosse("n", 8, "tableau_liege", haut=2)
    s.adosse("n", 6, "t4_bureau_militaire_renverse")
    s.a(5, 5, "table_tactique", "south")
    s.a(4, 5, "d:chaise_metal", "east")
    s.a(6, 6, "d:chaise_metal", "north")
    grille(s, 3, 2, "AEA EUE", sauf=((5, 2),))


def m_decontamination(v, S):
    s = S["deshabillage"]                                                        # 10 x 9 ; portes : est z 2, ouest z 4
    s.dallage(0, 4, 9, 4, LARME)
    s.adosse("n", 0, "d:fut_radioactif")
    s.adosse("n", 1, "d:fut_radioactif")
    s.adosse("n", 3, "d:combinaison_nrbc")
    s.adosse("n", 6, "bureau_metal")
    s.a(6, 1, "chaise_bureau", "north")
    s.adosse("n", 9, "d:panneau_danger", haut=2)
    for x in (0, 1, 2):
        s.adosse("s", x, "casier_militaire")
    s.adosse("s", 3, "casier_militaire_ouvert")
    s.adosse("s", 6, "d:siege_gare")
    s.adosse("s", 7, "d:siege_gare")
    s.adosse("s", 9, "poubelle_bureau")
    s.a(3, 6, "d:masque_gaz_au_sol", "south")
    s.adosse("e", 5, "d:extincteur_mural", haut=2)
    s.adosse("o", 1, "d:armoire_combinaisons")
    s.adosse("o", 2, "d:armoire_combinaisons")
    s.a(7, 5, "papiers_au_sol", "south")
    grille(s, 2, 2, "AE UA")
    s = S["douches"]                                                             # 9 x 9 ; portes : est z 4, nord x 4
    for x in (0, 2, 6, 8):
        s.adosse("n", x, "douche")
    for x in (0, 2, 4, 6, 8):
        s.adosse("s", x, "douche")
    for x in (1, 3, 5, 7):
        v.boite(s.x0 + x, A + 1, s.z1 - 1, s.x0 + x, A + 2, s.z1, "d:carrelage_blanc")
    for x in (1, 7):
        v.boite(s.x0 + x, A + 1, s.z0, s.x0 + x, A + 2, s.z0 + 1, "d:carrelage_blanc")
    s.dallage(1, 4, 7, 4, LARME)
    s.adosse("o", 3, "porte_serviettes", haut=2)
    s.adosse("o", 5, "d:siege_gare")
    grille(s, 2, 2, "AU EA")
    s = S["habillage"]
    for x in range(3, 10):                                                       # deux rangs de casiers dos à dos, bancs devant
        s.a(x, 3, "casier_militaire" if x not in (5, 8) else "casiers_ecole_ouverts", "north")
        s.a(x, 4, "casier_militaire" if x not in (4, 9) else "casiers_ecole_ouverts", "south")
    for x in (4, 5, 7, 8):
        s.a(x, 1, "d:siege_gare", "south")
        s.a(x, 6, "d:siege_gare", "north")
    for z in (0, 1, 2, 3):
        s.adosse("o", z, "casier_militaire")
    s.adosse("o", 6, "portant_vetements")
    s.adosse("s", 1, "etagere_archives_vide")
    s.adosse("s", 7, "t4_casier_militaire_ouvert")
    s.a(9, 8, "casier_militaire_tombe", "north")
    s.adosse("s", 10, "d:lavabo_sale")
    s.adosse("s", 11, "d:lavabo_sale")
    s.adosse("s", 10, "miroir_mural", haut=2)
    s.a(3, 7, "d:masque_gaz_au_sol", "west")
    grille(s, 3, 2, "AEA EUE")


def m_soins(v, S):
    s = S["infirmerie"]
    for i, z in enumerate((0, 3, 6, 9)):                                         # quatre lits à l'ouest
        if i == 2:
            s.adosse("o", z, "lit_hopital_renverse", recul=1)
        else:
            s.adosse("o", z, "lit_hopital")
        s.adosse("o", z + 1, ("pied_perfusion", "table_chevet", "pied_perfusion", "moniteur_medical")[i])
    s.a(3, 2, "paravent_hopital", "west")
    s.a(3, 8, "paravent_hopital", "west")
    s.a(5, 0, "lit_hopital", "south")                                            # deux au nord
    s.adosse("n", 6, "pied_perfusion")
    s.a(8, 0, "lit_hopital", "south")
    s.adosse("n", 9, "table_chevet")
    s.adosse("n", 11, "etagere_medicale")
    s.a(7, 4, "chariot_soins_renverse", "south")
    for z in (9, 10, 11):                                                        # bureau de l'infirmier
        s.a(9, z, "comptoir_accueil", "west")
    s.a(10, 10, "chaise_bureau", "west")
    s.adosse("s", 11, "classeur_ouvert")
    s.adosse("s", 12, "classeur_metal")
    s.adosse("e", 9, "soins2_loot_medical_3")
    s.adosse("s", 3, "d:lavabo_sale")
    s.adosse("s", 4, "d:lavabo_sale")
    s.adosse("s", 3, "miroir_mural", haut=2)
    s.a(7, 7, "fauteuil_roulant_renverse", "south")
    s.adosse("s", 8, "fauteuil_roulant")
    s.a(6, 5, "papiers_au_sol", "south")
    s.adosse("e", 8, "d:extincteur_mural", haut=2)
    grille(s, 3, 3, "AEA EUE AED")
    s = S["soins"]
    # bloc à l'ouest derrière une vitre, préparation à l'est
    for z in range(10):
        if z in (4, 5):
            continue
        v.boite(s.x0 + 7, A + 1, s.z0 + z, s.x0 + 7, A + 1, s.z0 + z, "d:mur_prison_bas")
        v.boite(s.x0 + 7, A + 2, s.z0 + z, s.x0 + 7, A + 3, s.z0 + z, "glass_pane")
        v.pose(s.x0 + 7, A + 4, s.z0 + z, "quartz_bricks")
    v.boite(s.x0 + 7, A + 4, s.z0 + 4, s.x0 + 7, A + 4, s.z0 + 5, "quartz_bricks")
    s.dallage(0, 0, 6, 9, "d:carrelage_vert")
    s.a(2, 4, "t5_table_operations", "south")
    s.plafond(2, 4, "lampe_operation")
    s.plafond(3, 4, "lampe_operation")
    s.a(4, 3, "moniteur_medical", "west")
    s.a(1, 3, "pied_perfusion", "south")
    s.a(3, 5, "d:tache_sang[forme=grande_flaque,pose=sol]", "south")
    s.adosse("o", 1, "armoire_pharmacie")
    s.adosse("o", 7, "soins5_armoire_pharmacie")
    s.adosse("n", 1, "paillasse_labo")
    s.adosse("n", 3, "paillasse_labo_cassee")
    s.adosse("s", 2, "lit_hopital")
    s.adosse("s", 5, "d:lavabo_sale")
    s.adosse("n", 8, "soins5_etagere_medicale")
    s.adosse("n", 10, "etagere_medicale_penchee")
    s.adosse("s", 8, "d:lavabo_sale")
    s.adosse("s", 9, "d:lavabo_sale")
    s.adosse("s", 10, "cartons_medicaux_eventres")
    s.adosse("s", 11, "poubelle_bureau")
    s.a(9, 4, "fauteuil_roulant", "south")
    s.tubes([(3, 1), (3, 7), (10, 2), (10, 7)], "EAAE")


def m_chambree(v, S):
    s = S["chambree"]
    for z in (0, 3, 6):
        lit_superpose(v, s.x0 + 1, A + 1, s.z0 + z, "east")
        s.adosse("o", z + 1, "casier_militaire") if z != 3 else s.adosse("o", z + 1, "t4_cantine")
    s.adosse("n", 4, "casier_militaire")
    s.adosse("n", 5, "casier_militaire")
    s.adosse("e", 2, "table_cuisine")
    s.a(4, 3, "d:chaise_metal", "east")
    s.a(3, 5, "chaise_bois_renversee", "west")
    s.adosse("e", 5, "tableau_liege", haut=2)
    s.adosse("s", 1, "d:radiateur_mural")
    s.a(3, 8, "papiers_au_sol", "south")
    grille(s, 2, 3, "AE EA AE")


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
    s.a(14, 2, "table_tactique", "south", haut=2)
    for r, z in enumerate((7, 9, 12, 14)):
        for x in list(range(3, 9)) + list(range(15, 21)):
            if (x * 7 + z * 5) % 11 == 0:
                s.a(x, z, "chaise_bois_renversee", "east")
            elif (x * 5 + z * 3) % 13 != 0:
                s.a(x, z, "d:chaise_metal", "north")
    s.a(11, 10, "d:gravats[taille=petit]")
    s.a(12, 11, "papiers_au_sol", "south")
    s.a(10, 7, "papiers_au_sol", "east")
    s.a(11, 13, "papiers_au_sol", "west")
    s.adosse("s", 2, "classeur_metal")
    s.adosse("s", 3, "classeur_metal")
    s.adosse("s", 19, "cartons_archives")
    s.adosse("s", 21, "photocopieur")
    s.adosse("o", 14, "plante_morte")
    s.a(13, 8, "dalle_plafond_tombee", "south")
    grille(s, 5, 3, "AEAEA EAUAE DEAEA")


def m_filtres(v, S):
    s = S["filtres"]
    for x in (1, 5):
        s.adosse("n", x, "cuve_inox")
    for x in range(1, 10):
        if v.libre(s.x0 + x, A + 4, s.z0 + 2):
            v.pose(s.x0 + x, A + 4, s.z0 + 2, "d:gaine_calorifugee")
    for x in (3, 7):
        for y in (2, 3, 4):
            if v.libre(s.x0 + x, A + y, s.z0):
                v.pose(s.x0 + x, A + y, s.z0, "d:gaine_calorifugee")
        for z in (0, 1):
            v.pose(s.x0 + x, A + 4, s.z0 + z, "d:gaine_calorifugee")
    for gx in (1, 5):
        for p, dx, dz in (("no", 0, 0), ("ne", 1, 0), ("so", 0, 1), ("se", 1, 1)):
            v.pose(s.x0 + gx + dx, A + 1, s.z0 + 4 + dz, "d:grand_groupe_ventilation[partie=%s]" % p)
        for y in (2, 3, 4):
            v.pose(s.x0 + gx, A + y, s.z0 + 4, "d:gaine_calorifugee")
        v.pose(s.x0 + gx, A + 4, s.z0 + 3, "d:gaine_calorifugee")
    s.adosse("n", 9, "armoire_electrique")
    s.adosse("o", 7, "vanne_volant")
    s.adosse("o", 9, "pompe_industrielle")
    s.adosse("e", 1, "armoire_electrique_ouverte")
    s.adosse("e", 4, "d:extincteur_mural", haut=2)
    s.adosse("e", 5, "etagere_atelier")
    s.adosse("e", 8, "touret_cable")
    s.adosse("s", 1, "etagere_atelier_penchee")
    s.a(4, 7, "gaine_tombee", "south")
    s.a(8, 6, "cables_au_sol", "south")
    grille(s, 2, 2, "EA AU")


def m_labo(v, S):
    """Laboratoire d'analyse : trois paillasses dos à dos sous les tubes, étagères de flacons dont une couchée, cuve à spécimen, verrerie brisée."""
    s = S["labo"]
    for z, n, f in ((3, "paillasse_labo", "north"), (4, "paillasse_labo", "south"), (6, "t5_paillasse_labo_cassee", "north"), (7, "paillasse_labo", "south")):
        s.a(3, z, n, f)
        s.a(5, z, "paillasse_labo" if z != 7 else "paillasse_labo_cassee", f)
    for x in range(3, 7):                                                        # étagère haute au-dessus de la paillasse
        pass
    s.a(4, 2, "tabouret_bar", "south")
    s.a(6, 5, "tabouret_bar", "north")
    s.a(3, 8, "chaise_bureau_renversee", "east")
    s.adosse("n", 0, "etagere_labo")
    s.adosse("n", 2, "t6_etagere_labo_penchee")
    s.adosse("n", 5, "etagere_labo")
    s.adosse("n", 8, "soins5_armoire_pharmacie")
    s.adosse("n", 9, "t6_dewar_azote")
    s.adosse("n", 11, "d:cuve_specimen[cassee=true]")
    s.adosse("e", 2, "d:cuve_specimen")
    s.adosse("e", 4, "d:cuve_specimen")
    s.adosse("e", 6, "etagere_labo")
    s.a(8, 8, "t5_etagere_labo_tombee", "south")
    s.adosse("o", 2, "armoire_pharmacie")
    s.adosse("o", 3, "armoire_pharmacie")
    s.adosse("o", 5, "bureau_travail")
    s.a(1, 5, "chaise_bureau", "west")
    s.adosse("o", 8, "d:combinaison_nrbc")
    s.adosse("s", 0, "d:lavabo_sale")
    s.adosse("s", 1, "d:lavabo_sale")
    s.adosse("s", 3, "tableau_blanc", haut=2)
    s.adosse("s", 3, "t5_caisse_nrbc")
    s.adosse("s", 11, "d:fut_radioactif")
    s.adosse("s", 10, "d:panneau_danger", haut=2)
    s.a(10, 1, "d:flaque_toxique", "south")
    s.a(8, 5, "cartons_medicaux_eventres", "west")
    s.a(8, 2, "papiers_au_sol", "south")
    s.a(2, 6, "papiers_au_sol", "east")
    s.a(9, 6, "d:masque_gaz_au_sol", "west")
    s.dallage(2, 0, 2, -1, "d:linoleum_gris")
    s.dallage(8, 0, 8, -1, "d:linoleum_gris")
    s.tubes([(x, z) for z in (2, 5, 8) for x in (1, 4, 7, 10)], "AAAA" "AADA" "AAAA")
    s.tubes([(6, 1)], "U")


def m_armurerie(v, S):
    """Comptoir grillagé, porte forcée ; derrière, deux travées d'étagères militaires dont une a basculé sur sa voisine, casiers couchés, caisses renversées."""
    s = S["armurerie"]
    X, Z = s.x0, s.z0
    for z in range(17):
        if z != 8:
            v.boite(X + 2, A + 1, Z + z, X + 2, A + 4, Z + z, "d:grillage")
    for z in (3, 4, 5, 11, 12, 13):
        v.pose(X + 2, A + 1, Z + z, "c:blindage")
        v.pose(X + 2, A + 2, Z + z, "air")
    v.boite(X + 2, A + 3, Z + 8, X + 2, A + 4, Z + 8, "d:grillage")
    v.porte(X + 2, A + 1, Z + 8, "d:porte_grille", "west", ouverte=True)
    s.adosse("n", 0, "d:siege_gare")
    s.adosse("n", 1, "d:siege_gare")
    s.adosse("o", 3, "tableau_liege", haut=2)
    s.adosse("o", 13, "poubelle_bureau")
    M, P, T = "etagere_militaire", "etagere_militaire_penchee", "etagere_militaire_tombee"
    # deux files dos à dos au milieu, deux allées de deux
    for z, a, b in ((1, M, M), (3, "munitions5_" + M, P), (5, P, "t5_" + P), (10, M, M), (12, M, M), (14, P, None)):
        s.a(6, z, a, "west")
        if b:
            s.a(7, z, b, "east")
    s.a(9, 14, T, "south")
    s.a(4, 10, "t5_caisses_militaires_renversees", "south")
    s.a(9, 7, "casier_militaire_tombe", "west")
    # mur est : casiers, armoires à fusils
    s.rang("e", 0, ["casier_militaire", "casier_militaire", "t5_casier_militaire_ouvert", "casier_militaire", "armoire_fusils_ouverte", "t5_armoire_fusils_ouverte", "armoire_fusils_ouverte", None,
                    "munitions5_etagere_militaire", None, "casier_militaire", "casier_militaire_ouvert"])
    s.adosse("n", 4, "ratelier_vide")
    s.adosse("n", 5, "ratelier_vide")
    s.adosse("n", 8, "t5_caisse_lance_roquettes")
    s.adosse("n", 10, "ratelier_vide")
    s.adosse("s", 4, "bureau_militaire")
    s.adosse("s", 7, "t6_cage_munitions")
    s.adosse("s", 12, "munitions4_loot_munitions_6")
    s.a(4, 6, "papiers_au_sol", "east")
    s.a(9, 3, "d:gravats[taille=petit]")
    s.a(10, 11, "papiers_au_sol", "south")
    grille(s, 3, 4, "AEA EUA AEA EAE")


def m_equipement(v, S):
    s = S["equipement"]
    s.rang("e", 0, ["etagere_vetements", "etagere_militaire", "etagere_vetements", None, "t4_paquetage", None, "etagere_militaire", "etagere_vetements"])
    s.adosse("n", 1, "d:combinaison_nrbc")
    s.adosse("n", 2, "d:combinaison_nrbc")
    s.adosse("n", 3, "d:armoire_combinaisons")
    s.adosse("n", 5, "caisses_militaires_renversees")
    s.adosse("n", 8, "d:rack_bouteilles_plongee")
    s.adosse("n", 9, "d:rack_bouteilles_plongee")
    for z in (4, 5, 10, 11):
        for x in (4, 6, 8):
            n = {(4, 4): "t4_etagere_militaire", (8, 10): "t3_etagere_vetements", (6, 5): "etagere_militaire_penchee"}.get((x, z), "etagere_militaire" if (x + z) % 4 else "etagere_vetements")
            s.a(x, z, n, "north" if z in (4, 10) else "south") if (x, z) not in ((4, 11), (6, 11)) else None
    s.a(4, 12, "t4_etagere_militaire_tombee", "south")
    s.a(6, 13, "cartons_eventres", "south")
    s.adosse("s", 1, "portant_vetements")
    s.adosse("s", 7, "t5_caisse_optiques")
    s.adosse("s", 9, "portant_vetements")
    s.adosse("o", 1, "bureau_metal")
    s.a(1, 2, "chaise_bureau", "west")
    s.adosse("o", 4, "casier_militaire")
    s.adosse("o", 5, "casier_militaire")
    s.adosse("o", 12, "casier_militaire")
    s.a(2, 9, "papiers_au_sol", "south")
    grille(s, 3, 4, "AEA EAE UEA AED")


def m_quais(v, S):
    s = S["quai_a"]
    s.a(2, 11, "d:chariot_elevateur", "east")
    s.a(6, 11, "t5_palette_largage", "south")
    s.a(9, 12, "c:palettes")
    s.a(10, 12, "c:palettes")
    s.a(10, 12, "c:palettes", haut=2)
    s.a(10, 13, "c:palettes")
    s.adosse("s", 1, "caisses_militaires_renversees")
    s.adosse("s", 5, "cartons_archives")
    s.adosse("s", 6, "cartons_archives")
    s.adosse("n", 1, "etagere_archives_vide")
    s.adosse("n", 4, "armoire_electrique_ouverte")
    s.adosse("n", 5, "armoire_electrique")
    s.adosse("o", 1, "touret_cable")
    s.adosse("o", 13, "d:extincteur_mural", haut=2)
    s.adosse("e", 10, "etagere_archives_vide")
    grille(s, 3, 4, "UE. AE. EAE AEA")
    s = S["quai_b"]
    s.a(2, 8, "transformateur", "south")
    s.adosse("n", 1, "c:palettes")
    s.adosse("n", 2, "c:palettes")
    s.adosse("s", 6, "touret_cable")
    s.adosse("s", 8, "etagere_archives_vide")
    s.adosse("s", 10, "cartons_archives")
    s.a(5, 8, "cartons_eventres", "south")
    s.adosse("o", 1, "armoire_electrique")
    s.tubes([(3, 3), (3, 7), (9, 8)], "UAE")
    s = S["quai_c"]
    s.adosse("s", 1, "t4_etabli_outils")
    s.adosse("s", 3, "etagere_atelier_penchee")
    s.adosse("s", 5, "bureau_metal")
    s.adosse("s", 8, "etagere_atelier")
    s.adosse("s", 10, "t4_etagere_atelier")
    s.adosse("n", 0, "etagere_archives_vide")
    s.adosse("n", 3, "moteur_diesel")
    s.a(3, 7, "d:table_metal", "south")
    s.a(4, 7, "d:table_metal", "south")
    s.tubes([(3, 3), (3, 8), (9, 8)], "AEA")
    # cabine tombée au fond de la gaine
    v.boite(77, C + 1, 43, 79, C + 1, 44, "d:tole_larmee_dalle[type=bottom]")
    v.pose(77, C + 2, 43, "d:tole_larmee_mur")
    v.pose(77, C + 3, 43, "d:tole_larmee_mur")
    v.pose(78, C + 1, 45, "d:gravats[taille=moyen]")
    v.pose(79, C + 2, 43, "d:cables_pendants")


# ================================================================================================ mobilier : niveau B
def m_serveurs(v, S):
    """Quatre files de baies le long de trois allées ; au sud-est la travée s'est couchée en travers de l'allée, le faux plafond a cédé au-dessus."""
    s = S["serveurs"]
    H, M, O = "baie_serveurs", "baie_serveurs_eteinte", "baie_serveurs_ouverte"
    files = {(3, "west"): "HMHHHOMH...HHMHMHHM", (4, "east"): "HHMHOHHM...HMHHOHHM", (8, "west"): "HHHMHHOH...MHOM....", (9, "east"): "MHHHMHHM...HMM....M"}
    for (x, face), l in files.items():
        for i, c in enumerate(l):
            if c != ".":
                s.a(x, 2 + i, {"H": H, "M": M, "O": O}[c], face)
    # la travée couchée
    s.a(6, 17, "t5_baie_serveurs_tombee", "west")
    s.a(6, 19, "baie_serveurs_tombee", "west")
    s.a(9, 18, "t6_baie_serveurs_tombee", "south")
    s.a(8, 20, "d:gravats[taille=moyen]")
    s.a(10, 17, "d:gravats[taille=petit]")
    # contre les murs : le butin et le matériel de maintenance
    s.adosse("e", 4, "t5_baie_serveurs_ouverte")
    s.adosse("e", 7, "t5_baie_serveurs_ouverte")
    s.adosse("o", 5, "t5_baie_serveurs_ouverte")
    s.adosse("n", 6, "t5_classeur_metal")
    s.adosse("e", 13, "armoire_electrique")
    s.adosse("e", 14, "armoire_electrique_ouverte")
    s.adosse("e", 15, "armoire_electrique")
    s.adosse("o", 2, "armoire_electrique")
    s.adosse("o", 3, "armoire_electrique")
    s.adosse("o", 7, "d:extincteur_mural", haut=2)
    s.adosse("o", 15, "bureau_metal")
    s.a(1, 15, "chaise_bureau_renversee", "south")
    s.adosse("o", 19, "touret_cable")
    s.adosse("n", 0, "cartons_archives")
    for x, z, f in ((6, 4, "south"), (5, 9, "east"), (7, 12, "south"), (5, 15, "west"), (7, 16, "south"), (5, 18, "east"), (10, 14, "south"), (1, 5, "east"), (11, 19, "south"), (6, 21, "west")):
        s.a(x, z, "cables_au_sol", f)
    for x, z, f in ((5, 14, "south"), (7, 18, "east"), (10, 20, "south"), (5, 20, "west")):
        s.a(x, z, "dalle_plafond_tombee", f)
    # trois dalles du plancher technique enlevées : les câbles dessous
    for x, z in ((6, 8), (6, 9), (1, 18)):
        X, Z = s.x0 + x, s.z0 + z
        v.vide(X, BB, Z, X, BB, Z)
        v.pose(X, BB, Z, "d:cables_au_sol[facing=%s]" % ("south" if z % 2 else "east"))
    # faux plafond : crevé au-dessus de la travée couchée
    casses = {(4, 15), (6, 14), (8, 14), (10, 16), (11, 19), (9, 21), (5, 21), (3, 18), (6, 3), (1, 10), (11, 5)}
    trou = {(x, z) for x in range(4, 11) for z in range(15, 21) if (x - 7) ** 2 / 14 + (z - 18) ** 2 / 9.5 <= 1}
    tubes = {(6, 1): "A", (6, 5): "E", (6, 9): "A", (6, 13): "D", (1, 3): "E", (1, 8): "A", (1, 13): "E", (1, 18): "A", (11, 2): "A", (11, 8): "E", (11, 12): "A", (11, 21): "U", (6, 22): "E"}
    for (x, z), e in tubes.items():
        s.tubes([(x, z)], e, "east")
    for x in range(13):
        for z in range(23):
            if (x, z) in tubes or not v.libre(s.x0 + x, BB + 4, s.z0 + z):
                continue
            if (x, z) in casses:
                s.plafond(x, z, "faux_plafond_casse", ("south", "east", "north")[(x + z) % 3])
            elif (x, z) not in trou:
                s.plafond(x, z, "faux_plafond")
    for x, z in ((7, 17), (5, 18), (9, 17), (8, 19), (6, 16)):
        s.plafond(x, z, "d:cables_pendants")
    for x in (7, 8, 9):
        s.plafond(x, 18, "chemin_cables", "south")
    # pupitre des techniciens, derrière la vitre
    s = S["onduleurs"]
    s.adosse("n", 1, "pupitre_commande")
    s.adosse("n", 3, "pupitre_commande_eteint")
    s.adosse("n", 5, "pupitre_commande")
    for x in (2, 4, 6):
        s.a(x, 1, "chaise_bureau" if x != 4 else "chaise_bureau_renversee", "north")
    s.adosse("s", 1, "armoire_electrique")
    s.adosse("s", 2, "armoire_electrique")
    s.adosse("s", 3, "t5_bloc_batteries")
    s.adosse("s", 5, "classeur_metal")
    s.adosse("s", 6, "classeur_metal")
    s.adosse("s", 10, "bureau_travail")
    s.a(10, 5, "chaise_bureau", "south")
    s.adosse("e", 1, "t6_poste_securite")
    s.a(4, 3, "table_tactique", "south")
    s.a(7, 3, "papiers_au_sol", "south")
    s.adosse("o", 5, "poubelle_bureau")
    grille(s, 4, 2, "AEDA EAEA")


def m_archives(v, S):
    """Rayonnages en enfilade de part et d'autre d'une allée de trois ; dans la première salle ils sont tombés en domino, puis le plancher s'est ouvert."""
    P, V, L, T = "etagere_archives", "etagere_archives_vide", "etagere_archives_penchee", "etagere_archives_tombee"
    D = {"P": P, "V": V, "L": L}
    # ---- deuxième salle : presque intacte
    s = S["arch2"]
    for (x, face), l in {(3, "west"): "PP.VPP", (4, "east"): "PVP.PP", (8, "west"): "PP.PLL", (9, "east"): "VP.PPV"}.items():
        z = 0
        for c in l:
            if c == ".":
                z += 2
                continue
            s.a(x, z, {(3, 4): "t4_" + P, (9, 6): "t5_" + P, (8, 10): "t5_" + L}.get((x, z), D[c]), face)
            z += 2
    for z, c in ((0, "P"), (2, "P"), (4, "V"), (6, "P"), (8, "P"), (10, "P")):
        s.adosse("o", z, D[c])
    for z, c in ((0, "P"), (2, "V"), (4, "P"), (9, "P"), (11, "P")):
        s.adosse("e", z, D[c])
    for x, z, n, f in ((6, 3, "papiers_au_sol", "south"), (5, 6, "cartons_eventres", "east"), (7, 9, "papiers_au_sol", "east"), (6, 11, "papiers_au_sol", "west"), (10, 6, "papiers_au_sol", "south"),
                       (2, 5, "papiers_au_sol", "east"), (7, 5, "t4_cartons_archives", "south"), (1, 12, "cartons_archives", "south"), (11, 8, "cartons_eventres", "north")):
        s.a(x, z, n, f)
    s.adosse("s", 0, "t5_cartons_archives")
    s.adosse("s", 6, "bureau_metal")
    s.adosse("s", 9, "cartons_archives")
    s.adosse("s", 10, "cartons_archives")
    s.adosse("e", 13, "d:extincteur_mural", haut=2)
    grille(s, 3, 3, "EAE AUE EAA", "east")
    # ---- première salle : la chute en domino, puis le trou
    s = S["arch1"]
    for (x, face), l in {(3, "west"): [(9, "P"), (11, "P"), (13, "V")], (4, "east"): [(9, "V"), (11, "P"), (13, "P")],
                         (8, "west"): [(8, "L"), (10, "L"), (12, "L")], (9, "east"): [(9, "V"), (12, "P")]}.items():
        for z, c in l:
            s.a(x, z, {(8, 10): "t5_" + L, (4, 11): "t4_" + P}.get((x, z), D[c]), face)
    for z, c in ((9, "P"), (11, "P"), (13, "P")):
        s.adosse("o", z, D[c])
    for z, c in ((0, "P"), (2, "V"), (4, "P"), (11, "P"), (13, "V")):
        s.adosse("e", z, D[c])
    s.a(10, 7, "t5_" + T, "south")
    s.a(8, 14, "cartons_eventres", "west")
    for x, z, n, f in ((6, 9, "papiers_au_sol", "south"), (7, 11, "t4_cartons_eventres", "south"), (5, 12, "papiers_au_sol", "west"), (6, 14, "papiers_au_sol", "east"), (10, 10, "papiers_au_sol", "south"),
                       (1, 8, "cartons_eventres", "south"), (11, 1, "papiers_au_sol", "south")):
        s.a(x, z, n, f)
    s.adosse("s", 9, "cartons_archives")
    s.adosse("n", 11, "cartons_archives")
    s.tubes([(6, 9), (6, 13), (2, 10), (11, 3), (10, 12)], "UAEAE", "east")
    # ---- microfilms
    s = S["microfilms"]
    s.bureau(0, 2, "east", "bureau_travail")
    s.bureau(0, 5, "east", "bureau_travail")
    s.adosse("s", 4, P)
    s.adosse("n", 0, "classeur_metal")
    s.adosse("n", 1, "classeur_metal")
    s.adosse("n", 2, "t4_classeur_ouvert")
    s.adosse("e", 3, P)
    s.adosse("e", 5, V)
    s.adosse("e", 8, "t6_mallette_ouverte")
    s.adosse("o", 8, "classeur_metal")
    s.a(3, 8, "papiers_au_sol", "south")
    s.a(2, 6, "papiers_au_sol", "east")
    grille(s, 2, 3, "AE EA AE")


def m_effondrement(v, S):
    """Le plancher des archives 1 est tombé dans la réserve du niveau C : une rampe de gravats où l'on monte et descend."""
    plancher_effondre(v, 20, 56, 28, 61, BB, "east", "stone_bricks", large=3)
    s = S["effondre"]
    for x, z, n, f in ((1, 6, "etagere_archives_tombee", "south"), (0, 3, "cartons_eventres", "south"), (1, 1, "papiers_au_sol", "south"), (3, 8, "papiers_au_sol", "east"),
                       (11, 7, "cartons_eventres", "west"), (6, 8, "papiers_au_sol", "south")):
        s.a(x, z, n, f)
    s.adosse("n", 11, "t5_caisse_pieces_blinde")
    s.adosse("s", 9, "etagere_atelier")
    s.adosse("e", 1, "touret_cable")
    s.tubes([(11, 6), (1, 4)], "AE")


def m_palier_b(v, S):
    s = S["palier_b"]
    s.adosse("s", 1, "d:siege_gare")
    s.adosse("s", 2, "d:siege_gare")
    s.adosse("s", 4, "plante_morte")
    s.adosse("s", 6, "d:carte_murale_tactique", haut=2)
    s.adosse("s", 7, "d:carte_murale_tactique", haut=2)
    s.adosse("s", 9, "tableau_liege", haut=2)
    s.adosse("s", 11, "fontaine_eau")
    s.adosse("s", 12, "poubelle_bureau")
    s.adosse("o", 1, "d:extincteur_mural", haut=2)
    s.adosse("o", 3, "d:radiateur_mural")
    # barricade du palier : bureaux renversés et sacs de sable face à l'escalier
    s.a(5, 6, "bureau_renverse", "south")
    s.a(8, 6, "sacs_sable", "north")
    s.a(9, 6, "sacs_sable", "north")
    s.a(3, 5, "chaise_bureau_renversee", "south")
    s.a(10, 7, "papiers_au_sol", "south")
    grille(s, 4, 2, "AEDA EAUE")


def m_bureaux(v, S):
    # chef d'état-major : bureau face à la porte, classeurs, coffre
    s = S["bur1"]
    s.bureau(1, 1, "west")
    s.adosse("o", 0, "bibliotheque")
    s.adosse("o", 3, "bibliotheque")
    s.a(3, 1, "chaise_bois", "west")
    s.adosse("n", 1, "cadre_mural", haut=2)
    s.adosse("n", 6, "classeur_metal")
    s.adosse("n", 7, "t5_classeur_ouvert")
    s.adosse("n", 8, "classeur_metal")
    s.adosse("e", 2, "t6_coffre_code")
    s.adosse("e", 3, "plante_pot")
    s.adosse("s", 7, "canape_use")
    s.adosse("s", 1, "tableau_liege", haut=2)
    s.a(5, 1, "papiers_au_sol", "south")
    grille(s, 3, 1, "AEA")
    s = S["bur2"]
    s.bureau(1, 2, "north")
    s.bureau(6, 2, "north")
    s.adosse("n", 0, "classeur_metal")
    s.adosse("n", 4, "tableau_blanc", haut=2)
    s.adosse("n", 10, "classeur_metal")
    s.adosse("e", 2, "photocopieur")
    s.adosse("e", 3, "cartons_archives")
    s.adosse("o", 1, "horloge_murale", haut=2)
    s.adosse("s", 9, "poubelle_bureau")
    s.a(4, 1, "papiers_au_sol", "east")
    grille(s, 3, 1, "EAD")
    # commandant : boiseries, tapis rouge, coffre ouvert
    s = S["bur3"]
    s.bureau(2, 1, "west", "bureau_travail")
    for z in (0, 1, 3, 4):
        s.adosse("o", z, "bibliotheque")
    s.a(4, 1, "chaise_bois", "west")
    s.a(4, 2, "chaise_bois_renversee", "west")
    s.adosse("s", 2, "cadre_mural", haut=2)
    s.adosse("s", 4, "t6_coffre_fort_grand")
    s.adosse("s", 6, "ecran_mural", haut=2)
    s.adosse("s", 9, "canape_use")
    s.adosse("s", 12, "lampadaire_salon")
    s.adosse("e", 1, "fauteuil_use")
    s.a(9, 2, "table_basse", "north")
    s.adosse("n", 10, "canape_use")
    s.adosse("n", 3, "d:carte_murale_tactique", haut=2)
    s.adosse("n", 4, "d:carte_murale_tactique", haut=2)
    s.adosse("s", 6, "t5_cartons_archives")
    s.a(5, 3, "papiers_au_sol", "south")
    grille(s, 3, 1, "EAE")
    # le bureau mis à sac
    s = S["bur4"]
    s.a(4, 2, "t5_bureau_renverse", "north")
    s.a(6, 1, "chaise_bureau_renversee", "south")
    s.a(0, 1, "t4_classeur_tombe", "south")
    s.adosse("o", 3, "bibliotheque_renversee")
    s.adosse("s", 4, "cartons_eventres")
    s.a(2, 2, "papiers_au_sol", "south")
    s.a(5, 3, "papiers_au_sol", "east")
    s.a(5, 1, "d:tache_sang[forme=petite_flaque,pose=sol]", "south")
    s.adosse("e", 3, "cartons_archives")
    s.adosse("e", 1, "classeur_ouvert")
    s.plafond(1, 2, "faux_plafond_casse")
    s.tubes([(3, 2), (6, 3)], "DA")
    s = S["officiers"]
    s.adosse("o", 0, "plante_renversee")
    s.adosse("n", 9, "d:extincteur_mural", haut=2)
    s.adosse("s", 10, "cadre_mural", haut=2)
    s.adosse("n", 18, "cadre_mural", haut=2)
    s.a(13, 0, "papiers_au_sol", "east")
    s.tubes([(2, 0), (7, 1), (12, 0), (17, 1)], "AEAU")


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
    s.a(5, 6, "papiers_au_sol", "south", haut=2)
    s.a(6, 8, "papiers_au_sol", "east", haut=2)
    s.adosse("s", 4, "ecran_mural", haut=2)
    s.adosse("s", 6, "ecran_mural_casse", haut=2)
    s.adosse("s", 2, "tableau_blanc", haut=2)
    s.adosse("s", 9, "d:carte_murale_tactique", haut=2)
    s.adosse("s", 10, "d:carte_murale_tactique", haut=2)
    s.adosse("s", 0, "plante_morte")
    s.adosse("s", 11, "plante_morte")
    s.adosse("o", 1, "classeur_metal")
    s.adosse("o", 9, "meuble_tele")
    s.adosse("e", 2, "fontaine_eau")
    s.adosse("e", 4, "t5_caisse_mortier")
    s.adosse("e", 7, "table_basse")
    s.adosse("e", 13, "cartons_archives")
    s.a(2, 2, "papiers_au_sol", "south")
    s.a(9, 10, "papiers_au_sol", "east")
    tubes = {(3, 3): "A", (8, 3): "E", (3, 7): "E", (8, 7): "D", (3, 11): "A", (8, 11): "A"}
    casses, trou = {(9, 9), (10, 6), (2, 1), (8, 5)}, {(9, 7), (9, 8), (10, 7), (10, 8), (9, 6)}
    for (x, z), e in tubes.items():
        s.tubes([(x, z)], e)
    for x in range(12):
        for z in range(15):
            if (x, z) in tubes or (x, z) in trou or not v.libre(X + x, BB + 4, Z + z):
                continue
            s.plafond(x, z, "faux_plafond_casse" if (x, z) in casses else "faux_plafond", ("south", "west")[(x + z) % 2] if (x, z) in casses else "south")
    s.a(9, 8, "dalle_plafond_tombee", "south")
    s.a(10, 6, "dalle_plafond_tombee", "west")


def m_secretariat(v, S):
    s = S["secretariat"]
    for z in (2, 5, 8):
        s.bureau(1, z, "east", chaise="d:chaise_bureau" if z != 5 else "d:chaise_bureau_renversee")
        s.bureau(6, z, "west") if z != 8 else None
    s.a(6, 8, "t4_bureau_renverse", "west")
    s.adosse("s", 1, "photocopieur")
    s.adosse("s", 2, "photocopieur")
    s.adosse("s", 4, "etagere_archives")
    s.adosse("s", 6, "etagere_archives_vide")
    s.adosse("e", 1, "classeur_metal")
    s.adosse("e", 12, "classeur_metal")
    s.adosse("e", 13, "t4_classeur_ouvert")
    s.adosse("n", 1, "horloge_murale", haut=2)
    s.adosse("n", 6, "plante_morte")
    s.adosse("o", 1, "tableau_liege", haut=2)
    s.adosse("o", 13, "cartons_archives")
    s.a(4, 6, "papiers_au_sol", "south")
    s.a(4, 10, "papiers_au_sol", "west")
    s.a(7, 11, "cartons_eventres", "west")
    grille(s, 2, 4, "AE EA AD UE")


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
    s.adosse("o", 6, "etagere_militaire")
    s.adosse("e", 7, "armoire_electrique")
    s.adosse("e", 8, "armoire_electrique_ouverte")
    for x in (4, 6, 8):
        s.a(x, 5, "bureau_metal" if x != 6 else "table_tactique", "south")
    for x in (4, 7, 9):
        s.a(x, 6, "d:chaise_metal", "north")
    s.a(5, 4, "d:chaise_metal", "south")
    s.adosse("s", 1, "tableau_blanc", haut=2)
    s.adosse("s", 3, "horloge_murale", haut=3)
    s.adosse("s", 4, "horloge_murale", haut=3)
    s.adosse("s", 5, "horloge_murale", haut=3)
    s.adosse("s", 13, "t6_station_satellite")
    s.a(3, 8, "cables_au_sol", "south")
    s.a(10, 4, "papiers_au_sol", "south")
    grille(s, 4, 3, "AEUA EAEE DEAE")
    s = S["chiffre"]
    s.bureau(1, 2, "south")
    s.bureau(5, 2, "south")
    s.bureau(5, 6, "south", "bureau_metal", "chaise_bureau_renversee")
    s.adosse("n", 0, "classeur_metal")
    s.adosse("n", 1, "classeur_metal")
    s.adosse("n", 3, "d:carte_murale_tactique", haut=2)
    s.adosse("n", 6, "t6_coffres_banque")
    s.adosse("n", 7, "t5_armoire_armes")
    s.adosse("o", 7, "t5_etagere_archives")
    s.a(2, 7, "t1_fut_brule", "south")                                           # dossiers brûlés dans un fût avant de partir
    s.a(3, 7, "papiers_au_sol", "south")
    s.a(2, 8, "papiers_au_sol", "east")
    s.adosse("s", 7, "cartons_eventres")
    s.adosse("s", 1, "tableau_liege", haut=2)
    grille(s, 2, 3, "EA AE EA")


# ================================================================================================ mobilier : niveau C
def m_commandement(v, S):
    """Mur d'écrans, trois rangs de pupitres, table tactique ; au-dessus, la galerie de l'état-major derrière sa vitre."""
    s = S["commandement"]
    X, Z = s.x0, s.z0
    # galerie : garde-corps, cabine vitrée, deux volées le long des murs
    for x in range(40, 60):
        garde(v, x, BB + 1, 75, "n")
    for x0, x1 in ((38, 39), (60, 61)):
        escalier_droit(v, x0, x1, 69, 74, C, BB, MARCHE, None)
        for i in range(1, 6):
            v.boite(x0, C + 1, 69 + i, x1, C + i, 69 + i, BETON)
    v.boite(44, BB + 1, 78, 55, BB + 1, 78, "c:blindage")
    v.boite(44, BB + 2, 78, 55, BB + 3, 78, "glass_pane")
    v.boite(44, BB + 4, 78, 55, BB + 4, 78, BETON)
    for x in (44, 55):
        v.boite(x, BB + 1, 78, x, BB + 4, 81, BETON)
        v.vide(x, BB + 1, 80, x, BB + 2, 80)
    v.porte(44, BB + 1, 80, "b:door_office", "west", ouverte=True)
    v.porte(55, BB + 1, 80, "b:door_office", "east")
    v.boite(47, BB + 2, 78, 47, BB + 3, 78, "air")                               # une vitre tombée
    for x in (42, 47, 52, 57):                                                   # poteaux sous la galerie
        v.boite(x, C + 1, 75, x, C + 4, 75, BETON)
        v.pose(x, C + 1, 75, "c:blindage")
    # mur d'écrans : 8 x 4 dalles sur fond sombre, horloges au-dessus
    v.boite(X + 3, C + 3, Z - 1, X + 20, C + 8, Z - 1, "smooth_red_sandstone")
    for j, y in enumerate((4, 5, 6, 7)):
        for i in range(8):
            s.adosse("n", 4 + 2 * i, "ecran_mural_casse" if (i * 3 + j * 5) % 7 == 0 else "ecran_mural", haut=y)
    for x in (7, 10, 13, 16):
        s.adosse("n", x, "horloge_murale", haut=9)
    v.boite(X + 4, C + 1, Z, X + 19, C + 1, Z + 1, "polished_deepslate")          # estrade
    v.boite(X + 4, C + 1, Z + 2, X + 19, C + 1, Z + 2, "polished_deepslate_stairs[facing=north]")
    # rangs de pupitres, face aux écrans
    for r, z in enumerate((6, 9, 12)):
        for i, x in enumerate((2, 5, 8, 14, 17, 20)):
            if r == 2 and i in (0, 5):
                continue
            s.a(x, z, "pupitre_commande" if (i + r * 2) % 3 else "pupitre_commande_eteint", "south")
            s.a(x, z + 1, "chaise_bureau_renversee" if (i * 5 + r * 3) % 7 == 0 else "chaise_bureau", "north")
    s.a(11, 4, "table_tactique", "south")
    s.a(11, 9, "table_tactique", "south")
    s.a(11, 12, "t6_pupitre_lancement", "south")
    for x, z, f in ((10, 7, "south"), (13, 10, "east"), (4, 8, "west"), (16, 7, "south"), (7, 14, "east")):
        s.a(x, z, "papiers_au_sol", f)
    s.a(18, 11, "d:gravats[taille=moyen]")
    s.a(19, 7, "gaine_tombee", "south")
    for z in (1, 2, 3):
        s.adosse("o", z, "armoire_electrique" if z != 2 else "armoire_electrique_ouverte")
        s.adosse("e", z, "armoire_electrique")
    for z in (7, 8):
        s.adosse("o", z, "d:carte_murale_tactique", haut=2)
        s.adosse("o", z, "d:carte_murale_tactique", haut=3)
    s.adosse("e", 7, "tableau_blanc", haut=2)
    # sous la galerie : postes d'opérateurs
    s.rang("s", 1, ["d:console_sonar", "d:console_navigation", "d:console_navigation", "t5_poste_commandement", None, "classeur_metal", "classeur_ouvert", "classeur_metal"])
    s.adosse("s", 14, "classeur_metal")
    s.adosse("s", 15, "t5_etagere_archives_penchee")
    s.rang("s", 17, ["d:console_navigation", "d:console_sonar", "d:console_navigation", "t6_poste_securite"])
    for x in (1, 2, 17, 18):
        s.a(x, 20, "d:chaise_metal", "south")
    # devant la porte : deux tables de crise, des casiers et du matériel de campagne ; l'allée du milieu et les deux allées de côté restent libres
    for x in (5, 16):
        for z in (17, 18):
            s.a(x, z, "table_tactique" if (x, z) != (16, 18) else "t4_table_tactique", "north" if z == 17 else "south")
    for x, z, n, f in ((4, 17, "d:chaise_metal", "east"), (7, 18, "d:chaise_metal", "west"), (5, 16, "d:chaise_metal", "south"), (6, 19, "chaise_bois_renversee", "east"), (15, 18, "d:chaise_metal", "east"),
                       (18, 17, "d:chaise_metal", "west"), (17, 19, "chaise_bureau_renversee", "north"), (8, 16, "papiers_au_sol", "south"), (14, 19, "papiers_au_sol", "east"),
                       (20, 17, "cartons_archives", "west"), (20, 18, "cartons_eventres", "south"), (2, 18, "caisses_militaires_renversees", "south")):
        s.a(x, z, n, f)
    for z in (16, 17):
        s.adosse("o", z, "casier_militaire")
        s.adosse("e", z, "casier_militaire_ouvert" if z == 16 else "casier_militaire")
    s.adosse("e", 18, "etagere_archives")
    # cabine de l'état-major
    s.a(8, 19, "table_tactique", "north", haut=7)
    s.a(12, 19, "bureau_militaire", "south", haut=7)
    s.a(12, 20, "chaise_bureau", "north", haut=7)
    s.a(9, 20, "chaise_bureau_renversee", "west", haut=7)
    s.adosse("s", 8, "tableau_blanc", haut=8)
    s.adosse("s", 10, "classeur_metal", haut=7)
    s.adosse("s", 14, "t5_classeur_ouvert", haut=7)
    s.adosse("s", 15, "classeur_metal", haut=7)
    # murs habités : synoptique et cadrans
    for c in "oe":
        panneau(s, c, 10, 15, 3, 5, "d:panneau_synoptique")
        panneau(s, c, 1, 3, 3, 5, "d:panneau_cadrans")
    # lumière : luminaires suspendus au-dessus des rangs, tubes sous la galerie et dans la cabine
    for z, l in ((5, "AA"), (9, "AA"), (13, "AD")):
        for x, e in zip((2, 19), l):
            suspension(s, x, z, 7, 3, "x", e)
    s.tubes([(x, z) for z in (5, 9, 13) for x in (7, 10, 13, 16)], "AAAA" "AADA" "AAAE")
    for x in (6, 16):                                                            # deux projecteurs au pied des écrans
        s.a(x, 1, "d:projecteur[pose=sol]", "north", haut=2)
    s.tubes([(3, 17), (9, 20), (14, 20), (20, 17), (11, 16)], "UAEAA")
    for x, e in ((1, "A"), (6, "A"), (11, "E"), (16, "A"), (21, "E")):
        objet(v, X + x, C + 4, Z + 18, {"A": "d:neon_plafonnier", "E": "d:neon_plafonnier_eteint"}[e], "south")


def m_foyer(v, S):
    s = S["foyer"]
    s.adosse("s", 1, "fontaine_eau")
    s.adosse("s", 2, "d:siege_gare")
    s.adosse("s", 3, "d:siege_gare")
    s.adosse("s", 5, "tableau_liege", haut=2)
    s.adosse("s", 7, "tableau_liege", haut=2)
    s.adosse("s", 9, "table_basse")
    s.adosse("s", 12, "canape_use")
    s.adosse("e", 1, "casier_militaire")
    s.adosse("e", 2, "casier_militaire")
    s.adosse("o", 1, "casier_militaire")
    s.adosse("o", 2, "casiers_ecole_ouverts")
    s.a(5, 5, "sacs_sable", "south")
    s.a(6, 5, "sacs_sable", "south")
    s.a(7, 5, "t4_caisses_munitions", "south")
    s.a(3, 7, "papiers_au_sol", "south")
    grille(s, 4, 2, "EAUA AEAE")


def m_refectoire(v, S):
    s = S["refectoire"]
    X, Z = s.x0, s.z0
    for x, z in ((7, 7), (15, 7)):
        v.boite(X + x, C + 1, Z + z, X + x, C + 4, Z + z, "d:mur_prison")
        v.pose(X + x, C + 1, Z + z, "d:mur_prison_bas")
    # tables de quatre, chaises des deux côtés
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
    s.adosse("n", 0, "d:chariot_repas")
    s.adosse("n", 7, "d:chariot_repas")
    s.adosse("n", 8, "poubelle_bureau")
    s.adosse("n", 12, "fontaine_eau")
    s.adosse("n", 14, "plante_morte")
    s.adosse("n", 20, "meuble_tele")
    s.adosse("e", 9, "tableau_liege", haut=2)
    s.adosse("e", 12, "t4_rations")
    s.adosse("o", 3, "horloge_murale", haut=3)
    s.adosse("o", 6, "d:radiateur_mural")
    s.a(6, 3, "papiers_au_sol", "south")
    s.a(14, 10, "d:gravats[taille=petit]")
    grille(s, 5, 3, "AEAEA EAUAE AEADE")


def m_cuisine(v, S):
    s = S["cuisine"]
    s.rang("o", 0, ["cuisine_meuble_bas", "cuisine_evier", "cuisine_evier", "cuisine_meuble_bas", "cuisine_meuble_casse", "cuisine_meuble_bas", "cuisine_meuble_bas", None, "refrigerateur", "refrigerateur_ouvert"])
    for z in (0, 3, 4, 6):
        s.adosse("o", z, "cuisine_meuble_haut", haut=3)
    for x in (5, 6, 7, 8):                                                       # îlot de cuisson sous sa hotte
        s.a(x, 5, "cuisine_plaques" if x in (6, 7) else "cuisine_meuble_bas", "south")
        s.a(x, 4, "cuisine_plaques" if x in (5, 8) else "cuisine_meuble_bas", "north")
    for x in (6, 7):
        s.a(x, 5, "cuisine_hotte", "south", haut=4)
        s.a(x, 4, "cuisine_hotte", "north", haut=4)
    s.adosse("n", 1, "cuisine_meuble_bas")
    s.adosse("n", 3, "etagere_conserves")
    s.adosse("n", 9, "nourriture3_etagere_conserves")
    s.adosse("e", 1, "cuisine_meuble_bas")
    s.adosse("e", 2, "cuisine_meuble_bas")
    s.adosse("e", 6, "cuisine_meuble_casse")
    s.adosse("e", 7, "refrigerateur")
    s.adosse("s", 7, "cuisine_meuble_bas")
    s.adosse("s", 8, "cuisine_meuble_bas")
    s.a(3, 7, "chaise_bois_renversee", "south")
    s.tubes([(3, 2), (3, 7), (10, 3), (10, 7), (6, 7)], "AEEAU")


def m_vivres(v, S):
    s = S["vivres"]
    s.rang("o", 0, ["etagere_conserves", "etagere_conserves", None, "nourriture4_etagere_conserves", "etagere_conserves"])
    for x, face, l in ((3, "west", ("etagere_conserves", "etagere_conserves_penchee")), (4, "east", ("etagere_conserves", "etagere_conserves")),
                       (8, "west", ("nourriture3_etagere_conserves_penchee", "etagere_conserves")), (9, "east", ("etagere_conserves", "etagere_conserves"))):
        for i, n in enumerate(l):
            s.a(x, 2 + 2 * i, n, face)
    s.a(5, 6, "etagere_conserves_tombee", "south")
    s.adosse("e", 1, "t4_caisse_conserves")
    s.adosse("e", 3, "etagere_conserves")
    s.adosse("e", 6, "cartons_archives")
    s.adosse("n", 8, "nourriture4_loot_nourriture_3")
    s.adosse("n", 10, "cartons_archives")
    s.adosse("s", 9, "cartons_eventres")
    grille(s, 3, 2, "AEA EUA")


GRAVATS = [(18, 22, -5, "moyen"), (18, 21, -5, "petit"), (22, 15, 0, "moyen"), (22, 14, 0, "grand"), (18, 30, -10, "petit")]


def m_secours(v, S):
    s = S["secours"]
    s.adosse("o", 1, "casier_militaire")
    s.adosse("o", 2, "casier_militaire")
    s.adosse("o", 4, "etagere_archives_vide")
    s.adosse("o", 7, "d:rack_bouteilles_plongee")
    s.adosse("s", 1, "t5_caisse_nrbc")
    s.adosse("e", 2, "d:extincteur_mural", haut=2)
    s.adosse("e", 4, "d:panneau_danger", haut=2)
    s.adosse("e", 6, "d:combinaison_nrbc")
    grille(s, 1, 3, "U A E")
    # la galerie : lampes d'urgence, racines, éboulement qui la resserre, dépôt oublié
    for z, y, e in ((39, C + 4, "A"), (30, C + 9, "U"), (22, C + 14, "E"), (15, C + 19, "U"), (8, 7, "E")):
        objet(v, 20, y, z, {"A": "d:neon_plafonnier", "E": "d:neon_plafonnier_eteint", "U": "d:lampe_urgence"}[e], "east")
    for x, z, y, t in GRAVATS:
        objet(v, x, y, z, "d:gravats[taille=%s]" % t)
    for x, z, y in ((19, 22, -2), (21, 21, -2), (20, 14, 3), (19, 15, 3)):
        if v.libre(x, y, z):
            v.pose(x, y, z, "hanging_roots")
    objet(v, 22, C + 6, 30, "t5_caisse_munitions_lourdes", "west")
    objet(v, 18, C + 11, 23, "chaise_bois_renversee", "east")
    objet(v, 22, 4, 8, "t4_sac_a_dos", "west")
    objet(v, 18, 4, 8, "d:lit_camp_militaire", "south")


def m_dortoirs(v, S):
    s = S["dortoir1"]
    for z in (0, 3, 9, 12):
        lit_superpose(v, s.x0 + 1, C + 1, s.z0 + z, "east")
        s.adosse("o", z + 1, "casier_militaire" if z != 9 else "casiers_ecole_ouverts")
        lit_superpose(v, s.x1 - 1, C + 1, s.z0 + z + (1 if z == 9 else 0), "west")
        s.adosse("e", z + 1 + (1 if z == 9 else 0), "casier_militaire" if z != 12 else "t4_cantine")
    for z in (5, 6):
        s.a(4, z, "d:table_metal", "south")
        s.a(5, z, "d:table_metal", "south")
    s.a(3, 5, "d:chaise_metal", "east")
    s.a(6, 6, "d:chaise_metal", "west")
    s.a(6, 5, "chaise_bois_renversee", "north")
    s.adosse("s", 5, "d:radiateur_mural")
    s.adosse("s", 4, "tableau_liege", haut=2)
    s.adosse("n", 2, "portant_vetements")
    s.a(5, 9, "papiers_au_sol", "south")
    s.a(4, 12, "d:tache_sang[forme=petite_flaque,pose=sol]", "south")
    grille(s, 2, 4, "AE EA UE EA")
    s = S["dortoir2"]
    for z in (0, 3, 10, 13):
        lit_superpose(v, s.x0 + 1, C + 1, s.z0 + z, "east")
        s.adosse("o", z + 1 if z != 13 else z - 1, "casier_militaire" if z != 10 else "t4_cantine_ouverte")
        lit_superpose(v, s.x1 - 1, C + 1, s.z0 + z, "west") if z != 10 else None
        s.adosse("e", z + 1 if z != 13 else z - 1, "casier_militaire")
    s.adosse("e", 10, "casiers_ecole_ouverts")
    s.a(4, 12, "bureau_metal", "south")
    s.a(4, 13, "d:chaise_metal", "north")
    s.a(4, 7, "d:tache_sang[forme=trainee,pose=sol]", "south")
    s.a(5, 9, "chaise_bois_renversee", "east")
    s.adosse("n", 2, "portant_vetements")
    s.adosse("n", 7, "d:radiateur_mural")
    grille(s, 2, 4, "EA AE DA EU")


def m_sanitaires(v, S):
    s = S["sanitaires"]
    X, Z = s.x0, s.z0
    for x in (3, 5, 7, 9):                                                       # toilettes : cabines sur le mur nord
        s.adosse("n", x, "toilettes" if x != 7 else "d:toilettes_sales")
    for x in (2, 4, 6, 8, 10):
        v.boite(X + x, C + 1, Z, X + x, C + 2, Z + 1, "d:carrelage_blanc")
    for x in (3, 5, 9):
        v.porte(X + x, C + 1, Z + 1, "d:porte_sanitaires", "south", ouverte=x == 5)
    for x in (1, 3, 5):                                                          # douches sur le mur sud
        s.adosse("s", x, "douche")
    for x in (0, 2, 4, 6):
        v.boite(X + x, C + 1, Z + 9, X + x, C + 2, Z + 10, "d:carrelage_blanc")
    for z in (3, 4, 5, 6, 7):                                                    # lavabos à l'est
        s.adosse("e", z, "lavabo_colonne" if z != 5 else "d:lavabo_sale")
        s.adosse("e", z, "miroir_mural", haut=2)
    s.adosse("e", 9, "d:siege_gare")
    s.adosse("n", 11, "machine_a_laver")
    s.adosse("n", 12, "machine_a_laver")
    s.adosse("o", 2, "porte_serviettes", haut=2)
    s.adosse("o", 7, "poubelle_bureau")
    for x in (4, 5, 7, 8):
        s.a(x, 5, "d:siege_gare", "south")
    s.dallage(1, 6, 9, 6, LARME)
    grille(s, 3, 2, "AEA EUA")


def m_chambre(v, S):
    s = S["chambre"]
    s.adosse("n", 1, "lit_simple")
    s.adosse("n", 3, "table_chevet")
    s.adosse("n", 5, "lit_simple")
    s.adosse("n", 7, "table_chevet")
    s.adosse("n", 9, "lit_defait")
    s.adosse("n", 12, "table_chevet")
    s.adosse("s", 1, "armoire_chambre")
    s.adosse("s", 3, "table_chevet")
    s.adosse("s", 5, "bureau_chambre")
    s.a(5, 6, "d:chaise_metal", "south")
    s.adosse("s", 8, "armoire_renversee")
    s.adosse("s", 12, "t4_cantine_officier")
    s.adosse("s", 5, "cadre_mural", haut=2)
    s.adosse("e", 4, "d:lavabo_sale")
    s.adosse("e", 4, "miroir_mural", haut=2)
    s.a(3, 3, "tapis_salon", "south")
    s.a(6, 4, "papiers_au_sol", "south")
    grille(s, 3, 1, "EAE")


def m_repos(v, S):
    s = S["repos"]
    s.adosse("n", 1, "canape_use")
    s.adosse("n", 4, "fauteuil_use")
    s.a(1, 2, "table_basse", "south")
    s.adosse("n", 7, "bibliotheque")
    s.adosse("n", 8, "bibliotheque")
    s.adosse("n", 9, "bibliotheque")
    s.adosse("n", 11, "fauteuil_use")
    s.adosse("s", 1, "meuble_tele")
    s.adosse("s", 4, "plante_morte")
    s.a(1, 6, "canape_use", "south")
    v.boite(s.x0 + 6, C + 1, s.z0 + 4, s.x0 + 8, C + 1, s.z0 + 5, "lime_wool")    # billard
    for x in range(8, 13):                                                       # bar
        s.a(x, 7, "comptoir_accueil", "north") if x != 12 else None
    s.adosse("s", 9, "t2_casier_vin")
    s.adosse("s", 10, "etagere_archives_vide")
    for x in (8, 10):
        s.a(x, 6, "tabouret_bar", "south")
    s.adosse("e", 2, "tableau_liege", haut=2)
    grille(s, 3, 2, "AEA EAE")


def m_machines(v, S):
    """Eau (cuves, pompes) et groupe électrogène (deux moteurs, tableau, gazole)."""
    s = S["eau"]
    for x in (0, 3, 6):
        s.adosse("n", x, "cuve_inox")
    for x in range(0, 9):
        if v.libre(s.x0 + x, C + 3, s.z0):
            v.pose(s.x0 + x, C + 3, s.z0, "d:conduit")
    s.adosse("o", 5, "pompe_industrielle")
    s.adosse("o", 6, "pompe_industrielle")
    s.adosse("o", 8, "vanne_volant")
    for x in (3, 6):
        s.a(x, 5, "d:pompe_hydraulique", "south")
        v.boite(s.x0 + x, C + 1, s.z0 + 3, s.x0 + x, C + 1, s.z0 + 4, "u:tuyau[axis=z]")
        v.pose(s.x0 + x, C + 2, s.z0 + 4, "u:vanne[facing=south]")
    s.adosse("s", 0, "etagere_archives_vide")
    s.adosse("s", 7, "touret_cable")
    s.adosse("e", 1, "t5_reservoir_souple")
    s.adosse("e", 8, "d:extincteur_mural", haut=2)
    grille(s, 2, 3, "UE AE EA")
    s = S["groupe"]
    s.adosse("n", 1, "moteur_diesel")
    s.adosse("n", 4, "moteur_diesel")
    s.a(8, 2, "u:generateur", "south")
    s.adosse("e", 4, "transformateur")
    for z in (7, 8, 9):
        s.adosse("e", z, "armoire_electrique" if z != 8 else "armoire_electrique_ouverte")
    s.adosse("o", 1, "t5_groupe_electrogene")
    s.adosse("o", 7, "t4_jerricans")
    s.adosse("s", 1, "d:fut_renverse")
    s.adosse("s", 3, "bureau_metal")
    s.adosse("s", 8, "etagere_archives_vide")
    s.dallage(1, 3, 10, 3, RAYURES)
    s.a(4, 6, "cables_au_sol", "south")
    s.a(6, 5, "cables_au_sol", "east")
    for x in (2, 5):
        for y in (3, 4):
            if v.libre(s.x0 + x, C + y, s.z0):
                v.pose(s.x0 + x, C + y, s.z0, "d:gaine_calorifugee")
    grille(s, 3, 3, "AEA EUE AEA")


# ================================================================================================ couloirs et finitions
def m_couloirs(v, S):
    """Tubes, conduits, cloisons de sectionnement et traces de la débandade dans les couloirs des trois niveaux."""
    motif = "AAEAUAADAAEAAEUAAEDA"
    n = 0
    for cle, f in (("ca", A), ("cb", BB), ("cc", C)):
        for s in S[cle]:
            nz = s.z1 - s.z0 >= s.x1 - s.x0
            lon = (s.z1 - s.z0 if nz else s.x1 - s.x0) + 1
            for p in range(2, lon - 1, 3):
                x, z = (1, p) if nz else (p, 1)
                X, Z = s.x0 + x, s.z0 + z
                if not nz and any(a <= X <= b for a, b in ((33, 35), (64, 66))):
                    continue
                e = motif[n % len(motif)]
                n += 1
                s.tubes([(x, z)], e, "east" if nz else "south")
            for p in range(lon):                                                 # conduit d'aération sous le plafond, contre le mur
                x, z = (s.x0, s.z0 + p) if nz else (s.x0 + p, s.z0)
                if v.lire(x, f + 4, z) == 1:
                    v.pose(x, f + 4, z, "d:gros_tuyau_gris")
    # cloisons : le couloir se resserre à 2, montant rayé, tantôt à gauche, tantôt à droite
    for f, l in ((A, ((33, 59, "z"), (64, 59, "z"), (33, 75, "z"), (64, 78, "z"), (47, 55, "x"))),
                 (BB, ((33, 60, "z"), (64, 60, "z"), (33, 82, "z"), (64, 74, "z"), (54, 55, "x"), (42, 84, "x"), (57, 84, "x"))),
                 (C, ((33, 61, "z"), (64, 62, "z"), (33, 74, "z"), (64, 74, "z"), (50, 55, "x"), (42, 84, "x"), (57, 84, "x")))):
        for a, b, axe in l:
            bout = 0 if (a + b + f) % 2 else 2
            x, z = (a + bout, b) if axe == "z" else (a, b + bout)
            v.boite(x, f + 1, z, x, f + 4, z, BETON)
            v.pose(x, f + 1, z, RAYURES)
            for k in range(3):
                q = (a + k, b) if axe == "z" else (a, b + k)
                v.pose(q[0], f + 4, q[1], BETON)
                v.pose(q[0], f, q[1], RAYURES)
    # murs habités : bandes de coffrage, cadrans et synoptiques près des salles techniques
    for cle in ("ca", "cb", "cc"):
        for s in S[cle]:
            nervures(s, 6, BRUT, 4)
    o, e, n = S["cb"][0], S["cb"][1], S["cb"][2]
    panneau(e, "e", 30, 33, 2, 3, "d:panneau_cadrans")                           # serveurs
    panneau(e, "o", 24, 27, 2, 3, "d:panneau_synoptique")
    panneau(n, "s", 14, 19, 2, 3, "d:panneau_synoptique")                        # face aux transmissions
    panneau(S["cc"][2], "n", 14, 16, 2, 3, "d:panneau_cadrans")                  # pompes et groupe électrogène
    panneau(S["cc"][1], "o", 8, 11, 2, 3, "d:panneau_synoptique")
    panneau(S["ca"][2], "s", 5, 8, 2, 3, "d:panneau_synoptique")
    # traces : extincteurs, bancs, armoires, papiers, un barrage
    for x, y, z, nom, face in (
            (33, A + 2, 72, "d:extincteur_mural", "east"), (35, A + 1, 83, "d:siege_gare", "west"), (35, A + 1, 84, "d:siege_gare", "west"), (34, A + 1, 94, "papiers_au_sol", "south"),
            (66, A + 2, 84, "d:extincteur_mural", "west"), (64, A + 1, 73, "armoire_electrique", "east"), (65, A + 1, 62, "gaine_tombee", "south"), (66, A + 1, 95, "casier_militaire", "west"),
            (34, A + 1, 44, "papiers_au_sol", "east"), (55, A + 1, 57, "d:siege_gare", "north"), (54, A + 1, 57, "d:siege_gare", "north"), (40, A + 1, 56, "d:tache_sang[forme=gouttes,pose=sol]", "east"),
            (33, BB + 1, 69, "armoire_electrique", "east"), (35, BB + 1, 72, "fontaine_eau", "west"), (35, BB + 1, 73, "d:siege_gare", "west"), (35, BB + 1, 74, "d:siege_gare", "west"),
            (34, BB + 1, 77, "papiers_au_sol", "south"), (64, BB + 1, 62, "photocopieur", "east"), (66, BB + 2, 70, "d:extincteur_mural", "west"), (65, BB + 1, 80, "papiers_au_sol", "south"),
            (39, BB + 1, 85, "chaise_bureau_renversee", "south"), (60, BB + 1, 86, "plante_morte", "north"), (52, BB + 1, 57, "d:siege_gare", "north"), (53, BB + 1, 57, "d:siege_gare", "north"),
            (38, BB + 1, 55, "classeur_metal", "south"), (34, BB + 1, 45, "cartons_eventres", "south"), (65, BB + 1, 52, "touret_cable", "south"),
            (33, C + 1, 68, "d:siege_gare", "east"), (33, C + 1, 69, "d:siege_gare", "east"), (35, C + 2, 71, "d:extincteur_mural", "west"), (34, C + 1, 79, "papiers_au_sol", "south"),
            (66, C + 1, 77, "poubelle_bureau", "west"), (64, C + 1, 70, "armoire_electrique_ouverte", "east"), (65, C + 1, 72, "cables_au_sol", "south"), (59, C + 1, 85, "sacs_sable", "south"),
            (59, C + 1, 86, "sacs_sable", "south"), (45, C + 1, 57, "touret_cable", "north"), (60, C + 1, 57, "armoire_electrique", "north"), (34, C + 1, 52, "d:tache_sang[forme=trainee,pose=sol]", "south"),
            (65, C + 1, 58, "d:gravats[taille=petit]", "south"), (38, C + 1, 85, "d:tache_sang[forme=gouttes,pose=sol]", "east")):
        if v.libre(x, y, z):
            objet(v, x, y, z, nom, face)


def f_ossature(v, S):
    """Poutres et pilastres : posés à la fin, là où la place est restée libre."""
    for cle, axe, places in (("hall", "x", (4, 14)), ("sas", "z", (3, 10)), ("garde", "x", (4,)), ("habillage", "z", (6,)), ("chambree", "x", (5,)), ("armurerie", "x", (4, 12)),
                             ("equipement", "x", (3, 8, 12)), ("quai_a", "x", (8, 12)), ("filtres", "x", (3, 7)), ("labo", "x", (2, 6)), ("palier_b", "x", (4,)), ("transmissions", "z", (4, 9)), ("chiffre", "x", (4, 8)),
                             ("arch1", "x", (7, 11)), ("arch2", "x", (4, 9)), ("microfilms", "x", (4, 8)), ("quai_b", "x", (7,)), ("foyer", "x", (4,)), ("refectoire", "z", (7, 15)),
                             ("cuisine", "z", (4, 9)), ("vivres", "z", (6,)), ("effondre", "z", (12,)), ("secours", "x", (5,)), ("dortoir1", "x", (2, 7, 11)), ("dortoir2", "x", (4, 8, 12)),
                             ("repos", "z", (4, 8)), ("quai_c", "x", (7,)), ("eau", "x", (3, 7)), ("groupe", "x", (3, 7))):
        ossature(S[cle], axe, places, BRUT if S[cle].murs == BRUT else BETON)
    for cle, pas, deb in (("hall", 5, 2), ("sas", 4, 1), ("palier_b", 4, 1), ("foyer", 4, 1), ("equipement", 4, 2), ("conference", 5, 2), ("transmissions", 4, 1), ("briefing", 6, 2)):
        nervures(S[cle], pas, BRUT, deb)
    s = S["commandement"]                                                        # la grande salle : poutres hautes et pilastres jusqu'au sol
    ossature(s, "z", (0, 23), BETON, pilastres=False)
    ossature(s, "x", (3, 7, 11), BETON)


MEUBLES = [m_effondrement, m_couloirs, m_hall, m_sas, m_vestibule, m_garde, m_decontamination, m_soins, m_chambree, m_briefing, m_filtres, m_labo, m_armurerie, m_equipement, m_quais,
           m_palier_b, m_bureaux, m_conference, m_secretariat, m_archives, m_serveurs, m_transmissions,
           m_commandement, m_foyer, m_refectoire, m_cuisine, m_vivres, m_secours, m_dortoirs, m_sanitaires, m_chambre, m_repos, m_machines]
FINITIONS = [f_ossature]
