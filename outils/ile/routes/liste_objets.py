import sys,pickle,collections; sys.path[:0]=['atelier/ile']
import numpy as np
P=pickle.load(open('atelier/ile/cache/plan_routes.pkl','rb')); n=P['noms_blocs']; e=P['extra']; c=collections.defaultdict(list)
for i in np.unique(e[:,3]):
    q=n[i].split(':')[-1].split('[')[0]
    if any(w in q for w in ('glissiere','panneau_','poteau_elec','transfo','vehicules','voiture','camion','pick','valise','sac_','sacoche','stripped_spruce_log','jardiniere','abribus')): c[q]+= [tuple(v[:3]) for v in e[e[:,3]==i]]
for k,v in sorted(c.items()): print(k,len(v),[tuple(int(a) for a in q) for q in v[:6]])
