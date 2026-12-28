"""Points de vue des villes et villages repris de l'ancienne carte : les mêmes pour les aperçus hors du jeu et pour les photos du vrai jeu.

  python anciennes/vues.py photos                écrit outils/capture/scripts/ci_villes_anciennes.json (à lancer dans le vrai jeu : outils/jeu_essai.py)
  python anciennes/vues.py planches [ville…]     une planche par ville dans maquettes/villes_anciennes_28dec/ (après « assembler.py plan » ; lourd : une ville à la fois)

Par ville : une vue haute de biais, une rue à hauteur de joueur, une entrée de bâtiment ; plus les raccords entre les routes générales et les anciennes rues.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

ICI = Path(__file__).resolve().parent
ILE = ICI.parent
DEPOT = ILE.parents[1]
sys.path[:0] = [str(ILE), str(ICI), str(ILE / "villes")]
import greffer as G  # noqa: E402

SORTIE = DEPOT / "maquettes" / "villes_anciennes_28dec"
SCRIPT = DEPOT / "outils" / "capture" / "scripts" / "ci_villes_anciennes.json"
RACCORDS = 3
PAS = {"south": (0, 1), "north": (0, -1), "east": (1, 0), "west": (-1, 0)}


def lacet(dx, dz):
    """Lacet de Minecraft pour regarder vers (dx, dz) : 0 sud, 90 ouest, 180 nord, 270 est."""
    return round(math.degrees(math.atan2(-dx, dz))) % 360


def points(nom):
    """[(nom de la vue, x, z, hauteur de l'œil au-dessus du sol, lacet, tangage, y du sol)] d'une ville reprise, en coordonnées de la nouvelle île."""
    v, D, F = G.VILLES[nom], G.donnees(nom), G.empreinte(nom)
    q = G.local3d(nom, 110)
    if q is None:
        return []
    A, bas, z0, x0, (cz, cx) = q
    ox, oz = v["boite"][0] + v["dx"], v["boite"][1] + v["dz"]
    a, _ = G._fenetre(v)
    route = G._resume()["route"][a] & F
    base = D["base"]
    sol = lambda z, x: int(base[z, x]) + v["dy"] + 2  # noqa: E731     pieds sur le bloc de la rue
    out = []
    c = G.centre(nom)
    r = min(150, max(45, c[2] * 0.8))
    out.append(("haut", c[0] - r * 0.7, c[1] + r * 0.7, 30, lacet(0.7, -0.7), 30, sol(cz, cx)))
    # la rue : la plus longue ligne droite de chaussée près du milieu, vue d'un bout
    nb = [str(n).split("[")[0] for n in D["noms"]]
    libre = lambda z, x: 0 <= z - z0 < A.shape[1] and 0 <= x - x0 < A.shape[2] and (A[int(base[z, x]) + 2 - bas:, z - z0, x - x0] == -1).all()  # noqa: E731     dehors : rien au-dessus (un couloir dallé n'est pas une rue)
    mieux = None
    zz, xx = np.nonzero(route[z0 + 2:z0 + A.shape[1] - 2, x0 + 2:x0 + A.shape[2] - 2])
    ordre = np.argsort(np.hypot(zz + z0 + 2 - cz, xx + x0 + 2 - cx))[:4000:7]
    for i in ordre:
        z, x = int(zz[i]) + z0 + 2, int(xx[i]) + x0 + 2
        if not libre(z, x):
            continue
        for dx, dz in PAS.values():
            k = 0
            while k < 60 and 0 <= z + dz * (k + 1) < F.shape[0] and 0 <= x + dx * (k + 1) < F.shape[1] and route[z + dz * (k + 1), x + dx * (k + 1)] and libre(z + dz * (k + 1), x + dx * (k + 1)):
                k += 1
            if mieux is None or k > mieux[0]:
                mieux = (k, x, z, dx, dz)
        if mieux and mieux[0] >= 40:
            break
    if mieux:
        _, x, z, dx, dz = mieux
        out.append(("rue", x + ox + 0.5, z + oz + 0.5, 1.7, lacet(dx, dz), 2, sol(z, x)))
    # une entrée : une porte au niveau de la rue, vue de six blocs devant
    porte = np.array([("door" in b or "porte" in b) and "trap" not in b for b in nb] + [False])
    py, pz, px = np.nonzero(porte[A])
    ordre = np.argsort(np.hypot(pz + z0 - cz, px + x0 - cx))
    for i in ordre[:400]:
        y, z, x = int(py[i]) + bas, int(pz[i]) + z0, int(px[i]) + x0
        fait = False
        for dx, dz in PAS.values():
            l = [(z + dz * k, x + dx * k) for k in range(1, 8)]
            if all(0 <= a_ < F.shape[0] and 0 <= b_ < F.shape[1] and F[a_, b_] and int(base[a_, b_]) + 2 == y and libre(a_, b_) for a_, b_ in l) \
                    and all((A[y - bas:, a_ - z0, b_ - x0] == -1).all() for a_, b_ in l[2:]):          # dehors : rien au-dessus de la tête
                out.append(("entree", x + dx * 6 + ox + 0.5, z + dz * 6 + oz + 0.5, 1.7, lacet(-dx, -dz), -4, y + v["dy"]))
                fait = True
                break
        if fait:
            break
    if nom in G.recycleurs_voulus():                                  # le recycleur de terrain, vu de la rue
        import recycleurs as RC
        r = G._recycleur(nom, v, D, F)
        if r:
            x, y, z, face = r
            dx, dz = RC.DEVANT[face]
            out.append(("recycleur", x + dx * 5 + ox + 1.0, z + dz * 5 + oz + 1.0, 1.7, lacet(-dx, -dz), 8, y + v["dy"]))
    return out


def raccords():
    """[(nom, x, z, hauteur, lacet, tangage, None)] : au bout de la route générale, on regarde l'ancienne rue qu'elle rejoint."""
    out = []
    for nom in G.VILLES:
        for i, w in enumerate(G.voies(nom)):
            p = np.asarray(w["points"], float)
            a, b = p[0], p[-1]
            d = b - a
            n = float(np.hypot(*d))
            if n < 30:
                continue
            e = a + d / n * max(0, n - 34)                             # à 34 blocs de la ville
            out.append(("raccord_%s_%d" % (nom, i + 1), float(e[0]), float(e[1]), 3.0, lacet(d[0], d[1]), 8, None))
    return out


def tout():
    """{ville: [vues]} et les raccords choisis (les plus longs)."""
    V = {n: points(n) for n in G.VILLES}
    r = sorted(raccords(), key=lambda q: q[0])
    pas = max(1, len(r) // RACCORDS)
    return V, r[::pas][:RACCORDS]


def photos():
    """Le script du vrai jeu, sur le modèle de ci_collines.json."""
    V, R = tout()
    e = [{"attendre": 60}, {"fermer": True}, {"attendre": 20}, {"console": "gamemode spectator @j"}, {"cacher_hud": True}, {"console": "cycle pause"},
         {"console": "cycle heure 12:00"}, {"console": "weather clear 100000"}]
    n = 0
    for ville, l in list(V.items()) + [("raccords", R)]:
        for nom, x, z, h, la, ta, y in l:
            y0 = (y if y is not None else 90) + h + 6
            e += [{"console": "execute in minecraft:overworld run tp @j %.1f %.2f %.1f %d %d" % (x, y0, z, la, ta)}, {"attendre": 150},
                  {"console": "execute in minecraft:overworld positioned %.1f 0 %.1f positioned over motion_blocking_no_leaves run tp @j ~ ~%.2f ~ %d %d" % (x, z, h if h >= 10 else 0.1, la, ta)},      # à pied : les pieds sur le sol
                  {"attendre": 20}, {"regard": [la, ta]}, {"attendre": 14}, {"capture": nom if ville == "raccords" else "%s_%s" % (ville, nom)}]
            n += 1
    d = {"_lisez_moi": ["Villes et villages repris de l'ancienne carte (28/12), posés sur la nouvelle île : pour chacun une vue haute de biais, une rue et une entrée de",
                        "bâtiment à hauteur de joueur, plus %d raccords entre une route générale et une ancienne rue. Carte de la Release « carte-ile »." % len(R),
                        "Écrit par un programme : python outils/ile/anciennes/vues.py photos (après un recalage, relancer)."],
         "options": {"vue": 8, "largeur": 1600, "carte": "carte-ile"}, "depart": 120, "etapes": e}
    SCRIPT.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("%s : %d vues (%d villes et villages, %d raccords)" % (SCRIPT.name, n, len(V), len(R)))


def planches(noms):
    """Aperçus hors du jeu : la ville vue de dessus et ses vues de joueur, une image par ville."""
    from PIL import Image, ImageDraw
    import _essai as E
    AS = E.AS
    P = AS.charger_plan()
    s = AS.surface(P["T"])
    SORTIE.mkdir(parents=True, exist_ok=True)
    R = raccords()
    for nom in noms or list(G.VILLES):
        v, F = G.VILLES[nom], G.empreinte(nom)
        fz, fx = np.nonzero(F)
        if not len(fz):
            continue
        ox, oz = v["boite"][0] + v["dx"], v["boite"][1] + v["dz"]
        x0, x1, z0, z1 = ox + int(fx.min()) - 40, ox + int(fx.max()) + 40, oz + int(fz.min()) - 40, oz + int(fz.max()) + 40
        k = max(1, min(3, 1100 // max(x1 - x0, z1 - z0)))
        dessus = E.carte_vite(P, x0, z0, x1, z1, str(SORTIE / ("_%s_dessus.jpg" % nom)), k)
        (SORTIE / ("_%s_dessus.jpg" % nom)).unlink()
        if max(dessus.size) > 1100:
            dessus.thumbnail((1100, 1100))
        vues = points(nom) + [q for q in R if q[0].startswith("raccord_%s_" % nom)][:1]
        im = []
        for q in vues:
            _, x, z, h, la, ta, _ = q
            r = 100 if h > 10 else 56
            try:
                sc = E.scene(P, int(x) - r, int(z) - r, int(x) + r, int(z) + r)
                y = (q[6] if q[6] is not None and h < 10 else float(s[int(z) + 2048, int(x) + 2048])) + h       # debout sur le bloc de la rue
                im.append((q[0], E.photo(sc, (x, y, z), la, ta, 640, 360)))
            except Exception as ex:  # noqa: BLE001
                print("%s, vue %s : %s: %s" % (nom, q[0], type(ex).__name__, ex))
        H = max(dessus.height, 360 * ((len(im) + 1) // 2)) + 30
        o = Image.new("RGB", (dessus.width + 1290, H), (24, 24, 24))
        d = ImageDraw.Draw(o)
        d.text((8, 8), "%s  (ancienne carte : %s)   %d x %d blocs, vue de dessus ; à droite : %s" % (nom, v.get("ancienne", nom), x1 - x0, z1 - z0, ", ".join(q[0] for q in im)), fill=(235, 235, 235))
        o.paste(dessus, (0, 30))
        for i, (_, q) in enumerate(im):
            o.paste(q, (dessus.width + 5 + (i % 2) * 645, 30 + (i // 2) * 362))
        o.save(SORTIE / (nom + ".jpg"), quality=88)
        print("%s : %s (%d vues)" % (nom, SORTIE / (nom + ".jpg"), len(im)), flush=True)


if __name__ == "__main__":
    if sys.argv[1:2] == ["photos"]:
        photos()
    elif sys.argv[1:2] == ["planches"]:
        planches(sys.argv[2:])
    else:
        print(__doc__)
