"""Abris à semer sur l'île : abri antiatomique de jardin, abri collectif de quartier (défense passive), cave de contrebandiers sous une grange ruinée."""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import blocs as B  # noqa: E402
from registre import batiment  # noqa: E402
from volume import VEC, OPP, DROITE  # noqa: E402,F401
from _bunker import eclairer_noirs, oublier, Salle, passage, porte, garde, objet, bruit, lit_superpose, grille, ossature, nervures, escalier_droit, butte_fine, panneau  # noqa: E402,F401

BETON, BRUT = "d:beton_banche", "c:beton_bunker"
MARCHE, LARME = "polished_deepslate_stairs", "d:tole_larmee"
TOLE = "d:carlingue_kaki"


def tapis_herbe(v, al, x0, z0, x1, z1):
    """Herbes folles sur les bords, là où rien n'est posé."""
    n = bruit(al, (v.p, v.l), 4)
    for z in range(z0, z1 + 1):
        for x in range(x0, x1 + 1):
            if v.lire(x, 0, z) == 0 and v.lire(x, 1, z) == 0 and n[z, x] > 0.2 and al.random() < 0.22:
                v.pose(x, 0, z, "grass_block[snowy=false]")
                v.pose(x, 1, z, "grass" if al.random() < 0.7 else "fern")


# ================================================================================================ abri de jardin
@batiment("abri_jardin", "abri", (13, 7, 19), niveau=3, zones=("valmont", "clairval", "marbois", "hameaux"), cave=7, variantes=3,
          note="abri antiatomique de jardin : trappe et escalier au sud, tube de tôle enterré, échelle de secours au nord")
