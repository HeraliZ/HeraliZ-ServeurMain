import json, sys, numpy as np
sys.path.insert(0,'../atelier')
from PIL import Image
from nvg_vue import *
A=Path('DEPOT/maquettes/armures_24dec/assets/heraliz_armory'); W2,H2=1920,1080
from planche_nvg import grande
ph=grande("jeu8/img_ci_visuel_apres/v1_foret_apres.jpg",W2,H2); (np.dstack([ph,np.ones(ph.shape[:2])])*255+.5).astype(np.uint8)[::-1].tofile('scene.raw')
old=np.asarray(Image.open("DEPOT/modules/equipement/src/client/resources/assets/heraliz_armory/textures/misc/nvg_overlay.png").convert("RGBA")); old.tofile('vieux.raw'); print('vieux',old.shape)
for n in MODELES:
    j=json.loads((A/f'vue_nocturne/{n}.json').read_text()); np.asarray(Image.open(A/f"textures/misc/nvg_{n[9:]}.png").convert("RGBA")).tofile(n+'.raw'); w,h=j['taille']; c=j['case']; lw=H2*w/h; x0=(W2-lw)/2; o=[]
    for k in ('tube','bord','noir'):
        q=np.array([(x0+a*c/w*lw,x0+b*c/w*lw,y*c/h*H2,z*c/h*H2,a*c/w,b*c/w,y*c/h,z*c/h) for a,b,y,z in j[k]],np.float32); q=q[(q[:,1]>0)&(q[:,0]<W2)]; o.append(q)
    with open(n+'.bin','wb') as f:
        np.array([len(q) for q in o],np.int32).tofile(f); np.array(j['voile']+[j['grain']]+j['garde']+[j['pas']],np.float32).tofile(f); [q.tofile(f) for q in o]
