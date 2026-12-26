"""Le barrage voûte : mur courbe entre deux rochers, chemin de crête, évacuateur de crue, tour de prise d'eau (escalier dedans), galerie de visite, conduites forcées et usine au pied ;
et la maison du gardien. Tout est dans le repère de terrain/ouvrages.json : y = 0 est la crête (94 dans le monde)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _industrie import *  # noqa: F401,F403,E402

BET, SOMBRE, CLAIR = "d:beton_banche", "polished_deepslate", "d:beton_piste"
X0, Z0 = 372, -112                                                   # coin nord-ouest du volume dans le monde
A, B_ = (386, -82), (502, -89)
FLECHE, PIED = 12.0, -26                                             # flèche de l'arc vers l'amont ; plancher de l'usine (68 dans le monde)


def arc():
    """(centre x, centre z, rayon de l'axe) en coordonnées du monde."""
    L = math.hypot(B_[0] - A[0], B_[1] - A[1])
    R = L * L / (8 * FLECHE) + FLECHE / 2
    mx, mz = (A[0] + B_[0]) / 2, (A[1] + B_[1]) / 2
    nx, nz = (B_[1] - A[1]) / L, -(B_[0] - A[0]) / L                 # vers l'amont (nord)
    return mx - nx * (R - FLECHE), mz - nz * (R - FLECHE), R


CX, CZ, R0 = arc()


def aval(y):
    """Rayon de la face aval à la hauteur y (0 : crête) : le mur s'épaissit vers le bas."""
    return R0 - 3 - 5.4 * min(1.0, max(0.0, -y / 26.0)) ** 1.25


def ray(x, z):
    """Distance au centre de l'arc d'une case du volume."""
    return math.hypot(x + X0 - CX, z + Z0 - CZ)


def sur_arc(t, r):
    """Case du volume à l'abscisse t (blocs le long de la crête depuis le milieu, + vers l'est) et au rayon r."""
    a = t / R0
    ux, uz = -(CX - (A[0] + B_[0]) / 2) / (R0 - FLECHE), -(CZ - (A[1] + B_[1]) / 2) / (R0 - FLECHE)
    c, s = math.cos(a), math.sin(a)
    return int(round(CX + r * (ux * c - uz * s) - X0)), int(round(CZ + r * (ux * s + uz * c) - Z0))


def gorge(X, Z, partout=False):
    """Hauteur du sol voulue en aval du barrage (monde) : fond plat puis parois rocheuses raides ; None en amont ou sous le mur."""
    r = math.hypot(X - CX, Z - CZ)
    if (r >= aval(-26) + .5 and not partout) or Z > -34 or not 376 <= X <= 516:
        return None
    t = (Z + 92) / 58.0                                               # 0 au pied du mur, 1 en bas de la gorge
    axe = 438 - 8 * t
    d = abs(X - axe) - (40 - 14 * t)
    return int(67 + max(0.0, d) * 1.5 + (1.4 * math.sin(X * .37 + Z * .21) + 1.1 * math.cos(Z * .43 - X * .17) if d > 0 else 0))


@batiment("barrage_voute", "industrie", (144, 24, 70), niveau=3, zones=("barrage",), cave=33, unique=True, note="barrage voûte de 116 de long et 26 de haut, chemin de crête, vannes, tour de prise d'eau, galerie, usine électrique au pied")
def barrage_voute(v, alea, o):
    v.notes["sol"] = "eau"                                            # rien n'est aplani : villes/industrie_lieux.py creuse la gorge en aval
    long_ = {}
    for x in range(v.l):
        for z in range(v.p):
            r = ray(x, z)
            if R0 - 14 < r < R0 + 6:
                t = math.atan2(x + X0 - CX, -(z + Z0 - CZ)) - math.atan2((A[0] + B_[0]) / 2 - CX, -((A[1] + B_[1]) / 2 - CZ))
                long_[x, z] = t * R0
    # ---- le mur
    for (x, z), t in long_.items():
        r = ray(x, z)
        if abs(t) <= 66:
            for y in range(-31, 1):
                if aval(y) <= r <= R0 + 3:
                    v.pose(x, y, z, BET)
    for (x, z), t in long_.items():                                   # devant la face aval inclinée : le terrain d'avant s'en va
        r = ray(x, z)
        if abs(t) <= 66 and aval(-26) + .5 <= r < R0 - 3:
            bas = gorge(x + X0, z + Z0, True)
            for y in range(max(-27, bas - 94 + 1), 4):
                if r < aval(y):
                    v.pose(x, y, z, "air")
    for (x, z), t in long_.items():                                   # joints de coulage : bande plus claire tous les 12 blocs, face aval
        r = ray(x, z)
        if abs(t) <= 60 and int(round(t)) % 12 == 0:
            for y in range(-29, -1):
                if aval(y) <= r < aval(y) + 1.5:
                    v.pose(x, y, z, "light_gray_concrete")
    v.usure(0, -30, 0, v.l - 1, -3, v.p - 1, BET, "light_gray_wool", .07)
    # ---- crête : chaussée, parapets, un peu de débord en aval
    crete = set()
    for (x, z), t in long_.items():
        r = ray(x, z)
        if abs(t) <= 66 and R0 - 4.2 <= r <= R0 + 3:
            v.pose(x, 0, z, CLAIR if R0 - 2.6 < r < R0 + 2.0 else BET)
            crete.add((x, z))
            for y in (1, 2, 3):
                v.pose(x, y, z, "air")
    for x, z in couronne(crete):
        if abs(long_.get((x, z), 99)) < 59:
            v.pose(x, 1, z, "d:beton_banche_mur")
    for t in range(-54, 55, 4):
        x, z = sur_arc(t, R0 - 4.0)
        if v.libre(x, -1, z):
            v.pose(x, -1, z, "d:beton_banche_escalier[facing=north,half=top]")
    # ---- évacuateur de crue, à l'ouest : quatre passes, vannes, tablier au-dessus, coursier lisse
    for k, t0 in enumerate((-44, -37, -30, -23)):
        for (x, z), t in long_.items():
            r = ray(x, z)
            if not t0 < t < t0 + 5.4:
                continue
            if R0 - 4.2 <= r <= R0 + 3:
                for y in (-3, -2, -1):
                    v.pose(x, y, z, "air")
                v.pose(x, 0, z, "d:tole_larmee"), v.pose(x, -4, z, "d:beton_polaire")
                if R0 + 1 <= r < R0 + 2.2:
                    for y in (-3, -2, -1):
                        v.pose(x, y, z, "d:panneau_carlingue_use")
            for y in range(-27, -3):
                if aval(y) <= r < aval(y) + 1.2:
                    v.pose(x, y, z, "d:beton_polaire")
        x, z = sur_arc(t0 + 2.7, R0 - 3.4)
        v.entree(x, z, "south", -3, False)                            # la passe donne sur le vide, en aval
        for (a, c), t in long_.items():
            if t0 < t < t0 + 5.4 and R0 - 4.2 <= ray(a, c) < R0 - 3.2:
                v.entree(a, c, "south", -3, False)
    # ---- tour de prise d'eau, en amont : escalier dedans, cabine des vannes en haut
    tx, tz = sur_arc(16, R0 + 7)
    s = rond(tx, tz, 4)
    mur, dans = couronne(s), s - couronne(s)
    for x, z in s:
        for y in range(-31, 7):
            v.pose(x, y, z, BET if (x, z) in mur or y <= -26 else "air")
        v.pose(x, 7, z, SOMBRE)
    for x, z in dans:
        v.pose(x, -25, z, CLAIR), v.pose(x, 0, z, CLAIR)
    for x, z in couronne(rond(tx, tz, 5)):
        v.pose(x, 7, z, "polished_deepslate_slab[type=top]")
    for y in (2, 3, 4):
        for x, z in mur:
            if (x + z) % 3 and (abs(x - tx) >= 3 or abs(z - tz) >= 3):
                v.pose(x, y, z, "glass_pane" if alea.random() > .15 else "air")
    for x in range(tx - 2, tx + 2):                                   # cinq volées de 5, de -25 à 0
        for z in range(tz - 2, tz + 1):
            if (x, z) in dans:
                v.pose(x, 0, z, "air")
    for k in range(5):
        y = -25 + 5 * k
        for x, z in dans:
            if z >= tz + 1:
                v.pose(x, y, z, CLAIR)
        cage(v, tx - 2, y, tz + 2, 5, "north", 2, "d:beton_banche_escalier", CLAIR)
    for x, f in ((tx, "south"), (tx + 1, "south")):
        if v.lire(x, 0, tz) == 1:
            v.pose(x, 1, tz, "d:garde_corps[%s=true]" % f)
    # passages : tour - crête (0) et tour - pied du mur (-25)
    for z in range(tz + 2, v.p):
        r = ray(tx, z)
        if r > R0 + 1.5:
            for x in (tx, tx + 1):
                v.pose(x, 0, z, CLAIR), v.vide(x, 1, z, x, 2, z)
    for z in range(tz + 2, v.p):
        if ray(tx, z) < aval(-25) - .5 and ray(tx + 1, z) < aval(-25) - .5:
            break
        for x in (tx, tx + 1):
            v.pose(x, -25, z, CLAIR), v.vide(x, -24, z, x, -22, z)
    zsort = z
    # ---- galerie de visite dans le mur (plancher -15) : par le palier de la tour, balcon au-dessus de l'usine
    for (x, z), t in long_.items():
        if -20 <= t <= 40 and R0 - 1.6 <= ray(x, z) <= R0 + .6:
            v.pose(x, -15, z, CLAIR), v.vide(x, -14, z, x, -12, z)
    for z in range(tz + 2, v.p):
        if ray(tx, z) < R0:
            break
        for x in (tx, tx + 1):
            v.pose(x, -15, z, CLAIR), v.vide(x, -14, z, x, -13, z)
    bx, bz = sur_arc(1, R0 - 1)
    for z in range(bz, v.p):
        for x in (bx, bx + 1):
            v.pose(x, -15, z, CLAIR), v.vide(x, -14, z, x, -13, z)
        if ray(bx, z) < aval(-14) - .3:
            break
    zp = z
    bal = {(x, z) for (x, z), t in long_.items() if -5 <= t <= 6 and aval(-14) - 3.2 <= ray(x, z) < aval(-14)}
    for x, z in bal:
        v.pose(x, -15, z, BET)
        for y in (-14, -13, -12):
            v.pose(x, y, z, "air") if v.lire(x, y, z) < 2 else None
    garde(v, bal, -15, sauf={(x, q) for x in (bx, bx + 1) for q in range(bz, zp + 1)})
    # ---- usine au pied : x 46..92, z 31..47 dans le volume
    ux0, ux1, uz0, uz1, P = 46, 92, 31, 47, PIED
    for x in range(ux0, ux1 + 1):
        for z in range(uz0, uz1 + 1):
            bord = x in (ux0, ux1) or z in (uz0, uz1)
            for y in range(P - 5, P + 1):
                v.pose(x, y, z, BET if bord or y < P else CLAIR)
            for y in range(P + 1, P + 13):
                e = "air"
                if bord:
                    n = ((x - ux0) if z in (uz0, uz1) else (z - uz0)) % 6
                    vitre = z == uz1 and n in (2, 3, 4) and P + 4 <= y <= P + 9
                    e = BET if y <= P + 2 or n == 0 or y >= P + 11 else ("d:verriere" if alea.random() > .08 else "air") if vitre else "d:enduit_blanc_use"
                v.pose(x, y, z, e)
            v.pose(x, P + 13, z, SOMBRE if bord else "smooth_stone")
            v.pose(x, P + 14, z, "d:beton_banche_dalle[type=bottom]" if bord else "gravel")
    for x in range(ux0, ux1 + 1, 6):
        v.boite(x, P - 3, uz1 + 1, x, P + 12, uz1 + 1, BET)
    for x in range(ux0 - 1, ux1 + 2):
        v.pose(x, P + 13, uz1 + 1, SOMBRE)
    # trois groupes : socle, alternateur peint en bleu, plate-forme avec garde-corps et échelle, excitatrice ; celui du milieu est ouvert, son rotor est posé à côté
    for k, x in enumerate((57, 69, 81)):
        for a, c in rond(x, 37, 4.4):
            v.pose(a, P + 1, c, BET)
        gros, bord = rond(x, 37, 3.6), couronne(rond(x, 37, 3.6))
        for a, c in gros:
            if k == 1 and (a, c) not in bord:                          # cuve ouverte : on voit le fond
                v.pose(a, P + 1, c, "polished_deepslate"), v.boite(a, P + 2, c, a, P + 4, c, "air")
                continue
            v.boite(a, P + 2, c, a, P + 3, c, "d:beton_peint_bleu"), v.pose(a, P + 4, c, "d:tole_larmee")
        if k == 1:
            for a, c in rond(x + 6, 43, 1.5):                         # rotor sorti de sa cuve
                v.boite(a, P + 1, c, a, P + 2, c, "d:carlingue_grise")
            v.boite(x + 6, P + 3, 43, x + 6, P + 4, 43, "d:conduit")
            continue
        garde(v, gros, P + 4, sauf={(x + 4, 37)})
        v.pose(x + 5, P + 1, 37, "d:beton_banche_escalier[facing=west]")
        for y in range(P + 2, P + 5):
            v.pose(x + 4, y, 37, "d:echelle_jaune[facing=east]")
        for a, c in rond(x, 37, 1.5):
            v.pose(a, P + 5, c, "d:panneau_polaire_blanc")
        for y in (P + 6, P + 7):
            v.pose(x, y, 37, "d:carlingue_grise")
    # conduites forcées : elles descendent la face aval puis entrent dans l'usine
    croix = ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))
    for x in (57, 69, 81):
        zf = lambda y: min(range(v.p), key=lambda q: abs(ray(x, q) - aval(y) + 1.4))  # noqa: E731,B023
        for y in range(-9, P + 2, -1):
            for a, c in croix:
                q = (x + a, y, zf(y) + c)
                if v.dedans(*q) and v.libre(*q):
                    v.pose(*q, "d:panneau_polaire_gris")
        for z in range(zf(P + 3), 34):
            for a, c in croix:
                if v.libre(x + a, P + 3 + c, z) or z == uz0:
                    v.pose(x + a, P + 3 + c, z, "d:panneau_polaire_gris" if z != uz0 else SOMBRE)
    # pont roulant, lampes
    for x in range(ux0 + 1, ux1):
        v.pose(x, P + 9, uz0 + 1, "polished_deepslate_slab[type=top]"), v.pose(x, P + 9, uz1 - 1, "polished_deepslate_slab[type=top]")
    for z in range(uz0 + 1, uz1):
        v.pose(74, P + 10, z, "yellow_terracotta")
    v.pose(74, P + 9, 39, SOMBRE), v.pose(74, P + 8, 39, "chain"), v.pose(74, P + 7, 39, "d:crochet_grue")
    for x, z in ((57, 42), (63, 34), (69, 42), (75, 34), (81, 42), (88, 40)):          # lampes basses, au-dessus des machines
        v.boite(x, P + 9, z, x, P + 12, z, "chain"), v.pose(x, P + 8, z, "d:lampe_suspendue[taille=grand]")
    for x in (57, 69, 81):                                            # garde-corps du socle, cadrans contre chaque groupe, vannes
        v.pose(x, P + 2, 41, CADRANS), v.pose(x - 1, P + 2, 41, "d:carlingue_grise"), v.pose(x + 1, P + 2, 41, "d:carlingue_grise")
        v.pose(x - 3, P + 2, 41, "u:vanne[facing=south]") if v.lire(x - 3, P + 1, 41) > 1 else None
    # salle de commande : estrade vitrée à l'ouest, vestiaire et archives dessous
    for x in range(ux0 + 1, 53):
        for z in range(uz0 + 1, uz1):
            v.pose(x, P + 5, z, "d:linoleum_gris"), v.pose(x, P + 9, z, "d:plafond_dalles"), v.pose(x, P + 10, z, "")
    for z in range(uz0 + 1, uz1):
        for y, e in ((1, "d:beton_peint_bleu"), (2, "d:enduit_blanc"), (3, "d:enduit_blanc"), (4, "d:enduit_blanc"), (5, CLAIR), (6, "d:beton_peint_bleu"), (7, "glass_pane"), (8, "d:enduit_blanc"), (9, "d:enduit_blanc")):
            v.pose(53, P + y, z, e)
        v.pose(53, P + 10, z, "")
    for z in range(uz0 + 2, uz1 - 1):
        for y, e in ((6, "d:panneau_polaire_gris"), (7, CADRANS), (8, SYNOPTIQUE)):
            v.pose(ux0 + 1, P + y, z, e)
    v.volee(54, P + 1, 40, "north", 5, "d:tole_larmee_escalier")
    for i in range(5):
        v.pose(55, P + 2 + i, 40 - i, "d:garde_corps[west=true]")
    v.pose(54, P + 5, 35, "d:tole_larmee"), v.pose(55, P + 6, 35, "d:garde_corps[west=true]"), v.pose(54, P + 6, 34, "d:garde_corps[south=true]")
    v.porte(53, P + 6, 35, "d:porte_atelier", "east"), v.porte(53, P + 1, 43, "d:porte_atelier", "east")
    v.boite(ux0 + 1, P + 1, 39, 52, P + 4, 39, "d:enduit_blanc"), v.porte(50, P + 1, 39, "d:porte_motel", "south")
    F = {"n": "north", "s": "south", "e": "east", "o": "west"}
    for x, y, z, n, f in ((49, 6, 34, "pupitre_commande", "e"), (49, 6, 37, "pupitre_commande_eteint", "e"), (49, 6, 40, "pupitre_commande_eteint", "e"), (50, 6, 37, "chaise_bureau", "o"), (50, 6, 40, "chaise_bureau_renversee", "o"),
                          (52, 6, 45, "l:t4_poste_radio", "o"), (49, 6, 45, "classeur_metal", "n"), (50, 6, 45, "l:t3_valise_scientifique", "n"), (52, 6, 32, "l:t3_extincteurs", "s"),
                          (47, 1, 45, "casiers_ecole", "n"), (48, 1, 45, "l:t1_vestiaire", "n"), (49, 1, 45, "casiers_ecole_ouverts", "n"), (47, 1, 41, "siege_gare", "e"), (52, 1, 40, "l:t3_tenue_feu", "o"), (47, 1, 32, "bureau_travail", "s"), (48, 1, 33, "chaise_bureau", "n"),
                          (51, 1, 32, "etagere_archives", "s"), (47, 1, 37, "etagere_archives_penchee", "e"), (52, 1, 37, "cartons_eventres", "o"), (50, 1, 36, "papiers_au_sol", "s"), (51, 1, 34, "etagere_archives_tombee", "s"),
                          (64, 1, 45, "l:t2_etabli", "n"), (67, 1, 45, "l:t2_servante", "n"), (71, 1, 45, "etagere_archives_vide", "n"), (77, 1, 45, "l:t4_caisse_genie", "n"), (86, 1, 45, "l:t4_bobine_cable", "n"), (91, 1, 43, "l:t4_futs", "o"),
                          (91, 1, 34, "armoire_electrique", "o"), (91, 1, 35, "armoire_electrique_ouverte", "o"), (91, 1, 36, "armoire_electrique", "o"), (63, 1, 32, "l:t3_motopompe", "s"), (88, 1, 32, "touret_cable", "s"), (75, 1, 33, "l:t2_caisse_outils", "s")):
        objet(v, x, P + y, z, n, F[f])
    v.meuble(50, P + 8, 38, "neon_plafonnier", "south"), v.meuble(50, P + 4, 42, "neon_plafonnier", "south"), v.meuble(49, P + 4, 35, "neon_plafonnier_eteint", "south")
    # portes : grande porte à l'est, porte au sud ; couloir couvert vers la tour au nord
    v.vide(ux1, P + 1, 38, ux1, P + 4, 41)
    for z in range(38, 42):
        v.pose(ux1, P + 5, z, SOMBRE), v.pose(ux1 + 1, P, z, CLAIR)
    v.porte(61, P + 1, uz1, "spruce_door", "south"), v.pose(61, P + 3, uz1, "glass_pane"), v.pose(61, P, uz1 + 1, CLAIR)
    v.entree(ux1 + 1, 40, "east", P + 1), v.entree(61, uz1 + 1, "south", P + 1, False)
    for z in range(zsort - 2, uz0 + 1):
        for x in range(tx - 1, tx + 3):
            bord = x in (tx - 1, tx + 2)
            if ray(x, z) >= aval(-25) and z < uz0:
                continue
            v.pose(x, P, z, CLAIR), v.pose(x, P + 4, z, SOMBRE)
            for y in (1, 2, 3):
                v.pose(x, P + y, z, BET if bord else "air")
    for x in (tx, tx + 1):                                            # une marche entre la galerie (-25) et l'usine (-26)
        v.pose(x, P + 1, zsort, "d:beton_banche_escalier[facing=north]"), v.pose(x, P + 4, zsort, SOMBRE) if False else None
    # ---- transformateurs au sud-est de l'usine
    for x, z in rect(96, 33, 108, 46):
        v.pose(x, P, z, "gravel"), v.pose(x, P - 1, z, BET)
    for x in (99, 104):
        v.meuble(x, P + 1, 38, "transformateur", "south")
    for z in (33, 46):
        for x in range(96, 109):
            v.pose(x, P + 1, z, "d:grillage"), v.pose(x, P + 2, z, "d:grillage_haut")
    # ---- lampadaires de crête, butin de crête et de galerie, voiture arrêtée
    for t in range(-52, 54, 13):
        x, z = sur_arc(t, R0 + 1.9)
        if v.libre(x, 1, z) and v.lire(x, 0, z) > 1:
            lampadaire(v, x, z, "south", 1, 4)
    for t in (-16, -6, 5, 22, 33):
        x, z = sur_arc(t, R0 - .4)
        v.pose(x, -12, z, "d:lampe_urgence") if v.libre(x, -12, z) and v.lire(x, -11, z) > 1 else None
    for t, n in ((-19, "t4_cantine"), (38, "t5_caisse_transmissions"), (30, "t4_caisse_radio")):
        x, z = sur_arc(t, R0 - .4)
        v.conteneur(x, -14, z, n, "south")
    x, z = sur_arc(4, aval(-14) - 1.6)
    v.conteneur(x, -14, z, "t3_sac_carabine", "south")
    v.conteneur(tx - 2, 1, tz + 2, "t3_valise_scientifique", "east") if v.lire(tx - 2, 0, tz + 2) > 1 else None
    for t, n in ((-12, "t3_caisse_securite_civile"), (46, "t4_sac_a_dos")):
        x, z = sur_arc(t, R0 + 1.6)
        v.conteneur(x, 1, z, n, "south")
    x, z = sur_arc(-52, R0)
    v.pose(x, 1, z, "d:barrage_routier[facing=west]"), v.pose(x, 1, z + 2, "d:barrage_routier[facing=west]")
    for t, f in ((-61, "west"), (61, "east")):
        x, z = sur_arc(t, R0)
        v.entree(x, z, f, 1, False)
    machines(v, ux0, P + 2, uz0 - 6, ux1, P + 13, uz1, True)
    machines(v, 0, -27, 0, v.l - 1, -1, 50, True)                       # marches de la face aval : personne n'y monte
    eclairer(v, "d:lampe_urgence")
    butin(v, (2, 4), 30)


