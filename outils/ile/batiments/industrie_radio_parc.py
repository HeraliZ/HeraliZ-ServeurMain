"""Parc d'attractions de la zone irradiée : grande roue, autos tamponneuses, carrousel, petites montagnes russes, entrée à guichets, baraques."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _industrie import *  # noqa: F401,F403,E402

BET, SOMBRE, CLAIR, BLANC, BLEU, ROUGE, JAUNE = "d:beton_banche", "polished_deepslate", "d:beton_piste", "d:enduit_blanc", "d:beton_peint_bleu", "d:panneau_polaire_rouge", "yellow_terracotta"
PARTIES = [("bas_avant_gauche", 0, 0, 0), ("bas_avant_droite", 1, 0, 0), ("bas_arriere_gauche", 0, 0, -1), ("bas_arriere_droite", 1, 0, -1), ("haut_avant_gauche", 0, 1, 0), ("haut_avant_droite", 1, 1, 0), ("haut_arriere_gauche", 0, 1, -1), ("haut_arriere_droite", 1, 1, -1)]


def nacelle(v, x, y, z, face="south"):
    """Grande nacelle de 2 x 2 x 2 : (x, y, z) = case avant gauche du bas, vue de face."""
    for p, a, b, c in PARTIES:
        d = cellule((a, b, c), face)
        if v.dedans(x + d[0], y + d[1], z + d[2]):
            v.pose(x + d[0], y + d[1], z + d[2], "d:grande_nacelle[facing=%s,partie=%s]" % (face, p))


def trait(x0, y0, x1, y1):
    """Cases d'un segment, liées par les côtés (pas de coin à coin)."""
    n = int(max(abs(x1 - x0), abs(y1 - y0)) * 2) or 1
    out = []
    for k in range(n + 1):
        q = (int(round(x0 + (x1 - x0) * k / n)), int(round(y0 + (y1 - y0) * k / n)))
        if out and q == out[-1]:
            continue
        if out and q[0] != out[-1][0] and q[1] != out[-1][1]:
            out.append((q[0], out[-1][1]))
        out.append(q)
    return out


