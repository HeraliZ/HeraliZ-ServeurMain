"""Écrit data/heralisz_train.dat dans le dossier d'un monde : ce monde utilise la voie de la nouvelle île (reseau_v4) et ses trains roulent.
Le même nom de réseau fait aussi apparaître les lignes blanches, bordures et trottoirs dessinés.

    python donnees_train.py <dossier du monde>       ou   from donnees_train import ecrire ; ecrire(dossier)"""
import gzip,struct,sys
from pathlib import Path
def _t(n): b=n.encode(); return struct.pack('>H',len(b))+b
def ecrire(monde,reseau='reseau_v4',actif=True):
    d=b'\x01'+_t('actif')+struct.pack('>b',int(actif))+b'\x04'+_t('decalage')+struct.pack('>q',0)+b'\x08'+_t('reseau')+_t(reseau)+b'\x0a'+_t('voie')+b'\0'+b'\0'
    o=b'\x0a\0\0'+b'\x0a'+_t('data')+d+b'\x03'+_t('DataVersion')+struct.pack('>i',3465)+b'\0'; f=Path(monde)/'data/heralisz_train.dat'; f.parent.mkdir(parents=True,exist_ok=True); f.write_bytes(gzip.compress(o,mtime=0)); return f
if __name__=='__main__': print(ecrire(sys.argv[1]))
