#!/usr/bin/env python3
"""Réseau des routes de l'île : quelles routes, par où elles passent. Écrit reseau.json (routes, portes des zones, gares, voie ferrée) et l'image de contrôle.

    $PY trace.py            (relit le terrain, le plan et la voie ferrée ; tout est recalculé : environ une minute)
"""
import json,sys,time,math,zlib; sys.path.insert(0,'atelier/ile/routes')
from sol import *; from chemin import *; from courbes import *; import rail_trace as RT
from PIL import ImageDraw,ImageFont
# classe : demi-chaussée, rayon mini en plaine et en montagne, pente maxi du tracé, ondulation (amplitude, longueur)
CLASSES={'nationale':dict(l=4.5,R=70,Rm=32,p=.07,o=(5.0,150)),'departementale':dict(l=3.5,R=45,Rm=18,p=.08,o=(6.0,120)),'piste':dict(l=3,R=50,Rm=25,p=.08,o=(8.0,150)),'chemin':dict(l=2,R=18,Rm=9,p=.115,o=(4.0,70)),'neige':dict(l=3,R=45,Rm=20,p=.09,o=(6.0,120))}
# lieux à moi : bouts de route au bord de l'eau, gares sans ville, deux bouts de la couronne du barrage
MIENS=[dict(id='embarcadere_labo',nom='Embarcadère du labo',x=1530,z=1440,r=12),dict(id='gare_lac',nom='Gare du lac',x=95,z=886,r=10),dict(id='cap_glace',nom='Cap de glace',x=-930,z=-1200,r=12),
       dict(id='toundra_est',nom='Toundra de l\'est',x=900,z=-1500,r=16),dict(id='toundra_ouest',nom='Toundra de l\'ouest',x=-1000,z=-1400,r=16),
       dict(id='barrage_o',nom='Barrage, rive ouest',x=372,z=-77,r=6),dict(id='barrage_e',nom='Barrage, rive est',x=516,z=-85,r=6),dict(id='pt_prison_a',nom='',x=1288,z=-862,r=4),dict(id='pt_prison_b',nom='',x=1486,z=-962,r=4)]
LIEU={**PL.ZONE,**{m['id']:m for m in MIENS}}; HAM={h['id'] for h in PL.HAMEAUX}; VILLE={z['id'] for z in PL.ZONES}; PASSE=HAM|{'cap_glace','pt_prison_a','pt_prison_b','toundra_ouest'}
DIRECT={('pt_prison_a','pt_prison_b')}                                 # grand pont : ligne tendue d'une rive à l'autre
# (nom, classe, étapes) : on traverse les hameaux, on s'arrête aux portes des zones
LIAISONS=[('N1','nationale',['tcherno','clairval']),('N2','nationale',['clairval','valdoree','valmont']),('N3','nationale',['valmont','port']),('N4','nationale',['port','marbois']),
 ('N7','nationale',['clairval','vertigny','mirage']),('N5','nationale',['vertigny','hautecol','aerodrome']),('N6','nationale',['clairval','fontclaire','gaz']),('N8','nationale',['gaz','radio']),('N9','nationale',['tcherno','valmont']),
 ('N10','nationale',['hautecol','base_sentinelle']),('N11','nationale',['aerodrome','belcourt']),
 ('D3','departementale',['marbois','mine','la_combe','rochebrune','les_etangs','saint_aubert','vertigny']),('D1','departementale',['mirage','oasis_sud','rive_est','radio']),('D11','departementale',['fontclaire','montoire','rive_est']),
 ('D4','departementale',['belcourt','bois_noir','rochebrune']),('D12','departementale',['marbois','bois_noir']),('D13','departementale',['rochebrune','valdoree']),('D2','departementale',['belcourt','silo']),('D9','departementale',['silo','marbois']),
 ('D5','departementale',['tcherno','lavandou','phare']),('D6','departementale',['port','lavandou']),('D7','departementale',['base_sentinelle','pt_prison_a','pt_prison_b','prison']),('D8','departementale',['tcherno','casse']),
 ('D10','departementale',['saint_aubert','barrage_o']),('D10','departementale',['barrage_e','hautecol']),('D14','departementale',['clairval','les_etangs']),('D15','departementale',['clairval','saint_aubert']),('D16','departementale',['montoire','carriere','vertigny']),('D17','departementale',['pont_rouge','tcherno']),
 ('P1','piste',['mirage','base_sentinelle']),('P2','piste',['oasis_sud','carriere']),
 ('C1','chemin',['les_etangs','bunker_bois','rochebrune']),('C2','chemin',['bois_noir','observatoire']),('C3','chemin',['hautecol','bunker_pic']),('C4','chemin',['fontclaire','gare_lac','camping','pont_rouge']),
 ('C6','chemin',['marbois','epave_avion']),('C7','chemin',['aerodrome','ferme_vent']),('C8','chemin',['base_sentinelle','ferme_vent']),('C9','chemin',['radio','embarcadere_labo']),('C10','chemin',['lavandou','epave']),('C11','chemin',['montoire','casse']),('C12','chemin',['chateau','port']),
 ('G1','neige',['arctique','toundra_est']),('G2','neige',['arctique','toundra_ouest','cap_glace','belcourt'])]
