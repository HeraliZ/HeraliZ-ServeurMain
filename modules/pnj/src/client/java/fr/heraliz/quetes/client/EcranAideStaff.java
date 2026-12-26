package fr.heraliz.quetes.client;

import fr.heraliz.quetes.client.kit.Echelle;
import fr.heraliz.quetes.client.kit.HzButton;
import fr.heraliz.quetes.client.kit.SonsUi;
import fr.heraliz.quetes.client.kit.Ui;
import fr.heraliz.quetes.reseau.Reseau;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;
import org.lwjgl.glfw.GLFW;

import java.util.ArrayList;
import java.util.List;

/**
 * « Appeler le staff » pendant le tutoriel (03/11, réponse du propriétaire : « aucune commande pendant le tutoriel, SAUF
 * pouvoir appeler le staff ») : le chat reste caché ({@link ChatTutoriel}) ; T ou / ouvrent cette petite fenêtre à la
 * place. On écrit son problème, Entrée ou « Envoyer » joue {@code /aide <message>} (HeraliZ Grades : staff connecté et
 * salon Discord du staff, une fois par minute au plus). Aucune autre commande ne peut partir d'ici.
 * <p>18/11 (demande du propriétaire : « pouvoir quitter le tuto si on ne veut pas le faire ») : « Quitter le tuto », en
 * rouge à gauche ; le premier clic demande de confirmer (le bouton le dit), le second l'envoie au serveur (paquet Action 6 :
 * visite du Guide et tutoriel des bases arrêtés, inventaire rendu, retour au spawn).</p>
 * <p>23/12 : titre et croix de la charte ; la croix remplace « Annuler » (même effet) et laisse la place à « Quitter le tuto »,
 * qui débordait de son bouton et du panneau ; panneau à la hauteur de son texte.</p>
 */
final class EcranAideStaff extends Screen {
    private static final int MAX = 160, PW = 280, MARGE = 14, LIGNE = 10, TEXTE = 33;
    private String texte = "";
    private int px, py, ph;
    private List<String> aide = List.of();
    /** Premier clic sur « Quitter le tuto » fait : le suivant l'envoie. */
    private boolean confirmer;
    private HzButton quitter;

    private EcranAideStaff() {
        super(Component.translatable("gui.heraliz_quetes.aide_staff.titre"));
    }

    /** La fenêtre qui s'ouvre à la place du chat (T, /) tant qu'il est caché. */
    static EcranAideStaff nouveau() {
        SonsUi.ouvrir(0.5F);
        return new EcranAideStaff();
    }

    @Override
    protected void init() {
        // explication, coupée en lignes à la largeur du panneau
        aide = lignes(font, TexteClient.tr("gui.heraliz_quetes.aide_staff.aide"), PW - 2 * MARGE);
        ph = TEXTE + aide.size() * LIGNE + 8 + 22 + 14 + 20 + MARGE;
        Echelle.forcer(this, PW, ph);
        px = (width - PW) / 2;
        py = (height - ph) / 2;
        int bw = (PW - 2 * MARGE - 8) / 2, y = py + ph - MARGE - 20;
        quitter = addRenderableWidget(new HzButton(px + MARGE, y, bw, 20, Component.translatable(confirmer
                ? "gui.heraliz_quetes.aide_staff.quitter_sur" : "gui.heraliz_quetes.aide_staff.quitter"), Ui.MUTED, this::quitter).danger());
        addRenderableWidget(new HzButton(px + PW - MARGE - bw, y, bw, 20, Component.translatable("gui.heraliz_quetes.aide_staff.envoyer"), Ui.OK,
                this::envoyer).look(HzButton.Look.PRIMARY));
    }

    /** « Quitter le tuto » : le premier clic demande de confirmer (le bouton le dit), le second l'envoie au serveur. */
    private void quitter() {
        if (!confirmer) {
            confirmer = true;
            quitter.setMessage(Component.translatable("gui.heraliz_quetes.aide_staff.quitter_sur"));
            SonsUi.clic(0.6F);
            return;
        }
        Reseau.CANAL.sendToServer(new Reseau.Action(6, ""));
        SonsUi.clic(0.8F);
        onClose();
    }

