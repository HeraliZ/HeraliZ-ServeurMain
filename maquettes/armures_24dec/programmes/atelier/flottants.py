"""Morceaux détachés de la silhouette, vue par vue : la version livrée ne doit pas en avoir plus que l'origine. Et plus gros paquet de points changés."""
import sys
from eclats import *
def paquets(m, coin=1):
    """Tailles des paquets de points voisins (8 voisins), par segments de ligne réunis."""
    pere = []; taille = []; avant = []
    def tete(i):
        while pere[i] != i: pere[i] = pere[pere[i]]; i = pere[i]
        return i
    for y in range(m.shape[0]):
        l = m[y]; d = np.flatnonzero(np.diff(np.concatenate([[0], l.view(np.int8), [0]]))); cour = []
        for a, b in zip(d[::2], d[1::2]):
            k = len(pere); pere.append(k); taille.append(int(b - a)); cour.append((a, b, k))
            for c, e, j in avant:
                if c < b + coin and a < e + coin:
                    r, s = tete(j), tete(k)
                    if r != s: pere[s] = r; taille[r] += taille[s]
        avant = cour
    return sorted((taille[i] for i in range(len(pere)) if pere[i] == i), reverse=True)
def controle2(L, tenues, sortie=None, pas=15):
    pire = []; tot = 0
    for n in tenues:
        voir._ims.clear(); a, b = prep(AVANT, n), prep(L, n); g = []; fl = 0
        for la in range(0, 360, pas):
            for ha in (4, 25, -12):
                x, y = rendu(a, n, la, ha), rendu(b, n, la, ha); f = np.array((120, 160, 90)); mx, my = (np.abs(x - f).max(2) > 3), (np.abs(y - f).max(2) > 3); px, py = paquets(mx)[1:], paquets(my)[1:]; e = np.abs(x - y).max(2) > 45; k = (paquets(e) or [0])[0]; plus = max(0, len(py) - len(px)); fl += plus; g.append(k); pire.append((plus, k, n, la, ha))
        tot += fl; print(f"{n:11s} morceaux détachés en plus : {fl} (72 vues) ; paquet changé : pire {max(g)}, médiane {int(np.median(g))}", flush=True)
    print("TOTAL morceaux détachés en plus :", tot)
    pire.sort(reverse=True); l = pire[:3] + sorted(pire, key=lambda x: -x[1])[:3]; print([(p, k, n, la, ha) for p, k, n, la, ha in l])
    if sortie: Image.fromarray(np.hstack([np.hstack([rendu(prep(AVANT, n), n, la, ha, W=400, H=800), rendu(prep(L, n), n, la, ha, W=400, H=800)]) for p, k, n, la, ha in l if not voir._ims.clear()]).astype(np.uint8)).save(sortie)
if __name__ == "__main__": controle2(Path(sys.argv[1]), sys.argv[2].split(","), sys.argv[3] if len(sys.argv) > 3 else None)
