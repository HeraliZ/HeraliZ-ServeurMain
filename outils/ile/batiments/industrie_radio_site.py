"""Zone irradiée : tours de refroidissement (une debout, une effondrée), bassin et sa prise d'eau, poste électrique."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _industrie import *  # noqa: F401,F403,E402
from industrie_radio_centrale import eboulis, ferraille, relief  # noqa: E402

BET, SOMBRE, CLAIR = "d:beton_banche", "polished_deepslate", "d:beton_piste"
TOUR = dict(R=24.0, rt=14.7, yt=47, H=58, bas=7)


def rayon(y, p=TOUR):
    """Rayon de la coque à la hauteur y : hyperbole, col étroit aux quatre cinquièmes de la hauteur."""
    c = p["yt"] / math.sqrt((p["R"] / p["rt"]) ** 2 - 1)
    return p["rt"] * math.sqrt(1 + ((y - p["yt"]) / c) ** 2)


def coque_tour(v, cx, cz, p=TOUR, reste=None, mat=BET):
    """Coque en béton (un bloc, deux au pied) ; reste(angle en degrés) : hauteur gardée (tour effondrée)."""
    prec = None
    for y in range(p["bas"], p["H"] + 1):
        r = rayon(y, p)
        s = rond(cx, cz, r)
        c = couronne(s, 2 if y < p["bas"] + 4 or y >= p["H"] - 1 else 1)
        if prec is not None:                                          # pas de trou quand le rayon change
            c |= {q for q in prec - s if y > 0} if False else set()
        for x, z in c:
            if reste is not None and y > reste((math.degrees(math.atan2(x - cx, z - cz)) + 360) % 360):
                continue
            v.pose(x, y, z, mat)
        # recouvrement entre deux anneaux de rayon différent
        if prec is not None:
            for x, z in couronne(prec) - s:
                if all((x + a, z + b) not in c for a, b in VEC.values()):
                    if reste is None or y - 1 <= reste((math.degrees(math.atan2(x - cx, z - cz)) + 360) % 360):
                        v.pose(x, y - 1, z, mat)
        prec = s


def pieds(v, cx, cz, p=TOUR, n=22, saute=None):
    """Poteaux en V entre le bassin et le bas de la coque."""
    R = p["R"] - .3
    for i in range(n):
        for s in (-1, 1):
            a0, a1 = 2 * math.pi * (i + .5) / n, 2 * math.pi * (i + .5 + s * .5) / n
            for y in range(1, p["bas"]):
                t = (y - 1) / (p["bas"] - 1)
                a = a0 + (a1 - a0) * t
                if saute and saute(math.degrees(a) % 360):
                    continue
                r = R + .8 * (1 - t)
                v.pose(int(round(cx + r * math.sin(a))), y, int(round(cz + r * math.cos(a))), BET)
    s = rond(cx, cz, p["R"] + 1.5)
    for x, z in couronne(s, 3):
        v.pose(x, 0, z, CLAIR)
        v.boite(x, -4, z, x, -1, z, BET)


@batiment("radio_tour", "industrie", (56, 64, 56), niveau=4, zones=("radio",), cave=5, unique=True, note="tour de refroidissement debout : pieds en V, bassin à sec, échelle dehors jusqu'à la couronne (58 de haut)")
def radio_tour(v, alea, o):
    cx, cz, p = 27, 27, TOUR
    fond_ = rond(cx, cz, 22.5)
    for x, z in fond_:
        v.pose(x, -1, z, BET), v.pose(x, 0, z, "air"), v.pose(x, -2, z, "stone")
    # flaques : l'eau reste dans les creux
    for x, z in fond_:
        if math.sin(x * .33) + math.cos(z * .29 + 1) + .5 * math.sin((x - z) * .21) > 1.25 and math.hypot(x - cx, z - cz) < 20:
            v.pose(x, -1, z, "water"), v.pose(x, -2, z, BET)
    pieds(v, cx, cz, p)
    coque_tour(v, cx, cz, p)
    v.usure(0, p["bas"], 0, 55, p["H"], 55, BET, "light_gray_concrete", .16)
    # grille des buses : poutres croisées, un quart est tombé
    y = p["bas"] + 2
    for x, z in rond(cx, cz, rayon(y) - 1):
        tombe = (x > cx + 2 and z > cz - 6 + 2.5 * math.sin(x * .7)) or math.hypot(x - cx - 6, z - cz - 4) < 9
        if ((x - cx) % 5 == 0 or (z - cz) % 5 == 0) and not tombe:
            v.pose(x, y, z, BET)
            if (x - cx) % 5 == 0 and (z - cz) % 5 == 0:
                for q in range(-1, y):
                    v.pose(x, q, z, "d:beton_polaire" if False else BET) if abs(x - cx) % 10 == 0 and abs(z - cz) % 10 == 0 else None
        elif (x - cx) % 5 == 2 and not tombe and (z - cz) % 5:
            v.pose(x, y + 1, z, "d:conduit") if z % 2 == 0 and False else None
    # poutres tombées dans le bassin
    for x, z, dx, dz, l in ((33, 28, 1, 0, 9), (36, 34, 0, -1, 8), (31, 36, 1, 0, 7), (40, 30, 0, 1, 6)):
        for k in range(l):
            q = (x + dx * k, z + dz * k)
            if q in fond_:
                v.pose(q[0], 0, q[1], BET if k % 4 else "d:beton_banche_dalle[type=bottom]")
    H = {(x, z): max(0, int(3.4 - .62 * math.hypot(x - 37, z - 33) + math.sin(x * 1.3 + z))) for x, z in rond(37, 33, 5)}
    eboulis(v, relief(v, H), 0)
    # chaussée qui traverse le bassin jusqu'au puits du milieu
    for z in range(cz, 54):
        for x in (cx - 1, cx, cx + 1):
            v.pose(x, 0, z, CLAIR), v.pose(x, -1, z, BET), v.pose(x, -2, z, BET)
    ilot = rond(cx, cz, 4)
    for x, z in ilot:
        v.pose(x, 0, z, CLAIR), v.pose(x, -1, z, BET)
    tuyau(v, [(cx, 1, cz - 1), (cx, y - 1, cz - 1)], GROS_GRIS)
    for a, b in ((-1, 0), (1, 0), (0, -1)):
        v.pose(cx + a, 1, cz - 1 + b, "d:conduit")
    v.pose(cx + 1, 2, cz - 1, "u:vanne[facing=east]")
    garde(v, {(x, z) for x in (cx - 1, cx, cx + 1) for z in range(cz + 4, 49)} | ilot, 0, sauf={(x, 49) for x in (cx - 1, cx, cx + 1)})
    # échelle extérieure (est) jusqu'à la couronne, paliers de repos
    prev = None
    for q in range(1, p["H"] + 1):
        r = max(x for x, z in rond(cx, cz, rayon(max(q, p["bas"])))if z == cz) + 1
        if q < p["bas"]:
            v.pose(r - 1, q, cz, BET)
        v.pose(r, q, cz, "d:echelle_jaune[facing=east]")
        prev = r
    v.pose(prev, p["H"] + 1, cz, "air")
    for q in (20, 38):
        r = max(x for x, z in rond(cx, cz, rayon(q)) if z == cz) + 1
        pal = {(r, cz + 1), (r + 1, cz + 1), (r + 1, cz), (r, cz + 2), (r + 1, cz + 2)}
        pal = {k for k in pal if k not in rond(cx, cz, rayon(q))}
        for x, z in pal:
            v.pose(x, q, z, "d:tole_larmee")
        garde(v, pal | {(r, cz)}, q)
    s = rond(cx, cz, rayon(p["H"]))
    cour = couronne(s, 2)
    garde(v, cour, p["H"], sauf={(prev, cz)})
    for a in range(0, 360, 90):
        x, z = int(round(cx + rayon(58) * math.sin(math.radians(a + 45)))), int(round(cz + rayon(58) * math.cos(math.radians(a + 45))))
        if (x, z) in cour:
            v.pose(x, p["H"] + 1, z, "lightning_rod[facing=up]")
    # butin : bivouac de guetteur en haut, matériel abandonné en bas
    top = p["H"] + 1
    best = sorted(cour, key=lambda q: (q[1], q[0]))
    v.conteneur(best[2][0], top, best[2][1], "t5_poste_observation", "south"), v.conteneur(best[-3][0], top, best[-3][1], "t5_caisse_optiques", "north")
    v.conteneur(cx + 2, 1, cz + 1, "t4_caisse_genie", "west"), v.conteneur(cx - 2, 1, cz + 2, "t5_kit_decontamination", "east"), v.conteneur(cx - 3, 1, cz, "t4_bobine_cable", "east")
    v.conteneur(14, 0, 20, "t6_fut_biologique", "south") if v.libre(14, 0, 20) and v.lire(14, -1, 20) > 1 else None
    v.entree(cx, 54), v.entree(53, cz, "east", principale=False)
    for x in (cx - 1, cx, cx + 1):
        for z in range(49, 54):
            v.pose(x, 0, z, CLAIR)
    for x in range(cx + 25, 54):
        v.pose(x, 0, cz, CLAIR)
    machines(v, 0, 1, 0, 55, 20, 55)


@batiment("radio_tour_effondree", "industrie", (60, 64, 60), niveau=5, zones=("radio",), cave=5, unique=True, note="tour de refroidissement effondrée : un tiers de la coque debout, plaques de béton couchées, on grimpe dans les gravats")
def radio_tour_effondree(v, alea, o):
    cx, cz, p = 30, 29, TOUR
    fond_ = rond(cx, cz, 22.5)
    for x, z in fond_:
        v.pose(x, -1, z, BET), v.pose(x, 0, z, "air"), v.pose(x, -2, z, "stone")
    phi = [alea.random() * 6.3 for _ in range(4)]

    def reste(a):
        """Haut au nord-ouest (200 degrés), presque rien au sud-est."""
        d = min(abs(a - 215), 360 - abs(a - 215))
        base = 46 * max(0, 1 - (d / 118) ** 2.2) + 5
        return base + 2.6 * math.sin(math.radians(a) * 9 + phi[0]) + 1.8 * math.sin(math.radians(a) * 21 + phi[1]) + (6 if d < 100 else 0)
    pieds(v, cx, cz, p, saute=lambda a: reste(a) < 7.5)
    coque_tour(v, cx, cz, p, reste)
    v.usure(0, p["bas"], 0, 59, 60, 59, BET, "light_gray_concrete", .16)
    # fers à béton et bord cassé plus sombre
    for x in range(0, 60):
        for z in range(0, 60):
            col = [y for y in range(8, 60) if v.lire(x, y, z) > 1]
            if col and max(col) < 58 and (x * 5 + z * 3) % 7 == 0 and v.lire(x, max(col) + 1, z) == 0:
                v.pose(x, max(col) + 1, z, "d:barreaux")
    # grands pans couchés : morceaux de coque courbe posés au sol, côté sud-est, dedans et dehors
    def pan(ox, oz, ang, L, l, h0, creux):
        ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        for i in range(-L * 2, L * 2 + 1):
            for j in range(-l * 2, l * 2 + 1):
                a, b = i / 2, j / 2
                if abs(a) > L - .8 * abs(math.sin(b * 1.3 + ang)) or abs(b) > l - .7 * abs(math.cos(a * 1.1)):
                    continue
                y = h0 + creux * (1 - (b / l) ** 2) + a * .12
                x, z = int(round(ox + a * ca - b * sa)), int(round(oz + a * sa + b * ca))
                for q in range(int(y), int(y) + 1):
                    if v.dedans(x, q, z) and (v.libre(x, q, z)):
                        v.pose(x, q, z, BET if (i + j) % 9 else "light_gray_concrete")
                if v.dedans(x, 0, z) and v.lire(x, 0, z) < 2 and (x, z) not in fond_:
                    pass
    pan(41, 40, 35, 10, 6, 1, 3.2), pan(47, 24, 100, 8, 5, 1, 2.6), pan(26, 45, 170, 9, 4, 1, 2.2)
    # talus tout autour de la brèche
    H, W = {}, {}
    for x in range(8, 58):
        for z in range(8, 58):
            d, a = math.hypot(x - cx, z - cz), (math.degrees(math.atan2(x - cx, z - cz)) + 360) % 360
            dd = min(abs(a - 35), 360 - abs(a - 35))
            if dd < 105:
                k = 6.5 - abs(d - 22) * .62 - (dd / 105) ** 2 * 4 + 1.6 * math.sin(x * .6 + z * .2) + 1.1 * math.cos(z * .7 - x * .3)
                W[x, z] = max(0.0, min(1.0, k / 6.5))
                H[x, z] = max(0, int(k * .42))                        # un fond bas ; le relief vient des tas
    for x, z in list(H):
        if x in (8, 57) or z in (8, 57):
            H[x, z] = 0
    H = relief(v, H)
    for (x, z), k in sorted(H.items()):
        if k > 0 and (x, z) not in fond_:
            v.pose(x, 0, z, "gravel") if v.lire(x, 0, z) == 0 else None
    eboulis(v, H, 1)
    for (x, z), k in H.items():
        if (x, z) in fond_ and k > 0 and v.lire(x, 0, z) == 1:
            v.pose(x, 0, z, BET)
    H2 = {(x, z): max(0, int(2.4 - .22 * math.hypot(x - 33, z - 33) + .8 * math.sin(x * .8) + .7 * math.cos(z * .9))) for x, z in rond(33, 33, 11)}
    eboulis(v, relief(v, H2), 0)
    chaos(v, {c: w for c, w in W.items() if w > .12 and 4 < c[0] < 56 and 4 < c[1] < 56}, 1, 34, 20, 16, 5.2, ecart=3.6, rayon=4.2)
    chaos(v, {(x, z): max(.15, 1 - math.hypot(x - 33, z - 33) / 13) for x, z in rond(33, 33, 11)}, 0, 9, 5, 5, 3.6)
    # chaussée et îlot : ce qui en reste
    for x, z in rond(cx, cz, 4):
        if v.libre(x, 0, z):
            v.pose(x, 0, z, CLAIR)
    for x, y, z, n, f in ((14, 0, 24, "t5_caisse_nrbc", "east"), (20, 0, 14, "t4_paquetage", "south"), (27, 1, 28, "t5_robot_demineur", "south"), (13, 0, 32, "t5_sac_parachute", "east"), (18, 0, 38, "t4_sac_infirmier", "north"),
                          (24, 0, 17, "t6_boite_noire", "south")):
        if v.libre(x, y, z) and v.lire(x, y - 1, z) > 1:
            v.conteneur(x, y, z, n, f)
    v.meuble(16, 0, 27, "tente_igloo", "east")
    v.pose(17, 0, 25, "campfire[lit=false,facing=north]")
    # accès : au nord-ouest entre les pieds, au sud par les gravats
    for k in range(6):
        pass
    v.entree(30, 58), v.entree(2, 29, "west", principale=False)
    for x in range(2, 9):
        v.pose(x, 0, 29, CLAIR)
    for z in range(52, 59):
        for x in (29, 30, 31):
            if v.lire(x, 0, z) == 0:
                v.pose(x, 0, z, "gravel")


@batiment("radio_bassin", "industrie", (58, 14, 44), niveau=4, zones=("radio",), cave=8, unique=True, note="bassin de refroidissement aux bords arrondis, prise d'eau et ses pompes, ponton, camion au fond")
def radio_bassin(v, alea, o):
    cx, cz, a, b = 28, 24, 26, 17

    def dans(x, z, e=0.0):
        return abs((x - cx) / (a - e)) ** 2.6 + abs((z - cz) / (b - e)) ** 2.6 <= 1
    for x in range(0, 58):
        for z in range(5, 44):
            if not dans(x, z):
                continue
            t = 0
            for k in range(1, 5):
                if dans(x, z, k * 1.4):
                    t = k
            fond_y = -1 - t
            for y in range(fond_y - 1, 1):
                v.pose(x, y, z, BET if y <= fond_y else "water" if y < 0 else "air")
            if t == 0:
                v.pose(x, 0, z, CLAIR), v.pose(x, -1, z, BET)
    # bord, garde-corps cassé par endroits, marches
    bordq = {(x, z) for x in range(58) for z in range(44) if dans(x, z) and not dans(x, z, 1.4)}
    v.usure(0, 0, 0, 57, 0, 43, CLAIR, "smooth_stone", .12)
    for x, z in bordq:
        for f, (dx, dz) in VEC.items():
            q = (x + dx, z + dz)
            if dans(*q) and q not in bordq and v.libre(q[0], 1, q[1]) and alea.random() < .8 and not (q[0] in (40, 41, 42) and q[1] > cz):
                n = v.nom_de(q[0], 1, q[1])
                c = {k for k, w in B.decouper(n)[1].items() if w == "true"} if "garde_corps" in n else set()
                v.pose(q[0], 1, q[1], avec("d:garde_corps", **{h: h in c | {OPP[f]} for h in HOR}))
    # ponton au sud-est
    pont = rect(40, 27, 42, 40)
    for x, z in pont:
        v.pose(x, 0, z, "d:tole_larmee")
        v.pose(x, 1, z, "") if v.lire(x, 1, z) > 1 else None
        if z % 5 == 2 and x != 41:
            v.boite(x, -5, z, x, -1, z, BET)
    garde(v, pont, 0, sauf={(x, z) for x, z in bordq})
    # prise d'eau au nord : bâtiment à cheval sur le bord, grilles, vannes, pompes
    b_ = Bat(v, "blanche", 19, 2, mur="d:enduit_blanc_use", cadre=SOMBRE, dedans="d:beton_peint_bleu/d:beton_banche", cloison="d:beton_peint_bleu/d:beton_banche", sol="d:tole_larmee", double=False)
    plan = """
