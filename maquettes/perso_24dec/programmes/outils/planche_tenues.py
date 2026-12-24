import sys,os
from PIL import Image, ImageDraw
from planche import pol
S='TRAVAIL/perso/sortie/'; M='DEPOT/maquettes/perso_24dec/planches/'
def rangs(titre,sous,rangs,sortie,tw,th,larg=1600):
    haut=92; g=34; H=haut+len(rangs)*(th+g)+16
    im=Image.new('RGB',(larg,H),(17,20,26)); d=ImageDraw.Draw(im)
    d.text((28,18),titre,font=pol(1,34),fill=(240,242,246)); d.text((28,58),sous,font=pol(0,20),fill=(163,169,181))
    y=haut
    for nom,fic in rangs:
        d.text((28,y+6),nom,font=pol(1,18),fill=(232,195,106) if nom.startswith('APR') else (150,156,168)); y+=g
        for i,f in enumerate(fic): im.paste(Image.open(f).resize((tw,th),Image.LANCZOS),(i*tw,y))
        y+=th
    q=88
    while True:
        im.save(sortie,quality=q)
        if os.path.getsize(sortie)<700_000 or q<60: break
        q-=4
    print(sortie,im.size,os.path.getsize(sortie))
if __name__=='__main__':
    ids='0,3,4,5,6,8,9,10'.split(',')
    rangs('Vêtements : avant / après','8 tenues, mêmes choix, mêmes couleurs, mêmes motifs. Deux fois plus fin, pour la même mémoire et moins de faces.',
      [('AVANT, de face',[S+f't_avant/{i}.png' for i in ids]),('APRÈS, de face',[S+f't_apres/{i}.png' for i in ids]),
       ('AVANT, de dos',[S+f'd_avant/{i}.png' for i in ids]),('APRÈS, de dos',[S+f'd_apres/{i}.png' for i in ids])],M+(sys.argv[1] if len(sys.argv)>1 else 'vetements.jpg'),200,400)
