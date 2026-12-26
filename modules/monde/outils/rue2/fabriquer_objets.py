#!/usr/bin/env python3
"""Refait les objets d'avant le 23/12 (objets_1.py, objets_2.py...) : une image par lot, maillages, modèles, états de bloc et objets. Identifiants, états,
place et collisions d'origine : rien à changer dans le Java ni sur la carte. Jamais à la main : changer les programmes de ce dossier.

    python modules/monde/outils/rue2/fabriquer_objets.py [objets_1 objets_2...]"""
import json
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import outils_rue2  # noqa: E402,F401
import atelier_meubles as A  # noqa: E402
import fabriquer_meubles as F  # noqa: E402
import fabriquer_rue2 as R  # noqa: E402
from elaguer import elaguer  # noqa: E402

RACINES = {"heraliz_decors": A.ASSETS, "heralisz_utils": A.ASSETS.parent / "heralisz_utils", "heraliz_loot": A.ICI.parents[2] / "loot/src/client/resources/assets/heraliz_loot"}
LOTS = {"objets_1": (1024, None, 1.5), "objets_2": (1024, None, 1.5), "engins": (1024, None), "engins_2": (1024, None), "machines": (1024, None), "bord": (1024, None)}                      # largeur, hauteur (au plus juste), finesse
AILLEURS = {"herisson": "heralisz_utils", "echaf_croix": "heralisz_utils", "vanne": "heralisz_utils", "panneau_radiation": "heralisz_utils", "corde": "heralisz_utils", "seau_corde": "heralisz_utils", "poulie": "heralisz_utils"}                                       # blocs d'un autre mod
F.PARTICULE.update({"charbon": "minecraft:block/coal_block", "pierre": "minecraft:block/dripstone_block", "verre": "minecraft:block/blue_ice"})
VIDE = "heraliz_decors:block/rue2/vide_metal"
COTES = {"north": 0, "east": 90, "south": 180, "west": 270}


def pose(nom): return lambda p: (f"{nom}_{p['pose']}", F.ANGLE[p["facing"]])


def partie(cle, qui, tour=True):
    """Objet de plusieurs cases, dessiné en entier par une seule : celle de devant, à gauche quand on le regarde."""
    return lambda p, nom=None: (None, 0) if p[cle] != qui else (nom, F.ANGLE[p["facing"]] if tour else 0)


# bloc -> règle : états -> (modèle ou None pour une case vide, quart de tour) ; sans règle : un seul modèle, tourné par « facing » s'il existe
ETATS = {"lampe_mineur": pose("lampe_mineur"), "projecteur": pose("projecteur"), "fenetre_volets": lambda p: ("fenetre_volets_" + p["partie"], F.ANGLE[p["facing"]]),
         "cuve_specimen": lambda p: ("cuve_specimen" + ("_cassee" if p["cassee"] == "true" else ""), F.ANGLE[p["facing"]]), "grand_groupe_ventilation": partie("partie", "so", False), "pompe_essence": partie("partie", "bas"), "chenillette": partie("partie", "avant_droite"),
         "chariot_elevateur": partie("partie", "avant_bas"), "tracteur_portuaire": partie("partie", "avant_droite"), "grande_nacelle": partie("partie", "bas_avant_droite"), "rouleau_lavage": partie("partie", "bas"), "tas_charbon": lambda p: ("tas_charbon_" + p["taille"], 0)}
TOURNE = ("tas_charbon",)
ETATS.update({"lit_prison": lambda p: ("lit_prison_" + p["cote"], F.ANGLE[p["facing"]]), "stalactite": lambda p: (f"stalactite_{p['taille']}_{p['pose']}", 0), "cristal_bleu": lambda p: (f"cristal_bleu_{p['taille']}_{p['pose']}", 0)})
GARDE = ("cristaux_mine",)                                                                             # posés sur six faces : états d'avant gardés tels quels, seul le modèle change
BARRIERES = ("balustrade_fer", "barriere_file_attente")                                                          # poteau et côtés, comme une barrière de Minecraft
OBJET = {"balustrade_fer": "balustrade_fer_cote", "barriere_file_attente": "barriere_file_attente_poteau", "lampe_mineur": "lampe_mineur_sol", "projecteur": "projecteur_sol", "fenetre_volets": "fenetre_volets_seule", "tas_charbon": "tas_charbon_moyen", "lit_prison": "lit_prison_gauche", "stalactite": "stalactite_moyen_plafond", "cristal_bleu": "cristal_bleu_grand_sol"}    # modèle montré dans l'inventaire


def verres(m, vitres):
    """Maillage des vitres : toutes lisent l'image commune « vitre », entière."""
    L = [f"# vitres de {m.nom}, écrit par modules/monde/outils/rue2/fabriquer_objets.py", "mtllib vitre.mtl", "o verre"]; vs, F_ = [], []; pz = 1 - m.cases[2]; vt = {}; n = 0
    for f in vitres:
        P, uv = m.coins(f)
        for J in ([0, 3, 2, 1],) + (([0, 1, 2, 3],) if f.double else ()):
            c = []
            for i in J: vs.append("v %.5f %.5f %.5f" % (P[i][0] / 16, P[i][1] / 16, P[i][2] / 16 + pz)); q = "%.5f %.5f" % tuple(uv[i]); c.append("%d/%d" % (len(vs), vt.setdefault(q, len(vt) + 1)))
            F_.append("f " + " ".join(c))
    return "\n".join(L + vs + ["vt " + q for q in vt] + ["usemtl verre"] + F_) + "\n"


