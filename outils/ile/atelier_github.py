"""atelier_github.py : fait tourner une commande de outils/ile/ sur une machine de GitHub (4 processeurs), puis range ses images dans un dossier.

    python outils/ile/atelier_github.py <nom> '<commande>' [fichiers en plus...] [--vers dossier] [--branche nom]
    python outils/ile/atelier_github.py valmont '$PY villes/_essai.py valmont plan && $PY villes/_essai.py valmont vue -720 870 95 planches/v.jpg --oeil "-649,+1.7,914,25,-6"'

La commande part du dossier de l'atelier ($S/ile, une copie de outils/ile) avec $PY et $S. GitHub prend la version ENVOYÉE de la branche ; les fichiers de
outils/ile modifiés depuis partent avec la demande (46 Ko compressés au plus : au-delà, faire un envoi avec [skip ci] d'abord). Chaque lancement repart de
zéro : enchaîner « plan » puis « vue ». Travail « atelier » de .github/workflows/analyse_statique.yml ; aucun secret, rien n'est livré. Il faut `gh`."""
import argparse
import base64
import io
import json
import lzma
import random
import subprocess
import sys
import tarfile
import time
import zipfile
from pathlib import Path

DEPOT = Path(__file__).resolve().parents[2]
RACINE, API, FLUX = "/tmp/atelier", "repos/HeraliZ/HeraliZ-ServeurMain", "analyse_statique.yml"
ENV = 'export S=%s D=%s\nexport PY=$S/b15_visuel/venv/bin/python NUMBA_CACHE_DIR=$S/ville/nbcache MC=$S/b15_visuel/mc/jeu PYTHONDONTWRITEBYTECODE=1\n' % (RACINE, "/tmp/depot")


def lancer(*a, **k):
    return subprocess.run(a, cwd=DEPOT, capture_output=True, **k)


def gh(*a):
    r = lancer("gh", "api", *a)
    if r.returncode:
        raise SystemExit("gh : " + r.stderr.decode(errors="replace")[-400:])
    return r.stdout


def paquet(en_plus):
    t = io.BytesIO()
    noms = [x[3:].strip('"') for x in lancer("git", "status", "--porcelain", "-uall", "--", "outils/ile").stdout.decode().splitlines() if x[0] != "D" and x[1] != "D"]
    noms += lancer("git", "diff", "--name-only", "--diff-filter=d", "@{u}", "--", "outils/ile").stdout.decode().split()
    with tarfile.open(fileobj=t, mode="w") as a:
        def ajouter(ou, b):
            i = tarfile.TarInfo(ou.lstrip("/"))
            i.size = len(b)
            a.addfile(i, io.BytesIO(b))
        ajouter(RACINE + "/ville/env.sh", ENV.encode())
        for n in sorted(set(noms)):
            ajouter(RACINE + "/ile/" + n[len("outils/ile/"):], (DEPOT / n).read_bytes())
        for f in map(Path, en_plus):
            ajouter(RACINE + "/" + f.name, f.read_bytes())
    b = lzma.compress(t.getvalue(), preset=9 | lzma.PRESET_EXTREME)
    if len(b) > 46000:
        raise SystemExit("trop gros (%d octets) : envoyer outils/ile d'abord, avec [skip ci] dans le message" % len(b))
    return base64.b64encode(b).decode()


def main():
    p = argparse.ArgumentParser(description="Commande de l'atelier de l'île sur GitHub")
    p.add_argument("nom")
    p.add_argument("commande")
    p.add_argument("en_plus", nargs="*")
    p.add_argument("--vers", default="")
    p.add_argument("--branche", default="")
    a = p.parse_args()
    b = a.branche or lancer("git", "branch", "--show-current").stdout.decode().strip()
    ident = "%s-%d-%d" % (a.nom, time.time() % 1e6, random.randrange(1000))
    d = {"ref": b, "inputs": {"atelier": ident, "racine": RACINE, "depot": "/tmp/depot", "commande": a.commande, "lot": paquet(a.en_plus)}}
    r = lancer("gh", "api", "-X", "POST", "%s/actions/workflows/%s/dispatches" % (API, FLUX), "--input", "-", input=json.dumps(d).encode())
    if r.returncode:
        raise SystemExit("demande refusée : " + r.stderr.decode(errors="replace")[-400:])
    partie, etat = None, {}
    for _ in range(160):
        time.sleep(15)
        if partie is None:
            l = json.loads(gh("%s/actions/workflows/%s/runs?event=workflow_dispatch&per_page=40" % (API, FLUX)))["workflow_runs"]
            partie = next((x["id"] for x in l if x["display_title"] == "Atelier " + ident), None)
        else:
            etat = json.loads(gh("%s/actions/runs/%d" % (API, partie)))
            if etat["status"] == "completed":
                break
    if partie is None:
        raise SystemExit("partie introuvable")
    l = json.loads(gh("%s/actions/runs/%d/artifacts" % (API, partie)))["artifacts"]
    vers = Path(a.vers or DEPOT / "outils/ile/planches" / ident)
    vers.mkdir(parents=True, exist_ok=True)
    if l:
        with zipfile.ZipFile(io.BytesIO(gh("%s/actions/artifacts/%d/zip" % (API, l[0]["id"])))) as z:
            for n in z.namelist():
                if n.endswith("journal.txt"):
                    (vers / "journal.txt").write_bytes(z.read(n))
                    print("\n".join(z.read(n).decode(errors="replace").splitlines()[-25:]))
                elif n.endswith("sorties.tar"):
                    with tarfile.open(fileobj=io.BytesIO(z.read(n))) as t:
                        for m in t:                                    # images et relevés seulement, à plat dans le dossier demandé
                            if m.isfile() and Path(m.name).suffix in (".jpg", ".png", ".txt", ".csv", ".json"):
                                (vers / Path(m.name).name).write_bytes(t.extractfile(m).read())
    print("fin : %s, dans %s" % (etat.get("conclusion"), vers))
    sys.exit(etat.get("conclusion") != "success")


if __name__ == "__main__":
    main()
