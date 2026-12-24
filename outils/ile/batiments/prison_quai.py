"""Prison : le quai de débarquement (maçonnerie, poste d'arrivée des détenus, jetée de bois, potence) et la vedette de service coulée contre la jetée."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _prison import *  # noqa: F401,F403,E402
from prison_services import croupe, fen, neons  # noqa: E402
from registre import batiment  # noqa: E402

CAR, CARB, CARG, BLANC = "d:panneau_carlingue", "d:panneau_carlingue_bande", "d:carlingue_grise", "d:panneau_polaire_blanc"
PLANCHE, RIVE, PIEU = "spruce_planks", "stripped_spruce_log", "spruce_log[axis=y]"


def vedette(v, x0, cz, y0):
    """Vedette de 18 m coulée de l'arrière, étrave à l'est : le pont monte d'un bloc tous les quatre. (x0, y0) : arrière du pont. Eau jusqu'à y = -2."""
    e = CARG + "_escalier"

    def dk(i):
        return y0 + i // 4

    def w(i):
        return 2 if i < 13 else 1 if i < 16 else 0
    for i in range(18):
        x, p, r = x0 + i, dk(i), w(i)
        for z in range(cz - r, cz + r + 1):
            bord = abs(z - cz) == r
            v.pose(x, p, z, TL if not bord else CARG)                    # pont
            v.pose(x, p - 1, z, CARG if bord or i in (0, 17) else (0 if p - 1 <= -2 else "air"))
            if abs(z - cz) < r or r == 0:
                v.pose(x, p - 2, z, CARG)
        if r and i > 3:                                                  # pavois et liston
            for s in (-r, r):
                if i > 9:
                    v.pose(x, p + 1, cz + s, CARB if i % 9 else CARG)
        if i in (13, 16):                                                # épaules de l'étrave
            for s in (-1, 1):
                v.pose(x, p, cz + s * (r + 1), st(e, "n" if s > 0 else "s", "top"))
    v.pose(x0 + 17, dk(17) + 1, cz, CARG)
    # rouf : plancher au niveau du pont de l'avant du rouf, murs blancs, vitres
    a, b = x0 + 4, x0 + 9
    p = dk(8)
    for x in range(a, b + 1):
        for s in (-2, 2):
            v.boite(x, dk(x - x0) + 1, cz + s, x, p + 1, cz + s, BLANC); v.pose(x, p + 2, cz + s, "gray_stained_glass_pane" if x not in (a, b) else BLANC); v.pose(x, p + 3, cz + s, BLANC)
        for z in range(cz - 1, cz + 2):
            for y in range(dk(x - x0) + 1, p + 4):
                v.pose(x, y, z, "air" if y > -2 else 0)
        v.boite(x, p + 4, cz - 2, x, p + 4, cz + 2, CARG + "_dalle[type=bottom]")
    for z in range(cz - 2, cz + 3):
        for y in range(p + 1, p + 4):
            v.pose(b, y, z, "gray_stained_glass_pane" if y == p + 2 and abs(z - cz) < 2 else BLANC)
        for y in range(dk(4) + 1, p + 4):
            v.pose(a, y, z, BLANC)
    v.vide(a, dk(4) + 1, cz, a, dk(4) + 2, cz)
    if dk(4) + 1 <= -2:
        v.pose(a, dk(4) + 1, cz, 0)
    v.vide(b, p + 1, cz + 1, b, p + 2, cz + 1)                           # porte de la timonerie, sur la plage avant
    v.pose(a + 3, p + 5, cz, BLANC); v.boite(a + 3, p + 6, cz, a + 3, p + 8, cz, "polished_blackstone_wall"); v.pose(a + 2, p + 5, cz, "u:gyrophare[facing=west]")
    v.boite(a + 3, p + 7, cz - 1, a + 3, p + 7, cz + 1, "iron_bars")
    for i in range(18):                                                  # au-dessus de l'eau, le pont est dégagé
        for z in range(cz - w(i), cz + w(i) + 1):
            for y in range(max(-1, dk(i) + 1), 2):
                if v.lire(x0 + i, y, z) == 0:
                    v.pose(x0 + i, y, z, "air")
    return p


def lampadaire(v, x, z, f, h=4, allume=False):
    v.pose(x, 1, z, "u:lampadaire_pied"); v.boite(x, 2, z, x, h, z, "u:lampadaire_mat"); v.pose(x, h + 1, z, "u:lampadaire_tete%s[facing=%s]" % ("_allumee" if allume else "", f))


@batiment("prison_quai", "militaire", (50, 20, 52), niveau=4, zones=("prison",), cave=12, unique=True, variantes=1,
          note="quai de débarquement : poste d'arrivée des détenus, jetée de bois, potence, vedette coulée ; à poser au bord de l'eau (terre au nord, eau à y = -2)")
def prison_quai(v, alea, o):
    v.notes["sol"] = "eau"
    # ------------------------------------------------------------------ quai de pierre, rampe depuis la grève, chaînes de rive
    v.boite(3, -8, 5, 46, -1, 17, PIERRE); v.boite(3, 0, 5, 46, 0, 17, "d:beton_piste"); v.murs(3, 0, 5, 46, 0, 17, LISSE)
    for x in range(6, 46, 6):
        v.boite(x, -8, 18, x, -1, 18, PIERRE); v.pose(x, 0, 18, "stone_brick_slab[type=bottom]")
    for x in range(5, 15):                                               # rampe des véhicules (demi-blocs)
        bord = x in (5, 14)
        for z, y, demi in ((4, -1, 1), (3, -1, 0), (2, -2, 1), (1, -2, 0), (0, -3, 0)):
            v.boite(x, -6, z, x, y, z, PIERRE if bord else "d:beton_piste")
            if demi:
                v.pose(x, y + 1, z, sl("smooth_stone_slab"))
    v.boite(3, -8, 0, 4, 0, 4, PIERRE); v.boite(15, -8, 0, 16, 0, 4, PIERRE)
    # ------------------------------------------------------------------ poste d'arrivée : enduit gris, soubassement de pierre, ardoise
    X0, X1, Z0, Z1 = 27, 44, 5, 13
    v.vide(X0 + 1, 1, Z0 + 1, X1 - 1, 4, Z1 - 1); v.boite(X0 + 1, 0, Z0 + 1, X1 - 1, 0, Z1 - 1, SOL)
    v.murs(X0, 1, Z0, X1, 4, Z1, "d:enduit_gris"); v.murs(X0, 1, Z0, X1, 1, Z1, PIERRE)
    for x in (X0, X1):
        for z in (Z0, Z1):
            v.boite(x, 1, z, x, 4, z, PIERRE)
    v.boite(X0, 5, Z0, X1, 5, Z1, LISSE); croupe(v, X0 - 1, Z0 - 1, X1 + 1, Z1 + 1, 6)
    v.boite(34, 1, 6, 34, 4, 12, HAUT); v.boite(34, 1, 6, 34, 1, 12, BAS); v.vide(34, 1, 10, 34, 2, 10); v.porte(34, 1, 10, "b:door_office", "west", ouverte=True)
    v.boite(39, 1, 6, 39, 3, 9, BAR); v.boite(40, 1, 9, 43, 3, 9, BAR); v.vide(41, 1, 9, 41, 2, 9); v.porte(41, 1, 9, "d:porte_grille", "south", ouverte=True); v.boite(39, 4, 6, 39, 4, 9, HAUT); v.boite(40, 4, 9, 43, 4, 9, HAUT)
    v.vide(30, 1, Z1, 31, 2, Z1); v.porte(30, 1, Z1, "b:metal_door", "south", "right"); v.porte(31, 1, Z1, "b:metal_door", "south", "left", True); v.boite(29, 3, Z1, 32, 3, Z1, PIERRE)
    v.vide(X0, 1, 8, X0, 2, 8); v.porte(X0, 1, 8, "b:metal_door", "west", ouverte=True)
    for x in (36, 41):
        fen(v, x, 2, Z1, "s", 2, 2, cadre=PIERRE)
    for x in (30, 36):
        fen(v, x, 2, Z0, "n", 2, 2, cadre=PIERRE)
    fen(v, 42, 3, Z0, "n", 1, 1, "iron_bars", PIERRE); fen(v, X1, 2, 11, "e", 1, 2, cadre=PIERRE)
    meubler(v, 0, 1, 0, """
        32 8 o comptoir_accueil ; 32 9 o comptoir_accueil ; 32 10 o comptoir_accueil ; 33 7 o t3_classeur_ouvert ; 28 6 e d:siege_gare ; 28 7 e d:siege_gare ; 28 10 e d:siege_gare ; 28 11 e d:siege_gare ; 33 12 n tableau_liege 1 ; 29 9 s papiers_au_sol ; 32 6 s t3_etagere_scelles
        35 6 s t3_etagere_vetements ; 37 6 s t2_etagere_vetements_penchee ; 35 12 n t4_poste_radio ; 37 12 n t3_bureau_police ; 38 11 n chaise_bureau_renversee ; 43 12 n t4_armoire_fusils_ouverte ; 42 12 n t3_casier_police ; 40 12 n casier_militaire
        40 6 s banc_eglise ; 43 8 o d:toilettes_sales ; 42 7 n t3_loot_prison_1""".replace("42 7 n t3_loot_prison_1", "").replace("28 10 e d:siege_gare ; ", ""))
    neons(v, [(30, 9), (37, 10)])
    # ------------------------------------------------------------------ jetée de bois sur pieux, tête en T, quelques planches parties
    def plancher(x0, z0, x1, z1):
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                v.pose(x, 0, z, RIVE + "[axis=%s]" % ("z" if x in (x0, x1) else "x") if x in (x0, x1) or z in (z0, z1) else PLANCHE)
    plancher(14, 18, 20, 38); plancher(4, 36, 36, 42); v.boite(15, 0, 36, 19, 0, 38, PLANCHE)
    for z in range(20, 36, 5):
        for x in (14, 20):
            v.boite(x, -12, z, x, 1, z, PIEU)
        v.boite(15, -1, z, 19, -1, z, "spruce_log[axis=x]")
    for x in range(5, 37, 6):
        for z in (36, 42):
            v.boite(x, -12, z, x, 1 if (x, z) != (17, 36) else -1, z, PIEU)
        v.boite(x, -1, 37, x, -1, 41, "spruce_log[axis=z]")
    for x, z in ((18, 27), (19, 27), (18, 28), (17, 28), (28, 39), (29, 39), (28, 40)):
        v.pose(x, 0, z, 0)
    v.pose(16, 0, 33, 0)
    # potence de manutention, caisse au bout du câble, bittes, lampadaires, matériel
    v.boite(8, 1, 39, 8, 6, 39, "d:treillis_acier"); v.boite(8, 7, 39, 8, 7, 45, "d:treillis_acier"); v.pose(8, 6, 45, "d:treuil_cable"); v.boite(8, 3, 45, 8, 5, 45, "chain[axis=y]"); v.pose(8, 2, 45, "barrel[facing=up]")
    for x, z in ((11, 42), (17, 42), (25, 42), (33, 42), (4, 39), (36, 39)):
        if v.lire(x, 1, z) in (0, 1):
            v.pose(x, 1, z, "d:bitte_amarrage[facing=south]")
    lampadaire(v, 21, 17, "north"); lampadaire(v, 34, 37, "west", allume=True); lampadaire(v, 45, 15, "west"); lampadaire(v, 6, 41, "east")
    meubler(v, 0, 1, 0, """
        24 38 s t3_caisse_douane ; 26 38 s t2_caisse_peche ; 31 40 o filet_peche ; 12 38 s t2_cartons ; 11 38 s touret_cable ; 22 41 n t3_bouee_sauvetage ; 15 24 e d:bouee_sauvetage ; 23 15 s t1_palette_cartons ; 24 9 s t3_malle_balisage ; 23 11 s d:barriere_file_attente ; 23 13 s d:barriere_file_attente
        45 6 o t1_bac_roulant ; 10 41 n t3_jerricans_essence""".replace("22 41 n t3_bouee_sauvetage", "22 40 n t3_bouee_sauvetage"))
    v.conteneur(8, 1, 10, "vehicules_bus_bleu", "south")
    # ------------------------------------------------------------------ la vedette, coulée de l'arrière contre la tête de jetée
    p = vedette(v, 12, 46, -4)
    v.boite(24, 0, 43, 25, 0, 43, "spruce_slab[type=bottom]"); v.vide(24, 0, 44, 25, 1, 44)
    v.conteneur(20, p + 1, 45, "t4_caisse_munitions_bois", "west") if v.lire(20, p + 1, 45) == 1 else None
    v.conteneur(20, p + 1, 47, "t4_poste_radio", "west") if v.lire(20, p + 1, 47) == 1 else None
    v.conteneur(26, -4 + 14 // 4 + 1, 46, "t4_sac_marin", "west")
    hors_circulation(v, 26, 5, 4, 45, 10, 14)
    v.entree(9, 1, "north", -1, True); v.entree(2, 10, "west", 1, False)
    eclairer(v, "d:neon_plafonnier", 6, (27, 1, 5, 44, 4, 13))
