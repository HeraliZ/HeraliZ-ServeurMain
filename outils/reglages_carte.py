"""Met dans le dépôt tout ce qui suit la carte de loot, à partir de la Release « carte-ile » (24/12) : une seule commande, avant la bascule.

    python outils/reglages_carte.py [--essai] [--bascule]
    python outils/reglages_carte.py <dossier> [--essai] [--bascule]        fichiers de la Release déjà téléchargés dans ce dossier

- carte_ile.zip, dossier depot/ (écrit par outils/ile/jeu.py) : territoires, masque de construction, lot de commandes… Un fichier partagé avec d'autres
  réglages (récolte, loot, tenues, armes) garde sa version d'aujourd'hui : seuls les morceaux qui dépendent de la carte y sont changés (PARTAGES).
  Jamais de copie à la main : l'archive peut dater d'avant un réglage changé depuis ;
- pour_le_mod.tar.gz : lignes de route et voie ferrée, dans le mod ; fond_carte.tar.gz : fond de la carte M, dans le mod.

--essai : dit ce qui changerait, n'écrit rien. --bascule, le jour du changement : retire aussi les corrections préparées pour l'ancienne carte
(« /carte corrections »), que rien ne doit plus poser. <dossier> peut aussi être carte_ile.zip seul, ou un dossier qui contient depot/ ; sans lui, la
Release est téléchargée par « gh api » (gh connecté à GitHub).
Ensuite : fabriquer et vérifier « monde », envoyer. La bascule (carte_loot.py) compare avec les mêmes règles : une partie de la carte pas à jour
l'arrête, un autre réglage changé depuis la fabrication de l'île, non."""
import argparse
import json
import os
import re
import subprocess
import sys
import tarfile
import tempfile
import zipfile
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
PERMIS = re.compile(r"^serveur/(?:config|defaultconfigs|commandes)/[A-Za-z0-9_./-]+$")
# fichier partagé : [(morceau qui dépend de la carte, obligatoire)] ; un commentaire est facultatif (il a pu être récrit)
PARTAGES = {
    "serveur/config/heraliz_recolte/recolte.json": [(r'"contour":\s*\[\s*(?:\[\s*-?\d+\s*,\s*-?\d+\s*\]\s*,?\s*)+\]', True)],
    "serveur/defaultconfigs/heraliz_loot-server.toml": [
        (r"(?:\n\t#(?:17/11 \(demande du propriétaire, carte en île\)|24/12 \(nouvelle île\))[^\n]*(?:\n\t#\([^\n]*)?)?\n\tparts_par_niveau = \[[^\]]*\]", True)],
    "serveur/config/heraliz_armory-common.toml": [(r"labo_zones = \[[^\]]*\]", True), (r"(?<=tenue de plongee\. )[^\n]*", False)],
    "serveur/defaultconfigs/heralisz_tactical-server.toml": [
        (r"zones_protegees = \[[^\]]*\]", True), (r"(?<=le labo sous-marin, )[^\n]*\n\s*#l'eau \([^)\n]*\)", False)],
}
MOD = {"ile.json": "modules/monde/src/client/resources/assets/heralisz_utils/routes/ile.json",
       "reseau_v4.json": "modules/monde/src/commun/resources/assets/heralisz_utils/train/reseau_v4.json"}
FOND = "modules/monde/src/client/resources/assets/heraliz_carte/carte"
CORRECTIONS = "serveur/config/heraliz_carte/corrections"
RETIRES = "serveur/config_retires.txt"


def unix(b):
    return b.replace(b"\r\n", b"\n")


def morceau(motif, texte, ou, oblige):
    l = list(re.finditer(motif, texte))
    if len(l) == 1:
        return l[0]
    if oblige:
        raise ValueError("%s : morceau de la carte trouvé %d fois au lieu d'une (« %s… »)" % (ou, len(l), motif[:30]))
    return None


