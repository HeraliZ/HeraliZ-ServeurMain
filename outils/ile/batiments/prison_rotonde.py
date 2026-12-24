"""Prison : la rotonde de surveillance où se rejoignent les ailes (poste de garde central vitré, coursive, lanterne), et le quartier d'isolement au sous-sol."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _prison import *  # noqa: F401,F403,E402
from arctique_commandement import octo  # noqa: E402
from registre import batiment  # noqa: E402


@batiment("prison_rotonde", "militaire", (29, 26, 39), niveau=4, zones=("prison",), cave=10, unique=True, variantes=1,
          note="rotonde de surveillance : poste de garde vitré, coursive, lanterne ; dessous, le quartier d'isolement (dix cachots, salle des gardes, sortie de cave)")
def prison_rotonde(v, alea, o):
    c = 14
    S = octo(c, c, 13, 7)
    I = S - bord_de(S)
    colonne(v, S, -3, 0, PIERRE); colonne(v, I, 0, 0, SOL)
    colonne(v, bord_de(S), 1, 2, PIERRE); colonne(v, bord_de(S), 3, 12, BRIQUE); colonne(v, bord_de(S), 12, 12, PIERRE)
    colonne(v, I, 1, 12, "air")
    b2 = bord_de(I)
    for x, z in S:                                                       # chaînes de pierre aux angles de l'octogone
        if (abs(x - c) == 13 and abs(z - c) == 6) or (abs(z - c) == 13 and abs(x - c) == 6):
            v.boite(x, 1, z, x, 12, z, PIERRE)
    # coursive à y = 4 : deux blocs de large, garde-corps, consoles
    R3 = octo(c, c, 9, 5)
    G = I - octo(c, c, 9, 5)
    colonne(v, G, 4, 4, TL)
    dedans = R3
    for x, z in G:
        co = "".join(k for k, f in FA.items() if (x + VEC[f][0], z + VEC[f][1]) in dedans)
        if co:
            garde(v, x, 5, z, co)
    # ------------------------------------------------------------------ toit d'ardoise en pavillon et lanterne vitrée
    y, k = 13, 0
    T = octo(c, c, 14, 8)
    while T and len(retrecir(T, 1)) > 60:
        bT = {q for q in T if any((q[0] + a, q[1] + b) not in T for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))}
        arete(v, T, y, "deepslate_tile_stairs", "bottom")
        for q in T - bT:
            if v.lire(q[0], y, q[1]) == 0:
                v.pose(q[0], y, q[1], "air")
        T = T - bT
        y += 1
    L0 = T
    colonne(v, bord_de(L0), y, y, PIERRE); colonne(v, bord_de(L0), y + 1, y + 3, "glass_pane"); colonne(v, L0 - bord_de(L0), y, y + 3, "air")
    for x, z in bord_de(L0):
        if (x + z) % 3 == 0:
            v.boite(x, y + 1, z, x, y + 3, z, PIERRE)
    Z = {(a + i, b + j) for a, b in L0 for i in (-1, 0, 1) for j in (-1, 0, 1)}
    y += 4
    while Z:
        bZ = {q for q in Z if any((q[0] + a, q[1] + b) not in Z for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))}
        if y > 24:
            break
        arete(v, Z, y, "deepslate_tile_stairs", "bottom", "deepslate_tiles")
        Z = Z - bZ
        y += 1
    # ------------------------------------------------------------------ poste de garde au centre : octogone vitré, toit-terrasse relié à la coursive
    P = octo(c, c, 3, 2)
    m = bord_de(P)
    colonne(v, P, 0, 0, "d:linoleum_gris"); colonne(v, m, 1, 1, BET); colonne(v, m, 2, 3, "glass_pane"); colonne(v, P - m, 1, 3, "air")
    for x, z in m:
        if abs(x - c) + abs(z - c) == 4 and abs(x - c) == 3 or abs(x - c) + abs(z - c) == 4 and abs(z - c) == 3 or abs(x - c) == 2 and abs(z - c) == 2:
            v.boite(x, 1, z, x, 3, z, BET)
    colonne(v, P, 4, 4, TL)
    v.boite(c, 1, c + 3, c, 2, c + 3, "air"); v.porte(c, 1, c + 3, "b:metal_door", "south")
    for x, z in m:
        co = "".join(k for k, f in FA.items() if (x + VEC[f][0], z + VEC[f][1]) not in P)
        if co and not (x == c - 3 and z == c):
            garde(v, x, 5, z, co)
    for x in range(c - 9, c - 3):                                        # passerelle vers la coursive, à l'ouest
        v.pose(x, 4, c, TL); garde(v, x, 5, c, "ns")
    e = v.nom_de(c - 10, 5, c)
    v.pose(c - 10, 5, c, "air"); v.pose(c - 9, 5, c, "air"); garde(v, c - 9, 5, c, "ns")
    meubler(v, c, 1, c, "-1 -2 s pupitre_commande ; -2 0 e t3_bureau_police ; 2 0 o t3_armoire_fusils_ouverte ; 1 1 o chaise_bureau_renversee ; 2 1 o telephone_mural 1 ; 0 -1 n chaise_bureau".replace("-2 0 e t3_bureau_police", "-2 1 e t4_poste_radio"))
    v.pose(c, 3, c, "c:ampoule_fil")
    v.conteneur(c + 1, 5, c - 1, "t4_caisses_munitions", "south"); v.meuble(c - 1, 5, c + 1, "sacs_sable", "south"); v.meuble(c + 1, 5, c + 1, "sacs_sable", "south")
    # ------------------------------------------------------------------ passages vers les ailes : ouest, nord, est (deux niveaux), porte sud (cour)
    for f, x, z in (("west", 1, c), ("east", 27, c), ("north", c, 1)):
        dx, dz = (0, 1) if f in ("west", "east") else (1, 0)
        for y0 in (1, 5):
            if y0 == 5 and f == "east":
                continue
            for k in (-1, 0, 1):
                v.vide(x + dx * k, y0, z + dz * k, x + dx * k, y0 + 2, z + dz * k)
    v.boite(c - 2, 1, 27, c + 2, 4, 27, PIERRE); v.vide(c - 1, 1, 27, c + 1, 3, 27)
    v.boite(c - 1, 3, 27, c + 1, 3, 27, BAR); v.pose(c - 1, 1, 27, BAR); v.pose(c - 1, 2, 27, BAR)
    v.porte(c, 1, 27, "d:porte_grille", "south", "right", True); v.porte(c + 1, 1, 27, "d:porte_grille", "south", "left", True)
    v.boite(c - 2, 0, 28, c + 2, 0, 29, LISSE); v.boite(c - 3, 5, 28, c + 3, 5, 29, "smooth_stone_slab[type=bottom]")
    v.boite(c - 3, 1, 29, c - 3, 4, 29, PIERRE); v.boite(c + 3, 1, 29, c + 3, 4, 29, PIERRE)
    v.entree(c, 30, "south"); v.entree(1, c, "west", principale=False); v.entree(27, c, "east", principale=False); v.entree(c, 1, "north", principale=False)
    # fenêtres hautes sur les pans coupés et de part et d'autre
    for d in (-9, 9):
        for k in (-9, 9):
            pass
    for x, z in bord_de(S):
        if abs(abs(x - c) - abs(z - c)) <= 2:
            if (x + z) % 2 == 0:
                v.boite(x, 7, z, x, 9, z, "glass_pane")
    # ------------------------------------------------------------------ escalier vers la coursive (sud-est) et descente à l'isolement (sud-ouest)
    for n in range(4):
        for z in (c + 9, c + 10):
            v.vide(c + 3 + n, 1 + n + 1, z, c + 3 + n, 1 + n + 3, z)
            v.pose(c + 3 + n, 1 + n, z, st("d:tole_larmee_escalier", "e"))
            if n:
                v.boite(c + 3 + n, 1, z, c + 3 + n, n, z, BET)
    for z in (c + 9, c + 10):
        v.pose(c + 7, 4, z, TL); v.vide(c + 7, 5, z, c + 7, 7, z)
    for n in range(4):
        garde(v, c + 3 + n, 2 + n, c + 9, "n")
    F = -7
    for n in range(7):
        for z in (c + 9, c + 10):
            v.vide(c - 3 - n, 0 - n, z, c - 3 - n, 3 - n, z)
            v.pose(c - 3 - n, 0 - n, z, st(BETE, "e"))
    # ------------------------------------------------------------------ sous-sol : quartier d'isolement, tout en béton, plan (i = x - 2, j = z - 2)
    v.boite(1, F - 1, 1, 27, F, 27, BET)
    etage(v, 1, F, 1, [
        "###########################",
        "####...#...#...#...#...####",
        "####...#...#...#...#...####",
        "####...#...#...#...#...####",
        "#####D###D###D###D###D#####",
        "##.......................##",
        "##.......................##",
        "#####+###+D+#####+D+##+####",
        "####.....#...###....+...###",
        "####.....#...###....+...###",
        "####.....D...###....D...###",
        "####.....#...###....+...###",
        "########.#########D#+++####",
        "########...................",
        "########...................",
        "#####D###D###D###D###D#####",
        "####...#...#...#...#...####",
        "####...#...#...#...#...####",
        "####...#...#...#...#...####",
        "####..................#####",
        "###########################"], h=3, mur=BET, cloison=BET, sol=SOL, plafond=BET, porte="b:metal_door", portes={})
    return isolement(v, alea, c, F)


def isolement(v, alea, c, F):
    """Sous-sol redessiné proprement : couloir est-ouest, cinq cachots de chaque côté, salle des gardes et sortie de cave au sud."""
    v.boite(1, F, 1, 27, F + 4, 27, BET)
    # deux rangées de cachots 3 x 3, couloir de 3 au milieu
    z0 = 6
    v.vide(2, F + 1, z0 + 5, 26, F + 3, z0 + 7)
    v.boite(2, F, z0 + 5, 26, F, z0 + 7, SOL)
    for k in range(5):
        x = 3 + 4 * k
        for za, zg, f in ((z0 + 1, z0 + 4, "south"), (z0 + 9, z0 + 8, "north")):
            v.vide(x, F + 1, za, x + 2, F + 3, za + 2); v.boite(x, F, za, x + 2, F, za + 2, SOL)
            v.vide(x + 1, F + 1, zg, x + 1, F + 2, zg); v.pose(x + 1, F, zg, SOL)
            v.porte(x + 1, F + 1, zg, "b:metal_door", f, "left" if k % 2 else "right", ouverte=alea.random() < 0.5)
    # salle des gardes à l'est, au bout du couloir
    v.vide(23, F + 1, z0 + 1, 26, F + 3, z0 + 3); v.boite(23, F, z0 + 1, 26, F, z0 + 3, "d:linoleum_gris")
    v.vide(24, F + 1, z0 + 4, 24, F + 2, z0 + 4); v.pose(24, F, z0 + 4, SOL); v.porte(24, F + 1, z0 + 4, "b:door_office", "south")
    v.boite(26, F + 2, z0 + 4, 26, F + 3, z0 + 4, "glass_pane")
    # douche de force et réserve, au sud-est
    v.vide(23, F + 1, z0 + 9, 26, F + 3, z0 + 11); v.boite(23, F, z0 + 9, 26, F, z0 + 11, "d:carrelage_blanc")
    v.vide(25, F + 1, z0 + 8, 25, F + 2, z0 + 8); v.pose(25, F, z0 + 8, SOL); v.porte(25, F + 1, z0 + 8, "b:metal_door", "north", ouverte=True)
    # palier sous l'escalier (l'escalier arrive en x = c-9, z = c+9..c+10, plancher F) et couloir de liaison
    v.vide(2, F + 1, c + 9, 5, F + 3, c + 10); v.boite(2, F, c + 9, 5, F, c + 10, SOL)
    v.vide(2, F + 1, z0 + 8, 2, F + 3, c + 10); v.boite(2, F, z0 + 8, 2, F, c + 10, SOL)
    for n in range(7):                                                   # l'escalier lui-même
        for z in (c + 9, c + 10):
            v.vide(c - 3 - n, 0 - n, z, c - 3 - n, min(3, 3 - n), z)
            v.pose(c - 3 - n, 0 - n, z, st(BETE, "e"))
    for x in range(c - 9, c - 2):
        garde(v, x, 1, c + 8, "s") if v.lire(x, 0, c + 8) > 1 and v.lire(x, 1, c + 8) == 1 else None
    garde(v, c - 10, 1, c + 9, "e") if v.lire(c - 10, 1, c + 9) == 1 else None; garde(v, c - 10, 1, c + 10, "e") if v.lire(c - 10, 1, c + 10) == 1 else None
    # sortie de cave : couloir au sud, marches jusqu'à la cour
    v.vide(20, F + 1, z0 + 8, 21, F + 3, z0 + 8)
    for k in (20, 21):
        v.vide(k, F + 1, z0 + 8, k, F + 3, 29); v.boite(k, F, z0 + 8, k, F, 29, SOL)
        v.boite(k, F + 4, z0 + 8, k, F + 4, 28, BET)
    v.murs(19, F, 27, 22, F + 4, 38, BET); v.vide(20, F + 1, 27, 21, F + 3, 29); v.boite(20, F, 27, 21, F, 29, SOL)
    v.boite(19, F, 28, 22, 0, 38, BET)
    v.vide(20, F + 1, 27, 21, F + 3, 29)
    for n in range(7):
        for k in (20, 21):
            v.vide(k, F + 1 + n, 30 + n, k, 3, 30 + n) if F + 1 + n + 4 > 0 else v.vide(k, F + 1 + n, 30 + n, k, F + 4 + n, 30 + n)
            v.pose(k, F + 1 + n, 30 + n, st(BETE, "s"))
    v.boite(19, 1, 33, 19, 1, 37, BET); v.boite(22, 1, 33, 22, 1, 37, BET); v.boite(19, 1, 32, 22, 1, 32, BET)
    v.vide(20, 1, 33, 21, 3, 37); v.vide(20, 1, 37, 21, 3, 38)
    v.pose(20, 0, 37, LISSE); v.pose(21, 0, 37, LISSE)
    v.entree(20, 38, "south", principale=False)
    for q in (0,):
        peindre(v, 2, F + 1, z0 + 5, 26, F + 3, z0 + 7)
        for k in range(5):
            for za in (z0 + 1, z0 + 9):
                pass
    # meubles
    genres = ["murale", "vide", "saccagee", "murale", "brulee"]
    for k in range(5):
        x = 3 + 4 * k
        for za, f, w in ((z0 + 3, "south", 0), (z0 + 9, "north", 1)):
            but = {0: "t4_sac_a_dos", 3: "t3_sac_saisie", 7: "t4_gilets_pare_balles", 9: "t3_valise_arme"}.get(k * 2 + w)
            meubler_cellule(v, F + 1, f, x, za, 3, genres[(k + w * 2) % 5], but, miroir=k % 2 == 1)
    meubler(v, 0, F + 1, z0, """
        23 1 s t4_bureau_militaire ; 26 1 s t4_classeur_ouvert ; 26 3 n chaise_bureau_renversee ; 25 3 s papiers_au_sol
        23 11 n douche_murale ; 24 11 n douche_murale ; 26 11 n t3_etagere_vetements_tombee ; 26 6 o d:extincteur_mural ; 12 5 s d:radiateur_mural ; 16 7 n t1_chariot_menage ; 3 7 n d:lampe_urgence 2""".replace("; 3 7 n d:lampe_urgence 2", "").replace("26 11 n t3_etagere_vetements_tombee", "26 10 o t3_casier_militaire_ouvert"))
    for x in (6, 14, 22):
        v.pose(x, F + 3, z0 + 6, "d:lampe_urgence")
    v.pose(3, F + 3, c + 9, "c:ampoule_fil"); v.pose(25, F + 3, z0 + 2, "c:ampoule_fil"); v.pose(20, F + 3, 24, "d:lampe_urgence")
    # rez : la rotonde elle-même
    meubler(v, 0, 1, 0, """
        6 8 e banc_eglise ; 22 19 o casiers_ecole ; 22 20 o casiers_ecole_ouverts ; 9 5 s t3_boucliers ; 19 5 s table_renversee ; 17 7 s chaise_bois_renversee ; 8 18 e matelas_brule ; 10 20 s papiers_au_sol ; 18 9 s cartons_eventres ; 20 8 o t3_loot_prison_1
        24 10 o telephone_mural 1 ; 24 11 o telephone_mural 1 ; 5 12 s t1_distributeur_snacks""".replace("; 5 12 s t1_distributeur_snacks", ""))
    v.pose(c, 11, c, "d:lampe_suspendue[taille=grand]") if False else None
    for f, x, z in (("north", c, 3), ("west", 3, c), ("east", 25, c), ("south", c, 25)):
        v.meuble(x, 3, z, "neon_plafonnier", "east") if v.lire(x, 4, z) > 1 and v.lire(x, 3, z) == 1 else None
    hors_circulation(v, 1, 12, 1, 27, 25, 27)