@batiment("radio_grande_roue", "loisir", (39, 38, 21), niveau=5, zones=("radio",), cave=3, unique=True, note="grande roue arrêtée depuis l'évacuation : nacelles jaunes, une par terre, échelle de service jusqu'au moyeu puis au sommet")
def radio_grande_roue(v, alea, o):
    cx, yc, za, zb, R = 19, 18, 8, 11, 13                             # deux jantes parallèles (z = za et zb), les nacelles pendent entre les deux
    dalle = rect(4, 2, 34, 16)
    fond(v, dalle, 2, BET, CLAIR)
    # quai d'embarquement (plancher 2) et ses marches
    quai = rect(cx - 7, za - 1, cx + 7, zb + 2)
    for x, z in quai:
        v.pose(x, 1, z, BET), v.pose(x, 2, z, "d:tole_larmee")
    for x, f in ((cx - 9, "east"), (cx + 9, "west")):
        for z in range(za, zb + 2):
            for i in range(2):
                X = x + i * (1 if f == "east" else -1)
                v.pose(X, 1 + i, z, "d:tole_larmee_escalier[facing=%s]" % f)
                if i:
                    v.pose(X, 1, z, BET)
    # deux jantes lisses à seize pans, rayons droits et haubans fins ; le centre est au coin (cx, yc)
    for z in (za, zb):
        jante(v, cx, yc, z, 2, 2, 5, treillis), jante(v, cx, yc, z, 1, 1, 2, poutre)
        for k in range(1, R):
            for x, y, p in ((cx + k, yc, "plate_bas"), (cx - 1 - k, yc, "plate_bas"), (cx, yc + k, "droite_bord"), (cx, yc - 1 - k, "droite_bord")):
                poutre(v, x, y, z, "east", p, 1, "acier", (False, False))
        for f, x in (("east", cx), ("west", cx - 1)):
            poutre(v, x, yc, z, f, "1x1", 8, "acier", (False, False)), cable(v, x, yc, z, f, "1x2", 11), cable(v, x, yc, z, f, "2x1", 11)
        for f, s in (("east", -1), ("west", 1)):                      # moitié basse : les mêmes, qui montent vers le centre
            poutre(v, cx - 8 if s < 0 else cx + 7, yc - 8, z, f, "1x1", 8, "acier", (False, False))
            cable(v, cx - 12 if s < 0 else cx + 11, yc - 6, z, f, "1x2", 12), cable(v, cx - 6 if s < 0 else cx + 5, yc - 12, z, f, "2x1", 12)
        for x, y in rond(cx - .5, yc - .5, 1.6):
            v.pose(x, y, z, JAUNE)
    for z in range(za - 3, zb + 4):                                   # essieu
        for a in (-1, 0):
            for q in (-1, 0):
                if v.libre(cx + a, yc + q, z):
                    v.pose(cx + a, yc + q, z, "d:carlingue_grise")
    # nacelles : une manque, une autre est posée au quai, porte ouverte
    for k in range(12):
        t = math.radians(270 + 30 * k)
        px, py = cx + R * math.cos(t), yc + R * math.sin(t)
        x, y = int(round(px)) - 1, int(round(py)) - 2
        if k == 2:
            continue
        nacelle(v, x, y, zb - 1)
    # pieds en A des deux côtés, doubles, entretoises
    for z in (za - 3, zb + 3):
        for k in (0, 1):
            poutre(v, cx - 9 - k, 0, z, "east", "2x1", 17 + k, "acier", (True, False)), poutre(v, cx + 8 + k, 0, z, "west", "2x1", 17 + k, "acier", (True, False))
        for y, l in ((8, 5), (13, 2)):
            for x in range(cx - l, cx + l):
                poutre(v, x, y, z, "east", "plate", 1, "acier", (False, False))
        for s in (-1, 0):
            v.boite(cx + s * 11 + (0 if s else 8), -2, z, cx + s * 11 + (2 if s else 10), 0, z, SOMBRE)
    # échelle de service : derrière, jusqu'au moyeu ; puis le long du rayon qui monte, jusqu'au sommet
    zl = za - 4
    for y in range(1, yc - 1):
        v.pose(cx, y, zl, TREILLIS), v.pose(cx, y, zl - 1, "d:echelle_jaune[facing=north]")
    for x in (cx - 1, cx, cx + 1):
        for z in (zl - 1, zl, zl + 1):
            if v.libre(x, yc - 2, z) and (x, z) != (cx, zl - 1):
                v.pose(x, yc - 2, z, "d:tole_larmee")
    v.pose(cx, yc - 2, zl - 1, "d:echelle_jaune[facing=north]")
    pl = {(cx + a, zl + b) for a in (-2, -1, 0, 1, 2) for b in (-1, 0)} | {(cx + 2, zl + 1), (cx + 3, zl + 1), (cx + 3, zl), (cx + 3, zl + 2), (cx + 2, zl + 2)}
    for x, z in pl:
        if v.libre(x, yc - 2, z) or "echelle" in v.nom_de(x, yc - 2, z) and (x, z) != (cx, zl - 1):
            v.pose(x, yc - 2, z, "d:tole_larmee")
        for y in (yc - 1, yc):
            if v.lire(x, y, z) > 1 and (x, z) != (cx, zl):
                v.pose(x, y, z, "")
    garde(v, pl, yc - 2)
    v.conteneur(cx - 2, yc - 1, zl, "t5_poste_observation", "south")
    # du palier au sommet : échelle le long du rayon vertical, côté nord de la jante
    v.vide(cx + 2, yc - 1, za - 2, cx + 2, yc, za - 1)
    for y in range(yc - 1, yc + R + 1):
        if v.lire(cx + 2, y, za) < 2:
            v.pose(cx + 2, y, za, TREILLIS)
        v.pose(cx + 2, y, za - 1, "d:echelle_jaune[facing=north]")
    som = rect(cx - 1, za - 1, cx + 3, zb)
    for x, z in som:
        if (x, z) != (cx + 2, za - 1):
            v.pose(x, yc + R + 1, z, "d:tole_larmee")
        else:
            v.pose(x, yc + R + 1, z, "d:echelle_jaune[facing=north]")
    garde(v, som, yc + R + 1)
    v.conteneur(cx, yc + R + 2, zb, "t6_caisse_scellee", "north"), v.conteneur(cx + 1, yc + R + 2, zb, "t5_mitrailleuse_trepied", "north") if False else None
    v.pose(cx + 2, yc + R + 2, zb, "d:jonchee[taille=petit]")
    # au sol : nacelle tombée, cabine de commande, grillage, file d'attente, bancs
    nacelle(v, 29, 1, 14, "east")
    tas(v, 31, 1, 12, 1.8, 1.2, "d:tole_grise", garder=0)
    b = [(x, z) for x in range(5, 10) for z in range(12, 16)]
    for x, z in b:
        bord = x in (5, 9) or z in (12, 15)
        v.pose(x, 0, z, "d:linoleum_gris")
        for y in (1, 2, 3):
            v.pose(x, y, z, "air" if not bord else BLANC if y != 2 or (x in (5, 9) and z in (12, 15)) else "glass_pane")
        v.pose(x, 4, z, SOMBRE)
    for x in range(4, 11):
        for z in range(11, 17):
            if v.dedans(x, 4, z) and v.libre(x, 4, z):
                v.pose(x, 4, z, "polished_deepslate_slab[type=top]")
    v.porte(7, 1, 15, "birch_door", "south"), v.meuble(6, 1, 13, "pupitre_commande_eteint", "south"), v.conteneur(8, 1, 14, "t5_caisse_transmissions", "west")
    for x in range(4, 35):
        if not 16 <= x <= 22:
            v.pose(x, 1, 18, "d:balustrade_fer")
    for x in (11, 27):
        for z in (14, 15, 16):
            v.pose(x, 1, z, "d:garde_corps[east=true]")
    for x, z, n, f in ((13, 17, "=d:banc_parc", "south"), (25, 17, "=d:banc_parc_casse", "south"), (33, 5, "l:t4_sac_a_dos", "west"), (6, 4, "l:t5_caisse_nrbc", "south"), (24, 4, "l:t2_caisse_outils", "south"), (31, 3, "=d:tas_fer[taille=moyen]", "south"), (12, 15, "l:t1_poussette", "south")):
        objet(v, x, 1, z, n, f)
    v.conteneur(24, 3, 12, "t4_sac_infirmier", "west")
    v.entree(19, 19), v.entree(2, 9, "west", principale=False)
    machines(v, 0, 3, 0, v.l - 1, v.h - 1, v.p - 1)
    eclairer(v, "d:lampe_suspendue[taille=petit]")


