"""Une ville ou un hameau faits avec les bâtiments de l'ancienne carte, à côté des mêmes lieux en bâtiments fabriqués (villes/fabriques). À lancer depuis outils/ile.
Les plans assemblés d'un seul lieu s'écrivent dans cache/urb/<lieu>_<mode>/ : le plan commun n'est pas touché. `ile` à la place du lieu : toute l'île, sur le plan commun.

  python anciennes/essai_ville.py <lieu> dessiner                       redessine le lieu en place (villes/_<lieu>.json) et dit ce qui est posé, gardé, vide
                                                                        (HZ_VILLES=<dossier> : dans un dossier d'essai, sans toucher à la version en place)
  python anciennes/essai_ville.py tout dessiner                         les sept villes et les douze hameaux, l'un après l'autre
  python anciennes/essai_ville.py <lieu> <anciens|fabriques> plan       assemble le lieu seul (terrain, rues, bâtiments, jardins)
  python anciennes/essai_ville.py <lieu> <anciens|fabriques> carte x0 z0 x1 z1 sortie.jpg
  python anciennes/essai_ville.py <lieu> <anciens|fabriques> vue x z rayon sortie.jpg --oeil "x,+1.7,z,lacet,tangage;…"
  python anciennes/essai_ville.py <lieu|ile> anciens portes             contrôle : rien devant la porte d'entrée de chaque ancien bâtiment, de plain-pied avec le sol
  python anciennes/essai_ville.py <lieu|ile> anciens entrees            la porte de chaque ancien bâtiment et un point de vue devant elle
  python anciennes/essai_ville.py ile anciens bilan                     par lieu : anciens bâtiments posés, fabriqués gardés, parcelles vides (après un plan complet)
"""
import json
import os
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
ILE = ICI.parent
a = sys.argv[1:]
if len(a) < 2:
    sys.exit(__doc__)
LIEU = a[0]
MODE = "anciens" if a[1] in ("dessiner", "anciens") else "fabriques"
if MODE == "anciens":
    os.environ["HZ_ANCIENS"] = "1"
else:
    os.environ["HZ_ANCIENS"], os.environ["HZ_VILLES"] = "0", "villes/fabriques"
sys.path[:0] = [str(ILE), str(ILE / "villes"), str(ICI)]
VILLES = ("clairval", "valmont", "tcherno", "port", "belcourt", "marbois", "mirage")


def bilan_ville(v):
    A = v.anciens
    return {"remplaces": len(A["poses"]), "rues": sum(b["nom"].startswith("ancien_") for b in v.b) - len(A["poses"]), "gardes": len(A["gardes"]), "vides": len(A["vides"]),
            "modeles": len({b["nom"] for b in v.b if b["nom"].startswith("ancien_")}), "degages": A.get("degages", 0)}


def dessiner(lieu=None):
    import _urbain as U
    import hameaux
    lieu = lieu or LIEU
    if lieu in hameaux.IDS:
        v = hameaux.dessiner(lieu)
    else:
        import importlib
        v = importlib.import_module(lieu).dessiner()
        if lieu == "mirage":                                          # la seule ville qui n'enregistre pas son plan elle-même
            v.sauver()
    A = v.anciens
    print("%s : %d bâtiments fabriqués remplacés par un ancien, %d anciens posés le long des rues, %d gardés fabriqués, %d parcelles laissées vides" % (
        lieu, len(A["poses"]), sum(b["nom"].startswith("ancien_") for b in v.b) - len(A["poses"]), len(A["gardes"]), len(A["vides"])))
    for n, m in A["poses"]:
        print("   %s -> %s" % (n, m))
    for n, r in A["gardes"]:
        print("   gardé : %s (%s)" % (n, r))
    for n, r in A["vides"]:
        print("   vide : %s (%s)" % (n, r))
    for x in v.avis:
        print("   avis :", x)
    sys.stdout.flush()
    return v


def tout():
    import hameaux
    for l in VILLES + tuple(hameaux.IDS):
        dessiner(l)


