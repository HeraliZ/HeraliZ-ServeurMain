"""Lieux du bord de mer hors des villes : pointe du phare, cargo échoué, plateforme pétrolière, labo sous-marin.

Pointe du phare : plateau à 80 au bord de la falaise ouest ; la route D25 arrive par l'est et finit en chemin, devant le portillon du gardien puis au pied du phare.
Cargo : étrave au nord sur le sable, poupe dans l'eau, brèche côté terre (est)."""
import sys
from pathlib import Path

ILE = Path(__file__).resolve().parent.parent
for _p in (str(ILE), str(ILE / "batiments")):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import numpy as np  # noqa: E402

VOIES = [
    {"classe": "chemin", "points": [[-1364, 1524], [-1376, 1527], [-1389, 1525], [-1402, 1526], [-1412, 1520], [-1421, 1516]]},
    {"classe": "sentier", "points": [[-907, 1588], [-902, 1598], [-906, 1610], [-903, 1620], [-911, 1629]]},
]

POSES = [
    ["phare", 0, -1449, 1505, 3],
    ["maison_gardien", 0, -1405, 1494, 0],
    ["cargo_echoue", 0, -940, 1600, 3, {"y": 63}],
    ["plateforme", 0, -1932, 297, 0, {"y": 80}],
    ["labo_sous_marin", 0, 1785, 1676, 0, {"y": 28}],
]

# points de vue pour les images et l'essai en vrai jeu : nom, x, y des yeux, z, lacet, tangage
VUES = [
    ["plateforme_arrivee", -1872, 70, 397, 160, -10], ["plateforme_ponton", -1897.5, 65.7, 360.5, 240, -6], ["plateforme_pont_principal", -1869.5, 83.7, 353.5, 240, 0], ["plateforme_derrick", -1890, 97.7, 340, 228, -14],
    ["plateforme_helisurface", -1899, 106.7, 342, 140, 8], ["plateforme_refectoire", -1899, 82.7, 351, 128, 6], ["plateforme_commande", -1912.5, 97.7, 326.5, 238, 8], ["plateforme_porte_rouge", -1887, 74.7, 344.5, 270, 0],
    ["plateforme_salle_rouge", -1875, 74.7, 349.5, 228, 10], ["labo_ponton", 1809, 66, 1760, 215, 2], ["labo_dehors", 1897, 44, 1780, 138, 12], ["labo_escalier", 1836.5, 31.7, 1728.5, 340, 6], ["labo_dome", 1831, 30.7, 1733, 222, -12],
    ["labo_paillasses", 1827, 30.7, 1706.4, 215, 4], ["labo_bassin", 1860, 33.5, 1714, 320, 18], ["labo_module_noye", 1803.5, 30.7, 1748.5, 20, 16], ["labo_porte_bleue", 1803.5, 30.7, 1705, 180, 0], ["labo_chambre_forte", 1803.5, 30.7, 1699.8, 215, 8],
    ["phare", -1408, "+1.7", 1522, 70, -14], ["cargo", -880, "+1.7", 1640, 70, -8],
]