@batiment("radio_autos_tamponneuses", "loisir", (34, 13, 27), niveau=4, zones=("radio",), cave=3, unique=True, note="piste d'autos tamponneuses sous son grand toit, un angle affaissé ; caisse et local du mécanicien")
def radio_autos_tamponneuses(v, alea, o):
    x0, x1, z0, z1 = 3, 30, 3, 21                                     # plateforme ; la piste est à l'intérieur
    fond(v, rect(x0, z0, x1, z1), 3, BET, CLAIR)
    piste = rect(x0 + 3, z0 + 3, x1 - 3, z1 - 3)
    for x, z in rect(x0, z0, x1, z1):
        v.pose(x, 1, z, "spruce_planks" if (x, z) not in piste else "d:carlingue_grise")
        if (x, z) in piste and (x + z // 2) % 9 == 0:
            alea.random()                                             # tirage gardé : piste d'une seule tôle (24/12), le reste du manège ne bouge pas
    for x, z in couronne(rect(x0 - 1, z0 - 1, x1 + 1, z1 + 1)):       # une marche tout autour
        v.pose(x, 1, z, "polished_deepslate_slab[type=bottom]"), v.pose(x, 0, z, CLAIR)
    # butoir autour de la piste, ouvert aux quatre côtés
    for x, z in couronne(rect(x0 + 2, z0 + 2, x1 - 2, z1 - 2)):
        if not (x in (16, 17) or z in (11, 12, 13)):
            v.pose(x, 2, z, "polished_deepslate_slab[type=bottom]")
    # poteaux et toit : bandeau rouge, sous-face en treillis
    pot = [(x, z) for x in (x0 + 1, 12, 21, x1 - 1) for z in (z0 + 1, z1 - 1)] + [(x0 + 1, 12), (x1 - 1, 12)]
    casse = (x1 - 1, z1 - 1)
    for x, z in pot:
        if (x, z) != casse:
            v.boite(x, 2, z, x, 6, z, BLEU)
    bas = lambda x, z: max(0, int(round((x - 21) * .42 + (z - 13) * .5 - 1.2))) if x > 20 and z > 12 else 0  # noqa: E731   l'angle sud-est s'affaisse
    for x, z in rect(x0 - 1, z0 - 1, x1 + 1, z1 + 1):
        k = min(5, bas(x, z))
        bord = x in (x0 - 1, x1 + 1) or z in (z0 - 1, z1 + 1)
        if k >= 5 and alea.random() < .5:
            continue
        v.pose(x, 8 - k, z, "d:tole_grise" if not bord else ROUGE)
        if bord:
            v.pose(x, 7 - k, z, ROUGE)
        elif k == 0 and (x % 5 == 0 or z % 6 == 0):
            v.pose(x, 7, z, TREILLIS)
        elif 0 < k < 5 and k != bas(x - 1, z):
            v.pose(x, 7 - k, z, "d:tole_grise")
    v.pose(casse[0], 2, casse[1], BLEU), v.pose(casse[0] - 1, 2, casse[1] + 1, "d:gravats[taille=grand]")
    # les autos, arrêtées où elles étaient
    for x, z, f in ((8, 8, "east"), (11, 10, "south"), (15, 8, "west"), (19, 9, "south"), (23, 7, "east"), (25, 11, "north"), (9, 14, "north"), (13, 15, "east"), (17, 13, "west"), (20, 16, "north"), (12, 17, "west"), (24, 14, "south")):
        if v.libre(x, 2, z):
            v.pose(x, 2, z, "d:auto_tamponneuse[facing=%s]" % f)
    # caisse et local du mécanicien, au fond
    for x, z in rect(4, 23, 9, 26) if False else ():
        pass
    for x, z in rect(x0 + 5, z0 - 1, x0 + 11, z0 + 2):
        bord = x in (x0 + 5, x0 + 11) or z in (z0 - 1, z0 + 2)
        for y in range(2, 6):
            v.pose(x, y, z, (BLANC if y != 3 or z == z0 - 1 or x in (x0 + 5, x0 + 7, x0 + 9, x0 + 11) else "glass_pane") if bord else "air")
        v.pose(x, 1, z, "d:linoleum_gris"), v.pose(x, 6, z, SOMBRE)
    v.porte(x0 + 11, 2, z0, "birch_door", "east")
    v.conteneur(x0 + 6, 2, z0, "t4_caisse_genie", "south"), v.meuble(x0 + 7, 2, z0, "etabli_outils", "south"), v.meuble(x0 + 9, 2, z0 + 1, "cartons_eventres", "north"), v.conteneur(x0 + 6, 2, z0 + 1, "t2_servante", "south")
    # une auto démontée sur le bord, sacs, lampes
    v.pose(24, 2, 4, "d:auto_tamponneuse[facing=west]"), v.conteneur(26, 2, 4, "t5_caisse_optiques", "south"), v.conteneur(4, 2, 18, "t4_sac_a_dos", "east"), v.conteneur(14, 2, 20, "t4_paquetage", "north"), v.conteneur(28, 2, 16, "t5_bidons_eau_onu", "west") if v.libre(28, 2, 16) else None
    v.pose(18, 2, 20, "d:jonchee[taille=grand]"), v.pose(20, 2, 5, "d:sac_mortuaire[facing=east]")
    for x in (9, 18):
        v.pose(x, 6, 12, "d:lampe_suspendue[taille=grand]") if v.lire(x, 7, 12) > 1 else None
    v.entree(17, 23), v.entree(1, 12, "west", principale=False)
    machines(v, 0, 3, 0, v.l - 1, v.h - 1, v.p - 1)
    eclairer(v, "d:lampe_suspendue[taille=petit]")


@batiment("radio_carrousel", "loisir", (23, 16, 23), niveau=4, zones=("radio",), cave=2, unique=True, note="manège de chevaux de bois sous son toit conique rouge et blanc, un quartier de toile envolé")
def radio_carrousel(v, alea, o):
    c = 11
    fond(v, rond(c, c, 9.6), 2, BET, CLAIR)
    for x, z in rond(c, c, 8.4):
        v.pose(x, 1, z, "spruce_planks")
    for x, z in rond(c, c, 9.4) - rond(c, c, 8.4):
        v.pose(x, 1, z, "spruce_slab[type=bottom]")
    cylindre(v, c, c, 2.2, 2, 7, BLANC, 0)
    cylindre(v, c, c, 2.2, 4, 4, "smooth_quartz"), cylindre(v, c, c, 2.2, 6, 6, JAUNE)
    manque = 5                                                        # quartier de toile envolé
    sect = lambda x, z: int((math.degrees(math.atan2(z - c, x - c)) + 360) % 360 // 30)  # noqa: E731
    for k, r in enumerate((9.4, 8.6, 7.4, 6.0, 4.4, 2.8, 1.2)):
        s = rond(c, c, r) - (rond(c, c, (8.6, 7.4, 6.0, 4.4, 2.8, 1.2, 0)[k] - 1) if k < 6 else set())
        for x, z in s:
            n = sect(x, z)
            if n == manque and k < 4:
                if k == 0 and (x, z) in couronne(s):
                    v.pose(x, 7, z, TREILLIS)
                continue
            v.pose(x, 7 + k, z, "red_wool" if n % 2 else BLANC)
    v.pose(c, 14, c, JAUNE)
    for n in range(12):                                               # mâts du bord et chevaux
        a = math.radians(30 * n + 15)
        if n % 2 == 0:
            x, z = int(round(c + 8 * math.cos(a))), int(round(c + 8 * math.sin(a)))
            for y in range(2, 7):
                v.pose(x, y, z, "d:panneau_polaire_blanc_mur" if "heraliz_decors:panneau_polaire_blanc_mur" in B.DEFS else "polished_deepslate_wall")
        r = 5.6 if n % 2 else 4.6
        x, z = int(round(c + r * math.cos(a))), int(round(c + r * math.sin(a)))
        if n in (4, 9):
            continue
        t = (math.degrees(a) + 90) % 360                              # ils tournent dans le même sens
        f = "south" if 45 <= t < 135 else "west" if 135 <= t < 225 else "north" if 225 <= t < 315 else "east"
        v.pose(x, 2, z, "d:cheval_carrousel[facing=%s]" % f)
        for y in range(3, 7):
            if v.libre(x, y, z):
                v.pose(x, y, z, "iron_bars")
    for x, y, z, n, f in ((c + 4, 2, c - 6, "l:t1_coffre_jouets", "south"), (c - 6, 2, c + 1, "l:t4_sac_a_dos", "east"), (c + 6, 2, c + 2, "l:t5_glaciere_vaccins", "west"), (c + 1, 2, c + 6, "l:t2_sac_sport", "north"), (c - 5, 2, c - 4, "=d:jonchee[taille=grand]", "south")):
        if v.libre(x, y, z):
            objet(v, x, y, z, n, f)
    v.entree(c, 21), v.entree(1, c, "west", principale=False)
    machines(v, 0, 3, 0, v.l - 1, v.h - 1, v.p - 1)


LETTRES = {"P": ("###.", "#..#", "###.", "#...", "#..."), "A": (".##.", "#..#", "####", "#..#", "#..#"), "R": ("###.", "#..#", "###.", "#.#.", "#..#"), "C": (".###", "#...", "#...", "#...", ".###")}


@batiment("radio_parc_entree", "loisir", (31, 15, 13), niveau=4, zones=("radio",), cave=3, unique=True, note="entrée du parc : trois guichets sous un grand portique, passages à barrières, panneau du parc")
def radio_parc_entree(v, alea, o):
    fond(v, rect(1, 2, 29, 10), 2, BET, CLAIR)
    for k, x in enumerate((3, 13, 23)):                               # guichets de 5 x 5
        for a in range(x, x + 5):
            for z in range(3, 8):
                bord = a in (x, x + 4) or z in (3, 7)
                v.pose(a, 0, z, "d:linoleum_gris")
                for y in range(1, 5):
                    v.pose(a, y, z, "air" if not bord else (BET if y == 1 else "glass_pane" if y in (2, 3) and z == 7 and a not in (x, x + 4) and alea.random() > .2 else BLANC))
                v.pose(a, 5, z, SOMBRE)
        v.porte(x + 2, 1, 3, "birch_door", "north")
        for a in (x + 1, x + 3):
            v.meuble(a, 1, 6, "comptoir_accueil", "south")
        v.meuble(x + 2, 1, 5, "chaise_bureau" if k else "chaise_bureau_renversee", "south")
        v.conteneur(x + 1, 1, 4, ("t4_caisse_radio", "t5_coffre_vehicule", "t1_presentoir_journaux")[k], "east")
        v.meuble(x + 3, 1, 4, ("etagere_archives_vide", "cartons_archives", "classeur_ouvert")[k], "west") if k else v.meuble(x + 3, 1, 4, "cartons_eventres", "west")
    # portique
    for x in (2, 12, 18, 28):
        v.boite(x, 1, 8, x, 6, 8, BLEU)
    for x in range(1, 30):
        for z in range(2, 10):
            v.pose(x, 6, z, SOMBRE if z in (2, 9) or x in (1, 29) else "smooth_stone")
        v.pose(x, 7, 9, ROUGE), v.pose(x, 13, 9, ROUGE)
        for y in range(8, 13):
            v.pose(x, y, 9, BLEU)
        if x % 7 == 1:
            v.boite(x, 7, 8, x, 12, 8, TREILLIS)
    x = 6
    for l in "PARC":
        for j, r in enumerate(LETTRES[l]):
            for i, q in enumerate(r):
                if q == "#":
                    v.pose(x + i, 12 - j, 9, "d:panneau_polaire_blanc")
        x += 5
    # barrières de file entre les guichets, tourniquets bloqués
    for x in (8, 10, 12, 18, 20, 22):
        for z in (4, 5, 6):
            if v.libre(x, 1, z):
                v.pose(x, 1, z, "d:garde_corps[%s=true]" % ("west" if x in (8, 18) else "east"))
    for x, z, n, f in ((9, 8, "=d:barrage_routier", "south"), (20, 9, "=u:herisson", "south"), (21, 8, "l:t4_sacs_sable", "south"), (15, 9, "l:t5_kit_decontamination", "south"), (6, 9, "=u:panneau_radiation", "south"), (26, 9, "=d:banc_parc", "south")):
        if v.libre(x, 1, z):
            objet(v, x, 1, z, n, f)
    for x in (9, 20):
        v.pose(x, 5, 5, "d:lampe_urgence")
    v.entree(10, 11), v.entree(10, 1, "north", principale=False)
    machines(v, 0, 3, 0, v.l - 1, v.h - 1, v.p - 1)
    eclairer(v, "d:lampe_suspendue[taille=petit]")


@batiment("radio_stand", "loisir", (11, 8, 9), niveau=4, zones=("radio",), cave=2, note="baraque de fête : tir, confiserie ou loterie (option genre), auvent rayé, comptoir")
def radio_stand(v, alea, o):
    g = o.get("genre", "tir")
    mur = {"tir": BLEU, "confiserie": BLANC, "loterie": "d:bardage_rouge"}[g]
    fond(v, rect(1, 1, 9, 5), 2, BET, "spruce_planks")
    for x, z in rect(1, 1, 9, 5):
        bord = x in (1, 9) or z == 1
        for y in range(1, 5):
            v.pose(x, y, z, mur if bord or z == 5 and (y == 1 and x != 8 or y == 4) else "air")
        v.pose(x, 5, z, "d:tole_grise" if z < 5 else SOMBRE)
        v.pose(x, 6, z, "d:tole_grise_dalle[type=bottom]") if z in (2, 3) else None
    for x in range(1, 10):
        v.pose(x, 4, 6, "d:auvent_toile_rouge[facing=south]")
        v.pose(x, 0, 6, CLAIR), v.pose(x, 0, 7, CLAIR)
    v.pose(8, 1, 5, "air")
    L = {"tir": (("etagere_archives_vide", 2, 2), ("l:t4_ratelier_campagne", 4, 2), ("l:t5_caisse_armes_onu", 7, 2), ("cartons_eventres", 6, 3), ("mannequin", 8, 2)),
         "confiserie": (("l:t1_frigo_boissons", 2, 2), ("etagere_conserves_penchee", 3, 2), ("cuisine_evier", 5, 2), ("cuisine_plaques", 6, 2), ("l:t4_rations", 8, 2), ("poubelle_ville", 2, 3)),
         "loterie": (("etagere_vetements", 2, 2), ("l:t1_coffre_jouets", 4, 2), ("etagere_vetements_penchee", 5, 2), ("l:t5_caisse_medicale_onu", 8, 2), ("jonchee", 6, 3))}[g]
    for n, x, z in L:
        objet(v, x, 1, z, n if n != "jonchee" else "=d:jonchee[taille=grand]", "south")
    v.entree(8, 7)
    v.pose(5, 4, 3, "d:lampe_suspendue[taille=petit]")
    eclairer(v, "d:lampe_suspendue[taille=petit]")


@batiment("radio_montagnes_russes", "loisir", (52, 24, 36), niveau=5, zones=("radio",), cave=3, unique=True, note="petites montagnes russes : gare couverte, montée avec escalier de service, bosse dont la voie s'est rompue")
def radio_montagnes_russes(v, alea, o):
    # parcours : (direction, suite de gestes) ; F à plat, U monte, D descend, L tourne à gauche
    x, z, y, d = 9, 29, 3, "east"
    voie, G = [], {"east": "north", "north": "west", "west": "south", "south": "east"}
    for p, n in (("F", 19), ("U", 12), ("F", 2), ("L", 1), ("F", 1), ("D", 9), ("F", 2), ("U", 5), ("F", 2), ("L", 1), ("F", 3), ("D", 7), ("F", 3), ("U", 6), ("F", 3), ("D", 7), ("F", 6), ("L", 1), ("F", 6), ("U", 3), ("F", 2), ("D", 3), ("F", 5), ("L", 1), ("F", 1)):
        for _ in range(n):
            dx, dz = VEC[d]
            if p == "L":
                voie.append((x, y, z, "virage", d))
                d = G[d]
                dx, dz = VEC[d]
                x, z = x + dx, z + dz
                continue
            if p == "D":
                y -= 1
            voie.append((x, y, z, {"F": "plat", "U": "monte", "D": "descend"}[p], d))
            if p == "U":
                y += 1
            x, z = x + dx, z + dz
    v.notes["voie"] = [len(voie), x, y, z]
    rompu = {i for i, q in enumerate(voie) if 70 <= i <= 76}
    VIR = {"east": "west", "north": "south", "west": "east", "south": "north"}
    for i, (x, y, z, g, d) in enumerate(voie):
        if not v.dedans(x, y, z):
            continue
        if i not in rompu:
            v.pose(x, y, z, "d:rail_montagnes_russes%s[facing=%s]" % ({"plat": "", "monte": "_pente", "descend": "_pente", "virage": "_virage"}[g], d if g != "descend" else OPP[d]))
        if i % 4 == 0 or g == "virage":
            for q in range(1, y - (1 if i in rompu and i % 2 else 0)):
                if v.libre(x, q, z):
                    v.pose(x, q, z, TREILLIS_ROUGE)
            v.pose(x, 0, z, BET), v.pose(x, -1, z, BET)
            suite = voie[i:i + 5]                                     # contreventement en croix jusqu'au poteau suivant
            if len(suite) == 5 and all(w[4] == d and w[3] != "virage" for w in suite) and i % 4 == 0:
                bas = min(w[1] for w in suite) - 1
                for q in range(1, bas - 1, 3):
                    if all(v.libre(x + VEC[d][0] * a, q + h, z + VEC[d][1] * a) for a in (1, 2, 3) for h in (0, 1, 2)):
                        croisillon(v, x + VEC[d][0], q, z + VEC[d][1], d, 3, MAT_ROUGE)
            if y > 7:                                                 # jambes de force des deux côtés
                for f in (DROITE[d], GAUCHE[d]):
                    n = y - 3
                    a = (n + 1) // 2
                    poutre(v, x - VEC[f][0] * a, 1, z - VEC[f][1] * a, f, "2x1", 2 * a, MAT_ROUGE, (True, False))
    # morceaux de voie tombés, wagons couchés dessous
    a = [voie[i] for i in sorted(rompu)]
    for k, (x, y, z, g, d) in enumerate(a):
        q = (x + (k % 2), 1, z + 2 + k % 3)
        if v.dedans(*q) and v.libre(*q):
            v.pose(*q, "d:rail_montagnes_russes_virage[facing=%s]" % HOR[k % 4] if k % 2 else "d:gravats[taille=grand]")
    mx, _, mz = a[len(a) // 2][:3]
    v.meuble(mx - 1, 1, mz + 1, "wagonnet_renverse", "south"), v.conteneur(mx - 2, 1, mz + 3, "t6_boite_noire", "south")
    # gare couverte : quai au nord de la voie, plancher 2, toit de tôle
    gx0, gx1, gz0, gz1 = 10, 27, 24, 30
    for x, z in rect(gx0, gz0, gx1, gz1):
        quai = z <= 28
        v.pose(x, 0, z, CLAIR)
        if quai:
            v.pose(x, 1, z, BET), v.pose(x, 2, z, "spruce_planks")
        else:
            for q in (1, 2):
                if v.libre(x, q, z):
                    v.pose(x, q, z, BET) if q == 1 else v.pose(x, q, z, "spruce_planks") if z != 29 else v.pose(x, q, z, BET)
    for x in (gx0, 16, 21, gx1):
        for z in (gz0, 30):
            v.boite(x, 3, z, x, 6, z, BLEU)
    for x, z in rect(gx0 - 1, gz0 - 1, gx1 + 1, gz1 + 1):
        bord = x in (gx0 - 1, gx1 + 1) or z in (gz0 - 1, gz1 + 1)
        v.pose(x, 7, z, ROUGE if bord else "d:tole_grise")
    for i in range(2):                                                # marches du quai
        for z in (25, 26):
            v.pose(gx0 - 2 + i, 1 + i, z, "spruce_stairs[facing=east]"), v.pose(gx0 - 2, 0, z, CLAIR), v.pose(gx0 - 1, 0, z, CLAIR)
            v.pose(gx0 - 1, 1, z, BET)
    for x in range(13, 18):                                           # le train, trois rangs de sièges
        if x % 2:
            v.pose(x, 4, 29, "d:siege_avion_double[facing=east]") if v.libre(x, 4, 29) else None
    for x, z, n, f in ((12, 24, "pupitre_commande", "south"), (18, 24, "casiers_ecole", "south"), (19, 24, "casiers_ecole_ouverts", "south"), (20, 24, "l:t1_vestiaire", "south"), (24, 24, "etagere_atelier", "south"), (23, 26, "=d:banc_parc_casse", "west"), (26, 25, "l:t4_caisse_genie", "west"),
                       (14, 24, "l:t5_caisse_transmissions", "south"), (22, 24, "l:t4_sac_marin", "south"), (26, 27, "etagere_atelier_tombee", "west")):
        if v.libre(x, 3, z):
            objet(v, x, 3, z, n, f)
    v.pose(18, 6, 26, "d:lampe_suspendue[taille=grand]")
    # escalier de service le long de la montée, plateforme du sommet
    for i in range(12):
        for z in (28,):
            v.pose(28 + i, 3 + i, z, "d:tole_larmee_escalier[facing=east]")
            v.pose(28 + i, 4 + i, z - 1, "d:garde_corps[south=true]") if v.libre(28 + i, 4 + i, z - 1) else None
            if i % 3 == 2:
                for q in range(1, 3 + i):
                    if v.libre(28 + i, q, z):
                        v.pose(28 + i, q, z, TREILLIS_ROUGE)
    som = rect(40, 26, 41, 28)
    for x, z in som:
        v.pose(x, 14, z, "d:tole_larmee")
    garde(v, som, 14, sauf={(39, 28)})
    for q in range(1, 14):
        if v.libre(40, q, 26):
            v.pose(40, q, 26, TREILLIS_ROUGE)
    v.conteneur(41, 15, 26, "t6_valise_drone" if False else "t6_caisse_prototype", "west"), v.pose(40, 15, 26, "d:jonchee[taille=petit]")
    # tas de ferraille, clôture basse, entrée
    tas(v, 34, 1, 16, 2.4, 1.6, "d:tole_grise", garder=0)
    v.conteneur(30, 1, 17, "t5_caisse_pieces_blinde", "south"), v.conteneur(14, 1, 15, "t4_sac_a_dos", "south"), v.conteneur(24, 1, 20, "t4_futs", "south")
    v.entree(6, 25, "west"), v.entree(26, 33, principale=False)
    machines(v, 0, 3, 0, v.l - 1, v.h - 1, v.p - 1)
    moins_t6(v, 1)
    eclairer(v, "d:lampe_suspendue[taille=petit]")
