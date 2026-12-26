"""Aperçu fidèle au jeu (mêmes fichiers, même calcul de lumière, vitres dessinées après le reste) : véhicules, soldats debout ou assis, route, ciel. OpenGL sans écran."""
import os
import struct,math,sys,numpy as np,moderngl; from pathlib import Path; from PIL import Image
S=Path(os.environ.get('ATELIER','.')); W_=Path(__file__).resolve().parents[2]/'src/client/resources/assets/heraliz_evenements'
SOM='''#version 330
in vec3 P;in vec2 U;in vec3 N;uniform mat4 M,V;out vec2 u;out vec3 n,w;void main(){w=(M*vec4(P,1)).xyz;n=mat3(M)*N;u=U;gl_Position=V*vec4(w,1);}'''
FRA='''#version 330
in vec2 u;in vec3 n,w;uniform sampler2D T;uniform vec3 O;uniform float coupe,verre,plat;uniform vec4 teinte;out vec4 o;void main(){vec4 c=texture(T,u)*teinte;if(verre<.5&&c.a<coupe)discard;vec3 q=normalize(n);
float l=min(1.,.48+max(0.,dot(q,normalize(vec3(.2,1.,-.7))))*.46+max(0.,dot(q,normalize(vec3(-.2,1.,.7))))*.46);l=mix(l,1.,plat);
if(verre>.5){vec3 v=normalize(O-w);float f=pow(1.-abs(dot(v,q)),4.);c.rgb=mix(c.rgb*l,vec3(.80,.88,.95),f*.55);c.a=clamp(c.a+f*.45,0.,.95);}else c.rgb*=l;
float d=length(O-w);c.rgb=mix(c.rgb,vec3(.72,.79,.86),clamp((d-55.)/90.,0.,.9));o=c;}'''
ctx=moderngl.create_standalone_context(backend='egl'); pr=ctx.program(vertex_shader=SOM,fragment_shader=FRA); _T={}; _B={}
def tex(f,lisse=True):
    k=(str(f),lisse)
    if k not in _T:
        i=Image.open(f).convert('RGBA') if not isinstance(f,Image.Image) else f; t=ctx.texture(i.size,4,i.tobytes())
        if lisse: t.build_mipmaps(); t.filter=(moderngl.LINEAR_MIPMAP_LINEAR,moderngl.LINEAR); t.anisotropy=8
        else: t.build_mipmaps(max_level=2); t.filter=(moderngl.NEAREST_MIPMAP_LINEAR,moderngl.NEAREST)
        _T[k]=t
    return _T[k]
def tri(V): V=V.reshape(-1,4,8); return V[:,[0,1,2,0,2,3]].reshape(-1,8).astype('f4')
def T(x,y,z): m=np.eye(4); m[:3,3]=(x,y,z); return m
def R(ax,d): c,s=math.cos(math.radians(d)),math.sin(math.radians(d)); m=np.eye(4); i,j=[(1,2),(2,0),(0,1)][ax]; m[i,i]=m[j,j]=c; m[i,j]=-s; m[j,i]=s; return m
def E(k): m=np.eye(4); m[0,0]=m[1,1]=m[2,2]=k; return m
OPAQUE,VERRE=[],[]
def objet(V,M,t,coupe=.1,verre=False,teinte=(1,1,1,1),plat=0.): (VERRE if verre else OPAQUE).append((V,M,t,coupe,teinte,plat))
def lire(f):
    b=Path(f).read_bytes(); p=8; G={}
    for _ in range(struct.unpack_from('<i',b,4)[0]):
        l=struct.unpack_from('<H',b,p)[0]; g=b[p+2:p+2+l].decode(); p+=2+l; piv=struct.unpack_from('<3f',b,p); nv=struct.unpack_from('<i',b,p+12)[0]; p+=16
        a=np.frombuffer(b,np.dtype([('f','<f4',5),('n','i1',4)]),nv,p); p+=24*nv; G[g]=(np.concatenate([a['f'],a['n'][:,:3]/127.],1),piv)
    return G
