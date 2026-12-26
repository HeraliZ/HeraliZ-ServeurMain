"""Pièces en pente : poutres, treillis, câbles et croix LISSES, qui se suivent de bloc en bloc. À prendre à la place des cubes en escalier.

    from diagonales import poutre, treillis, cable, cable_pont, croix, relier

Une pièce MONTE vers `face` (north, east, south, west), au milieu de sa case. Ses bouts tombent sur les coins des cases : une barre 1x1 qui monte vers
l'est va du coin bas ouest au coin haut est de la case. Pentes : « 1x1 » (45 degrés), « 1x2 » (douce : monte de 1 pour 2 d'avance),
« 2x1 » (raide : monte de 2 pour 1), « plate », « droite » (debout) ; le câble a aussi « 1x4 » (très douce).
« plate » et « droite » passent AU MILIEU de la case. À la suite d'une pente (arche, jante, flèche qui finit à plat), prendre « plate_bas » (sur le bord bas de la
case) et « droite_bord » (sur son bord arrière, à l'opposé de `face`) : elles continuent la pente sans décrochage. Pour le câble, « plate » est déjà sur le bord.

    poutre(v, 10, 1, 5, "east", "1x1", 6, "jaune")        six cases, de (10, 1, 5) à (15, 6, 5) ; le bout suivant commence en (16, 7, 5)
    treillis(v, 10, 8, 5, "east", "1x2", 12, "acier")     flèche de grue douce : douze cases d'avance, six de haut
    croix(v, 4, 1, 9, "east", 4, "rouille")               grande croix de 4 x 4 cases, coin bas en (4, 1, 9), étendue vers l'est
    relier(v, (3, 1, 5), (9, 7, 5), "jaune")              contreventement d'un coin à l'autre, pente trouvée toute seule
    cable_pont(v, 0, 20, 40, 5, 7)                        câble porteur entre deux pylônes, avec ses suspentes

Chaque fonction ne pose que dans les cases libres (forcer=True : partout) et renvoie la case où continuer."""
VEC = {"north": (0, -1), "east": (1, 0), "south": (0, 1), "west": (-1, 0)}
OPPOSE = {"north": "south", "south": "north", "east": "west", "west": "east"}
PENTES = ("1x1", "1x2", "2x1", "plate", "droite", "1x4", "plate_bas", "droite_bord")


def pas(pente, i):
    """(avance, hauteur, état) de la pièce de rang i dans une suite."""
    if pente == "1x1":
        return i, i, "1x1"
    if pente == "1x2":
        return i, i // 2, "1x2_haut" if i % 2 else "1x2_bas"
    if pente == "2x1":
        return i // 2, i, "2x1_haut" if i % 2 else "2x1_bas"
    if pente == "1x4":
        return i, i // 4, "1x4_%d" % (i % 4 + 1)
    if pente in ("plate", "plate_bas"):
        return i, 0, pente
    if pente in ("droite", "droite_bord"):
        return 0, i, pente
    raise ValueError("pente inconnue : %s ; choix : %s" % (pente, ", ".join(PENTES)))


def _pose(v, x, y, z, e, forcer):
    if not v.dedans(x, y, z):
        return False
    if forcer or v.libre(x, y, z):
        v.pose(x, y, z, e)
        return True
    d, n = v.nom_de(x, y, z), "heraliz_decors:" + e.split(":", 1)[1]
    if "poutre_pente" in n and d.split("[")[0] == n.split("[")[0] and "pente=1x1" in d and "pente=1x1" in n and ("facing=" + OPPOSE[n.split("facing=")[1].split(",")[0]]) in d:
        v.pose(x, y, z, e.split("[")[0] + "[bout=non,facing=%s,pente=croisee]" % n.split("facing=")[1].split(",")[0])               # deux poutres qui se croisent dans la même case
        return True
    return False


def _suite(v, x, y, z, face, pente, n, etat, forcer):
    dx, dz = VEC[face]
    for i in range(n):
        a, h, p = pas(pente, i)
        _pose(v, x + dx * a, y + h, z + dz * a, etat(i, p), forcer)
    a, h, _ = pas(pente, n)
    return x + dx * a, y + h, z + dz * a


def poutre(v, x, y, z, face, pente="1x1", n=4, mat="acier", bouts=(True, True), forcer=False):
    """Poutre pleine, demi-bloc de côté (béton : un peu plus), n cases. mat : acier, rouille, jaune, rouge, blanc, beton, bois. bouts : fermer le départ et l'arrivée (faux là où une autre pièce la continue)."""
    def etat(i, p):
        b, h = bouts[0] and i == 0, bouts[1] and i == n - 1
        return "d:poutre_pente_%s[bout=%s,facing=%s,pente=%s]" % (mat, "deux" if b and h else "bas" if b else "haut" if h else "non", face, p)
    return _suite(v, x, y, z, face, pente, n, etat, forcer)


def treillis(v, x, y, z, face, pente="1x1", n=4, mat="acier", forcer=False):
    """Treillis d'un bloc de côté (flèche de grue, bras, membrure de pont). mat : acier, rouille, jaune, rouge."""
    return _suite(v, x, y, z, face, pente, n, lambda i, p: "d:treillis_pente_%s[facing=%s,pente=%s]" % (mat, face, p), forcer)


