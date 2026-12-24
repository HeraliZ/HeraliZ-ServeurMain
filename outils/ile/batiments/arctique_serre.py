"""Base arctique : serre à pan de verre (mur nord isolé, verrière en pente au sud). Une moitié a gelé, l'autre a tout envahi."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _arctique import *  # noqa: F401,F403,E402
from registre import batiment  # noqa: E402

V = "d:verriere"


@batiment("arctique_serre", "arctique", (37, 22, 25), niveau=4, zones=("arctique",), cave=8, unique=True, variantes=2,
          note="serre sur pilotis : verrière crevée et gelée à l'ouest, plantes folles à l'est, local technique, campement d'un survivant")
def arctique_serre(v, alea, o):
    v.notes["sol"] = "pilotis"
    y = PONT
    x0, x1, z0, z1 = 3, 27, 3, 13                                        # la serre ; le local technique est à l'est (28..33)
    S = rect(x0, z0, x1, z1) | rect(28, z0, 33, 12)
    colonne(v, S, y, y, TL)
    arete(v, S, y, "d:panneau_polaire_gris_escalier", "top")
    pieds(v, S, y, 6)
    haut = lambda z: y + 10 if z <= z0 + 2 else max(y + 4, y + 10 - (z - z0 - 2))  # noqa: E731  hauteur du dernier bloc de verre
    for x in range(x0, x1 + 1):
        nervure = (x - x0) % 6 == 0
        for z in range(z0, z1 + 1):
            h = haut(z)
            if z == z0:
                v.boite(x, y + 1, z, x, h, z, PB)
            else:
                bas = min(h, haut(z + 1) + 1) if z < z1 else y + 1
                for yy in range(y + 1, h + 1):
                    plein = yy >= min(bas, h) or (z == z1)
                    pignon = x in (x0, x1)
                    if yy == y + 1 and (z == z1 or pignon):
                        v.pose(x, yy, z, PB)
                    elif plein:
                        v.pose(x, yy, z, PG if nervure or z <= z0 + 1 and yy == h else V)
                    elif pignon:
                        v.pose(x, yy, z, PG if z == z0 + 5 else V)
                    else:
                        v.pose(x, yy, z, "air")
    v.boite(x0, y + 11, z0, x1, y + 11, z0, "d:panneau_polaire_gris_dalle[type=bottom]")
    # ------------------------------------------------------------------ plates-bandes au ras du plancher, allées de tôle
    for a, b in ((z0 + 2, z0 + 3), (z0 + 6, z0 + 7)):
        for x in range(x0 + 2, x1 - 1):
            for z in range(a, b + 1):
                if (x - x0) % 12 != 0:
                    v.pose(x, y, z, "rooted_dirt" if x < 13 else "podzol")
                    v.pose(x, y - 1, z, PG)
    gel = bruit(v, (v.p, v.l), 3.0)
    for x in range(x0 + 1, x1):
        for z in range(z0 + 1, z1):
            if v.lire(x, y + 1, z) != 1:
                continue
            terre = v.nom_de(x, y, z).split(":")[1] in ("rooted_dirt", "podzol")
            f = (x - 14) / 5.0 + gel[z, x] * 0.5                          # < 0 : gelé ; > 0 : vivant
            if f < -0.1:
                r = alea.random()
                if terre and r < 0.45:
                    v.pose(x, y + 1, z, "dead_bush")
                elif f < -0.7:
                    v.pose(x, y + 1, z, "snow[layers=%d]" % int(min(6, 1 + -f * 2 + r)))
            elif terre:
                r = alea.random()
                if r < 0.30:
                    v.plante(x, y + 1, z, "large_fern")
                elif r < 0.52:
                    v.pose(x, y + 1, z, "fern")
                elif r < 0.66:
                    v.plante(x, y + 1, z, "tall_grass")
                elif r < 0.80 and x > 17:
                    v.pose(x, y + 1, z, "azalea")
                elif r < 0.88:
                    v.pose(x, y + 1, z, "azalea_leaves[persistent=true]")
                    if x > 20 and v.lire(x, y + 2, z) == 1:
                        v.pose(x, y + 2, z, "azalea_leaves[persistent=true]")
    for x in range(17, x1):                                              # les plantes grimpent au mur du fond et sous le faîtage
        n = int(3 + gel[4, x] * 2 + (x - 17) * 0.35)
        for k in range(max(0, n)):
            yy = y + 9 - k
            if yy > y + 1 and v.lire(x, yy, z0 + 1) == 1:
                v.pose(x, yy, z0 + 1, "vine[south=false,north=true]")
        if alea.random() < 0.45 and v.lire(x, y + 9, z0 + 2) == 1:
            for k in range(int(alea.integers(1, 4))):
                if v.lire(x, y + 9 - k, z0 + 2) == 1:
                    v.pose(x, y + 9 - k, z0 + 2, "azalea_leaves[persistent=true]")
    # ------------------------------------------------------------------ verrière crevée à l'ouest
    for x in range(x0, 14):
        for z in range(z0 + 2, z1 + 1):
            for yy in range(y + 2, y + 11):
                if v.nom_de(x, yy, z).endswith("verriere") and math.hypot((x - 8) * 0.8, (z - 9)) + gel[z, x] * 0.8 < 3.6:
                    v.pose(x, yy, z, "air")
    for x in range(6, 11):
        for z in range(7, 12):
            if v.lire(x, y + 1, z) in (1,) or v.nom_de(x, y + 1, z).startswith("minecraft:snow["):
                n = int(9 - 2.2 * math.hypot(x - 8, z - 9))
                if n > 0:
                    v.pose(x, y + 1, z, "snow[layers=%d]" % min(8, n) if n < 8 else NEIGE)
    # ------------------------------------------------------------------ local technique (cuves, pompe, semis), portes
    v.piece(28, y, z0, 33, y + 5, 12, mur=PB, sol=TL, plafond=PG)
    arete(v, rect(28, z0, 33, 12), y + 5, "d:panneau_polaire_gris_escalier", "bottom")
    v.boite(27, y + 1, z0 + 1, 27, y + 5, 11, PB)
    v.boite(28, y + 1, z0, 33, y + 4, z0, PB)
    for x, z in ((28, 12), (33, 12), (33, z0)):
        v.boite(x, y + 1, z, x, y + 4, z, PG)
    v.vide(28, y + 1, z0 + 1, 28, y + 4, 11)
    v.porte(27, y + 1, 9, "d:porte_arctique", "west")
    v.vide(27, y + 1, 5, 27, y + 2, 5); v.porte(27, y + 1, 5, "b:door_office", "west")
    v.boite(30, y + 2, 12, 31, y + 3, 12, "glass_pane")
    v.porte(33, y + 1, 8, "d:porte_arctique", "east")
    v.boite(34, y, 7, 34, y, 9, TL); garde(v, 34, y + 1, 7, "n"); garde(v, 34, y + 1, 9, "s")
    v.notes["ports"] = [{"p": [34, y, 8], "face": "east"}]
    # sortie ouest par l'escalier de service
    v.pose(x0, y + 1, 9, "air"); v.pose(x0, y + 2, 9, "air")
    v.porte(x0, y + 1, 9, "d:porte_arctique", "west", ouverte=True); v.pose(x0, y + 3, 9, PO)
    for z in (8, 10):
        v.boite(x0, y + 1, z, x0, y + 3, z, PO)
    v.boite(1, y, 8, 2, y, 10, TL)
    for x, z, k in ((1, 8, "no"), (2, 8, "n"), (1, 9, "o"), (1, 10, "o")):
        garde(v, x, y + 1, z, k)
    v.boite(1, -8, 8, 1, y - 1, 8, "d:panneau_polaire_gris_mur")
    for n, yy in enumerate(range(y, 0, -1)):
        for x in (1, 2):
            v.pose(x, yy, 11 + n, st("d:tole_larmee_escalier", "n"))
            if yy > 1:
                v.pose(x, yy - 1, 11 + n, st("d:tole_larmee_escalier", "s", "top"))
        if yy < y:
            garde(v, 1, yy + 1, 11 + n, "o"); garde(v, 2, yy + 1, 11 + n, "e")
    v.entree(1, 17, "south")
    # dos de la serre : nervures, gaine et hublots
    for x in range(x0, x1 + 1, 6):
        v.boite(x, y + 1, z0, x, y + 10, z0, PG)
    for x in range(x0, 34):
        v.pose(x, y + 2, z0 - 1, "d:gaine_calorifugee")
    for x in (6, 12, 18, 24):
        v.pose(x, y + 6, z0, "glass_pane"); v.pose(x, y + 7, z0, "glass_pane")
    # ------------------------------------------------------------------ meubles
    for x, z in rect(19, 11, 26, 12) | {(26, 4), (4, 5), (15, 4), (10, 12), (8, 12), (5, 12), (5, 11), (15, 12), (15, 11), (15, 7), (14, 11)}:
        v.vide(x, y + 1, z, x, y + 2, z)
    meubler(v, 0, y + 1, 0, """
        31 7 o cuve_inox ; 29 4 s pompe_industrielle ; 30 4 s armoire_electrique ; 31 11 n t2_etabli ; 29 11 n t2_outils_jardin ; 32 9 o t5_kit_decontamination ; 28 7 e d:poubelle_bureau ; 28 4 s t4_caisse_genie ; 32 10 o t3_valise_scientifique
        25 12 n t4_lit_picot ; 23 12 n =c:rechaud ; 22 12 n t4_rations ; 26 11 o t4_sac_a_dos ; 15 4 s t2_sacs_grain ; 20 12 n t5_caisse_optiques ; 26 4 s t4_sac_eau ; 10 12 n t2_seau ; 14 12 n t4_caisse_lampes
        4 5 e t2_caisse_ferme ; 21 11 s papiers_au_sol ; 15 7 o t2_coffre_jardin ; 5 12 n t5_glaciere_vaccins""")
    v.pose(30, y + 4, 8, "c:ampoule_fil")
    for x in (18, 23):                                                   # deux lampes de croissance encore allumées
        for z in (z0 + 4,):
            v.pose(x, y + 6, z, "d:lampe_suspendue[taille=grand]") if v.lire(x, y + 6, z) == 1 else None
            for k in range(7, 10):
                if v.lire(x, y + k, z) == 1:
                    v.pose(x, y + k, z, "chain[axis=y]")
    neige(v, 0, 0, 36, 24, y + 3, 0.45, 3)
