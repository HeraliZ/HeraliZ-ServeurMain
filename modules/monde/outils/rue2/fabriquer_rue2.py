#!/usr/bin/env python3
"""Refait les objets d'industrie, de port, de jardin et de camp de la nouvelle île : images (textures/block/rue2), maillages et modèles
(models/block/rue2), états de bloc, objets, noms (fr, en, ru) et la table BlocsRue2.java. Jamais à la main : changer les programmes de ce dossier.
Mêmes règles que les meubles d'intérieur (modules/monde/outils/meubles, à garder à côté).

    python modules/monde/outils/rue2/fabriquer_rue2.py [familles] [--copie DOSSIER]

familles : usine, quai, jardin... (toutes par défaut) ; --copie : copie des fichiers de ressources, pour l'aperçu de la carte."""
import argparse
import importlib.util
import json
import shutil
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import outils_rue2  # noqa: E402,F401
import atelier_meubles as A  # noqa: E402
import fabriquer_meubles as F  # noqa: E402

ICI = Path(__file__).resolve().parent
VEHICULES_1 = ("civilian_vehicle_1", "civilian_vehicle_5", "police_car", "pickup")                              # débuts de nom : un programme partagé entre plusieurs images
VEHICULES_2 = ("civilian_vehicle_2", "civilian_vehicle_3", "civilian_vehicle_4", "civilian_vehicle_6", "civilian_vehicle_7", "civilian_vehicle_8", "civilian_vehicle_9", "van_", "ambulance")
VEHICULES_3 = ("bus_", "tanker_", "tractor_")
CONTENEURS_1 = ("t2_armoire", "t1_bac_roulant", "t1_bac_recyclage", "t2_sac_randonnee", "t2_commode", "t1_matelas", "t2_trousse_secours", "t2_malle", "t1_etagere_garage", "t2_etagere_conserves", "t1_pots_peinture", "t1_palette_cartons")
CONTENEURS_3 = ("t1_coffre_jouets", "t2_etabli", "t1_benne", "t1_pneus", "t2_caisse_bouteilles", "t1_etal_marche", "t2_buffet", "t1_jerricans", "t3_jerricans_essence", "t4_jerricans", "t2_servante", "t2_vaisselier", "t2_casier_vin", "t2_brouette", "t3_caisse_cartouches", "t3_glaciere_gibier")
CONTENEURS_2 = ("t2_caisse_outils", "t2_outils_jardin", "t2_boite_aux_lettres", "t2_frigo", "t2_sacs_grain", "t2_glaciere", "t2_coffre_jardin", "t1_mini_frigo", "t1_bibliotheque", "t1_cuisiniere", "t1_range_chaussures", "t1_sacs_poubelle")
FAMILLES = [("usine", ("energie", "commande"), 512), ("quai", ("usine", "port", "camp"), 512), ("jardin", ("jardin",), 512),
            ("rue", ("signalisation", "rue", "poteaux"), 512), ("desert", ("desert",), 512),
            ("epaves", ("epaves",), 512),
            ("mobilier", ("mobilier",), 256), ("vehicules_1", ("vehicules",), 1024, VEHICULES_1), ("vehicules_2", ("vehicules",), 1024, VEHICULES_2), ("vehicules_3", ("vehicules",), 1024, VEHICULES_3), ("accidentee", ("vehicules",), 256, ("voiture_accidentee",)), ("moto", ("moto",), 256),
            ("conteneurs_1", ("conteneurs",), 512, CONTENEURS_1), ("conteneurs_2", ("conteneurs_2",), 512, CONTENEURS_2), ("conteneurs_3", ("conteneurs_3",), 512, CONTENEURS_3)]        # image, programmes, taille
JAVA = ICI.parents[1] / "src/commun/java/fr/heraliz/decors/BlocsRue2.java"


# image : mod dont les blocs existent déjà (ni Java, ni noms) ; ETATS : leurs états de bloc sont réécrits aussi (notre avant est au sud), le modèle entier dans la partie nommée
AILLEURS = {"epaves": "heralisz_utils", "mobilier": "heraliz_decors", "vehicules_1": "heraliz_loot", "vehicules_2": "heraliz_loot", "vehicules_3": "heraliz_loot", "accidentee": "heraliz_decors", "moto": "heraliz_loot", "conteneurs_1": "heraliz_loot", "conteneurs_2": "heraliz_loot", "conteneurs_3": "heraliz_loot"}
DOSSIER = {"heraliz_loot": "ark/"}                                                                              # dossier des modèles remplacés, sous models/block (conteneurs de butin : « conteneurs »)
ETATS = {"banc_parc": (None, 0), "banc_parc_casse": (None, 0), "lampadaire_casse": (None, 0), "lampadaire_tombe": ("pied", 0), "voiture_accidentee": ("r0_g", 180)}     # partie, quart de tour (180 : modèle au nez vers le nord)


