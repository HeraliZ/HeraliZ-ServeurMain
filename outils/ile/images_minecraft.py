"""images_minecraft.py <dossier> : images, modèles et états de blocs de Minecraft 1.20.1, pris dans le jar du client chez Mojang (empreinte vérifiée).

Pour les aperçus hors du jeu (apercu.py, villes/_essai.py). Ces fichiers ne sont jamais rangés dans le dépôt."""
import hashlib
import io
import json
import sys
import urllib.request
import zipfile
from pathlib import Path

MANIFESTE, VERSION = "https://piston-meta.mojang.com/mc/game/version_manifest_v2.json", "1.20.1"


def lire(url):
    with urllib.request.urlopen(url, timeout=60) as r:
        return r.read()


def main():
    d = Path(sys.argv[1]).expanduser()
    if (d / "assets/minecraft/models/block/stone.json").is_file():
        return print("déjà là :", d)
    v = next(x for x in json.loads(lire(MANIFESTE))["versions"] if x["id"] == VERSION)
    c = json.loads(lire(v["url"]))["downloads"]["client"]
    b = lire(c["url"])
    if hashlib.sha1(b).hexdigest() != c["sha1"]:
        raise SystemExit("jar du client : empreinte différente")
    n = 0
    with zipfile.ZipFile(io.BytesIO(b)) as z:
        for i in z.namelist():
            if i.startswith(("assets/minecraft/blockstates/", "assets/minecraft/models/", "assets/minecraft/textures/")) and not i.endswith("/"):
                q = (d / i).resolve()
                if d.resolve() not in q.parents:
                    raise SystemExit("chemin refusé : " + i)
                q.parent.mkdir(parents=True, exist_ok=True)
                q.write_bytes(z.read(i))
                n += 1
    print(n, "fichiers dans", d)


if __name__ == "__main__":
    main()
