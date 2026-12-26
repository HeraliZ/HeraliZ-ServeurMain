"""ci_nocturne.json : la vue à travers les quatre casques de vision nocturne, en forêt puis en ville, la nuit ; éblouissement par une lampe."""
from commun import S
s=S(); s.att(60); s.fermer(20); s.con('gamemode adventure @j','effect give @j minecraft:resistance infinite 4 true','effect give @j minecraft:slow_falling infinite 1 true','cycle pause','cycle heure 23:30','weather clear 100000')
def casque(n,ouvert=True): s.con(f'item replace entity @j armor.head with heraliz_armory:{n}{{NvgDown:{1 if ouvert else 0}b}}')
F=(560.5,73,440.5)
s.tp(*F,200,200,-2); s.E.append({"regard":[200,-2]}); s.att(40); s.cap('nv_sans')
for n in ('cheveche','hulotte','effraie','grand_duc'):
    casque(f'nocturne_{n}_head'); s.att(90); s.E.append({"regard":[200,-2]}); s.att(20); s.e(ips='nv '+n); s.cap('nv_'+n)
V=(-1000.5,70,770.5); s.con('item replace entity @j armor.head with minecraft:air'); s.tp(*V,220,90,-4); s.E.append({"regard":[90,-4]}); s.att(40); s.cap('nv_ville_sans')
for n in ('hulotte','grand_duc'):
    casque(f'nocturne_{n}_head'); s.att(90); s.cap('nv_ville_'+n)
s.con('execute at @j run setblock ~-5 ~1 ~ minecraft:lantern'); s.att(60); s.cap('nv_lampe')
s.ecrire('ci_nocturne.json',"Vue à travers les quatre casques de vision nocturne (24/12), forêt puis ville, la nuit, et éblouissement par une lampe.",{"vue":6,"largeur":1600})
