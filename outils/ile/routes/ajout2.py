from completer import *
r,d=relire()
for g in r.v.gares:
    if g.nom=='Valmont': g.yquai=78
hauteurs(r.v,r.sol); r.finir(); r.controle(); ecrire(r,ICI/'reseau.json')
print([(g.nom,g.yquai,round(float(r.v.h[g.i]+1.44),1)) for g in r.v.gares])
