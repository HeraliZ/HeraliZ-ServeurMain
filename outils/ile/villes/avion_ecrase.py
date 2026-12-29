"""Avion écrasé (zone epave_avion, plateau au-dessus de la mer de l'ouest). L'avion est arrivé du large, vers l'est : réacteur perdu sur la plage, queue arrachée au bord du plateau,
tranchée, cabine éventrée, puis le nez arrêté dans les arbres. Les survivants ont campé entre la cabine et le chemin, puis ils sont partis ; un canot gonflé reste sur la rive."""
import math
import sys
from pathlib import Path

ILE = Path(__file__).resolve().parent.parent
for _p in (str(ILE), str(ILE / "batiments"), str(ILE / "villes"), str(ILE / "terrain")):
    if _p not in sys.path:
        sys.path.append(_p)
import numpy as np  # noqa: E402
import scipy.ndimage as nd  # noqa: E402

O = 2048
X0, Z0, X1, Z1 = -1785, -30, -1575, 118                              # fenêtre des aménagements
VOIES = []
POSES = [["avion_ecrase_cabine", 0, -1678, 30, 3, {"y": 80, "route": 1}], ["avion_ecrase_nez", 0, -1637, 32, 3, {"y": 79, "route": 1}], ["avion_ecrase_queue", 0, -1709, 1, 0, {"y": 78, "route": 1}],
         ["avion_ecrase_reacteur", 0, -1757, 48, 3, {"y": 63, "route": 1}]]
# Retirés le 29/12 (revue des photos du vrai jeu) : `avion_ecrase_aile` et `avion_ecrase_bout_aile`, des dalles grises à plat et un cube gris, méconnaissables.
# Ils reviendront avec un vrai modèle d'aile (à valider en images d'abord) : ["avion_ecrase_aile", 0, -1668, -6, 3, {"y": 80, "route": 1}], ["avion_ecrase_bout_aile", 0, -1690, 66, 1, {"y": 79, "route": 1}]
# sillons : points (x, z), demi-largeur, profondeur au début et à la fin
SILLONS = [([(-1707, 58), (-1698, 57), (-1688, 54), (-1680, 51), (-1673, 50)], 4.6, 0.6, 2.0), ([(-1649, 50), (-1645, 49), (-1640, 46), (-1634, 43)], 4.2, 2.0, 0.6),
           ([(-1707, 44), (-1702, 34), (-1699, 25)], 3.4, 0.5, 1.0), ([(-1768, 55), (-1761, 54), (-1754, 54)], 2.4, 0.4, 1.0)]
# sol remis à plat sous les morceaux : rectangle, hauteur
ASSISES = [((-1674, 44, -1648, 56), 80), ((-1635, 37, -1617, 49), 79), ((-1705, 0, -1693, 26), 78), ((-1666, 2, -1648, 26), 80), ((-1756, 49, -1742, 59), 63),
           ((-1688, 12, -1668, 20), 80)]                                   # le « SOS » : posé sur une bosse, le premier S disparaissait dans l'herbe (vu en jeu le 24/12)
SENTIERS = [[(-1619, 60), (-1629, 63), (-1636, 65), (-1643, 68)], [(-1610, 116), (-1613, 104), (-1621, 91), (-1631, 80), (-1640, 73)]]      # du chemin ; du sud, dans la suite du sentier des petits lieux
VUES = [["arrivee", -1603, "+1.7", 61, 140, -4], ["cabine_eventree", -1662, "+1.7", 69, 186, 0], ["dans_la_cabine", -1670.5, 83.62, 49.5, 270, 2], ["soute", -1677.5, 80.62, 50.5, 270, 0], ["queue", -1688, "+2", 45, 160, -6],
        ["plage", -1776, 66.5, 64, 283, 2], ["toboggan", -1632, "+2.4", 66, 190, -4]]


