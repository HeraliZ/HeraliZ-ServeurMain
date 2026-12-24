"""Base arctique : dôme radar (coupole posée sur son local technique) ; un trou de tempête en haut de la coupole."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _arctique import *  # noqa: F401,F403,E402
from arctique_commandement import octo  # noqa: E402
from registre import batiment  # noqa: E402


COUPOLE = "quartz_pillar"


@batiment("arctique_dome", "arctique", (29, 34, 38), niveau=5, zones=("arctique",), cave=8, unique=True, variantes=2,
          note="dôme radar : local électronique, escalier, coupole avec sa grande antenne, trou de tempête")
def arctique_dome(v, alea, o):
    v.notes["sol"] = "pilotis"
    c, y = 14, PONT
    S = octo(c, c, 9, 5)
    coque_forme(v, S, y, 3)
    colonne(v, bord_de(S), y + 4, y + 4, PO)
    pieds(v, S, y, 5)
    # ------------------------------------------------------------------ coupole
    cy, R = y + 11.5, 9.0
    for yy in range(y + 6, int(cy + R) + 1):
        for x in range(c - 10, c + 11):
            for z in range(c - 10, c + 11):
                d = math.sqrt((x - c) ** 2 + (z - c) ** 2 + (yy - cy) ** 2)
                if d < R + 0.35:
                    a = math.degrees(math.atan2(z - c, x - c)) % 60
                    if d >= R - 0.75:
                        rib = (min(a, 60 - a) * math.pi / 180 * math.hypot(x - c, z - c) < 0.55 and yy < cy + 7.5) or yy in (int(cy), int(cy) + 5)
                        v.pose(x, yy, z, PG if rib else COUPOLE)
                    else:
                        v.pose(x, yy, z, "air")
    f = y + 8                                                            # plancher de la coupole
    for x in range(c - 8, c + 9):
        for z in range(c - 8, c + 9):
            if (x - c) ** 2 + (z - c) ** 2 + (f - cy) ** 2 < (R - 0.6) ** 2:
                v.pose(x, f, z, TL)
                for yy in (f - 1, f - 2):
                    if v.lire(x, yy, z) == 1:
                        v.pose(x, yy, z, PG)
    # ------------------------------------------------------------------ antenne : socle, fourche, parabole de 11 de large, source sur trépied
    v.boite(c - 1, f + 1, c - 1, c + 1, f + 1, c + 1, PG)
    v.boite(c, f + 2, c, c, f + 4, c, PG)
    az, el = math.radians(-40), math.radians(38)
    ax = np.array([math.cos(el) * math.cos(az), math.sin(el), math.cos(el) * math.sin(az)])
    s0 = np.array([c, f + 4.6, c]) - ax * 0.4
    for x in range(c - 7, c + 8):
        for yy in range(f + 2, f + 13):
            for z in range(c - 7, c + 8):
                p = np.array([x, yy, z]) - s0
                t = float(p @ ax)
                r2 = float(p @ p) - t * t
                if r2 <= 5.2 ** 2 and abs(t - r2 / 14.0) < 0.62 and v.lire(x, yy, z) in (0, 1):
                    v.pose(x, yy, z, TB)
    q = s0 + ax * 3.6
    v.pose(*(int(round(k)) for k in q), PR)
    for k in (1.6, 2.6):
        r = s0 + ax * k
        w = tuple(int(round(a)) for a in r)
        if v.lire(*w) == 1:
            v.pose(*w, "chain[axis=y]")
    # ------------------------------------------------------------------ local technique : baies, console, escalier vers la coupole
    etage(v, c - 7, y, c - 7, [
        "    .......    ",
        "   .........   ",
        "  ...........  ",
        " ............. ",
        "...............",
        "...............",
        "...............",
        "...............",
        "...............",
        "...............",
        "...............",
        " ............. ",
        "  ...........  ",
        "   .........   ",
        "    .......    "], sol=TL, plafond=None)
    v.volee(c - 4, y + 1, c + 4, "north", 8, "d:tole_larmee_escalier", 2, sous=PB)
    for z in range(c - 3, c + 5):
        for x in (c - 4, c - 3):
            for yy in range(y + 4, f + 4):
                if yy > y + 1 + (c + 4 - z) and (x - c) ** 2 + (z - c) ** 2 + (yy - cy) ** 2 < (R - 0.7) ** 2 or yy <= y + 6 and yy > y + 1 + (c + 4 - z):
                    v.pose(x, yy, z, "air")
    for z in range(c - 2, c + 5):
        if v.nom_de(c - 2, f, z).endswith("tole_larmee"):
            garde(v, c - 2, f + 1, z, "o")
    # ------------------------------------------------------------------ portes, escalier, fenêtres
    passage_porte(v, c + 1, y + 1, c + 9, "s", "d:porte_arctique", cadre=PO)
    escalier_metal(v, c + 1, 0, c + 10, "s", y, 1, 2)
    v.entree(c + 1, c + 18, "south")
    passage_porte(v, c + 9, y + 1, c, "e", "d:porte_arctique")
    v.notes["ports"] = [{"p": [c + 10, y, c], "face": "east"}]
    fenetre(v, c + 1, y + 2, c - 9, "n", 3); fenetre(v, c - 9, y + 2, c - 1, "o", 3)
    # ------------------------------------------------------------------ trou de tempête au nord-est, neige dessous
    h = np.array([c + 5.0, cy + 6.5, c - 3.0])
    for yy in range(int(cy), int(cy + R) + 1):
        for x in range(c, c + 10):
            for z in range(c - 9, c + 4):
                if v.lire(x, yy, z) > 1 and np.linalg.norm(np.array([x, yy, z]) - h) < 2.9 + alea.normal() * 0.35 and \
                        math.sqrt((x - c) ** 2 + (z - c) ** 2 + (yy - cy) ** 2) >= R - 0.8:
                    v.pose(x, yy, z, "air")
    for x in range(c, c + 8):
        for z in range(c - 7, c + 4):
            d = math.hypot(x - c - 4.5, z - c + 2.5)
            if d < 4 and v.lire(x, f + 1, z) == 1 and v.lire(x, f, z) > 1:
                n = int(8 - 2 * d + alea.normal())
                if n > 0:
                    v.pose(x, f + 1, z, "snow[layers=%d]" % min(n, 7))
    # ------------------------------------------------------------------ meubles
    meubler(v, c, y + 1, c, """
        -3 -7 s baie_serveurs ; -2 -7 s baie_serveurs_ouverte ; 3 -7 s t6_baie_serveurs ; 4 -6 s baie_serveurs_eteinte ; 5 -5 s armoire_electrique ; -4 -6 s armoire_electrique_ouverte
        -7 -1 e console_radar ; -6 -2 o chaise_bureau ; 7 -3 o pupitre_commande ; 6 -4 e chaise_bureau_renversee ; 7 2 o t5_caisse_transmissions ; 7 3 o t5_bloc_batteries ; 6 4 o t4_bobine_cable
        2 -1 s table_tactique ; 0 -3 s cables_au_sol ; 1 2 s papiers_au_sol ; -7 -3 e t4_caisse_radio ; 3 6 n t4_caisse_genie ; -1 7 n d:extincteur_mural ; 5 4 n t5_caisse_optiques ; 4 5 n casier_militaire""")
    for x, z in ((c + 3, c - 3), (c + 3, c + 4), (c - 2, c - 5)):
        v.meuble(x, y + 3, z, "neon_plafonnier", "south")
    meubler(v, c, f + 1, c, "4 5 n t6_station_satellite ; -5 -4 e t5_sac_radio ; 5 4 o t4_caisse_genie ; -2 6 n d:caisse_materiel_polaire ; 1 7 n t5_poste_observation ; 0 -6 s armoire_electrique ; 2 5 n cables_au_sol")
    for x, z in ((c - 3, c - 5), (c + 2, c + 6)):
        v.pose(x, f + 3, z, "d:lampe_urgence") if False else None
    neige(v, 0, 0, 28, 37, y + 5, 0.5, 3, sauf=[(c - 9, c - 9, c + 9, c + 9)])
