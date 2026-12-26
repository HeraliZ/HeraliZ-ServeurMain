"""composer.py <nom> [sortie.png] : assemble les passes cuites en une image : couleur, creux et lumière du haut, relief, reflets peints, pochoirs, coulures, vitres."""
import os
import sys,numpy as np; from PIL import Image; from scipy import ndimage as nd
D=os.environ.get('SORTIE','sortie')+'/'; nom=sys.argv[1]; z=np.load(D+nom+'.npz'); f=lambda k: z[k].astype(np.float32)
c=f('couleur')[...,:3]; a=f('couleur')[...,3]>.5; H,W=a.shape; n1=f('normale')[...,:3]*2-1; n0=f('normale0')[...,:3]*2-1; li=f('lumiere')[...,:3].mean(-1); ru=f('rugosite')[...,0]; em=f('emission')[...,:3]; p=f('place')[...,:3]
def norm(v): return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-4)
n1,n0=norm(n1),norm(n0); li=nd.median_filter(li,3); ref=np.percentile(li[a],88); li=np.clip(li/ref,0,1.25)
# éclats : le long des arêtes, seulement là où ça frotte, en plaques irrégulières (forme prise à une vraie tôle peinte) ; ailleurs l'arête est à peine polie
from usure import ZONES,OTER
MAT=os.environ.get('MATIERES','matieres')+'/'; import glob
def br3(P,e,g):
    q=P/e; b=np.floor(q); d=q-b; d=d*d*(3-2*d); b=b.astype(np.int64); s=0
    for i in (0,1):
        for j in (0,1):
            for k_ in (0,1):
                n=((b[...,0]+i)*374761393+(b[...,1]+j)*668265263+(b[...,2]+k_)*2147483647+g*1274126177)&0xFFFFFFFF; n=((n^(n>>13))*1274126177)&0xFFFFFFFF; n=((n^(n>>16))&0xFFFF)/65535.
                s=s+n*np.where(i,d[...,0],1-d[...,0])*np.where(j,d[...,1],1-d[...,1])*np.where(k_,d[...,2],1-d[...,2])
    return s.astype(np.float32)
li_=lambda a_,b_,x_: (lambda q: q*q*(3-2*q))(np.clip((x_-a_)/(b_-a_),0,1))
P=p*[1,1,1]; P=P.astype(np.float32); P[...,1]=np.abs(P[...,1]) if nom!='x' else P[...,1]; ar=f('aretes'); fine,large,creu=ar[...,0],ar[...,1],ar[...,2]; ident=np.rint(f('ident')[...,0]*64).astype(int); noms=[str(q) for q in z['matieres']]; est=lambda *q: np.isin(ident,[noms.index(x) for x in q if x in noms])&a
photo=np.asarray(Image.open(sorted(glob.glob(MAT+'PaintedMetal014/*_Color.jpg'))[0]).convert('RGB'),np.float32)/255; ecl=nd.gaussian_filter(np.clip((photo[...,0]-photo[...,2]-.04)/.12,0,1),1.5); hp,wp=ecl.shape
ax=np.abs(n0).argmax(-1); U=np.where(ax==0,p[...,1],p[...,0]); V_=np.where(ax==2,p[...,1],p[...,2]); q_=ecl[((V_/.50)%1*hp).astype(int)%hp,((U/.50)%1*wp).astype(int)%wp]
zo=np.zeros((H,W),np.float32)
for x0,x1,y0,y1,z0,z1,fo in ZONES[nom]:
    d=np.maximum.reduce([x0-P[...,0],P[...,0]-x1,y0-P[...,1],P[...,1]-y1,z0-P[...,2],P[...,2]-z1]); zo=np.maximum(zo,fo*li_(.06,-.05,d))
