"""Base arctique : dépôt de carburant (quatre citernes couchées dans leur cuvette, deux cuves debout, station de pompage, rampe de tuyaux)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _arctique import *  # noqa: F401,F403,E402
from registre import batiment  # noqa: E402


FUEL = "d:beton_polaire"                                                  # une cuve debout est pleine : rien dedans


def citerne(v, x0, z0, y, lon, mat=TB, bande=PO, crevee=False):
    """Citerne couchée, axe est-ouest : 5 de diamètre, deux berceaux de béton, trou d'homme et échelle."""
    prof = {-2: (1, 3), -1: (0, 4), 0: (0, 4), 1: (0, 4), 2: (1, 3)}
    for i in range(lon):
        x = x0 + i
        for d, (a, b) in prof.items():
            for k in range(a, b + 1):
                bord = k in (a, b) or abs(d) == 2 or i in (0, lon - 1)
                bout = i in (0, lon - 1)
                if bout and (abs(d) == 2 or k in (0, 4)):
                    continue
                v.pose(x, y + k, z0 + d, (bande if i in (2, lon - 3) and not bout else mat) if bord else "air")
    for i in (2, lon - 3):
        for d in (-2, -1, 0, 1, 2):
            v.boite(x0 + i, y - 1, z0 + d, x0 + i, y - 1, z0 + d, BP)
        v.pose(x0 + i, y, z0 - 2, st("d:beton_polaire_escalier", "s")); v.pose(x0 + i, y, z0 + 2, st("d:beton_polaire_escalier", "n"))


@batiment("arctique_carburant", "arctique", (43, 16, 35), niveau=4, zones=("arctique",), cave=4, unique=True, variantes=2,
          note="dépôt de carburant : citernes couchées, cuves, pompes ; une citerne percée")