def abri_jardin(v, al, o):
    f = -5
    # le tube : 5 de large, 10 de long, voûte de tôle
    v.boite(3, f - 1, 3, 9, 0, 13, BRUT)
    v.vide(4, f + 1, 4, 8, f + 3, 12)
    v.boite(4, f, 4, 8, f, 12, "d:linoleum_gris")
    for z in range(4, 13):
        for x in (4, 8):
            v.pose(x, f + 3, z, "d:carlingue_kaki_escalier[facing=%s,half=top]" % ("west" if x == 4 else "east") if "heraliz_decors:carlingue_kaki_escalier" in B.DEFS else TOLE)
        v.boite(4, f + 4, z, 8, f + 4, z, TOLE)
        for x in (3, 9):
            v.boite(x, f + 1, z, x, f + 3, z, TOLE)
    v.murs(3, f + 1, 3, 9, f + 3, 13, TOLE)
    s = Salle.__new__(Salle)
    s.v, s.x0, s.z0, s.x1, s.z1, s.f, s.h, s.nom, s.murs, s.bas, s.dalle = v, 4, 4, 8, 12, f, 3, "Abri", TOLE, None, "d:linoleum_gris"
    v.notes["pieces"] = [{"p": [4, f + 1, 4], "q": [8, f + 3, 12], "nom": "Abri de jardin"}]
    # escalier au sud, porte blindée en bas
    v.boite(4, f, 14, 8, 1, 18, BRUT)
    v.volee(6, f + 1, 14, "south", 5, MARCHE, 1)
    for k in range(5):
        v.vide(6, f + 2 + k, 14 + k, 6, 3 if k > 1 else f + 4 + k, 14 + k)
    porte(v, 6, 13, f, "n", "b:door_bunker", prof=1, cote=0)
    v.boite(4, 1, 15, 4, 1, 18, BRUT)
    v.boite(8, 1, 15, 8, 1, 18, BRUT)
    v.boite(4, 1, 14, 8, 2, 14, BRUT)
    v.boite(4, 2, 15, 8, 2, 15, "air")
    v.boite(4, 3, 14, 8, 3, 14, "d:beton_banche_dalle[type=bottom]")
    for x in (4, 8):
        v.pose(x, 2, 18, "d:beton_banche_dalle[type=bottom]")
    v.vide(5, 1, 15, 7, 2, 18)
    v.boite(5, 0, 16, 5, 0, 18, BRUT)
    v.boite(7, 0, 16, 7, 0, 18, BRUT)
    v.pose(7, 1, 18, "spruce_trapdoor[facing=west,half=bottom,open=true]")
    v.entree(6, 18, "south") if v.lire(6, 0, 18) > 1 else v.entree(6, 18, "south")
    # échelle de secours au nord, bouche d'aération
    v.boite(3, f, 1, 9, -1, 2, BRUT)
    v.vide(6, f + 1, 2, 6, 0, 3)
    v.boite(6, f + 3, 3, 6, 0, 3, TOLE)
    for y in range(f + 1, 1):
        v.pose(6, y, 2, "d:echelle_jaune[facing=south]")
        v.pose(6, y, 1, BRUT)
    v.vide(6, 1, 2, 6, 2, 2)
    v.boite(5, 1, 1, 7, 1, 1, BRUT)
    v.pose(6, 1, 1, "spruce_trapdoor[facing=south,half=bottom,open=true]")
    for x, z in ((4, 6), (8, 10)):                                               # deux bouches d'aération, coiffées, qui trahissent l'abri
        v.boite(x, 1, z, x, 4, z, "d:conduit")
        v.pose(x, 5, z, "d:tole_larmee_dalle[type=bottom]")
    # dedans : couchettes à gauche, vivres à droite, radio, tinette derrière un rideau
    lit_superpose(v, 4, f + 1, 6, "south")
    lit_superpose(v, 4, f + 1, 9, "south")
    s.adosse("e", 1, "nourriture3_etagere_conserves")
    s.adosse("e", 4, str(al.choice(["t3_etagere_atelier", "t4_caisse_radio", "t4_caisse_lampes"])))
    s.adosse("e", 6, "bureau_metal")
    s.a(3, 6, "chaise_bois", "east")
    s.adosse("s", 0, str(al.choice(["t4_sac_a_dos", "t5_caisse_nrbc", "t4_rations"])))
    s.adosse("n", 0, "toilettes")
    s.adosse("n", 4, "d:fut_renverse" if al.random() < 0.3 else "poubelle_bureau")
    s.a(2, 5, "papiers_au_sol", "south")
    s.adosse("s", 4, "soins2_armoire_pharmacie")
    s.plafond(2, 2, "d:lampe_suspendue[taille=petit]")
    s.plafond(2, 6, "d:lampe_suspendue[taille=petit]")
    # butte d'herbe au-dessus
    z, x = np.mgrid[0:v.p, 0:v.l].astype(float)
    h = 3.6 * np.clip(1.3 - np.sqrt(((x - 6) / 5.6) ** 2 + ((z - 8.5) / 7.0) ** 2), 0, 0.85) / 0.85 + bruit(al, x.shape, 3) * 0.25
    h[:, 4:9][14:] = 0
    h[0:4, 5:8] = 0
    h = np.maximum(h, 0)
    butte_fine(v, h, np.where(bruit(al, h.shape, 3) > 0.8, 2, 0))
    eclairer_noirs(v, 3, lambda x, y, z, h: v.pose(x, y, z, "d:lampe_suspendue[taille=petit]") or True, boite=(3, -6, 1, 9, -1, 18), maxi=12)
    tapis_herbe(v, al, 1, 1, 11, 17)


# ================================================================================================ abri collectif
@batiment("abri_collectif", "abri", (43, 7, 37), niveau=3, zones=("tcherno", "clairval", "belcourt", "vertigny", "gaz"), cave=9, variantes=1,
          note="abri collectif de défense passive : kiosque d'escalier au sud, salle commune, dortoir, infirmerie, réserve, groupe, sortie de secours au nord-ouest")