g1,g2,g3=br3(P,.17,1),br3(P,.052,2),br3(P,.021,3); roue_=np.zeros((H,W),bool); RO=z['roue']; roue_=p[...,1]>20
zo=np.where(roue_&est('jante2'),.62,zo); pl=li_(.50,.66,.62*g1+.38*g2)*zo
ep_=li_(.05,.30,large); e1=ep_*pl*(.45+1.1*q_+.35*g3); ap=li_(.36,.50,e1); me=li_(.50,.72,e1*li_(.25,.60,.5*g2+.5*g3)*1.5)
pe=est('peau','jante2','dedans'); no=est('noir2','plast2'); ac=est('acier2','chassis')
s2=lambda h: np.array([((v/255+.055)/1.055)**2.4 if v/255>.04045 else v/255/12.92 for v in (int(h[i:i+2],16) for i in (1,3,5))],np.float32)
def pose(c,m,k,h,vari=.25): h_=s2(h)*(1+vari*(g3-.5)*2)[...,None]; return np.where(m[...,None],c*(1-k[...,None])+h_*k[...,None],c)
c=np.where((pe|no)[...,None],c*(1+.16*li_(.03,.25,fine)*(.35+.9*g1))[...,None],c)                      # arête polie, en fondu
c=pose(c,pe,ap,'#6d4127'); c=pose(c,pe,me,'#85827a'); c=pose(c,no,li_(.40,.62,e1)*.8,'#6f6d67'); c=pose(c,ac,li_(.04,.30,fine)*(.15+.55*g1),'#a29d91'); c=pose(c,est('bois2'),li_(.05,.3,fine)*.5*g1,'#c9a878'); c=pose(c,est('cuir2'),li_(.05,.3,large)*.6*g1,'#8a6a48')
c=np.where(est('toile2')[...,None],c*np.array([.74,.84,.80]),c)      # bâche : kaki passé, pas moutarde
ru=np.where(pe&(me>.5),.4,ru); rel_ecl=-.0*ap
# pochoirs et coulures : seulement là où ils sont posés sur la surface vue
if 'd_part' in z:
    dp=f('d_place'); k=np.clip(f('d_part')[...,0],0,1)*(dp[...,3]>.5)*(np.linalg.norm(dp[...,:3]-p,axis=-1)<.006)
    for x0,x1,y0,y1,z0,z1 in OTER.get(nom,()): k=np.where((P[...,0]>x0)&(P[...,0]<x1)&(P[...,1]>y0)&(P[...,1]<y1)&(P[...,2]>z0)&(P[...,2]<z1),0,k)      # texte coupé par une autre pièce
    c=c*(1-k[...,None])+f('d_couleur')[...,:3]*k[...,None]
    ru=ru*(1-k)+.8*k
