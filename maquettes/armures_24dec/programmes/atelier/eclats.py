"""Le contrôle qui manquait : cherche les petits morceaux qui se décollent, vue par vue (tous les 15 degrés), à l'échelle des photos du jeu (16 points par pixel de modèle)."""
import sys
from collections import deque
from alleger2 import *
from dix import SORT, NEUF
neuf = {(n, p) for n, p, *_ in NEUF}; PC_ = ("head", "face", "chest", "vest", "hands", "legs", "knees", "feet"); T_ = Path("TRAVAIL/armures/sortie5/tmp/ecl")
def amas(m):
    """Plus gros paquet de points voisins."""
    m = m.copy(); best = 0; H, W = m.shape
    for y, x in zip(*np.nonzero(m)):
        if not m[y, x]: continue
        n = 0; q = deque([(y, x)]); m[y, x] = False
        while q:
            a, b = q.popleft(); n += 1
            for c, d in ((a - 1, b), (a + 1, b), (a, b - 1), (a, b + 1), (a - 1, b - 1), (a + 1, b + 1), (a - 1, b + 1), (a + 1, b - 1)):
                if 0 <= c < H and 0 <= d < W and m[c, d]: m[c, d] = False; q.append((c, d))
        best = max(best, n)
    return best
def prep(racine, n):
    """Copie d'une tenue (json de la livraison ou d'avant, image complétée) dans un dossier à part."""
    q = T_ / racine.parts[-3] / racine.parts[-2]; L = racine
    for p in PC_:
        f = L / f"armor/{n}/{p}.json"; f = f if f.exists() else ((SORT if (n, p) in neuf else AVANT) / f"armor/{n}/{p}.json")
        if not f.exists(): continue
        d = json.loads(f.read_text())
        if p == "hands" and n in ("citadin", "cobra", "rescape"):
            for cs in d["parts"].values():
                for c in cs: c["faces"] = [x for x in c["faces"] if x != "UP"]
        i_ = next(r / d["texture"].split(":")[1] for r in (L, SORT, AVANT) if (r / d["texture"].split(":")[1]).exists()); g = q / d["texture"].split(":")[1]; g.parent.mkdir(parents=True, exist_ok=True); g.write_bytes(i_.read_bytes()); (q / f"armor/{n}").mkdir(parents=True, exist_ok=True); (q / f"armor/{n}/{p}.json").write_text(json.dumps(d))
    return q
def rendu(q, n, la, ha, po="debout", W=300, H=600, ss=1, fond_=(120, 160, 90)):
    sc = Scene(); ps = pose(po); corps(sc, ps, image(ICI / "peau_neuve.png")); [piece(sc, ps, q, n, p) for p in PIECES if (q / f"armor/{n}/{p}.json").exists()]; return np.asarray(dessiner(sc, W, H, la, ha, 60, fov=34, cible=(0, 16.5, 0), fond=Image.new("RGB", (W, H), fond_), ss=ss)).astype(int)
def controle(L, tenues, sortie=None, seuil=45):
    pire = []
    for n in tenues:
        voir._ims.clear(); a, b = prep(AVANT, n), prep(L, n); m = []
        for la in range(0, 360, 15):
            for ha in (4, 25):
                x, y = rendu(a, n, la, ha), rendu(b, n, la, ha); e = np.abs(x - y).max(2) > seuil; k = amas(e); m.append(k); pire.append((k, n, la, ha))
        print(f"{n:11s} plus gros paquet de points changés, par vue : pire {max(m)}, médiane {int(np.median(m))} (48 vues)", flush=True)
    pire.sort(reverse=True)
    if sortie:
        im = []
        for k, n, la, ha in pire[:8]: voir._ims.clear(); im.append(np.hstack([rendu(prep(AVANT, n), n, la, ha, ss=2), rendu(prep(L, n), n, la, ha, ss=2)]))
        Image.fromarray(np.hstack(im[:4]).astype(np.uint8)).save(sortie); print([(k, n, la, ha) for k, n, la, ha in pire[:8]])
if __name__ == "__main__": controle(Path(sys.argv[1]), sys.argv[2].split(","), sys.argv[3] if len(sys.argv) > 3 else None)
