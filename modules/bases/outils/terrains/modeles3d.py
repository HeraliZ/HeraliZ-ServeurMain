"""Fait entrer dans le jeu les bâtiments en modèle 3D des terrains de clan, depuis maquettes/bases_1jan/modeles3d (lu seulement).

    python modules/bases/outils/terrains/modeles3d.py             écrit tout, puis vérifie (0 problème exigé)
    python modules/bases/outils/terrains/modeles3d.py verifier    relit et vérifie seulement

Ajouter un bâtiment : sa fiche dans maquettes, ses pièces dans bases3d.bin, puis une ligne dans BATIMENTS.
Écrit :
  src/client/resources/assets/crac/bases3d.bin         les faces (format « BAS1 », formes3d.ecrire), rangées dans des cases où le jeu a un bloc :
                                                       rien sous le sol, et tout ce qui bouge (porte, portail, fenêtre) dans les cases de son propre bloc
  src/client/resources/assets/crac/bases3d.json        où va chaque pièce dans son bâtiment ({@code ModelesBases})
  src/client/resources/assets/crac/textures/block/bases.png
  src/commun/resources/crac_cases.json                 les sortes de cases ({@code CaseBlock}) : boîtes de collision en 16es, côtés qui arrêtent la lumière
                                                       (bas 1, haut 2, nord 4, sud 8, ouest 16, est 32), lampe, ombre ; une sorte garde son numéro, les neuves vont à la fin
  src/serveur/resources/data/crac/terrains/<nom>.json  la fiche du bâtiment (voir exporter.py), plus « cases » : [sorte, quarts de tour, [x, y, z, x, y, z…]]
Repère d'un bâtiment : coin nord-ouest de tout ce qu'il occupe, y 0 = sol du terrain."""
import json
import shutil
import struct
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[4]
MAQ = RACINE / "maquettes/bases_1jan/modeles3d"
SRC = RACINE / "modules/bases/src"
CLIENT, COMMUN, SERVEUR = SRC / "client/resources/assets/crac", SRC / "commun/resources", SRC / "serveur/resources/data/crac"
BATIMENTS = {"maison_1": "caravane.json", "contour_grillage": "cloture.json", "maison_2": "maison_2.json", "garage": "garage.json", "contour_bois": "cloture_bois.json",
             "contour_tole": "cloture_tole.json", "contour_beton": "cloture_beton.json"}
MAGIE, FACE = 0x42415331, 64
DEHORS = {"south": (0, 1), "north": (0, -1), "west": (-1, 0), "east": (1, 0)}
MAX_SORTES = 100
# Tailles libres : portes, portails, fenêtres et bâtiments sont à la taille de leur maquette, rien à changer dans le jeu. Le côté du terrain, lui, est au même
# endroit pour tout le monde : « cote » de terrains.json.
COTE = json.loads((RACINE / "serveur/config/crac/terrains.json").read_text(encoding="utf8")).get("cote", 31)


# ------------------------------------------------------------------------------------------ bases3d.bin
def lire(f):
    """(planche, {pièce: {case: [faces de près, de loin, d'horizon]}}), chaque face telle quelle (64 octets)."""
    b, o = f.read_bytes(), 0

    def pr(q):
        nonlocal o
        r = struct.unpack_from(">" + q, b, o)
        o += struct.calcsize(">" + q)
        return r

    def texte():
        nonlocal o
        n = pr("H")[0]
        o += n
        return b[o - n:o].decode()
    assert pr("I")[0] == MAGIE, "format inconnu"
    planche, tete = texte(), []
    for _ in range(pr("H")[0]):
        nom = texte()
        tete.append((nom, [pr("3b3H") for _ in range(pr("H")[0])]))
    total = pr("I")[0]
    assert o + total * FACE == len(b), "fichier incomplet"
    out = {}
    for nom, cases in tete:
        out[nom] = {}
        for c in cases:
            l = []
            for n in c[3:]:
                l.append([b[o + i * FACE:o + (i + 1) * FACE] for i in range(n)])
                o += n * FACE
            out[nom][tuple(c[:3])] = l
    return planche, out


