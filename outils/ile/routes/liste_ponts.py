"""Liste des ponts de route du moment (cache/ponts_neufs.json et une ligne lisible par pont)."""
import sys,json; sys.path[:0]=['atelier/ile','atelier/ile/routes']
import assembler as AS, appliquer as AP, essai_ponts as EP
AS.R.charger(); T=AS.lire_terrain(); V=AS.lire_villes(); v=AP.chantier(T,{'general':json.loads((AS.ICI/'routes/reseau.json').read_text()),'villes':[dict(q,ville=n) for n,l,*_ in V for q in l]},(0,0,40,40)); L=EP.liste(v,T); json.dump(L,open(AS.CACHE/'ponts_neufs.json','w'))
for p in L: print(p['n'],p['nom'],p['style'],'%d m'%(p['b']-p['a']) if p['axe'] else 'EN BIAIS','(%d, %d)'%tuple(p['c']),'y %g'%p['h'],{'x':'est-ouest','z':'nord-sud',None:''}[p['axe']])
