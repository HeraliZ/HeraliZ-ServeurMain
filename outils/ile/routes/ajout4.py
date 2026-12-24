from completer import *
r,d=relire(); c=np.array([-907,1588.]); k=[a for a in r.aretes if a['nom']=='C10'][0]; print('C10',k['P'][0],k['P'][-1])
for a in r.aretes:
    D=np.hypot(*(a['P']-c).T)
    if D.min()<120 and a['nom']!='C10': i=int(D.argmin()); print(a['nom'],round(D.min()),a['P'][i],i,len(a['P']))
r.aretes=[a for a in r.aretes if a['nom']!='C10']
for i,a in enumerate(r.aretes): a['id']=i
r.finir(); r.controle(); ecrire(r,ICI/'reseau.json'); print(len(r.aretes),'tronçons')
