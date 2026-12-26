import sys
from voir import *
import livrer as lv
P=Lecteur([lv.ASSETS])
fond=decor(-32,48,-32,48,sol="minecraft:block/smooth_stone")
T=(760,560)
c=[]
for n,o,ci,ch in (("loot_food_4",(16,17,22),(12.7,4,4.1),22),("loot_food_2",(16,15,30),(8,3,9),24),("loot_ammo_1",(10,12,18),(8.5,1.5,4.3),20),("loot_ammo_6",(12,14,30),(8.5,2.5,8),24)):
    m=P.modele("heraliz_loot:block/ark/"+n)
    c.append(vue([fond,m],o,ci,T,ch,3))
o=Image.new("RGB",(T[0]*2+8,T[1]*2+8))
for i,q in enumerate(c): o.paste(q,((i%2)*(T[0]+8),(i//2)*(T[1]+8)))
o.save(sys.argv[1])
