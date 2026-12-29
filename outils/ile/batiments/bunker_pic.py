"""Bunker du Pic : base de recherche creusée dans un dôme de roche bas, à moitié pris dans sa colline (28/12 : le propriétaire ne veut plus de pic ni de falaise ;
le piton de 44 blocs est devenu une bosse ronde de 30, « une sorte de sphère qui monte un peu, un peu plat, et qui redescend » ; villes/bunkers.py pose la colline autour).
29/12 (revue de la carte : « ça reste une falaise ») : le dôme est ENTERRÉ. terrain/dome.py monte une colline d'herbe jusqu'à son sommet sur tous les côtés ; ici, la roche
ne reste qu'autour de la porte (FRONT : 22 blocs de large, un auvent), et le reste de la façade est taillé en talus d'herbe au-dessus de la cour (`berges`, `talus`).

Façade sud (z grand) : l'aire bétonnée et l'écluse sous un surplomb. Côté ouest (x petit) : falaise à pic et baie vitrée de l'observatoire ; à la pose, `quarts=3`
met l'entrée à l'est (le chemin arrive par là) et la baie au sud, au-dessus de la vallée.
Au milieu, une grande caverne et sa tour d'escalier en acier relient quatre niveaux (planchers à -8, 0, +8, +16) : spécimens et confinement en bas ; labo, salle blanche,
serveurs, quartiers à l'entrée ; archives et contrôle sur la passerelle ; observatoire en haut. Sortie de secours : boyau qui débouche à 3 blocs du sol, on en saute.
L'histoire : une cuve s'est brisée en bas ; le confinement a tenu quelques heures ; les derniers se sont enfermés à l'observatoire."""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import blocs as B  # noqa: E402
from registre import batiment  # noqa: E402
from _bunker import (Salle, passage, porte, garde, lit_superpose, bruit, bruit3, roche, grotte, objet, ossature, grille, vitre, planter, nervures, panneau, suspension, suspendu, combler, oublier, etancher, paroi, sans_flottants, rallumer, eclairer_noirs, alleger, clarte)  # noqa: E402
from _salles import porte_bunker  # noqa: E402

BAS, SOL, HAUT, CIME = -8, 0, 8, 16          # planchers des quatre niveaux
BP, GRIS, BLANC = "d:beton_polaire", "d:panneau_polaire_gris", "d:panneau_polaire_blanc"
CLAIR, ENDUIT, VERT, BLEU = "d:enduit_blanc_use", "d:enduit_blanc", "d:beton_peint_vert", "d:beton_peint_bleu"         # murs clairs et soubassement peint
LARME, ACIER, RAYURES = "d:tole_larmee", "d:treillis_acier", "magenta_concrete"
MARCHE = "d:tole_larmee_escalier"
LABO = dict(mur=BLANC, bas="d:carrelage_blanc", sol="d:carrelage_blanc", plafond="d:plafond_dalles")
BETON = dict(mur=BP, bas=GRIS, sol=BP, plafond=BP)
ARCT, ME, BU = "d:porte_arctique", "b:metal_door", "b:door_bunker"


@batiment("bunker_pic", "bunker", (96, 48, 102), niveau=6, zones=("bunker_pic",), cave=14, unique=True, variantes=1,
          note="base de recherche dans un dôme de roche bas ; entrée au sud (carte) ; baie de l'observatoire à l'ouest : poser avec quarts=3 au bord de la falaise")
def bunker_pic(v, alea, o):
    massif(v, alea)
    S = {}
    creuser(v, S, alea)
    for b in ((32, -1, 3, 63, 7, 24), (28, 7, 3, 67, 15, 24), (26, -10, 22, 69, -1, 57), (66, -10, 25, 91, -1, 53), (26, 0, 22, 69, 16, 56)):
        etancher(v, *b)
        sans_flottants(v, *b)
    etancher(v, 2, -12, 2, 94, 14, 67)                                           # aucune pièce ne perce la falaise : l'écluse reste la seule entrée
    etancher(v, 12, 15, 24, 60, 24, 56)
    PAROI = o.get("paroi") or {"stone": "tuff", "andesite": "stone", "tuff": "deepslate"}
    for b in ((6, -13, 3, 91, 7, 56), (28, 8, 3, 67, 15, 56), (25, 16, 28, 58, 23, 50)):
        paroi(v, *b, PAROI)
    soutenements(v)
    puits_de_jour(v)
    tour(v)
    portes(v, S)
    if not o.get("vide"):
        for m in MEUBLES:
            m(v, S)
        for m in FINITIONS:
            m(v, S)
        from _scenes import archives, atelier, reserve                           # le milieu des grandes pièces, rempli par les scènes communes
        s = S["machines"]
        atelier(v, s.x0 + 5, BAS + 1, s.z0 + 9, 9, 8, niveau=4, butin=1)
        s = S["palier"]
        archives(v, s.x0, CIME + 1, s.z0 + 14, 11, 4, theme="polaire", niveau=5, butin=1, desordre=1)
        s = S["observatoire"]
        reserve(v, s.x0 + 5, CIME + 1, s.z0 + 19, 11, 8, themes=("polaire", "militaire"), niveau=5, butin=1, dense=0.7)
        alleger(v, 84, garder=("t6", "munitions6"))
        for p in v.notes["pieces"]:                                              # les pannes de lumière ne laissent jamais une pièce illisible
            if p["nom"] and p["nom"] not in ("Armurerie", "Chambrée"):
                rallumer(v, (*p["p"], p["q"][0], max(p["q"][1], p["p"][1] + 5), p["q"][2]), 5.0)
    talus(v)
    aire(v, alea)
    combler(v)
    if not o.get("vide"):
        def tube(x, y, z, h):                                                    # tube au plafond, ou pendu sous une voûte haute
            if h <= 6:
                v.pose(x, y, z, "d:neon_plafonnier[facing=%s]" % ("east" if (x + z) % 2 else "south"))
            else:
                suspendu(v, x, y - h + 6, z, "A", "south")
            return True
        v.notes["lampes_ajoutees"] = eclairer_noirs(v, 3, tube)
    habiller(v)
    verdure(v, alea, False)                                                      # plus d'arbre planté ici : la colline qui recouvre le dôme porte les siens (villes/bunkers.py)
    if not o.get("vide"):
        clarte(v, CLARTES)
    v.notes["sol"] = "enterre"


# clarté d'ambiance entre les lampes : laboratoire et salle blanche presque blancs, serveurs et machines plus sombres (8 ailleurs)
CLARTES = {"Salle blanche": 13, "Laboratoire": 12, "Sas de la salle": 12, "Sas": 11, "Salle de contrôle": 11, "Sanitaires": 11, "Chambre froide": 11, "Grande caverne": 10, "Réfectoire": 10,
           "Archives": 10, "Bureau": 10, "Bibliothèque": 10, "Armurerie": 10, "Palier": 10, "Observatoire": 10, "Hall des spécimens": 10, "Confinement": 10, "Serveurs": 9, "Machines": 9, "Chambrée": 9}


PIERRES = tuple(B.ID(k) for k in ("stone", "andesite", "tuff", "deepslate"))


# ================================================================================================ la roche
def massif(v, alea):
    H = v.h + v.cave
    y = np.arange(-v.cave, v.h)
    Y = np.maximum(y, 0)
    z, x = np.mgrid[0:v.p, 0:v.l].astype(np.float32)
    lim = lambda a, b: np.interp(Y, a, b)[:, None, None].astype(np.float32)  # noqa: E731
    # un dôme : les mêmes parois jusqu'aux pièces du haut (plafonds à 23), puis une calotte ronde au lieu de la flèche (sommet à 30)
    xo, xe = lim([0, 6, 14, 22, 27, 31], [1.0, 1.5, 3.4, 4.5, 6.5, 11]), lim([0, 6, 15, 19, 25, 28, 31], [94.5, 94.5, 92, 83, 70, 64, 58])
    zn, zs = lim([0, 10, 16, 22, 27, 31], [3, 3, 4.5, 11, 16, 21]), lim([0, 8, 16, 22, 26, 31], [74, 73, 70, 64, 60, 56])
    p = 3.2
    r = (np.abs((x - (xo + xe) / 2) / ((xe - xo) / 2)) ** p + np.abs((z - (zn + zs) / 2) / ((zs - zn) / 2)) ** p) ** (1 / p)
    n = bruit3(alea, (H, v.p, v.l), (6, 11, 11)) * 0.042 + bruit3(alea, (H, v.p, v.l), (3, 4, 4)) * 0.018 + (np.sin(y * 1.05)[:, None, None] * 0.010).astype(np.float32)
    n[: v.cave] = 0
    plein = r + n * (1 - np.clip((Y - 22) / 6, 0, 1)[:, None, None]).astype(np.float32) + (np.clip((Y - 22) / 8.6, 0, None) ** 3)[:, None, None].astype(np.float32) < 1
    yy = y[:, None, None].astype(np.float32)
    brosse = np.sqrt(((x - 47.5) / 11.5) ** 2 + ((yy - 12.5) / 6.5) ** 2 + ((z - 68) / 11) ** 2) + n * 1.2    # l'auvent de roche au-dessus de la porte, pas plus large qu'elle
    plein |= (brosse < 1) & (yy >= 8)
    # ne garder que ce qui touche le sol
    from scipy import ndimage as nd
    lab, k = nd.label(plein)
    plein = lab == lab[v.cave + 1, 38, 48]
    v.a[plein] = roche(alea, v.a.shape)[plein]


