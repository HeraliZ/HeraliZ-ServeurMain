"""Base arctique, petits lieux : igloo, camp de tentes d'expédition, refuge « pomme » rouge, poste de garde, mât radio haubané."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _arctique import *  # noqa: F401,F403,E402
from registre import batiment  # noqa: E402


@batiment("arctique_igloo", "arctique", (17, 10, 21), niveau=4, zones=("arctique",), cave=3, variantes=2, note="grand igloo, tunnel d'entrée coudé, bat-flanc de glace et peaux ; un coffre bien garni")
@eclaire("c:ampoule_fil", 6)
def arctique_igloo(v, alea, o):
    v.notes["sol"] = "enterre"
    cx, cz, R = 8, 8, 6.6
    b = bruit(v, (v.h, v.p, v.l), 1.8)
    for x in range(v.l):
        for z in range(v.p):
            r = math.hypot(x - cx, z - cz)
            if r < R:
                v.pose(x, 0, z, TASSEE); v.boite(x, -2, z, x, -1, z, "packed_ice")
            for y in range(1, 8):
                d = math.sqrt((x - cx) ** 2 + (z - cz) ** 2 + ((y - 0.2) * 1.12) ** 2)
                if d < R:
                    v.pose(x, y, z, "air" if d < R - 1.15 else ("packed_ice" if b[y, z, x] > 1.0 else NEIGE))
    # tunnel d'entrée, une marche plus bas, voûté
    for z in range(cz + 5, cz + 12):
        for x in range(cx - 2, cx + 3):
            v.pose(x, 0, z, TASSEE)
            v.boite(x, 1, z, x, 3 if abs(x - cx) < 2 else 2, z, NEIGE)
        v.vide(cx - 1 + 1, 1, z, cx, 2, z)
        v.vide(cx - 1, 1, z, cx, 2, z)
        v.boite(cx - 2, 1, z, cx - 2, 2, z, NEIGE)
        v.pose(cx - 1, 3, z, "d:tole_larmee_dalle[type=bottom]") if False else None
    v.boite(cx - 2, 1, cz + 11, cx - 2, 3, cz + 11, "packed_ice"); v.boite(cx + 1, 1, cz + 11, cx + 1, 3, cz + 11, "packed_ice"); v.boite(cx - 2, 3, cz + 11, cx + 1, 3, cz + 11, "packed_ice")
    v.entree(cx, cz + 12, "south")
    # fenêtre de glace claire, trou de fumée
    for x, y, z in ((cx + 5, 3, cz - 1), (cx + 5, 3, cz)):
        v.pose(x, y, z, "ice")
    # bat-flanc au fond, peaux, foyer
    for x in range(cx - 4, cx + 5):
        for z in range(cz - 5, cz - 2):
            if v.lire(x, 1, z) == 1:
                v.pose(x, 1, z, NEIGE)
                if v.lire(x, 2, z) == 1:
                    v.pose(x, 2, z, ("brown_carpet", "white_carpet", "gray_carpet")[int(alea.integers(0, 3))] if z > cz - 5 else "air")
    meubler(v, cx, 1, cz, """
        0 1 s =c:rechaud ; -4 0 e t4_paquetage ; 4 0 o t5_caisse_optiques ; -3 3 e d:caisse_materiel_polaire ; 3 3 o t3_ratelier_chasse ; -4 -1 e nourriture4_loot_nourriture_3 ; 4 1 o t3_sac_chasse""")
    v.vide(cx - 2, 2, cz - 3, cx - 1, 2, cz - 3); v.conteneur(cx - 2, 2, cz - 4, "t5_sac_radio", "south", forcer=True) if False else None
    v.pose(cx + 1, 5, cz, "d:lanterne_fer[facing=south,pose=plafond]") if v.lire(cx + 1, 6, cz) > 1 else None
    v.pose(cx + 3, 1, cz + 9, "d:skis_croises[facing=south]"); v.pose(cx - 4, 1, cz + 9, "d:traineau[facing=south]") if v.lire(cx - 4, 1, cz + 9) == 0 else None
    # congères autour
    n = bruit(v, (v.p, v.l), 3.0)
    for x in range(v.l):
        for z in range(v.p):
            r = math.hypot(x - cx, z - cz)
            if R - 0.6 <= r < R + 1.9 and v.lire(x, 1, z) == 0 and not (abs(x - cx) < 4 and z > cz + 4):
                v.pose(x, 1, z, "snow[layers=%d]" % int(max(1, min(7, (R + 1.9 - r) * 3 + n[z, x]))))


def tente_pyramide(v, cx, cz, r, h, mat, porte="s"):
    """Tente d'expédition pyramidale (toile orange), ouverte d'un côté ; piquets et haubans."""
    for y in range(1, h + 1):
        q = r * (1 - (y - 1) / h)
        for x in range(cx - r, cx + r + 1):
            for z in range(cz - r, cz + r + 1):
                m = max(abs(x - cx), abs(z - cz))
                if m <= round(q):
                    v.pose(x, y, z, mat if m >= round(q) - 0.01 else "air")
    f = FA[porte]
    dx, dz = VEC[f]
    for k in (r, r - 1):
        v.vide(cx + dx * k, 1, cz + dz * k, cx + dx * k, 2, cz + dz * k)


@batiment("arctique_campement", "arctique", (37, 12, 31), niveau=4, zones=("arctique",), cave=2, variantes=2, note="camp d'expédition : deux tentes pyramides, une grande tente de réunion, traîneaux, foyer, fanions")
@eclaire("c:ampoule_fil", 6)
def arctique_campement(v, alea, o):
    v.notes["sol"] = "enterre"
    # grande tente tunnel (toile kaki), le long du nord
    x0, x1, z0, z1 = 4, 19, 4, 12
    for x in range(x0, x1 + 1):
        for i in range(5):
            y = 1 + i
            for z, f in ((z0 + i, "s"), (z1 - i, "n")):
                if i < 4:
                    v.pose(x, y, z, "d:bache_kaki") if i == 0 else v.pose(x, y, z, st("d:bache_kaki_escalier", f))
                    if i == 0:
                        v.pose(x, 2, z, st("d:bache_kaki_escalier", f)) if False else None
        v.pose(x, 5, z0 + 4, "d:bache_kaki_dalle[type=bottom]")
        for z in range(z0 + 1, z1):
            v.pose(x, 0, z, "spruce_planks")
            for y in range(1, 5):
                if v.lire(x, y, z) == 0:
                    v.pose(x, y, z, "air")
    for x in (x0, x1):                                                   # pignons de toile, ouverts au milieu
        for z in range(z0 + 1, z1):
            for y in range(1, 5):
                if v.lire(x, y, z) == 1 and not (abs(z - (z0 + 4)) < 1 and y < 3):
                    v.pose(x, y, z, "d:bache_kaki")
    for x in (x0 + 5, x0 + 10):
        v.boite(x, 1, z0 + 4, x, 4, z0 + 4, "spruce_fence")
    v.entree(x1 + 2, z0 + 4, "east"); v.entree(x0 - 2, z0 + 4, "west", principale=False)
    meubler(v, 0, 1, 0, """
        7 6 s t4_lit_picot ; 10 6 s t4_lit_picot ; 13 6 s table_tactique ; 16 6 s t5_caisse_transmissions ; 6 10 n t4_lit_picot ; 8 10 n t4_cantine ; 10 10 n t4_norvegiens_cuisine ; 12 10 n =c:rechaud ; 15 10 n t5_cantine_onu ; 17 10 n t4_sac_eau ; 13 7 n chaise_bois ; 11 9 s papiers_au_sol""")
    v.pose(8, 4, 8, "d:lanterne_fer[facing=south,pose=plafond]") if v.lire(8, 5, 8) > 1 else None
    # deux tentes pyramides orange
    for cx, cz, porte in ((26, 9, "s"), (32, 17, "o")):
        for x in range(cx - 2, cx + 3):
            for z in range(cz - 2, cz + 3):
                v.pose(x, 0, z, "spruce_planks") if max(abs(x - cx), abs(z - cz)) < 3 else None
        tente_pyramide(v, cx, cz, 3, 6, "orange_wool" if False else PO, porte)
    meubler(v, 0, 1, 0, "25 8 s t4_paquetage ; 27 8 s t5_caisse_optiques ; 33 16 o t4_sac_infirmier ; 33 18 o t4_rations")
    # troisième tente : effondrée sous la neige
    n = bruit(v, (v.p, v.l), 3.0)
    for x in range(6, 14):
        for z in range(18, 25):
            h = 2.6 - 0.62 * math.hypot(x - 9.5, z - 21) + n[z, x] * 0.35
            if h > 0.2:
                v.pose(x, 1, z, PO if h > 0.9 and n[z, x] < 0.2 else NEIGE if h > 0.9 else "snow[layers=%d]" % max(1, int(h * 8)))
                if h > 1.4:
                    v.pose(x, 2, z, "snow[layers=%d]" % int(min(7, (h - 1) * 6)))
    v.pose(13, 1, 21, "air") if v.lire(13, 1, 21) > 1 else None
    v.conteneur(14, 1, 21, "t5_sac_parachute", "east")
    # foyer, sièges, traîneaux, caisses, fanions
    meubler(v, 0, 1, 0, """
        20 19 s =c:baril_feu ; 18 19 e d:caisse_materiel_polaire ; 22 19 o d:caisse_materiel_polaire ; 20 21 n t4_caisse_bois_longue ; 24 22 e d:traineau ; 27 23 s d:motoneige ; 17 24 s d:skis_croises ; 22 9 o t4_jerricans
        30 25 n t6_station_satellite ; 28 25 n antenne_mobile ; 4 15 s balise_polaire ; 16 27 s balise_polaire ; 34 23 s balise_polaire ; 33 5 s balise_polaire ; 22 14 s balise_polaire ; 20 24 s t4_caisse_fumigenes""")
    for x in range(v.l):
        for z in range(v.p):
            r = min(abs(z - z0), abs(z - z1)) if x0 - 1 <= x <= x1 + 1 else 9
            if v.lire(x, 1, z) == 0 and r <= 2 and (z < z0 or z > z1):
                v.pose(x, 1, z, "snow[layers=%d]" % int(max(1, min(7, 5 - r * 2 + n[z, x]))))


@batiment("arctique_pomme", "arctique", (11, 11, 13), niveau=4, zones=("arctique",), cave=3, variantes=3, note="refuge rouge en coque ronde sur quatre pieds : deux couchettes, un poêle, une radio")
@eclaire("c:ampoule_fil", 6)
def arctique_pomme(v, alea, o):
    v.notes["sol"] = "pilotis"
    c, cy, R = 5, 5.0, 4.4
    for x in range(v.l):
        for z in range(v.p):
            for y in range(2, 11):
                d = math.sqrt((x - c) ** 2 + (z - c) ** 2 + ((y - cy) * 1.12) ** 2)
                if d < R + 0.1:
                    v.pose(x, y, z, "air" if d < R - 0.85 else PR)
    for x in range(v.l):
        for z in range(v.p):
            if math.hypot(x - c, z - c) < R - 0.9 and v.lire(x, 3, z) in (1,) or math.hypot(x - c, z - c) < 3.3:
                v.pose(x, 2, z, PG if v.lire(x, 2, z) else 0) if v.lire(x, 2, z) > 1 else None
                v.pose(x, 3, z, "spruce_planks")
                v.pose(x, 4, z, "air") if v.lire(x, 4, z) != 1 and math.hypot(x - c, z - c) < 3.0 else None
    for x, z in ((c - 2, c - 2), (c + 2, c - 2), (c - 2, c + 2), (c + 2, c + 2)):
        v.boite(x, -3, z, x, 2, z, "d:panneau_polaire_gris_mur"); v.boite(x, -3, z, x, 0, z, BP)
    v.vide(c, 4, c + 3, c, 5, c + 4); v.pose(c, 3, c + 4, PR); v.pose(c, 3, c + 3, "spruce_planks")
    v.porte(c, 4, c + 4, "d:porte_chalet_isolee" if False else "d:porte_arctique", "south")
    for n, y in enumerate((3, 2, 1)):
        for x in (c, c + 1):
            v.pose(x, y, c + 5 + n, st("d:tole_larmee_escalier", "n")) if x == c else None
    v.entree(c, c + 7, "south")
    for x, y, z in ((c - 4, 5, c), (c + 4, 5, c), (c, 5, c - 4)):
        v.pose(x, y, z, "glass_pane")
    choix = (("t5_caisse_optiques", "t4_rations"), ("t5_sac_radio", "t4_sac_infirmier"), ("t6_valise_drone", "t4_paquetage"))[int(alea.integers(0, 3))]
    meubler(v, c, 4, c, "-1 -2 s t4_lit_picot ; 2 0 o %s ; -2 1 e %s ; 2 1 o d:poele_a_bois_arctique ; -2 -1 e d:radio_militaire" % choix) if False else \
        meubler(v, c, 4, c, "-1 -2 s t4_cantine ; 1 -2 s d:radio_militaire ; 2 1 o %s ; -2 0 e %s ; 2 -1 o d:poele_a_bois_arctique ; 0 -2 s table_chevet" % choix)
    v.pose(c, 7, c, "c:ampoule_fil")
    v.boite(c + 2, 9, c + 1, c + 2, 10, c + 1, "d:gaine_calorifugee")
    neige(v, 0, 0, v.l - 1, v.p - 1, 5, 0.6, 3)


@batiment("arctique_garde", "arctique", (25, 14, 19), niveau=5, zones=("arctique",), cave=4, variantes=2, note="poste de garde à l'entrée de la piste : guérite sur pilotis bas, barrière, sacs de sable, projecteur")
@eclaire("c:ampoule_fil", 6)
def arctique_garde(v, alea, o):
    # guérite à pans coupés, vitrée sur trois côtés
    S = octogone(7, 7, 4, 2)
    colonne(v, S, -3, 0, BP); colonne(v, S, 1, 1, TL)
    m = bord_de(S)
    colonne(v, m, 2, 2, PB); colonne(v, m, 3, 4, "glass_pane"); colonne(v, m, 5, 5, PR)
    colonne(v, S - m, 2, 5, "air")
    for x, z in m:
        if abs(x - 7) == 4 and abs(z - 7) == 2 or abs(z - 7) == 4 and abs(x - 7) == 2 or abs(x - 7) == 3 and abs(z - 7) == 3:
            v.boite(x, 2, z, x, 4, z, PG)
    G = octogone(7, 7, 5, 3)
    colonne(v, G, 6, 6, PG); arete(v, G, 6, "d:panneau_polaire_gris_escalier", "bottom")
    v.vide(7, 2, 11, 7, 3, 11); v.porte(7, 2, 11, "d:porte_arctique", "south"); v.pose(7, 4, 11, PB)
    v.pose(7, 1, 12, st("d:tole_larmee_escalier", "n")); v.entree(7, 13, "south")
    meubler(v, 7, 2, 7, "-1 -3 s pupitre_commande ; 0 -2 n chaise_bureau ; 3 0 o t5_armoire_armes ; -3 0 e t4_poste_radio ; 3 1 o t4_caisses_munitions ; -3 1 e d:poele_a_bois_arctique ; 2 -2 o t5_poste_observation ; -2 2 n casier_militaire")
    v.pose(7, 5, 7, "c:ampoule_fil")
    v.pose(4, 7, 7, "d:projecteur[facing=west,pose=sol]"); v.pose(9, 7, 5, "d:antenne_parabolique[facing=north]")
    # barrière levante, chicane de sacs de sable et hérissons
    v.pose(13, 1, 13, PG); v.pose(13, 2, 13, PG)
    for i in range(1, 8):
        v.pose(13 + i, 2, 13, "d:barriere_file_attente") if False else v.pose(13 + i, 2, 13, PR if i % 2 else NEIGE) if False else None
        v.pose(13 + i, 2, 13, "lightning_rod[facing=east]")
    v.pose(21, 1, 13, "d:panneau_polaire_gris_mur"); v.pose(21, 2, 13, "d:panneau_polaire_gris_mur")
    meubler(v, 0, 1, 0, """
        14 8 s sacs_sable ; 15 8 s sacs_sable ; 16 8 s sacs_sable ; 17 8 o sacs_sable_angle ; 17 9 o sacs_sable ; 13 8 e sacs_sable_angle ; 15 9 n t5_mitrailleuse_trepied ; 14 10 n t4_caisse_munitions_bois
        20 7 s =u:herisson ; 22 9 s =u:herisson ; 22 16 s =u:herisson ; 12 16 s d:barrage_routier ; 3 14 s balise_polaire ; 23 14 s balise_polaire ; 12 5 s d:fut_gele ; 13 5 s d:fut_gele""")
    n = bruit(v, (v.p, v.l), 3.0)
    for x in range(v.l):
        for z in range(v.p):
            r = math.hypot(x - 7, z - 7)
            if 4.4 < r < 6.2 and v.lire(x, 1, z) == 0 and abs(x - 7) > 1:
                v.pose(x, 1, z, "snow[layers=%d]" % int(max(1, min(6, (6.2 - r) * 3 + n[z, x]))))
    neige(v, 0, 0, 24, 18, 5, 0.6, 3)


@batiment("arctique_mat", "arctique", (21, 46, 21), niveau=4, zones=("arctique",), cave=3, variantes=1, note="mât radio de 40 m haubané, petit abri d'émetteur au pied")
@eclaire("c:ampoule_fil", 6)
def arctique_mat(v, alea, o):
    v.notes["sol"] = "enterre"
    c = 10
    v.boite(c - 2, -3, c - 2, c + 2, 0, c + 2, BP)
    for y in range(1, 41):
        r = 1 if y < 26 else 0
        for x in (c - r, c + r):
            for z in (c - r, c + r):
                v.pose(x, y, z, "d:treillis_rouge")
        if y % 9 == 0 and r:
            v.boite(c - 1, y, c - 1, c + 1, y, c + 1, "d:tole_larmee_dalle[type=top]")
            v.pose(c, y, c + 1, "air")
    for y in range(1, 28):
        v.pose(c, y, c, "d:treillis_rouge") if False else None
        v.pose(c, y, c + 1, "d:echelle_jaune[facing=south]") if False else None
    v.pose(c, 41, c, "lightning_rod[facing=up]")
    for y, f, dx, dz in ((20, "south", 0, 2), (23, "east", 2, 0), (30, "north", 0, -1), (33, "west", -1, 0), (36, "south", 0, 1)):
        v.pose(c + dx, y, c + dz, "d:antenne_parabolique[facing=%s]" % f)
        if abs(dx) + abs(dz) == 2:
            v.pose(c + dx // 2, y, c + dz // 2, "d:treillis_rouge")
    for sx, sz in ((-1, -1), (1, -1), (-1, 1), (1, 1)):                  # massifs des haubans
        v.boite(c + sx * 9, -2, c + sz * 9, c + sx * 9, 1, c + sz * 9, BP)
    # abri de l'émetteur
    v.piece(c + 3, 0, c - 1, c + 7, 4, c + 3, mur=PB, sol=TL, plafond=PG)
    v.boite(c + 3, -2, c - 1, c + 7, -1, c + 3, BP)
    arete(v, rect(c + 3, c - 1, c + 7, c + 3), 4, "d:panneau_polaire_gris_escalier", "bottom")
    v.porte(c + 5, 1, c + 3, "b:metal_door", "south"); v.pose(c + 5, 3, c + 3, PO); v.entree(c + 5, c + 5, "south")
    meubler(v, c, 1, c, "4 0 s t5_caisse_transmissions ; 5 0 s armoire_electrique ; 6 0 s t6_brouilleur ; 4 2 e t4_caisse_radio ; 6 2 o t4_bobine_cable".replace("6 0 s t6_brouilleur ; ", "6 0 s t5_caisse_transmissions ; "))
    v.pose(c + 5, 3, c + 1, "c:ampoule_fil")
    neige(v, c + 2, c - 2, c + 8, c + 4, 3, 0.7, 3)


@batiment("arctique_conteneurs", "arctique", (35, 11, 21), niveau=4, zones=("arctique",), cave=3, variantes=3, note="parc à conteneurs et à fûts sur un remblai de neige : deux conteneurs ouverts, l'un aménagé en atelier")
def arctique_conteneurs(v, alea, o):
    v.notes["sol"] = "enterre"
    n = bruit(v, (v.p, v.l), 4.0)
    for x in range(1, v.l - 1):
        for z in range(1, v.p - 1):
            b = min(x - 1, z - 1, v.l - 2 - x, v.p - 2 - z) + n[z, x] * 0.8
            if b >= 2:
                v.pose(x, 1, z, TASSEE)
            elif b > 0:
                v.pose(x, 1, z, "snow[layers=%d]" % int(max(1, min(7, b * 4))))

    def boite(x, y, z, l, col, sens, ouvert=False):
        """Conteneur de 3 de large (dehors), long de l, portes au bout est (e) ou sud (s)."""
        L, P = (l, 4) if sens == "e" else (4, l)
        for a in range(L):
            for c in range(P):
                for h in range(4):
                    if a in (0, L - 1) or c in (0, P - 1) or h in (0, 3):
                        long_ = sens == "e"
                        f = "south" if long_ else "east"
                        v.pose(x + a, y + h, z + c, "d:conteneur_paroi_%s[facing=%s]" % (col, f))
                    elif ouvert:
                        v.pose(x + a, y + h, z + c, "air")
        for k in range(4):
            for h in range(4):
                q = (x + L - 1, y + h, z + k) if sens == "e" else (x + k, y + h, z + P - 1)
                v.pose(*q, "d:conteneur_porte_%s[facing=%s]" % (col, FA[sens]))
        if ouvert:
            for k in (1, 2):
                for h in (1, 2):
                    q = (x + L - 1, y + h, z + k) if sens == "e" else (x + k, y + h, z + P - 1)
                    v.pose(*q, "air")
    boite(4, 2, 3, 9, "gris", "e", True)
    boite(4, 6, 3, 9, "blanc", "e")
    boite(4, 2, 9, 9, "orange", "e")
    boite(18, 2, 3, 10, "blanc", "s", True)
    boite(23, 2, 3, 10, "gris", "s")
    v.pose(12 + 1, 2, 4, st("d:tole_larmee_escalier", "o")); v.pose(13, 2, 5, st("d:tole_larmee_escalier", "o"))
    v.pose(19, 2, 13, st("d:tole_larmee_escalier", "n")); v.pose(20, 2, 13, st("d:tole_larmee_escalier", "n"))
    v.entree(20, 19, "south", 2)
    choix = (("t5_etagere_polaire", "t6_caisse_scellee"), ("t5_etagere_militaire", "t5_caisse_nrbc"), ("t5_etagere_polaire_penchee", "t5_caisse_optiques"))[int(alea.integers(0, 3))]
    meubler(v, 0, 3, 0, "6 4 s etagere_polaire ; 9 4 s %s ; 5 5 e %s ; 19 5 s t4_etabli_outils ; 20 9 o t4_caisse_genie ; 19 10 e d:poele_a_bois_arctique ; 20 7 o chaise_bois_renversee" % choix)
    v.pose(8, 4, 5, "c:ampoule_fil") if v.lire(8, 4, 5) == 1 else None
    v.pose(19, 4, 8, "c:ampoule_fil") if v.lire(19, 4, 8) == 1 else None
    for x in range(28, 32):
        for z in (5, 6, 8, 9, 11, 12):
            if alea.random() < 0.75:
                v.pose(x, 2, z, "d:fut_gele[facing=%s]" % ("south", "east")[int(alea.integers(0, 2))])
    meubler(v, 0, 2, 0, "5 15 s d:caisse_materiel_polaire ; 6 15 s d:caisse_materiel_polaire ; 8 15 s t5_palette_largage ; 11 16 n t4_caisse_bois_longue ; 15 15 s touret_cable ; 24 16 s d:traineau ; 29 15 s t4_futs")
    hors_circulation(v, 3, 6, 2, 30, 10, 14)
    neige(v, 0, 0, v.l - 1, v.p - 1, 4, 0.6, 4)
