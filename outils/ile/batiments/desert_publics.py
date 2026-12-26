"""Bâtiments publics du désert : grande tour de guet, dispensaire, école, grenier à cellules voûtées."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import _desert as D  # noqa: E402
from _desert import BLANC, BRIQUE, JARRE, JARRE_M, JARRE_P, LAMPE, SABLE, Etage  # noqa: E402
from _degats import incendie, mur_ouvert, trou_toit  # noqa: E402
from _desert import batiment  # noqa: E402

Z = ("mirage",)
PS, DAL = "d:pierre_sable", "d:pierre_sable_dalle[type=bottom]"


# ======================================================================================================================= grande tour de guet
@batiment("desert_tour_guet", "desert", (17, 40, 19), niveau=3, mini=10, zones=Z, cave=5, variantes=1, unique=True, note="grande tour de guet de 36 blocs : base talutée, six niveaux, escalier dans l'épaisseur, plate-forme à mâchicoulis, feu de signal")
def desert_tour_guet(v, alea, o):
    m = BRIQUE
    X0, Z0 = 2, 2
    # fût de 13 x 13, qui se resserre à 11 x 11 au-dessus du quatrième niveau
    def fut(y0, y1, r):
        v.boite(8 - r, y0, 8 - r, 8 + r, y1, 8 + r, m.mur)
        v.vide(8 - r + 1, y0, 8 - r + 1, 8 + r - 1, y1, 8 + r - 1)
    v.boite(1, -5, 1, 15, 1, 15, PS)
    for k in range(1, 16):                                            # talus de pierre
        for x, z, f in ((k, 1, "south"), (k, 15, "north"), (1, k, "east"), (15, k, "west")):
            v.pose(x, 1, z, "d:pierre_sable_escalier[facing=%s,half=bottom]" % f)
    fut(2, 19, 6); fut(20, 31, 5)
    v.boite(2, 1, 2, 14, 3, 14, PS); v.vide(3, 1, 3, 13, 3, 13)
    v.boite(3, 0, 3, 13, 0, 13, "d:dallage_sable")
    niv = (5, 10, 15, 20, 26)
    for y in niv:
        r = 5 if y < 20 else 4
        v.boite(8 - r, y, 8 - r, 8 + r, y, 8 + r, "d:bois_palmier")
        R = 6 if y < 20 else 5
        v.murs(8 - R, y, 8 - R, 8 + R, y, 8 + R, "d:pierre_sable_frise")
    v.murs(2, 19, 2, 14, 19, 14, PS)
    for k in range(2, 15):                                            # ressaut couvert de dalles
        for x, z in ((k, 2), (k, 14), (2, k), (14, k)):
            v.pose(x, 20, z, DAL)
    # escaliers : une volée par niveau, contre un mur différent à chaque fois
    v.volee(3, 1, 11, "north", 5, m.esc, sous=PS)                     # ouest
    v.volee(5, 6, 3, "east", 5, "d:bois_palmier_escalier", sous="d:bois_palmier")          # nord
    v.volee(13, 11, 5, "south", 5, "d:bois_palmier_escalier", sous="d:bois_palmier")       # est
    v.volee(11, 16, 12, "west", 5, "d:bois_palmier_escalier", sous="d:bois_palmier")       # sud
    v.volee(4, 21, 11, "north", 6, "d:bois_palmier_escalier", sous="d:bois_palmier")       # ouest
    v.volee(6, 27, 4, "east", 5, "d:bois_palmier_escalier", sous="d:bois_palmier")         # nord
    # plate-forme débordante, mâchicoulis, créneaux, feu
    v.boite(2, 31, 2, 14, 31, 14, PS)
    v.boite(3, 31, 3, 13, 31, 13, "d:dallage_sable")
    v.vide(6, 31, 4, 9, 34, 4); v.volee(6, 27, 4, "east", 5, "d:bois_palmier_escalier", sous="d:bois_palmier")
    for k in range(3, 14, 2):
        for x, z, f in ((k, 2, "south"), (k, 14, "north"), (2, k, "east"), (14, k, "west")):
            v.pose(x, 30, z, "d:pierre_sable_escalier[facing=%s,half=top]" % f)
    l = [(x, 2) for x in range(2, 15)] + [(14, z) for z in range(3, 15)] + [(x, 14) for x in range(13, 1, -1)] + [(2, z) for z in range(13, 2, -1)]
    for i, (x, z) in enumerate(l):
        v.pose(x, 32, z, m.mur)
        if i % 3 != 2:
            v.pose(x, 33, z, m.mur); v.pose(x, 34, z, DAL)
    for x in (6, 10):
        for z in (7, 11):
            v.boite(x, 32, z, x, 35, z, "stripped_dark_oak_log")
    v.boite(5, 36, 6, 11, 36, 12, "d:palmes_sechees"); v.boite(6, 37, 7, 10, 37, 11, "d:palmes_sechees"); v.boite(7, 38, 8, 9, 38, 10, "d:bois_palmier_dalle[type=bottom]"); v.vide(6, 36, 7, 10, 36, 11)
    v.boite(8, 32, 9, 8, 32, 9, PS); v.pose(8, 33, 9, "campfire[lit=false]")
    # fenêtres, une rangée par niveau ; bouts de poutres sous chaque plancher
    for y, r in ((2, 6), (7, 6), (12, 6), (17, 6), (23, 5), (28, 5)):
        for d in (-3, 3) if y != 2 else (3,):
            for x, z, f in ((8 + d, 8 + r, "south"), (8 + d, 8 - r, "north"), (8 + r, 8 + d, "east"), (8 - r, 8 + d, "west")):
                ix, iz = {"south": (x, z - 1), "north": (x, z + 1), "east": (x - 1, z), "west": (x + 1, z)}[f]
                if v.libre(ix, y, iz) and v.libre(ix, y + 1, iz):
                    D.fenetre(v, x, y, z, f, "claustra" if y < 20 else "moucharabieh", 2)
    for y, r in ((4, 7), (9, 7), (14, 7), (25, 6)):
        for k in range(8 - r + 2, 8 + r - 1, 2):
            D.bout(v, k, y, 8 + r, "south"); D.bout(v, k, y, 8 - r, "north"); D.bout(v, 8 + r, y, k, "east"); D.bout(v, 8 - r, y, k, "west")
    # porte, perron
    v.vide(8, 1, 14, 8, 2, 15); v.porte(8, 1, 14, "d:porte_cloutee_sombre", "south"); D.arcade(v, 8, 1, 15, "x", "sable")
    for x in (7, 9):
        v.boite(x, 0, 15, x, 3, 15, PS)
    v.pose(8, 4, 15, "d:pierre_sable_frise"); v.boite(7, 5, 15, 9, 5, 15, DAL); v.boite(7, 4, 15, 9, 4, 15, "d:pierre_sable_frise")
    v.boite(7, 0, 16, 9, 0, 16, PS)
    # meubles
    f = [(1, [("c", 11, 4, "t2_tonneau", "south"), ("m", 9, 3, "etagere_archives_vide", "south"), ("b", 12, 12, "barrel[facing=up]"), ("m", 6, 12, "sacs_sable", "north"), ("c", 12, 8, "t3_boucliers", "west")]),
         (6, [("m", 5, 8, "lit_superpose_bois", "south"), ("m", 11, 7, "table_cuisine", "south"), ("c", 12, 12, "t4_cantine", "north"), ("m", 4, 12, "casier_militaire", "east")]),
         (11, [("m", 4, 4, "etagere_militaire", "south"), ("c", 3, 7, "t3_caisse_cartouches", "east"), ("m", 6, 10, "table_renversee", "south"), ("b", 4, 12, "d:jarre[taille=grand]")]),
         (16, [("m", 5, 4, "lit_defait", "south"), ("m", 9, 4, "ratelier_vide", "south"), ("c", 4, 9, "t3_sac_carabine", "east")]),
         (21, [("m", 7, 5, "table_tactique", "south"), ("c", 11, 6, "t4_poste_radio", "west"), ("m", 10, 11, "chaise_bois_renversee", "north")]),
         (27, [("m", 10, 9, "banquette_orientale", "west"), ("c", 11, 11, "t4_caisse_fumigenes", "north")])]
    for y, l in f:
        for q, x, z, n, *fa in l:
            if q == "m":
                v.meuble(x, y, z, n, fa[0])
            elif q == "c":
                v.conteneur(x, y, z, n, fa[0])
            elif v.libre(x, y, z):
                v.pose(x, y, z, n)
    for y in (4, 9, 14, 19, 25, 30):
        if v.libre(8, y, 8):
            v.pose(8, y, 8, "d:lanterne_orientale[pose=plafond]")
    v.conteneur(12, 32, 12, "t4_sac_eau", "north"); v.pose(4, 32, 12, "d:projecteur[facing=south,pose=sol]")
    D.user(v, 2, 4, 2, 14, 30, 14, m, .10)
    v.entree(8, 17)


# ======================================================================================================================= dispensaire
@batiment("desert_dispensaire", "public", (29, 11, 26), niveau=3, mini=21, zones=Z, cave=3, variantes=2, note="dispensaire : galerie d'attente, accueil, deux consultations, salle de six lits, pharmacie, garage de l'ambulance")
def desert_dispensaire(v, alea, o):
    m = BLANC
    v.boite(1, -3, 1, 27, -1, 20, PS)
    com = {"d": ("porte", "bamboo_door"), "D": ("porte", "d:porte_orientale_verte"), "K": ("fen", "claustra", 1, 2), "M": ("fen", "arc", 2, 1), "W": ("arc", "blanc"), "A": ("arc2", "blanc"), "V": ("vide", 2), "l": ("h", "c:neon_plafond[lit=true]"),
           "L": LAMPE, "P": ("bloc_mur", "d:enduit_blanc", 1, 3), "J": JARRE}
    Etage(v, 1, 1, 0, 4, """
