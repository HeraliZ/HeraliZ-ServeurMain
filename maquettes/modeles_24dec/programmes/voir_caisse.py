import sys
from voir import *
import livrer as lv, catalogue, ecrire_frappe
from facettes import MonteF
ob=catalogue.faire('supply_crate'); mm=MonteF(ob)
print('densité',mm.D,mm.remplissage)
from pathlib import Path
Path('../tmp/largage').mkdir(exist_ok=True)
t,n=ecrire_frappe.texte_geo(ob,mm.uv,mm.image.size); Path('../tmp/largage/supply_crate.geo').write_text(t); mm.image.save('../tmp/largage/supply_crate.png'); print(n,'quads')
im=np.asarray(mm.image.convert('RGBA')).copy()
A=DEPOT if 'DEPOT' in globals() else lv.DEPOT
vieux=lv.actuel('airstrike','geo/supply_crate.geo')
tv=L.R.image('airstrike:entity/supply_crate') if (lv.actuel('airstrike','textures/entity/supply_crate.png')).exists() else None
print(vieux.exists(), tv is not None)
def neuf(cacher=()): 
    L.R.cache[("x","crate","textures/")]=im
    return L.geo_frappe('../tmp/largage/supply_crate.geo',"x:crate",cacher=cacher)
def ancien(cacher=()): return L.geo_frappe(vieux,'airstrike:entity/supply_crate',cacher=cacher)
fond=decor(-128,144,-128,144,teinte=HERBE)
T=(790,560)
FL=("emit_strobe",)
OU=("emit_strobe","straps","body/panel_f","body/panel_l","body/panel_r","body/lid")
c=[]
for o,ci,ch in (((-70,46,-92),(0,17,0),36),((80,30,70),(0,17,0),36)):
    for m in (ancien(FL),neuf(FL)): c.append(vue([fond,m],o,ci,T,ch,2))
for m in (ancien(OU),neuf(OU)): c.append(vue([fond,m],(-60,60,-80),(0,12,0),T,36,2))
o=Image.new('RGB',(T[0]*2+8,(T[1]+8)*3))
for i,q in enumerate(c): o.paste(q,((i%2)*(T[0]+8),(i//2)*(T[1]+8)))
o.save(sys.argv[1])
