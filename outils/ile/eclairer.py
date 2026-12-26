"""Calcule d'avance la lumière de toute l'île avec un vrai serveur (Mohist, nos mods) : sans ça, le serveur la calculerait quand les joueurs
découvrent la carte (à-coups le jour de l'ouverture). Lancé par le workflow « Nouvelle carte » (message d'envoi avec [lumière]).

    python outils/ile/eclairer.py <dossier du serveur d'essai> <carte_ile.zip> [--rayon 2560] [--minutes 40]

Le serveur est préparé comme le démarrage d'essai (outils/demarrage_essai.py : 127.0.0.1, aucun secret), avec le module banc : sa commande
« /bots pregenerer » charge chaque tronçon une fois, la lumière et les points d'intérêt sont calculés et enregistrés. L'archive est refaite avec
les régions éclairées et le dossier poi/. Un tronçon illisible ou un bloc inconnu se lit dans le journal : la carte n'est alors pas rangée.
"""
import argparse
import json
import re
import shutil
import sys
import time
import zipfile
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RACINE / "outils"))
import banc_charge  # noqa: E402
import demarrage_essai  # noqa: E402

MAUVAIS = re.compile(r"Unable to read or access|Failed to (?:load|read|save) chunk|Couldn't load chunk|Skipping BlockEntity|Unknown block|Tried to load invalid|"
                     r"Recoverable errors when loading section|Chunk file at .* is in the wrong location")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("dossier")
    p.add_argument("carte")
    p.add_argument("--rayon", type=int, default=2560)
    p.add_argument("--minutes", type=float, default=40)
    a = p.parse_args()
    d, carte = Path(a.dossier).resolve(), Path(a.carte).resolve()
    monde = demarrage_essai.preparer(d, demarrage_essai.GRAINE)
    jars = sorted((RACINE / "livraison" / "banc").glob("heraliz_banc-*.jar"))
    if not jars:
        sys.exit("[lumière] module banc pas fabriqué : python outils/construire.py banc")
    shutil.copy2(jars[-1], d / "mods" / jars[-1].name)
    n = 0
    with zipfile.ZipFile(carte) as z:
        for i in z.infolist():
            m = re.match(r"^[^/]+/((?:region|data|datapacks)/.+[^/])$", i.filename)
            if m and ".." not in m.group(1):
                f = d / monde / m.group(1)
                f.parent.mkdir(parents=True, exist_ok=True)
                with z.open(i) as src, open(f, "wb") as dst:
                    shutil.copyfileobj(src, dst)
                n += 1
    print("[lumière] %d fichiers de la carte dans %s" % (n, monde), flush=True)
    jar = sorted(d.glob("mohist-*.jar"))[-1]
    env = banc_charge.environnement("java")
    env["JDK_JAVA_OPTIONS"] = "-Xmx%dM -Dfile.encoding=UTF-8" % min(9216, banc_charge.memoire_auto())
    journal = d / "console_lumiere.log"
    ok = False
    for essai in (1, 2):
        relance = banc_charge.installation_prevue(d, jar)
        s = demarrage_essai.ServeurEssai(["java"] + (banc_charge.PARENT_LEGER if relance else []) + ["-jar", jar.name, "nogui"], d, journal, env)
        s.demarrer()
        if s.attendre(demarrage_essai.DONE, 0, 900):
            ok = True
            break
        if essai == 2 or not relance:
            break
    if not ok:
        s.arreter(60)
        sys.exit("[lumière] le serveur n'a pas démarré")
    for c in ("gamerule doMobSpawning false", "gamerule randomTickSpeed 0"):
        s.commande(c)
    i = s.nb()
    s.commande("execute in minecraft:overworld positioned 0 100 0 run bots pregenerer %d" % a.rayon)
    m = s.attendre(r"\[banc\] PREGEN (\{.*\})", i, a.minutes * 60)
    print("[lumière]", m.group(1) if m else "pas fini à temps", flush=True)
    s.commande("save-all flush")
    time.sleep(20)
    s.arreter(400)
    lignes = s.depuis(0)
    mauvais = [l for l in lignes if MAUVAIS.search(l)]
    for l in mauvais[:40]:
        print("[lumière] À VOIR :", l[:300], flush=True)
    if not m or json.loads(m.group(1)).get("abandonnes"):
        sys.exit("[lumière] île pas éclairée en entier : archive laissée telle quelle")
    # archive refaite : régions éclairées, points d'intérêt, le reste tel quel
    neuf = carte.with_suffix(".eclairee.zip")
    with zipfile.ZipFile(carte) as z, zipfile.ZipFile(neuf, "w", zipfile.ZIP_DEFLATED, compresslevel=1) as o:
        racine = z.namelist()[0].split("/")[0]
        voulues = {Path(k).name for k in z.namelist() if "/region/" in k and k.endswith(".mca")}
        for i in z.infolist():
            if "/region/" not in i.filename and not i.is_dir():
                o.writestr(i, z.read(i))
        for sous in ("region", "poi"):
            for f in sorted((d / monde / sous).glob("*.mca")):
                if f.name in voulues and f.stat().st_size > 8192:
                    o.write(f, "%s/%s/%s" % (racine, sous, f.name))
    print("[lumière] %s : %d Mo -> %d Mo, %d lignes à voir" % (carte.name, carte.stat().st_size >> 20, neuf.stat().st_size >> 20, len(mauvais)), flush=True)
    neuf.replace(carte)


if __name__ == "__main__":
    main()
