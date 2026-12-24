"""Carrière : concasseur et ses tapis, bureaux et carothèque, poudrière. Casse auto : bureau et magasin de pièces, presse, râteliers d'épaves, grue à griffe."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _industrie import *  # noqa: F401,F403,E402
from _degats import tas, trou_toit  # noqa: E402

BET, SOMBRE, CLAIR, BLANC, BLEU, JAUNE = "d:beton_banche", "polished_deepslate", "d:beton_piste", "d:enduit_blanc", "d:beton_peint_bleu", "yellow_terracotta"


def cone(v, cx, cz, r, h, e, fond_="stone"):
    """Tas conique de granulat."""
    for y in range(1, h + 1):
        for x, z in rond(cx, cz, r * (1 - (y - 1) / h) + .2):
            if v.dedans(x, y, z) and (v.lire(x, y, z) < 2):
                v.pose(x, y, z, e if y > 1 else e)
    for x, z in rond(cx, cz, r + .2):
        if v.dedans(x, 0, z) and v.lire(x, 0, z) == 0:
            v.pose(x, 0, z, fond_)


def convoyeur(v, x0, y0, z0, x1, y1, z1, couvert=False):
    """Transporteur à bande : poutre en treillis, bande, garde-corps ; droit selon x ou z, pente douce. On marche sur la bande."""
    ax = "x" if x0 != x1 else "z"
    n = abs(x1 - x0) if ax == "x" else abs(z1 - z0)
    s = 1 if (x1 - x0 if ax == "x" else z1 - z0) > 0 else -1
    prec = None
    for i in range(n + 1):
        h2 = y0 * 2 + int(round((y1 - y0) * 2 * i / n))               # en demi-blocs
        y, demi = h2 // 2, h2 % 2
        a, b = (x0 + s * i, z0) if ax == "x" else (x0, z0 + s * i)
        v.pose(a, y, b, "polished_deepslate_slab[type=%s]" % ("bottom" if demi else "bottom") if demi else "polished_deepslate_slab[type=top]") if False else None
        v.pose(a, y if demi else y - 1, b, "polished_deepslate_slab[type=%s]" % ("bottom" if demi else "top"))
        for k in (-1, 1):
            q = (a, b + k) if ax == "x" else (a + k, b)
            yy = y if demi else y - 1
            if v.libre(q[0], yy, q[1]):
                v.pose(q[0], yy, q[1], TREILLIS)
        if i % 7 == 3 and y > 3:
            for q in range(1, (y if demi else y - 1)):
                for k in (-1, 1):
                    c = (a, b + k) if ax == "x" else (a + k, b)
                    if v.libre(c[0], q, c[1]):
                        v.pose(c[0], q, c[1], TREILLIS)
    return


@batiment("carriere_concasseur", "industrie", (52, 27, 34), niveau=2, zones=("carriere",), cave=3, unique=True, note="concasseur de carrière : trémie au bout de la rampe des camions, tour de criblage à trois niveaux, trois tapis et leurs tas")
def carriere_concasseur(v, alea, o):
    # ---- rampe des camions au nord, de l'est vers la trémie : 5 de large, monte de 8
    for x in range(14, 38):
        h2 = max(0, min(16, int((37 - x) * 16 / 20)))
        y, demi = h2 // 2, h2 % 2
        for z in range(2, 9):
            bord = z in (2, 8)
            for q in range(-2, y + 1):
                v.pose(x, q, z, BET if bord or q < y else "gravel")
            if demi and not bord:
                v.pose(x, y + 1, z, "d:beton_banche_dalle[type=bottom]")
            elif bord and y > 0:
                v.pose(x, y + 1, z, "d:beton_banche_mur")
    # ---- bloc du concasseur : trémie en haut (7 x 7), salle des mâchoires dessous
    for x in range(5, 14):
        for z in range(1, 12):
            bord = x in (5, 13) or z in (1, 11)
            for y in range(-2, 9):
                v.pose(x, y, z, BET if bord or y <= 0 else "air")
    for x, z in rect(5, 1, 13, 11):                                   # plancher du haut et trémie en entonnoir
        v.pose(x, 8, z, BET)
    for k, r in enumerate((3, 2, 1)):
        for x, z in rect(9 - r, 5 - r, 9 + r, 5 + r):
            v.pose(x, 8 - k, z, "air")
            if (x, z) in couronne(rect(9 - r, 5 - r, 9 + r, 5 + r)):
                v.pose(x, 7 - k, z, "d:panneau_carlingue_use")
    v.pose(9, 5, 5, "d:carlingue_grise"), v.boite(8, 1, 4, 10, 3, 6, "d:carlingue_grise"), v.pose(9, 4, 5, "d:carlingue_grise")
    for z in (3, 4, 5, 6, 7):
        v.pose(13, 8, z, BET), v.vide(13, 9, z, 13, 10, z)
    garde(v, rect(5, 1, 13, 11) - rect(6, 2, 12, 8), 8, sauf={(14, z) for z in range(2, 9)})
    v.vide(8, 1, 11, 9, 3, 11), v.pose(8, 4, 11, SOMBRE), v.pose(9, 4, 11, SOMBRE), v.entree(8, 12)
    v.meuble(6, 1, 2, "armoire_electrique", "south"), v.meuble(6, 1, 9, "vanne_volant", "east"), v.conteneur(12, 1, 9, "t3_caisse_securite_civile" if False else "t2_caisse_outils", "west"), v.meuble(12, 1, 2, "moteur_diesel", "west") if v.libre(12, 1, 3) and v.libre(12, 1, 2) else None
    v.pose(9, 1, 8, "gravel"), v.pose(9, 1, 9, "d:gravats[taille=grand]"), v.pose(7, 5, 2, "d:lampe_urgence")
    # ---- tour de criblage : ossature, trois planchers, bardage par pans, cabine en haut
    x0, x1, z0, z1 = 24, 33, 14, 23
    for x, z in rect(x0, z0, x1, z1):
        v.pose(x, 0, z, CLAIR), v.pose(x, -1, z, BET)
    bord = couronne(rect(x0, z0, x1, z1))
    for y in range(1, 19):
        for x, z in bord:
            coin = x in (x0, x1) and z in (z0, z1)
            plein = y >= 7 and not (y in (9, 10, 15, 16) and (x - x0) % 3 != 0 and (z - z0) % 3 != 0)
            v.pose(x, y, z, SOMBRE if coin or y in (6, 12, 18) else ("d:tole_grise" if plein else "glass_pane" if y > 6 and alea.random() > .2 else "air" if y > 6 else ""))
        for x, z in rect(x0 + 1, z0 + 1, x1 - 1, z1 - 1):
            v.pose(x, y, z, "d:tole_larmee" if y in (6, 12) else SOMBRE if y == 18 else "air" if y > 6 else "")
    for x, z in rect(x0, z0, x1, z1):
        v.pose(x, 19, z, "gravel" if (x, z) not in bord else "polished_deepslate_slab[type=bottom]")
    # escaliers : du sol à 6 (dehors, à l'ouest), puis cage à l'intérieur
    escalier_droit(v, x0 - 1, 1, z1, "north", 6, largeur=1)
    v.pose(x0 - 1, 6, z1 - 6, "d:tole_larmee"), v.pose(x0 - 1, 6, z1 - 7, "d:tole_larmee")
    for y in (7, 8):
        v.pose(x0, y, z1 - 6, "air")
        v.pose(x0 - 1, y, z1 - 6, "air"), v.pose(x0 - 1, y, z1 - 7, "air") if y == 8 else None
    garde(v, {(x0 - 1, z1 - 6), (x0 - 1, z1 - 7)}, 6, sauf={(x0, z1 - 6), (x0 - 1, z1 - 5)})
    v.pose(x0, 9, z1 - 6, SOMBRE)
    escalier_droit(v, x0 + 2, 7, z0 + 1, "east", 6, garde_=False)
    for i in range(6):
        v.pose(x0 + 2 + i, 12, z0 + 1, "air") if i >= 2 and i < 5 else None
        v.pose(x0 + 2 + i, 12, z0 + 2, "d:tole_larmee")
        if 2 <= i < 6:
            v.pose(x0 + 2 + i, 13, z0 + 2, "d:garde_corps[north=true]") if i < 5 else None
    v.pose(x0 + 7, 12, z0 + 1, "d:tole_larmee_escalier[facing=east]"), v.pose(x0 + 8, 12, z0 + 1, "d:tole_larmee")
    v.pose(x0 + 3, 13, z0 + 1, "d:garde_corps[east=true]") if False else None
    # cribles : caisses inclinées au niveau 6, moteurs ; cabine de commande au niveau 12
    for k in range(4):
        v.boite(x0 + 3, 7 + (3 - k) // 2, z0 + 4 + k, x0 + 7, 7 + (3 - k) // 2, z0 + 4 + k, "d:panneau_carlingue_use")
    v.meuble(x0 + 2, 7, z1 - 1, "moteur_diesel", "north"), v.conteneur(x0 + 7, 7, z1 - 1, "t3_extincteurs", "north"), v.conteneur(x0 + 8, 7, z0 + 5, "t2_servante", "west")
    for x in range(x0 + 1, x0 + 6):
        for y, e in ((13, BLANC), (14, "glass_pane"), (15, BLANC)):
            v.pose(x, y, z0 + 5, e)
    for z in range(z0 + 5, z1):
        for y, e in ((13, BLANC), (14, "glass_pane"), (15, BLANC)):
            v.pose(x0 + 5, y, z, e)
    v.porte(x0 + 5, 13, z0 + 7, "d:porte_atelier", "east"), v.pose(x0 + 5, 15, z0 + 7, BLANC)
    for x in range(x0 + 1, x0 + 6):
        for z in range(z0 + 5, z1):
            v.pose(x, 16, z, "smooth_stone") if v.lire(x, 16, z) < 2 or True else None
    v.meuble(x0 + 2, 13, z1 - 1, "pupitre_commande", "north"), v.meuble(x0 + 1, 13, z1 - 2, "chaise_bureau", "south"), v.conteneur(x0 + 1, 13, z0 + 6, "t4_poste_radio", "east"), v.conteneur(x0 + 4, 13, z1 - 1, "t3_valise_scientifique", "north")
    v.conteneur(x0 + 8, 13, z1 - 1, "t4_sac_a_dos", "north"), v.pose(x0 + 7, 17, z0 + 5, "d:lampe_suspendue[taille=moyen]"), v.pose(x0 + 5, 11, z0 + 6, "d:lampe_suspendue[taille=moyen]")
    # ---- tapis : du concasseur à la tour, puis de la tour vers trois tas
    convoyeur(v, 14, 2, 10, 14, 2, 10) if False else None
    for i in range(12):                                               # tapis principal couvert : de la salle des mâchoires (y 1) au criblage (y 7)
        pass
    convoyeur(v, 10, 2, 18, 23, 10, 18), v.vide(24, 10, 18, 24, 11, 18)
    for z in range(12, 18):
        v.pose(9, 1, z, "polished_deepslate_slab[type=top]") if False else v.pose(9, 1, z, "polished_deepslate_slab[type=bottom]")
    v.pose(9, 1, 18, "polished_deepslate_slab[type=bottom]"), v.pose(8, 1, 18, TREILLIS) if v.libre(8, 1, 18) else None
    convoyeur(v, 34, 11, 18, 44, 15, 18), convoyeur(v, 28, 11, 24, 28, 13, 28), v.vide(28, 10, 23, 28, 12, 23), v.vide(33, 10, 18, 33, 12, 18)
    cone(v, 45, 18, 6, 11, "gravel"), cone(v, 28, 29, 4.2, 8, "sand" if False else "gravel"), cone(v, 45, 7, 4.6, 6, "cobblestone")
    convoyeur(v, 34, 8, 16, 43, 8, 16) if False else None
    # au sol : engin, blocs, butin
    for x, z, n, f in ((16, 27, "=d:tas_fer[taille=grand]", "south"), (18, 23, "l:t2_brouette", "south"), (40, 27, "l:t4_caisse_explosifs", "west"), (14, 24, "l:t4_bobine_cable", "south"), (38, 4, "=u:panneau_radiation", "south") if False else (39, 4, "l:t2_jerrican" if "t2_jerrican" in CONT else "l:t1_jerricans", "south"),
                       (20, 30, "=d:touret_cable" if False else "touret_cable", "south")):
        if v.libre(x, 1, z):
            v.pose(x, 0, z, "gravel") if v.lire(x, 0, z) == 0 else None
            objet(v, x, 1, z, n, f)
    v.conteneur(11, 9, 10, "t4_paquetage", "north")
    v.entree(x0 - 1, z1 + 1), v.entree(38, 5, "east", principale=False)
    machines(v, 0, 1, 0, v.l - 1, v.h - 1, v.p - 1)


@batiment("carriere_bureau", "industrie", (28, 12, 18), niveau=2, zones=("carriere",), cave=3, unique=True, note="bureaux de la carrière : pesée, vestiaire des mineurs, bureau du géomètre, carothèque (échantillons en rayons)")
def carriere_bureau(v, alea, o):
    b = Bat(v, "brique", 3, 3, mur="d:enduit_gris", cadre="stone_bricks", bas=BET, dedans="d:beton_peint_vert/d:enduit_blanc", cloison="d:beton_peint_vert/d:enduit_blanc", sol="d:linoleum_vert", porte="spruce_door", porte_int="d:porte_atelier", dalle="deepslate_tile_slab")
    leg = dict(LEGENDE, **{"r": "rack_carottes", "E": "etagere_mine", "A": "etagere_archives", "Y": "etagere_archives_penchee", "1": "l:t3_valise_scientifique", "2": "l:t2_caisse_outils", "3": "l:t4_caisse_explosifs", "4": "l:t3_sac_secours", "5": "l:t2_malle", "6": "l:t3_extincteurs",
                            "u": "casier_mineur_suspendu", "N": "table_navigation", "T": "table_metal", "M": "l:t2_materiel_camping"})
    t = Toile(22, 12).cadre().mur(8, 1, 8, 10).mur(15, 1, 15, 10).mur(1, 6, 7, 6).mur(9, 6, 14, 6)
    t.colle(1, 1, "bb.kK..\nc......\n.......\n....NN.\n.p...1.").colle(1, 7, "AA.YY..\n.......\n.......\nx.bb.k.".replace("x.bb.k.", "x......"))
    t.colle(9, 1, "uuuuu.\n......\n......\n.nn...\nV...V.").colle(9, 7, "R.....\nc...n.\n......\n.p..6.".replace("R.....\nc...n.", "bb..n.\n.c..n."))
    t.colle(16, 1, "rr.rr\n.....\n.....\n.....\nrr.rr\n.....\nEE.EE\n.....\n.z...\nx..34").met("d", (8, 4), (8, 8), (15, 4), (15, 8), (11, 6)).met("D", (12, 11)).met("O", (3, 0), (4, 0), (10, 11), (0, 9), (0, 3), (0, 4)).met("o", (2, 11), (5, 11), (21, 5), (21, 9), (18, 0))
    n = b.etage(t.texte(), 0, 4, leg, soub=1)
    X, Z = b.ox, b.oz
    tout = b.emprise(n)
    for x, z in tout:
        v.pose(x, 5, z, "d:plafond_dalles" if (x, z) not in couronne(tout) else "d:enduit_gris")
    toit_doux(v, X - 1, Z - 1, X + 22, Z + 12, 6, "deepslate_tile_slab", "deepslate_tiles", "x", 1, "d:enduit_gris", comble="")
    b.lampes([(4, 3), (4, 8), (11, 3), (12, 9), (18, 3), (18, 9)], 4)
    for x in range(X + 10, X + 15):
        for z in (Z + 13, Z + 14):
            v.pose(x, 0, z, CLAIR), v.pose(x, 4, z, "deepslate_tile_slab[type=top]")
    b.user(1, 4, .05, "d:enduit_gris", "d:beton_banche")
    b.fondations(n)
    if o.get("degats", 1):
        trou_toit(v, X + 18, Z + 8, 2.4)
    butin(v, (2, 4), 15)


@batiment("carriere_poudriere", "industrie", (17, 9, 17), niveau=4, zones=("carriere",), cave=4, unique=True, note="poudrière : casemate de béton sous sa butte de terre, porte lourde, caisses d'explosifs")
def carriere_poudriere(v, alea, o):
    c = 8
    for x in range(17):                                               # butte
        for z in range(15):
            d = max(abs(x - c) - 3, abs(z - 7) - 3)
            h = 6 - max(0, d) * 1.2 + .4 * math.sin(x * 1.3 + z)
            if z > 11 and abs(x - c) <= 3:
                continue
            for y in range(1, int(h) + 1):
                v.pose(x, y, z, "coarse_dirt" if y < int(h) else "grass_block")
    for x in range(c - 4, c + 5):
        for z in range(3, 13):
            bord = x in (c - 4, c + 4) or z in (3, 12)
            for y in range(-2, 6):
                if y == 5 and z == 12:
                    v.pose(x, y, z, SOMBRE)
                    continue
                v.pose(x, y, z, BET if bord or y in (0, 5) or y < 0 else "air")
    v.boite(c - 4, 1, 13, c - 4, 4, 14, BET), v.boite(c + 4, 1, 13, c + 4, 4, 14, BET)
    for x in range(c - 3, c + 4):
        for z in (13, 14, 15):
            v.pose(x, 0, z, CLAIR)
    v.vide(c - 1, 1, 12, c, 3, 12)
    for x, k in ((c - 1, "left"), (c, "right")):
        v.porte(x, 1, 12, "iron_door" if False else "spruce_door", "south", k), v.pose(x, 3, 12, SOMBRE)
    v.entree(c, 13)
    for x, z, n, f in ((c - 3, 4, "t4_caisse_explosifs", "south"), (c - 1, 4, "t4_caisse_explosifs", "south"), (c + 1, 4, "t5_caisse_mines", "south"), (c + 3, 4, "t4_caisse_claymore", "south"), (c - 3, 8, "t4_caisse_genie", "east"), (c + 3, 9, "t3_caisse_securite_civile", "west")):
        v.conteneur(x, 1, z, n, f)
    tente(v, c + 2, 1, 7, "caisses_militaires_renversees", "west")
    v.meuble(c - 3, 1, 10, "etagere_mine", "east"), v.pose(c, 4, 7, "d:lampe_urgence"), v.pose(c + 1, 1, 10, "d:papiers_au_sol[facing=south]")
    v.notes["sol"] = ""
    machines(v, 0, 2, 0, 16, 8, 16)


# ------------------------------------------------------------------------------------------------ casse auto
@batiment("casse_bureau", "commerce", (34, 12, 21), niveau=2, zones=("casse",), cave=3, unique=True, note="casse auto : comptoir, atelier avec fosse et pont, grand magasin de pièces en rayons, logement du ferrailleur")
def casse_bureau(v, alea, o):
    b = Bat(v, "tole", 3, 3, mur="d:tole_grise", cadre=SOMBRE, bas=BET, dedans="light_gray_concrete", cloison="light_gray_concrete", sol=CLAIR, porte="spruce_door", porte_int="d:porte_atelier", dalle="polished_deepslate_slab")
    leg = dict(LEGENDE, **{"A": "etagere_garage", "Y": "etagere_garage_penchee", "Z": "etagere_garage_tombee", "X": "etabli_outils", "1": "l:t2_servante", "2": "l:t1_pneus", "3": "l:t2_caisse_outils", "4": "l:t3_sac_carabine", "5": "l:t1_jerricans", "6": "l:t1_etagere_garage", "7": "l:t4_caisse_genie",
                            "8": "l:t2_malle", "9": "l:t3_armoire_fusils", "L": "lit_simple", "u": "cuisine_meuble_bas", "J": "chaise_bois_renversee", "M": "moteur_diesel", "r": "=d:pneu"})
    t = Toile(28, 15).cadre().mur(13, 1, 13, 13).mur(20, 1, 20, 13).mur(21, 7, 26, 7).mur(14, 7, 19, 7)
    # magasin de pièces à l'ouest : rangées, une allée centrale
    t.colle(1, 1, """
