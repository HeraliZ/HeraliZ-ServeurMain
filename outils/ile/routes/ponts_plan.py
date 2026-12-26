"""Inventaire des ponts de route : pour chacun, rive à rive, angle avec les axes, terrain et eau autour (image de contrôle)."""
import sys,json; sys.path[:0]=['atelier/ile','atelier/ile/routes']
import numpy as np, assembler as AS, appliquer as AP, pickle
AS.R.charger(); T=AS.lire_terrain(); V=AS.lire_villes(); voies=[dict(q,ville=n) for n,l,*_ in V for q in l]; res=json.loads((AS.ICI/'routes/reseau.json').read_text())
v=AP.chantier(T,{'general':res,'villes':voies},(0,0,40,40)); o=[]
for j,r in enumerate(v.routes):
    for p0,p1 in r.ponts:
        P=r.axe.P[p0:p1+1]; e=v.eau_sous(P); so=v.sous(P); d=P[-1]-P[0]; L=(p1-p0)*.5; t=d/max(1e-9,np.hypot(*d)); an=np.degrees(np.arctan2(min(abs(t)),max(abs(t))))
        o.append(dict(j=j,nom=r.nom,genre=r.genre,general=j<len(res['routes']),p0=int(p0),p1=int(p1),n=r.axe.n,L=L,c=[float(q) for q in P[len(P)//2]],angle=float(an),axe='x' if abs(t[0])>abs(t[1]) else 'z',eau=float((e>-90).mean()*L),h=float(r.axe.h[(p0+p1)//2]),creux=float((r.axe.h[p0:p1+1]-so).max()),h0=float(r.axe.h[p0]),h1=float(r.axe.h[p1]),surf=float(e.max())))
json.dump(o,open(AS.CACHE/'ponts_plan.json','w'))
for i,q in enumerate(o): print(i,q['nom'],q['genre'][:5],'L%.0f'%q['L'],'c %d %d'%tuple(q['c']),'axe',q['axe'],'angle %.0f'%q['angle'],'eau %.0f'%q['eau'],'h %.1f/%.1f/%.1f'%(q['h0'],q['h'],q['h1']),'creux %.0f'%q['creux'],'surf %.0f'%q['surf'],'bout %d/%d'%(q['p0'],q['n']-q['p1']))
