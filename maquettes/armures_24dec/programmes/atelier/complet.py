"""Le dossier de livraison contient TOUTES les pièces des tenues touchées : le copier par-dessus le dépôt suffit, même si une pièce est redevenue celle d'origine."""
import shutil; from pathlib import Path
S = Path('TRAVAIL/armures'); L = S / 'dix/livraison/assets/heraliz_armory'; A = S / 'avant_repo/modules/equipement/src/client/resources/assets/heraliz_armory'; k = 0
for t in 'citadin ranger gardien cobra siberie vipere belier blizzard ours mastodonte meute rescape woodland'.split():
    for f in sorted((A / f'armor/{t}').glob('*.json')):
        q = L / f'armor/{t}' / f.name
        if not q.exists(): q.parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(f, q); k += 1; print('remise telle quelle :', t, f.stem)
print(k, 'pièces d\'origine ajoutées,', len(list((L / 'armor').rglob('*.json'))), 'modèles')
