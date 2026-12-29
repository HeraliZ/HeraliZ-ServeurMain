"""Plan des blocs autour d'un point : python3 -I voir.py x y z [rayon] [bas] [haut]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import commun as C, lecteur as L
M = L.Monde()
a = [int(v) for v in sys.argv[1:]]
x, y, z = a[:3]; r = a[3] if len(a) > 3 else 2
print(C.autour(M, x, y, z, r, (a[4] if len(a) > 4 else -1, a[5] if len(a) > 5 else 2)))
