"""Ouvrages hauts et isolés : éoliennes (mât creux où l'on monte, une couchée), poste des éoliennes, châteaux d'eau, relais radio."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _industrie import *  # noqa: F401,F403,E402
from _degats import tas  # noqa: E402

BET, SOMBRE, CLAIR, BLANC, BLEU, ROUGE = "d:beton_banche", "polished_deepslate", "d:beton_piste", "d:enduit_blanc", "d:beton_peint_bleu", "d:panneau_polaire_rouge"


def pales(v, cx, cy, z, haut=True, casse=False):
    """Trois pales lisses dans le plan est-ouest, longues de 20 : une debout, deux en pente douce de l'autre côté du moyeu. (cx, cy) : case du moyeu ; casse : une pale rompue au tiers."""
    L = 20
    for x in (cx - 1, cx):                                            # pale debout, plus large au pied
        for k in range(1, L if x == cx else 11):
            poutre(v, x, cy + k + 1 if haut else cy - k - 1, z, "east", "droite", 1, MAT_BLANC, (k == 1, k == L - 1))
    for s, f in ((1, "west"), (-1, "east")):                          # les deux autres : 1 pour 2, vers le bas si la première est en haut
        n = 7 if casse and s > 0 else L - 1
        for d, m in ((0, n), (1, min(n, 10))):
            if haut:
                poutre(v, cx + s * (m + 1), cy - 1 - d - (m - 1) // 2, z, f, "1x2", m, MAT_BLANC)
            else:
                poutre(v, cx + s * 2, cy + 1 - d, z, OPP[f], "1x2", m, MAT_BLANC)


def mat_rayon(y, h):
    return 2.7 - 1.3 * y / h


@batiment("eolienne", "industrie", (51, 66, 21), niveau=3, zones=("ferme_vent",), cave=4, note="éolienne : mât creux (échelle, paliers), nacelle où l'on marche, trois pales ; options haut (une pale en l'air ou en bas) et casse (pale rompue)")
def eolienne(v, alea, o):
    cx, cz, H = 25, 10, 40
    v.notes["sol"] = "pilotis"                                       # le terrain reste tel quel, le massif descend
    socle = rond(cx, cz, 5)
    fond(v, socle, 4, BET, CLAIR)
    for y in range(1, H + 1):
        s = rond(cx, cz, mat_rayon(y, H))
        c = couronne(s)
        for x, z in s:
            v.pose(x, y, z, BLANC if (x, z) in c else "air")
    for x, z in couronne(rond(cx, cz, mat_rayon(1, H))):
        v.pose(x, 1, z, "d:carlingue_grise")
    # porte au sud, perron
    zp = max(z for x, z in rond(cx, cz, mat_rayon(2, H)) if x == cx)
    v.vide(cx, 1, zp, cx, 2, zp), v.porte(cx, 1, zp, "acacia_door", "south"), v.pose(cx, 3, zp, BLANC)
    v.entree(cx, zp + 1)
    # échelle au fond, paliers tous les 10 blocs (demi-lune), lampe à chaque palier
    zl = cz - 1
    for y in range(1, H + 2):
        s = rond(cx, cz, mat_rayon(min(y, H), H))
        for z in range(zl - 1, min(z for x, z in s if x == cx) - 1, -1):
            if v.lire(cx, y, z) == 1:
                v.pose(cx, y, z, TREILLIS)
        v.pose(cx, y, zl, "d:echelle_jaune[facing=south]")
    for y in (10, 20, 30):
        s = rond(cx, cz, mat_rayon(y, H))
        for x, z in s - couronne(s):
            if (x, z) != (cx, zl):
                v.pose(x, y, z, "d:tole_larmee")
        v.pose(cx, y - 1, cz + 1, "d:lampe_urgence") if v.lire(cx, y - 1, cz + 1) == 1 else None
    if v.lire(cx, 21, cz + 1) == 1:
        v.conteneur(cx, 21, cz + 1, "t2_caisse_outils", "north")
    # nacelle : 12 de long, 5 de large, plancher à H + 1
    y0 = H + 1
    for x in range(cx - 2, cx + 3):
        for z in range(cz - 6, cz + 6):
            bord = x in (cx - 2, cx + 2) or z in (cz - 6, cz + 5)
            for y in range(y0, y0 + 5):
                e = "d:carlingue_grise" if y == y0 else BLANC if bord or y == y0 + 4 else "air"
                if y == y0 + 4 and bord:
                    e = ""
                if (x, z) == (cx, zl) and y == y0:
                    e = "d:echelle_jaune[facing=south]"
                v.pose(x, y, z, e)
    for z in (cz - 3, cz + 1):
        for x in (cx - 2, cx + 2):
            v.pose(x, y0 + 2, z, "glass_pane")
    # dedans : multiplicateur, génératrice, armoires
    v.boite(cx, y0 + 1, cz + 3, cx, y0 + 2, cz + 4, "d:carlingue_grise"), v.pose(cx, y0 + 1, cz + 2, BLEU)
    v.meuble(cx - 1, y0 + 1, cz - 5, "armoire_electrique_ouverte", "south"), v.conteneur(cx + 1, y0 + 1, cz - 5, "t5_poste_observation" if o.get("guet") else "t4_caisse_genie", "south")
    v.conteneur(cx + 1, y0 + 1, cz + 3, "t3_valise_scientifique", "west")
    v.pose(cx, y0 + 3, cz, "d:lampe_urgence")
    # moyeu et pales
    zm = cz + 6
    for x, y in rond(cx, y0 + 2, 1.4):
        v.pose(x, y, zm, "d:carlingue_grise"), v.pose(x, y, zm + 1, BLANC)
    v.pose(cx, y0 + 2, zm + 2, BLANC)
    pales(v, cx, y0 + 2, zm + 1, bool(o.get("haut", 1)), bool(o.get("casse")))
    if o.get("casse"):                                                # le bout de pale tombé au pied
        for k in range(13):
            x, z = cx + 9 + k, cz + 4 - k // 4
            for j in range(2 if k < 8 else 1):
                v.pose(x, 1, z + j, BLANC) if v.dedans(x, 1, z + j) else None
        v.pose(cx + 10, 2, cz + 4, "d:gravats[taille=petit]")
    machines(v, 0, 3, 0, v.l - 1, v.h - 1, v.p - 1)
    eclairer(v, "d:lampe_urgence")


@batiment("eolienne_couchee", "industrie", (62, 14, 27), niveau=4, zones=("ferme_vent",), cave=4, unique=True, note="éolienne abattue : mât couché en deux tronçons où l'on marche, nacelle éventrée, pales brisées")
def eolienne_couchee(v, alea, o):
    # souche arrachée au nord-ouest
    for x, z in rond(6, 13, 5):
        v.pose(x, 0, z, CLAIR), v.pose(x, -1, z, BET)
    for y in (1, 2):
        for x, z in couronne(rond(6, 13, 2.6)):
            if y == 1 or alea.random() < .5:
                v.pose(x, y, z, BLANC if y == 2 else "d:carlingue_grise")

    # deux tronçons du mât, couchés vers l'est, un peu désaxés ; on marche dedans
    def tube(x0, x1, z0, z1, ra, rb):
        for x in range(x0, x1 + 1):
            t = (x - x0) / (x1 - x0)
            r, zc = ra + (rb - ra) * t, int(round(z0 + (z1 - z0) * t))
            q = int(math.ceil(r)) + 1
            S = {(a, b) for a in range(-q, q + 1) for b in range(-q, q + 1) if a * a + b * b <= (r + .35) ** 2}
            C = {c for c in S if any((c[0] + i, c[1] + j) not in S for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)))}
            for a, b in S:
                y = 2 + a
                if y < 0 or not v.dedans(x, y, zc + b):
                    continue
                dech = y > 0 and (x in (x0, x1) and alea.random() < .45 or x in (x0 + 1, x1 - 1) and alea.random() < .15)
                v.pose(x, y, zc + b, "d:carlingue_grise" if y == 0 else (BLANC if not dech else "air") if (a, b) in C else "air")
            for b in (-1, 0, 1):
                v.pose(x, 0, zc + b, "d:carlingue_grise")
                for y in (1, 2):
                    if (y - 2, b) in C and r > 1.9:
                        v.pose(x, y, zc + b, "air")
    tube(11, 27, 13, 12, 2.6, 2.4), tube(31, 46, 14, 16, 2.4, 2.0)
    # nacelle écrasée au bout, sur le flanc
    for x in range(48, 57):
        for z in range(13, 20):
            bord = x in (48, 56) or z in (13, 19)
            v.pose(x, 0, z, "d:carlingue_grise")
            for y in range(1, 5):
                e = BLANC if bord or y == 4 else "air"
                if e == BLANC and ((x - 51) ** 2 + (z - 19) ** 2 + (y - 2) ** 2 < 6 or (x == 48 and z in (15, 16, 17) and y < 4) or alea.random() < .05):
                    e = "air"
                v.pose(x, y, z, e)
    v.boite(52, 1, 15, 54, 2, 16, "d:carlingue_grise"), v.meuble(55, 1, 18, "armoire_electrique_ouverte", "west"), v.conteneur(50, 1, 14, "t5_bloc_batteries", "south"), v.conteneur(55, 1, 14, "t4_caisse_genie", "south")
    # moyeu et pales : une plantée, deux brisées au sol
    for x, z in rond(59, 16, 1.4):
        v.boite(x, 1, z, x, 2, z, "d:carlingue_grise")
    for k in range(9):
        for j in range(2 if k < 6 else 1):
            v.pose(59 - (k // 5), 3 + k, 16 + j + k // 4, BLANC)
    for i in range(20):
        x, z = 58 - i, 21 + i // 6
        if i != 11:
            v.pose(x, 1, z, BLANC)
            if i < 9:
                v.pose(x, 1, z + 1, BLANC)
    for i in range(10):
        v.pose(58, 1, 11 - i, BLANC)
        if i < 6:
            v.pose(59, 1, 11 - i, BLANC)
    tas(v, 29, 1, 13, 2.4, 1.6, "d:carlingue_grise", garder=0), tas(v, 47, 1, 21, 2.0, 1.3, "d:tole_grise", garder=0)
    for x, z, n, f in ((6, 13, "t4_sac_a_dos", "south"), (22, 12, "t4_rations", "west"), (40, 15, "t5_sac_parachute", "west"), (33, 9, "t2_caisse_outils", "south")):
        if v.lire(x, 1, z) < 2:
            v.conteneur(x, 1, z, n, f)
    v.pose(34, 1, 20, "d:cables_au_sol[facing=south]"), v.pose(20, 1, 18, "d:tas_fer[taille=petit]")
    v.entree(10, 13, "west"), v.entree(29, 17), v.entree(47, 16, "west", principale=False)
    machines(v, 0, 2, 0, v.l - 1, v.h - 1, v.p - 1)
    eclairer(v, "d:lampe_urgence")


@batiment("eolienne_poste", "industrie", (22, 9, 15), niveau=3, zones=("ferme_vent", "relais"), cave=3, note="poste technique : transformateur, cellule de commande, atelier")
def eolienne_poste(v, alea, o):
    b = Bat(v, "usine", 3, 3, mur="d:bardage_gris", cadre=SOMBRE, bas=BET, dedans="d:beton_peint_vert/d:enduit_blanc", cloison="d:beton_peint_vert/d:enduit_blanc", sol="d:linoleum_gris", dalle="polished_deepslate_slab", porte="spruce_door", porte_int="d:porte_atelier")
    leg = dict(LEGENDE, **{"1": "l:t3_valise_scientifique", "2": "l:t4_bobine_cable", "3": "l:t2_servante", "A": "pupitre_commande", "E": "etagere_atelier", "Y": "etagere_atelier_penchee", "q": "armoire_electrique_ouverte", "X": "etabli_outils"})
    t = Toile(14, 9).cadre().mur(6, 1, 6, 7)
    t.colle(1, 1, "QQqQ2\n.....\n.....\nAA...\nc....\n....1\nkk...")
    t.colle(7, 1, "XX.EE.\n......\n....YY\n......\n....x.\n3.....\n....z.").met("d", (6, 4)).met("D", (3, 8)).met("o", (9, 8), (10, 8), (0, 5), (13, 3), (13, 4)).met("D", (13, 6))
    n = b.etage(t.texte(), 0, 4, leg, soub=1, plafond="d:plafond_dalles", bande=SOMBRE)
    b.terrasse(n, 6, "gravel", 0, mur=SOMBRE)
    b.lampes([(3, 4), (10, 4)], 4)
    b.fondations(n)
    v.pose(19, 0, 6, CLAIR), v.pose(20, 0, 6, CLAIR), v.pose(19, 0, 5, CLAIR), v.pose(20, 0, 5, CLAIR), v.meuble(19, 1, 6, "transformateur", "south")
    eclairer(v)
    butin(v, (2, 4), 7)


# ------------------------------------------------------------------------------------------------ châteaux d'eau
@batiment("chateau_eau_beton", "ouvrage", (23, 42, 23), niveau=3, zones=("campagne", "bourg"), cave=4, note="château d'eau en champignon : fût rainuré, escalier dedans, cuve et galerie panoramique ; option degats : cuve percée")
def chateau_eau_beton(v, alea, o):
    c, H = 11, 24
    fond(v, rond(c, c, 6), 4, BET, CLAIR)
    # fût : rainures verticales, escalier en vis de dalles contre la paroi
    s = rond(c, c, 3.6)
    ext, dans = couronne(s), s - couronne(s)
    coeur = rond(c, c, 1.0)
    for y in range(1, H + 1):
        for x, z in s:
            v.pose(x, y, z, ("d:enduit_gris" if (abs(x - c) in (0, 3) or abs(z - c) in (0, 3)) else BET) if (x, z) in ext else BET if (x, z) in coeur else "air")
    y0, haut = H + 1, H + 9                                           # plancher de la cuve, plancher de la galerie
    # coupe évasée, cuve à sec, galerie vitrée, toit
    for i, r in enumerate((4.6, 5.8, 7.2, 8.4)):
        a = rond(c, c, r)
        for x, z in a - rond(c, c, r - 1.6) | ext:
            v.pose(x, H - 3 + i, z, BLANC)
    grand = rond(c, c, 9)
    cg = couronne(grand)
    for x, z in grand:
        v.pose(x, y0, z, BLANC if (x, z) in cg else BET)
        for y in range(y0 + 1, haut):
            v.pose(x, y, z, BLANC if (x, z) in cg else BET if (x, z) in coeur else "air")
        v.pose(x, haut, z, BLANC if (x, z) in cg else "smooth_stone")
    ga = rond(c, c, 7.6)
    bg = couronne(ga)
    for y in range(haut + 1, haut + 4):
        for x, z in ga:
            v.pose(x, y, z, (("glass_pane" if alea.random() > .15 else "air") if y < haut + 3 and (x + z) % 4 else BLANC) if (x, z) in bg else "air")
    for x, z in rond(c, c, 8.6):
        v.pose(x, haut + 4, z, SOMBRE if (x, z) in couronne(rond(c, c, 8.6)) else "smooth_stone")
    for x, z in rond(c, c, 6.4):
        v.pose(x, haut + 5, z, "gravel")
    # l'escalier : une dalle par case, deux tours tous les huit blocs, du sol à la galerie
    ch = [q for q in tour_de(coeur) if q in dans]
    dep = max(range(len(ch)), key=lambda i: ch[i][1])
    marches = []
    for k in range(2 * haut):
        x, z = ch[(dep + 1 + k) % len(ch)]
        marches.append((x, 1 + k // 2, z, k % 2))
    for x, y, z, m in marches:
        for q in range(y + 1, y + 4):
            if q <= haut + 1 and v.lire(x, q, z) > 1 and "dalle" not in v.nom_de(x, q, z):
                v.pose(x, q, z, "air")
    for x, y, z, m in marches:
        v.pose(x, y, z, "d:beton_banche_dalle[type=%s]" % ("top" if m else "bottom"))
    vide = {(x, z) for x, y, z, m in marches if y >= haut - 2} - {marches[-1][:3:2]}
    for x, z in vide:                                                # garde-corps autour de la trémie
        f = {k: (x + dx, z + dz) in ga and (x + dx, z + dz) not in vide | coeur and (x + dx, z + dz) != (marches[-1][0], marches[-1][2]) for k, (dx, dz) in VEC.items()}
        if v.lire(x, haut + 1, z) == 1 and any(f.values()):
            v.pose(x, haut + 1, z, avec("d:garde_corps", **f))
    # porte au sud, fenêtres étroites
    zp = max(z for x, z in s if x == c)
    v.vide(c, 1, zp, c, 2, zp), v.porte(c, 1, zp, "spruce_door", "south"), v.entree(c, zp + 1)
    for y in range(6, H - 2, 6):
        for x, z in ((c, zp), (c, 2 * c - zp), (zp, c), (2 * c - zp, c)):
            v.pose(x, y, z, "glass_pane")
    for x, z, n_, f in ((c - 5, c - 2, "t5_poste_observation", "east"), (c + 5, c + 1, "t4_paquetage", "west"), (c + 2, c - 5, "t4_caisse_radio", "south")):
        v.conteneur(x, haut + 1, z, n_, f)
    v.pose(c - 4, haut + 1, c + 4, "d:jonchee[taille=grand]")
    v.conteneur(c + 5, y0 + 1, c + 3, "t3_caisse_securite_civile", "west"), v.pose(c - 5, y0 + 1, c, "d:jonchee[taille=moyen]"), v.conteneur(c + 5, 1, c + 1, "t2_caisse_outils", "west")
    if o.get("degats"):                                               # la cuve a été percée : trou au sud-est
        for x, z in cg:
            for y in range(y0 + 1, haut - 1):
                if (x - c - 6) ** 2 + (z - c - 6) ** 2 + (y - y0 - 3) ** 2 * 1.4 < 9 + 2 * alea.random():
                    v.pose(x, y, z, "air")
        tas(v, c + 7, 1, c + 7, 2.4, 1.6, BLANC, garder=0)
    v.usure(0, 1, 0, v.l - 1, H, v.p - 1, BET, "d:enduit_gris", .05)
    machines(v, 0, 2, 0, v.l - 1, v.h - 1, v.p - 1)
    eclairer(v, "d:lampe_urgence")


@batiment("chateau_eau_acier", "ouvrage", (17, 34, 17), niveau=2, zones=("campagne", "gare"), cave=3, note="réservoir d'eau en acier sur quatre pieds croisillonnés, échelle et passerelle ronde, toit conique")
def chateau_eau_acier(v, alea, o):
    c, h = 8, 17
    for sx in (-1, 1):
        for sz in (-1, 1):
            for y in range(1, h):
                v.pose(c + sx * 4, y, c + sz * 4, TREILLIS)
            v.boite(c + sx * 4, -3, c + sz * 4, c + sx * 4, 0, c + sz * 4, BET)
    for y in (8, 16):                                                 # ceintures, croix lisses entre les pieds
        for k in range(-3, 4):
            for q in ((c + k, c - 4), (c + k, c + 4), (c - 4, c + k), (c + 4, c + k)):
                v.pose(q[0], y, q[1], TREILLIS)
    for y in (1, 9):
        for k in (-4, 4):
            if (y, k) != (1, 4):
                poutre(v, c - 3, y, c + k, "east", "1x1", 7), poutre(v, c + 3, y, c + k, "west", "1x1", 7)
            poutre(v, c + k, y, c - 3, "south", "1x1", 7), poutre(v, c + k, y, c + 3, "north", "1x1", 7)
    cylindre(v, c, c, .6, 1, h, "d:panneau_polaire_gris", 0)          # colonne montante
    p, r = rond(c, c, 6), rond(c, c, 4.4)
    for x, z in p:
        v.pose(x, h, z, "d:tole_larmee")
    for y in range(h + 1, h + 9):
        for x, z in r:
            v.pose(x, y, z, ("d:panneau_carlingue" if y not in (h + 1, h + 8) else "d:carlingue_grise") if (x, z) in couronne(r) else "air")
    for i, q in enumerate((5, 4, 2.8, 1.4)):
        for x, z in rond(c, c, q) - (rond(c, c, (3, 1.8, .6)[i]) if i < 3 else set()):
            v.pose(x, h + 9 + i, z, "d:tole_grise")
    garde(v, p, h)
    ze = c + 7                                                        # échelle au sud jusqu'à la passerelle ; trou d'homme dans la cuve
    for y in range(1, h + 1):
        v.pose(c, y, ze, "d:echelle_jaune[facing=south]")
        if y < h and v.libre(c, y, ze - 1):
            v.pose(c, y, ze - 1, TREILLIS)
    if "garde_corps" in v.nom_de(c, h + 1, ze):
        v.pose(c, h + 1, ze, "air")
    v.vide(c + 4, h + 1, c, c + 4, h + 2, c)
    v.conteneur(c - 2, h + 1, c + 1, "t4_sac_a_dos", "east"), v.conteneur(c + 1, h + 1, c - 3, "t3_sac_carabine", "south"), v.pose(c - 2, h + 1, c - 1, "d:jonchee[taille=grand]")
    v.conteneur(c + 3, 1, c + 5, "t2_caisse_outils", "south"), v.pose(c - 1, 1, c + 1, "u:vanne[facing=south]")
    v.entree(c, 16)
    machines(v, 0, 2, 0, v.l - 1, v.h - 1, v.p - 1)
    eclairer(v, "d:lampe_urgence", haute="d:lampe_urgence")


# ------------------------------------------------------------------------------------------------ relais radio
@batiment("relais_radio", "industrie", (31, 58, 27), niveau=4, zones=("relais",), cave=3, unique=True, note="relais radio : pylône rouge et gris de 50, échelle et trois plateformes, local des émetteurs, groupe électrogène, cour grillagée")
def relais_radio(v, alea, o):
    cour = rect(1, 1, 29, 24)
    for x, z in cour:
        v.pose(x, 0, z, "gravel" if (x, z) not in couronne(cour) else BET), v.pose(x, -1, z, BET)
    for x, z in couronne(cour):
        if not (z == 24 and 12 <= x <= 15) and not (x == 29 and z == 6):
            v.pose(x, 1, z, "d:grillage"), v.pose(x, 2, z, "d:grillage_haut")
    cx, cz = 22, 9                                                    # pylône
    for x, z in rect(cx - 4, cz - 4, cx + 4, cz + 4):
        v.pose(x, 0, z, CLAIR)
    y = 1
    for d, h in ((3, 16), (2, 16), (1, 18)):
        for k in range(h):
            e = TREILLIS_ROUGE if (y // 7) % 2 == 0 else TREILLIS
            for sx in (-1, 1):
                for sz in (-1, 1):
                    v.pose(cx + sx * d, y, cz + sz * d, e)
            if k % 5 == 0 or k == h - 1:
                for a in range(-d + 1, d):
                    for q in ((cx + a, cz - d), (cx + a, cz + d), (cx - d, cz + a), (cx + d, cz + a)):
                        v.pose(q[0], y, q[1], e)
            y += 1
    top = y
    for q in range(top, top + 6):
        v.pose(cx, q, cz, "lightning_rod[facing=up]" if q == top + 5 else "iron_bars" if q > top + 2 else ROUGE)
    for q in range(1, top):                                           # échelle au milieu, trois plateformes
        v.pose(cx, q, cz, TREILLIS), v.pose(cx, q, cz + 1, "d:echelle_jaune[facing=south]")
    P = (17, 33, top - 1)
    for yy, d in zip(P, (4, 3, 2)):
        pl = rect(cx - d, cz - d, cx + d, cz + d)
        for x, z in pl:
            if (x, z) not in ((cx, cz), (cx, cz + 1)):
                v.pose(x, yy, z, "d:tole_larmee")
        garde(v, pl, yy)
    v.conteneur(cx - 3, P[0] + 1, cz - 3, "t3_valise_scientifique", "south"), v.conteneur(cx + 3, P[1] + 1, cz - 1, "t5_poste_observation", "west"), v.conteneur(cx - 2, P[2] + 1, cz - 1, "t5_sac_radio", "south")
    # local des émetteurs
    b = Bat(v, "blanche", 4, 6, mur="d:enduit_gris", cadre=SOMBRE, bas=BET, dedans="d:enduit_blanc", cloison="d:enduit_blanc", sol="d:sol_technique", dalle="polished_deepslate_slab", porte="spruce_door", porte_int="d:porte_atelier")
    leg = dict(LEGENDE, **{"r": "baie_serveurs|baie_serveurs_eteinte|baie_serveurs_ouverte", "T": "baie_serveurs_tombee", "A": "pupitre_commande_eteint", "1": "l:t5_caisse_transmissions", "2": "l:t4_poste_radio", "3": "l:t5_bloc_batteries", "4": "l:t4_caisse_radio", "L": "lit_simple", "u": "cuisine_meuble_bas",
                            "E": "etagere_archives", "5": "l:t4_rations", "J": "chaise_bois_renversee"})
    t = Toile(13, 12).cadre().mur(8, 1, 8, 10).mur(9, 6, 11, 6)
    t.colle(1, 1, "rrr.rrr\n.......\n.......\nrr.rrr.\n.......\n.T.....\n.T..rr.\n.......\nx......\nAA..3.z")
    t.colle(9, 1, "EE.\n...\n...\n.bb\n.c.").colle(9, 7, "L.u\nL..\n...\n.J5").met("d", (8, 3), (8, 9)).met("D", (4, 11)).met("o", (6, 11), (10, 11), (12, 3), (12, 8), (0, 9))
    n = b.etage(t.texte(), 0, 4, leg, soub=1, plafond="d:plafond_dalles", bande=SOMBRE)
    b.terrasse(n, 6, "gravel", 0, mur=SOMBRE)
    b.lampes([(4, 3), (4, 8), (10, 3), (10, 9)], 4)
    b.fondations(n)
    for a, c_, p in ((0, 0, "no"), (1, 0, "ne"), (0, 1, "so"), (1, 1, "se")):
        v.pose(7 + a, 7, 9 + c_, "d:grand_groupe_ventilation[partie=%s]" % p)
    for x in range(18, cx - 3):                                       # chemin de câbles du local au pylône
        if v.libre(x, 4, cz):
            v.pose(x, 4, cz, "d:tole_larmee_dalle[type=top]")
    v.conteneur(6, 1, 21, "t5_groupe_electrogene", "south"), v.meuble(10, 1, 21, "moteur_diesel", "south"), v.conteneur(26, 1, 19, "t4_jerricans", "west"), v.conteneur(3, 1, 3, "t2_caisse_outils", "south"), v.pose(24, 1, 20, "d:fut_renverse[facing=south]")
    v.entree(13, 25), v.entree(30, 6, "east", principale=False)
    machines(v, 0, 3, 0, v.l - 1, v.h - 1, v.p - 1)
    eclairer(v)
    butin(v, (3, 5), 14, garder=("t5_poste_observation", "t5_sac_radio", "t3_valise_scientifique"))