def regler():
    """Comme villes/_essai.py, pour une ville ou pour un seul hameau."""
    import assembler as AS
    import plan as PL
    import _urbain as U
    import hameaux as H0
    if LIEU == "ile":                                                 # toute l'île : le plan commun, tel quel
        return AS
    hameau = LIEU in H0.IDS
    d = ILE / "cache" / "urb" / ("%s_%s" % (LIEU, MODE))
    d.mkdir(parents=True, exist_ok=True)
    AS.CACHE = AS.SORTIES = d
    AS.LEGER = True
    z = PL.ZONE[LIEU]

    def une():
        m = AS.module(ILE / "villes" / (("hameaux" if hameau else LIEU) + ".py"), "ville_" + ("hameaux" if hameau else LIEU))
        if not hameau:
            return [(LIEU, list(m.VOIES), list(m.POSES))]
        m.IDS = (LIEU,)
        vo, po = U.lire(LIEU)
        return [("hameaux", [{**r, "ch": 2.7, "tr": 0.0} if r.get("classe") == "ruelle" else r for r in vo], po)]
    AS.lire_villes = une
    vrai = AS.module

    def module(f, nom=None):                                        # voies : seulement la fenêtre du lieu
        m = vrai(f, nom)
        if Path(f).name == "appliquer.py" and m is not None:
            r = z["r"] + 90
            entier = m.appliquer

            class App:
                appliquer = staticmethod(lambda T, res: entier(T, res, (z["x"] - r, z["z"] - r, z["x"] + r, z["z"] + r)))
            return App
        return m
    AS.module = module
    return AS


def plan():
    import pickle
    import blocs as B
    AS = regler()
    AS.preparer()
    f = AS.CACHE / "plan.pkl"
    d = pickle.load(open(f, "rb"))
    if "noms" not in d:
        d["noms"] = list(B.NOMS)
        pickle.dump(d, open(f, "wb"), 4)
    print("%s (%s) : %d bâtiments posés" % (LIEU, MODE, len(d["poses"])))


def charger():
    import numpy as np
    import blocs as B
    AS = regler()
    if LIEU == "ile":
        AS.R.charger()
        return AS
    charge = AS.charger_plan

    def charger_plan():
        P = charge()
        noms = P.pop("noms", None)
        if noms and len(P["extra"]):
            e = np.asarray(P["extra"], np.int64).reshape(-1, 4)
            e[:, 3] = np.array([B.ID(n) for n in noms], np.int64)[e[:, 3]]
            P["extra"] = e
        return P
    AS.charger_plan = charger_plan
    return AS


from essai_lieux import lieu_de  # noqa: E402,F401


def bilan():
    """Par lieu, sur le plan commun : anciens bâtiments posés, fabriqués gardés (avec la raison la plus fréquente), parcelles laissées vides."""
    import _urbain as U
    import _anciens as A
    import hameaux as H0
    from collections import Counter
    AS = charger()
    P = AS.charger_plan()
    R = AS.R
    A.zones(AS.lire_villes(), R)
    lignes = {}
    for l in VILLES + tuple(H0.IDS):
        d = json.loads(U.fichiers(l)[0].read_text()).get("anciens", {})
        lignes[l] = {"gardes": Counter(r for _, r in d.get("gardes", [])), "vides": len(d.get("vides", []))}
    for l, b in A.BILAN.items():
        lignes[l] = {"gardes": Counter(r for _, r in b["gardes"]), "vides": 0}
    poses, modeles, fab = Counter(), {}, Counter()
    for p in P["poses"]:
        l = lieu_de(p)
        if p["nom"].startswith("ancien_"):
            poses[l] += 1
            modeles.setdefault(l, set()).add(p["nom"])
        elif p["nom"] in R.TOUS and not p["nom"].startswith(A.GARDES):
            fab[l] += 1
    tp = tg = tv = 0
    for l in sorted(set(lignes) | set(poses)):
        g = lignes.get(l, {"gardes": Counter(), "vides": 0})
        ng = sum(g["gardes"].values())
        tp, tg, tv = tp + poses[l], tg + ng, tv + g["vides"]
        print("%-18s %3d anciens (%2d modèles), %3d fabriqués gardés, %2d parcelles vides%s" % (l, poses[l], len(modeles.get(l, ())), ng, g["vides"],
              "   [" + " ; ".join("%d : %s" % (n, r) for r, n in g["gardes"].most_common(4)) + "]" if ng else ""))
    print("île : %d anciens bâtiments posés (%d modèles différents), %d fabriqués gardés dans ces lieux, %d parcelles vides" % (tp, len(set().union(*modeles.values())) if modeles else 0, tg, tv))


