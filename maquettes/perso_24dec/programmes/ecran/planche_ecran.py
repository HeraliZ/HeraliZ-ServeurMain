# planche avant / après de l'écran, et paires de la page de validation (1280 x 720, sans texte)
from PIL import Image, ImageDraw, ImageFont
import os
S='TRAVAIL/'; M='DEPOT/maquettes/perso_24dec/'
A=S+'jeu34/img_persos/'; B=S+'perso/ecran/sortie/fin/'
pages=[('c1_corps','Corps'),('c2_visage','Visage'),('c4_cheveux','Cheveux'),('c5_haut','Haut'),('c7_chaussures','Chaussures'),('c8_details','Détails')]
f=lambda n,g=True: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf'%('-Bold' if g else ''),n)
w,h=960,540; m=24; lig=h+58
o=Image.new('RGB',(2*w+3*m,110+len(pages)*lig),(18,20,25)); d=ImageDraw.Draw(o)
d.text((m,22),'Écran de création du personnage',font=f(34),fill=(236,238,242))
d.text((m,70),"À gauche : l'écran d'aujourd'hui, photo du vrai jeu (24/12). À droite : le nouveau, dessiné par le vrai code de l'écran, hors du jeu.",font=f(19,False),fill=(163,169,181))
for i,(n,t) in enumerate(pages):
    y=110+i*lig
    for j,(q,e) in enumerate(((A+n+'.jpg','avant'),(B+n+'.png','après'))):
        x=m+j*(w+m); o.paste(Image.open(q).convert('RGB').resize((w,h),Image.LANCZOS),(x,y+30)); d.text((x,y+2),t+' : '+e,font=f(19),fill=(232,195,106) if j else (163,169,181))
o.save(M+'planches/ecran_createur.jpg',quality=88); print(o.size,os.path.getsize(M+'planches/ecran_createur.jpg'))
for n,s in (('c1_corps','createur_corps'),('c2_visage','createur_visage'),('c5_haut','createur_haut')):
    Image.open(A+n+'.jpg').convert('RGB').resize((1280,720),Image.LANCZOS).save(M+'page/'+s+'_avant.jpg',quality=85)
    Image.open(B+n+'.png').convert('RGB').resize((1280,720),Image.LANCZOS).save(M+'page/'+s+'_apres.jpg',quality=85)
