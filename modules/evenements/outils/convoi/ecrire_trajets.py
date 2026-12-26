import json; from trajets import *
LISTE='sentinelle-belcourt sentinelle-port sentinelle-radio sentinelle-mirage sentinelle-tcherno_n sentinelle-valmont silo-port gaz-marbois radio-valmont mirage-port phare-clairval gaz_e-phare belcourt-gaz'.split()
# chaussées de campagne : hors des villes ; ouvrages et passages à niveau
CAMP=np.zeros(len(N),bool); i=0
for b in F['bandes']:
    if b['t']!='c': continue
    p,q=pts(b); s=np.hypot(np.diff(p[:,0]),np.diff(p[:,2])).sum(); n=max(2,int(round(s/2))+1); CAMP[i:i+n]='j' in b; i+=n
rail=np.array(RES['rail']['points'])[:,[0,2]]; OUV=[]
for r in RES['routes']:
    for o in r.get('ouvrages',()): OUV.append(o)
PORTES=np.array([(p['x'],p['z']) for p in RES['portes']])
def catmull(P,u):
    i=np.clip(np.floor(u).astype(int),0,len(P)-2); f=(u-i)[:,None]; g=lambda k: P[np.clip(i+k,0,len(P)-1)]
    a,b,c,d=g(-1),g(0),g(1),g(2); return .5*((2*b)+(-a+c)*f+(2*a-5*b+4*c-d)*f**2+(-a+3*b-3*c+d)*f**3)
L={k:proche(*v) for k,v in PTS.items()}; out=[]; tot=0
for l in LISTE:
    for a,b in (l.split('-'),l.split('-')[::-1]):
        ids=chemin(L[a],L[b])[0]; X,d,mal,kap,C,La,o,J=tracer(ids); n=int(round(d[-1]/4)); s=np.linspace(0,d[-1],n+1); K=np.stack([np.interp(s,d,X[:,i]) for i in range(3)],1)
        R=catmull(K,d/d[-1]*n); err=np.hypot(R[:,0]-X[:,0],R[:,2]-X[:,2]).max()
        # où s'arrêter : campagne, presque droit, presque plat, loin d'une voie ferrée, d'un pont et d'une porte de ville, sur 40 m derrière le premier véhicule et 8 devant
        dn=np.array([np.min(np.where(CAMP,0,1e3)+np.hypot(N[:,0]-x,N[:,2]-z)) for x,_,z in X[::4]]); camp=np.repeat(dn<4,4)[:len(X)]
        dr=np.repeat([np.hypot(rail[:,0]-x,rail[:,1]-z).min() for x,_,z in X[::4]],4)[:len(X)]; dp=np.repeat([np.hypot(PORTES[:,0]-x,PORTES[:,1]-z).min() for x,_,z in X[::4]],4)[:len(X)]
        pont=np.zeros(len(X),bool)
        for q in OUV: u,v=(X[:,2],X[:,0]) if q['axe']=='x' else (X[:,0],X[:,2]); pont|=(np.abs(u-q['c'])<14)&(v>q['a']-22)&(v<q['b']+22)
        pente=np.abs(G(np.gradient(X[:,1],d),4)); bon=camp&(dr>45)&(dp>70)&~pont&(kap<1/28.)&(pente<.11)&~mal; g=np.ones(len(X),bool)
        for k in range(-7,35): g&=np.roll(bon,k)
        g[:60]=False; g[-60:]=False; w=np.where(g)[0]; I=[(int(d[q[0]]),int(d[q[-1]])) for q in np.split(w,np.where(np.diff(w)>1)[0]+1) if len(q)>=4] if len(w) else []
        # trous de plus de 280 m (villes, montagne) : le moins mauvais endroit, jamais sur une voie ferrée, un pont ou un passage étroit entre deux obstacles
        etroit=np.abs(o)<.0; pen=np.where((dr<32)|pont|(dp<16),1e4,0)+mal*60+np.clip(kap*28-1,0,9)*25+np.clip(pente/.11-1,0,9)*25+np.where(camp,0,8)+np.where(La<8,6,0); pen=np.maximum.reduce([np.roll(pen,k)*(1 if k<20 else .5) for k in range(-6,30,4)]); fin=float(d[-1])
        while True:
            B=[(0,40)]+sorted(I)+[(int(fin)-40,int(fin))]; g_=[(B[k][1],B[k+1][0]) for k in range(len(B)-1) if B[k+1][0]-B[k][1]>280]; ch=False
            for u,v in g_:
                m0=max(u+60,min(v-60,u+140)); m1=min(v-40,u+270); k=np.arange(int(m0),max(int(m0)+1,int(m1))); k=k[(k>60)&(k<len(X)-60)]
                if not len(k): continue
                q=k[np.argmin(pen[k]+np.abs(k-(u+215))*.05)]
                if pen[q]>=5e3:
                    k=np.arange(max(61,int(u)+40),min(len(X)-61,int(v)-30)); q=k[np.argmin(pen[k])] if len(k) else q
                if pen[q]>=5e3 or any(abs(q-t[0])<4 for t in I): continue
                I.append((int(d[q]),int(d[q])+3)); ch=True
            if not ch: break
        I=sorted(I)
        nv=[]; w=np.where(dr<4)[0]
        for q in (np.split(w,np.where(np.diff(w)>8)[0]+1) if len(w) else []): nv.append(int(d[q[np.argmin(dr[q])]]))
        if kap.max()>1/3.: print(a,b,'ECARTE : virage trop serre'); continue
        cm=np.round(K*100).astype(int); dl=np.concatenate([cm[:1],np.diff(cm,axis=0)]); out.append({'nom':f'{a}>{b}','p':dl.ravel().tolist(),'ok':[v for t in I for v in t],'rail':nv}); tot+=d[-1]
        trou=max([I[0][0] if I else 9999]+[I[k+1][0]-I[k][1] for k in range(len(I)-1)]+[int(d[-1])-I[-1][1]]); print(f'{a}>{b}',round(d[-1]),'m gene',int(mal.sum()),'rayon',round(1/kap.max(),1),'erreur %.2f'%err,'arrets',len(I),'intervalles',sum(v-u for u,v in I),'m, plus grand trou',trou,'rail',nv)
J_=json.dumps({'reseau':F['reseau'],'pas':4,'trajets':out},separators=(',',':')); open('trajets.json','w').write(J_+'\n'); import gzip; print(len(J_),'octets,',len(gzip.compress(J_.encode())),'compresses',round(tot/1000),'km')
