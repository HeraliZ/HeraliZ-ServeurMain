"""Vie d'une aire militaire : conteneurs maritimes, mâts de projecteurs, écrans de béton, nids de sacs, camions, bagages. Toutes les fonctions prennent un Volume et des positions dans ce Volume."""
from _militaire import AIR, BETON, VEC, coin

COULEURS = ("gris", "vert", "gris", "bleu", "blanc", "rouge")


def libre(v, x0, y0, z0, x1, y1, z1):
    return all(v.dedans(x, y, z) and v.libre(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in range(z0, z1 + 1)) and all(v.libre(x, y0, z) for x in range(x0, x1 + 1) for z in (z0, z1))


def conteneur(v, x, y, z, long_=6, axe="x", coul="gris", porte=None):
    """Conteneur maritime de 3 de large et 3 de haut ; (x, z) : coin nord-ouest. porte : bout laissé ouvert (north, south, east, west) ; sinon tout est fermé."""
    lx, lz = (long_, 3) if axe == "x" else (3, long_)
    if not libre(v, x, y, z, x + lx - 1, y + 2, z + lz - 1):
        return False
    paroi = "d:conteneur_paroi_%s[facing=%%s]" % coul
    for a in range(lx):
        for b in range(lz):
            bords = [f for f, t in (("west", a == 0), ("east", a == lx - 1), ("north", b == 0), ("south", b == lz - 1)) if t]
            for h in range(3):
                bout = [f for f in bords if (f in ("west", "east")) == (axe == "x")]
                if h == 2 or bords:
                    e = paroi % (bords[-1] if bords else "north")
                    if bout and h < 2 and porte in (None, bout[0]) and len(bords) == 1:
                        e = "d:conteneur_porte_%s[facing=%s]" % (coul, bout[0]) if porte is None else AIR
                    elif bout and h < 2:
                        e = paroi % bout[0]
                    v.pose(x + a, y + h, z + b, e)
                else:
                    v.pose(x + a, y + h, z + b, AIR)
    return True


def mat(v, x, y, z, haut=11, faces=("north", "south")):
    """Mât d'éclairage : socle, fût mince, deux projecteurs."""
    v.pose(x, y - 1, z, BETON)
    v.boite(x, y, z, x, y + haut - 1, z, "u:lampadaire_mat")
    for f in faces:
        dx, dz = VEC[f]
        if v.libre(x + dx, y + haut - 1, z + dz):
            v.pose(x + dx, y + haut - 1, z + dz, "d:projecteur[pose=mur,facing=%s]" % f)


def ecran(v, x, y, z, n, axe="x", haut=3, sacs=True):
    """Écran anti-éclats : dalles de béton en T (pied au sol), joints creux tous les trois, une arête cassée de temps en temps, sacs de sable au pied d'un côté."""
    PIED = "d:beton_banche_dalle[type=bottom]"
    for i in range(n):
        a, b = (x + i, z) if axe == "x" else (x, z + i)
        if not v.libre(a, y, b):
            continue
        casse = i % 3 == 1 and (x + z + i) % 4 == 0
        h = haut - casse
        v.boite(a, y, b, a, y + h - 1, b, BETON if i % 3 != 2 else "d:beton_banche_mur")
        if casse:
            v.pose(a, y + h, b, PIED)
        for s in (1, -1):
            q = (a, b + s) if axe == "x" else (a + s, b)
            if v.libre(q[0], y, q[1]):
                v.pose(q[0], y, q[1], "c:sacs_sable" if s == 1 and sacs and i % 3 != 2 else PIED)


def nid(v, x, y, z, vers="north", arme="t5_mitrailleuse_trepied", caisse="t4_caisses_munitions"):
    """Nid de sacs de sable de 7 x 6, ouvert à l'arrière ; (x, z) : centre ; vers : direction du tir."""
    fx, fz = VEC[vers]
    rx, rz = -fz, fx
    for a in range(-3, 4):
        for b in range(-2, 4):
            if (abs(a) == 3 and b >= -1) or (b == 3 and abs(a) < 3):
                p = (x + rx * a + fx * b, z + rz * a + fz * b)
                h = 1 if b == 3 and abs(a) <= 1 or abs(a) == 3 and b < 1 else 2
                if v.dedans(p[0], y, p[1]) and v.libre(p[0], y, p[1]):
                    v.boite(p[0], y, p[1], p[0], y + h - 1, p[1], "c:sacs_sable")
    if v.libre(x + fx * 2, y, z + fz * 2):
        coin(v, x + fx * 2, y, z + fz * 2, arme, vers)
    if v.libre(x + rx * 2, y, z + rz * 2):
        coin(v, x + rx * 2, y, z + rz * 2, caisse, vers)


def barrage(v, x, y, z0, z1, trous=()):
    """Ligne de blocs de béton en travers d'une piste (nord-sud), en quinconce, passages laissés dans `trous`."""
    for z in range(z0, z1 + 1):
        if z in trous or z % 4 == 3:
            continue
        a = x + (z // 4) % 2 * 2
        if v.libre(a, y, z):
            v.pose(a, y, z, BETON)
            v.pose(a, y + 1, z, "d:beton_banche_dalle[type=bottom]")
