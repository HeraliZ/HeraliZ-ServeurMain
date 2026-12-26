import sys
from voir import *
import livrer as lv
P=Lecteur([lv.ASSETS])
noms=sys.argv[2:]
T=(390,330)
fond=decor(-32,48,-32,48,sol="crac:block/building/wood/floor")
cases=[]
for n in noms:
    for t,Lx in (("avant",L),("après",P)):
        m=Lx.modele("heraliz_loot:block/ark/"+n)
        a,b=m.boite(); c=(a+b)/2
        d=max((b-a).max(),7)
        cases.append((f"{n} {t}",vue([fond,m],(c[0]+d*0.55,c[1]+d*1.05,c[2]+d*1.75),c,T,38,4)))
planche(cases,4,T,None,None,texte=16).save(sys.argv[1])
