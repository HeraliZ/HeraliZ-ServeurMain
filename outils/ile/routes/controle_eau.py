from completer import *
r,d=relire(); sol=r.sol
for a in r.aretes:
    P=a['P']; e=sol.masque(sol.mer,P)|sol.masque(sol.riv,P); L,n=nd.label(e); g=[((q[0].stop-q[0].start)*2,tuple(int(v) for v in P[(q[0].start+q[0].stop)//2])) for q in nd.find_objects(L)]; g=[q for q in g if q[0]>=22]
    y=sol.lire(P,2); gz,gx=np.gradient(sol.flou(4)); s=np.hypot(sol.masque(gx,P),sol.masque(gz,P))
    if g or (s>.8).mean()>.12: print(a['id'],a['nom'],a['de'],a['vers'],'eau',g,'raide %.0f%%'%(100*(s>.8).mean()))