####hh##DD##hh####
#qQq.........bb..#
#................o
D......s.s.s...c.#
D......s.s.s....X#
#.1..............o
#2...3.......4.r.#
##PPP###PPP###PPP#"""
    leg = dict(LEGENDE, **{"q": "armoire_electrique", "Q": "armoire_electrique_ouverte", "1": "l:t4_futs", "2": "l:t3_motopompe", "3": "l:t5_bloc_batteries", "4": "l:t4_caisse_genie", "X": "l:t5_kit_decontamination"})
    leg.pop("d", None)
    n = b_.etage(plan.replace("1..", "11."), 0, 4, leg, double=False, plafond="smooth_stone", entrees=True)
    X, Z = b_.ox, b_.oz
    for i in range(18):
        for j in range(8):
            for y in range(-6, 0):
                if v.lire(X + i, y, Z + j) == 0 or (Z + j) >= 7 and i in (0, 17) or j == 0:
                    v.pose(X + i, y, Z + j, BET)
    for i in (7, 9, 11):                                              # puits des pompes : colonne qui plonge
        for j in (3, 4):
            v.pose(X + i, 0, Z + j, "d:grille_toit" if False else "d:tole_larmee_dalle[type=top]")
        v.pose(X + i, 1, Z + 3, "d:pompe_hydraulique[facing=south]"), v.pose(X + i, 1, Z + 4, GROS_GRIS)
        tuyau(v, [(X + i, 2, Z + 4), (X + i, 3, Z + 4), (X + i, 3, Z + 2), (X + i, 3, Z + 1)], GROS_GRIS)
    for i in range(6, 13):
        v.pose(X + i, 3, Z + 1, GROS_GRIS)
    b_.terrasse(n, 5, "smooth_stone", 0, cap="polished_deepslate_slab", mur="d:enduit_blanc_use") if False else None
    for i in range(-1, 19):
        for j in range(-1, 9):
            if v.dedans(X + i, 6, Z + j):
                v.pose(X + i, 6, Z + j, "polished_deepslate_slab[type=bottom]") if i in (-1, 18) or j in (-1, 8) else v.pose(X + i, 6, Z + j, "gravel" if False else SOMBRE)
                if i in (-1, 18) or j in (-1, 8):
                    v.pose(X + i, 5, Z + j, "polished_deepslate_slab[type=top]")
    v.meuble(X + 4, 4, Z + 4, "neon_plafonnier", "south"), v.meuble(X + 14, 4, Z + 4, "neon_plafonnier_eteint", "south")
    # collecteur qui part à l'est vers la centrale
    tuyau(v, [(X + 18, 3, Z + 1), (X + 21, 3, Z + 1), (X + 21, 1, Z + 1), (X + 21, 1, 0)], GROS_GRIS)
    v.vide(X + 17, 3, Z + 1, X + 17, 3, Z + 1), v.pose(X + 17, 3, Z + 1, GROS_GRIS)
    for i in range(13, 17):
        v.pose(X + i, 3, Z + 1, GROS_GRIS) if v.libre(X + i, 3, Z + 1) else None
    # surprises : barque, bidons, une caisse sous l'eau
    v.conteneur(41, 1, 28, "t5_bidons_eau_onu", "south"), v.conteneur(12, 1, 38, "t4_rations", "north") if v.lire(12, 0, 38) > 1 else None
    v.pose(8, 1, 14, "d:fut_radioactif[facing=south]") if v.lire(8, 0, 14) > 1 and v.libre(8, 1, 14) else None
    for x, z in ((3, 24), (53, 24)):
        if v.lire(x, 0, z) > 1:
            lampadaire(v, x, z, "east" if x < 20 else "west")
    v.entree(41, 41), v.entree(28, 41, principale=False) if v.lire(28, 0, 41) > 1 else None


