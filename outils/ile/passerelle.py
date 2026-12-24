"""Passerelles de corde et de planches qui se tiennent : planches, cordes et poteaux suivent la même courbe, au huitième de bloc près (blocs d:passerelle_*, 24/12).

    from passerelle import tendre
    c = tendre(v, (5, 9, 5), (5, 8, 20), fleche=1.0, larg=2, trous=0.08)

De p à q = (x, y où l'on marche, z), premier et dernier rang de planches, sur le même axe x ou z ; `larg` rangs de planches vers les x (ou z) croissants. À chaque tête, derrière le premier et le
dernier rang : deux poteaux plantés dans le sol de l'immeuble (y où l'on marche), auxquels tout est noué. Rend les cases du tablier : [(x, y, z, niveau, dessus)]."""
VEC = {"north": (0, -1), "east": (1, 0), "south": (0, 1), "west": (-1, 0)}
OPP = {"north": "south", "south": "north", "east": "west", "west": "east"}


def courbe(n, h0, h1, fleche):
    """Hauteurs aux n + 1 joints, en huitièmes de bloc : creuse, sans jamais un ressaut ; au plus trois huitièmes par bloc. Les deux premiers et derniers rangs partent en douceur."""
    def essai(f):
        H = [8 * (h0 + (h1 - h0) * k / n - f * 4 * (k / n) * (1 - k / n)) for k in range(n + 1)]
        d, r, s = [], 0.0, 0
        for a, b in zip(H, H[1:]):                                     # différences entières, leur somme tombe juste
            r += b - a
            e = int(round(r)) - s
            d.append(e); s += e
        return sorted(d)                                               # de plus en plus montante : la courbe d'une corde
    f = float(fleche)
    while f > 0 and max(map(abs, essai(f))) > 3:
        f -= 0.05
    d = essai(max(0.0, f))
    if max(map(abs, d)) > 3:
        raise ValueError("passerelle trop raide : %d rangs de %s à %s" % (n, h0, h1))
    H = [8 * h0]
    for e in d:
        H.append(H[-1] + e)
    return H


def tendre(v, p, q, fleche=1.0, larg=2, trous=0.08, tetes=(True, True), pas=2, degager=3):
    lo = abs(q[0] - p[0]) >= abs(q[2] - p[2])
    if (q[0] < p[0]) if lo else (q[2] < p[2]):
        p, q, tetes = q, p, tetes[::-1]
    n = (q[0] - p[0] if lo else q[2] - p[2]) + 1
    c0 = p[2] if lo else p[0]
    if c0 != (q[2] if lo else q[0]):
        raise ValueError("passerelle de travers : %s et %s" % (p, q))
    av, ar = ("east", "west") if lo else ("south", "north")              # sens de la marche, de p vers q
    H = courbe(n, p[1], q[1], fleche)
    case = lambda i, w, y: ((p[0] + i, y, c0 + w) if lo else (c0 + w, y, p[2] + i))  # noqa: E731
    out, casse = [], -9
    for i in range(n):
        a, b = H[i], H[i + 1]
        f, bas, pente = (av, a, b - a) if b >= a else (ar, b, a - b)
        y, niv = (bas - 1) // 8, (bas - 1) % 8 + 1
        tr = i % pas == 0 or i == n - 1
        t = 2 < i < n - 3 and i - casse > 2 and v.alea.random() < trous
        casse = i if t else casse
        for w in range(larg):
            X, Y, Z = case(i, w, y)
            if not v.dedans(X, Y, Z):
                continue
            v.pose(X, Y, Z, "d:passerelle_tablier[facing=%s,niveau=%d,pente=%d,traverse=%s,trouee=%s]" % (f, niv, pente, str(tr).lower(), str(bool(t and w == casse % larg)).lower()))
            for k in range(1, degager + 1):
                if v.dedans(X, Y + k, Z) and (v.lire(X, Y + k, Z) != 0 or Y + k <= 0):      # sous le sol, une case jamais posée est du terrain
                    v.pose(X, Y + k, Z, "air")
            out.append((X, Y, Z, niv, (a + b) / 16))
        for w, nord in ((0, True), (larg - 1, False)):                   # bord nord (passerelle est-ouest) ou ouest (nord-sud)
            X, Y, Z = case(i, w, y + 1)
            if v.dedans(X, Y, Z):
                v.pose(X, Y, Z, "d:passerelle_corde[cote=%s,facing=%s,montant=%s,niveau=%d,pente=%d]" % (cote(f, nord), f, str(tr).lower(), niv, pente))
    for i, y, f, faire in ((-1, p[1], av, tetes[0]), (n, q[1], ar, tetes[1])):
        for w, nord in ((0, True), (larg - 1, False)):
            X, Y, Z = case(i, w, y)
            if faire and v.dedans(X, Y, Z):
                v.pose(X, Y, Z, "d:passerelle_poteau[cote=%s,facing=%s]" % (cote(f, nord), f))
                for k in (1, 2):
                    if v.dedans(X, Y + k, Z) and v.lire(X, Y + k, Z) != 0:
                        v.pose(X, Y + k, Z, "air")
    return out


def cote(facing, premier):
    """Bord de la case du côté des x (passerelle nord-sud) ou des z (est-ouest) les plus petits, vu dans le sens `facing`."""
    return ("gauche" if premier else "droite") if facing in ("east", "north") else ("droite" if premier else "gauche")