def charger(nom):
    """Charge un programme de CE dossier (celui des meubles a des noms voisins)."""
    cle = "rue2_" + nom
    if cle not in sys.modules: d = importlib.util.spec_from_file_location(cle, ICI / f"{nom}.py"); sys.modules[cle] = m = importlib.util.module_from_spec(d); d.loader.exec_module(m)
    return sys.modules[cle]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument("familles", nargs="*"); ap.add_argument("--copie", type=Path); a = ap.parse_args(); B, faits, tous = A.ASSETS, [], []
    for q in ("blockstates", "models/block/rue2", "models/item", "textures/block/rue2"): (B / q).mkdir(parents=True, exist_ok=True)
    M = B / "models/block/rue2"
    for image, programmes, taille, *debuts in FAMILLES:
        if image in AILLEURS and a.familles and image not in a.familles: continue
        avant = set(A.FACES) if not debuts else {n for n in A.FACES if not n.startswith(debuts[0])}
        for q in programmes: charger(q)
        L = [A.FACES[n]() for n in A.FACES if n not in avant and (not debuts or n.startswith(debuts[0]))]
        if image in AILLEURS: ailleurs(image, AILLEURS[image], L, taille, a.copie); continue
        tous += L
        if a.familles and image not in a.familles: continue
        P = A.Planche(image, L, taille).peindre(); t = "heraliz_decors:block/rue2/" + image
        f = B / f"textures/block/rue2/{image}.png"; Image.fromarray(P.img, "RGBA").save(f, optimize=True); faits.append(f); f = M / f"{image}.mtl"; F.ecrire(f, F.MTL.format(t=t)); faits.append(f)
        print(f"[rue2] {image} : {len(L)} objets, image {taille} x {taille} remplie à {P.plein:.0%} (finesse x {P.k:.2f})")
        for m in L:
            F.ecrire(M / f"{m.nom}.obj", m.obj(image).replace("outils/meubles", "outils/rue2")); troue = any((P.img[f.source.y:f.source.y + f.source.ph, f.source.x:f.source.x + f.source.pw, 3] < 128).any() for f in m.faces)
            F.ecrire(M / f"{m.nom}.json", json.dumps({"loader": "forge:obj", "model": f"heraliz_decors:models/block/rue2/{m.nom}.obj", "flip_v": False, "automatic_culling": m.cases[0] == 1, "shade_quads": True, "emissive_ambient": True,
                                                      "ambientocclusion": False, "render_type": "minecraft:cutout_mipped" if troue else "minecraft:solid", "textures": {"particle": F.PARTICULE[m.matiere]}}, indent=1) + "\n")
            n = m.cases[0] * m.cases[1] * m.cases[2]; v = {}
            for c in range(n):
                for fa, y in F.ANGLE.items(): q = {"model": f"heraliz_decors:block/rue2/{m.nom}" if c == 0 else f"heraliz_decors:block/rue2/vide_{m.matiere}"}; q.update({"y": y} if y and c == 0 else {}); v[(f"case={c}," if n > 1 else "") + f"facing={fa}"] = q
            F.ecrire(B / f"blockstates/{m.nom}.json", json.dumps({"variants": v}, indent=1) + "\n"); F.ecrire(B / f"models/item/{m.nom}.json", json.dumps({"parent": f"heraliz_decors:block/rue2/{m.nom}", "display": F.affichage(m)}, indent=1) + "\n")
            faits += [M / f"{m.nom}.obj", M / f"{m.nom}.json", B / f"blockstates/{m.nom}.json", B / f"models/item/{m.nom}.json"]
    for q in sorted({m.matiere for m in tous if m.cases[0] * m.cases[1] * m.cases[2] > 1}): faits.append(M / f"vide_{q}.json"); F.ecrire(faits[-1], json.dumps({"textures": {"particle": F.PARTICULE[q]}, "elements": []}) + "\n")
    java(tous); langues(tous, B)
    if a.copie:
        for f in faits: c = a.copie / f.relative_to(B); c.parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(f, c)
    print("[rue2]", len(tous), "objets,", sum(m.compte() for m in tous), "faces"); return tous


def modele(ns, chemin, planche, m, particule):
    """Fichier de modèle d'un maillage ; percé seulement s'il a des trous."""
    troue = any((planche.img[f.source.y:f.source.y + f.source.ph, f.source.x:f.source.x + f.source.pw, 3] < 128).any() for f in m.faces)
    return {"loader": "forge:obj", "model": f"{ns}:models/block/{chemin}.obj", "flip_v": False, "automatic_culling": False, "shade_quads": True, "emissive_ambient": True, "ambientocclusion": False,
            "render_type": "minecraft:cutout_mipped" if troue else "minecraft:solid", "textures": {"particle": particule}}


