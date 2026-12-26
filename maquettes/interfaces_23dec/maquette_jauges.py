"""Aperçu des jauges (mêmes calculs que Jauges.java) sur une vraie capture, échelle d'interface 4."""
from PIL import Image, ImageDraw, ImageFont
import math
S=4; F='modules/noyau/src/client/resources/assets/heraliz_noyau/font/dmsans_bold.ttf'
def fait(v,f,trace,arm,air,src,fond):
    im=Image.open(src).convert('RGB').resize((1920,1080),Image.LANCZOS)
    W,H=480,270; k=math.tan(math.radians(12)); axe=H-12; tot=196; x0=W//2-tot//2; x3=x0+tot; mo=(tot-8)//2; y1=H-22-3; y0=y1-6
    # efface l'ancien : morceau d'herbe recopié
    if fond: 
        a=im.crop(((x0-6)*S,(H-46)*S-90,(x3+6)*S,(H-24)*S-90)); im.paste(a,((x0-6)*S,(H-46)*S))
    ov=Image.new('RGBA',(1920*2,1080*2),(0,0,0,0)); d=ImageDraw.Draw(ov); Z=S*2
    p=lambda x,y:(x+k*(axe-y))*Z
    def bo(a,b,c,e,h,bb,pen=True):
        lay=Image.new('RGBA',ov.size,(0,0,0,0)); q=ImageDraw.Draw(lay); n=max(1,int((e-b)*Z))
        for i in range(n):
            y=b+(e-b)*i/n; t=i/n; col=tuple(int(h[j]+(bb[j]-h[j])*t) for j in range(4)); xa=p(a,y) if pen else a*Z; xb=p(c,y) if pen else c*Z
            q.line([(xa,y*Z),(xb-1,y*Z)],fill=col)
        ov.alpha_composite(lay)
    A=lambda c,a:(c>>16&255,c>>8&255,c&255,int(a*255)); vif=lambda c,t:sum(int((c>>s&255)+(255-(c>>s&255))*t)<<s for s in(16,8,0)); so=lambda c,t:sum(int((c>>s&255)*t)<<s for s in(16,8,0))
    NO,VI,FA,AR,AI,PE=0x0B0C0E,0xC23A2E,0xD2902A,0x9DB4CC,0x58C6E8,0xF3D6C6
    def cadre(a,c): bo(a,y0,c,y1,A(NO,.62),A(NO,.72)); bo(a,y0,c,y0+.5,A(0xFFFFFF,.14),A(0xFFFFFF,.14))
    def plein(a,c,col): bo(a,y0+1,c,y1-1,A(vif(col,.16),.96),A(so(col,.74),.96)); bo(a,y0+1,c,y0+1.5,A(vif(col,.5),.7),A(vif(col,.5),.7))
    w=mo-2; cadre(x0,x0+mo)
    if trace>v: bo(x0+1+w*v,y0+1,x0+1+w*trace,y1-1,A(PE,.75),A(PE,.55))
    plein(x0+1,x0+1+w*v,VI); cadre(x3-mo,x3); plein(x3-1-w*f,x3-1,FA)
    if arm: bo(x0,y0-3,x0+mo,y0-1,A(NO,.55),A(NO,.55)); bo(x0,y0-3,x0+mo*arm,y0-1,A(vif(AR,.15),.95),A(so(AR,.8),.95))
    if air: bo(x3-mo,y0-3,x3,y0-1,A(NO,.55),A(NO,.55)); bo(x3-mo*air,y0-3,x3,y0-1,A(vif(AI,.15),.95),A(so(AI,.8),.95))
    cy=(y0+y1)/2; xv=x0+4.5+k*(axe-cy); xf=x3-4.5+k*(axe-cy); B=(255,255,255,242)
    s=lambda a,b,c,e: d.rectangle([a*Z,b*Z,c*Z-1,e*Z-1],fill=B)
    s(xv-.6,cy-1.8,xv+.6,cy+1.8); s(xv-1.8,cy-.6,xv+1.8,cy+.6)
    for i in(-1,0,1): s(xf+i*1.25-.35,cy-2,xf+i*1.25+.35,cy-.2)
    s(xf-1.6,cy-.5,xf+1.6,cy+.2); s(xf-.35,cy,xf+.35,cy+2.1)
    fo=ImageFont.truetype(F,int(6.5*Z))
    for t,x,an in((str(round(v*100)),xv+4,'lm'),(str(round(f*100)),xf-4,'rm')):
        d.text(((x+.5)*Z,(cy+.5)*Z),t,font=fo,anchor=an,fill=(0,0,0,160)); d.text((x*Z,cy*Z),t,font=fo,anchor=an,fill=(255,255,255,255))
    im=im.convert('RGBA'); im.alpha_composite(ov.resize((1920,1080),Image.LANCZOS)); return im.crop(((x0-26)*S,(H-50)*S,(x3+26)*S,H*S))
import sys; src=sys.argv[1]   # une capture du jeu en 16/9
L=[fait(1,1,1,0,0,src,True),fait(.62,.85,.8,.45,0,src,True),fait(.22,.35,.22,.7,.6,src,True)]
o=Image.new('RGB',(L[0].width,sum(i.height+10 for i in L)),(20,20,20)); y=0
for i in L: o.paste(i.convert('RGB'),(0,y)); y+=i.height+10
o.save('jauges.png'); print(o.size)