@eclaire("c:lampe_grillagee", 7)
def arctique_carburant(v, alea, o):
    # ------------------------------------------------------------------ cuvette de rétention : muret de béton, fond en contrebas d'un bloc
    v.boite(2, -3, 3, 28, 0, 31, BP)
    v.boite(3, -1, 4, 27, -1, 30, "d:beton_piste"); v.vide(3, 0, 4, 27, 8, 30)
    v.murs(2, 1, 3, 28, 1, 31, BP)
    nb = bruit(v, (v.p, v.l), 4.0)                                       # la neige est entrée par l'ouest et le nord : pleine au pied du muret, puis de plus en plus mince
    for x in range(3, 28):
        for z in range(4, 31):
            e = 9 - 2.0 * min(x - 3, (z - 4) * 1.4) + 2.2 * nb[z, x]
            if e >= 1:
                v.pose(x, 0, z, COUCHE % int(min(6, e)))
    for x, z in ((2, 17), (28, 17)):                                     # marches par-dessus le muret
        for zz in (17, 18):
            v.pose(x, 1, zz, TL)
            v.pose(x + (-1 if x == 2 else 1), 1, zz, st("d:tole_larmee_escalier", "e" if x == 2 else "o"))
            q = x + (1 if x == 2 else -1)
            v.pose(q, 1, zz, "air"); v.pose(q, 0, zz, st("d:tole_larmee_escalier", "o" if x == 2 else "e"))
    for n, z in enumerate((7, 13, 21, 27)):
        citerne(v, 6, z, 1, 13)
        for x in (8, 16):
            v.boite(x, 0, z - 2, x, 0, z + 2, BP)
    # passerelle de visite sur les deux citernes du milieu, échelle
    for x in range(8, 18):
        v.pose(x, 6, 13, "d:tole_larmee_dalle[type=bottom]")
    for y in range(0, 7):
        v.pose(12, y, 16, "d:echelle_jaune[facing=south]")
        if y < 6:
            v.pose(12, y, 15, PG) if v.lire(12, y, 15) in (0, 1) else None
    v.pose(12, 6, 15, TL); v.pose(12, 6, 14, TL)
    # citerne percée : tôle ouverte, nappe noire figée, neige salie
    for x, y, z in ((13, 3, 19), (14, 3, 19), (13, 2, 19), (14, 4, 19), (15, 3, 19), (13, 4, 20), (14, 4, 20)):
        v.pose(x, y, z, "air")
    b = bruit(v, (v.p, v.l), 3.0)
    for x in range(8, 24):
        for z in range(14, 22):
            if v.nom_de(x, -1, z) in ("heraliz_decors:beton_piste", "heraliz_decors:neige_tassee") and math.hypot((x - 14) / 1.7, z - 17.5) + b[z, x] * 0.8 < 3.2:
                v.pose(x, -1, z, "smooth_red_sandstone")
    # ------------------------------------------------------------------ deux cuves debout à l'est de la cuvette
    for z in (9, 25):
        S = octogone(23, z, 3, 2)
        colonne(v, S, 0, 0, BP)
        colonne(v, bord_de(S), 1, 7, TB); colonne(v, bord_de(S), 5, 5, PO)
        colonne(v, S - bord_de(S), 1, 7, "air")
        colonne(v, S, 8, 8, PG); arete(v, S, 8, "d:panneau_polaire_gris_escalier", "bottom")
        colonne(v, S - bord_de(S), 1, 7, FUEL)
        for y in range(1, 9):
            v.pose(23, y, z - 4 if z > 15 else z + 4, "d:echelle_jaune[facing=%s]" % ("north" if z > 15 else "south"))
        v.pose(23, 9, z, "d:groupe_ventilation")
    # ------------------------------------------------------------------ rampe de tuyaux jusqu'à la station
    T = "d:gros_tuyau_gris"
    for z in (7, 13, 21, 27):
        v.pose(19, 1, z, "d:vanne_volant[facing=west]"); v.pose(20, 1, z, T); v.pose(21, 1, z, T)
    for z in range(8, 27):
        if v.lire(21, 1, z) in (0, 1):
            v.pose(21, 1, z, T)
    for x in range(22, 33):
        if v.lire(x, 1, 15) in (0, 1) or x == 28:
            v.pose(x, 1, 15, T)
    # ------------------------------------------------------------------ station de pompage
    v.boite(31, -3, 9, 40, 0, 20, BP)
    v.piece(31, 0, 9, 40, 5, 20, mur=PB, sol="d:beton_piste", plafond=PG)
    v.murs(31, 1, 9, 40, 1, 20, BP); v.murs(31, 5, 9, 40, 5, 20, PO)
    S = rect(30, 8, 41, 21)
    colonne(v, S, 6, 6, PG); arete(v, S, 6, "d:panneau_polaire_gris_escalier", "bottom")
    for x, z in ((31, 9), (40, 9), (31, 20), (40, 20)):
        v.boite(x, 1, z, x, 4, z, PG)
    v.boite(31, 1, 15, 32, 1, 15, T)
    v.porte(36, 1, 20, "b:metal_door", "south"); v.entree(36, 22, "south")
    v.porte(31, 1, 12, "b:metal_door", "west"); v.entree(30, 12, "west", principale=False)
    for x in (33, 38):
        v.boite(x, 2, 20, x + 1, 3, 20, "glass_pane")
    v.boite(40, 2, 12, 40, 3, 14, "glass_pane"); v.boite(34, 2, 9, 37, 3, 9, "glass_pane")
    meubler(v, 0, 1, 0, """
        33 15 e pompe_industrielle ; 33 17 e pompe_industrielle ; 32 17 . =d:gros_tuyau_gris ; 32 16 . =d:gros_tuyau_gris ; 34 15 . =d:gros_tuyau_gris ; 34 17 . =d:gros_tuyau_gris ; 32 10 s armoire_electrique ; 33 10 s pupitre_commande ; 39 10 o t4_caisse_genie ; 39 12 o t2_servante ; 39 15 o t3_etabli_outils
        39 17 o t3_extincteur_chariot ; 39 19 n t4_jerricans ; 38 19 n t3_jerricans_essence ; 33 19 n t4_futs ; 34 19 n t5_kit_decontamination ; 38 10 s t5_caisse_fusees ; 37 13 s papiers_au_sol
        4 5 s t3_jerricans_essence ; 26 27 o t4_jerricans ; 25 5 s d:fut_gele ; 26 5 s d:fut_gele ; 26 6 s d:fut_gele ; 4 29 n d:fut_gele ; 26 29 n t5_reservoir_souple ; 12 16 s d:skis_croises""".replace("; 12 16 s d:skis_croises", ""))
    v.pose(36, 4, 14, "d:lampe_suspendue[taille=moyen]")
    # poste de remplissage dehors, lampadaire, fûts
    meubler(v, 0, 1, 0, "33 24 n pompe_industrielle ; 35 24 n d:fut_gele ; 37 24 n t4_futs ; 39 24 n t5_bloc_batteries ; 31 27 e d:motoneige ; 35 28 e d:traineau")
    v.boite(32, 0, 23, 40, 0, 25, TL)
    hors_circulation(v, 3, 2, 4, 28, 12, 30)
    neige(v, 0, 0, 42, 34, 1, 0.45, 3)
