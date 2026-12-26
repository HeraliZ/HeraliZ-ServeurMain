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
    "gravier": ([(M + "gravel", 1, 0), (V + "gravel_2", 1, 0), (V + "gravel_3", 1, 0), (V + "gravel_4", 1, 0)], 0, "Couche de gravier", "Gravel layer", "Слой гравия"),
    "terre": ([(M + "coarse_dirt", 1, 0), (V + "coarse_dirt_2", 1, 0), (V + "coarse_dirt_3", 1, 0), (V + "coarse_dirt_4", 1, 0)], 0, "Couche de terre", "Dirt layer", "Слой земли"),
    "pave": ([(M + "cobblestone", 1, 0), (V + "cobblestone_2", 1, 0), (V + "cobblestone_3", 1, 0)], 0, "Couche de pavés", "Cobblestone layer", "Слой брусчатки"),
    "paves_medina": ([("heraliz_decors:block/paves_medina", 1, 0)], 0, "Couche de pavés de la médina", "Medina paving layer", "Слой брусчатки медины"),
    "dallage_sable": ([("heraliz_decors:block/dallage_sable", 1, 0)], 0, "Couche de dallage de sable", "Sandstone flagstone layer", "Слой песчаных плит"),
    "beton": ([("heraliz_decors:block/beton_banche", 1, 0)], 0, "Couche de béton", "Concrete layer", "Слой бетона"),
    "herbe": (tourne([(M + "grass_block_top", 1), (SOL + "herbe_2", 1)]), 1, "Couche d'herbe", "Grass layer", "Слой травы"),
    "sable": ([(SOL + "sable_1", 1, 0), (SOL + "sable_2", 1, 0), (SOL + "sable_3", 1, 0)], 0, "Couche de sable", "Sand layer", "Слой песка"),
    "sable_tasse": (tourne([("heraliz_decors:block/sable_tasse", 1), (V + "sable_tasse_2", 1), (V + "sable_tasse_3", 1)]), 0, "Couche de sable tassé", "Packed sand layer", "Слой утрамбованного песка"),
    "roche": ([(M + "stone", 1, 0)], 0, "Couche de roche", "Rock layer", "Слой камня"),
    "litiere": (tourne([(D + "litiere", 1), (D + "litiere_2", 1), (D + "litiere_3", 1)]), 0, "Couche de feuilles mortes", "Leaf litter layer", "Слой лесной подстилки"),
    "neige": (tourne([(M + "snow", 1)]), 0, "Couche de neige", "Snow layer", "Слой снега"),
    "mousse": (tourne([(D + "mousse_sol", 1), (D + "mousse_sol_2", 1), (D + "mousse_sol_3", 1)]), 0, "Couche de mousse", "Moss layer", "Слой мха"),
}


# plante posée sur une couche : (textures, teinte du biome) ; images déjà dans le jeu
PLANTES = {"herbe": (["grass", "grass2", "grass3", "grass4"], 1), "fougere": (["fern"], 1), "fleur_jaune": (["dandelion"], 0), "fleur_blanche": (["oxeye_daisy"], 0)}
TOUFFE = ("Couche de sol avec une plante", "Ground layer with a plant", "Слой почвы с растением")


