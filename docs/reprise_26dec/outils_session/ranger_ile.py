"""ranger_ile.py : copie le générateur de l'île ($S/ile) dans outils/ile/ du dépôt (sans caches, images ni terrain calculé)."""
import fnmatch, os, shutil, sys
from pathlib import Path
S = Path("@ATELIER@/ile"); R = Path("/home/user/HeraliZ-ServeurMain/outils/ile")
DOSSIERS = {"__pycache__", "cache", "planches", "sorties", "props", "cls", "logs", "essais"}
NON = ["*.npz", "*.npy", "*.jpg", "*.png", "*.pkl", "*.log", "*.nbi", "*.nbc", "essai*", "_essai*", "_vue*", "_cmp*", "_expo*", "lancer.sh", "extraire_mods.py", "be_anciens.py", "marquer_pleins.py", "*_vue.py",
       "couches_definitions.json", "cherche_*"]
garde = set()
for d, ds, fs in os.walk(S):
    ds[:] = [x for x in ds if x not in DOSSIERS]
    for f in fs:
        if any(fnmatch.fnmatch(f, m) for m in NON) and not (f.endswith('.npz') and f.startswith('_') and Path(d).name == 'villes') and not (f == '_essai.py' and Path(d).name == 'villes'): continue      # plans de ville calculés : gardés
        p = Path(d) / f; q = R / p.relative_to(S); garde.add(q)
        t = p.read_bytes()
        if p.suffix in (".py", ".md", ".json", ".txt"):
            t = t.decode("utf-8").replace("@ATELIER@", "atelier").replace("/home/user/HeraliZ-ServeurMain/", "").encode()
        if q.exists() and q.read_bytes() == t: continue
        q.parent.mkdir(parents=True, exist_ok=True); q.write_bytes(t)
n = 0
for d, ds, fs in os.walk(R, topdown=False):
    for f in fs:
        if Path(d) / f not in garde: (Path(d) / f).unlink(); n += 1
    if not os.listdir(d) and Path(d) != R: os.rmdir(d)
print(len(garde), "fichiers,", n, "retirés,", sum(p.stat().st_size for p in garde) // 1024, "Ko")