def creuser(v, S, al):
    # abri sous le surplomb, devant l'écluse
    z, x = np.mgrid[68:102, 0:96]
    haut = np.where(np.abs(x - 47.5) < ABRI, 9.5 - (np.abs(x - 47.5) / ABRI) ** 4 * 4.0, 0)
    haut = haut + np.maximum(0, z - 74) * 0.25
    for y in range(1, 12):
        w = (y <= haut) & (z >= 68)
        v.a[y + v.cave, 68:102][w] = 1
    # ---- niveau d'entrée
    S["sas"] = Salle(v, 41, 57, 54, 66, SOL, 5, mur=BP, bas=GRIS, sol=LARME, plafond=BP, nom="Sas")
    S["caverne"] = grotte(v, al, 30, 26, 65, 53, SOL, 14, 2.6, 5.0, BP, "gravel", nom="Grande caverne")
    passage(v, 45, 53, 50, 56, SOL, 4, sol=LARME)
    couloir(v, 8, 38, 29, 40, SOL)
    couloir(v, 66, 38, 87, 40, SOL)
    S["refectoire"] = Salle(v, 8, 22, 27, 35, SOL, 4, mur=ENDUIT, bas=BLEU, sol="d:linoleum_gris", plafond="d:plafond_dalles", nom="Réfectoire et cuisine")
    S["chambree"] = Salle(v, 8, 43, 16, 53, SOL, 4, mur=CLAIR, bas=BLEU, sol="d:linoleum_gris", plafond=BP, nom="Chambrée")
    S["sanitaires"] = Salle(v, 19, 43, 27, 53, SOL, 3, mur="d:carrelage_blanc", bas="d:carrelage_blanc", sol="d:carrelage_vert", plafond="d:plafond_dalles", nom="Sanitaires")
    S["labo"] = Salle(v, 69, 20, 87, 35, SOL, 5, **LABO, nom="Laboratoire principal")
    S["douches"] = Salle(v, 69, 43, 72, 54, SOL, 4, mur=BLANC, bas=BLANC, sol=LARME, plafond=BLANC, nom="Sas de la salle blanche")
    S["blanche"] = Salle(v, 75, 43, 87, 54, SOL, 4, mur=BLANC, bas=BLANC, sol="d:carrelage_blanc", plafond=BLANC, nom="Salle blanche")
    S["serveurs"] = grotte(v, al, 36, 6, 59, 21, SOL, 6, 1.6, 1.8, "d:sol_technique", "d:sol_technique", nom="Serveurs")
    passage(v, 45, 22, 50, 26, SOL, 4, sol=BP)
    # ---- passerelle
    S["archives"] = grotte(v, al, 32, 6, 63, 21, HAUT, 5, 1.2, 1.0, "polished_deepslate", "polished_deepslate", nom="Archives")
    passage(v, 45, 22, 50, 25, HAUT, 3, sol=LARME)
    S["controle"] = Salle(v, 69, 38, 86, 50, HAUT, 5, mur=CLAIR, bas=BLEU, sol="d:sol_technique", plafond="d:plafond_dalles", nom="Salle de contrôle")
    S["directeur"] = Salle(v, 69, 26, 86, 35, HAUT, 4, mur=ENDUIT, bas="c:lambris", sol="d:parquet_sombre", plafond="d:plafond_dalles", nom="Bureau du directeur")
    S["detente"] = Salle(v, 9, 30, 26, 48, HAUT, 4, mur=ENDUIT, bas="c:lambris", sol="d:parquet_clair", plafond="d:plafond_dalles", nom="Bibliothèque")
    S["armurerie"] = Salle(v, 39, 57, 56, 65, HAUT, 4, mur=CLAIR, bas=VERT, sol=LARME, plafond=BP, nom="Armurerie")
    # ---- cime
    S["palier"] = Salle(v, 40, 30, 55, 47, CIME, 5, mur=CLAIR, bas=BLEU, sol=BP, plafond=BP, nom="Palier de la cime")
    couloir(v, 26, 38, 39, 40, CIME)
    S["observatoire"] = Salle(v, 9, 26, 25, 52, CIME, 6, mur=CLAIR, bas=BLEU, sol="d:linoleum_gris", plafond=BP, nom="Observatoire")
    passage(v, 26, 38, 26, 40, CIME, 4, sol=BP)
    # ---- fond
    S["specimens"] = grotte(v, al, 30, 26, 65, 53, BAS, 5, 2.0, 1.2, BP, "gravel", nom="Hall des spécimens")
    couloir(v, 8, 38, 29, 40, BAS)
    for i, x in enumerate((8, 15, 22)):
        for j, z in enumerate((31, 43)):
            S["cellule%d" % (i * 2 + j)] = Salle(v, x, z, x + 4, z + 4, BAS, 3, mur=BLANC, bas=BLANC, sol=GRIS, plafond=BLANC, nom="Confinement %d" % (i * 2 + j + 1))
    S["machines"] = grotte(v, al, 69, 28, 87, 50, BAS, 5, 1.4, 1.0, BP, "gravel", nom="Machines")
    passage(v, 66, 38, 69, 41, BAS, 4, sol=BP)
    S["froid"] = Salle(v, 36, 10, 59, 22, BAS, 4, mur=BLANC, bas=GRIS, sol=LARME, plafond=BLANC, nom="Chambre froide")
    boyau(v)


def couloir(v, x0, z0, x1, z1, f, h=4):
    """Galerie dans la roche : parois nues, plancher de béton, arceaux d'acier tous les cinq blocs."""
    v.vide(x0, f + 1, z0, x1, f + h, z1)
    v.boite(x0, f, z0, x1, f, z1, BP)
    for x in range(x0 + 2, x1, 5):
        for z in (z0 - 1, z1 + 1):
            v.boite(x, f + 1, z, x, f + h, z, ACIER)
        v.boite(x, f + h + 1, z0 - 1, x, f + h + 1, z1 + 1, ACIER)


BOYAU = [(51, 53, 0), (54, 58, 5), (59, 60, 0), (61, 66, 6), (67, 69, 0)]


def boyau(v):
    """Sortie de secours : des machines, x 78..80, monte vers le sud et débouche dans la paroi, plancher à +3 (on marche à 4)."""
    f = BAS
    for z0, z1, dh in BOYAU:
        for k, z in enumerate(range(z0, z1 + 1)):
            y = f + (k + 1 if dh else 0)
            v.vide(78, y + 1, z, 80, y + 4, z)
            v.boite(78, y, z, 80, y, z, "%s[facing=south,half=bottom]" % MARCHE if dh else LARME)
            if dh:
                v.boite(78, y - 1, z, 80, y - 1, z, "stone")
        f += dh
    z = np.arange(70, 80)
    for q in z:                                                                  # au-delà de la paroi : de l'air
        v.vide(77, 4, q, 81, 7, q)
    v.notes["sortie_secours"] = {"p": [79, 4, 70], "face": "south"}


# ================================================================================================ tour d'escalier et passerelle
def tour(v):
    X0, X1, Z0, Z1 = 44, 51, 36, 43                                              # carré extérieur ; paliers de 2 x 2 aux coins
    # trémies : plancher d'entrée ouvert (sauf palier sud-ouest et volée sud), plancher de la cime
    v.vide(44, -3, 36, 51, 0, 41)
    v.vide(44, 14, 36, 51, 16, 43)
    v.boite(44, SOL, 42, 51, SOL, 43, LARME)
    M = MARCHE
    paliers = [("SO", 44, 42), ("SE", 50, 42), ("NE", 50, 36), ("NO", 44, 36)]
    P = dict((n, (x, z)) for n, x, z in paliers)
    for n, y in (("NE", BAS), ("NO", BAS + 4), ("SO", SOL), ("SE", SOL + 4), ("NE", HAUT), ("NO", HAUT + 4), ("SO", CIME)):
        x, z = P[n]
        v.boite(x, y, z, x + 1, y, z + 1, LARME)
        v.vide(x, y + 1, z, x + 1, y + 3, z + 1)
    v.volee(49, BAS + 1, 37, "west", 4, M, 2)
    v.volee(45, BAS + 5, 38, "south", 4, M, 2)
    v.volee(46, SOL + 1, 42, "east", 4, M, 2)
    v.volee(50, SOL + 5, 41, "north", 4, M, 2)
    v.volee(49, HAUT + 1, 37, "west", 4, M, 2)
    v.volee(45, HAUT + 5, 38, "south", 4, M, 2)
    # poteaux et cage du monte-charge
    for x in (43, 52):
        for z in (35, 44):
            v.boite(x, BAS + 1, z, x, CIME - 1, z, ACIER)
    for x in (46, 49):
        for z in (38, 41):
            v.boite(x, BAS + 1, z, x, CIME + 4, z, ACIER)
    for y in range(BAS + 1, CIME + 5):
        if y in (SOL + 1, SOL + 2, SOL + 3, CIME + 1, CIME + 2, CIME + 3):
            continue
        for x in (47, 48):
            v.pose(x, y, 38, "d:grillage")
            v.pose(x, y, 41, "d:grillage")
        for z in (39, 40):
            v.pose(46, y, z, "d:grillage")
            v.pose(49, y, z, "d:grillage")
    v.boite(47, BAS + 1, 39, 48, BAS + 1, 40, "d:tole_larmee_dalle[type=bottom]")   # la cabine est restée au fond
    v.boite(47, BAS + 2, 39, 48, BAS + 4, 40, LARME)
    for y in range(BAS + 5, CIME + 4):
        v.pose(47, y, 39, "chain[axis=y]")
    v.boite(46, SOL, 38, 49, SOL, 41, LARME)
    v.vide(47, SOL, 39, 48, SOL, 40)
    v.boite(46, CIME, 38, 49, CIME, 41, LARME)
    v.vide(47, CIME, 39, 48, CIME, 40)
    # passerelle sur le pourtour de la caverne, pont vers la tour
    for x0, z0, x1, z1 in ((29, 25, 31, 54), (64, 25, 66, 54), (29, 25, 66, 27), (29, 52, 66, 54)):
        v.vide(x0, HAUT + 1, z0, x1, HAUT + 3, z1)
        v.boite(x0, HAUT, z0, x1, HAUT, z1, LARME)
    v.vide(52, HAUT + 1, 36, 63, HAUT + 3, 37)
    v.boite(52, HAUT, 36, 63, HAUT, 37, LARME)
    for z in range(28, 52):
        garde(v, 31, HAUT + 1, z, "e")
        if z not in (36, 37):
            garde(v, 64, HAUT + 1, z, "o")
    for x in range(32, 64):
        garde(v, x, HAUT + 1, 27, "s")
        garde(v, x, HAUT + 1, 52, "n")
    for x in range(53, 63):
        garde(v, x, HAUT + 1, 36, "n")
        garde(v, x, HAUT + 1, 37, "s")
    for x, z in ((31, 33), (31, 46), (64, 31), (64, 46), (39, 27), (56, 27), (39, 52), (56, 52), (57, 36), (57, 37)):
        v.boite(x, SOL + 1, z, x, HAUT - 1, z, ACIER)
    # bords de la trémie d'entrée et de la cime
    for x in range(43, 53):
        garde(v, x, SOL + 1, 35, "s") if v.libre(x, SOL + 1, 35) else None
        garde(v, x, CIME + 1, 35, "s") if v.libre(x, CIME + 1, 35) else None
    for z in range(36, 42):
        for y in (SOL + 1, CIME + 1):
            garde(v, 43, y, z, "e")
            garde(v, 52, y, z, "o")
    for z in (42, 43):
        garde(v, 52, CIME + 1, z, "o")
    for x in range(46, 52):
        garde(v, x, CIME + 1, 44, "n") if v.libre(x, CIME + 1, 44) else None


def soutenements(v):
    """Murs de béton coulés contre la roche de la grande caverne, autour des quatre passages : la paroi brute reste apparente dans les angles."""
    for x0, x1, z0, z1, h in ((29, 29, 32, 46, 7), (66, 66, 32, 46, 7), (39, 56, 24, 25, 7), (39, 56, 54, 55, 7)):
        for y in range(1, h + 1):
            for z in range(z0, z1 + 1):
                for x in range(x0, x1 + 1):
                    if v.lire(x, y, z) in PIERRES or v.lire(x, y, z) == 1 and not (45 <= x <= 50 and y <= 4 or 38 <= z <= 40 and y <= 4 and not 39 <= x <= 56):
                        v.pose(x, y, z, BP if y > 1 else GRIS)
    for x in (29, 66):                                                           # arceaux et linteaux d'acier
        for z in (32, 36, 42, 46):
            v.boite(x, 1, z, x, 7, z, ACIER)
        v.boite(x, 7, 32, x, 7, 46, ACIER)
    for z in (25, 54):
        for x in (39, 43, 52, 56):
            v.boite(x, 1, z, x, 7, z, ACIER)
        v.boite(39, 7, z, 56, 7, z, ACIER)


