"""Vues de côté et de dessus d'un ou plusieurs ponts : vues_ponts.py sortie nom_route:numéro[:recul] ..."""
import sys,json; sys.path[:0]=['atelier/ile','atelier/ile/routes']
import numpy as np, pickle, assembler as AS, photos as PH, appliquer as AP
P=pickle.load(open(AS.CACHE/'plan_routes.pkl','rb')); L=json.load(open(AS.CACHE/'ponts_liste.json')); l=[]
for q in sys.argv[2:]:
    a=q.split(':'); n=[p for p in L if p['nom']==a[0]][int(a[1])]; rec=float(a[2]) if len(a)>2 else max(16,n['L']*.62); c=np.array(n['c']); t=np.array(n['t']); w=np.array([-t[1],t[0]])*(1 if len(a)<4 else -1); e=c+w*rec+t*rec*.25; d=c-e; la=np.degrees(np.arctan2(-d[0],d[1])); l.append((e[0],e[1],n['y'],la,8,n)); e=np.array(n['a'])-t*4; l.append((e[0],e[1],None,np.degrees(np.arctan2(-t[0],t[1])),7,n))
s=AS.surface(P['T']); o=[]
for x,z,y,la,ta,n in l:
    sol=max(float(s[int(z)+2048,int(x)+2048]),float(P['T']['eau'][int(z)+2048,int(x)+2048])+1); o.append('%f,%f,%f,%f,%f'%(x,z,(max(y+3-float(s[int(z)+2048,int(x)+2048]),sol+2-float(s[int(z)+2048,int(x)+2048])) if y else 1.7),la,ta))
PH.main(sys.argv[1],';'.join(o),P)
