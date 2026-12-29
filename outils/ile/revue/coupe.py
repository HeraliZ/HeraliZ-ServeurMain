"""Plan d'un bâtiment étage par étage, une lettre par case : python3 -I coupe.py x0 z0 x1 z1 y0 y1
   . vide   # plein   = bas (dalle, escalier, couche)   o objet   P porte   H échelle   ~ eau   | clôture, vitre   T arbre   g garde-corps"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lecteur as L, classes as K
from collections import Counter
M = L.Monde(); K.charger(L.NOMS)
x0, z0, x1, z1, y0, y1 = [int(v) for v in sys.argv[1:7]]
N = M.boite(x0, z0, x1 + 1, z1 + 1)
car = ".#=oPH~|T"
for y in range(y1, y0 - 1, -1):
    print("y=%d   (x de %d à %d vers la droite, z de %d à %d vers le bas)" % (y, x0, x1, z0, z1))
    c = Counter()
    for z in range(N.shape[1]):
        l = ""
        for x in range(N.shape[2]):
            i = N[y + 64, z, x]
            l += "g" if K.BORD[i] else car[K.CAT[i]]
            if K.CAT[i] in (K.BAS, K.OBJET, K.PORTE, K.ECHELLE):
                c[L.BASE[i].split(":")[1]] += 1
        print("   " + l)
    if "-v" in sys.argv:
        print("   ", dict(c))
