"""Images des écrans des terrains (assets/crac/textures/gui/terrains) : pictogrammes des maisons, clôtures et bâtiments
(maquettes/bases_1jan/outils/ecrans_v3.py, en attendant les modèles 3D), et vues des meubles, fusibles et décodeurs (modeles.py).
À relancer après une retouche des maquettes, avec Chrome (HZ_CHROME) :
    python modules/bases/outils/terrains/images_ecrans.py"""
import os
import subprocess
import sys
import tempfile
from pathlib import Path

RACINE = Path(__file__).resolve().parents[4]
SORTIE = RACINE / "modules/bases/src/client/resources/assets/crac/textures/gui/terrains"
TMP = Path(tempfile.mkdtemp(prefix="images_ecrans_"))
os.environ.setdefault("HZ_ECRANS", str(TMP / "vues"))
os.chdir(TMP)   # les outils des maquettes rangent leur cache dans le dossier courant
sys.path.insert(0, str(RACINE / "maquettes/bases_1jan/outils"))
import ecrans as E  # noqa: E402
import ecrans_v3 as V  # noqa: E402
from PIL import Image  # noqa: E402

C = 256
POTEAUX = '<path d="M2 80h96"/>'
DESSINS = {
    "maison_1": V.DESSINS["caravane"], "maison_2": V.DESSINS["maison"], "maison_3": V.DESSINS["villa"],
    "contour_grillage": V.DESSINS["cloture"],
    "contour_bois": "".join('<path d="M%d 80V30l6-7 6 7v50z" fill="#e8c36a33"/>' % x for x in (8, 23, 38, 53, 68, 83)) + '<path d="M4 42h92M4 66h92" stroke="#e8c36a"/>' + POTEAUX,
    "contour_tole": '<path d="M6 80V26h88v54z" fill="#dfe3ea22"/>' + "".join('<path d="M%d 30v46" stroke="#8b93a1" stroke-width="2.4"/>' % x for x in range(14, 92, 8)) + POTEAUX,
    "contour_beton": '<path d="M6 80V34h88v46z" fill="#dfe3ea44"/><path d="M6 57h88M36 34v46M64 34v46"/><path d="M6 34V22M50 34V22M94 34V22M6 25q11 6 22 0t22 0 22 0 22 0" stroke="#8b93a1" stroke-width="2"/>' + POTEAUX,
    "garage": V.DESSINS["garage"], "entrepot": V.DESSINS["entrepot"], "atelier": V.DESSINS["atelier"], "fonderie": V.DESSINS["fonderie"],
    "defense": V.DESSINS["bouclier"], "defense_grillee": V.DESSINS["bouclier"].replace("#5fd08a", "#e8b34a"), "fleche": V.DESSINS["fleche"].replace("/>", ' stroke="#e8c36a"/>'),
    "etabli": '<path d="M6 42h88v9H6z" fill="#e8c36a33" stroke="#e8c36a"/><path d="M14 51v31M86 51v31M14 68h72"/><path d="M24 42V32h34l6 4h18v6" fill="#dfe3ea22"/><path d="M2 82h96"/>',
    "alarme_1": '<path d="M26 74V50a24 24 0 0 1 48 0v24z" fill="#ff6b6b33" stroke="#ff6b6b"/><path d="M18 74h64v9H18z" fill="#dfe3ea22"/><path d="M50 16V8M22 26l-6-6M78 26l6-6M50 50v12"/>',
    "alarme_2": '<circle cx="50" cy="32" r="15" fill="#e8c36a33" stroke="#e8c36a"/><path d="M22 84q0-30 28-30t28 30z" fill="#dfe3ea22"/><path d="M38 14l6 5 6-9 6 9 6-5" stroke="#e8c36a"/>',
    "alarme_3": '<circle cx="50" cy="32" r="13" fill="#dfe3ea22"/><circle cx="22" cy="40" r="10" fill="#dfe3ea22"/><circle cx="78" cy="40" r="10" fill="#dfe3ea22"/><path d="M28 84q0-28 22-28t22 28zM4 80q0-22 18-22 5 0 9 2M96 80q0-22-18-22-5 0-9 2" fill="#dfe3ea22"/>',
    "heral": '<circle cx="50" cy="50" r="42" fill="url(#o)" stroke="#8a5e12" stroke-width="9"/>',
}
VUES = ["%s_%s" % (m, t) for m, l in (("rangement", "petit moyen grand"), ("coffre_fort", "petit moyen grand"), ("etagere", "petite moyenne grande"),
                                      ("armoire_securisee", "petite moyenne grande")) for t in l.split()] + ["trousse", "decodeur_petit", "decodeur_moyen", "decodeur_gros"]


def dessins():
    """Tous les pictogrammes sur une seule page transparente, puis découpés."""
    n = list(DESSINS)
    svg = "".join('<svg style="position:absolute;left:%dpx;top:0" width="%d" height="%d" viewBox="0 0 100 100" fill="none" stroke="#dfe3ea" stroke-width="3.2" '
                  'stroke-linejoin="round" stroke-linecap="round"><defs><radialGradient id="o" cx=".35" cy=".35" r=".7"><stop offset="0" stop-color="#ffe28a"/>'
                  '<stop offset="1" stop-color="#c8901f"/></radialGradient></defs>%s</svg>' % (i * C, C, C, DESSINS[k]) for i, k in enumerate(n))
    page, image = TMP / "p.html", TMP / "p.png"
    page.write_text('<!doctype html><meta charset="utf-8"><style>html,body{margin:0;background:transparent}</style>' + svg, encoding="utf8")
    subprocess.run([E.CHROME, "--headless=new", "--no-sandbox", "--disable-gpu", "--hide-scrollbars", "--default-background-color=00000000",
                    "--force-device-scale-factor=1", "--window-size=%d,%d" % (C * len(n), C + 200), "--user-data-dir=%s" % (TMP / "chrome"),
                    "--screenshot=%s" % image, page.as_uri()], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    im = Image.open(image).convert("RGBA")
    for i, k in enumerate(n):
        yield k, im.crop((i * C, 0, (i + 1) * C, C))


def main():
    SORTIE.mkdir(parents=True, exist_ok=True)
    l = list(dessins())
    for v in VUES:
        l.append((v, Image.open(E.TMP / E.icone(v, C, C)).convert("RGBA")))
    for t in ("petit", "moyen", "gros", "rare"):
        for g in (False, True):
            l.append(("fusible_" + t + ("_grille" if g else ""), Image.open(E.TMP / E.fus(t, g, C)).convert("RGBA")))
    for nom, im in l:
        im.save(SORTIE / (nom + ".png"), optimize=True)
        (SORTIE / (nom + ".png.mcmeta")).write_text('{ "texture": { "blur": true, "clamp": true } }\n', encoding="utf8")
    print("%d images, %d Ko" % (len(l), sum((SORTIE / (n + ".png")).stat().st_size for n, _ in l) // 1024))


main()
