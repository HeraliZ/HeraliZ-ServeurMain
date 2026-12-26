"""Contrôle de poser() : un moule tourné par les éléments doit donner la même image que la maille tournée directement."""
import sys
from voir import *
import catalogue, monter, poser
ob=catalogue.faire(sys.argv[1]); mm=monter.Monte(ob)
for moule in ob.moules:
    base=maille_elements(poser.poser(mm,[(moule,8,8,0)]),mm.tex)
    for tour in (22.5,45,67.5,90,-22.5,-67.5,180):
        try: t=maille_elements(poser.poser(mm,[(moule,8,8,tour)]),mm.tex)
        except SystemExit as e: print(moule,tour,e); continue
        d=Maille(); R=rot('y',tour); d.ajouter(base,None,(-8,0,-8)); q=Maille(); q.ajouter(d,R,(8,0,8)); q.lum=[np.ones(4)]*len(q); t.lum=[np.ones(4)]*len(t)
        a=np.asarray(vue([q],(20,22,34),(8,3,8),(200,200),30,1),int); b=np.asarray(vue([t],(20,22,34),(8,3,8),(200,200),30,1),int)
        print(moule,tour,'écart moyen',round(np.abs(a-b).mean(),3))
