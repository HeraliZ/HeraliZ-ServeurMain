"""Observatoire du sommet : grande coupole et son télescope, aile des astronomes (archives des plaques, atelier d'optique, salle de contrôle, chambres), petite coupole, terrasse."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _industrie import *  # noqa: F401,F403,E402
from _degats import tas  # noqa: E402

BET, SOMBRE, CLAIR, BLANC, BLEU, TOLE = "d:beton_banche", "polished_deepslate", "d:beton_piste", "d:enduit_blanc", "d:beton_peint_bleu", "d:panneau_polaire_blanc"


def coupole(v, cx, cz, r, y, fente="south", large=1, e=TOLE, ouverte=True, casse=0.0):
    """Demi-sphère sur un anneau, fente d'observation du haut jusqu'au bord."""
    dx, dz = VEC[fente]
    for (x, q, z) in {(a, b, c) for a in range(int(cx - r) - 1, int(cx + r) + 2) for b in range(0, int(r) + 2) for c in range(int(cz - r) - 1, int(cz + r) + 2) if (a - cx) ** 2 + b * b + (c - cz) ** 2 <= (r + .35) ** 2}:
        ded = (x - cx) ** 2 + q * q + (z - cz) ** 2 <= (r - .75) ** 2
        av, cote = (x - cx) * dx + (z - cz) * dz, abs((x - cx) * dz) + abs((z - cz) * dx)
        if ded:
            v.pose(x, y + q, z, "air")
        elif ouverte and av > -1 and cote <= large and q >= 2:
            v.pose(x, y + q, z, "air")
        elif casse and v.alea.random() < casse:
            v.pose(x, y + q, z, "air")
        else:
            v.pose(x, y + q, z, SOMBRE if ouverte and av > -2 and cote == large + 1 and q >= 2 else e)


@batiment("observatoire", "public", (47, 24, 31), niveau=4, zones=("observatoire",), cave=4, unique=True, note="observatoire : coupole de 19 de large au télescope pointé par la fente, aile à deux niveaux, archives des plaques, chambres, terrasse et petite coupole")
def observatoire(v, alea, o):
    # ---- aile des astronomes, à l'ouest
    b = Bat(v, "panneaux", 4, 8, mur=BLANC, cadre=SOMBRE, bas="stone_bricks", dedans="d:lambris_blanc/d:enduit_blanc", cloison="d:lambris_blanc/d:enduit_blanc", sol="d:parquet_clair", carrele="d:carrelage_blanc", porte="spruce_door", porte_int="d:porte_motel", dalle="polished_deepslate_slab")
    leg = dict(LEGENDE, **{"A": "etagere_archives", "Y": "etagere_archives_penchee", "Z": "etagere_archives_tombee", "S": "etagere_scelles", "X": "etabli_outils", "1": "l:t5_caisse_optiques", "2": "l:t3_valise_scientifique", "3": "l:t4_rations", "4": "l:t4_caisse_radio", "5": "l:t2_servante", "6": "l:t5_station_meteo" if "t5_station_meteo" in CONT else "l:t5_caisse_transmissions",
                            "u": "cuisine_meuble_bas", "q": "cuisine_plaques + cuisine_hotte@1", "L": "lit_simple", "n": "table_chevet", "V": "l:t2_armoire", "v": "l:t2_commode", "r": "baie_serveurs_eteinte|baie_serveurs|baie_serveurs_ouverte", "M": "pupitre_commande", "J": "chaise_bureau_renversee", "Q": "ecran_mural@1",
                            "7": "l:t4_sac_a_dos", "8": "l:t3_malle_secours" if "t3_malle_secours" in CONT else "l:t3_caisse_securite_civile", "t": "toilettes", "U": "douche"})
    t = Toile(20, 14).cadre().mur(1, 5, 18, 5).mur(1, 8, 18, 8).mur(12, 1, 12, 5).mur(9, 8, 9, 12)
    t.colle(1, 1, "AAAA.AAAA.k\n...........\n..ZZ.......\nx.ZZ.SS.YYz").colle(13, 1, "bb.k.K\n.c....\n......\nww.p.2").colle(1, 6, "..................\n..................")
    t.colle(1, 9, "........\n.TT....F\n.jj....u\ng..Iquu3").colle(10, 9, ".........\nXX.....5.\n.........\nAA.AA..x1")
    t.met("d", (5, 5), (15, 5), (4, 8), (13, 8)).met("D", (0, 6)).met("o", (3, 0), (8, 0), (14, 0), (16, 0), (0, 2), (0, 11), (3, 13), (6, 13), (12, 13), (16, 13))
    n0 = b.etage(t.texte(), 0, 3, leg, soub=1, plafond="d:plafond_dalles", sols=[(1, 9, 8, 12, "d:carrelage_damier", "d:carrelage_blanc/d:enduit_blanc"), (10, 9, 18, 12, "d:linoleum_gris", "d:beton_peint_vert/d:enduit_blanc")])
    t = Toile(20, 14).cadre().mur(1, 5, 18, 5).mur(1, 8, 18, 8).mur(12, 1, 12, 5).mur(6, 8, 6, 12).mur(12, 8, 12, 12)
    t.colle(1, 1, "rr.MM.MM.QQ\n....c..J...\n...........\nx.4...bb..6").colle(13, 1, "nL.LnV\n.L.L..\n......\n7....v").colle(1, 9, "..t.U\n.....\n.....\nl.l.y".replace("y", "8")).colle(7, 9, "....V\n.....\n.....\nLLnbb").colle(13, 9, "......\n.....V\n......\nLLn.bb")
    t.met("d", (5, 5), (15, 5), (4, 8), (9, 8), (15, 8)).met("o", (3, 0), (8, 0), (14, 0), (17, 0), (0, 6), (0, 11), (9, 13), (14, 13), (17, 13)).met("h", (3, 13))
    n1 = b.etage(t.texte(), 5, 3, leg, bande=SOMBRE, plafond="d:enduit_blanc", sols=[(1, 1, 11, 4, "d:linoleum_gris"), (1, 9, 5, 12, "d:carrelage_blanc", "d:carrelage_blanc")])
    b.terrasse(n1, 10, CLAIR, 0, mur=SOMBRE, cap=False)
    X, Z = b.ox, b.oz
    b.lampes([(6, 3), (15, 3), (9, 6), (5, 10), (14, 10)], 3), b.lampes([(5, 3), (15, 3), (9, 6), (3, 10), (9, 10), (15, 10)], 8)
    b.fondations(n0)
    # ---- tour ronde de la grande coupole
    cx, cz, r = 33, 15, 9
    s = rond(cx, cz, r)
    c = couronne(s)
    fond(v, s, 4, "stone_bricks", "d:carrelage_damier")
    for x, z in s:
        for y in range(1, 11):
            bord = (x, z) in c
            v.pose(x, y, z, ("stone_bricks" if y == 1 else SOMBRE if y in (5, 10) else BLANC) if bord else "d:parquet_sombre" if y == 5 else "air")
    for a in range(0, 360, 30):                                      # fenêtres hautes et étroites
        x, z = int(round(cx + r * math.sin(math.radians(a)))), int(round(cz + r * math.cos(math.radians(a))))
        if (x, z) in c and a not in (0, 270):
            for y in (2, 3, 7, 8):
                v.pose(x, y, z, "glass_pane")
    coupole(v, cx, cz, r, 10, "south", 1)
    # pilier isolé du télescope, monture, tube pointé vers la fente
    for x, z in rond(cx, cz, 1.4):
        v.boite(x, 1, z, x, 6, z, BET)
    v.boite(cx - 2, 7, cz, cx - 2, 9, cz, BLEU), v.boite(cx + 2, 7, cz, cx + 2, 9, cz, BLEU), v.boite(cx - 2, 6, cz - 1, cx + 2, 6, cz + 1, "d:carlingue_grise")
    for k in range(-5, 11):                                          # tube de 3 de large, incliné vers le sud
        y, z = 9 + int(round(k * .72)), cz + int(round(k * .72))
        for a in (-1, 0, 1):
            for q in (0, 1):
                if v.dedans(cx + a, y + q, z) and y + q > 6:
                    v.pose(cx + a, y + q, z, ("d:panneau_carlingue" if k not in (-5, 2, 10) else "d:carlingue_grise") if not (k > 8 and a == 0) else "black_concrete_powder" if False else "d:carlingue_grise")
    v.pose(cx - 2, 9, cz, "yellow_terracotta"), v.pose(cx + 2, 9, cz, "yellow_terracotta")
    # escalier de la tour, au nord
    cage(v, cx - 2, 0, cz - 3, 5, "north", 2, entree=1, bloc="stone_brick_stairs", palier="smooth_stone")
    trou = {(x, z) for x in range(cx - 2, cx + 2) for z in range(cz - 7, cz - 3) if v.lire(x, 5, z) < 2}
    pl = {(x, z) for x, z in s - c if v.lire(x, 5, z) > 1}
    garde(v, pl, 5, sauf={(cx - 2, cz - 5), (cx - 1, cz - 5)} | {q for q in s if q not in trou})
    # passages vers l'aile, aux deux niveaux
    for y in (0, 5):
        v.vide(X + 19, y + 1, Z + 6, cx - r + 1, y + 2, Z + 7)
        for x in range(X + 19, cx - r + 1):
            for z in (Z + 6, Z + 7):
                v.pose(x, y, z, "d:parquet_clair")
                v.pose(x, y + 3, z, BLANC) if v.lire(x, y + 3, z) < 2 else None
    # porte principale au sud de la tour, perron
    for x, k in ((cx - 1, "left"), (cx, "right")) if False else ((cx, "left"),):
        v.vide(x, 1, cz + r, x, 2, cz + r), v.porte(x, 1, cz + r, "dark_oak_door", "south", k), v.pose(x, 3, cz + r, "glass_pane")
    for x in range(cx - 2, cx + 3):
        for z in (cz + r + 1, cz + r + 2):
            v.pose(x, 0, z, "stone_bricks"), v.pose(x, 4, z, "polished_deepslate_slab[type=top]")
    v.entree(cx, cz + r + 1)
    # hall : maquettes, vitrines, banc ; plancher d'observation : pupitre, échelle roulante, archives
    for x, y, z, n, f in ((cx - 6, 1, cz + 3, "bibliotheque", "east"), (cx - 6, 1, cz + 4, "bibliotheque", "east"), (cx + 6, 1, cz + 2, "l:t6_vitrine_arme" if False else "table_navigation", "west"), (cx + 5, 1, cz - 4, "l:t2_malle", "south"), (cx + 4, 1, cz + 5, "=d:banc_parc", "north"),
                          (cx - 4, 1, cz - 5, "cartons_eventres", "south"), (cx + 6, 1, cz - 1, "l:t3_extincteurs", "west"), (cx - 4, 6, cz + 5, "pupitre_commande", "north"), (cx - 4, 6, cz + 4, "chaise_bureau", "south"), (cx + 5, 6, cz + 3, "etagere_scelles", "west"), (cx + 6, 6, cz - 1, "l:t5_caisse_optiques", "west"),
                          (cx - 6, 6, cz - 2, "l:t5_poste_observation", "east"), (cx + 4, 6, cz - 4, "etagere_archives_penchee", "south"), (cx - 5, 6, cz + 1, "tableau_blanc", "east")):
        tente(v, x, y, z, n, f, 1)
    v.pose(cx - 3, 4, cz + 4, "d:lampe_suspendue[taille=moyen]"), v.pose(cx + 4, 4, cz + 3, "d:lampe_suspendue[taille=moyen]")
    # ---- toit-terrasse de l'aile : on y sort par la galerie de la coupole ; petite coupole, instruments météo
    for x in range(cx - r - 1, cx - r + 2):
        v.vide(x, 11, cz, x, 12, cz)
    esc = [(cx - 7, cz + 1 + i) for i in range(4)] if False else []
    ter = b.emprise(n1)
    garde(v, ter, 10, sauf={(x, z) for x, z in s})
    # du plancher d'observation (5) à la terrasse (10) : volée contre le mur ouest
    for i in range(5):
        x, z = cx - 7 + (0 if i < 5 else 0), cz + 5 - i
        v.pose(x, 6 + i, z, "stone_brick_stairs[facing=north]")
        for q in range(6, 6 + i):
            v.pose(x, q, z, "air") if v.lire(x, q, z) < 2 else None
        for q in range(7 + i, 10 + i):
            v.pose(x, q, z, "air")
        v.pose(x + 1, 7 + i, z, "d:garde_corps[west=true]") if v.lire(x + 1, 7 + i, z) < 2 else None
    v.pose(cx - 7, 10, cz, "smooth_stone"), v.pose(cx - 8, 10, cz, "smooth_stone"), v.vide(cx - 9, 11, cz, cx - 7, 12, cz)
    v.pose(cx - 6, 11, cz, "d:garde_corps[west=true]") if v.lire(cx - 6, 11, cz) < 2 else None
    px, pz = X + 5, Z + 5
    for x, z in rond(px, pz, 3.4):
        bord = (x, z) in couronne(rond(px, pz, 3.4))
        for y in (11, 12):
            v.pose(x, y, z, BLANC if bord else "air")
    coupole(v, px, pz, 3.4, 13, "south", 0)
    v.vide(px + 3, 11, pz, px + 4, 12, pz), v.pose(px, 11, pz, BLEU), v.pose(px, 12, pz, "d:panneau_carlingue"), v.pose(px, 13, pz + 1, "d:panneau_carlingue")
    v.conteneur(px - 1, 11, pz - 1, "t4_caisse_lampes", "south")
    for x, z, n, f in ((X + 14, Z + 3, "transat", "south"), (X + 16, Z + 3, "transat", "south"), (X + 12, Z + 11, "l:t4_sac_a_dos", "south"), (X + 17, Z + 11, "=d:table_bistrot", "south"), (X + 9, Z + 2, "parabole_sol", "south")):
        tente(v, x, 11, z, n, f, 1)
    for y in range(11, 16):
        v.pose(X + 1, y, Z + 1, "iron_bars")
    machines(v, 0, 5, 0, v.l - 1, v.h - 1, v.p - 1)
    eclairer(v)
    butin(v, (3, 5), 26, garder=("t5_poste_observation", "t4_sac_a_dos"))
