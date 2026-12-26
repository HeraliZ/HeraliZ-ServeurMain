"""telecharger.py : les photos de matières des murs (ambientCG, licence CC0, 1K en JPG), chacune dans son dossier de
work/murs_v4/matieres/ (ou MURS_V4_TRAVAIL). Une matière déjà là n'est pas reprise."""
import io, os, urllib.request, zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
D=Path(os.environ.get('MURS_V4_TRAVAIL') or Path(__file__).resolve().parents[4]/'work/murs_v4')/'matieres'
MATIERES='Bark001 Bark002 Bark003 Bark014 Concrete030 Concrete042A Concrete044D CorrugatedSteel007C DiamondPlate008C DiamondPlate008D Metal021 Metal022 Metal041B Metal041C Rock022 Rock050 Wood049 Wood059 Wood060 Wood062 Wood076'.split()
def une(n):
    d=D/n
    if d.is_dir() and any(d.iterdir()): return n,'déjà là'
    r=urllib.request.Request('https://ambientcg.com/get?file=%s_1K-JPG.zip'%n,headers={'User-Agent':'texture-tool/1.0'})
    with zipfile.ZipFile(io.BytesIO(urllib.request.urlopen(r,timeout=120).read())) as z:
        d.mkdir(parents=True,exist_ok=True); k=0
        for f in z.namelist():
            if f.lower().endswith('.jpg') and '/' not in f and '\\' not in f and '..' not in f: (d/f).write_bytes(z.read(f)); k+=1
    return n,'%d images'%k
if __name__=='__main__':
    with ThreadPoolExecutor(8) as p:
        for n,r in p.map(une,MATIERES): print(n,r)
