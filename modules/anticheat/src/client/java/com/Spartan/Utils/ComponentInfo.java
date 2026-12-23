package com.Spartan.Utils;

import com.Spartan.Spartan;
import java.security.MessageDigest;
import oshi.SystemInfo;
import oshi.hardware.ComputerSystem;
import oshi.hardware.HardwareAbstractionLayer;

public class ComponentInfo {
    /** Identifiant de la carte mère, lu une seule fois ; null tant qu'il n'est pas prêt. */
    private static volatile String uuid;
    private static boolean demarre;

    /**
     * Lit l'identifiant de la carte mère sur un fil à part, dès l'écran titre (audit du 23/12). Avant, il était relu à
     * chaque connexion sur le fil du jeu, sans protection : cette lecture passe par un service de Windows (WMI), sans
     * limite de temps. Service lent ou bloqué : jeu figé, jeton du launcher envoyé trop tard, joueur honnête refusé ;
     * bibliothèque retenue par un antivirus : jeu fermé à chaque connexion.
     */
    public static void demarrer() {
        if (demarre) {
            return;
        }
        demarre = true;
        Thread t = new Thread(() -> {
            String lu;
            try {
                lu = getSystemUUID();
            } catch (Throwable e) {
                Spartan.LOGGER.warn("[Spartan] Identifiant de la carte mère illisible : {}", e.toString());
                lu = null;
            }
            uuid = lu == null || lu.isBlank() ? "unknown" : lu;
        }, "Spartan-materiel");
        t.setDaemon(true);
        t.start();
    }

    /** L'identifiant de la carte mère (« unknown » : illisible, ignoré par le serveur), ou null s'il n'est pas encore lu. */
    public static String uuidSiPret() {
        return uuid;
    }

    private static String getSystemUUID() {
        SystemInfo si = new SystemInfo();
        HardwareAbstractionLayer hal = si.getHardware();
        ComputerSystem cs = hal.getComputerSystem();
        return cs.getHardwareUUID();
    }

    public static String getHWID() {
        try {
            String computerName = System.getenv("COMPUTERNAME");
            String processorId = System.getenv("PROCESSOR_IDENTIFIER");
            String processorLevel = System.getenv("PROCESSOR_LEVEL");
            // Ces variables n'existent que sous Windows. Ailleurs, le hash serait
            // identique pour tous les joueurs de même nom de session : inexploitable.
            if (computerName == null || computerName.isBlank() || processorId == null || processorLevel == null) {
                return "unknown";
            }
            String toEncrypt = computerName
                + System.getProperty("user.name")
                + processorId
                + processorLevel;
            MessageDigest md = MessageDigest.getInstance("MD5");
            md.update(toEncrypt.getBytes());
            StringBuffer hexString = new StringBuffer();
            byte[] byteData = md.digest();

            for (byte aByteData : byteData) {
                String hex = Integer.toHexString(0xFF & aByteData);
                if (hex.length() == 1) {
                    hexString.append('0');
                }

                hexString.append(hex);
            }

            return hexString.toString();
        } catch (Exception e) {
            e.printStackTrace();
            return "Error";
        }
    }
}
