"""Raffinerie de Gaz : ponts de tuyaux, cuves, sphères, torchère. Tuyaux du pont, toujours à la même place : lit du bas en y 8, lit du haut en y 11."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _industrie import *  # noqa: F401,F403,E402

ACIER, TOLE, JAUNE = TREILLIS, "d:tole_larmee", "yellow_terracotta"
# (décalage en travers du pont, tuyau)
BAS = ((1, "d:gaine_calorifugee"), (3, GROS_JAUNE), (5, "d:conduit"))
HAUT = ((1, GROS_GRIS), (3, "d:conduit"), (5, "d:gaine_calorifugee"))


def portique(v, a, axe="x", z0=1, l=7, haut=True):
    """Un portique du pont de tuyaux : deux pieds, deux traverses. a : position le long du pont."""
    q = (lambda t, y, w: (t, y, w)) if axe == "x" else (lambda t, y, w: (w, y, t))
    for w in (z0, z0 + l - 1):
        for y in range(-2, 1):
            v.pose(*q(a, y, w), "d:beton_banche")
        for y in range(1, 11 if haut else 8):
            v.pose(*q(a, y, w), ACIER)
    for w in range(z0, z0 + l):
        v.pose(*q(a, 7, w), ACIER)
        if haut:
            v.pose(*q(a, 10, w), ACIER)
    f = ("south", "north") if axe == "x" else ("east", "west")
    if l >= 6:
        poutre(v, *q(a, 5, z0 + 1), f[0], "1x1", 2, "acier", (False, False)), poutre(v, *q(a, 5, z0 + l - 2), f[1], "1x1", 2, "acier", (False, False))


def lit(v, a0, a1, axe="x", z0=1, bas=True, haut=True):
    q = (lambda t, y, w: (t, y, w)) if axe == "x" else (lambda t, y, w: (w, y, t))
    for ok, y, l in ((bas, 8, BAS), (haut, 11, HAUT)):
        for d, e in l if ok else ():
            for a in range(a0, a1 + 1):
                v.pose(*q(a, y, z0 + d), "u:tuyau[axis=%s]" % axe if e == "u:tuyau" else e)


def rack_passerelle(v, a0, a1, axe="x", z=8, cote="south"):
    """Passerelle d'entretien accrochée au pont, au niveau du lit du haut."""
    s = {(a, z) for a in range(a0, a1 + 1)} if axe == "x" else {(z, a) for a in range(a0, a1 + 1)}
    for x, c in s:
        v.pose(x, 10, c, "d:tole_larmee_dalle[type=top]")
    dx, dz = VEC[cote]
    for x, c in s:
        if v.dedans(x + dx, 11, c + dz):
            v.pose(x + dx, 11, c + dz, avec("d:garde_corps", **{h: h == OPP[cote] for h in HOR}))


@batiment("gaz_rack_droit", "industrie", (16, 14, 11), niveau=2, zones=("gaz",), cave=2, note="pont de tuyaux, module droit est-ouest de 16 ; se met bout à bout")
def gaz_rack_droit(v, alea, o):
    for a in (3, 11):
        portique(v, a)
    lit(v, 0, 15)
    rack_passerelle(v, 0, 15)
    v.pose(6, 9, 4, "u:vanne[facing=south]"), v.pose(11, 12, 4, "u:vanne[facing=south]")
    v.pose(3, 1, 8, "d:panneau_danger[facing=south]") if alea.random() < .5 else None
    if o.get("echelle", v.alea.random() < .5):
        for y in range(1, 11):
            v.pose(11, y, 8, "d:echelle_jaune[facing=south]")
    v.entree(8, 9)


@batiment("gaz_rack_angle", "industrie", (16, 14, 16), niveau=2, zones=("gaz",), cave=2, note="pont de tuyaux, module d'angle : arrive à l'ouest, repart au sud")
def gaz_rack_angle(v, alea, o):
    """Le tuyau n de l'ouest tourne au sud à la colonne qui lui correspond (z0 + d -> x = 15 - 1 - d, comme le module droit tourné)."""
    portique(v, 3)
    for x, z in ((14, 1), (8, 1), (14, 7), (8, 7)):
        for y in range(-2, 11):
            v.pose(x, y, z, "d:beton_banche" if y < 1 else ACIER)
    portique(v, 12, "z", 8)
    for y in (7, 10):
        for x in range(8, 15):
            v.pose(x, y, 1, ACIER)
            v.pose(x, y, 7, ACIER)
        for z in range(1, 8):
            v.pose(8, y, z, ACIER)
            v.pose(14, y, z, ACIER)
    for y, l in ((8, BAS), (11, HAUT)):
        for d, e in l:
            z, x = 1 + d, 14 - d
            for a in range(0, x + 1):
                v.pose(a, y, z, "u:tuyau[axis=x]" if e == "u:tuyau" else e)
            for c in range(z + 1, 16):
                v.pose(x, y, c, "u:tuyau[axis=z]" if e == "u:tuyau" else e)
            if e == "u:tuyau":
                v.pose(x, y, z, "d:carlingue_grise")
    rack_passerelle(v, 0, 6)
    for z in range(9, 16):
        v.pose(7, 10, z, "d:tole_larmee_dalle[type=top]")
        v.pose(6, 11, z, "d:garde_corps[east=true]")
    v.pose(7, 10, 8, "d:tole_larmee_dalle[type=top]")
    v.pose(6, 11, 9, "d:garde_corps[east=true,north=true]")
    v.entree(2, 12)


@batiment("gaz_rack_descente", "industrie", (15, 14, 11), niveau=2, zones=("gaz",), cave=2, note="bout du pont de tuyaux : arrive à l'ouest, chaque tuyau descend à sa vanne et entre dans le sol")
def gaz_rack_descente(v, alea, o):
    portique(v, 3)
    lit(v, 0, 7)
    rack_passerelle(v, 0, 5)
    v.pose(6, 11, 8, "d:garde_corps[west=true]")
    for x, z in rect(5, 1, 13, 7):
        v.pose(x, 0, z, "d:beton_piste")
        v.pose(x, -1, z, "d:beton_banche")
    for y, l, x0 in ((8, BAS, 7), (11, HAUT, 11)):
        for d, e in l:
            z = 1 + d
            tuyau(v, [(7, y, z), (x0, y, z), (x0, 1, z)], e)
            v.pose(x0 + 1, 2, z, "u:vanne[facing=east]") if v.libre(x0 + 1, 2, z) and False else None
            v.pose(x0, 3, z + (1 if d < 5 else -1), "air")
    portique(v, 9, haut=False)
    for z in (1, 7):
        for y in range(8, 11):
            v.pose(9, y, z, ACIER)
    for z in range(1, 8):
        v.pose(9, 10, z, ACIER)
    for d, e in BAS:
        v.pose(8, 1, 1 + d, "d:conduit"), v.pose(8, 2, 1 + d, "u:vanne[facing=east]")
    for d, e in HAUT:
        v.pose(12, 1, 1 + d, "d:conduit"), v.pose(12, 2, 1 + d, "u:vanne[facing=east]")
    v.entree(4, 9)