def portes():
    """Devant la porte d'entrée de chaque ancien bâtiment posé : les deux cases qui la suivent sont libres sur deux de haut, et le sol y est à une marche près
    (une couche de pavés, une dalle, un bloc au plus). Rend (portes bonnes, marches d'un bloc, fautes)."""
    import numpy as np
    import blocs as B
    import _urbain as U
    from volume import VEC
    AS = charger()
    P = AS.charger_plan()

    def nom(i):
        return B.NOMS[i].partition("[")[0] if 2 <= i < len(B.NOMS) else ""

    def libre(i):
        n = nom(i)
        return n == "" or not B.DEFS.get(n, {}).get("dur", True) or n.endswith(("_door", "_carpet", ":light", ":jonchee", ":tache_sang")) or ":porte_" in n

    def sol(i):                                                        # un bloc sur lequel on marche : plein, ou une couche, une dalle, une marche
        n = nom(i)
        return bool(B.DEFS.get(n, {}).get("plein")) or ":couche_" in n or n.endswith(("_slab", "_dalle", "_stairs", "_escalier", ":snow", ":dirt_path", ":farmland"))
    bons, marches, fautes = 0, 0, []
    par = {}
    for p in P["poses"]:
        if not p["nom"].startswith("ancien_"):
            continue
        c = par.setdefault(lieu_de(p), [0, 0, 0])
        f = U.fiche(p["nom"], p["graine"], p["quarts"], {k: v for k, v in p["opts"].items() if k not in ("chevauche", "route", "y", "recycleur")})
        ex, ez, face, _ = f.entrees[0]
        ey = f.notes["entrees"][0]["p"][1]
        dx, dz = VEC[face]
        X, Z = p["x"] + int(ex), p["z"] + int(ez)
        A, _ = AS.zone(P, X - 4, Z - 4, 9, 9, False)
        L = p["y"] + ey + 64                                          # la tranche où sont les pieds, dans l'embrasure
        mal, haut = None, 0
        for j in (1, 2):
            col = A[:, 4 + dz * j, 4 + dx * j]
            t = L + 1
            while t > L - 4 and libre(int(col[t])):
                t -= 1
            if not sol(int(col[t])):
                mal = "%s devant la porte" % nom(int(col[t])).split(":")[-1]
                break
            if t - (L - 1) > 1 or t - (L - 1) < -2 or not (libre(int(col[t + 1])) and libre(int(col[t + 2]))):
                mal = "marche de %d blocs devant la porte" % (t - (L - 1))
                break
            if ":couche_" not in nom(int(col[t])) and not nom(int(col[t])).endswith(("_slab", "_dalle", "_stairs", "_escalier")):
                haut = max(haut, abs(t - (L - 1)))
        if mal:
            fautes.append("%s, %s (%d, %d) : %s" % (lieu_de(p), p["nom"], X, Z, mal))
            c[2] += 1
        else:
            bons += 1
            marches += haut >= 1
            c[0] += 1
            c[1] += haut >= 1
    if len(par) > 1:
        for l, (b_, m_, f_) in sorted(par.items()):
            print("   %-18s %3d portes dégagées, dont %2d avec une marche ; %d à revoir" % (l, b_, m_, f_))
    print("%s : %d portes d'entrée dégagées (dont %d avec une marche d'un bloc ou deux, les autres de plain-pied), %d à revoir" % (LIEU, bons, marches, len(fautes)))
    for x in fautes:
        print("   -", x)
    return bons, marches, fautes


def entrees():
    """Pour les photos : la porte d'entrée de chaque ancien bâtiment posé et le point de vue d'un joueur planté à 9 blocs devant elle."""
    import _urbain as U
    from volume import VEC
    AS = charger()
    P = AS.charger_plan()
    for p in P["poses"]:
        if p["nom"].startswith("ancien_"):
            f = U.fiche(p["nom"], p["graine"], p["quarts"], {k: v for k, v in p["opts"].items() if k not in ("chevauche", "route", "y", "recycleur")})
            ex, ez, face, _ = f.entrees[0]
            dx, dz = VEC[face]
            X, Z = p["x"] + int(ex), p["z"] + int(ez)
            print("%-20s %-9s %2dx%2d porte (%d, %d) %s   --oeil \"%.1f,+1.7,%.1f,%d,-4\"" % (p["nom"], p["genre"], p["l"], p["p"], X, Z, face, X + .5 + dx * 9, Z + .5 + dz * 9,
                                                                                          {"south": 180, "west": 270, "north": 0, "east": 90}[face]))


if __name__ == "__main__":
    if a[1] == "dessiner":
        tout() if LIEU == "tout" else dessiner()
    elif a[2] == "bilan":
        bilan()
    elif a[2] == "plan":
        plan()
    elif a[2] == "portes":
        portes()
    elif a[2] == "entrees":
        entrees()
    else:
        import _essai as E
        charger()
        E.voir(a[2], a[3:])
