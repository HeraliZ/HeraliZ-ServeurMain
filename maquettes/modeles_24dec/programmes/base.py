#!/usr/bin/env python3
"""
Atelier des modèles HeraliZ (24/12) : ce que partagent la prise de vue (cuire.py, Blender) et le montage (monter.py).

Un objet = des pavés du jeu (Pave) et, pour chacun, sa version détaillée construite dans Blender (atelier3d.py du dépôt :
modules/bases/outils/objets_v4). Un groupe (o.D) n'a que du détail, pas de pavé : il sert à plusieurs pavés (une façade coupée en
morceaux, un volant à huit pans). Coordonnées : px de modèle, x est, y haut, z sud, face avant au nord.
"""
import os
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
S = Path("TRAVAIL")
DEPOT = Path(os.environ.get("HERALIZ_DEPOT", "DEPOT"))
TRAVAIL = Path(os.environ.get("MODELES_TRAVAIL", ICI)).resolve()           # matieres/, cuit/, montes/
sys.dont_write_bytecode = True
for p in (DEPOT / "modules/bases/outils/objets_v4", DEPOT / "modules/bases/outils", ICI):
    if str(p) in sys.path:
        sys.path.remove(str(p))
    sys.path.insert(0, str(p))
CUIT = TRAVAIL / "cuit"
FACES = ("north", "south", "east", "west", "up", "down")
AXE = {"north": 2, "south": 2, "west": 0, "east": 0, "down": 1, "up": 1}


class Pave:
    def __init__(self, nom, a, b, detail, faces, **k):
        self.nom, self.a, self.b, self.detail = nom, tuple(map(float, a)), tuple(map(float, b)), detail
        self.faces = tuple(faces.split()) if isinstance(faces, str) else tuple(faces)
        self.os = k.pop("os", "corps")
        self.rot, self.pivot = k.pop("rot", None), k.pop("pivot", None)
        self.avec, self.sans = tuple(k.pop("avec", ())), tuple(k.pop("sans", ()))
        self.devant = k.pop("devant", 0.6)
        self.lumineux, self.ajour = k.pop("lumineux", False), k.pop("ajour", False)
        self.etat = k.pop("etat", None)            # pièce d'un seul état du bloc (voyant allumé...)
        self.gain = k.pop("gain", {})
        self.ciel = k.pop("ciel", {})              # {face: force du ciel} pour les creux
        self.densite = k.pop("densite", {})        # {face: fois la densité de l'objet}
        self.sol = k.pop("sol", True)
        self.uni = k.pop("uni", False)             # couleur unie : 2 x 2 points suffisent
        self.pareil = k.pop("pareil", None)        # même image qu'une autre pièce (symétrie) : nom de l'autre
        self.face_de = k.pop("face_de", {})        # {face: autre face de la même pièce dont elle reprend l'image}
        self.decoupe = k.pop("decoupe", None)      # trapèze découpé au montage : ((g_bas, d_bas), (g_haut, d_haut)), 0..1 de gauche à droite
        if k:
            raise TypeError(f"{nom} : options inconnues {list(k)}")
        if any(q < p - 1e-9 for p, q in zip(self.a, self.b)):
            raise SystemExit(f"{nom} : pavé retourné {self.a} {self.b}")

    def taille(self, f):
        s = [q - p for p, q in zip(self.a, self.b)]
        return {"north": (s[0], s[1]), "south": (s[0], s[1]), "east": (s[2], s[1]), "west": (s[2], s[1]), "up": (s[0], s[2]), "down": (s[0], s[2])}[f]