# clarté : une peinture mate au soleil, creux colorés (jamais noirs)
L=np.array([.38,-.30,.88]); L/=np.linalg.norm(L); av=np.abs(n0[...,1:2]); L1=np.array([.38,0,.92]); L1/=np.linalg.norm(L1)
haut=lambda n: n[...,0]*.30+n[...,2]*.95; rel=haut(n1)-haut(n0)
# reflet peint : ciel vu de biais sur les surfaces lisses, liseré clair en haut des formes
cote=np.sqrt(n1[...,0]**2+n1[...,1]**2); ciel=np.clip(n1[...,2]*.5+.5,0,1)**2; br=np.clip(1-ru,0,1); refl=br*(.10*ciel+.16*np.clip(haut(n1),0,1)**10)
om=np.clip(li,0,1.25)**.80; teinte=np.stack([om**1.02,om,om**.94],-1)*.0+om[...,None]; ombre=np.array([.86,.94,1.12]); w=np.clip(1-om,0,1)[...,None]; teinte=teinte*(1-w*.35+w*.35*ombre)
o=c*(.10+1.02*teinte)*np.clip(1+1.25*rel,.45,1.7)[...,None]+refl[...,None]*np.array([.92,.97,1.0])*om[...,None]*.55+em*1.6
# exposition et mordant
lum=(o*[.2126,.7152,.0722]).sum(-1); G=float(sys.argv[3]) if len(sys.argv)>3 else 1.42; o=o*G; g=o.mean(-1,keepdims=True); o=np.clip(g+(o-g)*1.16,0,None); o=o/(1+.18*o); s=np.where(o<=.0031308,12.92*o,1.055*np.power(np.maximum(o,1e-6),1/2.4)-.055)
fl=nd.gaussian_filter(s,(1.1,1.1,0)); s=np.clip(s+.42*(s-fl),0,1); img=np.dstack([s,np.where(a,1.,0.)])
# marges : la couleur la plus proche, pour les réductions
i=nd.distance_transform_edt(~a,return_distances=False,return_indices=True); 
for q in range(3): img[...,q]=np.where(a,img[...,q],img[...,q][tuple(i)])
img[...,3]=1.
# vitres
rng=np.random.default_rng(5)
def bruit(h,w,e,g): r=np.random.default_rng(g).random((max(3,int(h/e)+3),max(3,int(w/e)+3))); return nd.zoom(r,(h/(r.shape[0]-1)+.01,w/(r.shape[1]-1)+.01),order=3)[:h,:w]
for j,V in enumerate(z['verres']):
    q=V; x0,y0=np.floor(q.min(0)).astype(int)-1; x1,y1=np.ceil(q.max(0)).astype(int)+2; yy,xx=np.mgrid[y0:y1,x0:x1]+.5; e=np.full(xx.shape,1e9); sg=0
    P=[tuple(v) for v in q]; ar=sum(P[k][0]*P[(k+1)%len(P)][1]-P[(k+1)%len(P)][0]*P[k][1] for k in range(len(P)))
    for k in range(len(P)):
        (ax,ay),(bx,by)=P[k],P[(k+1)%len(P)]; l=np.hypot(bx-ax,by-ay)
        if l<1e-3: continue
        e=np.minimum(e,np.sign(ar)*((bx-ax)*(yy-ay)-(by-ay)*(xx-ax))/l)
    t=min(y1-y0,x1-x0); u=(xx-x0)/(x1-x0); v=(yy-y0)/(y1-y0); b1=bruit(*xx.shape,max(4,t*.22),j*7+1); b2=bruit(*xx.shape,max(2,t*.05),j*7+2); lisse=lambda a_,b_,x_: np.clip((x_-a_)/(b_-a_),0,1)**2*(3-2*np.clip((x_-a_)/(b_-a_),0,1))
    A=.15+.03*b1; C=np.ones(xx.shape+(3,))*np.array([.44,.56,.54])
    d=(xx-x0)*.55+(yy-y0)*.83; dm=(x1-x0)*.55+(y1-y0)*.83
    for m,l,fo in ((.36,.075,.27),(.475,.018,.20),(.78,.040,.13)): r=lisse(l+.012,l-.012,np.abs(d/dm-m))*fo*(.75+.5*b1); C=C*(1-r[...,None]/(A+r)[...,None])+np.array([.90,.95,.97])*(r/(A+r))[...,None]; A=A+r
    po=np.clip(lisse(t*.20,0,e)*.75+lisse(.0,1.,b1-.25)*.10,0,1)*(.45+.8*b2); po=np.clip(po,0,.75); C=C*(1-(po/(po+A))[...,None])+np.array([.60,.50,.35])*(po/(po+A))[...,None]; A=np.clip(A+po*.9*(1-A),0,.86)
    Y=np.clip(yy.astype(int),0,H-1); X=np.clip(xx.astype(int),0,W-1); ok=e>-1.5; img[Y[ok],X[ok],:3]=C[ok]; img[Y[ok],X[ok],3]=A[ok]
u8=(np.clip(img,0,1)*255+.5).astype(np.uint8); s_=sys.argv[2] if len(sys.argv)>2 and sys.argv[2]!='-' else D+nom+'.png'; Image.fromarray(u8).save(s_,optimize=True)
m=u8[a][:,:3].astype(int); mx,mn=m.max(1),m.min(1); print(nom,'%dx%d'%(W,H),'clarte',m.mean().round(),'saturation',np.where(mx>0,(mx-mn)*255/np.maximum(mx,1),0).mean().round(),'memoire Mo',round(W*H*4*4/3/1e6,1),'plein',round(a.mean(),2))