def ecrire(f, planche, pieces):
    texte = lambda s: struct.pack(">H", len(s.encode())) + s.encode()  # noqa: E731
    tete, corps, n = [struct.pack(">I", MAGIE), texte(planche), struct.pack(">H", len(pieces))], [], 0
    for nom, cases in pieces.items():
        tete.append(texte(nom) + struct.pack(">H", len(cases)))
        for c in sorted(cases, key=lambda c: (c[1], c[2], c[0])):
            tete.append(struct.pack(">3b3H", *c, *map(len, cases[c])))
            for l in cases[c]:
                corps += l
                n += len(l)
    f.write_bytes(b"".join(tete) + struct.pack(">I", n) + b"".join(corps))


def sommets(face):
    return [struct.unpack_from(">3h", face, 4 + 15 * k) for k in range(4)]


def deplacer(piece, ou):
    """La même pièce, chaque case c rangée dans la case ou(c) : rien ne bouge à l'écran."""
    out = {}
    for c, versions in piece.items():
        d = ou(c)
        v = out.setdefault(d, [[], [], []])
        for i, l in enumerate(versions):
            for f in l:
                f = bytearray(f)
                for k in range(4):
                    p = struct.unpack_from(">3h", f, 4 + 15 * k)
                    struct.pack_into(">3h", f, 4 + 15 * k, *(p[a] + (c[a] - d[a]) * 2048 for a in range(3)))
                v[i].append(bytes(f))
    return out


def sur_terre(piece):
    return deplacer(piece, lambda c: (c[0], max(0, c[1]), c[2]))


def chez(piece, hotes):
    """Tout dans ces cases-là : chaque face va dans la plus proche."""
    return deplacer(piece, lambda c: min(hotes, key=lambda h: (sum((a - b) ** 2 for a, b in zip(c, h)), h)))


# ------------------------------------------------------------------------------------------ sortes de cases
class Sortes:
    def __init__(self):
        self.f = COMMUN / "crac_cases.json"
        self.l = json.loads(self.f.read_text(encoding="utf8"))["sortes"] if self.f.exists() else []

    def num(self, boites, cotes=0, lampe=0, ombre=False):
        s = {"boites": [list(b) for b in boites], "cotes": cotes, "lampe": lampe, "ombre": bool(ombre)}
        if s not in self.l:
            self.l.append(s)
            assert len(self.l) <= MAX_SORTES, "trop de sortes de cases : agrandir CaseBlock.DIZAINE"
        return self.l.index(s)

    def ecrire(self):
        self.f.write_text('{"sortes": [\n ' + ",\n ".join(json.dumps(s) for s in self.l) + "\n]}\n", encoding="utf8")


def tourne(q, x, z):
    for _ in range(q):
        x, z = -z, x
    return x, z