####M####M####M##K##M##K###
#ab.%ab..ac...%=.6%7..%b.b#
#..c%..c......%..9%...%..o#
#.............d...%.8.%...#
#...l......l..%...%...%...#
#..c%..c......%.T.%q..%.rs#
#[(.%[(..[(..e%..*%..x%..u#
#%%%%%%%%%d%%%%%d%%%d%%%d%#
#.........................#
W....l........l......l....V
#.........................#
#%%d%%%%%d%%%%WW%%%%%%%%%%#
#1..2.%1...3.%....%.......#
#.....%......%....%.......#
#.4...%.4....%CC..%.......#
#.....%......%..h.%.......#
#y..z.%y..tt.%....%.......#
###M####MM####DD###HHHHH###
,,,,,,,,,,,,,,,,,,,~~~~~~~~
PAAPAAPAAPAAPAAPAAP~~~~~~~~
""", dict(com, **{
        "a": ("m", "lit_hopital", "south") if False else ("m", "table_chevet", "south"), "b": ("m", "pied_perfusion", "south"), "[": ("m", "table_chevet", "north"), "(": ("m", "pied_perfusion", "north"), "c": ("m", "moniteur_medical", "south"), "e": ("c", "t3_sac_secours", "west"), "=": ("c", "soins3_etagere_medicale", "south"), "T": ("c", "soins2_etagere_medicale_tombee", "south"), "*": ("c", "soins1_cartons_medicaux_eventres", "west"),
        "6": ("m", "armoire_pharmacie", "south"), "9": ("c", "soins2_loot_medical_3", "west"), "7": ("m", "paillasse_labo", "south"), "8": ("m", "tabouret_bar", "south"), "q": ("c", "soins1_loot_medical_1", "east"),
        "x": ("m", "refrigerateur", "west"), "o": ("m", "toilettes", "west"), "r": ("m", "lavabo_colonne", "north"), "s": ("m", "douche", "north"), "u": ("c", "t1_chariot_menage", "north"),
        "1": ("m", "armoire_pharmacie", "south"), "2": ("m", "lit_hopital", "south") if False else ("m", "pied_perfusion", "south"), "3": ("c", "t3_trousse_soins", "south"), "4": ("m", "bureau_travail", "south"), "y": ("m", "classeur_metal", "north"),
        "z": ("c", "t1_classeur_metal", "north"), "t": ("m", "chaise_bureau", "north"), "C": ("m", "comptoir_accueil", "south"), "h": ("m", "chaise_bureau_renversee", "south"), "H": ("bloc_mur", "d:tole_blanche", 4, 4),
    }), mur=m.mur, sols=("white_wool", "d:dallage_sable"), dehors="d:dallage_sable", plafond="d:enduit_blanc", teinte="blanc")
    for x, z in ((3, 4), (7, 4), (11, 4), (7, 8) if False else (3, 7), (11, 7)):         # lits de la salle commune
        v.meuble(x, 1, z, "lit_hopital", "south" if z < 6 else "north") if v.libre(x, 1, z) else None
    v.meuble(4, 1, 14, "paravent_hopital", "south"); v.meuble(12, 1, 16, "lit_hopital_renverse", "south") if v.libre(12, 1, 16) else None
    v.boite(20, 1, 13, 26, 4, 17, "air"); v.vide(20, 1, 18, 24, 3, 18); v.boite(20, 0, 13, 26, 0, 17, "d:beton_piste")
    v.conteneur(26, 1, 13, "t3_brancard", "west"); v.conteneur(20, 1, 13, "t1_etagere_garage", "south"); v.meuble(26, 1, 17, "fauteuil_roulant_renverse", "west")
    for x in (3, 13, 22):
        v.meuble(x, 1, 9, "banc_eglise", "south") if v.libre(x, 1, 9) and v.libre(x + 1, 1, 9) else None
    v.meuble(12, 1, 11, "fauteuil_roulant", "north") if v.libre(12, 1, 11) else None
    v.pose(18, 1, 9, "d:jonchee[taille=grand]")
    v.meuble(23, 1, 13, "etagere_medicale", "south"); v.meuble(20, 1, 15, "cartons_medicaux_eventres", "east"); v.meuble(21, 1, 17, "chariot_linge", "north")
    v.meuble(14, 1, 17, "banc_eglise", "north") if v.libre(14, 1, 17) and v.libre(15, 1, 17) and v.libre(14, 1, 18) else None
    # toit, galerie d'entrée, croix blanche sur fond vert
    v.boite(1, 6, 1, 27, 6, 18, m.mur); v.boite(1, 5, 19, 19, 5, 20, m.mur)
    D.parapet(v, 1, 1, 27, 18, 7, m, "chaperon")
    v.boite(1, 6, 20, 19, 6, 20, m.dalle + "[type=bottom]"); v.boite(1, 6, 19, 19, 6, 19, DAL)
    v.boite(13, 6, 19, 17, 10, 19, "lime_wool"); v.boite(15, 6, 19, 15, 10, 19, "white_concrete"); v.boite(13, 8, 19, 17, 8, 19, "white_concrete"); v.boite(13, 7, 18, 17, 10, 18, m.mur)
    v.meuble(5, 7, 5, "climatiseur", "south"); v.meuble(20, 7, 6, "cuve_inox", "south")
    v.boite(20, 0, 19, 27, 0, 25, "d:dallage_sable"); v.vide(1, 1, 21, 27, 5, 25)
    v.conteneur(24, 1, 22, "vehicules_ambulance", "south")
    D.palmier(v, 5, 1, 23, 9, alea); D.palmier(v, 13, 1, 24, 8, alea)
    D.socle(v, 1, 1, 27, 18, m, 1); D.user(v, 1, 1, 1, 27, 6, 18, m, .05)
    v.entree(15, 24); v.entree(27, 10, "east", principale=False); v.entree(1, 10, "west", principale=False)
    D.abimer(v, o.get("degats"), lambda: trou_toit(v, 8, 5, 3), lambda: mur_ouvert(v, 27, 1, 5, "east", 4, 4), lambda: incendie(v, 1, 0, 12, 7, 5, 18, .6))


# ======================================================================================================================= grenier à cellules voûtées (ksar)
@batiment("desert_grenier", "desert", (31, 18, 25), niveau=2, zones=Z, cave=5, variantes=2, note="grenier collectif : trois ailes de cellules voûtées empilées sur trois niveaux autour d'une cour, escaliers raides et corniches de bois")
def desert_grenier(v, alea, o):
    m = SABLE
    mur, esc = m.mur, "d:pierre_sable_escalier"
    v.boite(1, -3, 1, 29, -1, 22, PS)
    v.boite(1, 0, 1, 29, 0, 23, "d:sable_tasse")
    v.boite(7, 1, 8, 23, 16, 23, "air")
    n_ail = [0]

    def cellule(x0, z0, y, face, k):
        """Cellule de 4 x 6 (murs compris), 3 de haut sous une voûte ; face : côté de la porte. (x0, z0) coin nord-ouest."""
        l, p = (4, 6) if face == "south" else (6, 4)
        x1, z1 = x0 + l - 1, z0 + p - 1
        v.boite(x0, y, z0, x1, y + 3, z1, mur)
        v.vide(x0 + 1, y + 1, z0 + 1, x1 - 1, y + 3, z1 - 1)
        v.boite(x0 + 1, y, z0 + 1, x1 - 1, y, z1 - 1, "d:bois_palmier" if y else "d:sable_tasse")
        # voûte : deux rangs d'escaliers qui se rejoignent, dalle au faîte
        if face == "south":
            for z in range(z0, z1 + 1):
                v.pose(x0, y + 4, z, esc + "[facing=east,half=bottom]"); v.pose(x1, y + 4, z, esc + "[facing=west,half=bottom]")
                v.pose(x0 + 1, y + 4, z, mur); v.pose(x1 - 1, y + 4, z, mur)
        else:
            for x in range(x0, x1 + 1):
                v.pose(x, y + 4, z0, esc + "[facing=south,half=bottom]"); v.pose(x, y + 4, z1, esc + "[facing=north,half=bottom]")
                v.pose(x, y + 4, z0 + 1, mur); v.pose(x, y + 4, z1 - 1, mur)
        dx, dz = {"south": (x0 + 1 + k % 2, z1), "east": (x1, z0 + 1 + k % 2), "west": (x0, z0 + 1 + k % 2)}[face]
        v.vide(dx, y + 1, dz, dx, y + 2, dz)
        r = alea.random()
        if r < .55:
            v.porte(dx, y + 1, dz, "d:porte_cloutee_sombre", face, "left", bool(alea.random() < .35))
        n_ail[0] += 1
        # contenu : jarres, sacs, un vrai butin de temps en temps
        cases = [(a, b) for a in range(x0 + 1, x1) for b in range(z0 + 1, z1) if (a, b) != {"south": (dx, dz - 1), "east": (dx - 1, dz), "west": (dx + 1, dz)}[face]]
        fond = sorted(cases, key=lambda c: -(abs(c[0] - dx) + abs(c[1] - dz)))[:3]
        g = n_ail[0] % 7
        t = {0: [("c", "t2_sacs_grain")], 1: [("b", "d:jarre[taille=grand]"), ("b", "d:jarre[taille=moyen]")], 2: [("c", "t2_tonneau"), ("b", "d:jarre[taille=petit]")], 3: [("b", "hay_block"), ("b", "hay_block")],
             4: [("m", "sacs_epices"), ("b", "d:jarre[taille=grand]")], 5: [("c", ["t3_housse_fusil", "t2_coffre_bois", "t2_caisse_ferme"][int(alea.integers(3))])], 6: [("b", "barrel[facing=up]"), ("c", "t2_caisses_pommes")]}[g]
        for (a, b), (q, nom) in zip(fond, t):
            if q == "b":
                v.pose(a, y + 1, b, nom)
            elif q == "m":
                v.meuble(a, y + 1, b, nom, face)
            else:
                v.conteneur(a, y + 1, b, nom, face)
    # aile nord : 6 cellules, trois niveaux ; ailes ouest et est : 4 cellules, deux niveaux
    for y in (0, 4, 8):
        for i in range(1, 5):
            cellule(3 + 4 * i, 1, y, "south", i + y // 4)
    for y in (0, 4):
        for i in range(4):
            cellule(1, 7 + 4 * i, y, "east", i + y // 4)
            cellule(24, 7 + 4 * i, y, "west", i + y // 4 + 1)
    for x0, x1, xp in ((1, 6, 7), (23, 28, 22)):                      # réserves d'angle, par la cellule voisine
        v.boite(x0, 0, 1, x1, 8, 6, mur); v.vide(x0 + 1, 1, 2, x1 - 1, 3, 5); v.boite(x0 + 1, 0, 2, x1 - 1, 0, 5, "d:sable_tasse")
        D.parapet(v, x0, 1, x1, 6, 9, m, "gradins"); v.vide(x0 + 1, 9, 2, x1 - 1, 10, 5)
        v.vide(min(xp, x1 if xp > x1 else x0), 1, 3, max(xp, x1 if xp > x1 else x0), 2, 3)
        q = 8 if xp == 7 else 21
        if v.nom_de(q, 1, 3).startswith("heraliz_decors") or v.nom_de(q, 1, 3).startswith("minecraft:hay") or v.nom_de(q, 1, 3).startswith("minecraft:barrel"):
            v.vide(q, 1, 3, q, 2, 3)
        v.conteneur(x0 + 1, 1, 2, "nourriture3_etagere_conserves" if x0 == 1 else "nourriture2_etagere_conserves_penchee", "south"); v.conteneur(x0 + 4, 1, 2, "t3_sacs_appats" if x0 == 1 else "t2_sacs_grain", "south"); v.meuble(x0 + 2 if x0 == 1 else x0 + 3, 1, 4 if x0 == 1 else 5, "etagere_conserves_tombee" if x0 == 1 else "sacs_epices", "south"); v.pose(x0 + 3, 3, 3, "d:lanterne_orientale[pose=plafond]")
    # corniches de bois portées par des bouts de poutres
    for y in (4, 8):
        v.boite(7, y, 7, 23, y, 7, "d:bois_palmier_dalle[type=top]")
        for x in range(8, 23, 2):
            if v.libre(x, y - 1, 7):
                D.bout(v, x, y - 1, 7, "south")
    for x in (7, 23):
        v.boite(x, 4, 8, x, 4, 22, "d:bois_palmier_dalle[type=top]")
        for z in range(9, 22, 2):
            if v.libre(x, 3, z):
                D.bout(v, x, 3, z, "east" if x == 7 else "west")
    # escaliers raides de la cour vers les corniches
    v.volee(8, 1, 13, "north", 4, esc, sous=PS); v.boite(8, 1, 8, 8, 3, 9, PS); v.boite(8, 4, 8, 8, 4, 9, PS)
    v.volee(22, 1, 18, "north", 4, esc, sous=PS); v.boite(22, 1, 13, 22, 4, 14, PS)
    v.volee(12, 5, 8, "east", 4, esc, sous=PS); v.boite(16, 5, 8, 17, 8, 8, PS); v.boite(12, 1, 8, 17, 4, 8, PS)
    for x in range(12, 18):
        v.boite(x, 1, 8, x, 4, 8, PS)
    # cour : puits, porche d'entrée au sud, bancs
    D.puits(v, 15, 0, 15, SABLE)
    for x in list(range(1, 13)) + list(range(18, 30)):
        v.boite(x, 0, 23, x, 3, 23, mur); v.pose(x, 4, 23, m.dalle + "[type=bottom]"); v.boite(x, 5, 23, x, 16, 23, "")
    v.boite(12, 0, 22, 18, 6, 23, mur); v.vide(14, 1, 22, 16, 4, 23)
    for x, f in ((14, "west"), (16, "east")):
        for z in (22, 23):
            v.pose(x, 4, z, "d:pierre_sable_escalier[facing=%s,half=top]" % f)
    v.boite(12, 7, 22, 18, 7, 23, DAL); v.boite(12, 8, 22, 18, 16, 23, ""); v.boite(13, 5, 23, 17, 5, 23, "d:pierre_sable_frise")
    v.boite(1, 1, 23, 6, 3, 23, mur)
    v.conteneur(10, 1, 20, "t2_brouette", "south"); v.pose(20, 1, 20, "d:jarre[taille=grand]"); v.pose(19, 1, 20, "d:jarre[taille=moyen]")
    D.user(v, 1, 1, 1, 29, 12, 23, m, .10)
    v.entree(15, 24)
    D.abimer(v, o.get("degats"), lambda: trou_toit(v, 5, 4, 2.6), lambda: mur_ouvert(v, 29, 1, 14, "east", 4, 5), lambda: trou_toit(v, 26, 18, 2.4))


# ======================================================================================================================= école
@batiment("desert_ecole", "public", (33, 10, 28), niveau=1, mini=17, zones=Z, cave=3, variantes=2, note="petite école : galerie d'arcades, deux classes, bureau du directeur, réfectoire, cour avec figuier et panier de basket")
def desert_ecole(v, alea, o):
    m = SABLE
    v.boite(1, -3, 1, 31, -1, 15, PS)
    com = {"d": ("porte", "dark_oak_door"), "K": ("fen", "claustra", 1, 2), "M": ("fen", "volets", 2, 1), "A": ("arc2", "sable"), "P": ("bloc_mur", PS, 1, 3), "L": LAMPE, "l": ("h", "c:ampoule_fil[lit=true]"), "J": JARRE,
           "e": ("m", "pupitre_ecole", "south"), "c": ("m", "chaise_ecole", "north")}
    Etage(v, 1, 1, 0, 4, """
