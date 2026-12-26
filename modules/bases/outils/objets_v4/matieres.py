#!/usr/bin/env python3
"""
Télécharge les matières des objets v4 : photos CC0 (domaine public) d'ambientCG, 1024 points, dans <dossier de travail>/matieres/.
Seules les images des archives sont gardées. Déjà là : rien à faire.

    python matieres.py
"""
import io
import urllib.request
import zipfile

from base import TRAVAIL

MATIERES = ("Ice003", "Ice004", "Metal008", "Metal021", "Metal022", "Metal041B", "Metal041C", "PaintedMetal004", "PaintedWood009A", "PaintedWood009B",
            "PaintedWood009C", "Plastic012A", "Rust009", "Scratches003", "Wood049", "Wood060", "Wood062")


def telecharger(nom):
    d = TRAVAIL / "matieres" / nom
    if d.is_dir() and any(d.glob("*.jpg")):
        return False
    r = urllib.request.Request(f"https://ambientcg.com/get?file={nom}_1K-JPG.zip", headers={"User-Agent": "texture-tool/1.0"})
    with urllib.request.urlopen(r, timeout=120) as f:
        z = zipfile.ZipFile(io.BytesIO(f.read()))
    d.mkdir(parents=True, exist_ok=True)
    for n in z.namelist():
        if n.lower().endswith(".jpg") and "/" not in n and "\\" not in n and ".." not in n:
            (d / n).write_bytes(z.read(n))
    return True


def main():
    for nom in MATIERES:
        print(f"[matieres] {nom} : {'téléchargée' if telecharger(nom) else 'déjà là'}", flush=True)


if __name__ == "__main__":
    main()
