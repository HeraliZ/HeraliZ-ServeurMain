from nvg_vue import *
S = Path("TRAVAIL"); ph = nuit(S / "jeu8/img_ci_visuel_apres/v1_foret_apres.jpg"); big = np.asarray(Image.fromarray((ph * 255).astype(np.uint8)).resize((780, 439), Image.BICUBIC), F) / 255
lw = np.array([.299, .587, .114], F)
def v(T, teinte, n="nocturne_grand_duc"):
    im = fabriquer(n); h, w = big.shape[:2]; t = np.dstack([np.asarray(Image.fromarray((im[..., q] * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), F) / 255 for q in range(4)]); tube, noir = t[..., 0] / .8, t[..., 1]; L0 = .22; T = np.array(T, F); cible = .537 * L0 + VOILE; c = np.array(teinte, F); c = c / (c @ lw); m = big.mean((0, 1)); m = m / (m @ lw) * L0; k = cible - (m * T) @ lw
    o = (big * T + c * k * tube[..., None]) * (1 - noir[..., None]) + t[..., 3:] * c * .1; print(T, teinte, "voile", round(float(k), 3), "clarté", round(float((o @ lw)[180:260, 300:480].mean()), 3)); return Image.fromarray((np.clip(o, 0, 1) * 255).astype(np.uint8))
L_ = [v((.537,) * 3, (.52, .82, 1.0)), v((.70, .50, .85), (.60, .84, 1.0)), v((.95, .62, 1.15), (.62, .86, 1.0)), v((.95, .70, 1.05), (.70, .90, 1.0)), v((.30, .75, .35), (.22, 1, .33), "nocturne_hulotte"), v((.35, .70, .60), (.30, 1, .72), "nocturne_effraie")]
im = Image.new("RGB", (780 * 2, 439 * 3))
for i, q in enumerate(L_): im.paste(q, ((i % 2) * 780, (i // 2) * 439))
im.save("../sortie/essai_nvg.png")