# ------------------------------------------------------------------------------------------ bâtiments
class Batiment:
    """Cases dans le repère de la maquette ; finir() passe au repère du jeu."""
    def __init__(self, nom, origine):
        self.nom = nom
        self.lieux = {k: (v["origine"], v["quarts"]) for k, v in origine.items()} if isinstance(origine, dict) else {"": (origine, 0)}        # case (0, 0, 0) de la maquette, quarts de tour
        self.haut = next(iter(self.lieux.values()))[0][1]
        self.cases = {}                                              # case -> (sorte, quarts)
        self.poses, self.ouvrants, self.hotes = [], [], set()        # [pièce, x, y, z, quarts] ; {"etats": [[poses]…]} ; cases des portes et fenêtres
        self.fiche = {"places": [], "portes": [], "fenetres": [], "boitier": None, "alarmes": [], "plan": None, "plan_interieur": None, "reapparition": None}
        self.dedans, self.interieur = [], []                         # poses dessinées seulement si l'intérieur peut se voir ; coins de chaque pièce de l'intérieur
        self.pied = None                                             # ce que tout le bâtiment suit pour changer de version ; sinon chaque pièce suit sa première case

    def finir(self):
        toutes = list(self.cases) + list(self.hotes)
        d = [-min(c[0] for c in toutes), 0, -min(c[2] for c in toutes)]
        if self.nom.startswith("contour"):
            d = [0, 0, 0]
        d[1] = self.haut                                             # 0 = sol du terrain
        pt = lambda p: [p[a] + d[a] for a in range(3)]  # noqa: E731
        t = [max(c[a] for c in toutes) + d[a] + 1 for a in range(3)]
        coins = {}
        for k, (o, q) in self.lieux.items():                         # coin nord-ouest du bâtiment une fois tourné
            a, b = zip(*(tourne(q, x - d[0], z - d[2]) for x in (0, t[0] - 1) for z in (0, t[2] - 1)))
            coins[k] = [o[0] + min(a), 0, o[2] + min(b)]
        f = {"nom": self.nom, "taille": t, "origine": coins.get("", coins)}
        if "" not in coins:
            f["rotation"] = {k: 90 * q for k, (_, q) in self.lieux.items()}
        for k, v in self.fiche.items():
            f[k] = pt(v) if k == "reapparition" and v else [dict(x, pos=pt(x["pos"])) for x in v] if isinstance(v, list) else dict(v, pos=pt(v["pos"])) if v else None
        groupes = {}
        for c, s in sorted(self.cases.items(), key=lambda x: (x[0][1], x[0][2], x[0][0])):
            groupes.setdefault(s, []).extend(pt(c))
        f["cases"] = [[s, q, l] for (s, q), l in sorted(groupes.items())]
        pose = lambda p: [p[0], *pt(p[1:4]), p[4]]  # noqa: E731
        dessin = {"pied": pt(self.pied) if self.pied else None, "interieur": [v for i in self.interieur for v in pt(i[:3]) + pt(i[3:])] or None,
                  "poses": [pose(p) for p in self.poses], "dedans": [pose(p) for p in self.dedans], "ouvrants": [[[pose(p) for p in e] for e in o] for o in self.ouvrants]}
        return f, dessin