@batiment("barrage_gardien", "maison", (22, 15, 26), niveau=2, zones=("barrage",), cave=3, unique=True, note="maison du gardien du barrage : pierre et ardoise, bureau des relevés, chambre, porche")
def barrage_gardien(v, alea, o):
    b = Bat(v, "blanche", 4, 4, mur="d:pierre_seche", cadre="stone_bricks", bas="stone_bricks", dedans="d:lambris_blanc/d:enduit_blanc", cloison="d:enduit_blanc", sol="d:parquet_clair", carrele="d:carrelage_blanc", porte="dark_oak_door",
            porte_int="d:porte_motel", dalle="stone_brick_slab")
    leg = dict(LEGENDE, **{"u": "cuisine_meuble_bas", "k": "cuisine_meuble_bas + cuisine_meuble_haut@1", "q": "cuisine_plaques + cuisine_hotte@1", "X": "baignoire", "S": "canape_use", "m": "table_basse", "v": "meuble_tele",
                            "L": "lit_double", "n": "table_chevet", "A": "armoire_chambre", "V": "l:t2_commode", "1": "l:t2_caisse_peche", "2": "l:t3_armoire_fusils", "3": "l:t3_valise_scientifique", "4": "=d:radio_militaire", "5": "l:t2_malle",
                            "6": "=d:poele_a_bois_arctique", "7": "bibliotheque", "8": "l:t2_vaisselier"})
    t = Toile(14, 17).cadre()
    t.mur(7, 1, 7, 15).mur(1, 5, 7, 5).mur(8, 5, 12, 5).mur(10, 1, 10, 5).mur(8, 11, 12, 11)
    t.colle(1, 1, "kIqu.F\n......\n.TT...\n.jj..8").colle(8, 1, "XX\nl.\nt.\n..").colle(11, 1, ".1\n..\n..\n.5")
    t.colle(1, 6, "77..vv\n......\nS.mm.6\nS.....\n....p.\n......\n......\n......\n......\n......")
    t.colle(8, 6, "LL.n.\nLL...\n.....\n....V\nn..AA").colle(8, 12, "k.bb.\n..c.3\n.....\n4..EE")
    t.met("_", (4, 5)).met("d", (7, 4), (7, 9), (7, 14), (10, 3)).met("o", (2, 0), (3, 0), (0, 2), (0, 7), (0, 8), (0, 13), (13, 7), (13, 8), (13, 13), (9, 16), (10, 16), (2, 16)).met("h", (8, 0)).met("D", (5, 16)).met("D", (13, 3))
    n0 = b.etage(t.texte(), 0, 3, leg, soub=1, sols=[(1, 1, 6, 4, "d:carrelage_damier", "d:carrelage_blanc/d:enduit_blanc"), (8, 1, 9, 4, "d:carrelage_vert", "d:carrelage_blanc"), (11, 1, 12, 4, "stone_bricks")])
    X, Z = b.ox, b.oz
    v.meuble(X + 1, 1, Z + 12, "etagere_garage_penchee" if "heraliz_decors:etagere_garage_penchee" in B.DEFS else "etagere_archives_penchee", "east"), v.conteneur(X + 1, 1, Z + 14, "t3_armoire_fusils", "east")
    v.meuble(X + 6, 1, Z + 12, "banc_eglise", "west") if False else None
    tout = b.emprise(n0)
    for x, z in tout:
        v.pose(x, 4, z, "spruce_planks" if (x, z) not in couronne(tout) else "d:pierre_seche")
    toit = toit_doux(v, X - 1, Z - 1, X + 14, Z + 17, 5, "deepslate_tile_slab", "deepslate_tiles", "z", 1, "d:pierre_seche", comble="")
    v.boite(X + 1, 5, Z + 8, X + 1, toit + 2, Z + 8, "stone_bricks"), v.pose(X + 1, toit + 3, Z + 8, "stone_brick_slab[type=bottom]")
    for x in range(X + 3, X + 9):
        for z in (Z + 18, Z + 19):
            if v.dedans(x, 0, z):
                v.pose(x, 0, z, "stone_bricks"), v.pose(x, 4, z, "deepslate_tile_slab[type=top]")
    v.pose(X + 7, 1, Z + 18, "d:banc_parc[facing=south]") if v.dedans(X + 7, 1, Z + 18) else None
    for y in (1, 2):
        for z in range(Z + 6, Z + 12):
            v.pose(X - 2, y, z, "spruce_log[axis=x]") if (z + y) % 5 else None
    b.lampes([(3, 3), (3, 9), (10, 8), (10, 14)], 3, "d:lampe_suspendue[taille=petit]")
    b.user(1, 3, .05, "d:pierre_seche", "cobblestone")
    b.fondations(n0)
    eclairer(v, "d:lampe_suspendue[taille=petit]")
    butin(v, (2, 3), 11)

