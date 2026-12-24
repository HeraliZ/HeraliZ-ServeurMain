# Le décor du créateur : une vraie photo de la forêt du serveur au petit matin, travaillée comme une photo de portrait
# (sol net sous les pieds, fond flou, brume dorée derrière le personnage, bords plus sombres sous les panneaux).
import numpy as np, sys, os
from PIL import Image
S='TRAVAIL/'
W,H=1280,720
src=Image.open(S+'jeu32/img_nature/n_foret_matin.jpg').convert('RGB')
k=1.10; w,h=int(W*k),int(H*k); a=src.resize((w,h),Image.LANCZOS)
ox=int(0.425*w-0.458*W); oy=int(0.60*h-0.575*H); ox=max(0,min(w-W,ox)); oy=max(0,min(h-H,oy))
a=np.asarray(a.crop((ox,oy,ox+W,oy+H)),dtype=np.float32)/255
def flou(x,s):
    if s<=0: return x
    m=int(4*s)+2; p=np.pad(x,((m,m),(m,m),(0,0)),mode='edge'); fy=np.fft.fftfreq(p.shape[0])[:,None,None]; fx=np.fft.rfftfreq(p.shape[1])[None,:,None]
    f=np.fft.rfft2(p,axes=(0,1))*np.exp(-2*(np.pi*s)**2*(fx**2+fy**2)); r=np.fft.irfft2(f,s=p.shape[:2],axes=(0,1)); return r[m:-m,m:-m].astype(np.float32)
lin=lambda x: np.power(np.clip(x,0,1),2.2)
srgb=lambda x: np.power(np.clip(x,0,1),1/2.2)
L=lin(a); niv=[0,1.2,2.5,4.5,7.5]
# le ciel et la brume brillent plus que ce que la photo garde : ils débordent dans le flou
L=L*(1+1.6*np.clip((L.mean(-1,keepdims=True)-0.42)/0.4,0,1))
pile=[flou(L,s) for s in niv]
yy=np.linspace(0,1,H)[:,None]*np.ones((1,W)); xx=np.linspace(0,1,W)[None,:]*np.ones((H,1))
sig=np.where(yy<0.60,5.8,np.interp(yy,[0.60,0.68,0.78,0.86,1.0],[5.2,2.8,1.1,0.4,1.4]))
pres=np.clip((xx-0.80)/0.05,0,1)*np.clip((yy-0.60)/0.06,0,1); sig=np.maximum(sig,7.0*pres)
img=np.zeros((H,W,3),np.float32)
for i in range(len(niv)-1):
    m=((sig>=niv[i])&(sig<niv[i+1]))[...,None]; t=((sig-niv[i])/(niv[i+1]-niv[i]))[...,None]
    img=np.where(m,pile[i]*(1-t)+pile[i+1]*t,img)
lum=(img*np.array([0.2126,0.7152,0.0722])).sum(-1,keepdims=True)
img=lum+(img-lum)*0.92
t=np.clip(lum*1.8,0,1)
img=img*((1-t)*np.array([0.80,0.92,1.02])+t*np.array([1.22,1.0,0.70]))
def tache(cx,cy,rx,ry): return np.exp(-(((xx-cx)/rx)**2+((yy-cy)/ry)**2))[...,None]
brume=tache(0.445,0.34,0.17,0.30)*0.42+tache(0.45,0.555,0.36,0.075)*0.30+tache(0.44,0.30,0.45,0.60)*0.08
img=img*(1-brume*0.55)+np.array([1.25,0.80,0.40])*brume
ang=np.deg2rad(60); d=(xx*16/9-0.42)*np.sin(ang)-(yy+0.10)*np.cos(ang)
ray=np.zeros_like(d)
for c,l,f in ((-0.02,0.028,0.6),(0.085,0.016,0.8),(0.16,0.040,1.0),(0.28,0.020,0.7),(0.38,0.046,0.8),(0.52,0.026,0.5)): ray+=f*np.exp(-((d-c)/l)**2)
ray*=np.clip(1.05-yy*1.05,0,1)**1.2*np.clip(yy*6+0.2,0,1)
img+=ray[...,None]*np.array([1.0,0.70,0.36])*0.13
hl=np.clip(img-0.55,0,4); img+=flou(hl,30)*0.55+flou(hl,9)*0.18
# le sol prend la lumière devant le personnage
img*=1+0.85*tache(0.46,0.80,0.26,0.16)*np.array([1.10,1.0,0.72])
img*=0.98
bord=np.interp(xx,[0,0.16,0.27,0.35,0.57,0.70,1],[0.13,0.18,0.42,0.94,0.96,0.50,0.30])[...,None]*np.interp(yy,[0,0.16,0.80,1],[0.80,1,1,0.72])[...,None]
img*=bord
# courbe de film
x=np.clip(img,0,None)*0.92; o=(x*(2.51*x+0.03))/(x*(2.43*x+0.59)+0.14); o=srgb(o)
g=np.random.default_rng(3).normal(0,0.35/255,(H,W,1)); o=np.clip(o+g,0,1)
im=Image.fromarray((o*255+0.5).astype(np.uint8)); im.save(S+'perso/ecran/decor/decor.png',optimize=True)
fl=flou(lin(np.asarray(im,dtype=np.float32)/255),16)*0.78; fl=Image.fromarray((srgb(fl)*255+0.5).astype(np.uint8)).resize((192,108),Image.BICUBIC); fl.save(S+'perso/ecran/decor/decor_flou.png',optimize=True)
print(os.path.getsize(S+'perso/ecran/decor/decor.png'),os.path.getsize(S+'perso/ecran/decor/decor_flou.png'))
