"""Écrit les bâtiments des bases de clan pour le jeu : une structure de Minecraft (.nbt) et une fiche (.json) par bâtiment.

    python modules/bases/outils/terrains/exporter.py             écrit tout, puis relit et compare (0 écart exigé)
    python modules/bases/outils/terrains/exporter.py verifier    relit et compare seulement

Dessin : maquettes/bases_1jan/outils/bases.py (une seule source pour les images et pour le jeu).
Structure : air compris à l'intérieur, rien dans la marge. N'y sont PAS : meubles des places, boîtier, alarmes, plans, portails à créer (bloc « crac:… » dans « portes »).
À poser sans mise à jour des voisins (StructurePlaceSettings.setKnownShape(true)) : les raccords sont déjà écrits.
Fiche, positions dans le repère du bâtiment, y 0 = sol :
  origine    coin du fichier dans le terrain (côté : « cote » de serveur/config/crac/terrains.json ; entrée au sud) ; une dépendance en a deux, {"gauche": …, "droite": …}
  rotation   (dépendances) {"gauche": 0, "droite": 180} : tourner le fichier de 180 degrés autour de son centre à droite, jamais de miroir
  places     pos = coin nord-ouest de l'emprise ; taille = [largeur, profondeur] pour celui qui regarde le meuble ; face = côté d'où l'on s'en sert
  portes     pos = bas de la porte (grand vantail : case en bas au coin nord-ouest), plus « face » et « taille » [largeur, hauteur]
  plan       la table du plan, dehors (terrain vide : la pancarte) ; plan_interieur : le plan accroché au mur, dedans"""
import gzip
import json
import struct
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
RACINE = ICI.parents[3]
sys.path.insert(0, str(RACINE / "maquettes/bases_1jan/outils"))
import bases as M  # noqa: E402

DONNEES = RACINE / "modules/bases/src/serveur/resources/data/crac"
VERSION = 3465                                                       # Minecraft 1.20.1
LETTRE = {"rangement": "r", "etagere": "e", "etabli": "t", "four": "f", "vehicule": "v", "trousse": "s", "coeur": "c"}
TOUR = {"north": "east", "east": "south", "south": "west", "west": "north"}
EN_3D = ("maison_1", "contour_grillage")                              # en modèle 3D : écrits par modeles3d.py
NOMS = [n for n in (*M.MAISONS, *M.DEPENDANCES, *M.CONTOURS, "terrain_vide") if n not in EN_3D]


# ------------------------------------------------------------------------------------------ format NBT
class Liste(list):
    """Liste NBT : genre des éléments en premier."""
    def __init__(self, genre, l):
        super().__init__(l)
        self.genre = genre


def _texte(t):
    b = t.encode("utf8")
    return struct.pack(">H", len(b)) + b


def _genre(v):
    return 3 if isinstance(v, int) else 8 if isinstance(v, str) else 9 if isinstance(v, Liste) else 10


def _ecrire(v):
    g = _genre(v)
    if g == 3:
        return struct.pack(">i", v)
    if g == 8:
        return _texte(v)
    if g == 9:
        return struct.pack(">bi", v.genre, len(v)) + b"".join(map(_ecrire, v))
    return b"".join(struct.pack(">b", _genre(x)) + _texte(k) + _ecrire(x) for k, x in v.items()) + b"\0"


def _lire(b, i, g):
    if g == 3:
        return struct.unpack_from(">i", b, i)[0], i + 4
    if g == 8:
        n = struct.unpack_from(">H", b, i)[0]
        return b[i + 2:i + 2 + n].decode("utf8"), i + 2 + n
    if g == 9:
        e, n = struct.unpack_from(">bi", b, i)
        i, l = i + 5, []
        for _ in range(n):
            x, i = _lire(b, i, e)
            l.append(x)
        return Liste(e, l), i
    d = {}
    while b[i]:
        t = b[i]
        k, i = _lire(b, i + 1, 8)
        d[k], i = _lire(b, i, t)
    return d, i + 1


def structure(v):
    """Volume -> contenu du fichier .nbt (les cases jamais posées n'y sont pas)."""
    palette, rang, blocs = [], {}, []
    for y in range(v.h):
        for z in range(v.p):
            for x in range(v.l):
                i = int(v.a[y + v.cave, z, x])
                if not i:
                    continue
                if i not in rang:
                    rang[i] = len(palette)
                    n, pr = M.B.decouper(M.B.NOMS[i]) if i > 1 else ("minecraft:air", {})
                    palette.append({"Name": n, **({"Properties": {k: str(w).lower() for k, w in pr.items()}} if pr else {})})
                blocs.append({"pos": Liste(3, [x, y, z]), "state": rang[i]})
    return {"DataVersion": VERSION, "size": Liste(3, [v.l, v.h, v.p]), "palette": Liste(10, palette), "blocks": Liste(10, blocs), "entities": Liste(10, [])}


def ecrire_nbt(f, d):
    with open(f, "wb") as s:                                         # (sans date ni nom : le même bâtiment redonne le même fichier)
        with gzip.GzipFile(filename="", mode="wb", fileobj=s, mtime=0) as z:
            z.write(b"\x0a\0\0" + _ecrire(d))


def lire_nbt(f):
    return _lire(gzip.open(f).read(), 3, 10)[0]


