import sys
from voir import *
import catalogue, monter
nom,etat,sortie=sys.argv[1:4]
ob=catalogue.faire(nom); mm=monter.Monte(ob); ap=maille_elements(mm.elements(etat),mm.tex)
fond=decor(-96,128,-96,128,teinte=HERBE)
V={'recycleur':[((9,14,-20),(9,8,3),55),((9,36,-2),(9,17,9),50),((23,14,-22),(23,6,2),55),((26,32,-14),(23,19,8),50)]}
V['recycleur_carte']=V['recycleur']
cases=[('',vue([fond,ap],o,c,(790,600),ch,3)) for o,c,ch in V[nom]]
planche(cases,2,(790,600),None,None).save(sortie)