def puits_de_jour(v):
    """Cheminée naturelle de la voûte jusqu'au ciel, fermée en haut par deux grilles : la lumière du jour tombe dans la caverne, personne n'y passe."""
    z, x = np.mgrid[40:53, 53:66]
    for y in range(9, v.h - 1):
        cx, cz = 59.5 - (y - 9) * 0.05, 46.0 + math.sin(y * 0.35) * 0.8
        r = 3.1 + 0.5 * math.sin(y * 0.8) - max(0, y - 13) * 0.02
        w = np.hypot(x - cx, z - cz) <= r
        s = v.a[y + v.cave, 40:53, 53:66]
        roc = np.isin(s, [B.ID("stone"), B.ID("andesite"), B.ID("tuff"), B.ID("deepslate")])
        s[w & (roc | (s <= 1))] = 1                                              # jusqu'en haut du volume : la terre de la colline ne bouche pas le puits
    pris = v.a[v.cave:, 40:53, 53:66]
    for zz in range(40, 53):
        for xx in range(53, 66):
            col = v.a[v.cave + 9:, zz, xx]
            if (col == 1).sum() > 6 and math.hypot(xx - 59.3, zz - 46) <= 4.3:
                haut = max((k for k in range(9, v.h) if any(v.lire(xx + a, k, zz + b) > 1 for a in (-2, -1, 0, 1, 2) for b in (-2, -1, 0, 1, 2) if v.dedans(xx + a, k, zz + b))), default=0)
                for k in (min(haut, 24) - 3, min(haut, 24) - 5):
                    if v.lire(xx, k, zz) == 1:
                        v.pose(xx, k, zz, "d:grille_toit")
    del pris


def portes(v, S):
    porte(v, 24, 37, SOL, "n", ME)
    porte(v, 12, 37, SOL, "n", ME)
    porte(v, 12, 41, SOL, "s", ME)
    porte(v, 23, 41, SOL, "s", "d:porte_sanitaires")
    porte(v, 17, 50, SOL, "e", "d:porte_sanitaires")
    vitre(v, 72, 36, 80, 37, SOL + 2, SOL + 3)                                   # le labo se voit du couloir
    v.boite(72, SOL + 2, 37, 80, SOL + 3, 37, "air")
    porte(v, 84, 37, SOL, "n", ARCT)
    porte(v, 70, 37, SOL, "n", ARCT)
    porte(v, 70, 41, SOL, "s", ARCT)
    porte(v, 73, 51, SOL, "e", ARCT)
    porte(v, 84, 41, SOL, "s", ARCT)
    vitre(v, 76, 41, 81, 42, SOL + 2, SOL + 3)
    v.vide(66, HAUT + 1, 43, 68, HAUT + 3, 45)                                   # salle de contrôle : baie et porte arrachée
    v.boite(66, HAUT, 43, 68, HAUT, 45, LARME)
    for z0, z1 in ((38, 42), (46, 50)):
        v.vide(67, HAUT + 2, z0, 67, HAUT + 3, z1)
        v.boite(68, HAUT + 2, z0, 68, HAUT + 3, z1, "glass_pane")
    porte(v, 67, 30, HAUT, "e", "b:door_office")
    porte(v, 42, 55, HAUT, "s", ME)                                              # armurerie : une porte fermée, l'autre arrachée
    passage(v, 52, 55, 53, 56, HAUT, 3, sol=LARME)
    porte(v, 80, 37, HAUT, "n", "b:door_office")
    porte(v, 28, 39, HAUT, "o", "b:door_office")
    for i, x in enumerate((8, 15, 22)):                                          # confinement : vitre et porte par cellule
        porte(v, x + 1, 37, BAS, "n", ARCT, ouverte=(i == 1))
        porte(v, x + 1, 41, BAS, "s", ARCT, ouverte=(i == 2))
        for a in (x + 3, x + 4):
            v.vide(a, BAS + 2, 37, a, BAS + 3, 37); v.boite(a, BAS + 2, 36, a, BAS + 3, 36, "glass_pane")
            v.vide(a, BAS + 2, 41, a, BAS + 3, 41); v.boite(a, BAS + 2, 42, a, BAS + 3, 42, "glass_pane")
    passage(v, 46, 23, 49, 26, BAS, 3, sol=LARME)
    # la baie de l'observatoire, taillée dans la falaise ouest
    v.boite(0, CIME + 1, 27, 6, CIME + 7, 51, "")
    v.boite(4, CIME, 27, 8, CIME, 51, BP)
    v.boite(7, CIME + 1, 26, 8, CIME + 7, 52, BP)
    v.vide(7, CIME + 2, 28, 8, CIME + 6, 50)
    v.boite(7, CIME + 2, 28, 7, CIME + 6, 50, "glass_pane")
    for z in range(28, 51, 4):
        v.boite(7, CIME + 2, z, 7, CIME + 6, z, "d:carlingue_grise")
        v.boite(8, CIME + 2, z, 8, CIME + 6, z, "air")
    v.boite(8, CIME + 1, 28, 8, CIME + 1, 50, BP)
    for z in (33, 34, 46):                                                       # vitres tombées
        v.boite(7, CIME + 3, z, 7, CIME + 5, z, "air")


# ================================================================================================ mobilier
def tubes_roche(v, pts, f, haut, etats, face="south"):
    """Luminaires pendus à la voûte d'une grotte (x, z) du volume."""
    for (x, z), e in zip(pts, etats):
        if e != ".":
            suspendu(v, x, f + haut, z, e, face)


def p_sas(v, S):
    s = S["sas"]
    s.dallage(3, 9, 10, 9, RAYURES)
    s.dallage(4, 0, 9, 0, RAYURES)
    for z in (2, 3, 4, 5):
        s.adosse("o", z, "d:armoire_combinaisons")
    s.adosse("o", 7, "d:combinaison_nrbc")
    s.adosse("e", 2, "armoire_electrique")
    s.adosse("e", 4, "t5_kit_decontamination")
    s.adosse("e", 6, "casier_militaire")
    s.adosse("e", 7, "casier_militaire_ouvert")
    s.adosse("n", 1, "d:panneau_danger", haut=2)
    s.adosse("n", 12, "d:extincteur_mural", haut=2)
    s.adosse("s", 1, "d:panneau_danger", haut=2)
    s.adosse("s", 11, "d:panneau_danger", haut=2)
    s.a(10, 5, "d:masque_gaz_au_sol", "east")
    s.a(6, 4, "d:tache_sang[forme=trainee,pose=sol]", "south")
    grille(s, 4, 2, "AAEA UEAU")
    s.tubes([(4, 9), (9, 9)], "AA")


def p_caverne(v, S):
    """Quatre coins : matériel de forage, dépôt sur palettes, tente de décontamination, bivouac de la garde ; gros tuyaux et voûte à stalactites."""
    s = S["caverne"]
    # nord-ouest : forage
    s.a(2, 2, "u:generateur", "south")
    s.a(6, 1, "d:carottier_glace", "south")
    s.a(11, 1, "rack_carottes", "south")
    s.a(3, 6, "touret_cable", "south")
    s.a(6, 5, "t5_caisse_pieces_blinde", "south")
    s.a(1, 8, "d:fut_radioactif", "south")
    s.a(2, 8, "d:fut_radioactif", "south")
    # nord-est : dépôt
    for x, z in ((25, 2), (26, 2), (28, 2), (29, 2), (28, 3), (32, 3)):
        s.a(x, z, "c:palettes")
    s.a(28, 2, "c:palettes", haut=2)
    s.a(30, 5, "d:chariot_elevateur", "west")
    s.a(24, 5, "t5_palette_largage", "south")
    s.a(32, 6, "cartons_eventres", "south")
    # sud-ouest : tente et douches de campagne
    s.a(2, 21, "tente_igloo", "south")
    s.a(5, 20, "tente_igloo", "south")
    s.a(8, 23, "d:lit_camp_militaire", "south")
    s.a(4, 24, "t5_cantine_onu", "south")
    s.a(9, 20, "bureau_militaire", "south")
    s.a(9, 21, "d:chaise_metal", "north")
    s.a(1, 25, "t4_sac_marin", "south")
    # sud-est : barrage face au sas
    for x in range(23, 28):
        s.a(x, 21, "sacs_sable", "south")
    s.a(22, 21, "sacs_sable_angle", "south")
    s.a(25, 20, "t5_mitrailleuse_trepied", "south")
    s.a(28, 23, "caisses_militaires_renversees", "south")
    s.a(31, 20, "casier_militaire_tombe", "west")
    s.a(32, 24, "t4_etagere_militaire", "south")
    s.a(24, 24, "d:tache_sang[forme=grande_flaque,pose=sol]", "south")
    for x, z, f in ((18, 24, "south"), (11, 13, "east"), (24, 13, "west"), (20, 4, "south")):
        s.a(x, z, "papiers_au_sol", f)
    for x, z, t in ((1, 12, "moyen"), (34, 17, "petit"), (12, 3, "petit"), (33, 1, "moyen")):
        s.a(x, z, "d:rocher[taille=%s]" % t)
    # au sol : allées de tôle du sas à la tour et vers les deux ailes, seuils rayés
    s.dallage(15, 18, 20, 27, LARME)
    s.dallage(0, 12, 12, 14, LARME)
    s.dallage(23, 12, 35, 14, LARME)
    s.dallage(15, 0, 20, 8, LARME)
    s.dallage(15, 19, 20, 19, RAYURES)
    for x, z, f in ((2, 13, "west"), (33, 11, "east"), (5, 12, "north"), (30, 24, "south"), (17, 2, "north"), (12, 1, "north"), (23, 1, "north"), (1, 18, "west"), (34, 18, "east"), (12, 26, "south"),
                    (22, 26, "south"), (1, 5, "west"), (34, 5, "east")):
        if v.libre(s.x0 + x, SOL + 1, s.z0 + z):
            s.a(x, z, "d:projecteur[pose=sol]", f)
    # lampes sur pied, tubes pendus, stalactites
    s.a(11, 6, "t5_projecteur_campagne", "south")
    tubes_roche(v, [(35, 31), (47, 30), (60, 31), (34, 49), (47, 49), (61, 49), (36, 40), (59, 40), (41, 32), (54, 32), (41, 48), (54, 47), (33, 36), (62, 45), (33, 44), (62, 35)], SOL, 6, "AEAAAAAAAAEAAAAE")
    tubes_roche(v, [(30, 32), (30, 47), (65, 32), (65, 47), (40, 26), (56, 26), (40, 53), (56, 53)], HAUT, 3, "AEAAEAAE", "east")
    for x, z in ((38, 33), (55, 47), (41, 47), (57, 31), (35, 44), (61, 41)):
        y = SOL + 14
        while y > HAUT + 4 and not (v.libre(x, y, z) and v.lire(x, y + 1, z) > 1):
            y -= 1
        if y > HAUT + 4:
            v.pose(x, y, z, "d:stalactite[pose=plafond,taille=%s]" % ("grand" if (x + z) % 2 else "moyen"))
    # gros tuyaux le long des parois est et ouest
    for z in range(27, 53):
        for x, e in ((29, "d:gros_tuyau_jaune"), (66, "d:gros_tuyau_gris")):
            if v.libre(x, 6, z):
                v.pose(x, 6, z, e)


