# Paires avant / après sans texte (1280 x 720), même cadrage au pixel près, pour la page de validation ; et planche des coiffures.
import subprocess,os,sys
from PIL import Image,ImageDraw
import numpy as np
S='TRAVAIL/perso/'; M='DEPOT/maquettes/perso_24dec/'
def serie(v,dos,ids,yaw,focus,cadre,w,h,pitch,lum=0):
    subprocess.run(['nice','-n','14','java','-Duni=true','-XX:+UseSerialGC','-XX:CICompilerCount=2','-cp',S+'outils/cls_'+v,'Planches','serie',S+'sortie/'+dos,str(lum),','.join(ids),str(yaw),str(focus),str(cadre),str(w),str(h),str(pitch)],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
def nom(i):
    import re; return re.sub('[^a-z0-9_]','_',i)
def fond(W=1280,H=720,sol=None):
    """Fond commun aux deux images : lumière douce derrière, sol discret sous les pieds (sol = [(x, y, demi-largeur)])."""
    y,x=np.mgrid[0:H,0:W]; d=((x/W-.5)**2*2.2+(y/H-.44)**2*2.6); k=np.clip(1.30-d*1.15,.58,1.30)[...,None]
    a=np.array([44,49,58])*k
    for (sx,sy,l) in sol or []:
        e=((x-sx)/l)**2+((y-sy)/(l*.13))**2; a*= (1-.55*np.clip(1-e,0,1)**.8)[...,None]
    return Image.fromarray(np.clip(a,0,255).astype('uint8')).convert('RGBA')
def paire(nomf,ids,cols,w,h,yaw,focus,cadre,pitch,fondu=0,sol=None):
    for v in ('avant','apres'):
        serie(v,'p_'+v,ids,yaw,focus,cadre,w,h,pitch)
        im=fond(sol=sol)
        for k,i in enumerate(ids):
            t=Image.open(S+f'sortie/p_{v}/{nom(i)}.png').convert('RGBA')
            if fondu:   # le bas de la vignette se perd dans le fond
                a=np.asarray(t).astype(float); a[...,3]*=np.clip((h-1-np.arange(h))/fondu,0,1)[:,None]; t=Image.fromarray(a.round().astype('uint8'))
            im.alpha_composite(t,((k%cols)*w+(1280-cols*w)//2,(k//cols)*h))
        f=M+f'page/{nomf}_{v}.jpg'; im.convert('RGB').save(f,quality=85); print(f,os.path.getsize(f))
COIF=[('buzz','Rasé court','black'),('crew','Brosse','brown'),('short_messy','Court décoiffé','chestnut'),('side_part','Raie sur le côté','dark_blonde'),('quiff','Banane','dark_brown'),('slicked_back','Plaqué en arrière','soft_black'),
      ('undercut','Undercut','light_brown'),('fade','Dégradé','black'),('curly_short','Bouclé court','brown'),('afro','Afro','black'),('dreads','Dreadlocks','dark_brown'),('shoulder_length','Mi-long','auburn')]
PEAU={'buzz':'caramel','fade':'brown','afro':'deep','dreads':'bronze','curly_short':'sand','slicked_back':'olive'}
def coif_ids(): return [f'hair_style={s}+hair_color={c}+facial_hair=none+shirt_style=tshirt+shirt_color=charcoal+skin_tone={PEAU.get(s,"light")}' for s,_,c in COIF]
if __name__=='__main__':
    q=sys.argv[1:] or ['visages','tenues','coiffures','planche']
    if 'visages' in q: paire('visages',['0','7','3','8'],2,640,360,-22,1.62,0.80,3,46)
    if 'tenues' in q: paire('tenues',['3','4','6','10'],4,320,720,-26,0.94,2.26,4,sol=[(160+320*k,655,150) for k in range(4)])
    if 'coiffures' in q: paire('coiffures',coif_ids(),6,213,360,-30,1.58,1.36,8,70)
    if 'planche' in q:
        from planche import pol
        ids=coif_ids(); w=266; h=266
        for v in ('avant','apres'):
            serie(v,'c_'+v,ids,-30,1.72,0.86,w*2,h*2,10); serie(v,'cd_'+v,ids,148,1.72,0.86,w*2,h*2,10)
        im=Image.new('RGB',(1600,92+2*(4*(h//1)*0+0)+ (2*(28+34*2+2*h))+40),(17,20,26))
        H=92+2*(34+h+34+h+40); im=Image.new('RGB',(1600,H),(17,20,26)); d=ImageDraw.Draw(im)
        d.text((28,18),'Coiffures : avant / après',font=pol(1,34),fill=(240,242,246)); d.text((28,58),'Les 12 coiffures du créateur (« Chauve » à part) : mêmes coupes, mêmes longueurs, peintes mèche par mèche.',font=pol(0,20),fill=(163,169,181))
        y=92
        for r in range(2):
            for t,v,c in (('AVANT','avant',(150,156,168)),('APRÈS','apres',(232,195,106))):
                d.text((28,y+6),t,font=pol(1,18),fill=c); y+=34
                for k in range(6):
                    u=Image.new('RGBA',(w*2,h*2),(40,45,54,255)); u.alpha_composite(Image.open(S+f'sortie/c_{v}/{nom(ids[r*6+k])}.png').convert('RGBA')); im.paste(u.convert('RGB').resize((w,h),Image.LANCZOS),(k*w+2,y))
                y+=h
            for k in range(6):
                n=COIF[r*6+k][1]; l=d.textlength(n,font=pol(1,19)); d.text((k*w+2+(w-l)/2,y+6),n,font=pol(1,19),fill=(226,229,235))
            y+=40
        f=M+'planches/coiffures.jpg'; im.save(f,quality=88); print(f,im.size,os.path.getsize(f))