# ------------------------------------------------------------------------------------------------ autour : ce qui traîne, ce qui se mérite
class _Terrain:
    """Pose des meubles, conteneurs et blocs sur le sol fini ; jamais sur un bâtiment, une voie ou une pente."""

    def __init__(self, T):
        self.T, self.pts, self.loot, self.pris = T, [], [], set()

    def h(self, x, z):
        """Dernier bloc plein une fois le sol arrondi (les couches fines comptent pour moitié) : un objet n'est jamais enfoncé ni perché."""
        return int(round(float(self.T["h"][z + 2048, x + 2048]) + float(self.T["n"][z + 2048, x + 2048]) / 8))

    def libre(self, x, z, eau=False):
        a = self.T["eau"][z + 2048, x + 2048] > self.T["h"][z + 2048, x + 2048]
        return self.T["occupe"][z + 2048, x + 2048] in (0, 3, 8) and bool(a) == eau and (x, z) not in self.pris

    def ecart(self, x, z):
        """Marche que ferait un objet posé là, en huitièmes de bloc : 0 quand le sol tombe juste."""
        n = int(self.T["n"][z + 2048, x + 2048])
        return min(n, 8 - n)

    def objet(self, x, z, nom, face="south", force=False, y=None, marche=4, **props):
        """nom : conteneur (t3_…), décor (table_rustique) ou bloc écrit en entier (« d:rocher », « orange_wool »)."""
        import blocs as B
        from volume import CONT, Volume
        v = Volume(17, 8, 17)
        if nom in CONT:
            v.conteneur(8, 0, 8, nom, face)
        elif ":" in nom or "[" in nom or "minecraft:" + nom in B.DEFS:
            v.pose(8, 0, 8, nom)
        else:
            v.meuble(8, 0, 8, nom, face, **props)
        c = [(int(a), int(b), int(d)) for b, d, a in np.argwhere(v.a > 0)]
        sols = {(x + a - 8, z + d - 8) for a, b, d in c}
        if not c or not all(self.libre(*q, eau=y is not None) for q in sols):
            return False
        g = self.h(x, z)
        if y is None:
            if max(abs(self.h(*q) - g) for q in sols) > (1 if force else 0) or max(self.ecart(*q) for q in sols) > marche:
                return False
            for a, b in sols:                                               # assise plate, sans demi-couche dessous
                self.T["h"][b + 2048, a + 2048] = g
                self.T["n"][b + 2048, a + 2048] = 0
                self.T["occupe"][b + 2048, a + 2048] = max(7, int(self.T["occupe"][b + 2048, a + 2048]))
        y0 = g + 1 if y is None else y
        for a, b, d in c:
            self.pts.append((x + a - 8, y0 + b, z + d - 8, int(v.a[b, d, a])))
        self.pris |= sols
        self.loot += [(x + a - 8, y0 + b, z + d - 8, n) for a, b, d, n in v.loot]
        return True

    def pres(self, x, z, nom, face="south", rayon=6, **k):
        """La première place libre autour de (x, z), en s'éloignant ; d'abord là où l'objet ne ferait pas de marche avec le sol."""
        for marche in (1, 2, 4):
            for r in range(rayon + 1):
                for a in range(-r, r + 1):
                    for b in range(-r, r + 1):
                        if max(abs(a), abs(b)) == r and self.objet(x + a, z + b, nom, face, marche=marche, **k):
                            return True
        return False

    def cloture(self, x0, z0, x1, z1, recul=3, chute=6, bloc="spruce_fence"):
        """Vieille clôture de bois au bord d'une falaise, à `recul` blocs du vide ; des travées manquent."""
        import blocs as B
        H = self.T["h"][z0 + 2048:z1 + 2049, x0 + 2048:x1 + 2049].astype(int)
        haut = np.zeros(H.shape, bool)
        for a in range(-recul, recul + 1):
            for b in range(-recul, recul + 1):
                if a * a + b * b <= recul * recul + 1:
                    haut |= np.roll(H, (a, b), (0, 1)) < H - chute
        dedans = ~haut
        bord = dedans & (np.roll(haut, 1, 0) | np.roll(haut, -1, 0) | np.roll(haut, 1, 1) | np.roll(haut, -1, 1))
        bord[:recul + 1] = bord[-recul - 1:] = False
        bord[:, :recul + 1] = bord[:, -recul - 1:] = False
        k = B.ID(bloc)
        for b, a in np.argwhere(bord):
            x, z = int(a) + x0, int(b) + z0
            if self.libre(x, z) and (x * 5 + z * 3) % 23 > 3 and H[b, a] >= 74:
                g = self.h(x, z)
                self.T["h"][z + 2048, x + 2048], self.T["n"][z + 2048, x + 2048] = g, 0
                self.pts.append((x, g + 1, z, k)); self.pris.add((x, z))