def p_refectoire(v, S):
    s = S["refectoire"]                                                          # 20 x 14 ; portes au sud x 4 et 16
    s.rang("n", 0, ["cuisine_meuble_bas", "cuisine_evier", "cuisine_meuble_bas", "cuisine_plaques", "cuisine_plaques", "cuisine_meuble_bas", None, "refrigerateur", "refrigerateur_ouvert"])
    for x in (0, 1, 2, 5):
        s.adosse("n", x, "cuisine_meuble_haut", haut=3)
    s.adosse("n", 3, "cuisine_hotte", haut=3)
    s.adosse("n", 4, "cuisine_hotte", haut=3)
    for x in range(0, 9):                                                        # comptoir de service
        if x != 7:
            s.a(x, 3, "cuisine_meuble_bas", "south")
    s.adosse("n", 11, "etagere_conserves")
    s.adosse("n", 13, "nourriture4_etagere_conserves_penchee")
    s.adosse("n", 16, "etagere_conserves")
    s.a(17, 2, "nourriture3_etagere_conserves_tombee", "south")
    for x in (2, 9, 14):
        for k in range(3):
            s.a(x + k, 8, "d:table_metal", "south") if x != 9 else None
            if (x + k) % 4 and x != 9:
                s.a(x + k, 7, "d:chaise_metal", "south")
            if (x * 2 + k) % 5 and x != 9:
                s.a(x + k, 9, "d:chaise_metal", "north")
    s.a(9, 8, "table_renversee", "south")
    s.a(10, 10, "chaise_bois_renversee", "south")
    s.a(12, 7, "chaise_bois_renversee", "east")
    for x in (8, 9, 12, 13):
        s.a(x, 11, "d:table_metal", "south")
        s.a(x, 10, "d:chaise_metal", "south")
        if x != 12:
            s.a(x, 12, "d:chaise_metal", "north")
    s.a(11, 12, "chaise_bois_renversee", "east")
    s.adosse("s", 8, "tableau_liege", haut=2)
    s.adosse("s", 10, "meuble_tele")
    s.adosse("e", 6, "fontaine_eau")
    s.adosse("e", 7, "plante_morte")
    s.adosse("o", 6, "horloge_murale", haut=3)
    s.adosse("o", 12, "t4_rations")
    grille(s, 4, 3, "AEAA EAEA AEAU")


def p_quartiers(v, S):
    s = S["chambree"]                                                            # 9 x 11
    for z in (1, 4, 9):
        lit_superpose(v, s.x0 + 1, SOL + 1, s.z0 + z, "east")
        if z != 9:
            lit_superpose(v, s.x1 - 1, SOL + 1, s.z0 + z, "west")
        s.adosse("o", z + 1 if z != 9 else z - 1, "casier_militaire")
    s.adosse("e", 2, "casiers_ecole_ouverts")
    s.adosse("e", 5, "t2_valise")
    s.adosse("s", 4, "t5_casier_militaire_ouvert")
    s.adosse("s", 5, "casier_militaire")
    s.a(4, 7, "papiers_au_sol", "south")
    s.adosse("s", 6, "bureau_chambre")
    s.adosse("n", 6, "tableau_liege", haut=2)
    grille(s, 2, 3, "AE EA AD")
    s = S["sanitaires"]                                                          # 9 x 11 ; portes nord x 4, ouest z 7
    X, Z = s.x0, s.z0
    for x in (0, 2, 6, 8):
        s.adosse("n", x, "douche")
    for x in (1, 7):
        v.boite(X + x, SOL + 1, Z, X + x, SOL + 2, Z + 1, "d:carrelage_blanc")
    for x in (1, 3, 5, 7):
        s.adosse("s", x, "toilettes" if x != 5 else "d:toilettes_sales")
    for x in (0, 2, 4, 6, 8):
        v.boite(X + x, SOL + 1, Z + 9, X + x, SOL + 2, Z + 10, "d:carrelage_blanc")
    for z in (3, 4, 5, 6):
        s.adosse("e", z, "lavabo_colonne")
        s.adosse("e", z, "miroir_mural", haut=2)
    s.adosse("o", 3, "machine_a_laver")
    s.adosse("o", 4, "machine_a_laver")
    s.adosse("o", 5, "poubelle_bureau")
    grille(s, 2, 2, "AE UA")


def p_labo(v, S):
    """Le grand labo : trois îlots de paillasses, étagères d'échantillons (une rangée tombée), cuves, bureau d'analyse derrière la vitre."""
    s = S["labo"]                                                                # 19 x 16
    for x0 in (3, 9):
        for x in (x0, x0 + 2):
            for z in (4, 5, 9, 10):
                n = "paillasse_labo"
                if (x, z) in ((3, 4), (11, 10)):
                    n = "t6_paillasse_labo_cassee" if x == 11 else "t5_paillasse_labo_cassee"
                elif (x, z) in ((5, 9), (9, 5)):
                    n = "paillasse_labo_cassee"
                elif (x, z) == (9, 9):
                    n = "t5_paillasse_labo"
                s.a(x, z, n, "north" if z in (4, 9) else "south")
    for x, z in ((4, 3), (10, 3), (5, 6), (12, 6), (3, 8), (9, 11), (12, 11)):
        s.a(x, z, "tabouret_bar", "south")
    s.a(6, 12, "chaise_bureau_renversee", "south")
    s.rang("n", 0, ["etagere_labo", "etagere_labo", "t5_etagere_labo", "etagere_labo_penchee", "etagere_labo_penchee", None, "soins5_armoire_pharmacie", "t6_dewar_azote", None, "etagere_labo"])
    s.a(14, 2, "t5_etagere_labo_tombee", "south")
    for z in (5, 7, 9):
        s.adosse("e", z, "d:cuve_specimen" if z != 7 else "d:cuve_specimen[cassee=true]")
    s.a(16, 7, "d:flaque_toxique", "south")
    s.adosse("e", 11, "armoire_pharmacie")
    s.adosse("e", 12, "armoire_pharmacie")
    s.adosse("o", 1, "etagere_labo")
    s.adosse("o", 4, "d:lavabo_sale")
    s.adosse("o", 5, "d:lavabo_sale")
    s.adosse("o", 7, "tableau_blanc", haut=2)
    s.adosse("o", 10, "d:combinaison_nrbc")
    s.adosse("s", 5, "bureau_travail")
    s.adosse("s", 8, "bureau_travail")
    s.a(5, 14, "chaise_bureau", "south")
    s.a(9, 14, "chaise_bureau", "south")
    s.adosse("s", 3, "classeur_ouvert")
    s.adosse("s", 12, "classeur_metal")
    s.a(15, 12, "cartons_medicaux_eventres", "south")
    for x, z, f in ((7, 7, "south"), (13, 8, "east"), (2, 12, "south"), (15, 9, "west")):
        s.a(x, z, "papiers_au_sol", f)
    s.a(14, 10, "d:masque_gaz_au_sol", "south")
    s.dallage(0, 12, 18, 12, "d:linoleum_gris")
    s.dallage(1, 2, 1, 12, "d:linoleum_gris")
    grille(s, 5, 3, "AAAAA AAUAA AADAA")


def p_blanche(v, S):
    s = S["douches"]                                                             # 4 x 12 ; portes nord x 1, est z 8
    for z in (2, 4, 6):
        s.adosse("o", z, "douche")
        s.adosse("e", z, "d:combinaison_nrbc" if z != 4 else "d:armoire_combinaisons")
    s.adosse("s", 0, "poubelle_bureau")
    s.adosse("o", 9, "d:siege_gare")
    s.adosse("o", 10, "d:siege_gare")
    s.adosse("s", 3, "casier_militaire")
    grille(s, 1, 3, "A U E")
    s = S["blanche"]                                                             # 13 x 12 ; portes ouest z 8, nord x 9
    X, Z = s.x0, s.z0
    # chambre vitrée au milieu
    v.boite(X + 3, SOL + 1, Z + 3, X + 8, SOL + 4, Z + 3, "glass_pane")
    v.boite(X + 3, SOL + 1, Z + 7, X + 8, SOL + 4, Z + 7, "glass_pane")
    v.boite(X + 3, SOL + 1, Z + 3, X + 3, SOL + 4, Z + 7, "glass_pane")
    v.boite(X + 8, SOL + 1, Z + 3, X + 8, SOL + 4, Z + 7, "glass_pane")
    for x in (3, 8):
        for z in (3, 7):
            v.boite(X + x, SOL + 1, Z + z, X + x, SOL + 4, Z + z, GRIS)
    v.vide(X + 5, SOL + 1, Z + 7, X + 6, SOL + 2, Z + 7)
    v.boite(X + 3, SOL + 1, Z + 4, X + 3, SOL + 2, Z + 4, "air")                 # verre brisé
    s.a(5, 4, "t6_caisse_prototype", "south")
    s.a(4, 5, "paillasse_labo_cassee", "west")
    s.a(7, 5, "moniteur_medical", "west")
    s.a(5, 6, "d:tache_sang[forme=grande_flaque,pose=sol]", "south")
    s.adosse("e", 1, "paillasse_labo")
    s.adosse("e", 4, "t5_paillasse_labo")
    s.adosse("e", 7, "soins5_armoire_pharmacie")
    s.adosse("e", 8, "armoire_pharmacie")
    s.adosse("s", 2, "etagere_labo")
    s.adosse("s", 5, "etagere_medicale")
    s.adosse("s", 8, "soins5_etagere_medicale_penchee")
    s.adosse("s", 11, "t6_capsule_echantillons")
    s.adosse("o", 1, "paillasse_labo")
    s.adosse("o", 4, "armoire_pharmacie")
    s.a(10, 10, "chariot_soins_renverse", "north")
    s.a(9, 9, "cartons_medicaux_eventres", "south")
    # une table d'examen devant la chambre vitrée, un lit renversé et des paillasses au nord
    s.a(4, 9, "table_autopsie", "south")
    s.a(3, 9, "moniteur_medical", "south")
    s.a(6, 9, "pied_perfusion", "south")
    v.pose(X + 5, SOL + 4, Z + 9, "d:lampe_operation[facing=south]")
    s.adosse("n", 2, "paillasse_labo")
    s.adosse("n", 5, "etagere_labo_penchee")
    s.a(6, 2, "lit_hopital_renverse", "east")
    s.a(1, 6, "paravent_hopital", "east")
    grille(s, 3, 3, "AAA AAA DUA")


