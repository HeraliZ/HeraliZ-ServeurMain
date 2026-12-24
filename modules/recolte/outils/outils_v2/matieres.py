#!/usr/bin/env python3
"""Matières des outils et des gisements : photos CC0 (domaine public) d'ambientCG, 1024 points, dans <dossier de travail>/matieres/ (hors de Git).
Seules les images des archives sont gardées. Déjà là : rien à faire.

    python matieres.py"""
import io
import os
import urllib.request
import zipfile
from pathlib import Path

DEPOT = Path(__file__).resolve().parents[4]
# matières téléchargées, photos : hors de Git (work/ est ignoré)
TRAVAIL = Path(os.environ.get("OUTILS_RECOLTE_TRAVAIL") or DEPOT / "work" / "outils_recolte").resolve()
MATIERES = ("Wood049", "Metal021", "Rust009", "Fabric030", "Rock022", "Rock050")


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
