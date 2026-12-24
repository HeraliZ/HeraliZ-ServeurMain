#!/usr/bin/env python3
"""Fabrique les palmiers et les arbres de l'île (modèles, images, états de bloc, objets, textes, étiquettes, formes Java).

    python modules/monde/outils/rue/fabriquer.py [--sortie DOSSIER] [--seulement palmiers,arbres] [--apercu DOSSIER]
Sans --sortie : écrit dans modules/monde (à lancer depuis le dépôt). Demande numpy, numba et Pillow. Ajouter un arbre : ESPECES de arbres_especes.py."""
import argparse
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
import geo as G  # noqa: E402

NS = "heraliz_decors"
TOURS = (("north", 0), ("east", 90), ("south", 180), ("west", 270))
CREDIT = "HeraliZ, props d'extérieur (modules/monde/outils/rue)"


class Sortie:
    """Écrit les ressources sous un dossier « assets/heraliz_decors »."""

    def __init__(self, racine):
        self.a = Path(racine)
        self.fichiers, self.faces, self.etats, self.textes, self.boites = [], {}, {}, {}, {}

    def ecrire(self, rel, texte, serre=False):
        f = self.a / rel
        f.parent.mkdir(parents=True, exist_ok=True)
        if isinstance(texte, (dict, list)):
            texte = json.dumps(texte, ensure_ascii=False, separators=(",", ":")) if serre else json.dumps(texte, ensure_ascii=False, indent=1) + "\n"
        if not f.exists() or f.read_text(encoding="utf8") != texte:
            f.write_text(texte, encoding="utf8")
        self.fichiers.append(rel)

    def image(self, planche):
        f = self.a / ("textures/block/%s.png" % planche.nom)
        f.parent.mkdir(parents=True, exist_ok=True)
        planche.image().save(f, optimize=True)
        self.fichiers.append("textures/block/%s.png" % planche.nom)

    def donnees(self, rel, octets):
        f = self.a / rel
        if not f.exists() or f.read_bytes() != octets:
            f.write_bytes(octets)
        self.fichiers.append(rel)

    def modele(self, chemin, faces, planche, rendu="minecraft:cutout_mipped", ombre=False, occlusion=False, affichage=None, particule=None, serre=False):
        """models/block/<chemin>.obj et .json ; renvoie le nom du modèle."""
        d = chemin.rsplit("/", 1)[0] + "/" if "/" in chemin else ""
        mtl = "%s%s.mtl" % (d, planche.nom)
        self.ecrire("models/block/" + mtl, G.texte_mtl("%s:block/%s" % (NS, planche.nom)))
        self.ecrire("models/block/%s.obj" % chemin, G.texte_obj(faces, planche, planche.nom + ".mtl"))
        j = {**({} if serre else {"credit": CREDIT}), "loader": "forge:obj", "model": "%s:models/block/%s.obj" % (NS, chemin), "flip_v": False, "automatic_culling": False, "shade_quads": ombre,
             "emissive_ambient": True, "ambientocclusion": occlusion, "render_type": rendu, "textures": {"particle": particule or "%s:block/%s" % (NS, planche.nom)}}
        if affichage:
            j["display"] = affichage
        self.ecrire("models/block/%s.json" % chemin, j, serre)
        self.faces[chemin] = len(faces)
        return "%s:block/%s" % (NS, chemin)

    def nettoyer(self, dossiers):
        """Efface de nos dossiers de modèles ce qui n'est plus fabriqué (une couronne coupée en moins de cases…)."""
        for d in dossiers:
            pris = set(self.fichiers)
            for f in (self.a / "models/block" / d).rglob("*"):
                if f.is_file() and str(f.relative_to(self.a)) not in pris:
                    f.unlink()

    def objet(self, nom, parent):
        self.ecrire("models/item/%s.json" % nom, {"parent": parent})

    def etat(self, nom, variantes, props):
        """Fichier d'état de bloc ; props : {propriété: [valeurs, celle d'origine d'abord]}."""
        self.ecrire("blockstates/%s.json" % nom, {"variants": variantes})
        self.etats[nom] = props


