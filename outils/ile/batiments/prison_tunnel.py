"""Prison : le tunnel d'évasion. Du trou de la cellule (aile A) à la falaise de l'ouest : boyau étayé, atelier secret, éboulement, sortie au ras de l'eau, plate-forme et radeau.
Le volume est calé sur le monde : origine (1432, -1126), plancher de l'aile y = 76. Trou de la cellule : cases (97..98, 8)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _prison import *  # noqa: F401,F403,E402
from registre import batiment  # noqa: E402

ORIGINE = (1432, 76, -1126)
CHEMIN = [(97.5, 9.5, -10), (92, 12, -10), (86, 14.5, -10), (80, 14, -10), (73, 11, -11), (65, 8.5, -11), (57, 9, -11), (49, 12, -12), (41, 15.5, -12), (33, 17, -12), (26, 16, -13), (19, 16.5, -13), (12, 17.5, -13)]


def courbe(pts, pas=0.4):
    """Courbe douce (Catmull-Rom) passant par les points : [(x, z, y, dx, dz)]."""
    q = [np.array(p, float) for p in [pts[0]] + list(pts) + [pts[-1]]]
    out = []
    for a, b, c, d in zip(q, q[1:], q[2:], q[3:]):
        n = max(2, int(np.hypot(*(c - b)[:2]) / pas))
        for t in np.linspace(0, 1, n, endpoint=False):
            p = 0.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)
            out.append(p)
    out.append(q[-1])
    r = []
    for i, p in enumerate(out):
        s = out[min(i + 1, len(out) - 1)] - out[max(i - 1, 0)]
        n = math.hypot(s[0], s[1]) or 1
        r.append((p[0], p[1], p[2], s[0] / n, s[1] / n))
    return r


@batiment("prison_tunnel", "militaire", (102, 3, 26), niveau=4, zones=("prison",), cave=19, unique=True, variantes=1,
          note="tunnel d'évasion de la cellule à la falaise ; atelier secret, éboulement, plate-forme et radeau (origine et hauteur imposées)")
def prison_tunnel(v, alea, o):
    v.notes["sol"] = "enterre"
    L, P = v.l, v.p
    b = bruit(v, (v.a.shape[0], P, L), 1.7)
    C = courbe(CHEMIN)
    sol, creux = {}, set()
    for x in range(L):
        for z in range(P):
            d, i = min((math.hypot(x - c[0], z - c[1]), k) for k, c in enumerate(C[::2]))
            c = C[::2][i]
            if d < 2.9 and x > 11:
                sol[x, z] = (int(round(c[2])), d)

    def creuser(x, z, f, h, ouvert=False):
        for y in range(f + 1, f + h + 1):
            creux.add((x, y, z))
        sol.setdefault((x, z), (f, 0))
    for (x, z), (f, d) in list(sol.items()):
        k = b[(f + 2 + v.cave) % b.shape[0], z, x]
        if d < 1.55 + max(0, k) * 0.45:
            creuser(x, z, f, 3 if d < 1.0 + k * 0.3 else 2)
    # l'atelier secret (autour de (83, 14)), le fond du puits, l'alcôve de l'éboulement
    for (cx, cz, rx, rz, f, h) in ((83, 14.5, 5.2, 4.2, -10, 4), (97, 9.5, 2.2, 2.0, -10, 3), (51, 7.5, 3.2, 2.6, -12, 3)):
        for x in range(int(cx - rx), int(cx + rx) + 2):
            for z in range(int(cz - rz), int(cz + rz) + 2):
                r = ((x - cx) / rx) ** 2 + ((z - cz) / rz) ** 2 + b[5, z % P, x] * 0.10
                if r < 1:
                    creuser(x, z, f, h if r < 0.72 else h - 1)
                    sol[x, z] = (f, 0)
    # coque de roche et de terre autour du vide (la falaise du monde prend le relais dehors)
    for x, y, z in creux:
        for a in (-1, 0, 1):
            for c in (-1, 0, 1):
                for q in (-1, 0, 1):
                    p = (x + a, y + c, z + q)
                    if p in creux or not v.dedans(*p) or p[0] < 14 or v.lire(*p):
                        continue
                    n = b[p[1] + v.cave, p[2], p[0]]
                    e = "stone" if n < 0.55 else "andesite"
                    if c == -1 and (p[0], p[1] + 1, p[2]) in creux:
                        e = "coarse_dirt" if n < 0.5 else "gravel"
                    elif c == 1 and n > 0.9:
                        e = "cobblestone"
                    v.pose(*p, e)
    for x, y, z in creux:
        v.pose(x, y, z, "air")
    # demi-marches là où le plancher descend
    for (x, z), (f, d) in sol.items():
        if (x, f + 1, z) in creux:
            for a, c in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                w = sol.get((x + a, z + c))
                if w and w[0] == f + 1 and (x + a, f + 2, z + c) in creux:
                    v.pose(x, f + 1, z, "d:couche_terre[niveau=4]"); break
    # le puits : de la cellule au boyau, échelle de fortune, planches de calage
    v.vide(97, -9, 8, 98, 0, 8)
    for y in range(-9, 1):
        v.pose(98, y, 8, "d:echelle_bois_brut[facing=west]")
        for x, z in ((99, 8), (96, 8), (97, 7), (98, 7), (97, 9), (98, 9)):
            if y > -7 and v.lire(x, y, z) == 0 and y < -4:
                v.pose(x, y, z, "coarse_dirt" if y > -6 else "stone")
    # étais tous les six blocs : deux montants, un chapeau ; une lampe sur deux
    s, dernier = 0.0, None
    for k, c in enumerate(C):
        if dernier is not None:
            s += math.hypot(c[0] - dernier[0], c[1] - dernier[1])
        dernier = c
        if s < 6 or not (20 < c[0] < 94) or 77 < c[0] < 89 or 46 < c[0] < 56:
            continue
        x, z, f = int(round(c[0])), int(round(c[1])), int(round(c[2]))
        if any(sol.get((x + p, z + q), (f, 0))[0] != f for p in range(-3, 4) for q in range(-3, 4)):
            continue                                                     # pas d'étai au-dessus d'une marche : il faut la place de sauter
        s = 0.0
        enx = abs(c[3]) >= abs(c[4])
        q = [(x, z + d) if enx else (x + d, z) for d in (-2, -1, 0, 1, 2)]
        for a, d in (q[0], q[-1]):
            v.boite(a, f + 1, d, a, f + 2, d, "stripped_spruce_log[axis=y]")
        for a, d in q:
            v.pose(a, f + 3, d, "spruce_log[axis=%s]" % ("z" if enx else "x"))
        if int(k) % 2 == 0 or True:
            a, d = q[2]
            a += 1 if enx else 0; d += 0 if enx else 1
            if v.lire(a, f + 3, d) == 1 and v.lire(a, f + 4, d) > 1:
                v.pose(a, f + 3, d, "d:lampe_mineur[facing=south,pose=plafond]")
    # ------------------------------------------------------------------ l'atelier secret : établi, vêtements civils, faux papiers, paquetages
    for x, z in ((80, 12), (86, 12), (80, 17), (86, 17)):
        if v.lire(x, -9, z) == 1:
            v.boite(x, -9, z, x, -7, z, "stripped_spruce_log[axis=y]"); v.pose(x, -6, z, "spruce_log[axis=y]")
    meubler(v, 0, -9, 0, """
        82 11 s t3_etabli_outils ; 84 11 s t2_etagere_vetements_penchee ; 87 15 o portant_vetements ; 82 17 n t4_etagere_atelier ; 85 16 n t3_bureau_travail ; 83 15 s chaise_bois_renversee ; 79 13 e t4_sac_a_dos ; 83 14 s papiers_au_sol ; 79 16 e t3_sac_tactique ; 87 13 o t4_caisse_explosifs ; 96 10 s d:tas_charbon[taille=petit]""".replace(" ; 96 10 s d:tas_charbon[taille=petit]", ""))
    for x, z in ((82, 14), (85, 15)):
        for y in (-6, -7):
            if v.lire(x, y, z) == 1 and v.lire(x, y + 1, z) > 1:
                v.pose(x, y, z, "c:ampoule_fil"); break
    # l'éboulement : gravats au fond de l'alcôve, un détenu pris dessous
    n = bruit(v, (P, L), 1.4)
    for x in range(47, 56):
        for z in range(4, 9):
            y = -11
            h = 2.6 - (z - 4) * 0.75 + n[z, x] * 0.6
            for q in range(int(max(0, h))):
                if v.lire(x, y + q, z) == 1:
                    v.pose(x, y + q, z, "cobblestone" if n[z, x] < 0.4 else "stone")
    meubler(v, 0, -11, 0, "51 8 e t3_loot_prison_1 ; 50 9 e t2_outils_jardin")
    v.pose(53, -11, 8, "d:gravats[taille=moyen]") if v.lire(53, -11, 8) == 1 else None
    # ------------------------------------------------------------------ la sortie : gueule de roche, plate-forme de rondins sur pieux, radeau amarré
    f = -13
    for x in range(12, 20):
        for z in range(15, 21):
            r = abs(z - 17.5)
            for y in range(f + 1, f + 5):
                if r + max(0, y - f - 2) * 0.8 < 2.3 + (19 - x) * 0.12:
                    v.pose(x, y, z, "air")
    for x in range(8, 14):
        for z in range(15, 21):
            v.pose(x, f, z, "stripped_spruce_log[axis=x]" if z in (15, 20) else "spruce_planks")
            v.vide(x, f + 1, z, x, f + 4, z)
    for x, z in ((8, 15), (8, 20), (12, 15), (12, 20)):
        v.boite(x, -19, z, x, f - 1, z, "spruce_log[axis=y]"); v.pose(x, f + 1, z, "spruce_log[axis=y]")
    v.pose(8, f + 2, 15, "d:lampe_mineur[facing=west,pose=sol]")
    for x in range(1, 7):                                                # radeau : rondins et bidons, au ras de l'eau
        for z in range(16, 20):
            v.pose(x, f - 1, z, "stripped_spruce_log[axis=%s]" % ("z" if x in (1, 6) else "x"))
    v.pose(7, f - 1, 17, "stripped_spruce_log[axis=x]"); v.pose(7, f - 1, 18, "stripped_spruce_log[axis=x]")
    v.vide(1, f, 16, 7, f + 2, 19)
    meubler(v, 0, f, 0, "2 17 e t4_paquetage ; 2 18 e t4_jerricans ; 5 16 s t4_cantine_ouverte")
    meubler(v, 0, f + 1, 0, "11 15 s t3_bouee_sauvetage ; 9 19 n t2_glaciere")
    v.entree(8, 17, "west", f + 1, True)
    eclairer(v, "d:lampe_mineur[facing=south,pose=plafond]")
