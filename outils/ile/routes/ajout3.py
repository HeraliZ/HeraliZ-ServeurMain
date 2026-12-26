from completer import *
r,d=relire()
for a in r.aretes:
    if a['nom']=='D7': a['opt']=dict(pont='prison',tirant=12.0)
    if a['nom']=='G2' and a['vers']=='belcourt': a['opt']=dict(pont='glace',tirant=8.0)
r.finir(); r.controle(); ecrire(r,ICI/'reseau.json'); print([(a['nom'],a.get('opt')) for a in r.aretes if a.get('opt')])
