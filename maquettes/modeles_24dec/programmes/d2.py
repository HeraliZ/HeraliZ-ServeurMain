import sys
from voir import *
noms=sys.argv[2:]
c=[]
T=(390,390)
for n in noms:
    m=L.modele("heraliz_decors:block/"+n); a,b=m.boite()
    ce=(a+b)/2; d=max((b-a).max(),8)
    fond=decor(-48,64,-48,64,sol="minecraft:block/smooth_stone")
    c.append((f"{n} {len(m)} [{' '.join(str(round(v)) for v in (b-a))}]",vue([fond,m],(ce[0]-d*0.95,ce[1]+d*0.7,ce[2]-d*1.6),ce,T,42,3)))
planche(c,4,T,None,None,texte=14).save(sys.argv[1])
