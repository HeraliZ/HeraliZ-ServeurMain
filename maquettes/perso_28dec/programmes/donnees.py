"""Les apparences dessinées : deux visages et trois tenues du créateur, puis les trois PNJ tels qu'ils sont écrits dans serveur/config/heraliz_quetes/pnj."""
import json
from moteur import RACINE

V1 = dict(skin_tone="light", eye_shape="almond", eye_color="blue_grey", brow_style="thick", nose_style="medium", mouth_style="neutral", hair_style="quiff", hair_color="brown", facial_hair="short_beard")
V2 = dict(skin_tone="brown", eye_shape="almond", eye_color="dark_brown", brow_style="natural", nose_style="medium", mouth_style="full", hair_style="fade", hair_color="black", facial_hair="stubble")
T1 = dict(shirt_style="flannel", shirt_color="red", shirt_color2="black", pants_style="jeans", pants_color="denim", shoes_style="boots", shoes_color="brown")
T2 = dict(shirt_style="hoodie", shirt_color="mustard", shirt_color2="white", pants_style="cargo", pants_color="olive", shoes_style="sneakers", shoes_color="navy")
T3 = dict(shirt_style="jacket", shirt_color="forest", shirt_color2="light_grey", pants_style="trousers", pants_color="khaki", shoes_style="hiking_boots", shoes_color="brown")
JOUEURS = [("Bûcheron", {**V1, **T1}), ("Sweat et cargo", {**V2, **T2}), ("Veste de sortie", {**V1, **T3})]


def pnj(i):
    a = json.load(open(RACINE / f"serveur/config/heraliz_quetes/pnj/{i}.json", encoding="utf-8"))["apparence"]
    return {k: str(v) if isinstance(v, int) else v for k, v in a.items()}
