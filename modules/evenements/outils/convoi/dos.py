"""Trie les faces d'un modèle HZV1 : celles dont le dos se voit d'au moins un endroit (bâche ouverte, habitacle, dessous d'aile) passent dans un groupe
« <nom>+ », dessiné des deux côtés ; toutes les autres sont dessinées d'un seul côté, ce qui coûte bien moins cher. Rien n'est ajouté ni retiré.
Usage : python dos.py <entree.bin> <sortie.bin> <nom>          (nom : quatre, camion ou blinde, pour la place des roues)"""
import sys,struct,math,numpy as np,moderngl
ROUES={'quatre':([(1.52,.93),(-1.50,.93)],.52,1.1),'camion':([(2.75,1.02),(-1.35,1.02),(-2.75,1.02)],.60,1.),'blinde':([(2.45,1.04),(1.15,1.04),(-.35,1.04),(-1.75,1.04)],.56,1.)}
def lire(f):
    b=open(f,'rb').read(); p=8; G={}
    for _ in range(struct.unpack_from('<i',b,4)[0]):
        l=struct.unpack_from('<H',b,p)[0]; q=b[p+2:p+2+l].decode(); p+=2+l; piv=struct.unpack_from('<3f',b,p); nv=struct.unpack_from('<i',b,p+12)[0]; p+=16; G[q]=(np.frombuffer(b,np.uint8,24*nv,p).reshape(-1,4,24).copy(),piv); p+=24*nv
    return G
def ecrire(f,G):
    b=b'HZV1'+struct.pack('<i',len(G))
    for n,(B,piv) in G.items(): b+=struct.pack('<H',len(n))+n.encode()+struct.pack('<3f',*piv)+struct.pack('<i',len(B)*4)+B.tobytes()
    open(f,'wb').write(b)
places=lambda B: np.frombuffer(B[:,:,:12].tobytes(),'<f4').reshape(-1,4,3); normales=lambda B: np.frombuffer(B[:,:,20:23].tobytes(),'i1').reshape(-1,4,3).astype(float).mean(1)
def redresser(G):
    n=0
    for k,(B,_) in G.items():
        f=places(B); e=(np.cross(f[:,2]-f[:,0],f[:,3]-f[:,1])*normales(B)).sum(1)<0; B[e]=B[e][:,::-1]; n+=int(e.sum())
    return n
def T(x,y,z): m=np.eye(4); m[:3,3]=(x,y,z); return m
def RY(d): a=math.radians(d); m=np.eye(4); m[0,0]=m[2,2]=math.cos(a); m[0,2]=math.sin(a); m[2,0]=-math.sin(a); return m
def persp(f,a,n,z): t=1/math.tan(math.radians(f)/2); m=np.zeros((4,4)); m[0,0]=t/a; m[1,1]=t; m[2,2]=(z+n)/(n-z); m[2,3]=2*z*n/(n-z); m[3,2]=-1; return m
def look(o,v):
    f=np.array(v,float)-o; f/=np.linalg.norm(f); s=np.cross(f,(0,1,0)); s/=np.linalg.norm(s); u=np.cross(s,f); m=np.eye(4); m[0,:3]=s; m[1,:3]=u; m[2,:3]=-f; return m@T(*[-q for q in o])
def trier(entree,sortie,nom):
    G={}
    for k,(B,p) in lire(entree).items():                                            # déjà trié : on remet ensemble avant de recommencer
        q=k.rstrip('+'); G[q]=(np.concatenate([G[q][0],B]) if q in G else B,p)
    r=redresser(G); c=moderngl.create_standalone_context(backend='egl'); L,H=1400,900
    p=c.program(vertex_shader='#version 330\nin vec3 P; uniform mat4 M; void main(){gl_Position=M*vec4(P,1.);}',fragment_shader='#version 330\nuniform int B; out ivec2 o; void main(){o=ivec2(B+gl_PrimitiveID/2,gl_FrontFacing?1:2);}')
    t=c.texture((L,H),2,dtype='i4'); fb=c.framebuffer([t],c.depth_texture((L,H))); fb.use(); c.enable(moderngl.DEPTH_TEST); base={}; va={}; n=1
    for k,(B,_) in G.items():
        i=(np.arange(len(B))[:,None]*4+np.array([0,1,2,2,3,0])).astype('i4'); va[k]=c.vertex_array(p,[(c.buffer(places(B).astype('f4').tobytes()),'3f','P')],c.buffer(i.tobytes())); base[k]=n; n+=len(B)
    vus=np.zeros(n,bool); ro,ra,e=ROUES[nom]
    for loin in (False,True):
        noms=[k for k in G if k.startswith('loin')==loin and k!='verre']
        for d,champ in (((49,13),) if loin else ((5.5,75),(9,50),(18,26))):
            for a in range(0,360,10):
                for y in (.3,1.6,3.,6.,12.):
                    if y>d*1.2: continue
                    o=(d*math.cos(math.radians(a)),y,d*math.sin(math.radians(a))); V=persp(champ,L/H,.05,400)@look(o,(0,1.3,0)); fb.clear(0,0,0,0); tour=(a*7+int(y*50))%360; braque=((a//10)%3-1)*28
                    for k in noms:
                        p['B']=base[k]
                        if k.endswith('roue'):
                            for m,(x,z) in enumerate(ro):
                                for q in (1,-1): p['M'].write((V@T(x*e,ra*e,z*q*e)@RY(braque if m==0 else 0)@(RY(180) if q>0 else np.eye(4))).T.astype('f4').tobytes()); va[k].render()
                        else:
                            Q=np.eye(4); piv=G[k][1]
                            if k.endswith('tourelle'): Q=T(*piv)@RY(tour)@T(*[-s for s in piv])
                            p['M'].write((V@Q).T.astype('f4').tobytes()); va[k].render()
                    im=np.frombuffer(t.read(),'<i4').reshape(H,L,2); dos=im[:,:,1]==2; plein=dos.copy()
                    # une vraie surface : le point et ses voisins montrent tous un dos (sur un contour, un dos dépasse toujours d'un point sans se voir)
                    plein[1:]&=dos[:-1]; plein[:-1]&=dos[1:]; plein[:,1:]&=dos[:,:-1]; plein[:,:-1]&=dos[:,1:]
                    q,combien=np.unique(im[:,:,0][plein],return_counts=True); vus[q[combien>=3]]=True
    R={}
    for k,(B,piv) in G.items():
        if k=='verre': R[k]=(B,piv); continue
        v=vus[base[k]:base[k]+len(B)]
        if k.startswith('loin') or k=='roue': R[k]=(B,piv); continue               # petits : un seul dessin, des deux côtés
        if (~v).any(): R[k]=(B[~v],piv)
        if v.any(): R[k+'+']=(B[v],piv)
    if 'verre' in R: R['verre']=R.pop('verre')                                      # les vitres restent en dernier
    ecrire(sortie,R); print(nom,r,'faces redressees ;',{k:len(B) for k,(B,_) in R.items()},'; dos visibles',int(vus.sum()),'sur',n-1); c.release()
if __name__=='__main__': trier(*sys.argv[1:4])