class Reseau:
    def __init__(s,sol,voie):
        s.sol,s.v=sol,voie; s.G=Grille(sol); s.aretes=[]; s.pts=np.empty((0,2)); s.qui=[]; s.gare_mask()
        n=s.G.n; zz,xx=np.mgrid[0:n,0:n]; s.X=(xx+.5)*s.G.pas-2048; s.Z=(zz+.5)*s.G.pas-2048
    def gare_mask(s):
        """Coût autour de la voie : on la croise franchement, on ne la longe pas, et jamais dans une gare."""
        G=s.G; c=np.ones((G.n,G.n)); P=s.v.P; zz,xx=np.mgrid[0:G.n,0:G.n]; T=cKDTree(P); Q=np.stack([(xx+.5)*G.pas-2048,(zz+.5)*G.pas-2048],-1); d,i=T.query(Q); tun=s.v.G[i]=='P'
        c[(d<16)&~tun]=3.0; c[(d<34)&(d>=16)&~tun]=1.6
        for g in s.v.gares:
            q=Q-[g.x,g.z]; l=np.abs(q@g.t); w=(q[...,0]*-g.t[1]+q[...,1]*g.t[0])*g.cote; c[(l<104)&(w>-16)&(w<14)]=60.0; c[(l<34)&(w>=14)&(w<34)]=14.0
        s.crail=c
    def cout(s,a,b,passe=()):
        G=s.G; c=G.cout*s.crail; X,Z=s.X,s.Z
        for z in PL.ZONES+PL.LIEUX+PL.HAMEAUX:
            if z['id'] in(a,b) or z['id'] in passe: continue
            r=z['r']+(24 if z['r']>100 else 10); d=np.hypot(X-z['x'],Z-z['z']) if z['id']!='aerodrome' else np.maximum(np.abs(X-z['x'])-330,np.abs(Z-z['z'])-165)+r
            c[d<r]*=9.0 if z['id'] not in HAM else 2.5
        if len(s.pts):
            T=cKDTree(s.pts); d,_=T.query(np.stack([X,Z],-1),distance_upper_bound=60); c=np.where(d<9,c*.30,np.where(d<44,c*1.9,c))   # reprendre une route existante, ou s'en écarter
        return c
    def chemin(s,a,b,classe,passe=()):
        A,B=LIEU[a],LIEU[b]; C=CLASSES[classe]
        P,g=s.G.aller((A['x'],A['z']),(B['x'],B['z']),C['p'],ray=9,cout=s.cout(a,b,passe),ktour=30 if classe!='chemin' else 14,kpente=1.4,klat=5.0 if classe!='chemin' else 2.5,amax=1.05)
        if len(P): P=np.concatenate([[[A['x'],A['z']]],P[1:-1] if len(P)>3 else P,[[B['x'],B['z']]]])
        return P
    def dehors(s,P,z):
        if z['id'] in PASSE: return np.ones(len(P),bool)
        if z['id']=='aerodrome': return np.maximum(np.abs(P[:,0]-z['x'])/320,np.abs(P[:,1]-z['z'])/150)>1
        return np.hypot(P[:,0]-z['x'],P[:,1]-z['z'])>z['r']*(.96 if z['r']>100 else .8)
    def itineraire(s,nom,classe,et):
        k=0
        while k<len(et)-1:                                               # d'une ville à la suivante, en traversant les hameaux
            m=k+1
            while m<len(et)-1 and et[m] in PASSE: m+=1
            Q=None; deb=k
            for h in range(k,m):
                a,b=et[h],et[h+1]; P=np.array([[LIEU[a]['x'],LIEU[a]['z']],[LIEU[b]['x'],LIEU[b]['z']]],float) if (a,b) in DIRECT else s.chemin(a,b,classe,et)
                if not len(P): print('PAS DE CHEMIN',a,b); Q=None; deb=h+1; continue
                P=reechantillonner(P,4.0)
                if Q is not None:                                        # demi-tour dans le hameau : la route s'y arrête, l'autre repart plus loin
                    i=min(len(P)-1,14); j=min(len(Q)-1,14); u=P[i]-P[0]; v=Q[-1]-Q[-1-j]; c=(u@v)/max(1e-9,np.hypot(*u)*np.hypot(*v)); D,_=cKDTree(Q).query(P[6:40]) if len(P)>8 else (np.array([99.]),0)
                    if c<-.25 or (D<13).mean()>.35: s.poser(Q,nom,classe,et[deb],a,et[deb:h+1]); Q=None; deb=h
                Q=P if Q is None else np.concatenate([Q,P[1:]])
            if Q is not None: s.poser(Q,nom,classe,et[deb],et[m],et[deb:m+1])
            k=m
    def coupe(s,P,z):
        """Indices de P gardés hors de la zone z (P part de z). Une grande eau à passer dans la zone est à nous : le pont est compris."""
        d=s.dehors(P,z); k=int(np.argmax(d)) if d.any() else len(P)
        if z['id'] in('port','belcourt','prison','tcherno'):
            e=(s.sol.masque(s.sol.mer,P)|s.sol.masque(s.sol.riv,P)); n=np.flatnonzero(e[:k+12])
            if len(n)>=3: k=min(k,max(0,int(n[0])-7))
        return k
    def poser(s,P,nom,classe,a,b,et):
        A,B=LIEU[a],LIEU[b]; P=reechantillonner(P,4.0); k0=max(0,s.coupe(P,A)-1); k1=len(P)-max(0,s.coupe(P[::-1],B)-1)
        if k1-k0<5: return
        P=P[k0:k1]; n=len(P)
        if len(s.pts): D,K=cKDTree(s.pts).query(P); pris=D<14
        else: D=np.full(n,1e9); K=np.zeros(n,int); pris=np.zeros(n,bool)
        k=0
        while k<n:
            if pris[k]: k+=1; continue
            e=k
            while e+1<n and not pris[e+1]: e+=1
            if (e-k)*4>=40: s.ajouter(P[k:e+1],classe,nom,a if k==0 else None,b if e==n-1 else None,None if k==0 else s.jonction(P,k,-1,K),None if e==n-1 else s.jonction(P,e,1,K),et)
            k=e+1
    def jonction(s,P,k,sens,K):
        """Point de raccord sur la route existante, abordé d'équerre : (point, normale, arête, indice)."""
        q=int(K[k]); J=s.pts[q]; ar,i=s.qui[q]; A=s.aretes[ar]['P']; t=A[min(i+3,len(A)-1)]-A[max(i-3,0)]; t=t/max(1e-9,np.hypot(*t)); n=np.array([-t[1],t[0]]); m=P[min(max(k-sens*7,0),len(P)-1)]
        if (m-J)@n<0: n=-n
        return J,n,ar,i
    def ajouter(s,Q,classe,nom,a,b,j0,j1,et):
        C=CLASSES[classe]; Q=np.asarray(Q,float)
        def bout(Q,j):                                                   # arrive perpendiculairement
            J,n,_,_=j; d=(Q-J)@n; k=int(np.argmax(np.abs(d)>26)) if (np.abs(d)>26).any() else min(6,len(Q)-2); return np.concatenate([[J,J+n*7,J+n*14],Q[k:]])
        if j0: Q=bout(Q,j0)
        if j1: Q=bout(Q[::-1],j1)[::-1]
        Q=reechantillonner(Q,2.0); n=len(Q); fixe=np.zeros(n,bool); fixe[0]=fixe[-1]=True
        if j0: fixe[:6]=True
        if j1: fixe[-6:]=True
        for h in et[1:-1]:                                               # on passe par le coeur des hameaux
            d=np.hypot(*(Q-[LIEU[h]['x'],LIEU[h]['z']]).T); k=int(np.argmin(d)); fixe[k]|=d[k]<6
        am,lo=C['o']; u=np.arange(n)*2.0; ph=(zlib.crc32((nom+str(len(s.aretes))).encode())%1000)/1000*6.28; T=tangentes(Q,4); N=np.stack([-T[:,1],T[:,0]],1); f=np.clip(np.minimum(u,u[::-1])/60,0,1)
        r0=rayons(nd.gaussian_filter1d(Q,12,axis=0,mode='nearest'),2.0,16.0); droit=nd.gaussian_filter1d(np.clip((r0-150)/400,0,1),12)   # ondulation douce : jamais de longue ligne droite
        k=np.flatnonzero(fixe); f=np.minimum(f,np.clip(np.abs(np.arange(n)[:,None]-k[None]).min(1)*2.0/40,0,1)); Q0=Q; Q=Q+N*((np.sin(u/lo*2*np.pi*.5+ph)+.55*np.sin(u/lo*2*np.pi*1.13+2.1*ph))*am*f*droit)[:,None]
        gz=nd.map_coordinates(np.hypot(s.G.gx,s.G.gz),[(Q[:,1]+2048)/8-.5,(Q[:,0]+2048)/8-.5],order=1); Rl=C['Rm']+(C['R']-C['Rm'])*np.clip(1-(nd.gaussian_filter1d(gz,8)-.10)/.22,0,1)
        kw=dict(longueur=11 if classe!='chemin' else 7,ferme=False,pas=2.0,tours=26); P=tendre(Q,fixe,C['R'],rayon_local=Rl,**kw)
        # la voie ferrée se coupe d'équerre (à 35° près)
        D,I=s.v.axe.arbre.query(P); m=np.flatnonzero(D<2.2); chg=False
        for gr in (np.split(m,np.flatnonzero(np.diff(m)>10)+1) if len(m) else []):
            q=int(gr[np.argmin(D[gr])]); i=int(I[q])
            if s.v.G[i]=='P' or q<9 or q>n-10: continue
            t=s.v.axe.T[i]; r=P[min(q+3,n-1)]-P[max(q-3,0)]; r/=max(1e-9,np.hypot(*r)); w=np.array([-t[1],t[0]]); w=w if w@r>0 else -w; c=w@r
            if c<.82: r=r+w*(.9-c)*2.0; r/=np.hypot(*r); X=s.v.P[i]; k=np.arange(-6,7); P[q-6:q+7]=X+r[None]*k[:,None]*2.0; fixe[q-6:q+7]=True; Q=Q.copy(); Q[q-6:q+7]=P[q-6:q+7]; chg=True
        if chg: P=tendre(np.where(fixe[:,None],Q,P),fixe,C['R'],rayon_local=Rl,**kw)
        P=reechantillonner(P,2.0); i=len(s.aretes); s.aretes.append(dict(id=i,nom=nom,classe=classe,P=P,de=a,vers=b,j0=j0 and (j0[2],j0[3]),j1=j1 and (j1[2],j1[3])))
        s.pts=np.concatenate([s.pts,P]); s.qui+=[(i,k) for k in range(len(P))]
    # -------------------------------------------------------------------------------- traversées, portes, contrôle
    def finir(s):
        s.portes=[]
        for a in s.aretes:
            P=a['P']; a['traversees']=[]
            for h in PL.HAMEAUX:
                d=np.hypot(P[:,0]-h['x'],P[:,1]-h['z'])<h['r']*.92; L,n=nd.label(d)
                for q in nd.find_objects(L):
                    if (q[0].stop-q[0].start)*2>=30: a['traversees'].append([h['id'],q[0].start*2,(q[0].stop-1)*2])
            for bout,z in ((0,a['de']),(-1,a['vers'])):
                if z in VILLE or z in {l['id'] for l in PL.LIEUX+MIENS}:
                    t=P[0]-P[5] if bout==0 else P[-1]-P[-6]; s.portes.append(dict(zone=z,x=round(float(P[bout][0]),1),z=round(float(P[bout][1]),1),cap=round(math.degrees(math.atan2(t[1],t[0])))%360,classe=a['classe'],route=a['nom']))
    def controle(s):
        for a in s.aretes:
            P=a['P']; C=CLASSES[a['classe']]; r=rayons(P,2.0,8.0); n=30; ch=0                                    # plus long tronçon tout droit
            if len(P)>n:
                c=P[n:]-P[:-n]; c/=np.hypot(*c.T)[:,None]; e=np.zeros(len(P)-n)
                for k in range(1,n): v=P[k:len(P)-n+k]-P[:-n]; e=np.maximum(e,np.abs(v[:,0]*c[:,1]-v[:,1]*c[:,0]))
                ch=int((e<.6).sum()*2)
            y=s.sol.lire(P,5); p=np.abs(nd.gaussian_filter1d(np.gradient(y,2.0),6)); a['stat']=dict(L=len(P)*2,Rmin=round(float(r.min())),droit=ch,pente=round(float(np.quantile(p,.95)),3))