def abri_collectif(v, al, o):
    f = -7
    v.boite(3, f - 1, 5, 40, -1, 27, BETON)
    P = dict(mur=BETON, bas="d:mur_prison_bas", sol="smooth_stone", plafond=BETON)
    commune = Salle(v, 13, 9, 27, 18, f, 4, mur=BETON, bas="d:mur_prison_bas", sol="d:linoleum_vert", plafond=BETON, nom="Salle commune")
    dortoir = Salle(v, 30, 7, 38, 18, f, 4, mur=BETON, bas="d:mur_prison_bas", sol="d:linoleum_gris", plafond=BETON, nom="Dortoir")
    reserve = Salle(v, 5, 7, 10, 18, f, 4, **P, nom="Réserve de l'abri")
    sas = Salle(v, 17, 21, 22, 25, f, 4, **P, nom="Sas")
    soins = Salle(v, 30, 21, 38, 25, f, 3, mur="quartz_bricks", bas="d:mur_prison_bas", sol="d:linoleum_gris", plafond=BETON, nom="Infirmerie de l'abri")
    groupe = Salle(v, 5, 21, 14, 25, f, 3, mur=BRUT, bas=None, sol=LARME, plafond=BRUT, nom="Groupe et ventilation")
    # kiosque et escalier : on descend vers le nord
    escalier_droit(v, 18, 21, 26, 33, f, 0, MARCHE) if False else None
    for k in range(7):
        z, y = 27 + k, f + 1 + k
        v.boite(17, y - 1, z, 22, y + 4, z, BETON)
        v.boite(18, y, z, 21, y, z, "%s[facing=south,half=bottom]" % MARCHE)
        v.vide(18, y + 1, z, 21, y + 4, z)
    v.vide(18, f + 1, 26, 21, f + 3, 26)
    v.boite(18, f, 26, 21, f, 26, "smooth_stone")
    v.boite(17, 0, 30, 22, 3, 35, BETON)
    v.vide(18, 1, 30, 21, 3, 35)
    v.boite(18, 0, 34, 21, 0, 35, "smooth_stone")
    for k in range(3, 7):
        v.vide(18, max(0, f + 2 + k), 27 + k, 21, 3, 27 + k)
    v.boite(16, 4, 29, 23, 4, 36, "d:beton_banche_dalle[type=bottom]")
    v.boite(17, 1, 29, 22, 3, 29, BETON)
    for z in (31, 33):
        for x in (17, 22):
            v.pose(x, 2, z, "glass_pane")
    v.pose(16, 2, 34, "air")
    v.pose(23, 2, 34, "d:panneau_danger[facing=east]")
    v.entree(19, 36, "south")
    # portes
    porte(v, 19, 27, f, "n", "b:door_bunker", prof=1, cote=0, double=True, ouverte=True) if False else None
    v.porte(19, f + 1, 26, "b:door_bunker", "south", "right", True)
    v.boite(18, f + 1, 26, 18, f + 3, 26, BETON)
    v.boite(20, f + 1, 26, 21, f + 3, 26, BETON)
    v.pose(19, f + 3, 26, BETON)
    porte(v, 19, 20, f, "n", "b:metal_door", ouverte=True)
    porte(v, 28, 13, f, "e", "b:metal_door")
    porte(v, 12, 13, f, "o", "b:metal_door")
    porte(v, 34, 19, f, "s", "b:door_office")
    porte(v, 15, 23, f, "e", "b:metal_door") if False else porte(v, 16, 23, f, "o", "b:metal_door")
    porte(v, 23, 23, f, "e", "b:metal_door", prof=7, cote=6)
    porte(v, 8, 19, f, "s", "b:metal_door")
    # sortie de secours : de la réserve, vers le nord-ouest
    v.vide(6, f + 1, 4, 7, f + 2, 6)
    v.boite(5, f - 1, 2, 8, f, 5, BETON)
    v.boite(5, f + 1, 2, 5, 0, 5, BETON)
    v.boite(8, f + 1, 2, 8, 0, 5, BETON)
    v.boite(5, f + 1, 2, 8, 0, 2, BETON)
    v.boite(6, f + 3, 4, 7, 0, 5, BETON)
    v.vide(6, f + 1, 3, 7, 0, 3)
    v.boite(6, f, 3, 7, f, 6, "smooth_stone")
    for y in range(f + 1, 1):
        for x in (6, 7):
            v.pose(x, y, 3, "d:echelle_jaune[facing=south]")
    v.boite(5, 1, 2, 8, 1, 2, BETON)
    v.pose(5, 1, 3, BETON)
    v.pose(8, 1, 3, BETON)
    v.vide(6, 1, 3, 7, 3, 4)
    # ---- salle commune : longues tables, estrade, tableau d'école, guirlande de lampes
    s = commune                                                                  # 15 x 10
    for x0 in (2, 8):
        for i in range(2):
            s.a(x0 + 2 * i, 4, "table_cuisine", "south")
        for i in range(4):
            if (x0 + i) % 5:
                s.a(x0 + i, 3, "chaise_bois" if (x0 + i) % 4 else "chaise_ecole", "south")
                s.a(x0 + i, 5, "chaise_bois", "north")
    s.a(6, 6, "chaise_bois_renversee", "east")
    s.adosse("n", 1, "canape_use")
    s.adosse("n", 4, "meuble_tele")
    s.adosse("n", 8, "tableau_blanc", haut=2)
    s.adosse("n", 11, "bibliotheque")
    s.adosse("n", 12, "t2_bibliotheque")
    s.adosse("s", 1, "cuisine_meuble_bas")
    s.adosse("s", 2, "cuisine_evier")
    s.adosse("s", 3, "cuisine_plaques")
    s.adosse("s", 4, "nourriture2_cuisine_meuble_bas")
    s.adosse("s", 10, "refrigerateur_ouvert")
    s.adosse("s", 12, "nourriture2_etagere_conserves_penchee")
    s.adosse("e", 1, "fontaine_eau")
    s.adosse("e", 7, "tableau_liege", haut=2)
    s.a(12, 7, "papiers_au_sol", "south")
    s.a(1, 7, "papiers_au_sol", "east")
    ossature(s, "z", (4, 10), BETON, False)
    s.tubes([(2, 2), (7, 2), (12, 2), (2, 7), (7, 7), (12, 7), (7, 5)], "AEAAAAU")
    # ---- dortoir : quatre rangs de couchettes, une armoire renversée contre la porte
    s = dortoir                                                                  # 9 x 12
    for z in (1, 4, 7):
        for x in (1, 4, 7):
            if (x, z) != (4, 4):
                lit_superpose(v, s.x0 + x, f + 1, s.z0 + z, "south")
    s.adosse("s", 0, "t2_casiers_ecole_ouverts")
    s.adosse("s", 1, "casiers_ecole")
    s.adosse("s", 2, "casiers_ecole")
    s.adosse("s", 6, "t2_valise")
    s.adosse("s", 7, "t3_etagere_vetements")
    s.a(3, 4, "lit_enfant", "south")
    s.a(5, 4, "t1_coffre_jouets", "south")
    s.a(3, 10, "papiers_au_sol", "south")
    s.tubes([(2, 3), (6, 3), (2, 9), (6, 9)], "EAAU")
    # ---- réserve : la pièce signature, étagères de vivres dont trois en domino
    s = reserve                                                                  # 6 x 12 ; est z 6 ; sud x 3
    for z, n, g in ((0, "etagere_conserves", "west"), (2, "nourriture3_etagere_conserves", "west"), (4, "etagere_medicale", "west"), (7, "etagere_conserves_penchee", "west"), (9, "nourriture3_etagere_conserves_penchee", "west")):
        s.adosse("e", z, n) if z != 4 else None
    for z, n in ((2, "etagere_vetements"), (4, "t3_etagere_atelier"), (6, "etagere_conserves"), (8, "nourriture2_etagere_conserves_tombee")):
        s.adosse("o", z, n)
    s.a(2, 5, "cartons_eventres", "south")
    s.a(3, 8, "cartons_archives", "south")
    s.a(2, 10, "papiers_au_sol", "south")
    s.tubes([(3, 2), (3, 8)], "AA")
    # ---- sas, soins, groupe
    s = sas
    s.adosse("o", 0, "d:combinaison_nrbc")
    s.adosse("o", 4, "d:siege_gare")
    s.adosse("e", 0, "t4_etagere_militaire" if False else "casier_militaire")
    s.adosse("e", 4, "t3_casier_militaire_ouvert")
    s.a(1, 2, "d:masque_gaz_au_sol", "south")
    s.tubes([(3, 2)], "A")
    s = soins                                                                    # 9 x 5 ; nord x 4 ; ouest z 2
    s.adosse("n", 0, "soins3_armoire_pharmacie")
    s.adosse("n", 1, "etagere_medicale")
    s.adosse("n", 6, "soins3_etagere_medicale_penchee")
    s.adosse("s", 1, "lit_hopital")
    s.adosse("s", 3, "pied_perfusion")
    s.adosse("s", 5, "lit_hopital")
    s.adosse("s", 7, "soins2_chariot_soins_renverse")
    s.adosse("e", 1, "lavabo_colonne")
    s.tubes([(2, 2), (7, 2)], "AE")
    s = groupe                                                                   # 10 x 5
    s.adosse("n", 5, "moteur_diesel")
    s.adosse("n", 8, "t3_armoire_electrique_ouverte")
    s.adosse("n", 9, "armoire_electrique")
    s.adosse("s", 0, "cuve_inox")
    s.adosse("s", 4, "d:groupe_ventilation") if "facing" in B.DEFS["heraliz_decors:groupe_ventilation"]["p"] else v.pose(s.x0 + 4, f + 1, s.z1, "d:groupe_ventilation")
    s.adosse("s", 7, "t4_jerricans")
    s.a(3, 2, "cables_au_sol", "south")
    s.tubes([(2, 2), (7, 2)], "UA")
    for z in range(8, 19):                                                       # gaine de ventilation dans la salle commune
        if v.libre(13, f + 4, z):
            v.pose(13, f + 4, z, "d:conduit")
    eclairer_noirs(v, 3, lambda x, y, z, h: v.pose(x, y, z, "d:neon_plafonnier[facing=south]") or True, boite=(3, -8, 2, 40, -1, 34), maxi=12)
    tapis_herbe(v, al, 1, 1, 41, 35)