    private void envoyer() {
        String m = texte.strip();
        var co = Minecraft.getInstance().getConnection();
        if (m.isEmpty() || co == null) return;
        co.sendCommand("aide " + m);
        SonsUi.clic(0.8F);
        onClose();
    }

    @Override
    public boolean mouseClicked(double mx, double my, int b) {
        if (b == 0 && Ui.surCroix(mx, my, px + PW - 22, py + 8)) {
            SonsUi.clic(0.6F);
            onClose();
            return true;
        }
        return super.mouseClicked(mx, my, b);
    }

    @Override
    public boolean charTyped(char c, int mods) {
        if (c >= 32 && c != '§' && texte.length() < MAX) {
            texte += c;
            return true;
        }
        return super.charTyped(c, mods);
    }

    @Override
    public boolean keyPressed(int key, int scan, int mods) {
        if (key == GLFW.GLFW_KEY_BACKSPACE) {
            if (!texte.isEmpty()) texte = texte.substring(0, texte.offsetByCodePoints(texte.length(), -1));
            return true;
        }
        if (key == GLFW.GLFW_KEY_ENTER || key == GLFW.GLFW_KEY_KP_ENTER) {
            envoyer();
            return true;
        }
        if (key == GLFW.GLFW_KEY_V && (mods & GLFW.GLFW_MOD_CONTROL) != 0) {
            String clip = Minecraft.getInstance().keyboardHandler.getClipboard();
            if (clip != null) for (char c : clip.replace('\n', ' ').replace('\r', ' ').toCharArray()) charTyped(c, 0);
            return true;
        }
        return super.keyPressed(key, scan, mods);
    }

    @Override
    public boolean isPauseScreen() {
        return false;
    }

    @Override
    public void removed() {
        Echelle.restaurer();
        super.removed();
    }

    @Override
    public void render(GuiGraphics g, int mx, int my, float pt) {
        Font f = font;
        Ui.fond(g, width, height);
        Ui.glass(g, px, py, PW, ph, 225);
        Ui.titre(g, f, Ui.ellipsis(f, TexteClient.tr("gui.heraliz_quetes.aide_staff.titre"), Ui.TITRE, PW - MARGE - 32), px + MARGE, py + 9);
        Ui.croix(g, f, px + PW - 22, py + 8, Ui.surCroix(mx, my, px + PW - 22, py + 8));
        for (int i = 0; i < aide.size(); i++) g.drawString(f, Ui.lit(aide.get(i), Ui.SMALL), px + MARGE, py + TEXTE + i * LIGNE, Ui.argb(Ui.MUTED, 255), false);
        // champ du message : la fin du texte tapé si elle dépasse
        int cx = px + MARGE, cy = py + TEXTE + aide.size() * LIGNE + 8, cw = PW - 2 * MARGE;
        Ui.soft(g, cx, cy, cw, 22, Ui.argb(0x000000, 120));
        Ui.softOutline(g, cx + 1, cy + 1, cw - 2, 20, Ui.argb(0xFFFFFF, 60));
        String vu = texte;
        while (!vu.isEmpty() && f.width(Ui.lit(vu + "_", Ui.FONT)) > cw - 12) vu = vu.substring(1);
        if (texte.isEmpty()) {
            g.drawString(f, Ui.lit(TexteClient.tr("gui.heraliz_quetes.aide_staff.invite"), Ui.FONT), cx + 6, cy + 7, Ui.argb(Ui.MUTED, 255), false);
        } else {
            g.drawString(f, Ui.lit(vu + ((System.currentTimeMillis() / 500) % 2 == 0 ? "_" : ""), Ui.FONT), cx + 6, cy + 7, Ui.argb(Ui.TEXT, 255), false);
        }
        super.render(g, mx, my, pt);
    }

    /** Coupe un texte en lignes de {@code largeur} au plus (par mots), dans la petite police. */
    private static List<String> lignes(Font f, String s, int largeur) {
        List<String> out = new ArrayList<>();
        String cur = "";
        for (String mot : s.split(" ")) {
            String essai = cur.isEmpty() ? mot : cur + " " + mot;
            if (!cur.isEmpty() && f.width(Ui.lit(essai, Ui.SMALL)) > largeur) {
                out.add(cur);
                cur = mot;
            } else {
                cur = essai;
            }
        }
        if (!cur.isEmpty()) out.add(cur);
        return out;
    }
}