def ecrire(f, o):
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(o, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")


def croix(y, teinte, cx=8.0, cz=8.0):
    """Deux plans croisés, comme l'herbe de Minecraft, le pied à la hauteur y."""
    face = lambda: dict(uv=[0, 0, 16, 16], texture="#cross", **({"tintindex": 0} if teinte else {}))  # noqa: E731
    t = {"origin": [cx, 8, cz], "axis": "y", "angle": 45, "rescale": True}
    return [{"from": [cx - 7.2, y, cz], "to": [cx + 7.2, y + 16, cz], "shade": False, "rotation": t, "faces": {"north": face(), "south": face()}},
            {"from": [cx, y, cz - 7.2], "to": [cx, y + 16, cz + 7.2], "shade": False, "rotation": t, "faces": {"west": face(), "east": face()}}]


def touffes():
    """couche_touffe[niveau, sol, plante] : la couche d'herbe ou de feuilles mortes au même niveau, et une plante dessus ; deux plans, aucune image."""
    parts, X = [], "heraliz_decors:block/couche/"
    tete = {"parent": "minecraft:block/block", "ambientocclusion": False, "render_type": "minecraft:cutout_mipped"}
    for n in range(1, 9):
        for s in ("herbe", "litiere"):
            l = json.loads((A / ("blockstates/couche_%s.json" % s)).read_text(encoding="utf-8"))["variants"]["niveau=%d" % n]
            parts.append({"when": {"niveau": str(n), "sol": s}, "apply": l})
        for teinte in (0, 1):
            ecrire(A / ("models/block/couche/gabarit_plante_%s%d.json" % ("teinte_" if teinte else "", n)),
                   {**tete, "textures": {"particle": "#cross"}, "elements": croix(2 * n, teinte, *((7.0, 9.0) if teinte else (8.0, 8.0)))})
        for p, (images, teinte) in PLANTES.items():
            l = []
            for k, t in enumerate(images):
                m = "plante_%s_%d%s" % (p, n, "" if k == 0 else "_%d" % (k + 1))
                ecrire(A / ("models/block/couche/%s.json" % m), {"parent": X + "gabarit_plante_%s%d" % ("teinte_" if teinte else "", n), "textures": {"cross": M + t}})
                l += [dict(model=X + m, **({"y": y} if y else {})) for y in (0, 90, 180, 270)]           # décalée du centre : quatre places possibles
            parts.append({"when": {"niveau": str(n), "plante": p}, "apply": l})
    ecrire(A / "blockstates/couche_touffe.json", {"multipart": parts})
    f = lambda uv: dict(uv=uv, texture="#t", tintindex=0)  # noqa: E731
    boite = {"from": [0, 0, 0], "to": [16, 4, 16], "faces": {"up": f([0, 0, 16, 16]), "down": f([0, 0, 16, 16]), **{c: f([0, 12, 16, 16]) for c in ("north", "south", "west", "east")}}}
    ecrire(A / "models/item/couche_touffe.json", {**tete, "textures": {"particle": "#t", "t": M + "grass_block_top", "cross": M + "grass"}, "elements": [boite] + croix(4, 1)})


def main():
    for teinte in (0, 1):                                            # gabarits : une boîte par hauteur
        for n in range(1, 9):
            h = 2 * n
            face = lambda uv, **k: dict(uv=uv, texture="#t", **k, **({"tintindex": 0} if teinte else {}))  # noqa: E731
            f = {"down": face([0, 0, 16, 16], cullface="down"), "up": face([0, 0, 16, 16], **({"cullface": "up"} if n == 8 else {}))}
            f.update({c: face([0, 16 - h, 16, 16], cullface=c) for c in ("north", "south", "west", "east")})
            ecrire(A / ("models/block/couche/gabarit_%s%d.json" % ("teinte_" if teinte else "", n)),
                   {"parent": "minecraft:block/block", "ambientocclusion": False, "textures": {"particle": "#t"},          # lumière simple : lissée, elle trace chaque marche en noir
                    "elements": [{"from": [0, 0, 0], "to": [16, h, 16], "shade": False, "faces": f}]})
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
    touffes()
    textes = {**{n: c[2:] for n, c in COUCHES.items()}, "touffe": TOUFFE}
    for langue, i in (("fr_fr", 0), ("en_us", 1), ("ru_ru", 2)):
        f = A / ("lang/%s.json" % langue)
        s = f.read_bytes().decode("utf-8")
        o = json.loads(s)
        manque = [(("block.heraliz_decors.couche_" + n), c[i]) for n, c in textes.items() if o.get("block.heraliz_decors.couche_" + n) != c[i]]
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