def plage_cargo(T, X=-940, Z=1600):
    """La plage autour du cargo : le terrain rejoint la coque en pente douce (couches fines de sable), un banc devant la déchirure, rien de carré."""
    import registre as R
    from batiments_maritime_cargo import DX, DZ, sable_fin
    v = R.construire("cargo_echoue", 0).tourne(3)
    m = 34
    pied = np.pad((v.a[v.cave - 2:v.cave + 3] > 0).any(0), m)
    P, L = pied.shape
    zz, xx = np.mgrid[0:P, 0:L]
    bz, bx = np.nonzero(pied & ~(np.roll(pied, 1, 0) & np.roll(pied, -1, 0) & np.roll(pied, 1, 1) & np.roll(pied, -1, 1)))
    d = np.full(pied.shape, 1e9)
    for a in range(0, len(bz), 64):
        d = np.minimum(d, np.sqrt((zz[..., None] - bz[a:a + 64]) ** 2 + (xx[..., None] - bx[a:a + 64]) ** 2).min(-1))
    d[pied] = 0
    f = np.s_[Z - m + 2048:Z - m + P + 2048, X - m + 2048:X - m + L + 2048]
    h, n, eau, mat, occ = (T[k][f] for k in ("h", "n", "eau", "mat", "occupe"))
    nat = h + 1.0 + n / 8.0
    # hauteur voulue contre la coque : la même pente que dans le bateau (tourné d'un quart), prolongée puis fondue dans le terrain
    zv, xv = xx - m, (v.p - 1) - (zz - m)
    voulu = np.vectorize(sable_fin)(np.clip(xv - DX, -2, 58), np.clip(zv - DZ, -9, 16)) + 62.0
    voulu = np.clip(voulu, 58.5, 66.5)
    onde = 1.6 * np.sin(xx / 6.3 + zz / 9.1) + 1.2 * np.sin(zz / 5.2 - xx / 11.7)
    t = np.clip((d + onde - 2.5) / 17.0, 0, 1)
    w = 1 - t * t * (3 - 2 * t)
    s = nat + (voulu - nat) * w + 0.16 * np.sin(xx / 3.1 + zz / 4.3) * w
    s = np.where((s > 62) & (s < 63), 62.0, s)                              # au bord : dans l'eau ou au sec, pas entre les deux
    for _ in range(2):                                                       # ni bosse ni trou d'un seul bloc
        s = np.where(w > 0, np.median(np.stack([np.roll(s, q, (0, 1)) for q in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))]), 0), s)
    ok = (w > 0) & np.isin(occ, (0, 1, 2, 3, 8, 9))                         # le sentier suit la plage, il garde seulement sa matière
    e = np.round(s * 8).astype(int)
    h[ok], n[ok] = (e // 8 - 1)[ok], (e % 8)[ok]
    eau[ok] = np.where(h[ok] < 62, 62, -99)
    n[(h < 62) & ok] = 0
    # sable : une seule nappe aux bords ronds ; ni case de sable seule dans l'herbe, ni touffe d'herbe seule dans le sable (sur un peu plus large que l'épave)
    q = ok & np.isin(occ, (0, 3, 8, 9))
    herbe = q & (mat == 5) & ~((w + 0.05 * onde > 0.42) | (s < 64.2))
    mat[q & ((w + 0.05 * onde > 0.42) | (s < 64.2))] = 5
    g = np.s_[f[0].start - 26:f[0].stop + 26, f[1].start - 26:f[1].stop + 26]
    mat, libre, mer = T["mat"][g], np.isin(T["occupe"][g], (0, 3, 8, 9)), T["eau"][g] > T["h"][g]
    libre[[0, -1]] = libre[:, [0, -1]] = False
    sable = mat == 5
    sable[26:-26, 26:-26] &= ~herbe
    for _ in range(3):
        k = sum(np.roll(sable | mer, (a, b), (0, 1)).astype(int) for a in (-1, 0, 1) for b in (-1, 0, 1) if a or b)    # l'eau compte : le liseré du rivage reste
        sable = np.where(libre, (k >= 5) | sable & (k >= 3), sable)
    mat[libre & sable] = 5
    for a, b in ((0, 1), (1, 0), (0, -1), (-1, 0), (1, 1), (-1, -1), (1, -1), (-1, 1)):
        q = np.roll(mat, (a, b), (0, 1))                                    # un sable isolé prend la matière d'à côté
        seul = libre & ~sable & (mat == 5) & (q != 5)
        mat[seul] = q[seul]


def amenager(T, poses):
    plage_cargo(T)
    s = _Terrain(T)
    o, p = s.objet, s.pres
    # pointe du phare : clôture au bord du vide, points de vue, voitures au bout de la route, un bivouac caché derrière le phare
    s.cloture(-1470, 1458, -1404, 1564)
    for x, z, f in ((-1441, 1536, "west"), (-1441, 1541, "west"), (-1428, 1488, "north")):
        p(x, z, "banc_parc", f)
    p(-1434, 1540, "table_rustique"); p(-1430, 1541, "chaise_bois_renversee", "west")
    p(-1371, 1531, "vehicules_pick_up", "west"); p(-1373, 1540, "t1_poubelle_metal"); p(-1379, 1517, "panneau_direction", "east"); p(-1420, 1534, "u:manche_a_air[facing=west]")
    p(-1437, 1478, "t3_tente_igloo", "east"); p(-1433, 1480, "t1_fut_brule"); p(-1434, 1477, "chaise_bois", "west"); p(-1439, 1481, "t4_sac_a_dos", "south")
    for x, z in ((-1452, 1484), (-1424, 1470), (-1450, 1551), (-1412, 1545), (-1396, 1482)):
        p(x, z, "d:rocher")
    # plage du cargo : la cargaison rejetée par la mer, un camp de récupérateurs, du bon butin pour qui longe le rivage
    for x, z, n, f in ((-911, 1613, "orange_wool", ""), (-909, 1614, "orange_wool", ""), (-903, 1628, "iron_block", ""), (-908, 1636, "orange_wool", ""), (-893, 1637, "terracotta", ""), (-915, 1604, "terracotta", ""), (-888, 1645, "orange_wool", ""),
                       (-906, 1619, "t3_caisse_douane", "east"), (-897, 1639, "t4_caisse_bois_longue", "north"), (-911, 1637, "t3_bouee_sauvetage", "south"), (-884, 1648, "t2_tonneau", "west"), (-913, 1599, "t2_glaciere", "east"),
                       (-901, 1634, "filet_peche", "east"), (-890, 1641, "casier_peche", "south"), (-899, 1622, "touret_cable", "south"), (-900, 1630, "d:tas_fer[taille=moyen]", ""), (-881, 1652, "d:bouee_sauvetage", "")):
        p(x, z, n, f or "south", 4)
    p(-893, 1606, "lit_camp_militaire", "west"); p(-896, 1604, "t1_fut_brule"); p(-898, 1607, "caisse_materiel_polaire", "east"); p(-894, 1610, "t3_sac_tactique", "north"); p(-900, 1604, "chaise_bois", "east"); p(-899, 1590, "vehicules_pick_up", "south", 10)
    # en mer : des bouées autour des lieux et du cargo
    for x, z in ((-1905, 385), (-1855, 392), (-1812, 330), (1800, 1755), (1872, 1700), (-958, 1662), (-928, 1672)):
        o(x, z, "bouee_cardinale", "south", y=63)
    return np.array(s.pts, np.int64).reshape(-1, 4), s.loot
