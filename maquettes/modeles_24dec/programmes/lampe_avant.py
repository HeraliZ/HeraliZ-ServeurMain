from voir import *
import sys
T=(520,400)
c=[]
for n in ("petit","moyen","grand"):
    m=L.modele("heraliz_decors:block/lampe_suspendue_"+n)
    for o,ci in (((8-26,-22,8-34),(8,8,8)),((8-10,-26,8-14),(8,6,8))):
        c.append((n,vue([m],o,ci,T,40,3,fond=(70,66,60))))
planche(c,2,T,None,None,texte=16).save(sys.argv[1])