def _relief(T):
    """Assises, sillons et bourrelets de terre retournée ; forêt coupée sur le passage, serrée autour du nez."""
    import matieres as M
    c = (slice(Z0 + O, Z1 + O + 1), slice(X0 + O, X1 + O + 1))
    h, al = T["h"][c].astype(float), np.random.default_rng(77)
    zz, xx = np.mgrid[Z0:Z1 + 1, X0:X1 + 1].astype(float)
    terre = T["eau"][c] < 0
    bruit = nd.gaussian_filter(al.normal(size=h.shape), 1.3) * 3.2
    voie = nd.binary_dilation(np.isin(T["occupe"][c], (1, 2, 4)), iterations=1)
    nu = np.zeros(h.shape, bool)
    for (a, b, d, e), y in ASSISES:
        r = np.hypot(np.maximum(np.maximum(a - xx, xx - d), 0), np.maximum(np.maximum(b - zz, zz - e), 0))
        t = np.clip(r / 5.0, 0, 1)
        t = t * t * (3 - 2 * t)
        m = (r < 5) & terre
        h[m] = (y + (h - y) * t)[m]
    base = h.copy()
    coupe = np.zeros(h.shape, bool)
    for pts, l, p0, p1 in SILLONS:
        P = np.array(pts, float)
        s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
        q = np.arange(0, s[-1] + 0.01, 0.5)
        L = np.stack([np.interp(q, s, P[:, 0]), np.interp(q, s, P[:, 1])], 1)
        d = np.full(h.shape, 99.0)
        u = np.zeros(h.shape)
        for k, (x, z) in enumerate(L):
            r = np.hypot(xx - x, zz - z)
            m = r < d
            d[m], u[m] = r[m], q[k] / max(s[-1], 1e-6)
        d = d + bruit * 0.8
        prof = p0 + (p1 - p0) * u
        fond = d < l
        h = np.where(fond & terre, np.minimum(h, base - prof * np.clip((l - d) / 1.6, 0, 1)), h)
        bourrelet = (d >= l) & (d < l + 2.6) & terre
        h = np.where(bourrelet, np.maximum(h, base + (0.9 + bruit * 0.5) * np.clip(1 - (d - l) / 2.6, 0, 1)), h)
        nu |= (d < l + 1.8 + bruit) & terre
        coupe |= d < l + 6
    m = (h != T["h"][c]) & terre & ~voie
    ent = np.floor(h + 0.25).astype(int)
    T["h"][c][m] = ent[m]
    T["n"][c][m] = np.clip(np.rint((h - ent) * 8), 0, 7).astype(T["n"].dtype)[m]
    nu &= ~voie
    T["mat"][c][nu] = np.where(nd.gaussian_filter(al.normal(size=h.shape), 2.4) > 0.09, M.BOUE, M.TERRE)[nu]
    for x, z, r in ((-1652, 10, 6.5), (-1749, 54, 5), (-1661, 50, 9)):                                          # sol brûlé autour des réacteurs et de la cabine
        k = (np.hypot(xx - x, zz - z) + bruit * 1.2 < r) & terre & ~voie
        T["mat"][c][k] = M.BOUE
    for (a, b, d, e), _ in ASSISES:
        coupe |= (xx > a - 6) & (xx < d + 6) & (zz > b - 6) & (zz < e + 6)
    coupe |= (xx > -1652) & (xx < -1621) & (zz > 63) & (zz < 78) | (xx > -1624) & (xx < -1604) & (zz > 49) & (zz < 58)      # campement ; du chemin, on aperçoit le nez
    for (a, b), (d, e) in [q for l in SENTIERS for q in zip(l[:-1], l[1:])]:                                  # et les sentiers qui y mènent
        t = np.clip(((xx - a) * (d - a) + (zz - b) * (e - b)) / max((d - a) ** 2 + (e - b) ** 2, 1), 0, 1)
        coupe |= np.hypot(xx - a - t * (d - a), zz - b - t * (e - b)) < 3.5
    T["foret"][c][coupe] = 0
    bois = ~coupe & (np.hypot(xx + 1619, (zz - 40) * 1.1) < 30) & terre & ~nd.binary_dilation(voie, iterations=5) & ~((xx > -1640) & (xx < -1612) & (zz > 33) & (zz < 57)) & ~((xx < -1622) & (zz > 52))
    T["foret"][c][bois] = np.maximum(T["foret"][c], 215)[bois]
    T["essence"][c][bois & (T["essence"][c] == 0)] = 5


