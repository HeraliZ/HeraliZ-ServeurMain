import sys
from nvg_vue import *
from voir import police, DEPOT
from PIL import ImageDraw
S = Path("TRAVAIL"); A = DEPOT / "maquettes/armures_24dec"
def grande(f, w=1280, h=720): p = nuit(S / f); q = Image.fromarray((p * 255).astype(np.uint8)); k = max(w / q.width, h / q.height); q = q.resize((round(q.width * k), round(q.height * k)), Image.LANCZOS); x, y = (q.width - w) // 2, (q.height - h) // 2; return np.asarray(q.crop((x, y, x + w, y + h)), F) / 255
def img(a): return Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8))
def lum(a): return float((a @ LW).mean())
def centre(a): h, w = a.shape[:2]; return lum(a[int(h * .4):int(h * .6), int(w * .4):int(w * .6)])
def main():
    ph = grande("jeu8/img_ci_visuel_apres/v1_foret_apres.jpg"); T = {"nocturne_cheveche": "Chevêche : un seul tube, ancienne génération ; l'autre œil voit la nuit", "nocturne_hulotte": "Hulotte : deux tubes, vert classique, grain moyen", "nocturne_effraie": "Effraie : deux tubes récents, plus large et plus propre", "nocturne_grand_duc": "Grand-duc : quatre tubes panoramiques, phosphore blanc"}
    w, h = 790, 444; im = Image.new("RGB", (w * 2 + 12, 60 + (h + 44) * 3), (20, 23, 28)); d = ImageDraw.Draw(im); d.text((16, 12), "Vue à travers les lunettes (simulée sur une vraie photo du jeu)", fill=(240, 240, 238), font=police(27))
    av = ancienne(ph); L_ = [("Aujourd'hui : la même image verte pour les quatre casques", av)]; print("avant : centre", round(centre(av), 3), "écran", round(lum(av), 3))
    for n, t in T.items():
        v = vue(ph, n); L_.append((t, v)); print(n, "centre", round(centre(v), 3), "écran", round(lum(v), 3)); (A / "page").mkdir(parents=True, exist_ok=True); img(av).save(A / f"page/vue_{n}_avant.jpg", quality=85); img(v).save(A / f"page/vue_{n}_apres.jpg", quality=85)
    L_.append(("Un tir tout près éblouit un instant (Hulotte)", vue(ph, "nocturne_hulotte", eclat=.75, ou=(.60, .47))))
    for i, (t, v) in enumerate(L_): x, y = (i % 2) * (w + 12), 60 + (i // 2) * (h + 44); d.text((x + 14, y + 10), t, fill=(232, 150, 120) if i == 0 else (205, 214, 222), font=police(17)); im.paste(img(v).resize((w, h), Image.LANCZOS), (x, y + 40))
    f = A / "planches/vue_nocturne.jpg"; im.save(f, quality=86, optimize=True, progressive=True); print(f, im.size, f.stat().st_size // 1024, "Ko")
if __name__ == "__main__": main()
