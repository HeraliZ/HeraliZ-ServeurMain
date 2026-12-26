# Planches du personnage (avant / après) : assemble des vignettes rendues hors du jeu, avec titres en français.
import sys
from PIL import Image, ImageDraw, ImageFont
POL='DEPOT/modules/noyau/src/client/resources/assets/heraliz_noyau/font/'
def pol(gras,t): return ImageFont.truetype(POL+('dmsans_bold.ttf' if gras else 'dmsans_medium.ttf'),t)
def tuiles(f,w,h):
    im=Image.open(f); return [im.crop((x,y,x+w,y+h)) for y in range(0,im.height,h) for x in range(0,im.width,w)]
def rangees(titre,sous,avant,apres,cols,w,h,sortie,larg=1600):
    """Rangées alternées : avant puis après, mêmes personnages."""
    n=len(avant); k=larg/(cols*w); tw=round(w*k); th=round(h*k); g=34; haut=92
    r=-(-n//cols); H=haut+r*(2*th+2*g+18)
    im=Image.new('RGB',(larg,H),(17,20,26)); d=ImageDraw.Draw(im)
    d.text((28,18),titre,font=pol(1,34),fill=(240,242,246)); d.text((28,58),sous,font=pol(0,20),fill=(163,169,181))
    y=haut
    for q in range(r):
        for nom,src,c in (('AVANT',avant,(150,156,168)),('APRÈS',apres,(232,195,106))):
            d.text((28,y+6),nom,font=pol(1,18),fill=c); y+=g
            for i in range(cols):
                j=q*cols+i
                if j<n: im.paste(src[j].resize((tw,th),Image.LANCZOS),(i*tw,y))
            y+=th
        y+=18
    q=88
    while True:
        im.save(sortie,quality=q); import os
        if os.path.getsize(sortie)<700_000 or q<60: break
        q-=4
    print(sortie,im.size,os.path.getsize(sortie))
if __name__=='__main__':
    S='TRAVAIL/perso/sortie/'
    M='DEPOT/maquettes/perso_24dec/planches/'
    if sys.argv[1]=='visages':
        rangees('Visages : avant / après','12 personnages, mêmes choix de part et d\'autre, vus de près. Même taille de texture, mêmes réglages enregistrés.',tuiles(S+'avant_visages.png',380,380),tuiles(S+'apres_visages.png',380,380),6,380,380,M+(sys.argv[2] if len(sys.argv)>2 else 'visages.jpg'))