def fusionner(chemin, neuf, actuel):
    """Octets à garder dans le dépôt : le neuf, ou pour un fichier partagé l'actuel (None : absent) avec les seuls morceaux de la carte."""
    if chemin not in PARTAGES or actuel is None:
        return neuf
    n, t = unix(neuf).decode("utf-8"), unix(actuel).decode("utf-8")
    for motif, oblige in PARTAGES[chemin]:
        a, b = morceau(motif, n, chemin + " de l'archive", oblige), morceau(motif, t, chemin, oblige)
        if a and b and re.sub(r"\s", "", a[0]) != re.sub(r"\s", "", b[0]):
            t = t[:b.start()] + a[0] + t[b.end():]
    return t.encode("utf-8")


def a_jour(chemin, neuf, racine=RACINE):
    """Le fichier du dépôt a-t-il tout ce qui dépend de la carte ? (fins de ligne ignorées)"""
    f = Path(racine) / chemin
    if not f.is_file():
        return False
    try:
        return unix(fusionner(chemin, neuf, f.read_bytes())) == unix(f.read_bytes())
    except (ValueError, UnicodeDecodeError):
        return False


def lire_depot(source):
    """{chemin du dépôt: octets} du dossier depot/ de carte_ile.zip ou d'un dossier ; None s'il n'y en a pas."""
    source, out = Path(source), {}
    z = source if source.suffix == ".zip" else source / "carte_ile.zip"
    if z.is_file():
        with zipfile.ZipFile(z) as a:
            for i in a.infolist():
                m = re.match(r"^(?:[^/]+/)?depot/(.+[^/])$", i.filename)
                if m:
                    out[m[1]] = a.read(i)
    else:
        d = source / "depot"
        out = {f.relative_to(d).as_posix(): f.read_bytes() for f in sorted(d.rglob("*")) if f.is_file()} if d.is_dir() else {}
    for c in out:
        if ".." in c or not PERMIS.match(c):
            sys.exit("[carte] chemin refusé dans depot/ : " + c)
    return out or None


def telecharger(tag, ou):
    """Les trois fichiers de la Release dans le dossier « ou »."""
    url = os.environ.get("GITHUB_REPOSITORY") or subprocess.run(["git", "config", "--get", "remote.origin.url"], cwd=RACINE, capture_output=True, text=True).stdout.strip()
    depot = "/".join(re.sub(r"\.git$", "", url).replace(":", "/").split("/")[-2:])

    def gh(*a, f=None):
        r = subprocess.run(["gh", "api", *a], stdout=f or subprocess.PIPE, stderr=subprocess.PIPE)
        if r.returncode:
            sys.exit("[carte] gh api : " + r.stderr.decode("utf-8", "replace")[-300:])
        return r.stdout
    la = {x["name"]: x for x in json.loads(gh("repos/%s/releases/tags/%s" % (depot, tag)))["assets"]}
    for nom in ("carte_ile.zip", "pour_le_mod.tar.gz", "fond_carte.tar.gz"):
        if nom not in la:
            sys.exit("[carte] « %s » absent de la Release %s" % (nom, tag))
        with open(Path(ou) / nom, "wb") as f:
            gh("-H", "Accept: application/octet-stream", "repos/%s/releases/assets/%d" % (depot, la[nom]["id"]), f=f)
        if (Path(ou) / nom).stat().st_size != la[nom]["size"]:
            sys.exit("[carte] « %s » mal téléchargé, recommencer" % nom)
        print("[carte] %s : %.1f Mo, du %s" % (nom, la[nom]["size"] / 1e6, la[nom]["updated_at"]))


def lire_tar(f):
    with tarfile.open(f) as t:
        return {Path(m.name).name: t.extractfile(m).read() for m in t.getmembers() if m.isfile()}


