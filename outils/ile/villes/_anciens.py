"""Bâtiments de l'ancienne carte à la place des bâtiments fabriqués, dans le plan d'une ville (28/12, 22 h ; essai : HZ_ANCIENS=1).

Le propriétaire : « je veux vraiment juste les bâtiments, et après on met nos routes et tout ». Nos rues, nos places et nos parcelles restent ; chaque bâtiment
fabriqué (maison, immeuble, commerce, bâtiment public, ferme, atelier) laisse la place à un ancien bâtiment du même genre et du milieu de la ville, choisi avec sa
vraie emprise, porte tournée vers la rue. Restent fabriqués : ce qui porte du jeu (salle à carte, gare, quai, moulin, marché, fontaine…) et les petites scènes.
Si aucun ancien bâtiment ne convient, la parcelle reste vide (jardin, cour) : compté dans `v.anciens["vides"]`, avec la raison.

Branché dans villes/_urbain.py : Ville.sur, Ville.poser, Ville.remplir ; et dans villes/_jardins.py : annexes (aucun cabanon ni garage fabriqué).
"""
import os
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
GENRES = {"maison": ("maison",), "chalet": ("maison",), "ferme": ("ferme", "hangar", "maison"), "immeuble": ("immeuble",), "commerce": ("commerce", "public", "hangar"),
          "public": ("public", "commerce"), "industrie": ("industriel", "hangar"), "militaire": ("militaire",)}       # genre du registre -> genres du catalogue, par préférence
GARDES = ("petit_", "urbain_", "jardin_", "hameau_puits", "hameau_fontaine", "hameau_porte", "hameau_tour", "gare", "bunker", "quai", "jetee", "voilier", "feu_", "ancien_")
# milieu de chaque lieu (ses couleurs en viennent), hauteur et largeur de façade les plus grandes ; les autres : un village
LIEUX = {"clairval": ("ville", 26, 40), "valmont": ("ville", 40, 60), "tcherno": ("ville", 60, 64), "port": ("ville", 40, 60), "belcourt": ("ville", 30, 48), "marbois": ("ville", 30, 48),
         "vertigny": ("ville", 26, 40), "mirage": ("desert", 30, 48), "arctique": ("neige", 30, 48)}
VILLAGE = ("village", 20, 30)


def actif():
    return os.environ.get("HZ_ANCIENS", "") != ""


def _cat():
    if str(ICI.parent / "anciennes") not in sys.path:
        sys.path.insert(0, str(ICI.parent / "anciennes"))
    import catalogue
    import reprise
    return catalogue, reprise


def lieu(s):
    return LIEUX.get(s.id, VILLAGE)


def remplacable(R, nom, style, o):
    """None si ce bâtiment fabriqué laisse sa place à un ancien bâtiment ; sinon la raison pour laquelle il reste."""
    if nom.startswith("ancien_"):
        return "ancien"
    if "o_salle" in o:
        return "salle à carte"
    if style in ("rien", "annexe") or nom.startswith(GARDES):
        return "scène, équipement ou lieu de jeu"
    if R.TOUS[nom]["genre"] not in GENRES:
        return "genre « %s »" % R.TOUS[nom]["genre"]
    return None


def candidats(s, genres):
    """Anciens bâtiments de ces genres du registre qui conviennent à ce lieu : [(nom, rang du genre)]."""
    C, P = _cat()
    m, haut, facade = lieu(s)
    out, vus = [], set()
    for g in genres:
        for k, gc in enumerate(GENRES.get(g, ())):
            for f in C.fiches().values():
                if f["genre"] != gc or f["id"] in vus:
                    continue
                l = P.taille(f)[0]
                ici = m in f["milieux"]
                voisin = m == "village" and "ville" in f["milieux"] and gc in ("maison", "ferme") and f["pente"] >= 0.5 and f["h"] <= 16      # petites maisons à toit en pente des villes
                if (ici or voisin) and f["h"] <= haut and l <= facade and f["aire"] >= 60:
                    vus.add(f["id"])
                    out.append((f["id"], k))
    return out


def liste(s, R, noms, style, ecart, o):
    """Pour Ville.remplir : la liste des anciens bâtiments du genre de ceux demandés, l'écart entre voisins (jamais mur contre mur) et les options de pose."""
    genres = []
    for n in noms:
        g = R.TOUS[n]["genre"] if n in R.TOUS else None
        if g in GENRES and g not in genres and not n.startswith(GARDES):
            genres.append(g)
    l = [n for n, k in candidats(s, genres) if k == 0 or len(genres) == 1 and k <= 1 and genres[0] == "ferme"]
    if (ecart[0] if isinstance(ecart, tuple) else ecart) < 2:
        ecart = (2, 4)
    return l, ecart, dict(o, o_milieu=lieu(s)[0])