# ================================================================================================ cave de contrebandiers
@batiment("cave_contrebandiers", "abri", (27, 11, 25), niveau=4, zones=("cote", "marbois", "hameaux"), cave=8, variantes=1,
          note="grange de pierre au toit tombé ; trappe sous le foin vers une cave voûtée : tonneaux, faux mur, réserve d'armes ; souterrain qui ressort dans un puits sec")
def cave_contrebandiers(v, al, o):
    f = -6
    PIERRE, VOUTE = "cobblestone", "stone_bricks"
    # ---- la grange : murs de pierre, toit à moitié tombé
    x0, z0, x1, z1 = 4, 5, 17, 14
    v.boite(x0, -3, z0, x1, 0, z1, PIERRE)
    v.boite(x0 + 1, 0, z0 + 1, x1 - 1, 0, z1 - 1, "coarse_dirt")
    v.vide(x0 + 1, 1, z0 + 1, x1 - 1, 8, z1 - 1)
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if x in (x0, x1) or z in (z0, z1):
                h = 4 if x < 12 else max(1, min(4, int(round(4.6 - max(0, x - 12) * 0.45 - (max(0, z - z0) * 0.32 if x == x1 else 2.0 if z == z1 else 0) + al.normal() * 0.3))))
                for y in range(1, 5):
                    if y <= h:
                        v.pose(x, y, z, "mossy_cobblestone" if al.random() < 0.18 else PIERRE)
    for k in range(5):                                                           # pignon ouest entier ; à l'est, il n'en reste qu'un bout près du mur nord
        v.boite(x0, 5 + k, z0 + k, x0, 5 + k, z1 - k, PIERRE)
    for k in range(6):                                                           # toit de bardeaux sur la moitié ouest
        for x in range(x0 - 1, 11 - (k % 2) + int(al.integers(0, 2))):
            for z, g in ((z0 - 1 + k, "south"), (z1 + 1 - k, "north")):
                if z0 - 1 + k <= z1 + 1 - k:
                    v.pose(x, 4 + k, z, "d:bardeau_escalier[facing=%s,half=bottom]" % g)
    for x in (7, 10):                                                            # charpente
        for z in range(z0 + 1, z1):
            if x != 13 or z > 8:
                v.pose(x, 4, z, "spruce_log[axis=z]")
    v.vide(9, 1, z1, 11, 3, z1)
    v.boite(9, 4, z1, 11, 4, z1, "spruce_log[axis=x]")
    v.entree(10, z1 + 1, "south")
    for x, z, n, g in ((13, 7, "d:gravats[taille=grand]", "south"), (15, 9, "d:gravats[taille=moyen]", "south"), (14, 11, "d:gravats[taille=petit]", "south"), (12, 6, "t2_brouette", "south"), (5, 12, "t1_etal_bois", "east") if False else (5, 11, "t2_outils_jardin", "east"),
                       (15, 6, "chaise_bois_renversee", "south")):
        objet(v, x, 1, z, n, g) if v.libre(x, 1, z) else None
    for x, z, h in ((5, 6, 2), (6, 6, 2), (5, 7, 1), (7, 6, 1), (6, 7, 1)):       # foin
        v.boite(x, 1, z, x, h, z, "hay_block[axis=%s]" % ("x" if (x + z) % 2 else "y"))
    # trappe : escalier raide au fond de la grange, sous le foin ; on descend vers le sud
    for k in range(6):
        z, y = 7 + k, -k
        v.vide(11, y + 1, z, 12, 3 if k < 3 else y + 3, z)
        v.boite(11, y, z, 12, y, z, "cobblestone_stairs[facing=north,half=bottom]")
        v.boite(11, y - 1, z, 12, y - 1, z, PIERRE)
        for x in (10, 13):
            v.boite(x, y, z, x, min(0, y + 3), z, PIERRE)
    for z in range(7, 11):
        garde(v, 10, 1, z, "e") if v.libre(10, 1, z) else None
        garde(v, 13, 1, z, "o") if v.libre(13, 1, z) else None
    v.pose(11, 1, 6, "hay_block[axis=x]")
    # ---- la cave : voûtes basses
    s = Salle(v, 4, 13, 14, 20, f, 3, mur=VOUTE, bas=None, sol="cobblestone", plafond=VOUTE, nom="Cave voûtée")
    v.vide(11, f + 1, 12, 12, f + 3, 12)
    v.boite(11, f, 12, 12, f, 12, PIERRE)
    for x in (4, 9, 14):                                                         # arcs
        for z in range(13, 21):
            if x == 9:
                v.pose(x, f + 3, z, "stone_brick_stairs[facing=%s,half=top]" % ("west" if z % 2 else "east")) if v.libre(x, f + 3, z) and z in (13, 14, 19, 20) else None
    for z in (14, 16, 18):
        s.a(0, z - 13, "t2_tonneau" if z == 14 else "barrel[facing=east,open=false]", "east")
        v.pose(4, f + 2, z, "barrel[facing=east,open=false]") if z != 14 and v.libre(4, f + 2, z) else None
    s.adosse("s", 2, "t3_etagere_archives" if False else "etagere_garage")
    s.adosse("s", 5, "t3_etagere_garage_penchee")
    s.adosse("s", 8, "t2_casier_vin")
    s.a(6, 3, "table_cuisine", "south")
    s.a(6, 2, "chaise_bois", "south")
    s.a(7, 4, "chaise_bois_renversee", "north")
    s.a(1, 1, "t4_caisse_bois_longue", "south")
    s.a(3, 5, "papiers_au_sol", "south")
    s.plafond(6, 4, "d:lampe_suspendue[taille=petit]")
    # faux mur : une bibliothèque-étagère entrouverte vers la réserve d'armes
    a = Salle(v, 17, 13, 22, 18, f, 3, mur=VOUTE, bas=None, sol="spruce_planks", plafond=VOUTE, nom="Réserve cachée")
    passage(v, 15, 15, 16, 15, f, 2, sol="cobblestone")
    a.adosse("n", 0, "t4_caisse_fusils")
    a.adosse("n", 3, "t5_caisse_lance_roquettes") if False else a.adosse("n", 3, "t4_caisse_grenades")
    a.adosse("e", 1, "t5_caisse_munitions_lourdes")
    a.adosse("e", 4, "armoire_fusils_ouverte")
    a.adosse("s", 0, "t3_etagere_atelier")
    a.adosse("s", 3, "munitions4_caisses_militaires_renversees")
    a.a(2, 2, "papiers_au_sol", "south")
    a.plafond(3, 3, "d:lampe_suspendue[taille=petit]")
    # souterrain vers le puits sec
    passage(v, 19, 11, 19, 12, f, 2, sol="gravel")
    v.vide(19, f + 1, 5, 20, f + 2, 11)
    v.boite(18, f, 4, 21, f, 11, "gravel")
    for z in range(4, 12):
        for x in (18, 21):
            v.boite(x, f + 1, z, x, f + 2, z, "dirt" if z % 3 else "spruce_log[axis=y]")
        v.boite(18, f + 3, z, 21, f + 3, z, "spruce_planks" if z % 3 == 0 else "dirt")
    v.boite(18, f + 1, 4, 21, f + 2, 4, PIERRE)
    v.pose(19, f + 2, 9, "d:lampe_mineur[pose=mur,facing=east]")
    for y in range(f + 1, 1):                                                    # le puits, 2 x 2, échelle de corde
        for x in range(21, 25):
            for z in range(4, 8):
                bord = x in (21, 24) or z in (4, 7)
                v.pose(x, y, z, "mossy_cobblestone" if bord and (x + y + z) % 4 == 0 else PIERRE if bord else "air")
    v.boite(21, f, 4, 24, f, 7, "gravel")
    v.vide(21, f + 1, 5, 21, f + 2, 6)
    for y in range(f + 1, 1):
        v.pose(23, y, 5, "ladder[facing=west]")
        v.pose(24, y, 5, PIERRE)
    for x in range(21, 25):
        for z in range(4, 8):
            if x in (21, 24) or z in (4, 7):
                v.pose(x, 1, z, "cobblestone_wall")
    v.vide(21, 1, 6, 21, 1, 6)
    for z in (4, 7):
        v.boite(21, 2, z, 21, 3, z, "spruce_fence")
        v.boite(24, 2, z, 24, 3, z, "spruce_fence")
    v.boite(20, 4, 3, 25, 4, 8, "d:bardeau_dalle[type=bottom]")
    oublier(v, 5, 4, 6, 16, 8, 13)
    eclairer_noirs(v, 3, lambda x, y, z, h: v.pose(x, y, z, "d:lampe_suspendue[taille=petit]") or True, boite=(3, -7, 3, 25, -1, 21), maxi=12)
    tapis_herbe(v, al, 1, 1, 25, 23)
