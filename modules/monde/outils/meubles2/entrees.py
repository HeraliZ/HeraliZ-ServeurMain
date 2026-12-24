#!/usr/bin/env python3
"""Un joueur simulé essaie d'entrer dans les grands objets et de monter dessus, avec les collisions vraiment livrées (BlocsMeubles2.java).

    python modules/monde/outils/meubles2/entrees.py        (« RATÉ » et code 1 si un passage annoncé est bouché)

Mêmes règles que le jeu : joueur de 0,6 x 1,8 bloc, vraies vitesses, marche de 0,6, saut, plafonds ; outils/capture/grands_objets.py compare avec un vrai
joueur. Aucune dépendance. Repère : points de modèle (16 = un bloc),
x vers la droite de celui qui voit l'objet de face, y vers le haut, d vers le fond."""
import json
import re
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[4]
JAVA = RACINE / "modules/monde/src/commun/java/fr/heraliz/decors/BlocsMeubles2.java"
GRANDS = RACINE / "outils/ile/donnees/grands_objets.json"
ARRET = 8                                                                 # ticks sans touche après chaque trajet : le joueur s'arrête et retombe

# objet, passage, départ (x, y, d), trajets (dx, dd, ticks), rangs des trajets où il saute, taille du joueur, arrivée voulue (x, y, d : du plus petit au plus grand)
ESSAIS = [
    ("autocar_accidente", "entrer par la porte avant gauche, puis remonter le couloir", (-8, 0, 14), [(1, 0, 30), (0, 1, 70)], (), 1.8, (16, 12, 130, 30, 13, 150)),
    ("semi_remorque_couche", "entrer par l'arrière, au milieu", (21, 0, 236), [(0, -1, 90)], (), 1.8, (15, 1, 60, 27, 12, 180)),
    ("semi_remorque_couche", "entrer par l'arrière, à droite, jusqu'au fond", (36, 0, 236), [(0, -1, 90)], (), 1.8, (30, 1, 60, 40, 4, 80)),
    ("caravane_abandonnee", "entrer par la porte, puis aller jusqu'au lit", (56, 0, 46.8), [(-1, 0, 30), (0, 1, 40)], (), 1.8, (13, 7, 70, 27, 9, 80)),
    ("caravane_abandonnee", "entrer par la porte, puis aller à la banquette", (56, 0, 46.8), [(-1, 0, 30), (0, -1, 40)], (), 1.8, (13, 7, 28, 27, 9, 36)),
    ("escabeau_piste", "monter jusqu'à la plate-forme", (16, 0, -8), [(0, 1, 70)], (), 1.8, (10, 29, 45, 22, 31, 60)),
    ("toboggan_evacuation", "remonter le toboggan", (16, 0, -8), [(0, 1, 20)], (), 1.8, (10, 22, 45, 22, 48, 82)),
    ("camion_militaire_abime", "grimper dans la benne, accroupi", (24, 0, 124), [(0, -1, 30), (0, -1, 20), (0, -1, 60)], (1,), 1.5, (15, 17, 50, 33, 19, 90)),
    ("barque_peche", "sauter par-dessus le bord et rester dedans", (60, 0, 60), [(-1, 0, 14)], (0,), 1.8, (8, 10, 40, 40, 13, 80)),
]


def tables():
    """{bloc : (largeur, hauteur, profondeur, collisions)} et {grand objet : ses blocs}."""
    m = re.findall(r'^\s*m\("(\w+)", (\d+), (\d+), (\d+), \w+, \d+, \w+, "([^"]*)"\)', JAVA.read_text(encoding="utf-8"), re.M)
    return {n: (int(a), int(b), int(c), s) for n, a, b, c, s in m}, json.loads(GRANDS.read_text(encoding="utf-8"))


def boites(nom, blocs, grands):
    """Collisions de l'objet entier, en blocs : (x0, y0, d0, x1, y1, d1)."""
    out = []
    for n, i0, j0, k0 in grands[nom]["objets"] if nom in grands else [[nom, 0, 0, 0]]:
        l, h, p, s = blocs[n]
        for c, t in enumerate(s.split(";")):
            i, k, j = c % l + i0, c // l % p + k0, c // (l * p) + j0
            for b in t.split(",") if t else ():
                x0, y0, z0, x1, y1, z1 = map(float, b.split())
                out.append(tuple(v / 16 for v in (i * 16 + x0, j * 16 + y0, k * 16 + 16 - z1, i * 16 + x1, j * 16 + y1, k * 16 + 16 - z0)))
    return out


