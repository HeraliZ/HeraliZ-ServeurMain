"""Zoom du relief avec les zones, les tracés et la voie : zoom.py x0 z0 x1 z1 sortie [échelle]."""
import sys; sys.path.insert(0,'.')
from sol import *
from PIL import Image,ImageDraw,ImageFont
def carte(sol,x0,z0,x1,z1,k=2,courbes=4):
    h=sol.y[z0+2048:z1+2048,x0+2048:x1+2048]; f=nd.gaussian_filter(h,1.0); gz,gx=np.gradient(f*1.3); l=np.array([-.45,.72,-.53]); s=np.clip((-gx*l[0]+l[1]-gz*l[2])/np.sqrt(gx*gx+gz*gz+1),0,1)
    t=np.clip((h-63)/110,0,1)[...,None]; c=np.array([.55,.66,.42])*(1-t)+np.array([.74,.66,.55])*t; im=c*(.35+.9*s[...,None]); q=np.floor(f/courbes); b=(np.abs(np.diff(q,axis=0,prepend=q[:1]))+np.abs(np.diff(q,axis=1,prepend=q[:,:1])))>0; im[b]*=.82
    m=sol.mer[z0+2048:z1+2048,x0+2048:x1+2048]; im[m]=(.30,.50,.66); im[sol.riv[z0+2048:z1+2048,x0+2048:x1+2048]]=(.35,.55,.80)
    im=Image.fromarray((np.clip(im,0,1)*255).astype(np.uint8)).resize((int((x1-x0)*k),int((z1-z0)*k)),Image.NEAREST); d=ImageDraw.Draw(im); P=lambda x,z:((x-x0)*k,(z-z0)*k); F=ImageFont.load_default(14)
    for z in PL.ZONES+PL.LIEUX+PL.HAMEAUX:
        x,y=P(z['x'],z['z']); r=z['r']*k; d.ellipse((x-r,y-r,x+r,y+r),outline=(255,255,255),width=2); d.text((x,y),z['nom'],fill=(255,255,255),font=F,anchor='mm',stroke_width=2,stroke_fill=(0,0,0))
    for a in range(-2000,2001,100):
        if x0<a<x1: d.line([P(a,z0),P(a,z1)],fill=(255,255,255,40),width=1); d.text(P(a+2,z0+2),str(a),fill=(255,255,0),font=F)
        if z0<a<z1: d.line([P(x0,a),P(x1,a)],fill=(255,255,255),width=1); d.text(P(x0+2,a+1),str(a),fill=(255,255,0),font=F)
    return im,d,P
if __name__=='__main__':
    a=sys.argv; x0,z0,x1,z1=map(int,a[1:5]); carte(Sol(),x0,z0,x1,z1,float(a[6]) if len(a)>6 else 2)[0].save(a[5],quality=88)