def p_serveurs(v, S):
    """Les baies dans la roche : trois rangs face à face, câbles au sol, une travée couchée, stalactites au-dessus."""
    s = S["serveurs"]                                                            # 24 x 16 ; entrée au sud x 9..14
    H, M, O = "baie_serveurs", "baie_serveurs_eteinte", "baie_serveurs_ouverte"
    for (z, face), l in {(1, "south"): "HMHHOHH.HHMHHMHH", (5, "north"): "MHHOHMH..HHM..HH", (6, "south"): "HHMHHOH..MHH..MH", (10, "north"): "HOHHMHM..HHOHMHH", (11, "south"): "HHMHHHO..HMHHHMH"}.items():
        for i, c in enumerate(l):
            if c != ".":
                s.a(4 + i, z, {"H": H, "M": M, "O": O}[c], face)
    s.a(16, 5, "t6_baie_serveurs_tombee", "north")
    s.adosse("o", 1, "t5_baie_serveurs_ouverte")
    s.adosse("o", 4, "armoire_electrique")
    s.adosse("o", 5, "armoire_electrique_ouverte")
    s.adosse("e", 2, "t5_baie_serveurs_ouverte")
    s.adosse("e", 5, "armoire_electrique")
    s.adosse("e", 9, "t5_classeur_metal")
    s.adosse("e", 12, "bureau_metal")
    s.a(21, 12, "chaise_bureau", "east")
    s.adosse("s", 2, "touret_cable")
    s.adosse("s", 4, "etagere_atelier")
    for x, z, f in ((11, 3, "south"), (12, 7, "east"), (8, 8, "south"), (18, 8, "east"), (5, 3, "south"), (12, 13, "south"), (17, 13, "west")):
        s.a(x, z, "cables_au_sol", f)
    tubes_roche(v, [(40, 9), (48, 9), (56, 9), (43, 14), (51, 14), (57, 14), (47, 19), (38, 18)], SOL, 5, "AEAEAEAA")
    for x in range(38, 58):
        if v.libre(x, SOL + 5, 11):
            v.pose(x, SOL + 5, 11, "d:chemin_cables[facing=south]")


def p_archives(v, S):
    """Grande salle d'archives sous la roche : six allées, les rayonnages de l'est tombés en domino, cartons éventrés, une table de tri."""
    s = S["archives"]                                                            # 32 x 16 ; entrée au sud x 13..18
    P, V, L, T = "etagere_archives", "etagere_archives_vide", "etagere_archives_penchee", "etagere_archives_tombee"
    D = {"P": P, "V": V, "L": L, "X": "t5_" + P, "Y": "t4_" + P, "Z": "t5_" + L, "W": "t6_" + P}
    for (x, face), l in {(3, "west"): "PPVPPP", (4, "east"): "PXPPVP", (8, "west"): "PVPPPP", (9, "east"): "PPPYPV", (13, "west"): "PPP...", (14, "east"): "VPP...",
                         (18, "west"): "PPW...", (19, "east"): "PVP...", (23, "west"): "PLLZL.", (24, "east"): "PPPVP.", (28, "west"): "PVLL..", (29, "east"): "PPXPVP"}.items():
        for i, c in enumerate(l):
            if c != ".":
                s.a(x, 1 + 2 * i, D[c], face)
    s.a(21, 9, "t5_" + T, "west")
    s.a(26, 9, T, "west")
    s.a(26, 12, "t4_" + T, "south")
    s.a(15, 8, "bureau_metal", "south")
    s.a(16, 9, "chaise_bureau_renversee", "south")
    s.a(13, 8, "cartons_archives", "south")
    s.a(18, 8, "t4_cartons_archives", "south")
    s.adosse("s", 9, "t5_classeur_ouvert")
    s.adosse("s", 10, "classeur_metal")
    s.adosse("s", 11, "classeur_metal")
    s.adosse("s", 20, "t4_classeur_tombe")
    for x, z, n, f in ((11, 5, "papiers_au_sol", "south"), (6, 8, "papiers_au_sol", "east"), (21, 6, "cartons_eventres", "south"), (22, 12, "papiers_au_sol", "south"), (16, 5, "papiers_au_sol", "west"),
                       (27, 6, "papiers_au_sol", "south"), (21, 3, "papiers_au_sol", "east"), (12, 11, "cartons_eventres", "north"), (19, 11, "papiers_au_sol", "south"),
                       (1, 6, "cartons_archives", "east"), (31, 9, "cartons_archives", "west")):
        s.a(x, z, n, f)
    tubes_roche(v, [(38, 9), (38, 16), (44, 9), (48, 13), (52, 9), (54, 17), (59, 9), (59, 16), (33, 13)], HAUT, 4, "AEEAAEDAA", "east")


def p_armurerie(v, S):
    """Armurerie de la garde, au-dessus du sas : cage à munitions, râteliers vidés, deux travées qui ont basculé l'une contre l'autre, casiers couchés, établi d'armurier."""
    s = S["armurerie"]                                                           # 18 x 9 ; nord : porte x 3, brèche x 13..14
    X, Z = s.x0, s.z0
    M, P, T = "etagere_militaire", "etagere_militaire_penchee", "etagere_militaire_tombee"
    for x, a, b in ((4, M, "t5_" + M), (6, "munitions5_" + M, P), (8, P, M), (10, "t5_" + P, None)):
        s.a(x, 3, a, "north")
        if b:
            s.a(x, 4, b, "south")
    s.a(10, 5, T, "south")
    s.a(12, 5, "caisses_militaires_renversees", "south")
    # la cage à munitions, à l'est
    for z in range(9):
        if z not in (4, 5):
            v.boite(X + 15, HAUT + 1, Z + z, X + 15, HAUT + 4, Z + z, "d:grillage")
    v.boite(X + 15, HAUT + 3, Z + 4, X + 15, HAUT + 4, Z + 5, "d:grillage")
    s.adosse("e", 1, "munitions6_" + M)
    s.adosse("e", 4, "t6_cage_munitions")
    s.adosse("e", 7, "t5_caisse_lance_roquettes")
    s.adosse("s", 16, "t5_cantine_onu")
    # mur sud : casiers et armoires à fusils
    s.rang("s", 1, ["casier_militaire", "casier_militaire", "t5_casier_militaire_ouvert", "casier_militaire", None, "armoire_fusils_ouverte", "t5_armoire_fusils_ouverte", "armoire_fusils_ouverte", None, "ratelier_vide", "munitions5_etagere_militaire",
                    "ratelier_vide", None])
    s.a(5, 6, "casier_militaire_tombe", "east")
    s.adosse("o", 1, "etabli_outils")
    s.adosse("o", 4, "bureau_militaire")
    s.a(1, 4, "d:chaise_metal", "west")
    s.adosse("n", 6, "ratelier_vide")
    s.adosse("n", 7, "ratelier_vide")
    s.adosse("n", 9, "d:carte_murale_tactique", haut=2)
    s.adosse("n", 10, "d:carte_murale_tactique", haut=2)
    s.adosse("n", 5, "d:extincteur_mural", haut=2)
    for x, z, f in ((2, 5, "east"), (12, 2, "south"), (9, 7, "west")):
        s.a(x, z, "papiers_au_sol", f)
    s.a(14, 7, "d:gravats[taille=petit]")
    # au pied des travées : obus, caisses et munitions en attente ; à l'ouest, le coin de l'armurier ; devant la brèche, un muret de sacs
    for x, n in ((4, "t4_caisse_obus"), (5, "t4_caisse_munitions_bois"), (6, "t4_caisses_munitions")):
        s.a(x, 5, n, "south")
    s.a(8, 5, "t5_rack_obus", "south")
    s.adosse("n", 0, "casier_militaire")
    s.adosse("n", 1, "casier_militaire")
    s.adosse("o", 6, "t4_ratelier_campagne")
    s.adosse("o", 8, "t4_table_armurier")
    s.a(1, 7, "d:chaise_metal", "south")
    s.a(12, 1, "sacs_sable", "south")
    s.a(2, 3, "d:tache_sang[forme=gouttes,pose=sol]", "south")
    s.dallage(0, 1, 14, 1, "d:tole_larmee")
    s.dallage(13, 0, 14, 0, RAYURES)
    s.tubes([(2, 1), (7, 1), (12, 1), (2, 6), (7, 6), (12, 6), (16, 4), (4, 6)], "AEAEAAAU")


def p_controle(v, S):
    """Salle de contrôle au-dessus de la caverne : pupitres face à la baie, mur d'écrans et synoptique."""
    s = S["controle"]                                                            # 18 x 13 ; ouest : vitres et entrée z 5..7 ; nord x 11
    for z, n in ((0, "pupitre_commande"), (2, "pupitre_commande_eteint"), (8, "pupitre_commande"), (10, "pupitre_commande")):
        s.adosse("o", z, n)
        s.a(1, z, "chaise_bureau" if z != 2 else "chaise_bureau_renversee", "west")
    for z in (1, 4, 9):
        s.a(6, z, "pupitre_commande" if z != 4 else "t6_pupitre_lancement", "east")
        s.a(7, z, "chaise_bureau", "west")
    for y in (2, 3):
        for z in (2, 4, 6, 8):
            s.adosse("e", z, "ecran_mural_casse" if (z + y) % 5 == 0 else "ecran_mural", haut=y)
    panneau(s, "n", 1, 6, 2, 4, "d:panneau_synoptique")
    panneau(s, "s", 6, 12, 2, 4, "d:panneau_cadrans")
    s.adosse("s", 1, "console_radar")
    s.adosse("s", 14, "armoire_electrique")
    s.adosse("s", 15, "armoire_electrique_ouverte")
    s.adosse("s", 16, "t5_baie_serveurs_ouverte")
    # le deuxième rang : radars et pupitres face au mur d'écrans, la table de crise au milieu
    for z, n in ((0, "console_radar"), (3, "pupitre_commande"), (8, "pupitre_commande"), (10, "console_radar")):
        s.a(12, z, n, "west")
        s.a(11, z, "chaise_bureau" if z != 3 else "chaise_bureau_renversee", "east")
    s.a(14, 1, "d:console_sonar", "west")
    s.a(14, 9, "d:console_navigation", "west")
    s.a(9, 5, "table_tactique", "south")
    s.a(9, 6, "d:chaise_metal", "north")
    s.a(10, 4, "d:chaise_metal", "south")
    s.a(9, 11, "etagere_archives", "north")
    s.a(3, 5, "gaine_tombee", "east")
    s.a(4, 7, "dalle_plafond_tombee", "south")
    s.a(8, 2, "dalle_plafond_tombee", "south")
    s.a(14, 6, "cables_au_sol", "south")
    s.a(15, 3, "papiers_au_sol", "south")
    for x in (4, 9, 14):
        s.dallage(x, 0, x, 12, "d:tole_larmee")
    s.adosse("e", 11, "t6_station_satellite")
    s.adosse("n", 14, "t5_bureau_militaire_renverse")
    s.a(9, 8, "papiers_au_sol", "south")
    s.a(13, 3, "papiers_au_sol", "east")
    grille(s, 4, 3, "AAAE AAAA EAUA")
    s = S["directeur"]                                                           # 18 x 10 ; portes ouest z 4, sud x 11 : salon, table de réunion, grand bureau sur son tapis rouge
    s.dallage(1, 0, 6, 3, "d:moquette_rouge")
    s.dallage(11, 1, 16, 8, "d:moquette_rouge")
    s.bureau(13, 4, "east", "t5_bureau_travail")
    s.a(11, 4, "chaise_bois", "east")
    s.a(11, 6, "chaise_bois_renversee", "south")
    for z in (0, 1, 2, 7, 8, 9):
        s.adosse("e", z, "bibliotheque")
    s.adosse("n", 2, "canape_use")
    s.adosse("n", 5, "fauteuil_use")
    s.a(2, 2, "table_basse", "south")
    s.adosse("n", 8, "t6_coffre_fort_grand")
    s.adosse("n", 10, "classeur_metal")
    s.adosse("n", 11, "t5_classeur_ouvert")
    s.adosse("n", 14, "cadre_mural", haut=2)
    s.adosse("s", 2, "etagere_archives")
    for x in (5, 7):                                                             # la table de réunion
        s.a(x, 6, "table_cuisine", "south")
    for x, z, n, f in ((5, 5, "chaise_bois", "south"), (6, 5, "chaise_bois", "south"), (8, 5, "chaise_bois", "south"), (5, 7, "chaise_bois_renversee", "east"), (7, 7, "chaise_bois", "north"),
                       (8, 7, "chaise_bois", "north"), (4, 6, "chaise_bois", "east"), (9, 6, "chaise_bois_renversee", "south")):
        s.a(x, z, n, f)
    s.a(2, 7, "bibliotheque_renversee", "south")
    s.a(1, 5, "papiers_au_sol", "east")
    for x in (5, 6, 7):
        s.adosse("s", x, "bibliotheque")
    s.adosse("s", 9, "photocopieur")
    s.adosse("s", 13, "d:tableau_blanc", haut=2)
    s.adosse("s", 15, "plante_morte")
    s.adosse("o", 1, "plante_pot")
    s.a(0, 2, "c:fauteuil_club", "east")
    s.a(6, 2, "fauteuil_use", "west")
    s.adosse("n", 0, "lampadaire_salon")
    s.adosse("n", 7, "plante_pot")
    s.adosse("o", 7, "cadre_mural", haut=2)
    s.adosse("n", 3, "cadre_mural", haut=3)
    s.adosse("n", 16, "d:carte_murale_tactique", haut=2)
    s.adosse("n", 15, "d:carte_murale_tactique", haut=2)
    for x in (1, 6, 13):
        s.adosse("n", x, "c:applique_laiton", haut=3)
    for x in (4, 9, 15):
        s.adosse("s", x, "c:applique_laiton", haut=3)
    s.a(15, 6, "poubelle_bureau", "west")
    s.a(16, 2, "cartons_archives", "west")
    s.a(10, 7, "papiers_au_sol", "south")
    s.a(6, 4, "papiers_au_sol", "west")
    grille(s, 4, 2, "AEAA EADE")


