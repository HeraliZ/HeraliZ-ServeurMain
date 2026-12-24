"""Base arctique : passerelles fermées sur pilotis qui relient les modules (plan commun : _arctique.COEUR), carrefour octogonal, descente vers la centrale ; et grande parabole."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _arctique import *  # noqa: F401,F403,E402
from arctique_commandement import octo  # noqa: E402
from registre import batiment  # noqa: E402


@batiment("arctique_passerelles", "arctique", (90, 14, 86), niveau=4, zones=("arctique",), cave=8, unique=True, variantes=1,
          note="réseau de passerelles fermées de la base et son carrefour ; un tronçon éventré par la tempête")
def arctique_passerelles(v, alea, o):
    v.notes["sol"] = "pilotis"
    ox, oz = PASSERELLES
    y = PONT
    R = lambda a, b, c, d: rect(a - ox, b - oz, c - ox, d - oz)  # noqa: E731
    troncons = [R(50, 64, 62, 66), R(84, 38, 86, 59), R(62, 33, 81, 35), R(89, 33, 100, 35), R(84, 1, 86, 30), R(72, 1, 83, 3), R(87, 1, 97, 3), R(110, 66, 120, 68)]
    hub = octo(85 - ox, 34 - oz, 4, 2)
    I = set(hub)
    for t in troncons:
        I |= t
    # cases des modules : on ne les touche pas (bouts des passerelles)
    bouts = R(49, 60, 49, 70) | R(63, 60, 63, 70) | R(80, 60, 90, 60) | R(61, 28, 61, 40) | R(101, 28, 101, 40) | R(71, -3, 71, 7) | R(98, -3, 98, 7) | R(109, 60, 109, 74) | R(121, 60, 121, 74)
    M = {(x + a, z + b) for x, z in I for a in (-1, 0, 1) for b in (-1, 0, 1)} - I - bouts
    T = I | M
    colonne(v, T, y, y, TL)
    colonne(v, I, y + 1, y + 3, "air")
    colonne(v, M, y + 1, y + 3, PB)
    colonne(v, M, y + 1, y + 1, PG)
    colonne(v, T, y + 4, y + 4, PB)
    for x, z in M:
        f = [k for k in FA.values() if (x + VEC[k][0], z + VEC[k][1]) not in T and (x + VEC[k][0], z + VEC[k][1]) not in bouts]
        if len(f) == 1:
            v.pose(x, y, z, st("d:panneau_polaire_gris_escalier", OPP[f[0]], "top"))
            v.pose(x, y + 4, z, st("d:panneau_polaire_gris_escalier", OPP[f[0]], "bottom"))
            k = z if f[0] in ("east", "west") else x
            if k % 5 in (1, 2):                                          # fentes vitrées
                v.pose(x, y + 2, z, "glass_pane"); v.pose(x, y + 3, z, "glass_pane") if (x, z) in {(a + p, b + q) for a, b in hub for p in (-1, 0, 1) for q in (-1, 0, 1)} else None
        elif len(f) >= 2:
            v.pose(x, y, z, st("d:panneau_polaire_gris_escalier", OPP[f[0]], "top")); v.pose(x, y + 4, z, st("d:panneau_polaire_gris_escalier", OPP[f[0]], "bottom"))
    # liseré orange du carrefour
    for x, z in M:
        if any((x + a, z + b) in hub for a in (-1, 0, 1) for b in (-1, 0, 1)) and (x, z) not in I:
            v.pose(x, y + 3, z, PO)
    # ------------------------------------------------------------------ poteaux par paires, poutre, tuyaux calorifugés sous le plancher
    def paires(a, b, c, d, axe):
        n = (c - a if axe == "x" else d - b)
        for k in range(2, n, 6):
            if axe == "x":
                P = [(a + k, b - 1), (a + k, d + 1)]
                poutre = [(a + k, q) for q in range(b - 1, d + 2)]
            else:
                P = [(a - 1, b + k), (c + 1, b + k)]
                poutre = [(q, b + k) for q in range(a - 1, c + 2)]
            for x, z in poutre:
                v.pose(x - ox, y - 1, z - oz, PG)
            for x, z in P:
                v.boite(x - ox, -8, z - oz, x - ox, y - 2, z - oz, "d:panneau_polaire_gris_mur"); v.boite(x - ox, -8, z - oz, x - ox, 0, z - oz, BP)
    for q in ((50, 64, 62, 66, "x"), (84, 40, 86, 59, "z"), (62, 33, 79, 35, "x"), (91, 33, 100, 35, "x"), (84, 2, 86, 28, "z"), (72, 1, 83, 3, "x"), (87, 1, 97, 3, "x"), (110, 66, 120, 68, "x")):
        paires(*q)
    for x, z in ((82, 31), (88, 31), (82, 37), (88, 37)):
        v.boite(x - ox, -8, z - oz, x - ox, y - 1, z - oz, "d:panneau_polaire_gris_mur"); v.boite(x - ox, -8, z - oz, x - ox, 0, z - oz, BP)
    def gaine(pts):
        for (a, b), (c, d) in zip(pts, pts[1:]):
            for x in range(min(a, c), max(a, c) + 1):
                for z in range(min(b, d), max(b, d) + 1):
                    if v.lire(x - ox, y - 1, z - oz) in (0, 1):
                        v.pose(x - ox, y - 1, z - oz, "d:gaine_calorifugee")
    gaine([(85, 59), (85, 2), (72, 2)]); gaine([(62, 34), (100, 34)]); gaine([(85, 2), (97, 2)]); gaine([(110, 67), (120, 67)])
    # ------------------------------------------------------------------ descente couverte vers la centrale
    X, Z = 121 - ox, 66 - oz
    for n in range(8):
        x = X + n
        s = y - n if n < 5 else 0
        for z in range(Z - 1, Z + 4):
            v.boite(x, max(-3, s - 1), z, x, s + 4, z, PB)
            v.pose(x, s + 4, z, PG)
        v.vide(x, s + 1, Z, x, s + 3, Z + 2)
        for z in range(Z, Z + 3):
            v.pose(x, s, z, st("d:tole_larmee_escalier", "o") if n < 5 else TL)
        if n in (2, 6):
            v.pose(x, s + 2, Z - 1, "glass_pane"); v.pose(x, s + 2, Z + 3, "glass_pane")
        v.pose(x, s + 1, Z - 1, PG); v.pose(x, s + 1, Z + 3, PG)
    # petite porte sur le côté de la descente, au niveau du sol
    v.vide(X + 6, 1, Z + 3, X + 6, 2, Z + 3); v.porte(X + 6, 1, Z + 3, "d:porte_arctique", "south"); v.pose(X + 6, 3, Z + 3, PO)
    v.entree(X + 6, Z + 5, "south")
    # ------------------------------------------------------------------ tronçon éventré (vers le nord, z 12 à 18)
    b = bruit(v, (v.h, v.p, v.l), 2.4)
    for x, z in {q for q in T if 83 - ox <= q[0] <= 87 - ox and 9 - oz <= q[1] <= 21 - oz}:
        for yy in range(y + 1, y + 5):
            est = (x - (85 - ox)) * 0.9 + (yy - y - 2) * 0.5
            if v.lire(x, yy, z) > 1 and est + 2.4 - abs(z - (15 - oz)) * 0.85 + b[yy, z, x] * 0.7 > 0:
                v.pose(x, yy, z, "air")
    for x, z in {q for q in I if 9 - oz <= q[1] <= 21 - oz}:
        d = abs(z - (15 - oz))
        n = int(5 - d * 0.8 + (x - (85 - ox)) * 0.9 + b[1, z, x])
        if n > 0 and v.lire(x, y + 1, z) == 1:
            v.pose(x, y + 1, z, "snow[layers=%d]" % min(5, n))
    v.pose(87 - ox, y, 15 - oz, "air"); v.pose(87 - ox, y, 14 - oz, "air")
    v.pose(83 - ox, y + 3, 16 - oz, "d:cables_pendants")
    # ------------------------------------------------------------------ dedans
    lampes = [(56, 65), (85, 43), (85, 52), (66, 34), (75, 34), (95, 34), (85, 26), (85, 6), (77, 2), (92, 2), (115, 67)]
    for k, (x, z) in enumerate(lampes):
        v.meuble(x - ox, y + 3, z - oz, ("neon_plafonnier", "neon_plafonnier", "neon_plafonnier_eteint")[k % 3] if k != 7 else "neon_decroche", "south" if (x, z) in ((56, 65), (66, 34), (75, 34), (95, 34), (77, 2), (92, 2), (115, 67)) else "east")
    v.pose(85 - ox, y + 3, 34 - oz, "d:lampe_suspendue[taille=grand]")
    meubler(v, -ox, y + 1, -oz, """
        81 32 e d:siege_gare ; 81 36 e d:siege_gare ; 89 32 o d:armoire_combinaisons ; 89 36 o t4_casier_militaire_ouvert ; 88 31 o extincteur_mural ; 82 37 e d:caisse_materiel_polaire ; 88 37 o plante_renversee
        84 56 e t4_caisse_radio ; 86 47 o papiers_au_sol ; 70 35 n t4_sac_a_dos ; 78 33 s cables_au_sol ; 97 33 s t5_caisse_transmissions ; 84 24 e t4_paquetage ; 86 8 o d:traineau ; 80 1 s d:fut_gele ; 90 3 n t4_sac_infirmier ; 118 66 s t4_jerricans ; 53 66 n t2_bac_rangement""")
    for x, z, f in ((50, 65, "west"), (62, 65, "east"), (85, 59, "south"), (62, 34, "west"), (100, 34, "east"), (72, 2, "west"), (97, 2, "east"), (110, 67, "west")):
        v.entree(x - ox, z - oz, f, y + 1, False)                        # les portes des modules
    neige(v, 0, 0, v.l - 1, v.p - 1, y + 4, 0.6, 3)


@batiment("arctique_parabole", "arctique", (25, 32, 29), niveau=5, zones=("arctique",), cave=5, unique=True, variantes=1,
          note="grande parabole de 17 m sur son socle de béton : salle des émetteurs, échelle et galerie sous la coupole")
def arctique_parabole(v, alea, o):
    c, cz = 12, 11
    S = octo(c, cz, 6, 3)
    colonne(v, S, -4, 0, BP); m = bord_de(S)
    colonne(v, m, 1, 6, BP); colonne(v, S - m, 1, 6, "air"); colonne(v, S - m, 0, 0, "d:sol_technique")
    colonne(v, S, 7, 7, PG)
    G = octo(c, cz, 7, 4)
    for x, z in G:
        v.pose(x, 7, z, TL if (x, z) not in bord_de(G) else TL)
    colonne(v, bord_de(S), 6, 6, PO)
    for x, z in bord_de(G):
        co = "".join(k for k, f in FA.items() if (x + VEC[f][0], z + VEC[f][1]) not in G)
        garde(v, x, 8, z, co) if co else None
    # pilier et parabole tournée vers le sud-est, inclinée vers le ciel
    v.boite(c - 1, 8, cz - 1, c + 1, 13, cz + 1, BP)
    az, el, r0 = math.radians(60), math.radians(48), 8.6
    ax = np.array([math.cos(el) * math.cos(az), math.sin(el), math.cos(el) * math.sin(az)])
    s0 = np.array([c, 15.0, cz])
    for x in range(0, v.l):
        for y in range(9, 31):
            for z in range(0, v.p):
                p = np.array([x, y, z]) - s0
                t = float(p @ ax); r2 = float(p @ p) - t * t
                if r2 <= r0 * r0 and abs(t - r2 / 22.0) < 0.62:
                    v.pose(x, y, z, "quartz_pillar" if r2 < (r0 - 0.9) ** 2 else PG)
    for k in np.arange(1.0, 6.6, 0.5):                                   # source au foyer
        q = [int(round(a)) for a in s0 + ax * k]
        if v.lire(*q) in (0, 1):
            v.pose(*q, "d:treillis_acier" if k < 5.8 else PR)
    # accès : porte au sud, échelle extérieure vers la galerie
    v.vide(c, 1, cz + 6, c, 2, cz + 6); v.porte(c, 1, cz + 6, "b:metal_door", "south"); v.pose(c, 3, cz + 6, PO)
    v.entree(c, cz + 8, "south")
    for y in range(1, 9):
        v.pose(c + 7, y, cz, "d:echelle_jaune[facing=east]") if False else v.pose(c - 4, y, cz + 1, "d:echelle_jaune[facing=east]")
    for y in range(1, 8):
        v.pose(c - 5, y, cz + 1, BP) if v.lire(c - 5, y, cz + 1) in (0, 1) else None
    v.pose(c - 4, 7, cz + 1, "d:echelle_jaune[facing=east]"); v.pose(c - 4, 8, cz + 1, "air")
    for x, z in ((c - 6, cz), (c + 6, cz)):
        v.boite(x, 3, z - 1, x, 4, z + 1, "glass_pane")
    meubler(v, c, 1, cz, """
        -2 -4 s baie_serveurs ; -1 -4 s t5_baie_serveurs_ouverte ; 0 -4 s baie_serveurs_eteinte ; 1 -4 s pupitre_commande ; 4 -1 o t5_caisse_transmissions ; 4 1 o t5_table_tactique ; -4 -1 e t5_classeur_ouvert ; 2 3 n t6_station_satellite ; -2 3 n t4_bobine_cable
        3 -2 o armoire_electrique ; 0 0 s cables_au_sol ; 1 2 s chaise_bureau_renversee ; -1 1 s papiers_au_sol""")
    v.pose(c, 6, cz, "") if False else v.meuble(c, 5, cz - 1, "neon_plafonnier", "south") if False else v.pose(c + 1, 6, cz, "d:lampe_suspendue[taille=moyen]")
    v.conteneur(c + 4, 8, cz + 2, "t5_poste_observation", "south"); v.conteneur(c - 3, 8, cz - 4, "t5_caisse_optiques", "north")
    neige(v, 0, 0, v.l - 1, v.p - 1, 7, 0.35, 3)