def ecrire(f, b):
    """Remplace le fichier (jamais réécrit sur place), avec les fins de ligne qu'il avait."""
    if f.is_file() and f.suffix not in (".png", ".gz") and b"\r\n" in f.read_bytes()[:4096]:
        b = unix(b).replace(b"\n", b"\r\n")
    f.parent.mkdir(parents=True, exist_ok=True)
    t = f.with_name(f.name + ".tmp")
    t.write_bytes(b)
    os.replace(t, f)


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("source", type=Path, nargs="?")
    p.add_argument("--release", default="carte-ile", help="Release à télécharger quand aucun dossier n'est donné")
    p.add_argument("--essai", action="store_true", help="dit ce qui changerait, n'écrit rien")
    p.add_argument("--bascule", action="store_true", help="retire aussi les corrections de l'ancienne carte")
    a = p.parse_args()
    if a.source is None:
        with tempfile.TemporaryDirectory() as t:
            telecharger(a.release, t)
            return poser(Path(t), a)
    return poser(a.source, a)


def poser(source, a):
    depot = lire_depot(source)
    if depot is None:
        sys.exit("[carte] pas de dossier depot/ dans %s" % source)
    a_ecrire, a_retirer, dit = {}, [], []
    for c, neuf in sorted(depot.items()):
        f = RACINE / c
        if a_jour(c, neuf):
            continue
        a_ecrire[c] = fusionner(c, neuf, f.read_bytes() if f.is_file() else None)
        dit.append("%s : %s" % (c, "nouveau" if not f.is_file() else "morceaux de la carte seulement" if c in PARTAGES else "remplacé"))
    for nom, but in (("pour_le_mod.tar.gz", "lignes de route et voie ferrée"), ("fond_carte.tar.gz", "fond de la carte M")):
        f = source / nom if source.is_dir() else None
        if f is None or not f.is_file():
            dit.append("%s absent : %s du mod laissés tels quels" % (nom, but))
            continue
        l = lire_tar(f)
        if nom.startswith("pour"):
            if set(MOD) - set(l):
                sys.exit("[carte] %s incomplet : %s" % (nom, ", ".join(sorted(set(MOD) - set(l)))))
            l = {MOD[n]: l[n] for n in MOD}
        else:
            l = {FOND + "/" + n: b for n, b in l.items() if re.fullmatch(r"carte\.json|apercu\.png|satellite_\d+_\d+\.png", n)}
            if FOND + "/carte.json" not in l:
                sys.exit("[carte] %s incomplet : carte.json" % nom)
            a_retirer += [FOND + "/" + q.name for q in sorted((RACINE / FOND).glob("*.png")) if FOND + "/" + q.name not in l]
        l = {c: b for c, b in l.items() if not (RACINE / c).is_file() or unix((RACINE / c).read_bytes()) != unix(b)}
        a_ecrire.update(l)
        if l:
            dit.append("%s : %d fichier(s) du mod" % (but, len(l)))
    vieux = sorted((RACINE / CORRECTIONS).glob("*.json*"))
    if a.bascule and vieux:
        r = (RACINE / RETIRES).read_text(encoding="utf-8")
        noms = ["heraliz_carte/corrections/" + f.name for f in vieux]
        r = r.rstrip("\n") + "\n\n# Corrections de l'ancienne carte (« /carte corrections »), sans objet sur la nouvelle\n" + \
            "\n".join(n for n in noms if n not in r.split()) + "\n"
        a_ecrire[RETIRES] = r.encode("utf-8")
        a_retirer += [CORRECTIONS + "/" + f.name for f in vieux]
        dit.append("%d corrections de l'ancienne carte retirées" % len(vieux))
    elif vieux:
        dit.append("%d corrections de l'ancienne carte encore là (option --bascule, le jour du changement)" % len(vieux))
    if not a.essai:
        for c, b in a_ecrire.items():
            ecrire(RACINE / c, b)
        for c in a_retirer:
            (RACINE / c).unlink(missing_ok=True)
    print("[carte] %s : %d fichier(s) à écrire, %d à retirer" % ("essai, rien n'est changé" if a.essai else "fait", len(a_ecrire), len(a_retirer)))
    print("\n".join("[carte] - " + l for l in dit))
    if any(c.startswith("modules/") for c in a_ecrire) and not a.essai:
        print("[carte] ensuite : python outils/construire.py monde, puis python outils/verifier.py monde (nouveau jar joueur)")


if __name__ == "__main__":
    main()
