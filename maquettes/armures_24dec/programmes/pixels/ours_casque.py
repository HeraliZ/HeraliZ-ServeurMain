"""Casque de l'Ours (légendaire) : coque d'acier brune près du crâne, vraie visière à trois vitres sur charnières, bord caoutchouc, patte d'ours au pochoir."""
import numpy as np
from pix import Piece, Rampe, alea, hexa

BRUN = Rampe("#281e15", "#3f2f20", "#58432e", "#705539", "#8b6e4b", "#ac8f69", base=3)
VISR = Rampe("#17110d", "#251b14", "#35281e", "#453529", "#665040", "#8f755c", base=3)        # cadre de la visière : un ton plus sombre
GOMME = Rampe("#131211", "#201e1c", "#2f2c29", "#45413c", "#5c5750", base=2)
FER = Rampe("#2c2e30", "#4b4f52", "#73787c", "#9ea4a8", "#cfd4d6", base=2)
CREME = Rampe("#a8986e", "#c9b98c", "#e8dab0", "#f5ecca", base=2)
CUIR = Rampe("#2a170b", "#4a2a13", "#74451f", "#97602f", "#b98148", base=2)
KAKI = Rampe("#2a2617", "#454026", "#625a37", "#7c7248", "#988d5c", "#b5aa78", base=3)

PATTE = [                                                                       # empreinte, griffes comprises
    "...#.....#...",
    ".............",
    "...##...##...",
    "#..##...##..#",
    "...##...##...",
    "##.........##",
    "##..#####..##",
    "##.#######.##",
    "..#########..",
    "..#########..",
    "..#########..",
    "...#######..."]


