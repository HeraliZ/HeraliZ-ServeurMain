"""Bilan des ponts et des terrassements sur un réseau : bilan_ponts.py [essai]"""
import sys,json,time; sys.path[:0]=['atelier/ile','atelier/ile/routes']
import numpy as np, assembler as AS, appliquer as AP
AS.R.charger(); T=AS.lire_terrain(); V=AS.lire_villes(); voies=[dict(q,ville=n) for n,l,*_ in V for q in l]; f=AS.CACHE/'reseau_essai.json' if 'essai' in sys.argv else AS.ICI/'routes/reseau.json'; res=json.loads(f.read_text()); t=time.time(); v=AP.chantier(T,{'general':res,'villes':voies},(0,0,40,40)); print('chantier %.1f s'%(time.time()-t)); n=len(res['routes']); k=0
for j,r in enumerate(v.routes):
    for u in r.ouvrages: print('%3d %-3d %-14s %-6s L%-4.0f %s c=%s a=%s b=%s sens=%s h=%g surf=%s'%(k,j,r.nom[:14],r.genre[:6],(u['i1']-u['i0'])*.5,u['axe'] or 'BIAIS (%.0f,%.0f)'%tuple(r.axe.P[u['m']]),u.get('c'),u.get('a'),u.get('b'),u.get('sens'),u['h'],u['surf'])); k+=1
print('--- terrassements hors ponts : remblai > 6 ou déblai > 7')
for j,r in enumerate(v.routes[:n]):
    e=r.axe.h-r.sol; q=np.ones(len(e),bool)
    for u in r.ouvrages: q[u['p0']:u['p1']+1]=False
    e=np.where(q,e,0); a,b=int(e.argmax()),int(e.argmin())
    if e[a]>6 or e[b]<-7: print(j,r.nom,'remblai %.0f en (%.0f,%.0f) sur %d ; déblai %.0f en (%.0f,%.0f) sur %d'%(e[a],*r.axe.P[a],int((e>5).sum()/2),-e[b],*r.axe.P[b],int((e<-6).sum()/2)),'pente %.3f'%(np.abs(np.diff(r.axe.h)).max()/.5))
for r,q,i,m,sn in v.niveaux: print('voie',r.nom,m,[round(float(c)) for c in r.axe.P[q]],'rail %.1f route %.1f'%(v.rail.h[i],r.axe.h[q]),v.rail.G[i])