MES={'quatre':([(1.52,.93),(-1.50,.93)],.52,1.10),'camion':([(2.75,1.02),(-1.35,1.02),(-2.75,1.02)],.60,1.0),'blinde':([(2.45,1.04),(1.15,1.04),(-.35,1.04),(-1.75,1.04)],.56,1.0),'quatre':([(1.52,.93),(-1.50,.93)],.52,1.0),'camion':([(2.75,1.02),(-1.35,1.02),(-2.75,1.02)],.60,1.0),'blinde':([(2.45,1.04),(1.15,1.04),(-.35,1.04),(-1.75,1.04)],.56,1.0)}
def vehicule(nom,x,z,cap,tourelle=0.,braque=0.,dossier='sortie',assis=(),loin=False,dedans=True):
    d=S/'convoi'/dossier; G=lire(d/(nom+'.bin')); t=tex(d/(nom+'.png')); M=T(x,0,z)@R(1,-cap); ro,r,k=MES[nom]
    for g,(V,p) in G.items():
        if g.endswith('roue') or loin!=g.startswith('loin') and not (loin and g=='verre') or g=='dedans' and not dedans: continue
        if loin and g=='verre': objet(V,M,tex(Image.new('RGBA',(4,4),(26,33,35,255)))); continue
        Q=np.eye(4)
        if g.endswith('tourelle'): Q=T(*p)@R(1,-tourelle)@T(*[-q for q in p])
        objet(V,M@Q,t,verre=g=='verre')
    for i,(rx,rz) in enumerate(ro):
        for s in (1,-1): objet(G['loin_roue' if loin else 'roue'][0],M@T(rx*k,r*k,-rz*s*k)@R(1,-(braque if i==0 else 0)+(0 if s>0 else 180))@R(2,i*40),t)
    for n,ax,ay,az,pose in assis: soldat(n,0,0,0,pose,base=M@T(ax*k,ay*k,az*k))
PIV=[(0,0,0),(0,0,0),(-5,2,0),(5,2,0),(-1.9,12,0),(1.9,12,0)]
POSES={'debout':{},'viser':{0:(0,0,0),2:(-85,-6,0),3:(-88,46,0),4:(24,0,3),5:(-22,0,-3)},'marche':{2:(-50,-25,0),3:(-60,40,0),4:(30,0,0),5:(-30,0,0)},'genou':{2:(-85,-6,0),3:(-88,46,0),4:(38,0,3),5:(-70,0,-2)},
 'assis':{0:(4,-8,0),2:(-38,-8,4),3:(-34,12,-4),4:(-84,10,3),5:(-84,-10,-3)},'volant':{0:(3,5,0),2:(-66,-12,0),3:(-66,12,0),4:(-84,8,3),5:(-80,-8,-3)}}
def soldat(nom,x,z,cap,pose='viser',y=0.,base=None,echelle=.9375):
    b=(W_/'soldats'/(nom+'.bin')).read_bytes(); p=4; t=tex(W_/'textures'/'entity'/'soldat'/(nom+'.png'),False); P=POSES[pose]
    if pose in('assis','volant'): echelle*=.93
    B=(T(x,y,z)@R(1,-cap) if base is None else base)@R(1,-90)@R(2,180)@R(1,0)@E(echelle)@T(0,-1.501,0)
    for i in range(6):
        n=struct.unpack_from('<i',b,p)[0]; V=np.frombuffer(b,'<f4',n*32,p+4).reshape(-1,8); p+=4+n*128
        if not n: continue
        r=P.get(i,(0,0,0)); d=5 if pose=='genou' and i<4 else 0
        objet(V,B@T(PIV[i][0]/16,(PIV[i][1]+d)/16,PIV[i][2]/16)@R(2,r[2])@R(1,r[1])@R(0,r[0]),t)