###M###M###M#####M###M###M##K##
#T..........#T..........%1.2.7#
#...b...h...#...b.......%.....#
#.....l..l..#....l...l..%3...4#
#.e.e.e.e.e.#.e.e.e.e.e.%..E..#
#.c.c.c.c.c.#.c.c...c.c.%....+#
#...........#...........%5..6.#
#.e.e.e.e.e.#.e.e.x.e.e.#%%d%%#
#.c.c.c.c.c.#.c.c...c.c.#a....#
#g.........i#g.........i#.....#
####d##MM######MM##d#####a.a..#
,,,L,,,,,,L,,,,,,,L,,,,,d..L.k#
,,,,,,,,,,,,,,,,,,,,,,,,#.....#
PAAPAAPAAPAAPAAPAAPAAPAA#######
""", dict(com, **{
        "T": ("b", "d:tableau_ecole[facing=south]"), "b": ("m", "bureau_travail", "south"), "h": ("m", "chaise_bois", "south"), "x": ("m", "table_renversee", "south"), "g": ("c", "t1_cartable", "north"), "i": ("c", "t1_bibliotheque", "north"),
        "1": ("m", "bureau_metal", "south"), "2": ("c", "t1_classeur_metal", "south"), "3": ("m", "chaise_bureau_renversee", "south"), "4": ("m", "cartons_archives", "west"), "E": ("c", "t2_etagere_archives_tombee", "south"), "+": ("m", "papiers_au_sol", "south"), "5": ("m", "bibliotheque", "north"), "6": ("c", "t1_coffre_jouets", "north"),
        "7": ("m", "classeur_ouvert", "west"), "a": ("m", "table_cuisine", "south"), "k": ("c", "t2_buffet", "west"),
    }), mur=m.mur, sols=("d:carreaux_terre_cuite", "d:dallage_sable"), plafond="d:bois_palmier")
    for x in (4, 7, 17, 20):
        if v.libre(x, 2, 2):
            v.pose(x, 2, 2, "d:tableau_ecole[facing=south]")
    v.pose(2, 1, 2, "air"); v.pose(14, 1, 2, "air")
    v.boite(1, 6, 1, 31, 6, 14, m.mur); D.parapet(v, 1, 1, 31, 14, 7, m, "gradins")
    for x in range(2, 31, 2):
        if v.libre(x, 5, 15):
            D.bout(v, x, 5, 15, "south")
    # cour de récréation : murs bas, figuier, bancs, panier de basket
    v.boite(1, 0, 15, 31, 0, 26, "d:sable_tasse"); v.vide(1, 1, 15, 31, 5, 26)
    v.boite(1, 6, 14, 31, 6, 14, "d:pierre_sable_frise")
    for x in range(2, 31, 2):
        D.bout(v, x, 5, 15, "south")
    for x in (6, 12, 18):
        D.fenetre(v, x, 4, 14, "south", "claustra", 1) if v.nom_de(x, 4, 14).endswith("enduit_sable") and v.libre(x, 4, 13) else None
    v.boite(1, 0, 15, 31, 0, 15, "d:dallage_sable")
    for x in list(range(1, 14)) + list(range(18, 32)):
        v.boite(x, 1, 26, x, 2, 26, m.mur); v.pose(x, 3, 26, m.dalle + "[type=bottom]")
    for z in range(16, 26):
        for x in (1, 31):
            v.boite(x, 1, z, x, 2, z, m.mur); v.pose(x, 3, z, m.dalle + "[type=bottom]")
    for x in range(1, 32):                                            # rien au-dessus des murs bas
        for z in range(16, 27):
            if v.nom_de(x, 3, z).startswith("heraliz_decors:enduit_sable_dalle"):
                v.boite(x, 4, z, x, 5, z, "")
    D.arbuste(v, 8, 1, 21, h=3); v.murs(6, 1, 19, 10, 1, 23, DAL)
    v.pose(28, 1, 20, "d:poteau_basket[facing=west]"); v.pose(28, 2, 20, "d:poteau_basket[facing=west]"); v.pose(28, 3, 20, "d:poteau_basket[facing=west]"); v.pose(27, 3, 20, "d:panier_basket[facing=west]")
    v.pose(14, 1, 24, "d:banc_parc[facing=north]"); v.pose(20, 1, 24, "d:banc_parc[facing=north]")
    v.conteneur(12, 1, 17, "t2_sac_sport", "south"); v.boite(14, 1, 26, 14, 4, 26, PS); v.boite(17, 1, 26, 17, 4, 26, PS); v.boite(14, 5, 26, 17, 5, 26, "d:pierre_sable_frise"); v.boite(14, 6, 26, 17, 6, 26, DAL)
    v.vide(15, 1, 26, 16, 4, 26); D.arcade(v, 15, 1, 26, "x", "sable", 2); v.boite(15, 4, 26, 16, 4, 26, m.mur)
    D.socle(v, 1, 1, 31, 14, m, 1); D.user(v, 1, 1, 1, 31, 6, 14, m, .07)
    v.entree(15, 27)
    D.abimer(v, o.get("degats"), lambda: trou_toit(v, 18, 6, 3), lambda: mur_ouvert(v, 1, 1, 6, "west", 4, 4), lambda: incendie(v, 24, 0, 1, 31, 5, 8, .6))