# ------------------------------------------------------------------------------------------------ cuves
def virole(v, cx, cz, r, y0, y1, e, bande=JAUNE, dedans="air", soudure="d:carlingue_grise"):
    """Paroi d'une cuve : anneau du pied et ceinture du haut plus sombres, bande de couleur."""
    cylindre(v, cx, cz, r, y0, y1, e, 1, dedans)
    cylindre(v, cx, cz, r, y0, y0, soudure)
    if bande:
        cylindre(v, cx, cz, r, y1 - 1, y1 - 1, bande)


def escalier_cuve(v, s, y0, y1, depart=0, sens=1, pas=0.5):
    """Escalier hélicoïdal contre une cuve (cases s) : dalles d'un demi-bloc par case, garde-corps dehors. Renvoie (case du départ, case du haut)."""
    ch = tour_de(s)
    if sens < 0:
        ch = ch[::-1]
    n = int((y1 - y0) / pas)
    ch = [ch[(depart + i) % len(ch)] for i in range(n + 1)]
    m = {}
    for i, (x, z) in enumerate(ch):
        k = i + 1
        y, haut = y0 + (k - 1) // 2, k % 2 == 0
        v.pose(x, y, z, "d:tole_larmee_dalle[type=%s]" % ("top" if haut else "bottom"))
        for f, (dx, dz) in VEC.items():
            q = (x + dx, z + dz)
            if q in s or q in ch:
                continue
            m.setdefault((q[0], y + (1 if haut else 0), q[1]), set()).add(OPP[f])
    for q, c in m.items():
        if v.dedans(*q) and v.libre(*q):
            v.pose(*q, avec("d:garde_corps", **{h: h in c for h in HOR}))
    return ch[0], ch[-1]


def cuvette(v, x0, z0, x1, z1, h=1, sol="d:beton_piste", mur="d:beton_banche", dalle="d:beton_banche_dalle"):
    """Cuvette de rétention : dalle, muret de h blocs et demi."""
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            v.pose(x, 0, z, sol)
            v.pose(x, -1, z, "stone") if v.cave else None
    for x, z in couronne(rect(x0, z0, x1, z1)):
        for y in range(-v.cave, h + 1):
            v.pose(x, y, z, mur)
        v.pose(x, h + 1, z, avec(dalle, type="bottom"))


def franchir(v, x, z, face, h=1):
    """Marches qui passent par-dessus le muret d'une cuvette, dans le sens `face` (x, z : case du muret)."""
    dx, dz = VEC[face]
    v.pose(x, h + 1, z, "d:tole_larmee_dalle[type=bottom]")
    for s, f in ((-1, face), (1, OPP[face])):
        for k in range(1, h + 1):
            v.pose(x + s * dx * k, h + 1 - k, z + s * dz * k, "d:tole_larmee_escalier[facing=%s]" % f)
            for q in range(1, h + 1 - k):
                v.pose(x + s * dx * k, q, z + s * dz * k, "d:beton_banche")


@batiment("gaz_cuve_petite", "industrie", (27, 15, 16), niveau=2, zones=("gaz",), cave=3, note="batterie de trois petites cuves reliées par une passerelle, pompes au pied")
def gaz_cuve_petite(v, alea, o):
    cuvette(v, 1, 1, 25, 13)
    peau = ("d:conteneur_paroi_blanc[facing=north]", "d:panneau_carlingue", "d:conteneur_paroi_blanc[facing=north]")
    C = [(5, 5), (13, 5), (21, 5)]
    H = [8, 10, 8]
    for (cx, cz), h, e in zip(C, H, peau):
        s = rond(cx, cz, 3)
        for x, z in rond(cx, cz, 3):
            v.pose(x, 1, z, "d:beton_banche")
        cylindre(v, cx, cz, 3, 2, h, e, 0)
        cylindre(v, cx, cz, 3, h - 1, h - 1, "yellow_terracotta")
        for x, z in s:
            v.pose(x, h + 1, z, "d:tole_larmee")
        garde(v, s, h + 1)
        v.pose(cx, h + 2, cz - 1, "d:conduit")
        v.pose(cx, h + 3, cz - 1, "u:vanne[facing=south]")
    # passerelles entre les cuves (la plus haute : marches)
    for a, b, h in ((9, 9, 9), (17, 17, 9)):
        for x in (a,):
            v.pose(x, 9, 5, "d:tole_larmee")
            v.pose(x, 9, 4, "d:tole_larmee")
    v.pose(9, 10, 5, "air"), v.pose(9, 10, 4, "air"), v.pose(17, 10, 5, "air"), v.pose(17, 10, 4, "air")
    for x, f in ((9, "east"), (17, "west")):
        for z in (4, 5):
            v.pose(x, 10, z, "d:tole_larmee_escalier[facing=%s]" % f)
    for x in (8, 10, 16, 18):
        for z in (4, 5):
            for y in (10, 11, 12):
                if "garde_corps" in v.nom_de(x, y, z):
                    v.pose(x, y, z, "air")
    for x in (9, 17):
        v.pose(x, 11, 6, "d:garde_corps[north=true]"), v.pose(x, 11, 3, "d:garde_corps[south=true]"), v.pose(x, 10, 6, "d:garde_corps[north=true]"), v.pose(x, 10, 3, "d:garde_corps[south=true]")
    # échelle de la première cuve
    echelle(v, 5, 9, 1, 9, "south")
    for y in (10, 11):
        if "garde_corps" in v.nom_de(5, y, 9):
            v.pose(5, y, 9, "air")
    # pompes, collecteur, vannes
    for i, (cx, cz) in enumerate(C):
        x = cx + (2 if i == 0 else 0)
        tuyau(v, [(x, 2, 8 if i else 8), (x, 2, 10)], "d:conduit")
        v.pose(x, 2, 7, "d:conduit") if v.libre(x, 2, 7) else None
        v.pose(x, 1, 10, "d:pompe_hydraulique[facing=south]")
        v.pose(x, 2, 10, "air")
        v.pose(x + 1, 1, 10, "d:conduit")
        v.pose(x + 1, 2, 10, "u:vanne[facing=south]")
    for x in range(3, 25):
        if v.libre(x, 1, 11):
            v.pose(x, 1, 11, "u:tuyau[axis=x]")
    v.conteneur(2, 1, 12, "t2_caisse_outils", "south")
    v.conteneur(24, 1, 9, "t3_jerricans_essence", "west")
    v.conteneur(16, 1, 9, "t2_servante", "south")
    v.pose(3, 1, 12, "d:fut_renverse[facing=east]") if False else None
    franchir(v, 13, 13, "north")
    v.vide(13, 1, 11, 13, 1, 11)
    v.pose(13, 1, 11, "air"), v.pose(12, 1, 11, "d:conduit"), v.pose(14, 1, 11, "d:conduit")
    v.entree(13, 15)
    v.usure(1, 2, 1, 25, 12, 13, "d:conteneur_paroi_blanc", "d:conteneur_paroi_gris[facing=north]", .04)


