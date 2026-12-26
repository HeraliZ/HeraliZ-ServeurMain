import sys
from vue_casque import *
L_ = [("titan_a", "titan", "Titan A", "casque d'assaut lourd : coque ronde compacte, visière pare-balles à fente vitrée épaisse, charnières, collier matelassé"), ("titan_b", "titan", "Titan B", "démineur moderne : coque lisse, grande visière bombée d'un seul tenant dans un cadre épais, ventilation plate à l'arrière"), ("vipere_casque", "vipere", "Vipère", "casque « high-cut » : housse camouflée, rails, platine frontale, casque audio et micro, mentonnière en Y")]
def faces(r, n, p="head"): import json; d = json.loads((r / "armor" / n / f"{p}.json").read_text()); return sum(len(c["faces"]) for v in d.get("parts", {}).values() for c in v) + sum(len(v) for v in d.get("faces", {}).values())
def main(out):
    W, w0, H, T = 338, 232, 430, 58; im = Image.new("RGB", (w0 + 8 + W * 4, 56 + (H + T) * 3), (20, 23, 28)); d = ImageDraw.Draw(im); d.text((16, 11), "Trois casques refaits à neuf : matériel réel, ultra propre", fill=(242, 242, 240), font=police(27))
    for i, (c, b, nom, txt) in enumerate(L_):
        y = 56 + i * (H + T); d.text((w0 + 20, y + 6), nom, fill=(150, 226, 160), font=police(22)); d.text((w0 + 20 + d.textlength(nom, font=police(22)) + 12, y + 11), txt, fill=(198, 204, 212), font=police(15, False)); d.text((14, y + 10), "aujourd'hui", fill=(236, 156, 126), font=police(16))
        im.paste(vues(b, None, w0, H, (38,), dist=62, cible=(0, 27.0, 0)), (0, y + T - 14)); im.paste(vues(b, c, W, H, visage=b != "vipere", dist=50, cible=(0, 27.4, 0)), (w0 + 8, y + T - 14))
        for k, t in enumerate(("face", "trois quarts", "profil", "dos")): d.text((w0 + 18 + k * W, y + T - 14 + H - 24), t, fill=(255, 255, 255), font=police(14), stroke_width=2, stroke_fill=(24, 30, 38))
        d.text((12, y + T - 14 + H - 24), f"{faces(AVANT, b)} faces", fill=(255, 255, 255), font=police(14), stroke_width=2, stroke_fill=(24, 30, 38)); t = f"{faces(S3, c)} faces"; d.text((w0 + W * 4 - 6 - d.textlength(t, font=police(14)), y + T - 14 + H - 24), t, fill=(255, 255, 255), font=police(14), stroke_width=2, stroke_fill=(24, 30, 38))
    im.save(out, quality=87, optimize=True, progressive=True); print(out, im.size, os.path.getsize(out) // 1024, "Ko")
main(sys.argv[1])