def cable(v, x, y, z, face, pente="1x1", n=4, suspentes=0, bas=None, forcer=False):
    """Câble fin, sans collision. suspentes=k : une suspente toutes les k cases, qui descend jusqu'à la hauteur `bas` comprise. « plate » : le câble est au ras du BAS de la case."""
    dx, dz = VEC[face]
    for i in range(n):
        a, h, p = pas(pente, i)
        s = bool(suspentes) and i % suspentes == suspentes // 2
        X, Z = x + dx * a, z + dz * a
        _pose(v, X, y + h, Z, "d:cable_pente[facing=%s,pente=%s,suspente=%s]" % (face, p, str(s).lower()), forcer)
        if s and bas is not None:
            for q in range(y + h - 1, bas - 1, -1):
                if not _pose(v, X, q, Z, "d:cable_pente[facing=%s,pente=droite,suspente=false]" % face, forcer):
                    break
    a, h, _ = pas(pente, n)
    return x + dx * a, y + h, z + dz * a


def croix(v, x, y, z, face="east", taille=4, mat="acier", forcer=False):
    """Croix de contreventement de 3 x 3 ou 4 x 4 cases, d'un seul tenant ; (x, y, z) : case du bas, départ ; elle s'étend vers `face`. mat : acier, rouille, jaune, bois."""
    dx, dz = VEC[face]
    P = [(1, 1), (0, 0), (2, 2), (0, 2), (2, 0)] if taille == 3 else [(1, 1), (0, 0), (2, 2), (3, 3), (0, 3), (1, 2), (2, 1), (3, 0)]
    if not forcer and not all(v.dedans(x + dx * a, y + h, z + dz * a) and v.libre(x + dx * a, y + h, z + dz * a) for a, h in P):
        v.avis.append("croix %d x %d ne tient pas en %s" % (taille, taille, (x, y, z)))
        return False
    for i, (a, h) in enumerate(P):
        v.pose(x + dx * a, y + h, z + dz * a, "d:poutre_croix_%s_%d[facing=%s,partie=%d]" % (mat, taille, face, i))
    return True


def relier(v, a, b, mat="acier", quoi=poutre, forcer=False):
    """Barre de la case a à la case b (comprises), dans un plan nord-sud ou est-ouest. La pente doit tomber juste (1x1, 1x2, 2x1, plate, droite) ; sinon rien n'est posé et c'est dit."""
    if a[1] > b[1]:
        a, b = b, a
    ex, h, ez = b[0] - a[0], b[1] - a[1], b[2] - a[2]
    l = abs(ex) + abs(ez)
    face = "east" if ex > 0 else "west" if ex < 0 else "south" if ez > 0 else "north"
    if ex and ez:
        v.avis.append("relier : %s et %s ne sont pas dans un même plan" % (a, b))
        return False
    for p, n in (("plate", l + 1), ("droite", h + 1), ("1x1", l + 1), ("1x2", l + 1), ("2x1", h + 1)):
        q = pas(p, n - 1)
        if q[:2] == (l, h):
            quoi(v, *a, face, p, n, mat, forcer=forcer)
            return True
    v.avis.append("relier : de %s à %s, avance %d et hauteur %d ne font aucune pente (1x1 : n et n ; 1x2 : 2n+1 et n ; 2x1 : n et 2n+1)" % (a, b, l, h))
    return False


def profil_cable(portee, chute):
    """Suite de pentes d'un demi-câble, du pylône vers le milieu : (cases en 1x1, en 1x2, en 1x4), au plus près d'une parabole."""
    m, best = portee // 2, None
    for a in range(0, min(m, chute) + 1):
        for b in range(0, m - a + 1, 2):
            for c in range(0, m - a - b + 1, 4):
                if a + b // 2 + c // 4 != chute:
                    continue
                e, y = 0.0, chute
                for i in range(m):
                    t = (m - i) / m
                    e += (y - chute * t * t) ** 2
                    y -= 1 if i < a else .5 if i < a + b else .25 if i < a + b + c else 0
                if best is None or e < best[0]:
                    best = (e, a, b, c)
    return best[1:] if best else None


def cable_pont(v, x, y, z, portee, chute, face="east", suspentes=2, bas=None, forcer=False):
    """Câble porteur d'un pont suspendu : part du haut du pylône (x, y, z : première case de vide après lui, le câble y arrive par le coin HAUT), descend de `chute` cases jusqu'au milieu et
    remonte de l'autre côté, `portee` cases plus loin (nombre pair). suspentes=k : une toutes les k cases, jusqu'à la hauteur `bas` comprise (le tablier)."""
    q = profil_cable(portee, chute)
    if q is None or portee % 2:
        v.avis.append("cable_pont : portée %d et chute %d impossibles (portée paire, chute au plus égale à la moitié)" % (portee, chute))
        return None
    dx, dz = VEC[face]
    n1, n2, n4 = q
    plat = portee - 2 * (n1 + n2 + n4)
    cote = []                                                                  # du milieu vers le pylône, donc en montant
    h = 0
    for p, n in (("1x4", n4), ("1x2", n2), ("1x1", n1)):
        for i in range(n):
            a, k, e = pas(p, i)
            cote.append((h + k, e))
        h += pas(p, n)[1]
    base = y + 1 - chute
    suite = [(base + k, e, OPPOSE[face]) for k, e in reversed(cote)] + [(base, "plate", face)] * plat + [(base + k, e, face) for k, e in cote]
    for i, (Y, e, f) in enumerate(suite):
        X, Z = x + dx * i, z + dz * i
        s = bool(suspentes) and i % suspentes == (suspentes // 2)
        _pose(v, X, Y, Z, "d:cable_pente[facing=%s,pente=%s,suspente=%s]" % (f, e, str(s and e != "plate").lower()), forcer)
        if s and bas is not None:
            for k in range(Y - 1, bas - 1, -1):
                if not _pose(v, X, k, Z, "d:cable_pente[facing=%s,pente=droite,suspente=false]" % face, forcer):
                    break
    return x + dx * portee, y, z + dz * portee
