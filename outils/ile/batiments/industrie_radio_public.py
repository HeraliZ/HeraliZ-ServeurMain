"""Ville-dortoir de la centrale, bâtiments publics : école maternelle, piscine, supermarché."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _industrie import *  # noqa: F401,F403,E402
from _degats import incendie, lierre, mur_ouvert, toit_effondre, trou_toit, verdure  # noqa: E402,F401
from industrie_radio_centrale import eboulis, relief  # noqa: E402

BET, SOMBRE, CLAIR = "d:beton_banche", "polished_deepslate", "d:beton_piste"


@batiment("radio_maternelle", "public", (46, 11, 34), niveau=4, zones=("radio",), cave=3, unique=True, note="école maternelle en U autour de sa cour : deux classes, dortoir aux petits lits, réfectoire, infirmerie de tri des secours ; jeux dans la cour")
def radio_maternelle(v, alea, o):
    b = Bat(v, "panneaux", 3, 3, mur="d:enduit_blanc", cadre="d:enduit_bleu_use", bas=BET, dedans="d:lambris_blanc/d:papier_peint_enfant", cloison="d:lambris_blanc/d:enduit_blanc", sol="d:linoleum_vert", carrele="d:carrelage_blanc",
            porte="birch_door", porte_int="d:porte_motel", dalle="smooth_stone_slab")
    leg = dict(LEGENDE, **{
        "T": "pupitre_ecole", "j": "chaise_ecole|chaise_ecole|-", "g": "l:t1_coffre_jouets", "G_": "", "L": "lit_enfant", "V": "casiers_ecole|casiers_ecole_ouverts", "v": "l:t1_cartable", "w": "tableau_blanc@1", "u": "cuisine_meuble_bas",
        "q": "cuisine_plaques + cuisine_hotte@1", "M": "table_cuisine", "a": "chaise_bois|chaise_bois_renversee", "J": "lit_hopital", "1": "l:t4_caisse_medicale", "2": "l:t5_glaciere_vaccins", "3": "l:t5_caisse_medicale_onu", "4": "l:t5_kit_decontamination",
        "5": "l:t5_bidons_eau_onu", "6": "l:t5_cantine_onu", "7": "l:t4_rations", "8": "bibliotheque", "9": "l:t5_aide_humanitaire", "X": "l:t4_sac_infirmier", "S": "pied_perfusion", "n": "banc_eglise", "t": "toilettes", "l": "lavabo_colonne",
        "r": "tapis_salon", "R": "comptoir_accueil>s", "N": "moniteur_medical", "Q": "paravent_hopital", "A": "armoire_pharmacie"})
    leg.pop("G_")
    t = Toile(40, 26, " ")
    for z in range(26):
        for x in range(40):
            if z < 10 or x < 12 or x > 27:
                t.mettre(x, z, ".")
    t.mur(0, 0, 39, 0, "#").mur(0, 0, 0, 25, "#").mur(39, 0, 39, 25, "#").mur(0, 25, 11, 25, "#").mur(28, 25, 39, 25, "#").mur(11, 9, 11, 25, "#").mur(28, 9, 28, 25, "#").mur(11, 9, 28, 9, "#")
    t.mur(1, 6, 38, 6).mur(9, 1, 9, 6).mur(15, 1, 15, 6).mur(23, 1, 23, 6).mur(28, 1, 28, 6).mur(1, 9, 10, 9).mur(29, 9, 38, 9).mur(1, 18, 10, 18).mur(29, 18, 38, 18)
    # nord : sanitaires, infirmerie, hall, bureau, cuisine
    t.colle(1, 1, "t.t.t.tl\n........\n........\nl.l.l.l.\n........").colle(10, 1, "A..k1\n....2\nJ.J..\nJ.J..\nX..N.").colle(16, 1, "V.VVV.V\n.......\n.......\n..RRR..\n.......")
    t.colle(24, 1, "bb.k\nc...\n...K\n.p.8\n....").colle(29, 1, "uuqquIuu.F\n..........\n..uuuu....\n..........\nx........7".replace("I", "I"))
    t.met("d", (6, 6), (12, 6), (25, 6), (34, 6)).met("_", (18, 6), (19, 6), (20, 6))
    t.colle(1, 7, "nn.....nn.....nn.............nn....nn.").colle(1, 8, "......................................")
    t.met("o", (2, 0), (4, 0), (12, 0), (13, 0), (17, 0), (18, 0), (20, 0), (21, 0), (25, 0), (26, 0), (30, 0), (31, 0), (34, 0), (35, 0))
    for x in range(13, 27):
        if x not in (19, 20):
            t.met("O", (x, 9))
    t.met("B", (19, 9), (20, 9)).met("D", (0, 7)).met("D", (39, 8))
    # classes à l'ouest
    t.colle(1, 10, "8.g...g..8\n..........\n..TT.TT...\n..jj.jj...\n..TT.TT..v\n..jj.jj...\n..........\n....w.....".replace("w", ".")).colle(1, 19, ".g......8.\n..TT.TT...\n..jj.jj...\n..TT.TT..g\n..jj.jj...\nv.......p.")
    t.met("d", (8, 9), (8, 18)).met("O", *[(0, z) for z in (11, 12, 14, 15, 20, 21, 23)], *[(3, 25), (4, 25), (7, 25), (8, 25)], *[(11, z) for z in (12, 13, 15, 16, 20, 21)])
    # dortoir et réfectoire à l'est
    t.colle(29, 10, "L.L.L.L.L.\nL.L.L.L.L.\n..........\n..........\nL.L.L.L.L.\nL.L.L.L.L.\n..........\n4...N...3.".replace("N", "g")).colle(29, 19, "MM..MM....\naa..aa...5\n..........\nMM..MM...6\naa..aa....\n.7......99")
    t.met("d", (30, 9), (30, 18)).met("O", *[(39, z) for z in (12, 13, 15, 16, 20, 21, 23)], *[(31, 25), (32, 25), (35, 25), (36, 25)], *[(28, z) for z in (12, 13, 15, 16, 20, 21)])
    n = b.etage(t.texte(), 0, 4, leg, soub=0, casse=.16, sols=[(1, 1, 8, 5, "d:carrelage_blanc", "d:carrelage_blanc"), (10, 1, 14, 5, "d:carrelage_blanc", "d:carrelage_blanc/d:enduit_blanc"), (29, 1, 38, 5, "d:carrelage_damier", "d:carrelage_blanc/d:enduit_blanc"),
                                                               (1, 10, 10, 17, "d:parquet_clair", "d:lambris_blanc/d:papier_peint_enfant"), (1, 19, 10, 24, "d:parquet_clair", "d:lambris_blanc/d:papier_peint_enfant"), (29, 10, 38, 17, "d:parquet_clair", "d:lambris_blanc/d:papier_peint_enfant")])
    X, Z = b.ox, b.oz
    tout = b.emprise(n)
    bord = couronne(tout)
    for x, z in tout:
        v.pose(x, 5, z, "d:plafond_dalles" if (x, z) not in bord else "d:enduit_blanc")
        v.pose(x, 6, z, "gravel" if (x, z) not in bord else "d:enduit_bleu_use")
        if (x, z) in bord:
            v.pose(x, 7, z, "smooth_stone_slab[type=bottom]")
    for x, z in {(x + a, z + c) for x, z in bord for a in (-1, 0, 1) for c in (-1, 0, 1)} - tout:
        if v.dedans(x, 5, z):
            v.pose(x, 5, z, "smooth_stone_slab[type=top]")
    # préau devant le hall, cour, jeux
    for x in range(X + 12, X + 28):
        for z in (Z + 11, Z + 12, Z + 13):
            v.pose(x, 5, z, "smooth_stone_slab[type=top]")
    for x in range(X + 13, X + 28, 7):
        v.boite(x, 1, Z + 13, x, 4, Z + 13, "d:beton_banche_mur")
    cour = rect(X + 13, Z + 11, X + 26, Z + 28)
    for x, z in cour:
        if v.lire(x, 0, z) == 0:
            v.pose(x, 0, z, CLAIR if z < Z + 15 else "d:bitume_fissure"), v.pose(x, -1, z, "stone")
    for x, z in rect(X + 21, Z + 20, X + 25, Z + 24):
        v.pose(x, 0, z, "sand" if x not in (X + 21, X + 25) and z not in (Z + 20, Z + 24) else BET)
    v.meuble(X + 15, 1, Z + 17, "toboggan", "south"), v.meuble(X + 19, 1, Z + 17, "balancoire", "south"), v.meuble(X + 14, 1, Z + 23, "tourniquet", "south")
    v.pose(X + 23, 1, Z + 22, "d:jonchee[taille=moyen]"), v.conteneur(X + 24, 1, Z + 27, "t1_poussette", "west")
    v.meuble(X + 17, 1, Z + 27, "lit_hopital_renverse", "east"), v.pose(X + 18, 1, Z + 13, "d:sac_mortuaire[facing=east]") if v.libre(X + 18, 1, Z + 13) else None
    for x in range(X + 13, X + 27):
        if not X + 18 <= x <= X + 21:
            v.pose(x, 1, Z + 28, "d:balustrade_fer")
    v.entree(X + 19, Z + 29), v.entree(X + 20, Z + 29, principale=False)
    for x in (X + 18, X + 19, X + 20, X + 21):
        v.pose(x, 0, Z + 29, CLAIR)
    b.lampes([(4, 3), (12, 3), (19, 2), (26, 3), (33, 3), (6, 7), (20, 7), (33, 7), (5, 13), (5, 21), (33, 13), (33, 21)], 4)
    b.user(1, 4, .05, "d:enduit_blanc", "d:enduit_blanc_use")
    b.fondations(n)
    d = o.get("degats", 2)
    if d:
        trou_toit(v, X + 5, Z + 22, 2.0 + d * .6)
        verdure(v, X + 1, 0, Z + 18, X + 10, 5, Z + 25, .45)
    if d > 1:
        lierre(v, "west", .35)
    eclairer(v)
    butin(v, (4, 6), 26)
    moins_t6(v, 0)


@batiment("radio_piscine", "public", (50, 20, 38), niveau=5, zones=("radio",), cave=7, unique=True, note="piscine couverte à sec : bassin de 24 x 10, plongeoirs, gradins, horloge, vestiaires et douches ; verrière du sud en partie tombée")
def radio_piscine(v, alea, o):
    x0, x1, z0, z1, H = 13, 46, 4, 31, 12
    BL, CV, CB, BLEU = "d:enduit_blanc", "d:carrelage_vert", "d:carrelage_blanc", "d:enduit_bleu_use"
    # ---- grande salle
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            bord = x in (x0, x1) or z in (z0, z1)
            v.pose(x, 0, z, CB), v.pose(x, -1, z, "stone")
            for y in range(1, H + 1):
                e = "air"
                if bord:
                    n = (x - x0) % 5 if z in (z0, z1) else (z - z0) % 5
                    vitre = (z == z1 or x == x1) and n and 2 <= y <= H - 2 and not (x == x1 and z < 9)
                    e = ("d:verriere" if alea.random() > .12 + .5 * (z == z1 and 24 < x < 34) else "air") if vitre else CB if y <= 2 and z != z1 else BL
                v.pose(x, y, z, e)
            if bord:
                v.boite(x, -7, z, x, 0, z, BET)
    # nervures dehors, corniche
    for x in range(x0, x1 + 1, 5):
        for z in (z0 - 1, z1 + 1):
            v.boite(x, -2, z, x, H + 1, z, BET)
    for z in range(z0 + 5, z1, 5):
        v.boite(x1 + 1, -2, z, x1 + 1, H + 1, z, BET)
    # toit : poutres hautes apparentes, dalle
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            v.pose(x, H + 1, z, "smooth_stone" if x not in (x0, x1) and z not in (z0, z1) else BL)
            v.pose(x, H + 2, z, "gravel" if x not in (x0, x1) and z not in (z0, z1) else BL)
            if x in (x0, x1) or z in (z0, z1):
                v.pose(x, H + 3, z, "smooth_stone_slab[type=bottom]")
    for x in range(x0 + 5, x1, 5):
        for z in range(z0 + 1, z1):
            v.pose(x, H, z, BET)
    # ---- bassin vide : 24 x 10, de 2 à 5 de fond, lignes d'eau, bonde
    bx0, bx1, bz0, bz1 = 18, 41, 12, 21
    for x in range(bx0 - 1, bx1 + 2):
        for z in range(bz0 - 1, bz1 + 2):
            dans = bx0 <= x <= bx1 and bz0 <= z <= bz1
            prof = -2 - max(0, min(3, (x - 27) // 4))
            if dans:
                for y in range(prof, 1):
                    v.pose(x, y, z, "air")
                v.pose(x, prof - 1, z, BLEU if (z - bz0) in (2, 7) and bx0 + 1 < x < bx1 - 1 else CV), v.pose(x, prof - 2, z, BET)
            else:
                xx = min(max(x, bx0), bx1)
                p = -2 - max(0, min(3, (xx - 27) // 4))
                for y in range(p - 1, 0):
                    v.pose(x, y, z, CB if y > -2 else CV)
                v.pose(x, 0, z, "smooth_quartz" if False else BLEU)
    for z in (bz0, bz1):                                             # échelles du bassin
        for x in (bx0 + 1, bx1 - 1):
            f = "south" if z == bz0 else "north"
            p = -2 - max(0, min(3, (x - 27) // 4))
            for y in range(p, 1):
                v.pose(x, y, z, "ladder[facing=%s]" % f)
    for i in range(3):                                               # petit bain : trois marches dans la largeur
        for z in range(bz0 + 3, bz1 - 2):
            v.pose(bx0 + i, -1 - i + 0, z, "quartz_stairs[facing=west]") if i < 2 else None
    v.boite(bx0, -2, bz0 + 3, bx0, -2, bz1 - 3, CB)
    # caisse flottante échouée, gravats au fond, flaque
    for x, z, t in ((37, 14, "grand"), (39, 18, "moyen"), (24, 19, "petit"), (30, 13, "petit")):
        p = -2 - max(0, min(3, (x - 27) // 4))
        v.pose(x, p, z, "d:gravats[taille=%s]" % t)
    v.meuble(33, -3, 18, "chariot_courses", "east"), v.pose(26, -2, 15, "d:jonchee[taille=grand]")
    # ---- plongeoirs à l'est
    for y in range(1, 6):
        v.boite(43, y, 16, 44, y, 17, BET)
    for x in range(39, 45):
        for z in (16, 17):
            v.pose(x, 6, z, BET)
    garde(v, {(x, z) for x in range(41, 45) for z in (16, 17)}, 6, sauf={(40, 16), (40, 17), (45, 16)})
    for y in range(1, 7):
        v.pose(45, y, 16, "d:echelle_jaune[facing=east]")
    for z in (13, 20):
        v.pose(43, 1, z, BET), v.pose(42, 2, z, "smooth_quartz_slab[type=bottom]"), v.pose(41, 2, z, "smooth_quartz_slab[type=bottom]"), v.pose(43, 2, z, "smooth_quartz_slab[type=bottom]")
    # ---- gradins au nord, horloge, bouées
    for k in range(3):
        for x in range(20, 42):
            for y in range(1, 2 + k):
                v.pose(x, y, 7 - k, BET)
            if x % 7 in (0, 1, 2, 3) and k < 3 and alea.random() < .75:
                v.pose(x, 2 + k, 7 - k, "smooth_quartz_slab[type=bottom]") if False else None
    for x in range(20, 42):
        v.pose(x, 4, 4 + 0, v.nom_de(x, 4, 4) or BL)
    for x in (19, 42):
        for k in range(3):
            v.pose(x, 1 + k, 7 - k, "stone_brick_stairs[facing=north]")
            for y in range(1, 1 + k):
                v.pose(x, y, 7 - k, BET)
    v.pose(30, 8, z0 + 1, "d:horloge_gare[facing=south]"), v.pose(22, 3, z0 + 1, "d:bouee_sauvetage[facing=south]") if v.libre(22, 3, z0 + 1) else None
    v.pose(45, 3, 24, "d:bouee_sauvetage[facing=west]")
    for x, z in ((20, 26), (24, 26), (28, 26), (36, 26)):
        v.meuble(x, 1, z, "transat", "north")
    # ---- aile des vestiaires à l'ouest (plan en lettres)
    b = Bat(v, "panneaux", 3, 4, mur=BL, cadre="blue_concrete", bas=BET, dedans="d:carrelage_vert/d:enduit_blanc", cloison="d:carrelage_vert/d:enduit_blanc", carrele=CB, sol=CB, porte="birch_door", porte_int="d:porte_sanitaires", hbas=2, double=True)
    leg = dict(LEGENDE, **{"v": "casiers_ecole|casiers_ecole_ouverts", "V": "l:t1_vestiaire", "n": "siege_gare", "R": "comptoir_accueil>s", "1": "l:t2_sac_sport", "2": "l:t5_kit_decontamination", "3": "l:t4_sac_infirmier", "4": "l:t5_caisse_nrbc", "5": "l:t6_fut_biologique"})
    t = Toile(11, 28).cadre()
    t.mur(1, 9, 9, 9).mur(1, 18, 9, 18)
    t.colle(1, 1, "U|U|U|U|.\n.........\n.........\nvv.nn..vv\n.........\nvV.nn..v1\n.........\n.........").colle(1, 10, "U|U|U|U|.\n.........\nvv.nn..vv\n.........\nvv.nn.2v.\n.........\n.........\nt.t.l.l.3").colle(1, 19, "f.......p\n.........\n.........\n..RRRR..k\n...c.....\nn........\nn.......y\nn........".replace("f.......p", "f......p."))
    t.met("d", (10, 5), (10, 14), (4, 9), (4, 18)).met("_", (10, 21), (10, 22)).met("D", (4, 27), (5, 27)).met("O", (2, 27), (7, 27), (8, 27)).met("h", (0, 3), (0, 4), (0, 12), (0, 13)).met("O", (0, 21), (0, 22), (0, 24))
    n = b.etage(t.texte(), 0, 4, leg, casse=.15, plafond="smooth_stone")
    X, Z = b.ox, b.oz
    # l'aile s'appuie sur la grande salle : on rouvre les passages dans son mur ouest
    for z in (5, 14, 21, 22):
        for y in (1, 2):
            v.pose(x0, y, Z + z, "air") if v.nom_de(X + 10, y, Z + z).find("porte") >= 0 or z > 20 else None
            v.pose(x0 + 1, y, Z + z, "air") if v.lire(x0 + 1, y, Z + z) > 1 and v.nom_de(x0 + 1, y, Z + z).endswith(("blanc", "vert")) else None
    for x in range(X - 1, x0):
        for z in range(Z - 1, Z + 29):
            if v.dedans(x, 6, z):
                bord = x == X - 1 or z in (Z - 1, Z + 28)
                v.pose(x, 6, z, "gravel" if not bord else "blue_concrete"), v.pose(x, 5, z, "smooth_stone" if not bord else BL)
                if bord:
                    v.pose(x, 7, z, "smooth_stone_slab[type=bottom]")
    for x in range(X + 2, X + 9):
        for z in (Z + 29, Z + 30):
            v.pose(x, 4, z, "polished_deepslate_slab[type=top]"), v.pose(x, 0, z, CLAIR)
    b.fondations(n)
    b.lampes([(4, 4), (4, 14), (4, 23)], 4)
    # sortie de secours au nord-est, butin de la salle
    v.porte(x1, 1, 7, "acacia_door", "east"), v.entree(x1 + 2, 7, "east", principale=False), v.pose(x1 + 1, 0, 7, CLAIR), v.pose(x1 + 1, 1, 7, "air"), v.pose(x1 + 1, 2, 7, "air")
    for x, y, z, n_, f in ((44, 1, 29, "t5_caisse_nrbc", "north"), (34, 1, 29, "t4_paquetage", "north"), (16, 1, 9, "t5_bidons_eau_onu", "south"), (39, -5, 14, "t6_caisse_scellee", "south"), (21, -2, 20, "t4_sac_a_dos", "north"), (40, 7, 17, "t5_poste_observation", "west"),
                          (36, 4, 5, "t4_cantine", "south"), (24, 3, 6, "t5_caisse_transmissions", "south"), (16, 1, 28, "t6_fut_biologique", "north")):
        v.conteneur(x, y, z, n_, f)
    for x, z in ((20, 9), (30, 9), (40, 25), (22, 24)):
        v.pose(x, H - 1, z, "d:lampe_suspendue[taille=grand]") if v.lire(x, H, z) > 1 else None
    # verrière et toit tombés au sud, sur les transats
    d = o.get("degats", 2)
    if d:
        trou_toit(v, 30, 26, 2.4 + d * .7)
    v.usure(x0, 1, z0, x1, H, z1, BL, "d:enduit_blanc_use", .06)
    machines(v, x0, 1, z0, x1, H + 1, z1)
    for x in (20, 25, 30, 35, 40):                                    # le milieu du bassin : lumière douce sans lampe, rien ne pend au-dessus de l'eau
        for z in (14, 19):
            if v.libre(x, 0, z):
                v.pose(x, 0, z, "minecraft:light[level=12,waterlogged=false]")
    eclairer(v, haute=None, assez=4)
    butin(v, (4, 6), 24)
    moins_t6(v, 1)


@batiment("radio_supermarche", "commerce", (46, 13, 38), niveau=4, zones=("radio",), cave=3, unique=True, note="supermarché devenu centre de distribution des secours : rayons, caisses, boucherie, réserve et quai ; un angle du toit est tombé")
def radio_supermarche(v, alea, o):
    b = Bat(v, "bardage", 3, 3, mur="light_gray_concrete", cadre=SOMBRE, bas=BET, dedans="d:lambris_blanc/d:enduit_blanc", cloison="d:lambris_blanc/d:enduit_blanc", sol="d:carrelage_damier", carrele="d:carrelage_blanc", porte="birch_door",
            porte_int="d:porte_atelier", porte_ser="d:porte_chambre_froide", dalle="polished_deepslate_slab")
    leg = dict(LEGENDE, **{
        "r": "rayon_magasin_vide|rayon_magasin_vide|rayon_magasin", "Y": "rayon_magasin_tombe", "W": "caisse_supermarche>e", "v": "vitrine_refrigeree", "q": "chariot_courses", "C": "comptoir_caisse", "J": "l:t1_caddie_renverse", "1": "l:t5_aide_humanitaire",
        "2": "l:t5_palette_largage", "3": "l:t5_bidons_eau_onu", "4": "l:t4_rations", "5": "l:t5_cantine_onu", "6": "l:t4_caisse_conserves", "7": "l:t5_caisse_medicale_onu", "8": "l:t1_palette_cartons", "9": "l:t2_congelateur_coffre", "0": "l:t4_caisse_radio",
        "X": "etagere_conserves" if "heraliz_decors:etagere_conserves" in B.DEFS else "etagere_archives", "S": "l:t4_sacs_sable", "A": "portant_vetements", "N": "mannequin", "Q": "l:t1_presentoir_journaux", "Z": "l:t6_coffre_mural", "M": "l:t1_frigo_boissons"})
    leg["C"] = "=d:comptoir_caisse"
    t = Toile(40, 30).cadre()
    t.mur(1, 9, 38, 9).mur(11, 1, 11, 9).mur(27, 1, 27, 9)
    # arrière : chambre froide, réserve, bureau et vestiaire
    t.colle(1, 1, "9..9..9..9\n..........\n..........\nX.X.X..X.X\n..........\n..........\n8........6\n..........".replace("9..9..9..9", "99.99..99.").replace("X.X.X..X.X", "XX.XX..XX.").replace("8........6", "88.......6"))
    t.colle(12, 1, "XXXX.XXXX.XXXX.\n...............\n...............\n.XX.XX.....88..\n...............\n1..............\n1....22....6..4\n...............".replace("1..............\n1....22", "11.............\n.....22"))
    t.colle(28, 1, "k.K.bb..vV\n.....c...v\n..........\n.........n\nZ........n\n..........\n0...EE....\n..........".replace("..vV", "..mm").replace(".....c...v", ".....c...."))
    t.met("d", (8, 9), (31, 9)).met("_", (18, 9), (19, 9), (20, 9)).met("e", (11, 4)).met("d", (27, 5)).met("G", (15, 0), (16, 0), (17, 0), (18, 0))
    # surface de vente
    t.colle(1, 10, "\n".join([
        "vvvvvv......................................"[:38], "......................................", "..rrrrrrrr...rrrrrrrr..Y....rrrrr.....", ".......................Y..............", "..rrrrrrrr...rrrrrrrr.......rrrrr..11.",
        "......................................", "..rrrrrrrr...rrrr..Y...rr...rrrrr..3..", "...................Y..................", "..rrrrrrrr...rrrrrrrr...............5.", "......................................",
        "...A...AA....q......................4.".replace("...A...AA", "...AA..AA"), "......................................", "......W...W...W...W...W..........7....", "......W...W...W...W...W................", "...q......J................SS.........",
        "Q......................................", "M.p...qqq.......................qq.p...", "......................................", "......................................"])[: 39 * 19 - 1].replace("\n......W...W...W...W...W................\n", "\n......W...W...W...W...W...............\n")
        .replace("Q......................................", "Q.....................................").replace("M.p...qqq.......................qq.p...", "M.p...qqq......................qq.p..."))
    for x in range(2, 38):
        if x % 6 and x not in (18, 19, 20, 21):
            t.met("O", (x, 29))
    t.met("B", (19, 29), (20, 29)).met("O", *[(39, z) for z in (13, 14, 16, 17, 20, 21, 24, 25)]).met("D", (0, 26))
    n = b.etage(t.texte(), 0, 5, leg, casse=.22, planches=.10, retrait=False, sols=[(1, 1, 10, 8, "d:carrelage_blanc", "d:carrelage_blanc"), (12, 1, 26, 8, CLAIR, BET), (28, 1, 37, 8, "d:linoleum_gris")])
    X, Z = b.ox, b.oz
    tout, bord = b.emprise(n), couronne(b.emprise(n))
    for x, z in tout:
        v.pose(x, 6, z, "d:plafond_dalles" if (x, z) not in bord and z > Z + 9 else SOMBRE if (x, z) in bord else BET)
        v.pose(x, 7, z, "gravel" if (x, z) not in bord else "d:panneau_polaire_rouge" if z == Z + 30 else SOMBRE)
        if (x, z) in bord:
            v.pose(x, 8, z, "d:panneau_polaire_rouge" if z == Z + 30 else "polished_deepslate_slab[type=bottom]")
    for x in range(X - 1, X + 41):                                   # auvent sur la rue, poteaux fins
        for z in (Z + 31, Z + 32, Z + 33):
            v.pose(x, 5, z, "polished_deepslate_slab[type=top]")
            v.pose(x, 0, z, CLAIR)
    for x in range(X + 1, X + 40, 7):
        v.boite(x, 1, Z + 33, x, 4, Z + 33, "polished_deepslate_wall")
    for x in range(X + 14, X + 20):                                  # quai de livraison derrière
        for z in (Z - 2, Z - 3):
            v.pose(x, 0, z, CLAIR), v.pose(x, 5, z, "polished_deepslate_slab[type=top]")
    for x, z in ((X + 8, Z + 14), (X + 22, Z + 14), (X + 30, Z + 20)):
        for a, c, p in ((0, 0, "no"), (1, 0, "ne"), (0, 1, "so"), (1, 1, "se")):
            v.pose(x + a, 8, z + c, "d:grand_groupe_ventilation[partie=%s]" % p)
    for x in range(X + 4, X + 38, 8):
        for z in (Z + 12, Z + 17, Z + 24):
            if v.libre(x, 5, z):
                v.meuble(x, 5, z, "neon_plafonnier" if alea.random() > .55 else "neon_plafonnier_eteint" if alea.random() > .4 else "neon_decroche", "east")
    b.lampes([(5, 4), (18, 4), (32, 4)], 5)
    b.user(1, 5, .05, "light_gray_concrete", "light_gray_wool")
    b.fondations(n)
    d = o.get("degats", 2)
    if d:
        toit_effondre(v, X + 26, Z + 11, X + 37, Z + 11 + 3 + d * 2, vers="west") if False else trou_toit(v, X + 33, Z + 15, 2.4 + d * .7)
    eclairer(v)
    butin(v, (4, 6), 30)
    moins_t6(v, 1)
