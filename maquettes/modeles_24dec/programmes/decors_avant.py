import sys, json
from voir import *
import livrer as lv
def faces(n):
    m=L.modele("heraliz_decors:block/"+n); a,b=m.boite(); return len(m),a.round(2),b.round(2)
noms=sys.argv[2:]
c=[]
T=(400,400)
fond=decor(-32,48,-32,48,sol="minecraft:block/smooth_stone")
for n in noms:
    m=L.modele("heraliz_decors:block/"+n); a,b=m.boite(); print(n,len(m),a.round(2),b.round(2))
    ce=(a+b)/2; d=max((b-a).max(),8)
    f=[fond] if a[1]<2 else []
    c.append((f"{n} {len(m)}",vue([*f,m],(ce[0]-d*0.9,ce[1]+d*(0.5 if a[1]<2 else -0.15),ce[2]-d*1.6),ce,T,42,3)))
planche(c,4,T,None,None,texte=16).save(sys.argv[1])