def _proches(s, R, nom):
    """Candidats pour remplacer un bâtiment nommé : d'abord son genre, puis l'emprise la plus proche de la sienne, les modèles déjà posés dans la ville en dernier."""
    L, _, P = R.TOUS[nom]["taille"]
    deja = {b["nom"] for b in s.b}
    c = candidats(s, [R.TOUS[nom]["genre"]])
    return [n for n, k in sorted(c, key=lambda t: ((t[0] in deja) * 3 + t[1], abs(R.TOUS[t[0]]["taille"][0] - L) + abs(R.TOUS[t[0]]["taille"][2] - P), t[0]))
            if R.TOUS[n]["taille"][0] <= L + 6 and R.TOUS[n]["taille"][2] <= P + 6]


def sur(s, R, nom, rue, d, cote, retrait, ecart, o):
    """Pour Ville.sur : le premier ancien bâtiment qui tient à cet endroit de la rue ; sinon la parcelle reste vide."""
    for n in _proches(s, R, nom)[:24]:
        b = s.sur(n, rue, d, cote, retrait=retrait, ecart=ecart, strict=True, o_milieu=lieu(s)[0], **{k: v for k, v in o.items() if not k.startswith("o_")})
        if b is not None:
            b["remplace"] = nom
            s.anciens["poses"].append((nom, n))
            return b
    s.anciens["vides"].append((nom, "aucun ancien bâtiment de ce genre ne tient à cet endroit de la rue"))
    return None


def poser(s, R, U, nom, x, z, q, style, o):
    """Pour Ville.poser (place donnée au bloc près) : l'ancien bâtiment est calé sur la même façade, centré ; sinon la parcelle reste vide."""
    f0 = U.fiche(nom, 0, q)
    for n in _proches(s, R, nom)[:24]:
        f = U.fiche(n, 0, q, {"milieu": lieu(s)[0]})
        if q % 2 == 0:
            a, b = int(round(x + f0.l / 2 - f.l / 2)), (z + f0.p - f.p if q == 0 else z)
        else:
            a, b = (x if q == 1 else x + f0.l - f.l), int(round(z + f0.p / 2 - f.p / 2))
        if s.rect_ok(a, b, f.l, f.p, 1, 1, 99) is None:
            d = s.poser(n, a, b, q, style=style, verifier=False, o_milieu=lieu(s)[0], **{k: v for k, v in o.items() if not k.startswith("o_")})
            d["remplace"] = nom
            s.anciens["poses"].append((nom, n))
            return d
    s.anciens["vides"].append((nom, "aucun ancien bâtiment de ce genre ne tient sur cette place"))
    return None



def degager_portes(s, loin=5):
    """Rien devant la porte d'entrée d'un ancien bâtiment : tout objet de rue ou de jardin (poubelle, boîte aux lettres, banc, arbre, voiture…) posé dans le
    couloir de `loin` cases qui part de la porte (large de trois cases au début) est retiré. Les portes en retrait sous un auvent comptent depuis la porte elle-même. Rend le nombre d'objets ôtés."""
    import _urbain as U
    couloir = set()
    for b in s.b:
        if not b["nom"].startswith("ancien_"):
            continue
        f = U.fiche(b["nom"], b["graine"], b["q"], {k: o for k, o in b["opts"].items() if k not in ("chevauche", "route", "y")})
        for x, z, face, principale in f.entrees[:1]:
            dx, dz = {"south": (0, 1), "north": (0, -1), "west": (-1, 0), "east": (1, 0)}[face]
            for k in range(1, loin + 1):
                for w in ((-1, 0, 1) if k <= 3 else (0,)):                # trois cases de large sur les trois premières : un objet large d'à côté ne déborde pas devant
                    couloir.add((b["x"] + int(x) + dx * k + dz * w, b["z"] + int(z) + dz * k + dx * w))
    avant = len(s.des.obj)
    s.des.obj[:] = [o for o in s.des.obj if not (o[0] in ("m", "c", "b", "arbre", "voiture") and (int(o[1]), int(o[2])) in couloir)]
    s.anciens["degages"] = avant - len(s.des.obj)
    return s.anciens["degages"]