def ailleurs(image, ns, L, taille, copie):
    """Blocs déjà en jeu d'un autre mod : on ne refait que leur image et leurs modèles (et leurs versions de loin, « _loin »)."""
    B = A.ASSETS.parent / ns if ns != "heraliz_loot" else ICI.parents[2] / "loot/src/client/resources/assets/heraliz_loot"; M = B / "models/block"; P = A.Planche(image, L, taille).peindre(); t = f"{ns}:block/{image}"; butin = image.startswith("conteneurs"); d_ = "conteneurs" if butin else image
    q = "conteneurs/" if butin else DOSSIER.get(ns, ""); faits = [B / f"textures/block/{image}.png", M / f"{d_}/{image}.mtl"]
    for f in faits: f.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(P.img, "RGBA").save(faits[0], optimize=True); F.ecrire(faits[1], F.MTL.format(t=t))
    for m in L:
        o = M / f"{d_}/{m.nom}.obj"; j = M / f"{q}{m.nom}.json"; F.ecrire(o, m.obj(image).replace("outils/meubles", "outils/rue2")); d = modele(ns, f"{d_}/{m.nom}", P, m, F.PARTICULE[m.matiere])
        if not m.nom.endswith("_loin"): d["display"] = F.affichage(m)
        F.ecrire(j, json.dumps(d, indent=1) + "\n"); faits += [o, j]
        if butin:                                                          # conteneur de butin : quatre sens, plus de maillage fabriqué par le jeu
            e = B / f"blockstates/{m.nom}.json"; i = B / f"models/item/{m.nom}.json"; F.ecrire(e, json.dumps({"variants": {f"facing={fa}": {"model": f"{ns}:block/{q}{m.nom}", **({"y": y} if y else {})} for fa, y in F.ANGLE.items()}}, indent=1) + "\n"); F.ecrire(i, json.dumps({"parent": f"{ns}:block/{q}{m.nom}"}, indent=1) + "\n"); faits += [e, i]
        if m.nom in ETATS:
            e = B / f"blockstates/{m.nom}.json"; v = {}
            for c in json.loads(e.read_text(encoding="utf-8"))["variants"]: p = dict(x.split("=") for x in c.split(",")); y = (F.ANGLE[p["facing"]] + ETATS[m.nom][1]) % 360; v[c] = {"model": f"{ns}:block/{m.nom}", **({"y": y} if y else {})} if p.get("partie") == ETATS[m.nom][0] else {"model": f"{ns}:block/rue2/vide_{m.matiere}"}
            i = B / f"models/item/{m.nom}.json"; F.ecrire(e, json.dumps({"variants": v}, indent=1) + "\n"); F.ecrire(i, json.dumps({"parent": f"{ns}:block/{m.nom}"}, indent=1) + "\n"); faits += [e, i]
    if copie:
        for f in faits: c = copie.parent / ns / f.relative_to(B); c.parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(f, c)
    print(f"[rue2] {image} ({ns}) : {', '.join('%s %d' % (m.nom, m.compte()) for m in L)} faces ; image {taille} x {taille} remplie à {P.plein:.0%} (finesse x {P.k:.2f})")


def langues(L, B):
    """Noms dans les trois langues, rangés après ceux du premier objet de décor (jamais à la fin du fichier : les autres ajouts s'y font)."""
    for k, code in enumerate(("fr_fr", "en_us", "ru_ru")):
        f = B / f"lang/{code}.json"; t = f.read_bytes().decode("utf-8"); nl = "\r\n" if "\r\n" in t else "\n"; d = json.loads(t); ligne = lambda c, v: " " + json.dumps(c, ensure_ascii=False) + ": " + json.dumps(v, ensure_ascii=False) + ","
        l = t.split(nl); ici = 1 + next(i for i, q in enumerate(l) if '"block.heraliz_decors.' in q)
        for m in L:
            c = f"block.heraliz_decors.{m.nom}"
            if c in d: l = [q[:q.index(":")] + ": " + json.dumps(m.noms[k], ensure_ascii=False) + ("," if q.rstrip().endswith(",") else "") if q.strip().startswith(json.dumps(c) + ":") else q for q in l]
            else: l.insert(ici, ligne(c, m.noms[k]))
            ici = 1 + next(i for i, q in enumerate(l) if q.strip().startswith(json.dumps(c) + ":"))
        t = nl.join(l); json.loads(t); f.write_bytes(t.encode("utf-8"))


def java(L):
    """Table des objets dans BlocsRue2.java, entre les deux repères."""
    t = JAVA.read_text(encoding="utf-8"); a, b = "        // <objets>\n", "        // </objets>\n"; nb = lambda v: ("%.2f" % v).rstrip("0").rstrip("."); M = []
    for m in L:
        q = ";".join(",".join(" ".join(nb(v) for v in c) for c in case) for case in F.boites_par_case(m)); M.append('        o("%s", %d, %d, %d, %s, %d, %s, "%s");\n' % (m.nom, *m.cases, m.matiere.upper(), m.lum, "true" if m.traversable else "false", q))
    i, j = t.index(a) + len(a), t.index(b); F.ecrire(JAVA, t[:i] + "".join(M) + t[j:])


if __name__ == "__main__":
    main()