def image(s,f,taille=2000,cercles=True):
    im=fond(s.sol,taille); d=ImageDraw.Draw(im); k=taille/4096; q=lambda p:((p[0]+2048)*k,(p[1]+2048)*k); C={'nationale':((190,30,30),6),'departementale':((235,150,20),5),'piste':((250,235,120),5),'chemin':((90,55,25),3),'neige':((255,255,255),4)}
    for z in PL.ZONES+PL.LIEUX+PL.HAMEAUX: x,y,r=(z['x']+2048)*k,(z['z']+2048)*k,z['r']*k; d.ellipse((x-r,y-r,x+r,y+r),outline=(255,255,255) if z['id'] not in HAM else (255,240,150),width=2)
    for a in s.aretes: d.line([q(p) for p in a['P']],fill=(30,30,30),width=C[a['classe']][1]+2)
    for a in s.aretes: c,w=C[a['classe']]; d.line([q(p) for p in a['P']],fill=c,width=w)
    v=s.v
    for i in range(0,v.n,4): d.line([q(v.P[i]),q(v.P[(i+4)%v.n])],fill=(150,40,220) if v.G[i]=='P' else (20,20,20),width=4)
    for g in v.gares: x,y=q((g.x,g.z)); d.rectangle((x-7,y-7,x+7,y+7),fill=(255,230,0),outline=(0,0,0))
    F=ImageFont.truetype(POLICE,18) if POLICE else ImageFont.load_default(18)
    for z in PL.ZONES+PL.LIEUX+PL.HAMEAUX: d.text(((z['x']+2048)*k,(z['z']+2048)*k),z['nom'],fill=(255,255,255) if z['id'] not in HAM else (255,245,170),font=F,anchor='mm',stroke_width=2,stroke_fill=(0,0,0))
    im.save(f,quality=88)