def peint(t, r=BRUN, haut=True):
    """Aplat de peinture : deux tons proches par paquets de 2 x 2 points."""
    k = max(1, t.D // 4)
    a = alea(np.round((t.x + t.z * 0.7) * t.D / k / 1.0).astype(int) // 2, np.round(t.y * t.D / k).astype(int) // 2, 5)
    t.i[:] = 0
    t.aplat(r)
    t.im[a > 0.80, :3] *= 1.045
    t.im[a < 0.16, :3] *= 0.955


def tache(x, y, z, g, taille=1.5):
    """Bruit doux dans l'espace, par paquets de 2 points : sert aux coups de pinceau."""
    P = [np.floor(np.asarray(c) * 4) / 4 / taille for c in (x, y * 1.5, z)]
    b = [np.floor(c).astype(int) for c in P]
    f = [c - np.floor(c) for c in P]
    f = [c * c * (3 - 2 * c) for c in f]
    v = 0
    for i in (0, 1):
        for j in (0, 1):
            for k in (0, 1):
                w = (f[0] if i else 1 - f[0]) * (f[1] if j else 1 - f[1]) * (f[2] if k else 1 - f[2])
                v = v + w * alea(b[0] + i + 57 * (b[2] + k), b[1] + j, g)
    return v


def pinceau(t, sauf=None):
    """Coque peinte à la main : grandes taches brun sombre et kaki sur le brun."""
    peint(t)
    n1, n2 = tache(t.x, t.y, t.z, 3), tache(t.x, t.y, t.z, 8, 1.8)
    m1, m2 = n1 > 0.63, n2 > 0.64
    if sauf is not None:
        m1, m2 = m1 & ~sauf, m2 & ~sauf
    arete(t, m1, BRUN, 2)
    arete(t, m2, KAKI, 2)


def arete(t, m, r, i):
    t.im[m, :3] = r(np.full(t.i.shape, i))[m]


def eclats(t, m, g, p=0.10):
    """Peinture partie sur une arête : petits paquets d'acier, ombre dessous."""
    k = 2
    a = alea((t.u + t.w * 3 + 2 * (t.v % 3)) // 3, t.v // k, g + int(abs(t.q).sum() * 7) % 97)
    e = m & (a < p)
    t.im[e, :3] = FER(np.full(t.i.shape, 3))[e]
    s = np.zeros_like(e)
    s[1:] = e[:-1]
    s &= ~e
    t.im[s, :3] = BRUN(np.full(t.i.shape, 1))[s]


def pochoir(t, dessin, cx, cy, pas, axe="z", retourne=False):
    """Dessin au pochoir centré en (cx, cy) ; pas : taille d'un point du dessin, en unités."""
    H, W = len(dessin), len(dessin[0])
    a = (getattr(t, axe) - cx) / pas + W / 2
    b = (cy - t.y) / pas + H / 2
    if retourne:
        a = W - a
    i, j = np.floor(a).astype(int), np.floor(b).astype(int)
    ok = (i >= 0) & (i < W) & (j >= 0) & (j < H)
    M = np.array([[c == "#" for c in l] for l in dessin])
    m = np.zeros(t.i.shape, bool)
    m[ok] = M[j[ok], i[ok]]
    use = np.zeros(m.shape, bool)
    arete(t, m & ~use, CREME, 2)
    bas = m & ~np.roll(m, -1, 0) & ~use
    arete(t, bas, CREME, 1)
    return m


def anneau(a, plat, coin, y):
    """Anneau à douze points : façades droites de -plat à plat, coins arrondis passant par (coin, coin). Départ : devant, côté gauche du personnage."""
    P = [(-plat, -a), (plat, -a), (coin, -coin), (a, -plat), (a, plat), (coin, coin), (plat, a), (-plat, a), (-coin, coin), (-a, plat), (-a, -plat), (-coin, -coin)]
    return np.array([(x, y, z) for x, z in P], float)


MURS = ["devant", "av_d1", "av_d2", "droite", "ar_d1", "ar_d2", "arriere", "ar_g1", "ar_g2", "gauche", "av_g1", "av_g2"]
AVANT = ("devant", "av_d1", "av_d2", "av_g1", "av_g2")                                              # derrière la visière : la coque s'arrête au front


def casque(D=8):
    p = Piece(D)
    px = 1.01 / D
    FRONT, BAS = 29.9, 25.3                                                       # bord au front, bord sur les oreilles et la nuque
    A0 = anneau(5.22, 2.75, 4.36, 0)
    N = [anneau(5.06, 2.70, 4.30, 31.0), anneau(4.62, 2.40, 4.24, 32.25), anneau(3.72, 1.75, 3.15, 33.25), anneau(2.15, 0.95, 1.80, 33.95)]
    n = 12

    # normales douces : direction du rayon, redressée vers le haut dans la calotte
    def nor(v, up):
        d = np.array([v[0], 0, v[2]], float)
        d = d / max(np.linalg.norm(d), 1e-9) * np.cos(np.radians(up))
        d[1] = np.sin(np.radians(up))
        return d
    MONTE = [8, 32, 56, 76]

    def mur(nom):
        bas = FRONT if nom in AVANT else BAS

        def f(t):
            pinceau(t, (np.hypot((t.z - 1.1), (t.y - 28.5)) < 2.0) if nom in ("droite", "gauche") else None)
            j = t.y < bas + 0.55                                                     # joint de caoutchouc
            arete(t, j, GOMME, 2)
            arete(t, j & (t.y > bas + 0.55 - px), GOMME, 4)
            arete(t, (t.y >= bas + 0.55) & (t.y < bas + 0.55 + px), BRUN, 1)
            eclats(t, (t.y >= bas + 0.55 + px) & (t.y < bas + 0.55 + 3 * px), 27, 0.05)
            if nom not in AVANT:
                b = (t.y > 30.10) & (t.y < 30.75)                                    # chambre à air serrée autour de la coque
                arete(t, b, GOMME, 2)
                arete(t, b & (t.y > 30.75 - px), GOMME, 4)
                arete(t, b & (t.y < 30.10 + px), GOMME, 1)
                arete(t, (t.y <= 30.10) & (t.y > 30.10 - px), BRUN, 1)
                c = (t.y > 26.20) & (t.y < 26.85)                                    # sangle de nuque en cuir
                if nom in ("droite", "gauche"):
                    c &= t.z > 0.9
                    pochoir(t, PATTE, 1.125, 28.5, 0.25, "z", nom == "gauche")
                    r = (np.abs(t.z - 0.95) < 0.30) & (np.abs(t.y - 26.52) < 0.42)
                    arete(t, r, CUIR, 3)
                elif nom in ("av_d2", "av_g1"):
                    c &= False
                arete(t, c, CUIR, 2)
                arete(t, c & (t.y > 26.85 - px), CUIR, 4)
                arete(t, (np.roll(c, 1, 0)) & ~c, BRUN, 1)
                if nom in ("droite", "gauche"):
                    arete(t, (np.abs(t.z - 0.95) < px) & (np.abs(t.y - 26.52) < px), FER, 3)
            if nom == "arriere":
                q = (np.abs(t.x - 1.0) < 0.62) & (np.abs(t.y - 26.52) < 0.50)         # boucle, sur le côté
                arete(t, q, FER, 2)
                arete(t, q & (t.y > 27.02 - px), FER, 4)
                arete(t, (np.abs(t.x - 1.0) < 0.34) & (np.abs(t.y - 26.52) < 0.24), CUIR, 1)
                m = (t.x > -2.3) & (t.x < -0.35) & (t.y > 29.55) & (t.y < 31.0) & ~((t.y > 30.10) & (t.y < 30.75))
                arete(t, m, CREME, 2)
                arete(t, m & ((t.y < 29.55 + px) | (t.x > -0.35 - px)), CREME, 0)
                arete(t, m & (np.abs(t.x + 1.33) < 0.13), TRAIT, 1)
        return f, bas
    TRAIT = Rampe("#6b4a17", "#a87a2c", "#c9983e", base=1)
    for i, nom in enumerate(MURS):
        j = (i + 1) % n
        f, bas = mur(nom)
        a, b = A0[i], A0[j]
        p.face([N[0][j], (b[0], bas, b[2]), (a[0], bas, a[2]), N[0][i]], f, n=[nor(b, 8), nor(b, 0), nor(a, 0), nor(a, 8)])

    # --- calotte
    for k in range(3):
        for i in range(n):
            j = (i + 1) % n

            def f(t, k=k, i=i):
                pinceau(t)
            p.face([N[k + 1][j], N[k][j], N[k][i], N[k + 1][i]], f, n=[nor(N[k + 1][j], MONTE[k + 1]), nor(N[k][j], MONTE[k]), nor(N[k][i], MONTE[k]), nor(N[k + 1][i], MONTE[k + 1])])
    R = N[3]
    for a, b, c, d in ((0, 1, 2, 11), (11, 2, 3, 10), (10, 3, 4, 9), (9, 4, 5, 8), (8, 5, 6, 7)):
        p.face([R[c], R[b], R[a], R[d]], pinceau, n=[(0, 1, 0)] * 4)

    # --- épaisseur du bord : lèvre vers la tête, côtés et nuque
    I0 = anneau(4.42, 2.75, 4.10, 0)
    for i, nom in enumerate(MURS):
        if nom in AVANT:
            continue
        j = (i + 1) % n
        a, b, c, d = A0[i], A0[j], I0[j], I0[i]
        p.face([(b[0], BAS, b[2]), (c[0], BAS, c[2]), (d[0], BAS, d[2]), (a[0], BAS, a[2])], lambda t: t.aplat(GOMME, i=-1))

    # --- visière : trois pans et leurs vitres, fondue dans la largeur de la coque
    Y0, Y1, YS, V0, V1 = 26.25, 30.30, 29.85, 26.95, 29.55                           # cadre (haut au milieu, haut sur les côtés), vitre
    XF, ZF, XS, ZS = 3.38, -5.62, 5.40, -3.10                                        # pan du milieu, pan de côté
    e = 0.62                                                                         # retrait de la vitre

    def cadre(milieu):
        def f(t):
            peint(t, VISR)
            long, s = t.lu, (t.u + 0.5) / t.D
            g, d = (0.36, 0.36) if milieu else (0.30, 0.80)
            def dans(m):
                """Fenêtre agrandie de m, les deux coins du haut coupés en biais."""
                q = (t.y > V0 - m) & (t.y < V1 + m) & (s > g - m) & (s < long - d + m)
                c = np.minimum(s - g, long - d - s) if milieu else s - g
                return q & ((c + m) + (V1 + m - t.y) > 0.62 + 0.4 * m)
            arete(t, dans(2 * px), VISR, 1)                                          # chanfrein sombre, puis joint noir
            arete(t, dans(2 * px) & (t.y < V0), VISR, 5)
            arete(t, dans(px), GOMME, 1)
            t.im[dans(0)] = 0
            arete(t, t.v >= t.h - 1, VISR, 1)
            if milieu:
                for x in (-3.02, 3.02):                                              # vis du cadre
                    m = (np.abs(t.x - x) < px) & (np.abs(t.y - 26.60) < px)
                    arete(t, m, FER, 3)
                    arete(t, m & (t.y < 26.60), FER, 1)
        return f

    def vitre(t):
        """Verre épais, à peine vert : bord plus foncé, un seul petit reflet en haut."""
        t.im[..., :3] = hexa("#8fc7b4")
        t.im[..., 3] = 30
        b = (t.y > V1 - 2 * px) | (t.y < V0 + px)
        t.im[b, :3], t.im[b, 3] = hexa("#1b3a33"), 105
        k = t.u + t.v
        r = (k > t.h * 0.75) & (k < t.h * 0.75 + 3) & ~b
        t.im[r, :3], t.im[r, 3] = hexa("#eefcf4"), 70
    p.face([(XF, Y1, ZF), (XF, Y0, ZF), (-XF, Y0, ZF), (-XF, Y1, ZF)], cadre(True))
    p.face([(XF - 0.25, V1, ZF + e), (XF - 0.25, V0, ZF + e), (-XF + 0.25, V0, ZF + e), (-XF + 0.25, V1, ZF + e)], vitre, verre=True)
    k = e * 0.7071
    for s in (1, -1):
        q = [(s * XS, Y1, ZS), (s * XS, Y0, ZS), (s * XF, Y0, ZF), (s * XF, Y1, ZF)]
        if s == 1:
            im = p.face(q, cadre(False)).im
        else:                                                                       # même image, retournée
            p.f.append(["head", np.array([q[3], q[2], q[1], q[0]], float), im[:, ::-1].copy(), False, None])
        v = [(s * (XS - k), V1, ZS + k), (s * (XS - k), V0, ZS + k), (s * (XF - k), V0, ZF + k), (s * (XF - k), V1, ZF + k)]
        p.face(v if s == 1 else [v[3], v[2], v[1], v[0]], vitre, verre=True)
    p.face([(XF - 0.3, V1, ZF), (XF - 0.3, V1, ZF + e), (-XF + 0.3, V1, ZF + e), (-XF + 0.3, V1, ZF)], lambda t: t.aplat(VISR, i=-2))
    p.face([(XF - 0.3, V0, ZF + e), (XF - 0.3, V0, ZF), (-XF + 0.3, V0, ZF), (-XF + 0.3, V0, ZF + e)], lambda t: t.aplat(VISR, i=1))

    # auvent : la coque descend par-dessus le haut du cadre, plus bas sur les tempes
    def auvent(t):
        pinceau(t)
        arete(t, t.v >= t.h - 2, GOMME, 2)
        arete(t, t.v == t.h - 2, GOMME, 4)
    H = 31.15
    HA = [(5.03, H, -2.70), (4.33, H, -4.33), (2.72, H, -5.03)]
    XA = 3.15
    LA = [(5.62, YS, -2.75), (4.62, YS, -4.72), (XA, Y1 - 0.12, -5.95)]
    p.face([(HA[2][0], H, HA[2][2]), LA[2], (-XA, LA[2][1], LA[2][2]), (-HA[2][0], H, HA[2][2])], auvent, n=[(0.2, 0.35, -0.9), (0.25, 0.3, -0.9), (-0.25, 0.3, -0.9), (-0.2, 0.35, -0.9)])
    for s in (1, -1):
        for a in (0, 1):
            q = [(s * x, y, z) for x, y, z in (HA[a], LA[a], LA[a + 1], HA[a + 1])]
            n_ = [(s * w[0], 1.6, w[2]) for w in (HA[a], LA[a], LA[a + 1], HA[a + 1])]
            n_ = [np.array(w) / np.linalg.norm(w) for w in n_]
            p.face(q if s == 1 else q[::-1], auvent, n=n_ if s == 1 else n_[::-1])
    for s in (1, -1):                                                                # mousse de l'oreille : on ne voit pas l'intérieur
        q = [(s * 5.2, FRONT, -2.75), (s * 5.2, BAS, -2.75), (s * 4.0, BAS, -2.75), (s * 4.0, FRONT, -2.75)]
        p.face(q if s == 1 else q[::-1], lambda t: t.aplat(GOMME, i=-1))
    YM = 25.15                                                                      # mâchoire : rentre vers le menton
    HT = [(XS, Y0, ZS), (XF, Y0, ZF), (-XF, Y0, ZF), (-XS, Y0, ZS)]
    BAV = [(XS - 0.10, YM, ZS + 0.05), (XF - 0.05, YM, ZF + 0.36), (-XF + 0.05, YM, ZF + 0.36), (-XS + 0.10, YM, ZS + 0.05)]

    def machoire(t):
        peint(t, VISR)
        t.im[..., :3] *= 0.92
        arete(t, t.v >= t.h - 3, GOMME, 2)
        arete(t, t.v == t.h - 3, GOMME, 4)
    for i in range(3):
        p.face([HT[i], BAV[i], BAV[i + 1], HT[i + 1]], machoire)

    # --- charnières : bras d'acier et pivot sur la tempe
    def bras(t, k):
        t.aplat(FER, i=-1)
        if k in ("droite", "gauche"):
            arete(t, t.v < 1, FER, 3)
            arete(t, t.v >= t.h - 1, FER, 0)

    def pivot(t, k):
        t.aplat(GOMME)
        if k in ("droite", "gauche"):
            c = np.hypot(t.u + 0.5 - t.w / 2, t.v + 0.5 - t.h / 2) / t.D
            arete(t, c < 0.60, FER, 2)
            arete(t, (c < 0.60) & (t.v < t.h * 0.42), FER, 3)
            arete(t, c < 0.24, FER, 0)
    for s, c in ((1, "droite"), (-1, "gauche")):
        p.boite((s * 5.0, 28.35, -3.45), (s * 5.50, 29.10, -1.6), bras, c + " haut bas")
        p.boite((s * 4.9, 28.00, -2.55), (s * 5.60, 29.45, -1.10), pivot, c + " devant arriere haut bas")
    return p