def _glisse(murs, a, axe, v):
    """Déplacement permis sur un axe (0 : x, 1 : y, 2 : d) pour la boîte a."""
    e, autres = 1e-7, [i for i in range(3) if i != axe]
    for b in murs:
        if all(a[i + 3] - e > b[i] and a[i] + e < b[i + 3] for i in autres):
            if v > 0 and a[axe + 3] <= b[axe] + e:
                v = min(v, b[axe] - a[axe + 3])
            elif v < 0 and a[axe] >= b[axe + 3] - e:
                v = max(v, b[axe + 3] - a[axe])
    return v if abs(v) > 1e-9 else 0.0


def _bouge(a, v):
    return [a[i] + v[i % 3] for i in range(6)]


def _pas(murs, a, v):
    r = [0.0, 0.0, 0.0]
    for axe in (1, 0, 2) if abs(v[0]) >= abs(v[2]) else (1, 2, 0):
        if v[axe]:
            r[axe] = _glisse(murs, a, axe, v[axe])
            a = _bouge(a, [r[axe] if i == axe else 0.0 for i in range(3)])
    return r


def _collision(murs, a, v, sol, marche=0.6):
    """Le déplacement d'une entité dans Minecraft 1.20.1, marche d'escalier comprise."""
    loin = lambda q: q[0] ** 2 + q[2] ** 2
    r = _pas(murs, a, v)
    if (sol or r[1] != v[1] and v[1] < 0) and (r[0] != v[0] or r[2] != v[2]):
        haut = _pas(murs, a, [v[0], marche, v[2]])
        large = list(a)
        for i in (0, 2):
            large[i + (3 if v[i] > 0 else 0)] += v[i]
        monte = _pas(murs, large, [0, marche, 0])
        if monte[1] < marche:
            q = _pas(murs, _bouge(a, monte), [v[0], 0, v[2]])
            q = [q[i] + monte[i] for i in range(3)]
            haut = q if loin(q) > loin(haut) else haut
        if loin(haut) > loin(r):
            bas = _pas(murs, _bouge(a, haut), [0, v[1] - haut[1], 0])
            return [haut[i] + bas[i] for i in range(3)]
    return r


def marcher(murs, depart, trajets, sauts=(), taille=1.8, arret=ARRET):
    """Positions (x, y, d) en points à la fin de chaque trajet, touches lâchées depuis `arret` ticks ; None : départ dans un mur.
    Vitesses du jeu : élan de 0,1 par tick au sol et 0,02 en l'air, trois fois moins accroupi ; freinage du sol, pesanteur."""
    murs = murs + [(-99, -9, -99, 99, 0, 99)]
    x, y, d = (q / 16 for q in depart)
    a = [x - 0.3, y, d - 0.3, x + 0.3, y + taille, d + 0.3]
    if any(all(a[i + 3] - 1e-6 > b[i] and a[i] + 1e-6 < b[i + 3] for i in range(3)) for b in murs):
        return None
    v, sol, pause, out = [0.0, -0.0784, 0.0], True, 0, []
    for n, (dx, dd, ticks) in enumerate(trajets):
        for t in range(ticks + arret):
            pause -= pause > 0
            v = [0.0 if abs(q) < 0.003 else q for q in v]
            frein = 0.6 * 0.91 if sol else 0.91
            if t < ticks:
                elan = 0.98 * (0.3 if taille < 1.8 else 1) * (0.1 if sol else 0.02)
                if n in sauts and sol and not pause:
                    v[1], pause = 0.42, 10
                v[0] += dx * elan
                v[2] += dd * elan
            r = _collision(murs, a, v, sol)
            a = _bouge(a, r)
            sol = v[1] < 0 and r[1] != v[1]
            v = [q if q == p else 0.0 for q, p in zip(v, r)]
            v = [v[0] * frein, (v[1] - 0.08) * 0.98, v[2] * frein]
        out.append(tuple(round(q * 16, 1) for q in ((a[0] + a[3]) / 2, a[1], (a[2] + a[5]) / 2)))
    return out


def arrivee(essai, blocs, grands):
    """Où arrive le joueur simulé (x, y, d en points), et si c'est dans l'arrivée voulue."""
    nom, _, depart, trajets, sauts, taille, (x0, y0, d0, x1, y1, d1) = essai
    r = marcher(boites(nom, blocs, grands), depart, trajets, sauts, taille)
    x, y, d = r[-1] if r else (-999, -999, -999)
    return (x, y, d), x0 <= x <= x1 and y0 <= y <= y1 and d0 <= d <= d1


def main():
    blocs, grands = tables()
    rates = 0
    for essai in ESSAIS:
        (x, y, d), ok = arrivee(essai, blocs, grands)
        rates += not ok
        print("%s  %-24s %-62s arrive en x %.1f, y %.1f, d %.1f" % ("ok  " if ok else "RATÉ", essai[0], essai[1], x, y, d))
    sys.exit(1 if rates else 0)


if __name__ == "__main__":
    main()
