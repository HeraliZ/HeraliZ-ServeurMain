#!/usr/bin/env python3
"""Refait les six familles de sacs dans toutes leurs couleurs (24/12) : image portée, masque des skins, icône, maillage et modèle, puis les
pose dans le module.

    python modules/sacs/outils/sacs_poser.py                         tout (une demi-minute par famille)
    python modules/sacs/outils/sacs_poser.py hiking sniper           seulement ces familles

Il faut numpy, Pillow et moderngl. Une nouvelle couleur : l'ajouter à UNIES ou CAMOS de sacs_modeles.py et à la liste de sa famille ici ;
l'objet, les noms et les réglages viennent de sacs_couleurs.py."""
import io
import json
import sys
import time

import sacs_modeles as sacs
import atelier as AT
from vue import *

UNI = ["black", "red", "blue", "green", "orange", "pink", "yellow", "white", "snow"]
FAMILLES = {
    "hiking": dict(f="randonnee", obj="tgr_hiking", v=[(c, f"backpack_hiking_{c}", f"tgr_hiking_{c}") for c in UNI + ["multicam", "urban"]], ang=(24, 14)),
    "tactical": dict(f="tactique", obj="tgr_tactical", v=[(c, f"backpack_tactical_{c}", f"tgr_tactical_{c}") for c in UNI], ang=(24, 14)),
    "sports": dict(f="bandouliere", obj="tgr_sports_bag", v=[(c, "backpack_sports_bag" + ("" if c == "black" else "_" + c), "tgr_sports_bag" + ("" if c == "black" else "_" + c)) for c in UNI], ang=(-14, 14)),
    "military": dict(f="sport_militaire", obj="military_sport_bag", v=[(c, f"backpack_military_sport_bag_{c}", f"backpack_military_sport_bag_{c}") for c in UNI], ang=(-18, 12)),
    "sniper": dict(f="etui", obj="sniper_case", v=[(c, f"backpack_sniper_case_{c}", f"sniper_case_{c}") for c in UNI], ang=(-26, 8)),
    "mountain": dict(f="montagne", obj="mountain_military_camo", v=[(c, f"backpack_mountain_military_camo_{i + 1}", f"arkaniaz.backpack_mountain_military_camo_{i + 1}") for i, c in enumerate(("foret", "desert", "rouge", "alpin"))], ang=(24, 12)),
}


def ecrire(p, b):
    """Garde les fins de ligne du fichier remplacé."""
    if isinstance(b, str):
        b = b.encode("utf-8")
        if p.exists() and b"\r\n" in p.read_bytes(): b = b.replace(b"\n", b"\r\n")
    p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(b)


def icone(v, Q, im, ang, T=64):
    P = np.concatenate([q[0] for q in Q]); lo, hi = P.min(0), P.max(0)
    v.taille(768, 768, 1); a = scene(v, [(Q, im)], ang[0], ang[1], (lo + hi) / 2, np.linalg.norm(hi - lo) / 2)
    a = a.crop(a.getbbox()); k = (T - 2) / max(a.size); a = a.resize((max(1, round(a.size[0] * k)), max(1, round(a.size[1] * k))), Image.LANCZOS)
    f = Image.new("RGBA", (T, T), (0, 0, 0, 0)); f.paste(a, ((T - a.size[0]) // 2, (T - a.size[1]) // 2)); x = np.asarray(f, float) / 255
    m = (x[..., :3] @ np.array([0.3, 0.59, 0.11]))[x[..., 3] > 0.6].mean()          # les sacs noirs restent lisibles sur une case sombre
    c = np.clip(x[..., :3] * np.clip(0.40 / m, 1.10, 1.85), 0, 1) ** np.clip(0.72 + m, 0.82, 1.0); c = np.clip(c + 0.35 * (c - AT.flou(c, 1)) * (x[..., 3:] > 0.9), 0, 1)
    return Image.fromarray((np.concatenate([c, (x[..., 3:] > 0.5).astype(float)], 2) * 255 + 0.5).astype(np.uint8), "RGBA")


if __name__ == "__main__":
    v = AT.vue_commune()
    for fam in sys.argv[1:] or FAMILLES:
        F = FAMILLES[fam]; t = time.time(); o = getattr(sacs, F["f"])(); Q = None
        for c, ident, tex in F["v"]:
            im, ma = o.image(c)
            if Q is None:
                Q = o.quads(); ecrire(SACS / f"models/obj/{F['obj']}.obj", o.obj())
            for chemin, i in ((SACS / f"textures/backpack/{tex}.png", Image.fromarray(im, "RGBA")), (SACS / f"camo_masks/backpack/{tex}.png", Image.fromarray(ma, "L")), (SACS / f"textures/item/{ident}.png", icone(v, Q if fam == "sports" else o.quads(False), im, F["ang"]))):
                b = io.BytesIO(); i.save(b, "PNG", optimize=True); ecrire(chemin, b.getvalue())
            j = {"credit": "Sac refait le 24/12 (modules/sacs/outils/sacs_modeles.py)", "loader": "forge:obj", "model": f"backpacked:models/obj/{F['obj']}.obj", "flip_v": False, "automatic_culling": False,
                 "emissive_ambient": False, "shade_quads": True, "textures": {"texture": f"backpacked:backpack/{tex}", "particle": f"backpacked:backpack/{tex}"}}
            fin = lambda p: "\n" if p.exists() and p.read_bytes().endswith(b"\n") else ""
            p = SACS / f"models/backpacked/{ident}.json"; ecrire(p, json.dumps(j, ensure_ascii=False, indent=1) + fin(p))
            p = SACS / f"models/backpacked/{ident}_straps.json"
            if json.loads(p.read_text(encoding="utf-8")).get("elements"):       # bretelles comprises dans le maillage : plus de pièce à part
                ecrire(p, json.dumps({"textures": {"particle": f"backpacked:backpack/{tex}"}, "elements": []}, ensure_ascii=False, indent=1) + fin(p))
        print(fam, len(F["v"]), "couleurs, faces", len(o.faces), "densité", round(o.D * o._k, 1), "%.0f s" % (time.time() - t), flush=True)