def p_detente(v, S):
    s = S["detente"]                                                             # 18 x 19 ; porte est z 9
    for x in range(0, 8):
        s.adosse("n", x, "bibliotheque")
    for x in (2, 3, 4, 5, 6):                                                    # deux rayonnages de livres dos à dos
        s.a(x, 4, "bibliotheque", "north") if x != 4 else None
        s.a(x, 5, "bibliotheque", "south")
    s.a(4, 2, "t2_bibliotheque_renversee", "south")
    s.adosse("n", 10, "canape_use")
    s.adosse("n", 13, "canape_use")
    s.a(11, 2, "table_basse", "south")
    s.adosse("n", 16, "lampadaire_salon")
    s.adosse("e", 3, "meuble_tele")
    s.adosse("e", 6, "plante_morte")
    v.boite(s.x0 + 4, HAUT + 1, s.z0 + 10, s.x0 + 6, HAUT + 1, s.z0 + 11, "lime_wool")          # billard
    s.a(11, 13, "tapis_course", "south")
    s.a(13, 13, "banc_musculation", "south")
    s.a(15, 14, "sac_frappe", "south")
    s.adosse("s", 1, "canape_use")
    s.adosse("s", 4, "fauteuil_use")
    s.a(1, 16, "table_basse", "south")
    s.adosse("s", 8, "tableau_liege", haut=2)
    s.adosse("s", 12, "t3_casiers_ecole_ouverts")
    s.adosse("s", 13, "casiers_ecole")
    s.adosse("s", 16, "fontaine_eau")
    s.adosse("o", 9, "bureau_travail")
    s.a(1, 10, "chaise_bureau", "west")
    s.adosse("o", 13, "t2_vaisselier")
    # coin lecture : deux longues tables, les rayonnages de l'est à moitié tombés
    for z in (7, 10):
        for x in (8, 10):
            s.a(x, z, "table_cuisine", "south")
        for x in (8, 9, 11):
            s.a(x, z - 1, "chaise_bois", "south")
        for x in (8, 10, 11):
            s.a(x, z + 1, "chaise_bois", "north") if (x, z) != (10, 7) else None
    for z, n in ((4, "etagere_archives"), (6, "etagere_archives_penchee")):
        s.a(14, z, n, "west")
    s.a(14, 11, "bibliotheque_renversee", "west")
    s.adosse("e", 11, "bibliotheque")
    s.adosse("e", 12, "bibliotheque")
    s.a(12, 9, "papiers_au_sol", "south")
    s.a(6, 7, "papiers_au_sol", "south")
    s.a(9, 16, "plante_renversee", "south")
    grille(s, 4, 4, "AEAA EAEA AEAU EADA")


def p_observatoire(v, S):
    """Les derniers survivants : lits de camp et vivres face à la vallée, barricade à l'entrée, radio et jumelles à la baie."""
    s = S["palier"]                                                              # 16 x 18 ; ouest z 8..10 ; tour x 4..11, z 6..13
    s.adosse("n", 1, "etagere_militaire")
    s.adosse("n", 4, "armoire_electrique")
    s.adosse("n", 11, "classeur_metal")
    s.adosse("n", 12, "t5_classeur_ouvert")
    s.adosse("s", 2, "d:siege_gare")
    s.adosse("s", 3, "d:siege_gare")
    s.adosse("s", 12, "tableau_liege", haut=2)
    s.adosse("e", 3, "bureau_metal")
    s.a(14, 3, "chaise_bureau_renversee", "south")
    s.adosse("e", 15, "plante_morte")
    s.adosse("e", 8, "d:carte_murale_tactique", haut=2)
    s.adosse("e", 9, "d:carte_murale_tactique", haut=2)
    s.a(2, 12, "papiers_au_sol", "south")
    s.adosse("n", 7, "d:carte_murale_tactique", haut=2)
    s.adosse("n", 8, "d:carte_murale_tactique", haut=2)
    s.adosse("s", 7, "canape_use")
    s.adosse("s", 9, "table_basse")
    s.adosse("s", 14, "fontaine_eau")
    s.adosse("e", 6, "photocopieur")
    s.adosse("e", 11, "casier_militaire")
    s.adosse("e", 12, "casier_militaire")
    s.adosse("o", 2, "bibliotheque")
    s.adosse("o", 3, "bibliotheque")
    s.adosse("o", 14, "plante_morte")
    s.a(1, 5, "bureau_renverse", "east")
    s.dallage(0, 8, 2, 10, LARME)
    s.tubes([(2, 3), (13, 3), (2, 14), (13, 14), (13, 9), (8, 2), (8, 15)], "AEAAEAE")
    s = S["observatoire"]                                                        # 17 x 27 ; baie à l'ouest z 2..24 ; entrée à l'est z 12..14
    for z in (3, 7, 17, 21):                                                     # postes d'observation face à la baie
        s.a(3, z, "bureau_metal" if z != 7 else "bureau_travail", "east")
        s.a(4, z, "chaise_bureau" if z != 17 else "chaise_bureau_renversee", "west")
    s.a(2, 11, "t5_poste_observation", "west")
    s.a(2, 14, "t5_poste_observation", "west")
    s.a(3, 24, "d:console_navigation", "east")
    s.a(3, 25, "d:console_sonar", "east")
    for x, z in ((8, 3), (10, 3), (12, 3)):
        s.a(x, z, "d:lit_camp_militaire", "south")
    s.a(9, 6, "c:baril_feu[lit=false]")
    s.a(11, 7, "nourriture4_loot_nourriture_3", "south")
    s.adosse("n", 14, "etagere_conserves_penchee")
    s.adosse("n", 5, "t4_etagere_militaire")
    s.adosse("n", 7, "armoire_fusils_ouverte")
    # barricade à l'entrée : armoires et bureau renversés
    s.a(14, 10, "bureau_renverse", "east")
    s.a(13, 16, "casier_militaire_tombe", "south")
    s.a(14, 15, "sacs_sable", "east")
    s.a(14, 8, "sacs_sable", "east")
    s.a(12, 13, "d:tache_sang[forme=trainee,pose=sol]", "east")
    s.adosse("e", 1, "t5_cantine_onu")
    s.adosse("e", 4, "t6_armoire_forte")
    s.adosse("e", 6, "classeur_metal")
    s.adosse("e", 18, "etagere_labo")
    s.adosse("e", 20, "t5_etagere_labo_penchee")
    s.adosse("s", 8, "etagere_archives")
    s.adosse("s", 10, "t5_etagere_archives")
    s.adosse("s", 13, "t6_mallette_ouverte")
    s.a(8, 14, "table_tactique", "west")
    # le coin vie derrière un rang d'étagères, un salon de fortune face à la vallée, du matériel de campagne au milieu
    for x in (6, 8, 10):
        s.a(x, 9, "etagere_polaire" if x != 8 else "etagere_polaire_penchee", "north")
    s.a(6, 5, "tapis_salon", "south")
    s.a(13, 4, "table_basse", "south")
    s.a(5, 18, "fauteuil_use", "west")
    s.a(5, 20, "fauteuil_use", "west")
    s.a(4, 19, "cartons_archives", "west")
    s.a(11, 20, "caisses_militaires_renversees", "south")
    s.a(12, 23, "tente_igloo", "south")
    s.a(9, 23, "touret_cable", "south")
    s.a(6, 23, "caisses_militaires_renversees", "east")
    s.a(12, 17, "bureau_militaire", "west")
    s.a(11, 17, "d:chaise_metal", "east")
    s.a(6, 12, "bureau_metal", "south")
    s.a(6, 13, "chaise_bureau_renversee", "east")
    s.dallage(14, 11, 16, 15, LARME)
    s.a(8, 19, "antenne_mobile", "west")
    # au centre : la grande table des relevés, ses chaises et les caisses du matériel
    s.a(5, 14, "tapis_salon", "south")
    s.a(9, 11, "table_navigation", "south")
    s.a(11, 11, "table_navigation", "south")
    for x, z, n, f in ((9, 10, "d:chaise_metal", "south"), (11, 10, "d:chaise_metal", "south"), (10, 12, "d:chaise_metal", "north"), (12, 12, "chaise_bureau_renversee", "south"), (7, 14, "d:chaise_metal", "east")):
        s.a(x, z, n, f)
    s.a(10, 15, "t4_porte_cartes", "south")
    s.a(11, 15, "cartons_archives", "west")
    s.a(7, 11, "papiers_au_sol", "south")
    s.a(10, 17, "papiers_au_sol", "east")
    grille(s, 3, 5, "EAE AEA EAE UEA AEA", "east")


