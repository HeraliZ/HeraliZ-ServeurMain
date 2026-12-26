from completer import *
r,d=relire(); noms={(a['nom'],a['de'],a['vers']) for a in r.aretes}
if ('N7','clairval','vertigny') not in noms: directe(r,'N7','nationale',[(302,392.8),(312,390.5),(322,386.5),(332,381)],'clairval','vertigny')
LIEU['sortie_ne']=dict(id='sortie_ne',nom='',x=190,z=264,r=4); PASSE.add('sortie_ne')
if not any(a['nom']=='D15' for a in r.aretes): r.itineraire('D15','departementale',['sortie_ne','saint_aubert'])
for a in r.aretes:
    if a['nom']=='D15' and a['de']=='sortie_ne': a['de']='clairval'
hauteurs(r.v,r.sol); r.finir(); r.controle(); ecrire(r,ICI/'reseau.json'); image(r,ICI/'planches/reseau.jpg')
print([(a['nom'],a['de'],a['vers'],len(a['P'])*2) for a in r.aretes[-3:]]); print([p for p in r.portes if p['zone']=='clairval'])
v=r.v; print('rail pente',round(float(np.abs(np.diff(v.h)).max()),3),'ponts',[(x[1]) for x in v.troncons('T')],'tunnels',[x[1] for x in v.troncons('P')],[(g.nom,g.yquai,round(float(v.h[g.i]+1.44),1),round(float(v.solv[g.i]),1)) for g in v.gares])