def affichage(faces, tour=(30, 225, 0), marge=0.92):
    """Réglages de l'objet dans l'inventaire, en main et au sol, à la bonne taille quelle que soit la grandeur du modèle."""
    import numpy as np
    p = np.concatenate([f.p for f in faces]) - 8
    a, b = np.radians(tour[0]), np.radians(tour[1])
    x = p[:, 0] * np.cos(b) + p[:, 2] * np.sin(b)
    z = -p[:, 0] * np.sin(b) + p[:, 2] * np.cos(b)
    y = p[:, 1] * np.cos(a) - z * np.sin(a)
    k = 16 * marge / max(np.ptp(x), np.ptp(y), 1e-3)
    k = min(k, 1.4)
    t = [round(float(-(x.max() + x.min()) / 2 * k), 2), round(float(-(y.max() + y.min()) / 2 * k), 2), 0]
    g = lambda q: [round(q, 4)] * 3  # noqa: E731
    c = -p.mean(0)
    m = float(min(1.0, 16 / max(np.ptp(p, 0).max(), 1)))
    return {"gui": {"rotation": list(tour), "translation": t, "scale": g(k)},
            "ground": {"translation": [0, 3, 0], "scale": g(0.25 * m)},
            "fixed": {"translation": [round(float(v) * 0.5 * m, 2) for v in c], "scale": g(0.5 * m)},
            "thirdperson_righthand": {"rotation": [75, 45, 0], "translation": [0, 2.5, 0], "scale": g(0.375 * m)},
            "firstperson_righthand": {"rotation": [0, 45, 0], "translation": [0, 1, 0], "scale": g(0.4 * m)}}


# ------------------------------------------------------------------------------------------------ palmiers
def palmiers(s):
    import palmiers as PA
    P = PA.planche()
    s.image(P)
    D = {"couronnes": [], "courbes": []}
    # tronc
    v = {"partie=pied": {"model": s.modele("palmier/pied", PA.pied(P), P)}, "partie=haut": {"model": s.modele("palmier/haut", PA.haut(P), P)}}
    f = [PA.stipe(P, PA.droit, k) for k in range(4)]
    v["partie=milieu"] = [{"model": s.modele("palmier/stipe_%d" % k, f[k], P, affichage=affichage(f[0]) if k == 0 else None)} for k in range(4)]
    s.etat("palmier_stipe", v, {"partie": ["milieu", "pied", "haut"]})
    s.objet("palmier_stipe", NS + ":block/palmier/stipe_0")
    # tronc penché : un modèle par sens (l'ombre du jeu dépend du sens, elle est cuite)
    v, m = {}, 0
    for c in range(len(PA.COURBES)):
        D["courbes"].append(PA.morceaux(c))
        for j in range(PA.COURBES[c][1]):
            for (sens, _), d in zip(TOURS, ((0, -1), (1, 0), (0, 1), (-1, 0))):
                v["facing=%s,morceau=%d" % (sens, m)] = {"model": s.modele("palmier/penche_%d_%s" % (m, sens), PA.penche(P, c, j, d), P)}
            m += 1
    s.etat("palmier_stipe_penche", v, {"facing": [t for t, _ in TOURS], "morceau": [str(i) for i in range(m)]})
    t = []
    for a, j in PA.morceaux(0):
        t += G.deplacer(PA.penche(P, 0, j, (1, 0)), (16 * a, 16 * j, 0))
    s.objet("palmier_stipe_penche", s.modele("palmier/objet_penche", t, P, affichage=affichage(t)))
    # collision d'un morceau penché : deux boîtes qui suivent l'axe, sans sortir de la case
    D["tronc_penche"] = []
    for c in range(len(PA.COURBES)):
        for a, j in PA.morceaux(c):
            b = []
            for y0, y1 in ((0, 8), (8, 16)):
                q = PA._avance(16 * j + (y0 + y1) / 2, c) - 16 * a
                z0, z1 = max(0, 8 - q - 3.5), min(16, 8 - q + 3.5)
                if z1 - z0 > 1:
                    b.append([4.5, y0, round(z0, 1), 11.5, y1, round(z1, 1)])
            D["tronc_penche"].append(b)
    # couronnes
    v, plus = {}, 0
    lots = []
    for c in range(3):
        f, b = PA.couronne(P, c)
        lots.append(PA.cases(f + b))
        D["couronnes"].append([list(q) for q, _ in lots[-1]])
        s.faces["couronne %d entière" % c] = len(f + b)
        if c == 0:
            s.objet("palmier_coeur", s.modele("palmier/objet_couronne", f + b, P, affichage=affichage(f + b, (18, 225, 0))))
    plus = max(len(l) for l in lots)
    vide = None
    for c, l in enumerate(lots):
        for k in range(plus):
            if k < len(l):
                m = s.modele("palmier/couronne_%d_%d" % (c, k), l[k][1], P)
            else:
                if vide is None:
                    s.ecrire("models/block/palmier/vide.json", {"credit": CREDIT, "textures": {"particle": NS + ":block/palmier"}, "elements": []})
                    vide = NS + ":block/palmier/vide"
                m = vide
            for sens, y in TOURS:
                v["case=%d,couronne=%d,facing=%s" % (k, c, sens)] = {"model": m, "y": y} if y else {"model": m}
    s.etat("palmier_coeur", v, {"facing": [t for t, _ in TOURS], "couronne": ["0", "1", "2"], "case": [str(i) for i in range(plus)]})
    # palmes seules
    for n in ("palme", "palme_diagonale", "palme_retombante"):
        f = PA.palme_seule(P, n)
        m = s.modele("palmier/" + n, f, P, affichage=affichage(f, (25, 135, 0)))
        s.etat(n, {"facing=" + t: {"model": m, "y": y} if y else {"model": m} for t, y in TOURS}, {"facing": [t for t, _ in TOURS]})
        s.objet(n, m)
    f, g = PA.palme_seule(P, "palme_seche"), PA.palme_seule(P, "palme_au_sol")
    m, k = s.modele("palmier/palme_seche", f, P, affichage=affichage(f, (25, 135, 0))), s.modele("palmier/palme_au_sol", g, P)
    v = {}
    for t, y in TOURS:
        for a, q in (("false", m), ("true", k)):
            v["au_sol=%s,facing=%s" % (a, t)] = {"model": q, "y": y} if y else {"model": q}
    s.etat("palme_seche", v, {"facing": [t for t, _ in TOURS], "au_sol": ["false", "true"]})
    s.objet("palme_seche", m)
    # jeune palmier : deux dessins, quatre sens, au hasard
    v = []
    for k in range(2):
        f = PA.jeune(P, k)
        m = s.modele("palmier/jeune_%d" % k, f, P, affichage=affichage(f, (20, 225, 0)) if k == 0 else None)
        v += [{"model": m, "y": y} if y else {"model": m} for _, y in TOURS]
    s.etat("palmier_jeune", {"": v}, {})
    s.objet("palmier_jeune", NS + ":block/palmier/jeune_0")
    s.textes.update({
        "palmier_stipe": ("Tronc de palmier", "Palm trunk", "Ствол пальмы"),
        "palmier_stipe_penche": ("Tronc de palmier penché", "Leaning palm trunk", "Наклонный ствол пальмы"),
        "palmier_coeur": ("Couronne de palmier", "Palm crown", "Крона пальмы"),
        "palme": ("Palme", "Palm frond", "Пальмовый лист"),
        "palme_diagonale": ("Palme en diagonale", "Diagonal palm frond", "Диагональный пальмовый лист"),
        "palme_retombante": ("Palme retombante", "Drooping palm frond", "Свисающий пальмовый лист"),
        "palme_seche": ("Palme sèche", "Dry palm frond", "Сухой пальмовый лист"),
        "palmier_jeune": ("Jeune palmier", "Young palm", "Молодая пальма")})
    return D