def p_specimens(v, S):
    """Le hall des cuves : deux allées de cuves éclairées, celle du milieu a éclaté ; sacs mortuaires, fûts, matériel de prélèvement."""
    s = S["specimens"]
    for z in (3, 23):
        for x in range(2, 35, 3):
            if 15 <= x <= 20:
                continue
            casse = (x, z) in ((8, 3), (26, 23), (29, 23))
            s.a(x, z, "d:cuve_specimen[cassee=%s]" % ("true" if casse else "false"), "south" if z == 3 else "north")
            v.pose(s.x0 + x, BAS, s.z0 + z, GRIS if casse else "glowstone")                # la cuve est éclairée par le sol
            if casse:
                s.a(x + 1, z + (1 if z == 3 else -1), "d:flaque_toxique", "south")
    s.dallage(1, 5, 34, 5, LARME)
    s.dallage(1, 21, 34, 21, LARME)
    for x, z in ((9, 9), (25, 9), (9, 17), (25, 17)):                          # quatre grandes cuves autour de la tour
        s.a(x, z, "cuve_inox", "south")
        v.pose(s.x0 + x, BAS + 3, s.z0 + z, "d:gros_tuyau_gris")
        for q in range(BAS + 3, BAS + 6):
            if v.libre(s.x0 + x, q, s.z0 + z):
                v.pose(s.x0 + x, q, s.z0 + z, "d:gros_tuyau_gris")
    for x, z in ((5, 6), (6, 6), (7, 6), (30, 19), (29, 18)):
        s.a(x, z, "d:sac_mortuaire", "south")
    for x, z, n, f in ((3, 9, "t6_fut_biologique", "south"), (32, 8, "t6_caisson_plomb", "west"), (10, 8, "t5_glaciere_vaccins", "south"), (26, 7, "soins5_armoire_pharmacie", "south"), (27, 7, "d:fut_radioactif", "south"),
                       (28, 7, "d:fut_renverse", "south"), (9, 19, "paillasse_labo", "south"), (11, 19, "t5_paillasse_labo_cassee", "south"), (4, 19, "etagere_labo", "south"), (24, 19, "etagere_labo_tombee", "south"),
                       (22, 5, "pupitre_commande", "south"), (24, 5, "pupitre_commande_eteint", "south"), (22, 6, "chaise_bureau_renversee", "south"), (6, 22, "d:masque_gaz_au_sol", "south"),
                       (31, 13, "d:combinaison_nrbc", "west"), (33, 20, "t6_caisse_labo", "west")):
        s.a(x, z, n, f)
    for x, z, f in ((12, 6, "trainee"), (14, 21, "gouttes"), (27, 20, "grande_flaque")):
        s.a(x, z, "d:tache_sang[forme=%s,pose=sol]" % f, "east")
    tubes_roche(v, [(34, 31), (40, 31), (55, 31), (62, 31), (34, 48), (41, 48), (55, 48), (62, 48), (36, 40), (60, 40), (48, 33), (48, 47)], BAS, 4, "AAADEAAAAEAA")


def p_confinement(v, S):
    for i in range(6):
        s = S["cellule%d" % i]
        nord = i % 2 == 0                                                        # cellules du nord : porte au sud
        c = "n" if nord else "s"
        s.adosse(c, 0, "lit_hopital" if i != 3 else "lit_hopital_renverse")
        s.adosse(c, 4, "toilettes" if i != 2 else "d:toilettes_sales")
        s.adosse(c, 2, "d:lavabo_sale")
        if i in (1, 4):
            s.a(2, 2, "d:tache_sang[forme=grande_flaque,pose=sol]", "south")
            s.adosse("e", 1 if nord else 3, "d:tache_sang[forme=main,pose=mur]", haut=2)
        if i == 2:
            s.a(3, 2, "d:sac_mortuaire", "south")
        if i == 0:
            s.adosse("e", 2, "t6_mallette_ouverte")
        if i == 5:
            s.adosse("e", 1, "soins5_cartons_medicaux_eventres")
        s.tubes([(2, 2)], "AEAUEA"[i])


def p_machines(v, S):
    s = S["machines"]                                                            # 19 x 23 ; ouest z 10..13 ; sud x 9..11
    s.a(2, 2, "moteur_diesel", "south")
    s.a(6, 2, "moteur_diesel", "south")
    s.a(11, 2, "u:generateur", "south")
    s.a(15, 1, "transformateur", "south")
    for x in (2, 5):
        s.a(x, 17, "cuve_inox", "south")
    for z in (5, 6, 7):
        s.adosse("e", z, "armoire_electrique" if z != 6 else "armoire_electrique_ouverte")
    s.a(3, 6, "pompe_industrielle", "south")
    s.a(5, 6, "pompe_industrielle", "south")
    s.a(8, 6, "t5_groupe_electrogene", "south")
    s.a(13, 9, "etabli_outils", "west")
    s.a(15, 14, "t4_etagere_atelier", "west")
    s.a(15, 17, "etagere_atelier_penchee", "west")
    s.a(12, 18, "etagere_atelier_tombee", "west")
    s.a(6, 14, "touret_cable", "south")
    s.a(8, 9, "cables_au_sol", "south")
    s.a(14, 12, "vanne_volant", "west")
    for x in range(70, 87):
        if v.libre(x, BAS + 4, 29):
            v.pose(x, BAS + 4, 29, "d:gros_tuyau_jaune")
    for z in range(30, 49):
        if v.libre(86, BAS + 4, z):
            v.pose(86, BAS + 4, z, "d:gros_tuyau_gris")
    s.dallage(1, 4, 13, 4, RAYURES)
    tubes_roche(v, [(72, 34), (79, 33), (84, 35), (73, 43), (80, 42), (75, 48), (83, 47)], BAS, 4, "AEAEAUA")
    # la chambre froide
    s = S["froid"]                                                               # 24 x 13 ; entrée au sud x 10..13
    for x, l in ((2, "etagere_medicale"), (4, "etagere_labo"), (6, "soins5_etagere_medicale_penchee"), (15, "etagere_labo"), (17, "t5_etagere_labo"), (19, "etagere_medicale")):
        s.a(x, 5, l, "south")
        s.a(x, 6, "etagere_labo" if x % 4 else "etagere_medicale", "north") if x not in (6, 17) else None
    s.rang("n", 0, ["t6_frigo_labo", "vitrine_refrigeree", "vitrine_refrigeree", None, "etagere_medicale", None, None, "etagere_labo_penchee", None, "vitrine_refrigeree", "t6_dewar_azote"])
    s.a(15, 8, "etagere_labo_tombee", "south")
    for z in (8, 10):                                                           # la table d'autopsie et les brancards
        s.a(2, z, "table_autopsie" if z == 8 else "lit_hopital", "south" if z == 8 else "east")
        s.a(6, z, "lit_hopital" if z == 8 else "brancard_renverse", "east")
    s.a(4, 10, "d:sac_mortuaire", "east")
    s.adosse("e", 8, "t5_glaciere_vaccins")
    s.a(10, 7, "cartons_medicaux_eventres", "south")
    s.a(12, 8, "d:tache_sang[forme=trainee,pose=sol]", "south")
    grille(s, 5, 2, "AEAEA EAUAE")


def p_couloirs(v, S):
    """Galeries : tubes au plafond, gros tuyaux, armoires et traces."""
    k = 0
    for x0, x1, f in ((8, 29, SOL), (66, 87, SOL), (26, 39, CIME), (8, 29, BAS)):
        for x in range(x0 + 1, x1 + 1, 3):
            if v.libre(x, f + 4, 39):
                objet(v, x, f + 4, 39, {"A": "d:neon_plafonnier", "E": "d:neon_plafonnier_eteint", "U": "d:lampe_urgence"}["AEAAUA"[k % 6]], "south")
            k += 1
        for x in range(x0, x1 + 1):
            if v.libre(x, f + 4, 38):
                v.pose(x, f + 4, 38, "d:gros_tuyau_gris")
    for x, y, z, n, f in ((8, SOL + 1, 38, "armoire_electrique", "east"), (8, SOL + 1, 40, "plante_morte", "east"), (18, SOL + 2, 40, "d:extincteur_mural", "north"), (20, SOL + 1, 39, "papiers_au_sol", "south"),
                          (87, SOL + 1, 38, "armoire_electrique", "west"), (87, SOL + 1, 40, "d:fut_radioactif", "west"), (79, SOL + 1, 39, "papiers_au_sol", "east"),
                          (8, BAS + 1, 38, "armoire_electrique_ouverte", "east"), (8, BAS + 1, 40, "d:combinaison_nrbc", "east"), (20, BAS + 1, 39, "d:tache_sang[forme=trainee,pose=sol]", "east"),
                          (26, BAS + 1, 40, "d:masque_gaz_au_sol", "north"), (33, CIME + 1, 39, "papiers_au_sol", "south")):
        if v.libre(x, y, z):
            objet(v, x, y, z, n, f)
    # la sortie de secours : lampes et sacs
    objet(v, 79, BAS + 4, 52, "d:lampe_urgence")
    objet(v, 80, -2, 59, "t5_casier_militaire_tombe", "north")
    objet(v, 78, 4, 68, "chaise_bois_renversee", "south")


def p_ossature(v, S):
    for cle, axe, places in (("refectoire", "z", (6, 13)), ("controle", "z", (4, 9, 14)), ("chambree", "x", (6,)), ("observatoire", "x", (4, 11, 15, 22)), ("palier", "x", (4, 15)), ("detente", "x", (8, 14))):
        ossature(S[cle], axe, places, BP)
    for cle, pas, deb in (("sas", 4, 1), ("palier", 5, 2), ("refectoire", 5, 2), ("controle", 5, 3)):
        nervures(S[cle], pas, "d:carlingue_grise", deb)


MEUBLES = [p_sas, p_caverne, p_refectoire, p_quartiers, p_labo, p_blanche, p_serveurs, p_archives, p_armurerie, p_controle, p_detente, p_observatoire, p_specimens, p_confinement, p_machines, p_couloirs]
FINITIONS = [p_ossature]


