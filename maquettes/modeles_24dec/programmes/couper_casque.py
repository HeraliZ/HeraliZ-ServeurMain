"""Coupe le casque de la Vipère (fichier de l'autre relecteur, lu seulement) en deux pièces : head (coque, écouteurs, micro, sangles des tempes) et face (chèche, yeux, mentonnière)."""
import json
from pathlib import Path

SRC = Path("TRAVAIL/armures/sortie5")
OUT = Path("TRAVAIL/modeles/armures/casque_coupe")


def couper():
    f = SRC / "armor/vipere_b/face.json"
    if f.exists():                                                             # sa propre découpe est prête : on prend la sienne
        return SRC, "vipere_b"
    d = json.loads((SRC / "armor/vipere_b/head.json").read_text())
    F = d["faces"]["head"]
    visage = set(range(119, 185)) | {189, 194, 195, 196, 197, 198}
    for nom, garde in (("head", lambda i: i not in visage), ("face", lambda i: i in visage)):
        g = dict(d, faces={"head": [q for i, q in enumerate(F) if garde(i)]})
        if nom == "face":
            g.pop("hide_hat", None)
        o = OUT / f"armor/vipere_b/{nom}.json"
        o.parent.mkdir(parents=True, exist_ok=True)
        o.write_text(json.dumps(g))
    i = OUT / "textures/models/armor/vipere_b_casque.png"
    i.parent.mkdir(parents=True, exist_ok=True)
    i.write_bytes((SRC / "textures/models/armor/vipere_b_casque.png").read_bytes())
    return OUT, "vipere_b"


if __name__ == "__main__":
    print(couper())