def maison(J, P, sortes, nom):
    """Caravane, maison ou garage : un corps, des portes, des fenêtres. Ses faces du dedans sont une pièce à part, que le jeu ne dessine pas quand tout est fermé."""
    C, b = J["collisions"], Batiment(nom, J.get("emplacements") or J["origine"])
    formes = [C["formes"][k] for k in C["ordre"]]
    corps, I = J["corps"], J["interieur"]                            # un intérieur, ou une liste : maison et garage attenant, étage en retrait… jamais le perron ni l'auvent
    I = I if isinstance(I[0], list) else [I]
    (x0, y0, z0), (x1, y1, z1) = (tuple(min(i[a] for i in I) for a in range(3)), tuple(max(i[a] for i in I) for a in range(3, 6)))
    b.pied = ((x0 + x1) // 2, max(1 - b.haut, y0), (z0 + z1) // 2)
    b.interieur = I
    # à droite ou à gauche, rien ne touche la clôture : les bouts qui dépassent restent dans la ceinture de murs
    P[corps] = deplacer(P[corps], (lambda c: (max(-1, c[0]), max(0, c[1]), max(-1, c[2]))) if "emplacements" in J else (lambda c: (c[0], max(0, c[1]), c[2])))
    cases, dedans = set(P[corps]), {}
    for c, v in P[corps].items():
        if v[0] and any(all(i[a] <= c[a] <= i[a + 3] for a in range(3)) for i in I):
            dedans[c] = [v[0], [], []]
            v[0] = []
    P[corps] = {c: v for c, v in P[corps].items() if any(v)}
    P[corps + "_dedans"] = dedans
    b.poses, b.dedans = [[corps, 0, 0, 0, 0]], [[corps + "_dedans", 0, 0, 0, 0]]
    case = lambda k: tuple(map(int, k.split(",")))  # noqa: E731
    lues = {case(k): v for k, v in C["cases"].items()}
    f = b.fiche
    for cle in ("places", "boitier", "alarmes", "plan", "plan_interieur", "reapparition"):
        f[cle] = J[cle]
    for p in J["portes"]:
        l = [tuple(c) for c, _ in C["ouvrants"][p["id"]]]
        assert len(l) == p["taille"][0] * p["taille"][1]
        garage = p.get("genre", "garage" if p["taille"][0] > 2 else "porte") == "garage"
        porte = {"pos": list(min(l)), "bloc": "crac:porte_garage_modele" if garage else "crac:porte_modele", "face": p["face"], "taille": p["taille"]}
        f["portes"].append(porte)
        ferme, ouvert = p["pieces"]
        P[ferme] = chez(P[ferme], l)
        if garage:                                                   # ouverte, elle est à plat sous le plafond, dans les cases que son bloc garde pour elle (« rangs », derrière la porte)
            dx, dz = DEHORS[p["face"]]
            k = [(l[0][0] - c[0]) * dx + (l[0][2] - c[2]) * dz for c in P[ouvert]]
            porte["rangs"] = p.get("rangs") or [max(1, min(k)), max(1, *k)]
            rang = [(x - dx * k, y, z - dz * k) for x, y, z in l if y == max(c[1] for c in l) for k in range(porte["rangs"][0], porte["rangs"][1] + 1)]
            P[ouvert] = chez(P[ouvert], rang)
            l = l + rang
        else:
            P[ouvert] = chez(P[ouvert], l)
        b.hotes |= set(l)
        b.ouvrants.append([[[q, 0, 0, 0, 0]] for q in p["pieces"]])
    for w in J["fenetres"]:
        l = [tuple(c) for c, _ in C["ouvrants"][w["id"]]]
        assert len(l) == w["taille"][0] * w["taille"][1]
        b.hotes |= set(l)
        f["fenetres"].append({"id": w["id"], "pos": [min(c[a] for c in l) for a in range(3)], "bloc": "crac:fenetre_modele", "face": w["face"], "taille": w["taille"]})
        n = lambda q: [w["pieces"][q], 0, 0, 0, 0]  # noqa: E731
        for q in w["pieces"].values():
            P[q] = chez(P[q], l)
        # dans l'ordre de FenetreBlock.Etat : fermée, store levé, ouverte, forcée
        b.ouvrants.append([[n("store_ferme"), n("battant_ferme")], [n("store_ouvert"), n("battant_ferme")], *[[n("store_ouvert"), n("battant_ouvert")]] * 2])
    for c in cases | set(lues):
        v = lues.get(c, [-1, 0, 0])
        if c in b.hotes:
            # la porte arrête déjà la lumière d'elle-même ; la fenêtre la laisse toujours passer
            assert (v[0] < 0 or not formes[v[0]]) and not v[2] and len(v) < 4, "case d'ouvrant avec autre chose : %s %s" % (c, v)
            continue
        b.cases[c] = (sortes.num(formes[v[0]] if v[0] >= 0 else [], v[1], v[2], len(v) > 3), 0)
    return b


def cloture(J, P, sortes, nom):
    C, b = J["collisions"], Batiment(nom, [0, 1, 0])
    forme = {k: v for k, v in C["formes"].items()}
    (px, _, pz), pq = J["portail"]["pos"], J["portail"]["quarts"]
    ferme, ouvert = J["portail"]["pieces"]
    larg = 1 + max(int(k.split(",")[0]) for k in C["pieces"][ferme])
    haut = 1 + max(int(k.split(",")[1]) for k in C["pieces"][ferme])
    prof = max(int(k.split(",")[2]) for k in C["pieces"][ouvert])
    devant = [(x, y, 0) for x in range(larg) for y in range(haut)]
    derriere = [(x, y, z) for x in (0, larg - 1) for y in range(haut) for z in range(prof + 1)]
    P[ferme], P[ouvert] = chez(P[ferme], devant), chez(P[ouvert], derriere)
    for c, v in P[ferme].items():                                    # de loin, ouvert ou fermé, c'est le même
        w = P[ouvert].setdefault(c, [[], [], []])
        w[1], w[2] = v[1], v[2]
    for x, y, z in set(devant) | set(derriere):
        x, z = tourne(pq, x, z)
        b.hotes.add((px + x, y, pz + z))
    l = [c for c in b.hotes if c[2] == pz]
    b.fiche["portes"] = [{"pos": list(min(l)), "bloc": "crac:portail_modele", "face": "south", "taille": [larg, haut], "rangs": [1, prof]}]
    b.ouvrants = [[[[q, px, 0, pz, pq]] for q in (ferme, ouvert)]]
    if nom != "contour_bois":                                        # le bois n'a aucune défense, donc pas de boîtier
        b.fiche["boitier"] = {"pos": [px, 1, pz + 1], "face": "south"}
        P["console_" + nom] = console(P[ferme])
        b.poses.append(["console_" + nom, px, 1, pz, 0])
    vues = set()
    for n, x, z, q in J["poses"]:
        if n == ferme:
            continue
        if n not in vues:
            vues.add(n)
            P[n] = deplacer(P[n], lambda c: (max(0, c[0]), max(0, c[1]), 0))      # tout dans l'épaisseur du mur : rien hors du terrain, ni contre le garage
        b.poses.append([n, x, 0, z, q])
        murs = {tuple(map(int, k.split(","))): v for k, v in C["pieces"][n].items()}
        for c in set(murs) | set(P[n]):
            i, j = tourne(q, c[0], c[2])
            d = (x + i, c[1], z + j)
            if d in b.hotes:
                continue
            f = murs.get(c)
            if f is None and c[1] == haut and "barbele_x" in forme:
                f = "barbele_x"                                      # bout de barbelé au-dessus d'un poteau : aucun trou en haut du tour
            assert f is None or f.endswith("_x") or f == "poteau"
            s = (sortes.num(forme[f] if f else []), q if f else 0)
            avant = b.cases.get(d)
            rang = {None: 0, "poteau": 1}.get(f, 2)
            if avant is None or rang > avant[1]:
                b.cases[d] = (s, rang)
    b.cases = {c: s for c, (s, _) in b.cases.items()}
    return b


def console(modele):
    """Deux bouts de tube entre le poteau du portail et le dos de son boîtier, posé une case devant : sans eux, il flotte.
    Acier pris sur une face du portail."""
    def aire(f):
        s = sommets(f)
        return (max(a[1] for a in s) - min(a[1] for a in s)) * (max(a[0] for a in s) - min(a[0] for a in s))
    f = max((f for l in modele.values() for f in l[0] if f[0] == 0 and abs(struct.unpack_from("b", f, 3)[0]) > 100), key=aire)
    uv = [struct.unpack_from(">2H", f, 4 + 15 * k + 6) for k in range(4)]
    mu, mv = (sum(a[i] for a in uv) // 4 for i in (0, 1))
    faces, r = [], lambda v: round(v * 128)                          # v en 16es de bloc
    for y in (3.5, 11.5):
        x0, x1, y0, y1, z0, z1 = 7.2, 8.8, y, y + 1.6, 8, 16.6
        for n, clair, s in (((0, 1, 0), 176, [(x0, y1, z0), (x0, y1, z1), (x1, y1, z1), (x1, y1, z0)]), ((0, -1, 0), 90, [(x0, y0, z1), (x0, y0, z0), (x1, y0, z0), (x1, y0, z1)]),
                            ((-1, 0, 0), 120, [(x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1)]), ((1, 0, 0), 120, [(x1, y1, z1), (x1, y0, z1), (x1, y0, z0), (x1, y1, z0)])):
            b = struct.pack(">B3b", 0, *(127 * v for v in n))
            for i, p in enumerate(s):
                b += struct.pack(">3h2H5B", *map(r, p), mu + (i in (2, 3)) * 40, mv + (i in (1, 2)) * 40, clair, clair, clair, 0, 0)
            faces.append(b)
    return {(0, 0, 0): [faces, [], []]}


def fabriquer():
    planche, P = lire(MAQ / "bases3d.bin")
    sortes, dessins = Sortes(), {}
    for nom, fichier in BATIMENTS.items():
        J = json.loads((MAQ / fichier).read_text(encoding="utf8"))
        b = (cloture if "poses" in J else maison)(J, P, sortes, nom)
        fiche, dessins[nom] = b.finir()
        t = json.dumps(fiche, ensure_ascii=False, indent=1)
        import re
        t = re.sub(r"\[[\s\d,-]*\]", lambda m: " ".join(m.group(0).split()).replace("[ ", "[").replace(" ]", "]"), t)      # une liste de nombres par ligne
        (SERVEUR / "terrains" / (nom + ".json")).write_text(t + "\n", encoding="utf8")
        (SERVEUR / "structures/terrains" / (nom + ".nbt")).unlink(missing_ok=True)
    sortes.ecrire()
    ecrire(CLIENT / "bases3d.bin", planche, P)
    (CLIENT / "bases3d.json").write_text("{\n" + ",\n".join(" %s: %s" % (json.dumps(k), json.dumps(v)) for k, v in dessins.items()) + "\n}\n", encoding="utf8")
    shutil.copyfile(MAQ / "bases.png", CLIENT / "textures/block/bases.png")


# ------------------------------------------------------------------------------------------ contrôle
def points(P, poses, version):
    """Tous les sommets de ces pièces, en 2048es de bloc, dans le repère du bâtiment."""
    out = []
    for n, x, y, z, q in poses:
        for c, v in P[n].items():
            i, k = tourne(q, c[0], c[2])
            for f in v[version]:
                for a, b, d in sommets(f):
                    for _ in range(q):
                        a, d = 2048 - d, a
                    out.append((a + (x + i) * 2048, b + (y + c[1]) * 2048, d + (z + k) * 2048))
    return sorted(out)


def verifier():
    pb = []

    def juge(ok, t):
        print(("ok    " if ok else "ÉCHEC ") + t)
        if not ok:
            pb.append(t)
    _, avant = lire(MAQ / "bases3d.bin")
    _, P = lire(CLIENT / "bases3d.bin")
    D = json.loads((CLIENT / "bases3d.json").read_text(encoding="utf8"))
    S = json.loads((COMMUN / "crac_cases.json").read_text(encoding="utf8"))["sortes"]
    juge((MAQ / "bases.png").read_bytes() == (CLIENT / "textures/block/bases.png").read_bytes(), "planche identique à la maquette")
    juge(len(S) <= MAX_SORTES, "%d sortes de cases (%d au plus)" % (len(S), MAX_SORTES))
    tous = {}
    for nom in BATIMENTS:
        d, f = D[nom], json.loads((SERVEUR / "terrains" / (nom + ".json")).read_text(encoding="utf8"))
        fixes, mobiles = d["poses"] + d["dedans"], [p for o in d["ouvrants"] for e in o for p in e]
        connus = [p for p in d["poses"] if p[0] in avant]
        juge(points(P, [p for p in fixes if not p[0].startswith("console")], 0) == points(avant, connus, 0) and all(points(P, [p], 0) == points(avant, [p], 0) for p in mobiles), "%s : les pièces sont au même endroit qu'à la maquette" % nom)
        cases = {tuple(l[i:i + 3]) for _, _, l in f["cases"] for i in range(0, len(l), 3)}
        n = sum(len(l) // 3 for _, _, l in f["cases"])
        juge(n == len(cases), "%s : %d cases, aucune en double" % (nom, n))
        ou = {}
        for i, o in enumerate(d["ouvrants"]):
            for e in o:
                for pc, x, y, z, q in e:
                    for c in P[pc]:
                        a, b = tourne(q, c[0], c[2])
                        ou.setdefault((x + a, y + c[1], z + b), set()).add(i)
        juge(not set(ou) & cases and all(len(v) == 1 for v in ou.values()), "%s : chaque case de porte ou de fenêtre est à une seule" % nom)
        vues = set()
        for pc, x, y, z, q in fixes:
            for c in P[pc]:
                a, b = tourne(q, c[0], c[2])
                vues.add((x + a, y + c[1], z + b))
        portail = {(p["pos"][0] + i, p["pos"][1] + j, p["pos"][2]) for p in f["portes"] if "portail" in p["bloc"] for i in range(p["taille"][0]) for j in range(p["taille"][1])}
        juge(vues <= cases | set(ou) | portail, "%s : chaque morceau dessiné a son bloc" % nom)
        t = f["taille"]
        juge(all(0 <= c[a] < t[a] for c in cases | set(ou) for a in range(3)) and min(c[1] for c in cases) >= 1, "%s : tout tient dans %s, rien dans le sol" % (nom, t))
        for cote, o in (f["origine"].items() if isinstance(f["origine"], dict) else [("", f["origine"])]):
            q = f["rotation"][cote] // 90 if cote else 0
            lx, lz = (t[2], t[0]) if q % 2 else (t[0], t[2])
            juge(min(o) >= 0 and o[0] + lx <= COTE and o[2] + lz <= COTE, "%s %s: dans le terrain" % (nom, cote and cote + " "))
            dx, dz = (-min(v) for v in zip(*(tourne(q, x, z) for x in (0, t[0] - 1) for z in (0, t[2] - 1))))
            plus = {tuple(f[k]["pos"]) for k in ("boitier", "plan") if f[k]} | {tuple(a["pos"]) for a in f["alarmes"]}
            tous[nom, cote] = {(o[0] + a + dx, y, o[2] + b + dz) for x, y, z in cases | set(ou) | plus for a, b in [tourne(q, x, z)]}
        loin = max(abs(v - 1024) / 2048 for pc in {p[0] for p in fixes + mobiles} for l in P[pc].values() for fa in l[0] for s in sommets(fa) for v in s)
        juge(loin < 7.5, "%s : de près, rien à plus de %.2f bloc du milieu de sa case" % (nom, loin))
        k = [sum(len(l[i]) for p in fixes + [q for w in d["ouvrants"] for q in w[0]] for l in P[p[0]].values()) for i in range(3)]
        print("      %s : %d faces de près (dont %d dedans), %d de loin, %d à l'horizon" % (nom, k[0], sum(len(l[0]) for p in d["dedans"] for l in P[p[0]].values()), *k[1:]))
    noms, chocs = list(tous), []
    for i, a in enumerate(noms):
        for b in noms[i + 1:]:
            if a[0] != b[0] and a[0][:6] != b[0][:6] and tous[a] & tous[b]:       # deux maisons, ou deux clôtures, ne sont jamais ensemble
                chocs.append("%s/%s %s" % (a, b, sorted(tous[a] & tous[b])[:4]))
    juge(not chocs, "aucun bâtiment n'empiète sur un autre %s" % " ; ".join(chocs))
    print("%d problème(s)" % len(pb))
    return len(pb)


if __name__ == "__main__":
    if sys.argv[1:] != ["verifier"]:
        fabriquer()
    sys.exit(verifier() > 0)