# ------------------------------------------------------------------------------------------ fiche
def dessin(nom):
    """(volume nu, tourné comme dans l'emplacement de gauche pour une dépendance ; fiche)."""
    if nom in M.CONTOURS:
        v = M.contour(nom)
    elif nom == "terrain_vide":
        v = M.terrain_vide()
    else:
        v = M.batir(nom, meubles=False, montre=False)
    M.finir(v)
    lieux = M.emplacement(nom)
    q = lieux["gauche"][1] if "gauche" in lieux else 0
    w = v.tourne(q) if q else v

    def pt(p):
        x, y, z = p
        P, L = v.p, v.l
        for _ in range(q):
            x, z, P, L = P - 1 - z, x, L, P
        return [int(x), int(y), int(z)]

    def cote(f):
        for _ in range(q):
            f = TOUR[f]
        return f

    def point(p):
        return {"pos": pt(p[:3]), "face": cote(p[3])}

    def coin(cases, y):
        l = [pt((x, y, z)) for x, z in cases]
        return [min(a[0] for a in l), y, min(a[2] for a in l)]
    f = {"nom": nom, "taille": [int(w.l), int(w.h), int(w.p)]}
    if "gauche" in lieux:
        f["origine"] = {k: list(o) for k, (o, _) in lieux.items()}
        f["rotation"] = {k: (t - q) % 4 * 90 for k, (_, t) in lieux.items()}
    else:
        f["origine"] = list(lieux[""][0])
    n, f["places"] = {}, []
    for p in v.places:
        t = p["type"]
        n[t] = n.get(t, 0) + 1
        f["places"].append({"id": "%s%d" % (LETTRE[t], n[t]), "type": t, "pos": coin(p["cases"], p["y"]), "face": cote(p["face"]), "taille": [p["l"], p["p"]]})
    f["portes"] = []
    for d in v.portes:
        (x, y, z), dx = d["pos"], d["taille"][0]
        f["portes"].append({"pos": coin([(x + i, z) for i in range(dx)], y), "bloc": d["bloc"], "face": cote(d["face"]), "taille": d["taille"]})
    f["boitier"] = point(v.boitier_en) if v.boitier_en else None
    f["alarmes"] = [point(a) for a in v.alarmes]
    f["plan"] = point(v.plan) if v.plan else None
    f["plan_interieur"] = point(v.plan_interieur) if v.plan_interieur else None
    f["reapparition"] = pt(v.reapparition) if v.reapparition else None
    return w, f


def ecrire():
    for d in ("structures/terrains", "terrains"):
        (DONNEES / d).mkdir(parents=True, exist_ok=True)
    for nom in NOMS:
        v, f = dessin(nom)
        for a in v.avis:
            print("  !", nom, a)
        ecrire_nbt(DONNEES / "structures/terrains" / (nom + ".nbt"), structure(v))
        t = json.dumps(f, ensure_ascii=False, indent=1)
        import re
        t = re.sub(r"\[\s+(-?\d+),\s+(-?\d+)(?:,\s+(-?\d+))?\s+\]", lambda m: "[" + ", ".join(k for k in m.groups() if k) + "]", t)        # une position par ligne
        (DONNEES / "terrains" / (nom + ".json")).write_text(t + "\n", encoding="utf8")


def verifier():
    """Relit chaque fichier et le compare au dessin, case par case ; vérifie aussi les identifiants et la fiche."""
    ecarts = 0
    for nom in NOMS:
        v, f = dessin(nom)
        d, e = lire_nbt(DONNEES / "structures/terrains" / (nom + ".nbt")), []
        if list(d["size"]) != [v.l, v.h, v.p] or d["DataVersion"] != VERSION:
            e.append("taille ou version")
        lu = {}
        for b in d["blocks"]:
            p = d["palette"][b["state"]]
            lu[tuple(b["pos"])] = (p["Name"], tuple(sorted(p.get("Properties", {}).items())))
        vrai = {}
        for y in range(v.h):
            for z in range(v.p):
                for x in range(v.l):
                    i = int(v.a[y + v.cave, z, x])
                    if i:
                        n, pr = M.B.decouper(M.B.NOMS[i]) if i > 1 else ("minecraft:air", {})
                        vrai[x, y, z] = (n, tuple(sorted((k, str(w).lower()) for k, w in pr.items())))
        if lu != vrai:
            e.append("%d cases différentes" % len(set(lu.items()) ^ set(vrai.items())))
        inconnus = {n for n, _ in lu.values() if n != "minecraft:air" and n not in M.B.DEFS or n.startswith("maquette_bases:")}
        if inconnus:
            e.append("blocs inconnus : %s" % inconnus)
        g = json.loads((DONNEES / "terrains" / (nom + ".json")).read_text(encoding="utf8"))
        if g != f:
            e.append("fiche différente du dessin")
        libre = lambda p: lu.get(tuple(p), ("minecraft:air",))[0] == "minecraft:air"  # noqa: E731
        for q in g["places"]:
            l, p = q["taille"] if q["face"] in ("north", "south") else q["taille"][::-1]
            for i in range(l):
                for k in range(p):
                    if not libre((q["pos"][0] + i, q["pos"][1], q["pos"][2] + k)):
                        e.append("place %s occupée" % q["id"])
        for k in ("boitier", "plan", "plan_interieur"):
            if g[k] and not libre(g[k]["pos"]):
                e.append(k + " : case occupée")
        if g["reapparition"] and not libre(g["reapparition"]):
            e.append("réapparition")
        for o in (g["origine"].values() if isinstance(g["origine"], dict) else [g["origine"]]):
            if min(o) < 0 or o[0] + g["taille"][0] > M.COTE or o[2] + g["taille"][2] > M.COTE:
                e.append("dépasse du terrain en %s" % (o,))
        ecarts += len(e)
        print("%-17s %5d cases, %2d blocs différents, %2d places : %s" % (nom, len(lu), len(d["palette"]), len(g["places"]), "relu, identique" if not e else "; ".join(e)))
    print("%d écart(s)" % ecarts)
    return ecarts


if __name__ == "__main__":
    if sys.argv[1:] != ["verifier"]:
        ecrire()
    sys.exit(verifier() > 0)