def amenager(T, poses):
    import _arbres3d as A3
    from _grands import poser_grand
    from _militaire_lieu import Lieu
    _relief(T)
    L = Lieu(T, poses, "avion_ecrase", (X0, Z0, X1, Z1), 13)
    for p in poses:
        L.pelouse((p["x"] - 2, p["z"] - 2, p["x"] + p["l"] + 1, p["z"] + p["p"] + 1), 3 if "nez" in p["nom"] else 2)
    ici = lambda x, z: (x - L.x0, L.haut(x, z), z - L.z0)  # noqa: E731
    # troncs couchés dans le sens de la glissade, arbres morts et brûlés sur les bords
    for x, z, f in ((-1684, 60, "south"), (-1693, 47, "north"), (-1642, 53, "south"), (-1641, 37, "north"), (-1628, 29, "south"), (-1609, 41, "south"), (-1676, 24, "south"), (-1656, 27, "north")):
        L.pose(x, z, "tronc_couche", f)
    for k, (x, z) in enumerate(((-1690, 63), (-1696, 45), (-1644, 41), (-1640, 57), (-1630, 33), (-1614, 36), (-1611, 48), (-1688, 26), (-1642, 26), (-1645, 12), (-1671, 8), (-1656, 66), (-1713, 28), (-1682, -2))):
        if L.libre(x, z):
            A3.arbre(L.v, *ici(x, z), "arbre_mort", forme=(0, 2, 7, 8, 11, 3)[k % 6], quarts=k % 4)
            L.pris[z - L.z0, x - L.x0] = True
    # sièges, bagages et débris le long de la traînée
    for x, z, n, f in ((-1692, 58, "siege_avion_double", "west"), (-1687, 52, "siege_avion", "north"), (-1683, 55, "siege_avion_double", "south"), (-1679, 60, "siege_avion_double", "east"), (-1645, 53, "siege_avion_double", "north"),
                       (-1643, 47, "siege_avion", "west"), (-1640, 50, "siege_avion_double", "south"), (-1638, 41, "siege_avion", "south"), (-1697, 53, "galley_avion", "north"),
                       (-1700, 60, "t2_valise", "south"), (-1695, 55, "t1_valise_ouverte", "east"), (-1690, 57, "t1_tas_vetements", "south"), (-1686, 57, "t2_sac_sport", "west"), (-1681, 47, "t1_valise_ouverte", "south"),
                       (-1678, 54, "t2_valises_anciennes", "south"), (-1646, 46, "t1_valise_ouverte", "south"), (-1642, 50, "t2_loot_crash_7", "south"), (-1639, 47, "t1_grand_cabas", "south"), (-1637, 38, "t2_sac_randonnee", "west"),
                       (-1702, 40, "t1_valise_ouverte", "west"), (-1696, 30, "t2_valise", "south"), (-1704, 29, "t1_sac_a_main", "south"), (-1691, 37, "t3_loot_crash_2", "south"), (-1674, 63, "t3_valise_arme", "south"),
                       (-1688, 60, "gravats", "south"), (-1676, 46, "cables_au_sol", "south"), (-1694, 60, "d:pneu", "south"), (-1693, 60, "d:pneu", "south"), (-1670, 28, "d:gravats[taille=moyen]", "south"), (-1647, 57, "chariot_repas", "south"),
                       (-1676, 34, "t1_cadavre_zombie_7", "south"), (-1641, 62, "t1_cadavre_zombie_3", "east"), (-1712, 60, "t1_cadavre_zombie_14", "south")):
        L.pose(x, z, n, f)
    # campement des survivants, entre la cabine et le chemin
    for x, z, n, f in ((-1642, 70, "campfire[lit=false,signal_fire=false]", "south"), (-1644, 71, "siege_avion_double", "east"), (-1642, 73, "siege_avion_double", "north"), (-1639, 70, "siege_avion", "west"), (-1636, 72, "t2_tente_igloo", "west"), (-1637, 67, "t3_tente_igloo", "south"),
                       (-1648, 68, "t1_matelas", "south"), (-1640, 75, "t2_materiel_camping", "north"), (-1645, 74, "t1_jerricans", "south"), (-1646, 65, "t2_trousse_secours", "south"),
                       (-1634, 69, "t1_caisse_supermarche", "west"), (-1643, 66, "t3_gilet_caisse", "south"), (-1649, 72, "papiers_au_sol", "south"), (-1632, 74, "t2_glaciere", "west"),
                       (-1628, 68, "sac_mortuaire", "south"), (-1626, 68, "sac_mortuaire", "south"), (-1624, 68, "sac_mortuaire", "south")):
        L.pose(x, z, n, f)
    poser_grand(L.v, *ici(-1687, 34), "voile_parachute", "south")    # un colis de secours largué trop tard, sa voile affaissée
    L.pris[34 - L.z0:42 - L.z0, -1687 - L.x0:-1679 - L.x0] = True
    # « SOS » en draps blancs, lisible du ciel, le haut des lettres au nord
    for i, g in enumerate(("#####,#....,#....,#####,....#,....#,#####", "#####,#...#,#...#,#...#,#...#,#...#,#####", "#####,#....,#....,#####,....#,....#,#####")):
        for r, l in enumerate(g.split(",")):
            for k, ch in enumerate(l):
                x, z = -1687 + i * 7 + k, 13 + r
                if ch == "#" and L.libre(x, z):
                    L.v.pose(*ici(x, z), "white_carpet")
                    L.pris[z - L.z0, x - L.x0] = True
    # la plage : canot de sauvetage tiré au sec, valises rejetées par la mer
    c = T["eau"][74 + O, X0 + O:-1700 + O] < 0
    rive = X0 + int(np.argmax(c))
    L.pose(rive + 2, 74, "canot_sauvetage", "east")
    for x, z, n, f in ((rive + 1, 68, "t2_valise", "south"), (rive + 3, 81, "t1_valise_ouverte", "east"), (rive + 8, 73, "t3_gilet_caisse", "south"), (rive + 7, 79, "siege_avion_double", "north"), (rive + 5, 64, "t3_bouee_sauvetage", "south"),
                       (rive + 12, 76, "t1_sac_a_main", "south")):
        L.pose(x, z, n, f)
    for l in SENTIERS:
        L.sentier(l, 1.2)
    return L.finir()


if __name__ == "__main__":
    print(len(POSES), "morceaux")