def ecrire_modele(nom, m, pl, lot, faits):
    """Maillage (toujours dans heraliz_decors) et son fichier de modèle."""
    ns = AILLEURS.get(nom, "heraliz_decors"); M = A.ASSETS / f"models/block/rue2/{lot}"; o = M / f"{nom}.obj"; vitres = [f for f in m.faces if getattr(f, "verre", False)]; tout = m.faces; m.faces = [f for f in tout if not getattr(f, "verre", False)]
    F.ecrire(o, m.obj(lot).replace("outils/meubles", "outils/rue2")); d = R.modele("heraliz_decors", f"rue2/{lot}/{nom}", pl, m, F.PARTICULE[m.matiere])
    if vitres:                                                            # vitres transparentes : un second maillage, dans la passe transparente du jeu
        v = M / f"{nom}_verre.obj"; F.ecrire(v, verres(m, vitres)); F.ecrire(M / "vitre.mtl", "newmtl verre\nmap_Kd heraliz_decors:block/rue2/vitre\nKa 0 0 0\n"); faits.append(v); base = {k: d.pop(k) for k in ("loader", "model", "flip_v", "automatic_culling", "shade_quads", "emissive_ambient", "render_type")}
        d = {"loader": "forge:composite", "ambientocclusion": False, "textures": d["textures"], "children": {"corps": base, "verre": {**base, "model": f"heraliz_decors:models/block/rue2/{lot}/{nom}_verre.obj", "render_type": "minecraft:translucent"}}}
    m.faces = tout; d.update({"automatic_culling": m.cases == (1, 1, 1)} if not vitres else {}); d["display"] = F.affichage(m); j = RACINES[ns] / f"models/block/{nom}.json"; F.ecrire(j, json.dumps(d, indent=1) + "\n"); faits += [o, j]


def ecrire_bloc(nom, noms):
    """États de bloc et objet d'inventaire ; les états d'avant sont repris un par un."""
    ns = AILLEURS.get(nom, "heraliz_decors"); B = RACINES[ns]; e = B / f"blockstates/{nom}.json"; d = json.loads(e.read_text(encoding="utf-8")); i = B / f"models/item/{nom}.json"
    if nom in BARRIERES:
        c = f"{ns}:block/{nom}_cote"; q = {"multipart": [{"apply": {"model": f"{ns}:block/{nom}_poteau"}}] + [{"when": {k: "true"}, "apply": {"model": c, **({"y": y} if y else {})}} for k, y in COTES.items()]}
    else:
        v = {}
        for k in d["variants"]:
            p = dict(x.split("=") for x in k.split(",") if x); r = ETATS.get(nom); mod, y = (r(p) if r and r.__code__.co_argcount == 1 else r(p, nom)) if r else (nom, F.ANGLE[p["facing"]] if "facing" in p else 0)
            v[k] = {"model": VIDE if mod is None else f"{ns}:block/{mod}", **({"y": y} if y and mod else {})}
            if isinstance(d["variants"][k], list) and nom in TOURNE: v[k] = [{**v[k], **({"y": q} if q else {})} for q in (0, 90, 180, 270)]                # tiré au hasard dans les quatre sens, comme avant
        q = {"variants": v}
    F.ecrire(e, json.dumps(q, indent=1) + "\n"); F.ecrire(i, json.dumps({"parent": f"{ns}:block/{OBJET.get(nom, nom)}"}, indent=1) + "\n")


def lot(nom_lot, taille):
    R.charger(nom_lot); L = [m() for m in A.FACES.values() if any(getattr(c.cell_contents, "__module__", "") == "rue2_" + nom_lot for c in m.__closure__)]      # seulement ceux de ce programme (il peut en lire d'autres)
    finesse = taille[2] if len(taille) > 2 else 1
    for m in L:
        if getattr(m, "elague", None): elaguer(m, **m.elague)
        m.D *= finesse
        for f in m.faces: f.D = f.D * finesse if f.D else None
    pl = R.planche(nom_lot, L, taille[:2]); faits = []; t = A.ASSETS / f"textures/block/rue2/{nom_lot}.png"
    Image.fromarray(pl.img, "RGBA").save(t, optimize=True); F.ecrire(A.ASSETS / f"models/block/rue2/{nom_lot}/{nom_lot}.mtl", F.MTL.format(t=f"heraliz_decors:block/rue2/{nom_lot}"))
    if any(getattr(f, "verre", False) for m in L for f in m.faces): Image.fromarray(R.charger("photos").image_vitre(), "RGBA").save(A.ASSETS / "textures/block/rue2/vitre.png", optimize=True)
    for m in L: ecrire_modele(m.nom, m, pl, nom_lot, faits)
    noms = {m.nom for m in L}; blocs = {n for n in noms if (RACINES[AILLEURS.get(n, "heraliz_decors")] / f"blockstates/{n}.json").exists()} | {b for b in list(BARRIERES) + ["lampe_mineur", "projecteur", "fenetre_volets", "tas_charbon", "lit_prison", "stalactite", "cristal_bleu"] if any(n.startswith(b + "_") for n in noms)}
    for b in sorted(blocs - set(GARDE)): ecrire_bloc(b, noms)
    print(f"[objets] {nom_lot} : {len(L)} modèles, {len(blocs)} blocs, {sum(m.compte() for m in L)} faces, image {pl.taille[0]} x {pl.taille[1]} remplie à {pl.plein:.0%} (finesse x {pl.k:.2f})"); print("   ", ", ".join(f"{m.nom} {m.compte()}" for m in L)); return L


def main():
    for n, t in LOTS.items():
        if len(sys.argv) < 2 or n in sys.argv[1:]: lot(n, t)


if __name__ == "__main__":
    main()