# ================================================================================================ dehors
def aire(v, alea):
    """Aire d'arrivée : dalle de béton, cercle jaune, conteneurs, guérite et barrière, citerne, antennes ; l'écluse au fond de l'abri."""
    z, x = np.mgrid[0:v.p, 0:v.l]
    dalle = (z >= 68) & (z <= 98) & (np.abs(x - 47.5) <= 25 - np.maximum(0, z - 92) * 1.2)
    v.a[1 + v.cave:14 + v.cave, 75:100][:, dalle[75:100] | (np.abs(x[75:100] - 47.5) < 21)] = np.where(
        np.isin(v.a[1 + v.cave:14 + v.cave, 75:100][:, dalle[75:100] | (np.abs(x[75:100] - 47.5) < 21)], (0,)), 1, v.a[1 + v.cave:14 + v.cave, 75:100][:, dalle[75:100] | (np.abs(x[75:100] - 47.5) < 21)])
    v.a[v.cave][dalle] = B.ID("d:beton_piste")
    from scipy import ndimage as nd
    bord = dalle & ~nd.binary_erosion(dalle, iterations=2)                       # soutènement : la dalle ne flotte pas là où le terrain descend
    for y in range(-13, 0):
        s = v.a[y + v.cave]
        s[bord & (s < 2)] = B.ID(BP)
    d = np.hypot(x - 47.5, z - 85.5)
    v.a[v.cave][dalle & (np.abs(d - 7) <= 0.55)] = B.ID("d:marquage_jaune")
    v.a[v.cave][dalle & (z == 85) & (np.abs(x - 47.5) <= 3) | dalle & (z == 86) & (np.abs(x - 47.5) <= 3)] = B.ID("d:marquage_blanc")
    v.boite(44, SOL, 68, 51, SOL, 69, RAYURES)
    # portail dans la roche : cadre de béton et d'acier, porte sous un linteau
    v.boite(42, 1, 67, 53, 7, 67, BP)
    v.boite(44, 1, 67, 51, 6, 67, "c:beton_bunker")
    porte_bunker(v, 48, SOL + 1, 67, "south", "pic")
    for a in (41, 54):
        v.boite(a, 1, 68, a, 7, 68, ACIER)
    for q, w in ((40, 71), (55, 71), (47, 72)):                                  # éclairage de l'abri
        k = 11
        while k > 4 and not v.libre(q, k, w):
            k -= 1
        v.pose(q, k, w, "d:neon_plafonnier[facing=south]")
    v.boite(41, 8, 68, 54, 8, 68, ACIER)
    for a in (45, 50):                                                           # réglettes blanches sous le linteau, au-dessus du lecteur
        v.pose(a, 7, 68, "d:neon_plafonnier[facing=south]")
    for a in (42, 53):
        v.pose(a, 5, 68, "c:lampe_grillagee[facing=south,lit=true]")
        v.pose(a, 3, 68, "d:panneau_danger[facing=south]")
    # conteneurs maritimes en bureaux de chantier
    for x0, z0, c in ((25, 78, "gris"), (25, 83, "vert")):
        v.boite(x0, 1, z0, x0 + 6, 3, z0 + 2, "d:conteneur_paroi_%s" % c)
        v.vide(x0 + 1, 1, z0 + 1, x0 + 6, 2, z0 + 1)
        v.boite(x0 + 6, 1, z0 + 1, x0 + 6, 2, z0 + 1, "air")
        v.pose(x0 + 7, 1, z0, "d:conteneur_porte_%s" % c)
        v.pose(x0 + 7, 2, z0, "d:conteneur_porte_%s" % c)
    objet(v, 26, 1, 79, "t4_caisse_genie", "east")
    objet(v, 28, 1, 79, "cartons_eventres", "south")
    objet(v, 26, 1, 84, "t5_caisse_transmissions", "east")
    # guérite et barrière
    v.piece(62, 0, 90, 66, 4, 94, mur=BP, sol=BP, plafond=BP)
    v.boite(62, 2, 91, 62, 3, 93, "glass_pane")
    v.boite(63, 2, 94, 65, 3, 94, "glass_pane")
    v.porte(64, 1, 90, ME, "north", ouverte=True)
    v.boite(61, 4, 89, 67, 4, 95, "smooth_stone_slab[type=bottom]")
    v.boite(62, 4, 90, 66, 4, 94, BP)
    objet(v, 65, 1, 92, "chaise_bureau_renversee", "west")
    objet(v, 65, 1, 91, "classeur_metal", "west")
    for a in (52, 54, 56):
        objet(v, a, 1, 96, "d:barrage_routier", "south")
    for a, b in ((40, 74), (41, 74), (42, 74), (54, 74), (55, 74)):
        objet(v, a, 1, b, "sacs_sable", "south")
    objet(v, 60, 1, 82, "vehicules_camionnette_verte", "north")
    objet(v, 35, 1, 92, "parabole_sol", "south")
    objet(v, 32, 1, 95, "antenne_mobile", "south")
    objet(v, 68, 1, 76, "u:generateur", "west")
    for a, b in ((36, 76), (37, 76), (36, 77)):
        objet(v, a, 1, b, "d:fut_renverse" if (a, b) == (37, 76) else "d:fut_radioactif", "south")
    for a, b in ((24, 96), (71, 97), (24, 75), (71, 75)):
        if v.libre(a, 1, b):
            v.pose(a, 1, b, "u:lampadaire_pied[facing=south]")
            for y in (2, 3, 4, 5):
                v.pose(a, y, b, "u:lampadaire_mat[facing=south]")
            v.pose(a, 6, b, "u:lampadaire_tete_allumee[facing=%s]" % ("west" if a > 48 else "east"))
    # grillage sur les côtés de l'aire
    for b in range(80, 99):
        for a in (22, 73):
            if v.lire(a, 1, b) < 2 and not (a == 73 and 85 <= b <= 91):          # le chemin arrive par ce côté
                v.pose(a, 0, b, BP)
                v.pose(a, 1, b, "d:grillage")
                v.pose(a, 2, b, "d:grillage_haut")
    v.entree(49, 98, "south")
    v.entree(72, 88, "east", principale=False)
    oublier(v, 25, 4, 78, 32, 14, 85)
    oublier(v, 61, 5, 89, 67, 14, 95)


ABRI, FRONT, BLOC = 8.0, 10.5, 17          # demi-largeurs autour de x = 47,5 : l'abri creusé devant l'écluse, le front de roche gardé autour de la porte ; hauteur de ce front
NATURE = ("stone", "andesite", "tuff", "deepslate", "dirt", "grass_block[snowy=false]", "gravel", "cobblestone", "d:mousse_sol")


def berges(v):
    """Ce que la cour demande au relief, pour ce fichier et pour terrain/dome.py (mêmes chiffres des deux côtés) : {cour, front, besoin, plafond, bord}, tableaux [z, x].
    cour : la dalle à ciel ouvert et l'abri ; front : le bloc de roche gardé autour de la porte (22 de large, BLOC de haut, dessus plat) ; besoin : jusqu'où la roche doit
    rester pour couvrir les salles (dessus du dernier bloc) ; plafond : dessus du sol permis autour de la cour, qui monte depuis le bord de la dalle ; bord : [x, z, pente]
    des cases de ce bord.
    La pente part de 0,5 et ne se raidit que là où une salle est trop près pour être couverte autrement (caverne derrière la façade, observatoire au coin sud-ouest)."""
    from scipy import ndimage as nd
    z, x = np.mgrid[0:v.p, 0:v.l]
    a = v.a[v.cave:]
    dalle = (z >= 74) & (z <= 98) & (np.abs(x - 47.5) <= 25 - np.maximum(0, z - 92) * 1.2)
    cour = dalle | (z >= 67) & (z < 74) & (np.abs(x - 47.5) < ABRI)
    front = (np.abs(x - 47.5) <= FRONT) & (z >= 52) & (z < 74)
    bati = ~np.isin(a, [0] + [B.ID(k) for k in NATURE])
    bati &= ~np.logical_and.accumulate((a <= 1)[::-1], 0)[::-1]                  # l'air ouvert sur le ciel (puits de jour) n'a rien à couvrir
    bati[15:, 40:53, 53:66] = False                                              # ni ses grilles
    bati[:, 70:, 77:82] = False                                                  # ni l'air devant la bouche de secours
    bati[:, cour] = False
    haut = np.where(bati.any(0), a.shape[0] - 1 - np.argmax(bati[::-1], 0), -99)
    besoin = nd.maximum_filter(haut, 5) + 2
    besoin[besoin < 0] = -99
    bz, bx = np.nonzero(dalle & ~nd.binary_erosion(dalle))
    cz, cx = np.nonzero((haut > 0) & ~front)
    d = np.hypot(bx[:, None] - cx[None], bz[:, None] - cz[None])
    pente = np.clip(((haut[cz, cx][None] + 2.0) / np.maximum(d - 2.5, 0.5)).max(1), 0.5, 1.25)
    plafond = np.full(cour.shape, 99.0, np.float32)
    for i in range(len(bx)):
        plafond = np.minimum(plafond, pente[i] * np.maximum(0, np.hypot(x - bx[i], z - bz[i]) - 0.5))
    plafond[front] = np.maximum(plafond[front], BLOC)
    plafond[cour] = 0
    return {"cour": cour, "front": front, "besoin": besoin, "plafond": plafond, "bord": np.stack([bx, bz, pente], 1)}


def talus(v):
    """La façade n'est plus une falaise : la roche qui dépasse du talus de la cour est retirée (la colline de terrain/dome.py prend sa place, en herbe) ; il ne reste
    debout que le bloc de la porte. Les salles gardent deux blocs de roche au-dessus et autour d'elles."""
    b = v.berges = berges(v)                                                     # gardé pour terrain/dome.py : calculé ici, avant les objets de la cour
    a = v.a[v.cave:]
    y = np.arange(a.shape[0])[:, None, None]
    roc = np.isin(a, [B.ID(k) for k in NATURE])
    a[roc & (y > np.maximum(np.floor(b["plafond"]), b["besoin"])[None]) & ~b["cour"][None] & (y >= 1)] = 0
    auvent = b["cour"][None] & roc & (y > BLOC)                                  # l'auvent ne dépasse pas le bloc
    a[auvent] = 0


def habiller(v):
    """Le dôme porte deux blocs de terre et de l'herbe dessus partout où il touche le dehors, comme la colline qui le recouvre ; la roche ne reste nue qu'au front de la porte."""
    from scipy import ndimage as nd
    a = v.a[v.cave:]
    z, x = np.mgrid[0:v.p, 0:v.l]
    roc = np.isin(a, PIERRES)
    dehors = nd.binary_dilation(a == 0, iterations=2)
    face = ((np.abs(x - 47.5) <= FRONT + 1) & (z >= 52))[None] & (np.arange(a.shape[0])[:, None, None] <= BLOC - 2)        # le dessus du bloc et de l'auvent est en herbe
    coque = roc & dehors & ~face & ~nd.binary_dilation(a == 1, np.ones((3, 3, 3), bool))      # jamais une paroi de salle ou de galerie
    coque[0] = False
    dessus = coque & np.concatenate([a[1:] == 0, np.ones_like(a[:1], bool)])
    a[coque] = B.ID("dirt")
    a[dessus] = B.ID("grass_block[snowy=false]")


def verdure(v, alea, arbres):
    """Replats du dôme : mousse, herbe et pins accrochés ; éboulis au pied."""
    a = v.a[v.cave:]
    plein = a > 1
    # dessus de chaque colonne de roche
    r = np.isin(a, [B.ID("stone"), B.ID("andesite"), B.ID("tuff")])
    haut = np.where(r.any(0), v.h - 1 - np.argmax(r[::-1], 0), -99)
    libre = np.zeros(haut.shape, bool)
    for (z, x), y in np.ndenumerate(haut):
        if 0 <= y < v.h - 3 and not plein[y + 1:y + 4, z, x].any():
            libre[z, x] = True
    n = bruit(alea, haut.shape, 6) + bruit(alea, haut.shape, 3) * 0.4
    voisin = np.zeros(haut.shape, int)
    for dz, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        voisin += np.abs(np.roll(haut, (dz, dx), (0, 1)) - haut) <= 1
    replat = libre & (voisin >= 3) & (haut > 0)
    for z, x in np.argwhere(replat & (n > 0.1)):
        y = int(haut[z, x])
        v.pose(int(x), y, int(z), "grass_block[snowy=false]" if n[z, x] > 0.55 else "d:mousse_sol")
        if n[z, x] > 0.75 and alea.random() < 0.35:
            v.pose(int(x), y + 1, int(z), "fern" if alea.random() < 0.5 else "grass")
    if arbres:
        dessus = np.where(replat, haut, -99)
        permis = replat & (n > -0.4)
        permis[:, :10] = False
        permis[66:, 20:76] = False
        v.notes["arbres"] = planter(v, alea, dessus, permis, {"pin": 6, "sapin": 2, "mort": 1}, espace=6.0, sousbois=0.0, rochers=0.0)
        tapis = B.ID("moss_carpet")
        for y, z, x in np.argwhere(v.a == tapis):
            if y == 0 or v.a[y - 1, z, x] < 2:
                v.a[y, z, x] = 0