def portique_ht(v, x0, x1, z, y1, haut=3):
    """Portique d'un poste électrique : deux pieds, une traverse en treillis, trois chaînes d'isolateurs."""
    for x in (x0, x1):
        for y in range(1, y1 + 1):
            v.pose(x, y, z, TREILLIS)
        for y in (0, -1, -2):
            v.pose(x, y, z, BET)
        v.pose(x, y1 + 1, z, "lightning_rod[facing=up]")
    for x in range(x0, x1 + 1):
        v.pose(x, y1, z, TREILLIS)
    P = []
    for k in (1, 2, 3):
        x = x0 + (x1 - x0) * k // 4
        v.pose(x, y1 - 1, z, "chain"), v.pose(x, y1 - 2, z, "end_rod[facing=down]")
        P.append(x)
    eclairer(v)
    return P


@batiment("poste_electrique", "industrie", (39, 17, 33), niveau=3, zones=("radio", "gaz", "clairval", "mirage"), cave=3, note="poste électrique : portiques, trois transformateurs entre murs coupe-feu, disjoncteurs, local de commande, clôture à barbelés")
def poste_electrique(v, alea, o):
    # sol de graviers, allée de béton
    for x, z in rect(1, 1, 37, 30):
        v.pose(x, 0, z, "gravel"), v.pose(x, -1, z, "stone")
    for x, z in rect(17, 20, 21, 30) | rect(3, 18, 35, 20):
        v.pose(x, 0, z, CLAIR)
    # portiques et barres
    P1 = portique_ht(v, 4, 34, 4, 12)
    P2 = portique_ht(v, 4, 34, 16, 10)
    for x in P1:
        for z in range(5, 16):
            y = 10 - (1 if 7 <= z <= 13 else 0)
            v.pose(x, y - (z > 11) * 0, z, "chain[axis=z]") if False else v.pose(x, 10 - int(round(2 * (z - 4) / 12 + .8 * math.sin(math.pi * (z - 4) / 12))), z, "chain[axis=z]")
    # transformateurs entre murs coupe-feu
    for k, x in enumerate((7, 17, 27)):
        for z in range(8, 14):
            for y in range(1, 6):
                v.pose(x - 2, y, z, BET), v.pose(x + 5, y, z, BET)
            for y in range(-2, 1):
                v.pose(x - 2, y, z, BET), v.pose(x + 5, y, z, BET)
        for a, c in rect(x - 1, 9, x + 4, 13):
            v.pose(a, 0, c, BET)
        # cuve à ailettes, conservateur, traversées
        v.boite(x, 1, 10, x + 3, 3, 11, "d:carlingue_grise" if k != 1 else "d:panneau_carlingue_brule")
        for a in (x, x + 1, x + 2, x + 3):
            v.boite(a, 1, 9, a, 2, 9, "d:panneau_polaire_gris_mur"), v.boite(a, 1, 12, a, 2, 12, "d:panneau_polaire_gris_mur")
        cyl = [(x + 1, 5, 11), (x + 2, 5, 11)]
        for q in cyl:
            v.pose(*q, "d:carlingue_grise"), v.pose(q[0], 4, q[2], "d:conduit")
        for a in (x, x + 1, x + 3):
            v.pose(a, 4, 10, "end_rod[facing=up]")
        if k == 1:                                                    # celui du milieu a brûlé
            for a, c in rect(x - 1, 9, x + 4, 14):
                if alea.random() < .7:
                    v.pose(a, 0, c, "black_terracotta")
            v.pose(x + 2, 4, 10, "d:barreaux"), v.pose(x + 4, 1, 13, "d:gravats[taille=petit]")
            v.pose(x + 1, 5, 11, "d:panneau_carlingue_brule"), v.pose(x + 2, 5, 11, "")
            v.pose(x + 2, 4, 11, "")
        v.pose(x + 4, 1, 12, "d:panneau_danger[facing=south]") if k == 0 else None
    # disjoncteurs sur socles
    for x in range(8, 33, 6):
        v.pose(x, 1, 17, BET), v.pose(x, 2, 17, "end_rod[facing=up]"), v.pose(x + 1, 1, 17, "d:conduit"), v.pose(x + 1, 2, 17, "d:conduit")
    # local de commande
    b = Bat(v, "brique", 4, 22, cadre="smooth_stone", dedans="d:beton_peint_bleu/d:beton_banche", cloison="d:beton_peint_bleu/d:beton_banche", sol="d:linoleum_gris")
    plan = """
##o###o##
#QqQ+qq.#
#.c.+..q#
#.bb+..1#
#...d...#
#k.2+3..#
##D##oo##"""
    n = b.etage(plan, 0, 3, dict(LEGENDE, **{"q": "armoire_electrique", "Q": "armoire_electrique_ouverte|armoire_electrique", "1": "l:t4_bobine_cable", "2": "l:t2_caisse_outils", "3": "l:t3_valise_scientifique"}), plafond="smooth_stone", soub=1)
    for x, z in b.emprise(n):
        v.pose(x, 5, z, "polished_deepslate_slab[type=bottom]")
    b.fondations(n)
    b.lampes([(2, 3), (6, 3)], 3)
    # réserve de matériel, touret
    v.meuble(27, 1, 24, "touret_cable", "south"), v.meuble(29, 1, 25, "touret_cable", "east"), v.meuble(24, 1, 27, "armoire_electrique_ouverte", "south")
    v.conteneur(31, 1, 27, "t4_futs", "north"), v.conteneur(33, 1, 22, "t4_caisse_genie", "west"), v.conteneur(25, 1, 23, "t2_servante", "south")
    # clôture, portail ouvert
    for x in range(1, 38):
        for z in (1, 30):
            if not (z == 30 and 17 <= x <= 21):
                v.pose(x, 1, z, "d:grillage"), v.pose(x, 2, z, "d:grillage_haut")
    for z in range(2, 30):
        for x in (1, 37):
            v.pose(x, 1, z, "d:grillage"), v.pose(x, 2, z, "d:grillage_haut")
    for x in (24, 25):                                                # un pan de clôture arraché
        v.pose(x, 1, 30, ""), v.pose(x, 2, 30, "")
    v.pose(16, 1, 31, "d:panneau_danger[facing=south]") if v.dedans(16, 1, 31) else None
    v.entree(19, 31), v.entree(24, 31, principale=False)
    lampadaire(v, 23, 21, "west", 1, 5)
    eclairer(v)
