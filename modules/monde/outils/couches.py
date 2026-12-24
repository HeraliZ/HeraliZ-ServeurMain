#!/usr/bin/env python3
"""Couches de sol (BlocsCouches.java, heraliz_decors) : écrit les états, les modèles de bloc et d'objet et les textes fr / en / ru.

    python modules/monde/outils/couches.py            (réécrit tout ; à relancer après un changement de la liste)

Aucune image : chaque couche reprend les textures du bloc plein qu'elle prolonge, avec les mêmes variantes et les mêmes poids que le pack
heraliz_terrain, pour que la route ou l'herbe ne change pas d'aspect d'une hauteur à l'autre. Les côtés sont dessinés à la même clarté que le
dessus (« shade » faux) : une pente se lit comme une pente, pas comme un escalier.
"""
import json
from pathlib import Path

A = Path(__file__).resolve().parents[1] / "src/client/resources/assets/heraliz_decors"
V, SOL = "heralisz_utils:block/ville/", "heralisz_utils:block/sol/"
M = "minecraft:block/"
D = "heraliz_decors:block/construction/"                              # images de blocs_construction.py


def tourne(l):
    """Les quatre sens de rotation de chaque texture."""
    return [(t, p, y) for t, p in l for y in (0, 90, 180, 270)]


# nom : (variantes [(texture, poids, rotation)], teinte du biome, français, anglais, russe)
COUCHES = {
    "asphalte": (tourne([(M + "black_wool", 6), (V + "black_wool_2", 5), (V + "black_wool_3", 2), (V + "black_wool_4", 1), (V + "black_wool_5", 1)]), 0,
                 "Couche d'asphalte", "Asphalt layer", "Слой асфальта"),
    "asphalte_use": (tourne([(M + "green_wool", 5), (V + "green_wool_2", 4), (V + "green_wool_3", 2), (V + "green_wool_4", 1), (V + "green_wool_5", 1)]), 0,
                     "Couche d'asphalte usé", "Worn asphalt layer", "Слой старого асфальта"),
    "trottoir": ([(M + "smooth_stone", 5, 0), (V + "smooth_stone_2", 4, 0), (V + "smooth_stone_3", 3, 0), (V + "smooth_stone_4", 1, 0), (V + "smooth_stone_5", 2, 0)], 0,
                 "Couche de trottoir", "Pavement layer", "Слой тротуара"),
    "bordure": ([(M + "light_gray_concrete", 1, 0)], 0, "Bordure de trottoir", "Kerb layer", "Бордюр"),
    "gravier": (tourne([(M + "gravel", 1)]), 0, "Couche de gravier", "Gravel layer", "Слой гравия"),
    "terre": (tourne([(M + "coarse_dirt", 1)]), 0, "Couche de terre", "Dirt layer", "Слой земли"),
    "pave": ([(M + "cobblestone", 1, 0), (V + "cobblestone_2", 1, 0), (V + "cobblestone_3", 1, 0)], 0, "Couche de pavés", "Cobblestone layer", "Слой брусчатки"),
    "beton": ([("heraliz_decors:block/beton_banche", 1, 0)], 0, "Couche de béton", "Concrete layer", "Слой бетона"),
    "herbe": (tourne([(M + "grass_block_top", 1), (SOL + "herbe_2", 1)]), 1, "Couche d'herbe", "Grass layer", "Слой травы"),
    "sable": ([(SOL + "sable_1", 1, 0), (SOL + "sable_2", 1, 0), (SOL + "sable_3", 1, 0)], 0, "Couche de sable", "Sand layer", "Слой песка"),
    "sable_tasse": ([("heraliz_decors:block/sable_tasse", 1, 0)], 0, "Couche de sable tassé", "Packed sand layer", "Слой утрамбованного песка"),
    "roche": ([(M + "stone", 1, 0)], 0, "Couche de roche", "Rock layer", "Слой камня"),
    "litiere": (tourne([(D + "litiere", 1), (D + "litiere_2", 1), (D + "litiere_3", 1)]), 0, "Couche de feuilles mortes", "Leaf litter layer", "Слой лесной подстилки"),
    "mousse": (tourne([(D + "mousse_sol", 1), (D + "mousse_sol_2", 1), (D + "mousse_sol_3", 1)]), 0, "Couche de mousse", "Moss layer", "Слой мха"),
}


def ecrire(f, o):
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(o, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")


def main():
    for teinte in (0, 1):                                            # gabarits : une boîte par hauteur
        for n in range(1, 9):
            h = 2 * n
            face = lambda uv, **k: dict(uv=uv, texture="#t", **k, **({"tintindex": 0} if teinte else {}))  # noqa: E731
            f = {"down": face([0, 0, 16, 16], cullface="down"), "up": face([0, 0, 16, 16], **({"cullface": "up"} if n == 8 else {}))}
            f.update({c: face([0, 16 - h, 16, 16], cullface=c) for c in ("north", "south", "west", "east")})
            ecrire(A / ("models/block/couche/gabarit_%s%d.json" % ("teinte_" if teinte else "", n)),
                   {"parent": "minecraft:block/block", "textures": {"particle": "#t"}, "elements": [{"from": [0, 0, 0], "to": [16, h, 16], "shade": False, "faces": f}]})
    faits = 0
    for nom, (var, teinte, fr, en, ru) in COUCHES.items():
        textures = list(dict.fromkeys(t for t, _, _ in var))
        etats = {}
        for n in range(1, 9):
            for k, t in enumerate(textures):
                ecrire(A / ("models/block/couche/%s_%d%s.json" % (nom, n, "" if k == 0 else "_%d" % (k + 1))),
                       {"parent": "heraliz_decors:block/couche/gabarit_%s%d" % ("teinte_" if teinte else "", n), "textures": {"t": t}})
                faits += 1
            l = []
            for t, poids, y in var:
                k = textures.index(t)
                l.append(dict(model="heraliz_decors:block/couche/%s_%d%s" % (nom, n, "" if k == 0 else "_%d" % (k + 1)), **({"y": y} if y else {}),
                              **({"weight": poids} if len(var) > 1 and poids != 1 else {})))
            etats["niveau=%d" % n] = l if len(l) > 1 else l[0]
        ecrire(A / ("blockstates/couche_%s.json" % nom), {"variants": etats})
        ecrire(A / ("models/item/couche_%s.json" % nom), {"parent": "heraliz_decors:block/couche/%s_2" % nom})
    for langue, i in (("fr_fr", 2), ("en_us", 3), ("ru_ru", 4)):
        f = A / ("lang/%s.json" % langue)
        s = f.read_bytes().decode("utf-8")
        o = json.loads(s)
        manque = [(("block.heraliz_decors.couche_" + n), c[i]) for n, c in COUCHES.items() if o.get("block.heraliz_decors.couche_" + n) != c[i]]
        if any(k in o for k, _ in manque):
            raise SystemExit("texte changé à la main dans %s : corriger ici d'abord" % f.name)
        if manque:
            fin = s.rstrip()
            assert fin.endswith("}")
            corps = fin[:-1].rstrip()
            nl = "\r\n" if "\r\n" in s else "\n"
            f.write_bytes((corps + "," + nl + ("," + nl).join(' "%s": %s' % (k, json.dumps(v, ensure_ascii=False)) for k, v in manque) + nl + "}" + s[len(fin):]).encode("utf-8"))
    print("[couches] %d couches, %d modèles, 16 gabarits, 0 image" % (len(COUCHES), faits))


if __name__ == "__main__":
    main()
