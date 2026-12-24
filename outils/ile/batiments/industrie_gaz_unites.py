"""Raffinerie de Gaz : ponts de tuyaux, cuves, sphères, torchère. Tuyaux du pont, toujours à la même place : lit du bas en y 8, lit du haut en y 11."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _industrie import *  # noqa: F401,F403,E402

ACIER, TOLE, JAUNE = "iron_block", "d:tole_larmee", "yellow_terracotta"
# (décalage en travers du pont, tuyau)
BAS = ((1, "d:gaine_calorifugee"), (2, "d:conduit"), (4, "u:tuyau"), (5, "d:conduit"))
HAUT = ((1, "u:tuyau"), (3, "d:gaine_calorifugee"), (4, "d:conduit"))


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
    v.pose(11, 9, 5, "u:vanne[facing=south]")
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


@batiment("gaz_rack_descente", "industrie", (12, 14, 11), niveau=2, zones=("gaz",), cave=2, note="bout du pont de tuyaux : arrive à l'ouest et descend au collecteur, vannes")
def gaz_rack_descente(v, alea, o):
    portique(v, 3)
    lit(v, 0, 6)
    rack_passerelle(v, 0, 5)
    for a in range(1, 11):
        v.pose(11, 0, a, "d:beton_piste") if a < 9 else None
    for x in range(5, 12):
        for z in range(1, 9):
            v.pose(x, 0, z, "d:beton_piste")
            v.pose(x, -1, z, "d:beton_banche")
    for y, l in ((8, BAS), (11, HAUT)):
        for d, e in l:
            z, x = 1 + d, 6 if y == 8 else 8
            if y == 11:
                for a in range(7, 9):
                    v.pose(a, 11, z, "u:tuyau[axis=x]" if e == "u:tuyau" else e)
            for q in range(1, y):
                v.pose(x, q, z, "u:tuyau[axis=y]" if e == "u:tuyau" else e)
            if e == "u:tuyau":
                v.pose(x, y, z, "d:carlingue_grise")
            v.pose(x + 1, 2, z, "u:vanne[facing=south]") if e != "u:tuyau" and False else None
    for z in range(1, 8):                                            # collecteur
        v.pose(10, 1, z, "u:tuyau[axis=z]")
    for d, e in BAS:
        v.pose(7, 1, 1 + d, "d:conduit") if v.libre(7, 1, 1 + d) else None
    for z in (2, 5):
        v.pose(10, 2, z, "u:vanne[facing=east]")
    echelle(v, 4, 8, 1, 10, "south") if False else None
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