def toit_cuve(v, cx, cz, r, y, fleche=2, e="d:carlingue_grise", dalle="d:carlingue_grise_dalle"):
    """Toit bombé (demi-blocs), plein sous la dernière couche. Renvoie {case: hauteur du dessus}."""
    haut = {}
    for x, z in rond(cx, cz, r):
        d = min(1.0, math.hypot(x - cx, z - cz) / (r + 0.35))
        k = int(round(2 * fleche * (1 - d ** 1.7)))
        for q in range(k // 2):
            v.pose(x, y + q, z, e)
        if k % 2 or k == 0:
            v.pose(x, y + k // 2, z, avec(dalle, type="bottom"))
        haut[x, z] = y + (k + 1) // 2
    return haut


@batiment("gaz_cuve_moyenne", "industrie", (27, 20, 28), niveau=3, zones=("gaz",), cave=3, note="cuve de stockage, escalier hélicoïdal ; vide, un survivant s'est installé dedans par le trou d'homme")
def gaz_cuve_moyenne(v, alea, o):
    cuvette(v, 1, 1, 25, 25)
    cx, cz, r, h = 13, 12, 8, 12
    s = rond(cx, cz, r)
    for x, z in rond(cx, cz, r + 1):
        v.pose(x, 0, z, "d:beton_banche")
    virole(v, cx, cz, r, 1, h, "d:panneau_carlingue")
    v.usure(1, 2, 1, 25, h, 25, "d:panneau_carlingue", "d:panneau_carlingue_use", .06)
    for x, z in s - couronne(s):
        v.pose(x, 0, z, "d:carlingue_grise")
    toit_cuve(v, cx, cz, r, h + 1, 2)
    # escalier et garde-corps du toit
    ch = tour_de(s)
    dep = min(range(len(ch)), key=lambda i: (abs(ch[i][0] - 4), abs(ch[i][1] - 17)))
    a, b = escalier_cuve(v, s, 1, h + 1, dep, 1)
    bord = couronne(s)
    for x, z in bord:
        v.pose(x, h + 1, z, "d:tole_larmee_dalle[type=bottom]")
    garde(v, s, h + 1 - 0, sauf={b})
    m = {q for q in rond(cx, cz, r + 1) - s if abs(q[0] - b[0]) + abs(q[1] - b[1]) <= 1}
    for q in m:
        if "garde_corps" in v.nom_de(q[0], h + 2, q[1]):
            v.pose(q[0], h + 2, q[1], "")
    # évents
    v.pose(cx, h + 3, cz, "d:conduit"), v.pose(cx, h + 4, cz, "u:vanne[facing=south]")
    v.pose(cx + 4, h + 3, cz - 2, "d:conduit"), v.pose(cx + 4, h + 4, cz - 2, "d:conduit")
    # trou d'homme au sud, tôle déposée à côté
    v.vide(cx, 1, cz + r, cx, 2, cz + r)
    v.pose(cx, 3, cz + r, "d:carlingue_grise")
    v.pose(cx + 1, 1, cz + r + 1, "d:porte_au_sol[facing=south]")
    # tuyau de soutirage et vannes, sortie par-dessus le muret
    tuyau(v, [(cx + 5, 2, cz + 6), (cx + 5, 2, cz + 11), (cx + 5, 3, cz + 11), (cx + 5, 3, cz + 14)], "u:tuyau")
    v.pose(cx + 5, 3, cz + 9, "u:vanne[facing=south]")
    v.pose(cx + 5, 1, cz + 9, "d:beton_banche_mur")
    tuyau(v, [(cx - 4, 1, cz + 8), (cx - 4, 1, cz + 11), (cx - 8, 1, cz + 11), (cx - 8, 1, cz + 4)], "d:conduit")
    # le campement
    v.meuble(cx - 5, 1, cz - 3, "lit_simple" if alea.random() < .5 else "matelas" if False else "lit_simple", "east")
    v.pose(cx, 1, cz - 1, "c:rechaud" if False else "campfire[lit=false,facing=north]")
    v.meuble(cx + 1, 1, cz + 1, "fauteuil_use", "north")
    v.meuble(cx - 2, 1, cz, "chaise_bois_renversee", "east")
    v.conteneur(cx - 2, 1, cz - 6, "t2_etagere_conserves", "south")
    v.conteneur(cx, 1, cz - 7, "t4_cantine", "south")
    v.conteneur(cx + 2, 1, cz - 6, "t3_jerricans_essence", "south")
    v.conteneur(cx + 5, 1, cz - 3, "t2_sac_randonnee", "west")
    v.conteneur(cx + 6, 1, cz + 1, "t3_sac_chasse", "west")
    v.conteneur(cx - 6, 1, cz + 3, "munitions3_loot_munitions_4", "east")
    v.pose(cx + 4, 1, cz + 4, "d:jonchee[taille=grand]")
    v.pose(cx - 3, 1, cz + 5, "d:papiers_au_sol[facing=south]")
    v.pose(cx, 4, cz - 7, "d:lanterne_fer[facing=south,pose=mur]") if "mur" in B.DEFS["heraliz_decors:lanterne_fer"]["p"]["pose"] else None
    v.conteneur(21, 1, 22, "t3_extincteur_chariot", "north")
    v.conteneur(4, 1, 22, "t2_caisse_outils", "north")
    franchir(v, 13, 25, "north")
    franchir(v, 4, 1, "south")
    v.entree(13, 27)
    v.entree(4, 0, "north", principale=False) if False else None
    eclairer(v, "d:lampe_urgence", haute="d:lampe_urgence")


@batiment("gaz_cuve_eventree", "industrie", (39, 20, 38), niveau=4, zones=("gaz",), cave=3, unique=True, note="grande cuve éventrée par l'explosion, toit flottant effondré dedans, lances des pompiers restées là")
def gaz_cuve_eventree(v, alea, o):
    cx, cz, r, h = 19, 17, 13, 13
    cuvette(v, 1, 1, 37, 34)
    s, bord = rond(cx, cz, r), couronne(rond(cx, cz, r))
    for x, z in rond(cx, cz, r + 1):
        v.pose(x, 0, z, "d:beton_banche")
    for x, z in s:
        v.pose(x, 0, z, "d:carlingue_grise")
    virole(v, cx, cz, r, 1, h, "d:panneau_carlingue", dedans=None)
    # la déchirure : une seule, franche, du sol jusqu'au bord ; dedans tout est noir de suie, les tôles s'ouvrent vers l'extérieur comme une boîte de conserve
    NOIR, SUIE, AXE = "blackstone", "basalt", 322
    ouv = lambda x, z: (math.degrees(math.atan2(x - cx, z - cz)) + 360) % 360  # noqa: E731   0 = sud, 90 = est
    zig = [[float(alea.uniform(-1, 1)) for _ in range(8)] for _ in range(2)]
    demi = lambda y, c: 9 + 17 * ((y - 1) / (h - 1)) ** .75 + 2.6 * zig[c][(y - 1) // 2 % 8] * (1 if 1 < y < h else .3)  # noqa: E731
    for x, z in bord:
        da = (ouv(x, z) - AXE + 180) % 360 - 180
        for y in range(1, h + 1):
            d = demi(y, int(da > 0))
            if abs(da) < d:
                v.pose(x, y, z, "")
            elif abs(da) < d + 5:
                v.pose(x, y, z, SUIE)
    for x, z in couronne(rond(cx, cz, r - 1)):                        # doublure de suie : on voit du noir par la brèche
        da = abs((ouv(x, z) - AXE + 180) % 360 - 180)
        for y in range(1, h):
            if da > demi(y, 0) + 7:
                v.pose(x, y, z, NOIR)
    for c, sg in ((0, -1), (1, 1)):                                   # les deux volets de tôle, ouverts vers l'extérieur
        for y in range(2, h + 1):
            a = math.radians(AXE + sg * (demi(y, c) + 2))
            rx, rz, tx, tz = math.sin(a), math.cos(a), math.cos(a) * sg, -math.sin(a) * sg
            L = 1.5 + 3.7 * math.sin(math.pi * (y - 1) / h) ** .8                      # bord courbe, d'un seul trait : pas de cubes isolés
            for k in range(1, int(L * 2) + 1):
                q = (int(round(cx + rx * (r + k * .40) + tx * k * .34)), y, int(round(cz + rz * (r + k * .40) + tz * k * .34)))
                if v.dedans(*q) and v.libre(*q) and (q[0], q[2]) not in s:
                    v.pose(*q, SUIE if k == 1 else "d:panneau_carlingue")
    for x, z, e in ((14, 32, "d:panneau_carlingue"), (12, 31, "d:panneau_carlingue"), (13, 31, "d:panneau_carlingue"), (13, 32, "d:panneau_carlingue"), (12, 32, SUIE), (6, 28, "d:panneau_carlingue"),
                    (7, 28, "d:panneau_carlingue"), (7, 29, "d:panneau_carlingue"), (8, 30, "d:carlingue_grise_dalle[type=bottom]"), (15, 32, "d:carlingue_grise_dalle[type=bottom]")):
        if v.libre(x, 1, z):
            v.pose(x, 1, z, e)
    # toit flottant effondré en biais : posé au fond côté brèche, resté accroché en haut au nord-est
    ang = math.radians(142)
    for x, z in rond(cx, cz, r - 2):
        t = ((x - cx) * math.sin(ang) + (z - cz) * math.cos(ang)) / r            # -1 (côté brèche) à 1 (fond)
        if t > -.12:
            y = 1 + (t + .12) * 7.2
            yy, demi = int(y), y - int(y) >= .5
            if alea.random() < .93:
                v.pose(x, yy, z, "d:tole_larmee" if demi else "d:tole_larmee_dalle[type=bottom]")
    # sol noirci devant et dans la brèche, nappe de brut autour : deux grandes plaques aux bords doux
    for x, z in rond(13, 26, 12) | rond(cx, cz, r - 2):
        d = math.hypot(x - 14, z - 25) + 1.3 * math.sin(x * .9 + z * .4) + 1.1 * math.cos(z * 1.1 - x * .3)
        if v.lire(x, 0, z) > 1 and (d < 11 or (x, z) in s) and "banche" not in v.nom_de(x, 1, z) and v.nom_de(x, 0, z) != "heraliz_decors:beton_banche":
            v.pose(x, 0, z, NOIR if d < 7.5 or (x, z) in s and d < 14 else "black_terracotta" if d < 11 else "d:carlingue_grise")
    # chemin de ronde de la ceinture, côté resté debout, et son escalier
    ch = tour_de(s)
    dep = min(range(len(ch)), key=lambda i: (abs(ch[i][0] - (cx + r + 1)) + abs(ch[i][1] - (cz + 5))))
    a, b = escalier_cuve(v, s, 1, h, len(ch) - 1 - dep, -1)
    i = ch.index(b)
    ronde = [ch[(i - k) % len(ch)] for k in range(0, 24)]
    for x, z in ronde:
        v.pose(x, h, z, "d:tole_larmee")
    R = set(ronde)
    for x, z in ronde:
        for f, (dx, dz) in VEC.items():
            q = (x + dx, z + dz)
            if q in R or q in s or q == ch[(i + 1) % len(ch)]:
                continue
            if v.libre(q[0], h + 1, q[1]):
                n = v.nom_de(q[0], h + 1, q[1])
                v.pose(q[0], h + 1, q[1], avec("d:garde_corps", **{k: k == OPP[f] for k in HOR}))
    # ce que les pompiers ont laissé
    v.conteneur(9, 1, 32, "t3_malle_pompier", "north")
    v.conteneur(12, 1, 23, "t3_motopompe", "south")
    v.conteneur(18, 1, 32, "t3_tenue_feu", "north")
    v.conteneur(24, 1, 32, "t3_devidoir_lances", "north")
    v.conteneur(16, 1, 20, "t4_futs", "south")
    v.conteneur(11, 1, 17, "t4_caisse_genie", "east")
    v.conteneur(33, 1, 5, "t4_jerricans", "south")
    v.conteneur(4, 1, 5, "t3_caisse_securite_civile", "south")
    for x, z, t in ((15, 25, "grand"), (17, 23, "moyen"), (11, 28, "petit"), (21, 26, "petit"), (14, 21, "moyen")):
        if v.libre(x, 1, z) and v.lire(x, 0, z) > 1:
            v.pose(x, 1, z, "d:gravats[taille=%s]" % t)
    v.pose(16, 1, 27, "d:sac_mortuaire[facing=east]")
    v.pose(20, 1, 28, "d:masque_gaz_au_sol[facing=south]")
    tuyau(v, [(cx + 9, 2, cz + 9), (cx + 9, 2, cz + 14), (cx + 9, 3, cz + 14), (cx + 9, 3, cz + 19)], "u:tuyau")
    v.pose(cx + 9, 3, cz + 12, "u:vanne[facing=south]")
    # muret soufflé devant la brèche
    for x in range(9, 15):
        k = 2 if x in (9, 14) else 1
        for y in range(k, 3):
            v.pose(x, y, 34, "")
        if x in (10, 13):
            v.pose(x, 1, 34, "d:gravats[taille=grand]")
    franchir(v, 28, 34, "north")
    franchir(v, 33, 1, "south") if False else None
    v.entree(28, 36)
    v.entree(11, 35, principale=False)


def charpente(v, cx, cz, y, troncons, e=None, croix=True, pas=1):
    """Pylône carré : troncons = [(demi-largeur, hauteur)] du bas vers le haut ; croix de Saint-André lisses sur les quatre faces. Renvoie la hauteur du dessus."""
    e = e or TREILLIS_ROUGE
    mat = MAT_ROUGE if e == TREILLIS_ROUGE else "acier"

    def bloc(x, q, z):
        if v.dedans(x, q, z) and v.libre(x, q, z):
            v.pose(x, q, z, e)
    for n, (d, h) in enumerate(troncons):
        for k in range(h):
            for sx in (-1, 1):
                for sz in (-1, 1):
                    bloc(cx + sx * d, y + k, cz + sz * d)
        w = 2 * d - 1
        for k in range(max(1, h // w) if croix else 0):
            q, m = y + k * w, min(w, h - k * w)
            for c in (-d, d):
                poutre(v, cx - d + 1, q, cz + c, "east", "1x1", m, mat, (False, False)), poutre(v, cx + d - 1, q, cz + c, "west", "1x1", m, mat, (False, False))
                poutre(v, cx + c, q, cz - d + 1, "south", "1x1", m, mat, (False, False)), poutre(v, cx + c, q, cz + d - 1, "north", "1x1", m, mat, (False, False))
        y += h
        for a in range(-d, d + 1):
            for q in ((cx + a, cz - d), (cx + a, cz + d), (cx - d, cz + a), (cx + d, cz + a)):
                bloc(q[0], y, q[1])
        s = troncons[n + 1][0] if n + 1 < len(troncons) else d
        if s != d:
            for a in range(-s, s + 1):
                for q in ((cx + a, cz - s), (cx + a, cz + s), (cx - s, cz + a), (cx + s, cz + a)):
                    bloc(q[0], y, q[1])
        y += 1
    return y


def pied_sphere(v, cx, cz, cy, R, n=8, dec=22.5, e="d:beton_polaire", gaine="polished_deepslate_wall"):
    for i in range(n):
        a = math.radians(dec + 360 * i / n)
        x, z = int(round(cx + (R - .6) * math.cos(a))), int(round(cz + (R - .6) * math.sin(a)))
        for y in range(1, cy + 1):
            if v.libre(x, y, z):
                v.pose(x, y, z, e if y < 4 else gaine if False else e)
        for d in (0, -1, -2):
            v.pose(x, d, z, "d:beton_banche")


@batiment("gaz_sphere", "industrie", (42, 24, 25), niveau=3, zones=("gaz",), cave=3, note="deux sphères de gaz liquéfié sur poteaux, passerelle commune, couronne d'arrosage, pompes dessous")
def gaz_sphere(v, alea, o):
    R, cy = 7, 11
    C = ((10, 11), (31, 11))
    dalle = rond(10, 11, 9) | rond(31, 11, 9) | rect(10, 5, 31, 17)
    for x, z in dalle:
        v.pose(x, 0, z, "d:beton_piste"), v.pose(x, -1, z, "stone")
    for x, z in couronne(dalle):
        for y in (0, -1, -2):
            v.pose(x, y, z, "d:beton_banche")
    for k, (cx, cz) in enumerate(C):
        sphere(v, cx, cy, cz, R, "d:panneau_polaire_blanc" if o.get("peau") == 1 else "d:enduit_blanc", None)
        # ceinture et calotte
        for x, z in couronne(rond(cx, cz, R)):
            v.pose(x, cy, z, "yellow_terracotta")
        pied_sphere(v, cx, cz, cy - 1, R)
        # contreventement
        for i in range(8):
            a, c = math.radians(22.5 + 45 * i), math.radians(22.5 + 45 * (i + 1))
            p, q = [(int(round(cx + (R - .6) * math.cos(t))), int(round(cz + (R - .6) * math.sin(t)))) for t in (a, c)]
            n = max(abs(p[0] - q[0]), abs(p[1] - q[1]))
            for t in range(1, n):
                x, z = int(round(p[0] + (q[0] - p[0]) * t / n)), int(round(p[1] + (q[1] - p[1]) * t / n))
                if v.libre(x, 5, z):
                    v.pose(x, 5, z, "polished_deepslate_wall")
        # couronne d'arrosage au-dessus de l'équateur
        for x, z in couronne(rond(cx, cz, 5)):
            y = cy + 6
            if v.libre(x, y, z):
                v.pose(x, y, z, "d:conduit")
        # chapeau : plateforme, soupapes
        p = rond(cx, cz, 2)
        for x, z in p:
            v.pose(x, cy + R + 1, z, "d:tole_larmee")
        garde(v, p, cy + R + 1)
        v.pose(cx - 1, cy + R + 2, cz, "d:conduit"), v.pose(cx - 1, cy + R + 3, cz, "u:vanne[facing=south]"), v.pose(cx + 1, cy + R + 2, cz - 1, "d:conduit")
        # descente de tuyau et pompe
        tuyau(v, [(cx, 3, cz), (cx, 1, cz)], "u:tuyau")
        v.pose(cx, 2, cz + 1, "u:vanne[facing=south]")
        tuyau(v, [(cx, 1, cz + 1), (cx, 1, 15), (cx + (4 if k == 0 else -4), 1, 15)], "d:conduit")
        v.pose(cx + (5 if k == 0 else -5), 1, 15, "d:pompe_hydraulique[facing=south]")
    # passerelle à mi-hauteur entre les deux sphères, escalier au milieu
    y = cy
    pas = rect(18, 10, 23, 12)
    plancher(v, pas, y, "d:tole_larmee", False)
    esc = [(20, 13 + i) for i in range(0)]
    # tour d'escalier au milieu : quatre poteaux, volées en zigzag
    for x, z in ((18, 10), (23, 10), (18, 15), (23, 15)):
        for q in range(1, y + (1 if z == 10 else 0)):
            v.pose(x, q, z, ACIER)
    v.volee(19, 1, 13, "east", 4, "d:tole_larmee_escalier")
    plancher(v, rect(23, 13, 23, 14), 4, garde_=False)
    v.volee(22, 5, 14, "west", 4, "d:tole_larmee_escalier")
    plancher(v, rect(18, 13, 18, 14), 8, garde_=False)
    v.volee(19, 9, 13, "east", 3, "d:tole_larmee_escalier")
    plancher(v, rect(22, 13, 22, 13), 11, garde_=False)
    for q in ((22, 13),):
        pas |= {q}
    garde(v, pas, y, sauf={(21, 13)})
    garde(v, rect(23, 13, 23, 14), 4, sauf={(22, 13), (22, 14)})
    garde(v, rect(18, 13, 18, 14), 8, sauf={(19, 13), (19, 14)})
    # échelons sur chaque sphère, de la passerelle au chapeau
    for cx, sx in ((10, 1), (31, -1)):
        prof = {}
        for dx in range(0, R + 1):
            for q in range(cy + R, cy - 1, -1):
                if v.lire(cx + sx * dx, q, 11) > 1:
                    prof[dx] = q
                    break
        for dx in range(3, R + 1):
            a, c = prof.get(dx, cy), prof.get(dx - 1, cy + R)
            for q in range(a + 1, c + 1):
                if v.libre(cx + sx * dx, q, 11):
                    v.pose(cx + sx * dx, q, 11, "d:echelle_jaune[facing=%s]" % ("east" if sx > 0 else "west"))
        for z in (11,):
            for q in (cy + R + 2,):
                if "garde_corps" in v.nom_de(cx + sx * 3, q, z):
                    v.pose(cx + sx * 3, q, z, "air")
    # collecteur au sud, rejoint le pont de tuyaux
    for x in range(8, 34):
        if v.libre(x, 1, 18) and v.dedans(x, 1, 18):
            v.pose(x, 1, 18, "u:tuyau[axis=x]")
            if v.lire(x, 0, 18) == 0:
                v.pose(x, 0, 18, "d:beton_banche") if x % 5 == 0 else None
    for x in (15, 26):
        v.pose(x, 1, 16, "d:conduit"), v.pose(x, 1, 17, "d:conduit")
    v.pose(20, 2, 18, "u:vanne[facing=south]")
    v.conteneur(12, 1, 8, "t3_extincteur_chariot", "south")
    v.conteneur(29, 1, 7, "t2_servante", "south")
    v.conteneur(20, 1, 8, "t3_valise_scientifique", "south")
    v.conteneur(33, 1, 14, "t4_bobine_cable", "west")
    v.conteneur(20, 12, 10, "t3_sac_carabine", "south")
    v.pose(6, 1, 20, "d:panneau_danger[facing=south]") if v.dedans(6, 1, 20) and v.lire(6, 0, 20) > 1 else None
    v.entree(20, 20)
    v.entree(20, 3, "north", principale=False)


@batiment("gaz_torchere", "industrie", (25, 66, 25), niveau=2, zones=("gaz",), cave=3, unique=True, note="torchère de 60 m tenue par une charpente rouge, ballon de purge, poste d'allumage")
def gaz_torchere(v, alea, o):
    cx, cz, H = 12, 10, 58
    for x, z in rect(6, 4, 18, 16):
        v.pose(x, 0, z, "d:beton_piste"), v.pose(x, -1, z, "stone")
    # charpente : tronçons carrés de plus en plus étroits, croix sur chaque face, ceinture à chaque étage
    y0 = charpente(v, cx, cz, 1, ((5, 10), (5, 10), (4, 8), (4, 8), (3, 6), (3, 6)))
    for sx in (-1, 1):
        for sz in (-1, 1):
            for x in (4, 5, 6):
                for z in (4, 5, 6):
                    for y in (-2, -1, 0):
                        v.pose(cx + sx * x, y, cz + sz * z, "d:beton_banche")
    # fût de la torchère, bandes rouges et blanches en haut, nez brûlé
    for y in range(1, H + 1):
        v.pose(cx, y, cz, "u:tuyau[axis=y]" if y < H - 14 else "d:panneau_polaire_rouge" if (y - H + 14) // 4 % 2 == 0 else "d:panneau_polaire_blanc")
    for y in range(H - 1, H + 3):
        for dx, dz in list(VEC.values()) + [(0, 0)]:
            v.pose(cx + dx, y, cz + dz, "d:panneau_carlingue_brule" if (dx or dz) or y < H + 2 else "air")
    v.pose(cx, H + 2, cz, "basalt") if False else None
    # plateforme haute, feux rouges
    pl = rect(cx - 3, cz - 3, cx + 3, cz + 3) - {(cx, cz)}
    for x, z in pl:
        v.pose(x, H - 7, z, "d:tole_larmee")
    garde(v, pl | {(cx, cz)}, H - 7)
    v.pose(cx + 2, H - 6, cz + 2, "lightning_rod[facing=up]"), v.pose(cx - 2, H - 6, cz - 2, "lightning_rod[facing=up]")
    # échelle à crinoline sur le fût, paliers
    for y in range(1, H - 6):
        v.pose(cx, y, cz + 1, "d:echelle_jaune[facing=south]")
    v.pose(cx, H - 7, cz + 1, "d:echelle_jaune[facing=south]")
    for y in (18, 36):
        q = {(cx - 1, cz + 1), (cx + 1, cz + 1), (cx - 1, cz + 2), (cx, cz + 2), (cx + 1, cz + 2)}
        for x, z in q:
            v.pose(x, y, z, "d:tole_larmee")
        garde(v, q | {(cx, cz + 1)}, y)
    # ballon de purge couché sur berceaux
    for x in range(8, 17):
        for y, z in ((2, 19), (2, 20), (2, 21), (3, 19), (3, 21), (4, 19), (4, 20), (4, 21), (3, 20), (5, 20), (1, 20), (3, 18), (3, 22)):
            bout = x in (8, 16)
            if bout and (y, z) in ((1, 20), (5, 20), (3, 18), (3, 22)):
                continue
            v.pose(x, y, z, "d:carlingue_grise" if bout or x == 12 else "diamond_block")
    for x in (10, 14):
        for z in range(18, 23):
            v.pose(x, 1, z, "d:beton_banche"), v.pose(x, 0, z, "d:beton_banche"), v.pose(x, -1, z, "d:beton_banche")
    tuyau(v, [(12, 6, 20), (12, 7, 20), (12, 7, cz + 7), (12, 7, cz + 7)], "d:gaine_calorifugee")
    tuyau(v, [(12, 7, cz + 7), (12, 7, cz + 3), (11, 7, cz + 3), (11, 7, cz), (11, 6, cz)], "d:gaine_calorifugee")
    v.pose(8 + 1, 6, 20, "u:vanne[facing=south]") if False else None
    # poste d'allumage
    v.piece(18, 0, 18, 23, 4, 23, mur="prismarine_bricks", sol="d:beton_piste", plafond="d:beton_banche")
    v.boite(17, 4, 17, 24, 4, 24, "d:beton_banche")
    v.murs(18, 1, 18, 23, 1, 23, "d:beton_banche")
    v.porte(20, 1, 23, "spruce_door", "south"), v.entree(20, 24)
    v.pose(22, 2, 23, "glass_pane"), v.pose(18, 2, 21, "glass_pane"), v.pose(18, 2, 20, "glass_pane")
    v.pose(22, 3, 23, "prismarine_bricks")
    v.meuble(19, 1, 19, "pupitre_commande", "south")
    v.meuble(21, 1, 19, "armoire_electrique", "south")
    v.conteneur(22, 1, 19, "t2_servante", "south")
    v.conteneur(22, 1, 22, "t3_extincteurs", "west")
    v.conteneur(19, 1, 22, "t2_caisse_outils", "east")
    v.conteneur(8, 1, 13, "t3_jerricans_essence", "east")
    v.conteneur(cx + 1, H - 6, cz - 2, "t4_sac_a_dos", "south")
    v.pose(20, 3, 20, "d:lampe_urgence")
    v.entree(cx, 17, principale=False)
    v.pose(5, 1, 17, "u:panneau_radiation[facing=south]") if False else None


# ------------------------------------------------------------------------------------------------ unité de distillation
def colonne(v, cx, cz, r, y0, y1, e, paliers=(), bande=None, bouchon="d:carlingue_grise", ech=None, jupe=3):
    """Colonne : jupe de béton, viroles, fond et dôme, paliers ronds avec garde-corps ; ech : (dx, dz, face) de l'échelle qui monte de palier en palier."""
    s = rond(cx, cz, r)
    for x, z in s:
        for y in range(1, jupe + 1):
            v.pose(x, y, z, "d:beton_banche")
        for y in (0, -1, -2):
            v.pose(x, y, z, "d:beton_banche")
        for y in range(jupe + 1, y1 + 1):
            v.pose(x, y, z, e)
    for y in range(jupe + 1, y1 + 1, 7):
        for x, z in couronne(s):
            v.pose(x, y, z, bouchon)
    if bande:
        for x, z in couronne(s):
            v.pose(x, y1 - 2, z, bande)
    if r > 1.2:
        for x, z in rond(cx, cz, r - 1):
            v.pose(x, y1 + 1, z, bouchon)
    P = []
    for y in paliers:
        q = rond(cx, cz, r + 1.6) - s
        for x, z in q:
            v.pose(x, y, z, "d:tole_larmee")
        P.append((y, q))
    if ech:
        dx, dz, f = ech
        for y in range(1, max(paliers) + 1):
            v.pose(cx + dx, y, cz + dz, "d:echelle_jaune[facing=%s]" % f)
        for y, q in P:
            q.discard((cx + dx, cz + dz))
    for y, q in P:
        garde(v, q | s | ({(cx + ech[0], cz + ech[1])} if ech else set()), y)
    eclairer(v)
    return s


def ballon(v, x0, x1, y, z, r=1, axe="x", e="diamond_block", bout="d:carlingue_grise", berceaux=True):
    """Ballon ou échangeur couché, sur berceaux de béton."""
    s = [(a, b) for a in range(-r, r + 1) for b in range(-r, r + 1) if a * a + b * b <= r * r + 0.5]
    q = (lambda t, h, w: (t, h, w)) if axe == "x" else (lambda t, h, w: (w, h, t))
    for t in range(x0, x1 + 1):
        for a, b in s:
            if t in (x0, x1) and r > 1 and abs(a) + abs(b) >= r + 1:
                continue
            v.pose(*q(t, y + a, z + b), bout if t in (x0, x1) or (x1 - x0 > 7 and t == (x0 + x1) // 2) else e)
    if berceaux:
        for t in (x0 + 1, x1 - 1):
            for b in range(-r + 1, r) if r > 1 else (0,):
                k = y - r - 1
                while k > 0 and v.dedans(*q(t, k, z + b)) and v.libre(*q(t, k, z + b)):
                    v.pose(*q(t, k, z + b), "d:beton_banche")
                    k -= 1


@batiment("gaz_distillation", "industrie", (56, 52, 38), niveau=4, zones=("gaz",), cave=3, unique=True,
          note="unité de distillation : quatre colonnes, four, charpente à trois étages d'échangeurs, aéroréfrigérants sur le pont de tuyaux, pompes")
def gaz_distillation(v, alea, o):
    # dalle avec caniveaux et bordure
    dalle = rect(1, 2, 54, 33)
    for x, z in dalle:
        v.pose(x, 0, z, "d:beton_piste"), v.pose(x, -1, z, "stone")
    for x, z in couronne(dalle):
        for y in (0, -1, -2, -3):
            v.pose(x, y, z, "d:beton_banche")
    for x in range(3, 53):
        v.pose(x, 0, 24, "iron_trapdoor[half=top]" if False else "wet_sponge")
    # ---- le four, à l'ouest : caisse de tôle sur pieds, brûleurs dessous, cheminée
    fx0, fz0, fx1, fz1 = 4, 6, 14, 15
    for x in range(fx0, fx1 + 1):
        for z in range(fz0, fz1 + 1):
            bord = x in (fx0, fx1) or z in (fz0, fz1)
            if bord and (x - fx0) % 5 == 0 and (z in (fz0, fz1)) or bord and (z - fz0) % 3 == 0 and x in (fx0, fx1):
                for y in range(1, 5):
                    v.pose(x, y, z, "d:beton_banche")
            v.pose(x, 5, z, "polished_deepslate")
            for y in range(6, 17):
                v.pose(x, y, z, ("polished_deepslate" if (x - fx0) % 5 == 0 and z in (fz0, fz1) or (z - fz0) % 3 == 0 and x in (fx0, fx1) else "prismarine_bricks") if bord else "air")
            v.pose(x, 17, z, "polished_deepslate")
    for x in range(fx0 + 1, fx1):                                    # serpentin et briques réfractaires dedans
        for y in range(6, 17):
            v.pose(x, y, fz0 + 1, "gray_terracotta"), v.pose(x, y, fz1 - 1, "gray_terracotta")
    for k, x in enumerate(range(fx0 + 2, fx1 - 1, 2)):
        for y in range(8, 16):
            v.pose(x, y, fz0 + 2, "d:conduit")
    for x in range(fx0 + 1, fx1, 3):
        for z in (9, 12):
            v.pose(x, 4, z, "d:conduit"), v.pose(x, 3, z, "d:conduit")
    tuyau(v, [(fx0 + 1, 3, 10), (fx1 - 1, 3, 10)], "d:conduit")
    # trémie pyramidale puis cheminée
    for k in range(3):
        for x in range(fx0 + 2 + k, fx1 - 1 - k):
            for z in range(fz0 + 2 + k, fz1 - 1 - k):
                v.pose(x, 18 + k, z, "polished_deepslate")
    for y in range(20, 44):
        for x, z in couronne(rond(9, 10.5, 1.5)) if False else {(8, 10), (8, 11), (9, 9), (10, 9), (9, 12), (10, 12), (11, 10), (11, 11)}:
            v.pose(x, y, z, "d:panneau_polaire_rouge" if y >= 40 or 34 <= y < 37 else "d:panneau_polaire_blanc" if y >= 34 else "d:beton_polaire")
        for x, z in ((9, 10), (9, 11), (10, 10), (10, 11)):
            v.pose(x, y, z, "basalt" if y < 43 else "")
    pal = rond(9.5, 10.5, 3.2) - rond(9.5, 10.5, 1.6)
    plancher(v, pal, 31, garde_=False)
    garde(v, pal | rond(9.5, 10.5, 1.6), 31, sauf={(9, 14), (9, 7)})
    # accès au four : escalier extérieur, porte de visite, échelle du toit
    escalier_droit(v, 15, 1, 16, "north", 0)
    v.volee(15, 1, 14, "north", 5, "d:tole_larmee_escalier")
    p5 = rect(15, 7, 16, 9)
    plancher(v, p5, 5, garde_=False)
    garde(v, p5, 5, sauf={(15, 10), (14, 8)})
    for z in range(10, 15):
        v.pose(16, 14 - z + 2, z, "d:garde_corps[west=true]")
    v.vide(14, 6, 8, 14, 7, 8)
    v.pose(13, 6, 8, "air"), v.pose(13, 7, 8, "air")
    v.porte(14, 6, 8, "acacia_door", "east", ouverte=True)
    for y in range(6, 18):
        v.pose(15, y, 7, "d:echelle_jaune[facing=east]")
    v.pose(16, 6, 7, "air")
    toit = rect(fx0, fz0, fx1, fz1)
    garde(v, toit, 17, sauf={(15, 7)})
    for y in range(18, 32):
        v.pose(9, y, 13, "d:echelle_jaune[facing=south]")
    # ---- colonnes
    colonne(v, 21, 11, 2.5, 1, 40, "diamond_block", (10, 18, 26, 34), JAUNE, ech=(3, 0, "east"))           # colonne principale
    colonne(v, 31, 10, 3.5, 1, 24, "d:panneau_carlingue", (9, 17, 24), None, ech=(0, 4, "south"))          # sous vide, large
    colonne(v, 39, 12, 1.5, 1, 30, "diamond_block", (12, 21, 29), None, ech=(0, 2, "south"))               # strippeur
    colonne(v, 45, 9, 2, 1, 34, "d:conteneur_paroi_blanc[facing=north]", (11, 22, 32), JAUNE, ech=(0, 3, "south"))
    # grosses conduites de vapeur : du sommet de chaque colonne vers les condenseurs
    gros_tuyau(v, (21, 42, 11), (21, 42, 6), "d:panneau_polaire_gris") if False else None
    tuyau(v, [(21, 42, 11), (21, 43, 11), (21, 43, 7), (21, 12, 7), (26, 12, 7), (26, 12, 9)], GROS_GRIS)
    tuyau(v, [(31, 26, 10), (31, 28, 10), (36, 28, 10), (36, 8, 10), (36, 8, 17)], GROS_GRIS)
    tuyau(v, [(45, 36, 9), (45, 37, 9), (49, 37, 9), (49, 6, 9), (49, 6, 17)], GROS_JAUNE)
    tuyau(v, [(39, 31, 12), (39, 33, 12), (42, 33, 12), (42, 5, 12), (42, 5, 17)], "d:gaine_calorifugee")
    # passerelles entre colonnes
    for a, b, y, z in ((26, 26, 18, 11), (36, 36, 17, 11)):
        pass
    # ---- charpente des échangeurs : trois étages, escalier au bout
    X0, X1, Z0, Z1 = 18, 50, 17, 22
    niv = (0, 6, 11, 16)
    for x in range(X0, X1 + 1, 8):
        for z in (Z0, Z1):
            for y in range(1, 17):
                v.pose(x, y, z, ACIER)
            for y in (0, -1, -2):
                v.pose(x, y, z, "d:beton_banche")
    for y in niv[1:]:
        s = rect(X0, Z0, X1, Z1)
        for x, z in s:
            v.pose(x, y, z, "d:tole_larmee" if (x, z) not in couronne(s) else "polished_deepslate")
    # échangeurs et ballons sur les étages (axe est-ouest), raccordés d'un étage à l'autre
    ballon(v, 20, 27, 8, 19, 1, berceaux=False), ballon(v, 30, 37, 8, 19, 1, e="d:panneau_carlingue", berceaux=False), ballon(v, 41, 46, 8, 19, 1, berceaux=False)
    ballon(v, 21, 30, 13, 19, 1, e="d:panneau_carlingue", berceaux=False), ballon(v, 35, 45, 13, 19, 1, berceaux=False)
    for x, y, z in ((20 + 1, 7, 19), (27 - 1, 7, 19)):
        pass
    ballon(v, 22, 34, 19, 20, 2, e="d:panneau_carlingue"), ballon(v, 40, 47, 18, 20, 1)
    for x, a, b in ((24, 9, 11), (33, 9, 11), (43, 9, 11), (26, 14, 16), (40, 14, 16)):
        for y in range(a + 1, b):
            v.pose(x, y, 19, "d:conduit")
    for x, y, z in ((22, 1, 19), (32, 1, 19), (43, 1, 19)):
        tuyau(v, [(x, y, z), (x, 6, z)], "d:gaine_calorifugee")
        for q in range(1, 6):
            v.pose(x, q, z, "d:gaine_calorifugee")
    # escalier de la charpente (est) : volées droites en zigzag
    esc = rect(51, 17, 53, 22)
    y = 0
    for k, (a, b) in enumerate(((0, 6), (6, 11), (11, 16))):
        n = b - a
        x = 52 if k % 2 == 0 else 51
        f = "north" if k % 2 == 0 else "south"
        z0 = 23 if k == 0 else 17 if k == 1 else 22
        for i in range(n):
            z = z0 - i if f == "north" else z0 + i
            for q in range(1, 4):
                if v.dedans(x, a + i + 1 + q, z) and "tole_larmee" in v.nom_de(x, a + i + 1 + q, z) and "escalier" not in v.nom_de(x, a + i + 1 + q, z):
                    v.pose(x, a + i + 1 + q, z, "air")
            v.pose(x, a + i + 1, z, "d:tole_larmee_escalier[facing=%s]" % f)
        z1 = z0 - n if f == "north" else z0 + n
        pal = rect(51, z1, 52, z1) if k < 2 else rect(51, z1, 52, z1)
        plancher(v, pal, b, garde_=False)
    for y0_, z in ((6, 17), (11, 22), (16, 17)):
        pass
    # ---- pont de tuyaux au sud, aéroréfrigérants dessus
    for a in range(4, 56, 8):
        portique(v, a, "x", 25)
    lit(v, 0, 55, "x", 25)
    for x in range(6, 50, 5):
        for a, c, p in ((0, 0, "no"), (1, 0, "ne"), (0, 1, "so"), (1, 1, "se")):
            pass
    dessus = rect(5, 25, 50, 31)
    for x, z in dessus:
        v.pose(x, 14, z, "d:tole_larmee" if x % 5 or z in (25, 31) else "polished_deepslate")
    for x in range(4, 56, 8):
        for z in (25, 31):
            for y in (11, 12, 13):
                v.pose(x, y, z, ACIER)
    for x in range(7, 49, 5):
        for z in (26, 29):
            for a, c, p in ((0, 0, "no"), (1, 0, "ne"), (0, 1, "so"), (1, 1, "se")):
                v.pose(x + a, 15, z + c, "d:grand_groupe_ventilation[partie=%s]" % p)
    garde(v, dessus, 14, sauf={(51, 28)})
    echelle(v, 51, 28, 1, 14, "east", dos=None)
    for y in range(1, 15):
        v.pose(50, y, 28, ACIER) if v.libre(50, y, 28) else None
    # pompes sous le pont, sur massifs
    for i, x in enumerate(range(8, 50, 6)):
        v.pose(x, 1, 28, "d:pompe_hydraulique[facing=south]")
        v.pose(x + 1, 1, 28, "d:conduit"), v.pose(x + 1, 2, 28, "u:vanne[facing=south]")
        tuyau(v, [(x + 1, 1, 27), (x + 1, 7, 27)], "d:conduit")
        v.pose(x - 1, 1, 28, "d:conduit"), v.pose(x - 1, 1, 27, "d:conduit"), v.pose(x - 1, 1, 26, "d:conduit")
    # liaisons colonnes - pont
    tuyau(v, [(21, 5, 14), (21, 5, 16), (16, 5, 16), (16, 5, 24), (16, 8, 24), (16, 8, 26)], "d:gaine_calorifugee")
    # butin
    v.conteneur(6, 6, 10, "t4_sac_a_dos", "east")
    v.conteneur(10, 6, 12, "t3_valise_scientifique", "north")
    for x, y, z, n, f in ((20, 1, 21, "t2_servante", "north"), (28, 1, 18, "t3_extincteur_chariot", "south"), (37, 1, 18, "t4_bobine_cable", "south"), (47, 1, 21, "t2_caisse_outils", "north"),
                          (29, 7, 18, "t3_caisse_securite_civile", "south"), (48, 7, 21, "t4_caisse_genie", "north"), (33, 12, 21, "t3_jerricans_essence", "north"), (19, 12, 21, "t2_servante", "north"),
                          (37, 17, 18, "t4_caisse_radio", "south"), (19, 17, 21, "t3_malle_pompier", "north"), (44, 1, 30, "t4_jerricans", "north"), (12, 1, 30, "t4_futs", "north"),
                          (22, 35, 14, "t4_caisse_fusils" if False else "t3_sac_carabine", "south"), (4, 1, 20, "t3_devidoir_lances", "south"), (6, 18, 7, "t4_cantine", "south")):
        v.conteneur(x, y, z, n, f)
    for x, z in ((12, 20), (40, 30), (26, 24)):
        v.pose(x, 1, z, "d:barrage_routier[facing=south]") if v.libre(x, 1, z) and False else None
    v.entree(28, 34)
    v.entree(3, 34, principale=False), v.entree(53, 34, principale=False), v.entree(28, 1, "north", principale=False)
    eclairer(v, "d:lampe_urgence")