class Objet:
    def __init__(self, nom, texture=None, cote=512, densite=None):
        self.nom, self.texture, self.cote, self.densite = nom, texture, cote, densite
        self.paves, self.groupes = [], {}
        self.reglage, self.scene = {}, {}

    def P(self, nom, a, b, detail=None, faces=FACES, **k):
        if any(p.nom == nom for p in self.paves) or nom in self.groupes:
            raise SystemExit(f"{self.nom} : deux pièces nommées {nom}")
        p = Pave(nom, a, b, detail, faces, **k)
        self.paves.append(p)
        return p

    def D(self, nom, detail, **k):
        """Détail seul (sans pavé du jeu). k : sans_ombre (n'assombrit pas les autres), etat."""
        self.groupes[nom] = (detail, k)

    def faces_cachees(self):
        """Faces entièrement couvertes par une pièce droite collée contre elles : jamais vues, pas exportées."""
        out = set()
        for i, c in enumerate(self.paves):
            if c.rot:
                continue
            for f in c.faces:
                ax, s = AXE[f], 1 if f in ("south", "east", "up") else -1
                plan = (c.b if s > 0 else c.a)[ax] + s * 0.01
                autres = [k for k in range(3) if k != ax]
                for j, d in enumerate(self.paves):
                    if j == i or d.rot or d.ajour or d.os != c.os or d.etat != c.etat and d.etat is not None:
                        continue
                    if d.a[ax] < plan < d.b[ax] and all(d.a[k] <= c.a[k] + 1e-6 and d.b[k] >= c.b[k] - 1e-6 for k in autres):
                        out.add((i, f))
                        break
        return out

    def vues(self):
        cachees = self.faces_cachees()
        return [(c, f) for i, c in enumerate(self.paves) for f in c.faces if (i, f) not in cachees]

    def octogone(self, nom, axe, c, r, e0, e1, groupe, bouts="", ajour=True, double=False, **k):
        """Cylindre à huit pans d'axe « axe » (x, y, z), centre c (les deux autres axes), rayon r, de e0 à e1 : une plaque découpée par bout vu
        (bouts : faces) et quatre pavés pour les pans. Tout le détail est dans le groupe « groupe »."""
        t = r * 0.41421356
        k.setdefault("avec", ())
        k["avec"] = (groupe, *k["avec"])

        def pv(u0, v0, u1, v1, p0, p1):
            if axe == "x":
                return (p0, c[0] + u0, c[1] + v0), (p1, c[0] + u1, c[1] + v1)          # c = (y, z)
            if axe == "y":
                return (c[0] + u0, p0, c[1] + v0), (c[0] + u1, p1, c[1] + v1)          # c = (x, z)
            return (c[0] + u0, c[1] + v0, p0), (c[0] + u1, c[1] + v1, p1)              # c = (x, y)
        for f in bouts.split():
            fin = f in ("east", "up", "south")
            a, b = pv(-r, -r, r, r, *((e1 - 0.02, e1) if fin else (e0, e0 + 0.02)))
            self.P(f"{nom}_{f}", a, b, None, f, decoupe="octogone" if ajour else None, **k)
        cotes = {"x": (("up", "down"), ("north", "south")), "y": (("west", "east"), ("north", "south")), "z": (("west", "east"), ("up", "down"))}[axe]
        # pavé long en u (pans = faces qui regardent u) puis long en v, droits puis tournés de 45°
        for j, (hu, hv, fs) in enumerate(((r, t, cotes[0]), (t, r, cotes[1]))):
            for i, ang in enumerate((0, 45)):
                a, b = pv(-hu, -hv, hu, hv, e0, e1)
                rot = None
                if ang:
                    rot = tuple(ang if q == axe else 0 for q in "xyz")
                pivot = pv(0, 0, 0, 0, e0, e0)[0]
                # double : le tour porte deux fois le même dessin, la face d'en face reprend la même image
                self.P(f"{nom}_{j}{i}", a, b, None, fs, rot=rot, pivot=pivot if rot else None, face_de={fs[0]: fs[1]} if double else {}, **k)


def fichier_photo(objet, c, f):
    return CUIT / objet.nom / f"{c.nom}_{f}.png"


def mat(A, nom, fab, *a, **k):
    """Une matière par scène, faite à la première demande."""
    if nom not in A.materiaux:
        import atelier3d
        import matieres_plus
        f = getattr(matieres_plus, fab, None) or getattr(atelier3d, fab)
        A.materiaux[nom] = f(nom, *a, **k)
    return A.materiaux[nom]