import glob
POLICE=next(iter(glob.glob('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf')+glob.glob('/usr/share/fonts/**/*Sans*Bold.ttf',recursive=True)),None)
def ecrire(s,f):
    v=s.v; o=dict(version=1,terrain=s.sol.source,routes=[dict(id=a['id'],nom=a['nom'],classe=a['classe'],de=a['de'],vers=a['vers'],points=[[round(float(x),2),round(float(z),2)] for x,z in a['P']],traversees=a['traversees'],stat=a.get('stat'),**a.get('opt',{})) for a in s.aretes],portes=s.portes,
        gares=[dict(nom=g.nom,x=g.x,z=g.z,cap=g.cap,cote=g.cote,yquai=int(g.yquai),style=g.style,demi=int(getattr(g,'demi',88))) for g in v.gares],rail=dict(points=[[round(float(x),2),round(float(y),3),round(float(z),2)] for (x,z),y in zip(v.P,v.h)],genre=''.join(v.G)))
    json.dump(o,open(f,'w',encoding='utf8'),ensure_ascii=False,separators=(',',':'))
def tout():
    t=time.time(); sol=Sol(); v=RT.faire(sol); r=Reseau(sol,v); print(sol.source,'voie %.1f s'%(time.time()-t),flush=True)
    for n,c,e in LIAISONS: r.itineraire(n,c,e)
    r.finir(); r.controle(); print('%d tronçons, %.1f km, %.1f s'%(len(r.aretes),sum(len(a['P'])*2 for a in r.aretes)/1000,time.time()-t),flush=True); return r
if __name__=='__main__':
    r=tout(); image(r,ICI/'planches/reseau.jpg'); ecrire(r,ICI/'reseau.json')
    for a in r.aretes: print('%2d %-4s %-14s %-12s %-12s'%(a['id'],a['nom'],a['classe'],a['de'],a['vers']),a['stat'],[t[0] for t in a['traversees']])