AAAA.AA.AAAA
............
............
AAAA.AA.YYYY
............
............
AAAA....AAAA
......ZZ....
......ZZ....
AAAA....AA..
............
.x..........
2..........7""")
    t.colle(14, 1, "bb.kK.\nc.....\n......\n......\n.p...8\n......").colle(14, 8, "......\nRRRR..\n......\n......\nn....g\nn.....")
    t.colle(21, 1, "uIqF..\n......\n.TT...\n.jJ...\n......\n.....9").colle(21, 8, "L..kV.\nL.....\n......\n....4.\nEE....\n......".replace("....4.", "4....."))
    t.met("d", (13, 4), (13, 10), (20, 4), (20, 10), (16, 7), (23, 7)).met("D", (17, 14), (26, 14) if False else (17, 14)).met("G", (5, 14), (6, 14), (7, 14), (8, 14)).met("o", (15, 14), (23, 14), (24, 14), (27, 3), (27, 10), (23, 0), (16, 0), (0, 4), (0, 9)).met("h", (4, 0), (9, 0))
    n = b.etage(t.texte(), 0, 4, leg, soub=1, sols=[(14, 1, 19, 6, "d:linoleum_gris", "d:lambris_blanc/d:enduit_blanc"), (14, 8, 19, 13, "d:linoleum_gris", "d:lambris_blanc/d:enduit_blanc"), (21, 1, 26, 6, "d:carrelage_damier", "d:enduit_blanc"), (21, 8, 26, 13, "d:parquet_sombre", "d:papier_peint_vert")])
    X, Z = b.ox, b.oz
    tout = b.emprise(n)
    for x, z in tout:
        v.pose(x, 5, z, "light_gray_concrete" if (x, z) not in couronne(tout) else SOMBRE)
    toit_doux(v, X - 1, Z - 1, X + 28, Z + 15, 6, "d:tole_grise_dalle", "d:tole_grise", "x", 1, "d:tole_grise", comble="")
    b.lampes([(3, 3), (10, 3), (3, 9), (10, 9), (17, 3), (17, 11), (23, 3), (24, 10)], 4)
    for x in range(X + 14, X + 20):                                   # auvent du comptoir, enseigne muette
        v.pose(x, 4, Z + 16, "polished_deepslate_slab[type=top]"), v.pose(x, 0, Z + 16, CLAIR)
    for x, k in ((X + 15, 0), (X + 18, 1)):
        v.pose(x, 1, Z + 16, "d:pneu") if k else v.pose(x, 1, Z + 16, "d:pile_pneus") if "heraliz_decors:pile_pneus" in B.DEFS else None
    b.user(1, 4, .05, "d:tole_grise", "pink_wool")
    b.fondations(n)
    if o.get("degats", 1):
        trou_toit(v, X + 4, Z + 9, 2.2)
    butin(v, (2, 4), 24)


@batiment("casse_presse", "industrie", (30, 21, 20), niveau=3, zones=("casse",), cave=3, unique=True, note="presse à voitures et grue à griffe : fosse, vérin, cubes de tôle empilés, cabine en hauteur")
def casse_presse(v, alea, o):
    fond(v, rect(1, 1, 28, 18), 3, BET, CLAIR)
    # presse : bâti jaune, chambre, vérins, un cube dedans
    for x in range(4, 15):
        for z in range(4, 11):
            bord = z in (4, 10) or x == 4
            for y in range(1, 6):
                v.pose(x, y, z, (JAUNE if y < 5 else SOMBRE) if bord else "air")
    for z in range(5, 10):
        for y in range(1, 5):
            v.pose(8, y, z, "d:carlingue_grise")                      # plateau poussoir
        v.pose(4, 5, z, SOMBRE)
    for z in (6, 8):
        for x in range(5, 8):
            v.pose(x, 2, z, "d:panneau_polaire_gris")
    v.boite(11, 1, 6, 13, 2, 8, "d:panneau_carlingue_use")
    for x in range(9, 15, 2):
        for z in (4, 10):
            v.pose(x, 6, z, "d:garde_corps[%s=true]" % ("north" if z == 10 else "south"))
    # groupe hydraulique
    v.boite(1, 1, 5, 2, 2, 9, "d:carlingue_grise"), v.meuble(1, 1, 11, "moteur_diesel", "south"), v.conteneur(3, 1, 12, "t2_caisse_outils", "south")
    # cubes de tôle empilés
    for x, z, h in ((18, 4, 3), (20, 4, 2), (22, 4, 3), (18, 7, 2), (24, 5, 1), (26, 8, 2)):
        for y in range(h):
            v.boite(x, 1 + y * 2, z, x + 1, 2 + y * 2, z + 1, ("d:panneau_carlingue_use", "d:tole_grise", "d:carlingue_grise")[(x + y) % 3])
    # grue à griffe : fût, cabine, flèche, griffe qui tient une épave
    gx, gz = 16, 14
    for y in range(1, 13):
        for a, b in ((0, 0), (1, 0), (0, 1), (1, 1)):
            v.pose(gx + a, y, gz + b, TREILLIS)
    for x, z in rect(gx - 1, gz - 1, gx + 2, gz + 2):
        v.pose(x, 0, z, SOMBRE)
    cab = rect(gx - 1, gz - 1, gx + 3, gz + 2)
    for x, z in cab:
        v.pose(x, 13, z, "d:tole_larmee"), v.pose(x, 17, z, SOMBRE)
        for y in (14, 15, 16):
            v.pose(x, y, z, "air" if (x, z) not in couronne(cab) else JAUNE if y == 14 or (x in (gx - 1, gx + 3) and z in (gz - 1, gz + 2)) else "glass_pane")
    for y in range(1, 13):
        v.pose(gx - 1, y, gz, "d:echelle_jaune[facing=west]")
    v.pose(gx - 2, 13, gz, "d:tole_larmee"), v.pose(gx - 2, 13, gz + 1, "d:tole_larmee"), v.pose(gx - 2, 13, gz - 1, "d:tole_larmee")
    for y in (13,):
        v.pose(gx - 1, 13, gz, "d:tole_larmee")
    for y in range(1, 14):
        v.pose(gx - 2, y, gz, "d:echelle_jaune[facing=west]") if False else None
    v.pose(gx - 2, 13, gz, "d:echelle_jaune[facing=west]") if False else None
    for y in range(1, 13):                                            # l'échelle monte le long de la face ouest, puis passe par le palier
        v.pose(gx - 1, y, gz, "d:echelle_jaune[facing=west]")
    v.pose(gx - 1, 13, gz, "d:echelle_jaune[facing=west]")
    v.vide(gx - 1, 14, gz, gx - 1, 15, gz)
    garde(v, {(gx - 2, 0)}, 0) if False else None
    for k in range(13):                                               # flèche vers l'est, un peu montante
        v.pose(gx + 4 + k, 16 + k // 4, gz, TREILLIS) if v.dedans(gx + 4 + k, 16 + k // 4, gz) else None
        if k % 4 == 3 and v.dedans(gx + 4 + k, 17 + k // 4, gz):
            v.pose(gx + 4 + k, 17 + k // 4, gz, TREILLIS)
    for y in range(9, 18):
        v.pose(gx + 11, y, gz, "chain") if v.libre(gx + 11, y, gz) else None
    for a, b in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
        v.pose(gx + 11 + a, 8, gz + b, SOMBRE)
    v.meuble(gx + 1, 14, gz, "chaise_bureau", "east") if v.lire(gx + 1, 14, gz) == 1 else None
    v.conteneur(gx + 2, 14, gz + 1, "t4_sac_a_dos", "west"), v.conteneur(gx, 14, gz + 1, "t3_sac_carabine", "north")
    for x, z, n, f in ((21, 15, "=u:epave_rouge", "south"), (6, 14, "=u:epave_brulee", "south"), (26, 13, "l:t2_bidons" if "t2_bidons" in CONT else "l:t1_jerricans", "west"), (11, 13, "=d:tas_fer[taille=grand]", "south"), (24, 11, "l:t3_extincteurs", "south")):
        try:
            objet(v, x, 1, z, n, f)
        except B.BlocInconnu:
            pass
    v.entree(12, 19), v.entree(0, 13, "west", principale=False)
    machines(v, 0, 1, 0, v.l - 1, v.h - 1, v.p - 1)


@batiment("casse_ratelier", "industrie", (22, 13, 9), niveau=2, zones=("casse",), cave=3, note="râtelier d'épaves : trois étages de carcasses sur des poutres, on grimpe entre elles")
def casse_ratelier(v, alea, o):
    ep = ("u:epave_rouge", "u:epave_bleue", "u:epave_brulee", "u:epave_retournee")
    for x in (1, 10, 19):
        for z in (2, 6):
            v.boite(x, 1, z, x, 9, z, SOMBRE), v.boite(x, -2, z, x, 0, z, BET)
        for y in (4, 8):
            v.boite(x, y, 1, x, y, 7, SOMBRE)
    for y in (4, 8):
        for z in (2, 6):
            for x in range(1, 20):
                v.pose(x, y, z, SOMBRE)
        for z in (3, 5):
            for x in range(1, 20):
                if alea.random() < .9:
                    v.pose(x, y, z, "polished_deepslate_slab[type=top]")
        for x in range(1, 20):
            v.pose(x, y, 4, "d:tole_larmee_dalle[type=top]")
    k = int(alea.integers(4))
    for y in (1, 5, 9):
        for x in (4, 7, 13, 16):
            if alea.random() < .86:
                e = B.decouper(ep[k % 4])[0]
                v.pose(x + (k % 2 if y > 1 else 0), y, 4 if y > 1 else 4, avec(ep[k % 4], facing=("north", "south")[k % 2])) if e in B.DEFS else None
            k += 1
    for q in range(1, 9):                                             # échelle au milieu de la façade, un palier par étage
        v.pose(10, q, 8, "d:echelle_jaune[facing=south]"), v.pose(10, q, 7, SOMBRE)
    for y in (4, 8):
        for z in (7, 8):
            v.pose(11, y, z, "d:tole_larmee")
        for z in (3, 5):
            v.pose(11, y, z, "d:tole_larmee_dalle[type=top]")
        for q in (y + 1, y + 2):
            for z in (6, 7, 8):
                v.pose(11, q, z, "air") if v.lire(11, q, z) > 1 else None
        v.pose(11, y, 6, SOMBRE)
    v.conteneur(2, 5, 4, "t3_sac_a_dos_chasse" if "t3_sac_a_dos_chasse" in CONT else "t3_sac_carabine", "east"), v.conteneur(11, 1, 4, "t1_pneus", "south"), v.conteneur(2, 9, 4, "t2_caisse_outils", "east")
    v.notes["sol"] = ""
    v.entree(12, 8), v.entree(21, 4, "east", principale=False)
    machines(v, 0, 1, 0, v.l - 1, v.h - 1, v.p - 1)
