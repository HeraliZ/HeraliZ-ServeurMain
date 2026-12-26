# essai rapide : le personnage posé sur le décor, avec ombre et voile des côtés
import sys
from PIL import Image, ImageDraw, ImageFilter
import numpy as np
S='TRAVAIL/perso/ecran/'
W,H=1920,1080
def scene(perso,cote=True):
    d=Image.open(S+'decor/decor.png').convert('RGB').resize((W,H),Image.BICUBIC)
    ech=140*3   # pixels par bloc
    p=Image.open(perso).convert('RGBA'); hp=int(2.0*ech); wp=int(p.width*hp/p.height); p=p.resize((wp,hp),Image.LANCZOS)
    cx=int(293*3); pieds=int((26+144+0.95*140)*3)
    o=Image.new('L',(W,H),0); g=ImageDraw.Draw(o)
    g.ellipse((cx-0.44*ech+0.16*ech,pieds-0.10*ech,cx+0.62*ech+0.16*ech,pieds+0.11*ech),fill=120); o=o.filter(ImageFilter.GaussianBlur(26))
    o2=Image.new('L',(W,H),0); g=ImageDraw.Draw(o2); g.ellipse((cx-0.30*ech,pieds-0.055*ech,cx+0.32*ech,pieds+0.055*ech),fill=205); o2=o2.filter(ImageFilter.GaussianBlur(11))
    d.paste((8,12,4),(0,0),o); d.paste((4,6,2),(0,0),o2)
    y0=int(pieds-hp/2-0.95*ech*0-0); y0=int((26+144)*3-hp/2)
    d.paste(p,(cx-wp//2,y0),p)
    return d
fs=sys.argv[2:]
im=Image.new('RGB',(W,H*len(fs)//1))
for i,f in enumerate(fs): im.paste(scene(f),(0,i*H))
im.resize((W*2//3,H*len(fs)*2//3),Image.LANCZOS).save(sys.argv[1],quality=90)
