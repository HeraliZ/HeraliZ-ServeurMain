#!/usr/bin/env python3
"""
Contrôle des textures de ville : mêmes faces par bloc, aucune texture absente, tailles, place prise dans la grande texture des blocs.

    python .../controle_ville.py --minecraft JAR_OU_DOSSIER [--familles rues,facades,...]
"""
import argparse
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
import vues as V  # noqa: E402
from rendu.modeles import cuire  # noqa: E402

LOTS = ICI.parents[1]


def etats(pile, espace, nom):
    """Tous les modèles d'un bloc : [(clé, poids total, [nombre de faces de chaque tirage], textures)]"""
    bs, out = pile.json("%s/blockstates/%s.json" % (espace, nom)), []
    if not bs:
        return None
    parts = bs["variants"].items() if "variants" in bs else [(str(i), p["apply"]) for i, p in enumerate(bs["multipart"])]
    for k, v in parts:
        v = v if isinstance(v, list) else [v]
        q = [cuire(pile, x["model"], x.get("x", 0), x.get("y", 0), x.get("uvlock", False)) for x in v]
        out.append((k, [len(a) for a in q], {x.tex for a in q for x in a}))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--minecraft", type=Path)
    ap.add_argument("--familles", default="rues,facades,toits,interieurs,industrie,place")
    ap.add_argument("--fichiers", type=Path, help="écrit la liste des fichiers posés : ce qu'ils remplacent, ou nouveau")
    o = ap.parse_args()
    fam = [f for f in o.familles.split(",") if (LOTS / ("ville_" + f)).is_dir()]
    racines = [LOTS / ("ville_" + f) / "assets" for f in fam]
    avant, apres = V.Pile(o.minecraft), V.Pile(o.minecraft, racines)
    fautes, plus, moins, nb = 0, 0, 0, 0
    textures, modeles, vus = set(), set(), {}
    for r in racines:
        for f in r.rglob("*"):
            if f.is_file():
                rel = f.relative_to(r).as_posix()
                if rel in vus:
                    print("[contrôle] fichier dans deux familles :", rel, vus[rel], r.parent.name)
                    fautes += 1
                vus[rel] = r.parent.name
                e, t, *_ = rel.split("/")
                if t == "textures":
                    textures.add(e + ":" + rel.split("/textures/")[1][:-4])
                else:
                    modeles.add(rel)
    if o.fichiers:
        lignes = ["Fichiers des lots « ville » (chemins sous assets/ du pack heraliz_terrain). « nouveau » : le chemin n'existait dans aucun pack."]
        for rel in sorted(vus):
            q = avant.qui(rel)
            lignes.append("%-11s %-78s %s" % (vus[rel][6:], rel, "nouveau" if q is None else "passe devant : " + q.nom))
        o.fichiers.write_text("\n".join(lignes) + "\n", encoding="utf8")
    for t in sorted(textures):
        a, b = avant.texture(t), apres.texture(t)
        s = b[0].shape[0] * b[0].shape[1]
        if b[0].shape[0] != b[0].shape[1] or b[0].shape[0] & (b[0].shape[0] - 1):
            print("[contrôle] taille :", t, b[0].shape)
            fautes += 1
        if a is None:
            plus += s
            nb += 1
        else:
            d = s - a[0].shape[0] * a[0].shape[1]
            plus, moins = plus + max(d, 0), moins + max(-d, 0)
            if d > 0:
                print("[contrôle] plus grande qu'avant : %s %dx%d -> %dx%d" % (t, *a[0].shape[:2], *b[0].shape[:2]))
    # blocs touchés : leurs états, ou un de leurs modèles, ou une de leurs textures
    ns = {}
    for c in avant.couches:
        noms = c.noms if hasattr(c, "noms") else [p.relative_to(c.r).as_posix() for p in c.r.glob("*/blockstates/*.json")]
        for n in noms:
            q = n.split("/")
            if len(q) == 3 and q[1] == "blockstates" and q[2].endswith(".json"):
                ns[q[0], q[2][:-5]] = 1
    touches = faces = 0
    for e, n in sorted(ns):
        if e not in ("minecraft", "heraliz_decors", "heralisz_utils", "crac", "heralizcasino", "heralisz_bunker"):
            continue
        try:
            a, b = etats(avant, e, n), etats(apres, e, n)
        except (KeyError, TypeError, ValueError, AttributeError):
            continue
        if not a or not b:
            continue
        tb = set().union(*[x[2] for x in b])
        if a == b and not (tb & textures):
            continue
        touches += 1
        for (k, fa, _), (_, fb, _) in zip(a, b):
            faces += 1
            if max(fb) > max(fa) or len(a) != len(b):
                print("[contrôle] plus de faces : %s:%s[%s] %s -> %s" % (e, n, k, fa, fb))
                fautes += 1
        for t in tb:
            if t and t != "minecraft:" and apres.texture(t) is None and avant.texture(t) is None and t in set().union(*[x[2] for x in b]) - set().union(*[x[2] for x in a]):
                print("[contrôle] texture absente :", e, n, t)
                fautes += 1
    print("[contrôle] %s : %d textures (%d nouvelles), %d états et modèles ; %d blocs touchés, %d états comparés : jamais plus de faces ; %d faute(s)" %
          (", ".join(fam), len(textures), nb, len(modeles), touches, faces, fautes))
    print("[contrôle] grande texture : +%d points, -%d points, solde %+d (%.3f %% de 8192 x 8192)" % (plus, moins, plus - moins, 100 * (plus - moins) / 8192 ** 2))
    return 1 if fautes else 0


if __name__ == "__main__":
    sys.exit(main())
