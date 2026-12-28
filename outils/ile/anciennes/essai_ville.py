"""Essai d'une ville ou d'un hameau faits avec les bâtiments de l'ancienne carte, à côté des mêmes lieux en bâtiments fabriqués. Rien du plan commun n'est touché :
le plan d'essai de la ville s'écrit dans cache/essai_anciens/, les plans assemblés dans cache/urb/<lieu>_<mode>/. À lancer depuis outils/ile.

  python anciennes/essai_ville.py <lieu> dessiner                       redessine le lieu avec les anciens bâtiments (HZ_ANCIENS=1) et dit ce qui est posé, gardé, vide
  python anciennes/essai_ville.py <lieu> <anciens|fabriques> plan       assemble le lieu seul (terrain, rues, bâtiments, jardins)
  python anciennes/essai_ville.py <lieu> <anciens|fabriques> carte x0 z0 x1 z1 sortie.jpg
  python anciennes/essai_ville.py <lieu> <anciens|fabriques> vue x z rayon sortie.jpg --oeil "x,+1.7,z,lacet,tangage;…"
  python anciennes/essai_ville.py <lieu> anciens portes                 contrôle : rien devant la porte d'entrée de chaque ancien bâtiment, de plain-pied avec le sol
"""
import json
import os
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
ILE = ICI.parent
ESSAI = ILE / "cache" / "essai_anciens"
a = sys.argv[1:]
if len(a) < 2:
    sys.exit(__doc__)
LIEU = a[0]
MODE = "anciens" if a[1] in ("dessiner", "anciens") else "fabriques"
if MODE == "anciens":
    ESSAI.mkdir(parents=True, exist_ok=True)
    os.environ["HZ_ANCIENS"], os.environ["HZ_VILLES"] = "1", str(ESSAI)
else:
    os.environ.pop("HZ_ANCIENS", None)
    os.environ.pop("HZ_VILLES", None)
sys.path[:0] = [str(ILE), str(ILE / "villes"), str(ICI)]


def dessiner():
    import _urbain as U
    import hameaux
    if LIEU in hameaux.IDS:
        v = hameaux.dessiner(LIEU)
    else:
        import importlib
        v = importlib.import_module(LIEU).dessiner()
    A = v.anciens
    print("%s : %d bâtiments fabriqués remplacés par un ancien, %d anciens posés le long des rues, %d gardés fabriqués, %d parcelles laissées vides" % (
        LIEU, len(A["poses"]), sum(b["nom"].startswith("ancien_") for b in v.b) - len(A["poses"]), len(A["gardes"]), len(A["vides"])))
    for n, m in A["poses"]:
        print("   %s -> %s" % (n, m))
    for n, r in A["gardes"]:
        print("   gardé : %s (%s)" % (n, r))
    for n, r in A["vides"]:
        print("   vide : %s (%s)" % (n, r))
    for x in v.avis:
        print("   avis :", x)
    return v


def regler():
    """Comme villes/_essai.py, pour une ville ou pour un seul hameau."""
    import assembler as AS
    import plan as PL
    import _urbain as U
    import hameaux as H0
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
    for p in P["poses"]:
        if not p["nom"].startswith("ancien_"):
            continue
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
            fautes.append("%s (%d, %d) : %s" % (p["nom"], X, Z, mal))
        else:
            bons += 1
            marches += haut >= 1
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
        dessiner()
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