def quad(P,n,m,t,k=1.,**o): V=[]; [V.append((*p,*u,*n)) for p,u in zip(P,((0,0),(k,0),(k,k),(0,k)))]; objet(np.array(V,'f4'),np.eye(4),t,**o)
def _bruit(n,a,b,g=0,s=6):
    r=np.random.default_rng(g); q=sum(np.kron(r.random((n//(2**i),)*2),np.ones((2**i,)*2))/(1.25**(s-i)) for i in range(s)); q=(q-q.min())/np.ptp(q); c=np.array(a)*(1-q[...,None])+np.array(b)*q[...,None]; return Image.fromarray(np.dstack([c,np.full((n,n),255.)]).astype(np.uint8),'RGBA')
def route():
    h=_bruit(256,(84,104,58),(118,134,80),1); a=_bruit(256,(70,70,68),(96,95,92),2); l=Image.new('RGBA',(8,8),(206,204,192,255)); 
    quad([(-90,-.05,-90),(90,-.05,-90),(90,-.05,90),(-90,-.05,90)],(0,1,0),0,tex(h,False),12); quad([(-90,0,-4.5),(90,0,-4.5),(90,0,4.5),(-90,0,4.5)],(0,1,0),0,tex(a,False),10)
    for i in range(-18,18): quad([(i*5,.006,-.07),(i*5+2.6,.006,-.07),(i*5+2.6,.006,.07),(i*5,.006,.07)],(0,1,0),0,tex(l))
    for z in (-4.1,4.1): quad([(-90,.006,z-.07),(90,.006,z-.07),(90,.006,z+.07),(-90,.006,z+.07)],(0,1,0),0,tex(l))
def ombre(x,z,l,w,cap): 
    n=64; y,xx=np.mgrid[0:n,0:n]/(n-1)*2-1; a=np.clip(1-np.maximum(np.abs(xx)**3,np.abs(y)**3),0,1)**.8*140; i=Image.fromarray(np.dstack([np.zeros((n,n,3)),a]).astype(np.uint8),'RGBA'); c,s=math.cos(math.radians(cap)),math.sin(math.radians(cap)); P=[(x+a_*l*c-b*w*s,.012,z+a_*l*s+b*w*c) for a_,b in ((-1,-1),(1,-1),(1,1),(-1,1))]; quad(P,(0,1,0),0,tex(i),verre=True,plat=1.)
def rendre(oeil,vers,champ,L,H,f=None,ms=4):
    L0,H0=L,H; L,H=2*L,2*H
    o=np.array(oeil,float); d=np.array(vers,float)-o; d/=np.linalg.norm(d); s=np.cross(d,(0,1,0)); s/=np.linalg.norm(s); u=np.cross(s,d); V=np.eye(4); V[0,:3],V[1,:3],V[2,:3]=s,u,-d; V[:3,3]=-V[:3,:3]@o; n_,f_=.05,300; k=1/math.tan(math.radians(champ/2)); Pm=np.array([[k*H/L,0,0,0],[0,k,0,0],[0,0,(f_+n_)/(n_-f_),2*f_*n_/(n_-f_)],[0,0,-1,0]]); VP=Pm@V
    fb=ctx.framebuffer([ctx.renderbuffer((L,H),4,samples=ms)],ctx.depth_renderbuffer((L,H),samples=ms)); fb.use(); fb.clear(.62,.74,.86,1); ctx.enable(moderngl.DEPTH_TEST); ctx.disable(moderngl.CULL_FACE); pr['V'].write(VP.T.astype('f4').tobytes()); pr['O'].value=tuple(o)
    def lot(l,v):
        pr['verre'].value=1. if v else 0.
        for q,M,t,c,te,pl in l:
            k_=id(q)
            if k_ not in _B: _B[k_]=(ctx.vertex_array(pr,[(ctx.buffer(tri(q).tobytes()),'3f 2f 3f','P','U','N')]),q)
            t.use(0); pr['coupe'].value=c; pr['teinte'].value=te; pr['plat'].value=pl; pr['M'].write(M.T.astype('f4').tobytes()); _B[k_][0].render()
    ctx.disable(moderngl.BLEND); lot(OPAQUE,False); ctx.enable(moderngl.BLEND); ctx.blend_func=moderngl.SRC_ALPHA,moderngl.ONE_MINUS_SRC_ALPHA; fb.depth_mask=False; lot([q for q in VERRE if q[5]>0],True); lot(sorted((q for q in VERRE if q[5]==0),key=lambda q:-np.linalg.norm(q[1][:3,3]-o)),True); fb.depth_mask=True
    r=ctx.framebuffer([ctx.renderbuffer((L,H),4)]); ctx.copy_framebuffer(r,fb); i=Image.frombytes('RGB',(L,H),r.read(components=3)).transpose(Image.FLIP_TOP_BOTTOM).resize((L0,H0),Image.BOX)
    if f: i.save(f)
    return i
def vider(): OPAQUE.clear(); VERRE.clear()