# ------------------------------------------------------------------------------------------------ arbres
def _loin_axe(p):
    """Écart horizontal à l'axe du pied (px)."""
    import numpy as np
    return float(np.hypot(p[:, 0] - 8, p[:, 2] - 8).max())


COUPURE = 50                                                             # Arbre.COUPURE : au-delà, le numéro de case s'écrit en « dizaine » et « case »


def arbres(s, especes=None, apercu=None):
    """Un bloc par forme : arbre_<espece>_<n>[facing, case], une souche par arbre. Trois versions par case : de près, de loin, d'horizon ; une version absente ne dessine
    rien. Le mod reçoit toutes les faces dans un seul fichier, arbres.bin (voir ModelesArbres.java). apercu : dossier où écrire aussi un modèle OBJ par case et par version
    (c<n>, c<n>_loin, c<n>_horizon), pour les outils de dessin hors du jeu."""
    import arbres_especes as AR
    P = AR.planche()
    D, pieces = [], []
    vide = {"textures": {"particle": NS + ":block/arbres"}, "elements": []}
    for q in (s, apercu):
        if q:
            q.ecrire("models/block/arbre/vide.json", vide, serre=True)
    unique = {"variants": {"": {"model": NS + ":block/arbre/vide"}}}
    toutes = [(e, f) for e in especes or AR.ESPECES for f in range(len(AR.ESPECES[e][1]))]
    places = AR.reserver(P, toutes)
    for e, f in toutes:
        nom, d = AR.nom(e, f), AR.fabriquer(P, e, f, places)
        m = d["m"]
        cases, v, vides, piece = d["cases"], {}, [], []
        for k, c in enumerate(cases):
            versions = [(n, G.deplacer(d[n].get(c) or [], (-16 * c[0], -16 * c[1], -16 * c[2])), P if n == "horizon" else d["planche"]) for n in ("pres", "loin", "horizon")]
            piece.append([[(q, pl) for q in l] for _, l, pl in versions])
            plein = any(l for _, l, _ in versions)
            if not plein:
                vides.append(k)
            if apercu:
                for n, l, pl in versions:
                    if l:
                        apercu.modele("arbre/%s/c%d%s" % (nom, k, "" if n == "pres" else "_" + n), l, pl, serre=True)
                if plein and not versions[0][1]:
                    apercu.ecrire("models/block/arbre/%s/c%d.json" % (nom, k), vide, serre=True)
                for sens, y in TOURS:
                    v[("case=%d,dizaine=%d,facing=%s" % (k % 10, k // 10, sens)) if len(cases) > COUPURE else "case=%d,facing=%s" % (k, sens)] = {"model": NS + (":block/arbre/%s/c%d" % (nom, k) if plein else ":block/arbre/vide"), **({"y": y} if y and plein else {})}
        pieces.append((nom, piece))
        s.ecrire("blockstates/arbre_%s.json" % nom, unique, serre=True)
        h = d["objet"] or [q for l in d["horizon"].values() for q in l]
        o = affichage(h, (0, 45, 0))
        s.objet("arbre_" + nom, s.modele("arbre/objet/" + nom, h, P, affichage=o, serre=True))
        if d["souche"]:                                                  # le tronc coupé (bloc arbre_souche_<nom>, sans objet)
            pieces.append(("souche_" + nom, [[[(q, d["planche"]) for q in d["souche"].f], [], []]]))
            s.ecrire("blockstates/arbre_souche_%s.json" % nom, unique, serre=True)
        if apercu:
            apercu.ecrire("blockstates/arbre_%s.json" % nom, {"variants": v}, serre=True)
            apercu.objet("arbre_" + nom, apercu.modele("arbre/%s/objet" % nom, h, P, affichage=o, serre=True))
            if d["souche"]:
                mod = apercu.modele("arbre/%s/souche" % nom, d["souche"].f, d["planche"], serre=True)
                apercu.ecrire("blockstates/arbre_souche_%s.json" % nom, {"variants": {"facing=" + t: {"model": mod, **({"y": y} if y else {})} for t, y in TOURS}}, serre=True)
        s.etats["arbre_" + nom] = {"facing": [t for t, _ in TOURS], "case": [str(i) for i in range(min(10, len(cases)) if len(cases) > COUPURE else len(cases))]}
        if len(cases) > COUPURE:
            s.etats["arbre_" + nom]["dizaine"] = [str(i) for i in range((len(cases) - 1) // 10 + 1)]
        s.textes["arbre_" + nom] = AR.NOMS_FORMES.get((e, f)) or tuple("%s %d" % (t, f + 1) for t in AR.TEXTES[e])
        s.faces["arbre_%s (près, loin, horizon)" % nom] = "%d / %d / %d" % d["faces"]
        feuilles = [q.p for q, g in zip(m.f, m.genre) if g > 0] or [q.p for q in m.f if _loin_axe(q.p) > 1.8 * m.rayon + 6]    # arbre mort : ses branches
        haut = max(float(q.p[:, 1].max()) for q in m.f) / 16
        taille, hauteur = AR.taille_figee(nom, haut)
        D.append(dict(nom=nom, espece=e, taille=taille or AR.taille(e, haut), hauteur=hauteur, troncs=len(m.tronc), souche="arbre_souche_" + nom if d["souche"] else "",
                      brule=bool(AR.ESPECES[e][1][f].get("brule")), tons=AR.TONS[e], cases=[list(c) for c in cases], eau=[0] if AR.ESPECES[e][1][f].get("eau") else [], dur={str(cases.index(c)): b for c, b in m.dur.items()}, vides=vides,
                      faces=list(d["faces"]), tronc=round(m.rayon / 16, 2), couronne=round(max([_loin_axe(p) for p in feuilles] or [16.0]) / 16, 1),
                      nu=round(max(0, min([float(p[:, 1].min()) for p in feuilles] or [0])) / 16, 1)))
    AR.figer([(q["nom"], q["cases"], q["troncs"], q["taille"], q["hauteur"]) for q in D])
    planches = [P] + [f() for f in AR.PLANCHES.values()]                 # la planche des arbres, et celles que des espèces partagent (palmiers)
    for q in (s, apercu):
        for pl in planches if q else ():
            q.image(pl)
    s.donnees("arbres.bin", G.binaire(pieces, planches, NS))
    s.textes["arbre_souche"] = ("Souche", "Tree stump", "Пень")
    return D


def etiquettes(dossier, D):
    """Étiquettes de blocs : toutes les formes d'arbres, les rochers, toutes les souches (lues par HeraliZ Récolte). Jamais minecraft:leaves : les balles la traversent,
    tronc compris."""
    d = Path(dossier)
    d.mkdir(parents=True, exist_ok=True)
    for nom, l in (("arbres", ["%s:arbre_%s" % (NS, q["nom"]) for q in D if not q["espece"].startswith("rocher")]),
                   ("rochers", ["%s:arbre_%s" % (NS, q["nom"]) for q in D if q["espece"].startswith("rocher")]), ("arbres_souches", ["%s:%s" % (NS, q["souche"]) for q in D if q["souche"]])):
        (d / (nom + ".json")).write_text(json.dumps({"replace": False, "values": l}, ensure_ascii=False, indent=1) + "\n", encoding="utf8")


ANCRE = "block.heraliz_decors.bouquet_palmier"                        # nos textes sont rangés juste après celui-ci


def ecrire_textes(dossier, textes):
    """Noms des blocs en français, anglais et russe, dans les fichiers de langue du mod (le reste du fichier ne change pas)."""
    for i, l in enumerate(("fr_fr", "en_us", "ru_ru")):
        f = Path(dossier) / (l + ".json")
        d = json.loads(f.read_text(encoding="utf8"))
        neuf = {"block.%s.%s" % (NS, k): v[i] for k, v in textes.items()}
        absents, o = {k: v for k, v in neuf.items() if k not in d}, {}
        for k, v in d.items():                                          # un texte déjà là garde sa place
            o[k] = neuf.get(k, v)
            if k == ANCRE:
                o.update(absents)
        t = json.dumps(o, ensure_ascii=False, indent=1)
        f.write_text(t + ("\n" if f.read_text(encoding="utf8").endswith("\n") else ""), encoding="utf8")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--sortie", help="dossier « assets/heraliz_decors » (défaut : celui de modules/monde)")
    ap.add_argument("--seulement", default="palmiers,arbres")
    ap.add_argument("--apercu", help="dossier « assets/heraliz_decors » où écrire aussi un modèle OBJ par case d'arbre (outils de dessin hors du jeu)")
    ap.add_argument("--langues", help="dossier « lang » du mod à compléter")
    ap.add_argument("--java", help="fichier FormesRue.java à écrire")
    ap.add_argument("--donnees", help="écrit aussi les données (cases, états, faces) dans ce fichier JSON")
    o = ap.parse_args()
    s = Sortie(o.sortie or ICI.parents[1] / "src/client/resources/assets/heraliz_decors")
    D = {}
    if "palmiers" in o.seulement:
        D["palmiers"] = palmiers(s)
        s.nettoyer(["palmier"])
    if "arbres" in o.seulement:
        apercu = Sortie(o.apercu) if o.apercu else None
        D["arbres"] = arbres(s, apercu=apercu)
        for q in (s, apercu):
            if q:
                q.nettoyer(["arbre"])
    D["etats"], D["faces"], D["textes"], D["fichiers"] = s.etats, s.faces, s.textes, sorted(set(s.fichiers))
    D["boites"] = s.boites
    langues = Path(o.langues) if o.langues else (None if o.sortie else s.a / "lang")
    if langues:
        ecrire_textes(langues, s.textes)
    java = Path(o.java) if o.java else (None if o.sortie else ICI.parents[1] / "src/commun/java/fr/heraliz/decors/bloc/FormesRue.java")
    if java:
        import formes_java
        if "palmiers" in D:
            java.write_text(formes_java.texte(D), encoding="utf8")
        if "arbres" in D:
            java.with_name("FormesArbres.java").write_text(formes_java.arbres(D["arbres"]), encoding="utf8")
    if "arbres" in D and not o.sortie:
        etiquettes(ICI.parents[1] / "src/serveur/resources/data/heraliz_decors/tags/blocks", D["arbres"])
    if o.donnees:
        Path(o.donnees).write_text(json.dumps(D, ensure_ascii=False, indent=0), encoding="utf8")
    for k, n in s.faces.items():
        if not (k.startswith("arbre/") or "penche_" in k):
            print("%4s faces  %s" % (n, k))


if __name__ == "__main__":
    main()
