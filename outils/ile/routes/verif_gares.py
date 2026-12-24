import sys; sys.path[:0]=['atelier/ile','atelier/ile/batiments']
import registre as R, traceback, os
os.chdir('atelier/ile'); R.charger(['batiments/gares_grande.py','batiments/gares_petites.py'])
for n in list(R.TOUS):
    if not n.startswith('gare'): continue
    for g in range(R.TOUS[n]['variantes'] if not R.TOUS[n]['unique'] else 1):
        try: v=R.construire(n,g); d=v.controler(False); print(n,g,'défauts',len(d),d[:6],'loot',len(v.loot))
        except Exception as e: print('ERREUR',n); traceback.print_exc(limit=-2)
