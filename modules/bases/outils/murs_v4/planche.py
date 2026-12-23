"""planche.py <palier> [...] : toutes les faces d'un palier, nouvelles au-dessus, actuelles dessous."""
import os, sys
from PIL import Image,ImageDraw
from pathlib import Path
RACINE=Path(__file__).resolve().parents[4]; D=Path(os.environ.get('MURS_V4_TRAVAIL') or RACINE/'work/murs_v4')/'sortie'; A=RACINE/'modules/bases/src/client/resources/assets/crac/textures/block/building'
F=['wall','side','floor','foundation_top','ramp','floor_under','foundation_side','skirt','door','trim','beam','post','post_top','straw_end']
for pal in sys.argv[1:]:
    fs=[f for f in F if (D/pal/(f+'.png')).exists()]; n=7; L=(len(fs)+n-1)//n; W=Image.new('RGB',(n*290,L*580),(24,24,24)); d=ImageDraw.Draw(W)
    for i,f in enumerate(fs):
        for k,q in enumerate((D/pal/(f+'.png'),A/pal/(f+'.png'))):
            if not q.exists(): continue
            im=Image.open(q).convert('RGB'); s=274/max(im.size); X=(i%n)*290; Y=(i//n)*580+k*288; W.paste(im.resize((round(im.width*s),round(im.height*s)),Image.NEAREST),(X,Y+12)); d.text((X,Y),('nouveau ' if k==0 else 'actuel ')+f,fill='white')
    W.save(D/('p_%s.png'%pal)); print(pal,len(fs),W.size)
