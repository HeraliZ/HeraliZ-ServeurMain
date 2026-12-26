package fr.heraliz.noyau.serveur.perf;

import fr.heraliz.noyau.HeralizNoyau;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.NbtIo;

import java.io.DataOutput;
import java.io.DataOutputStream;
import java.io.IOException;
import java.io.OutputStream;
import java.util.concurrent.locks.LockSupport;

/**
 * Tronçons toujours enregistrés entiers (24/12, défaut de Minecraft 1.20.1 vu dans les essais : « Failed to store chunk »).
 * <p>
 * Un tronçon qui se décharge puis se recharge aussitôt (mort, téléportation, aller-retour) était relu dans l'objet même qui
 * attendait son écriture ; la relecture y pose puis retire un repère pendant que l'autre fil l'écrit : l'écriture casse au
 * milieu, et Minecraft enregistre quand même le début. Le tronçon coupé est illisible : relu avant d'être réécrit, il est
 * remplacé par un terrain neuf (un trou dans la carte ou dans une base).
 * </p>
 * <ul>
 *     <li>{@link fr.heraliz.noyau.serveur.mixin.TronconEnAttenteMixin} : la relecture reçoit une copie, comme Mojang l'a fait
 *     dans les versions suivantes ({@link #copier}) ;</li>
 *     <li>{@link fr.heraliz.noyau.serveur.mixin.TronconEntierMixin} : le tronçon est d'abord écrit en mémoire, en entier
 *     ({@link #preparer}, repris s'il change pendant ce temps) ; rien n'est posé sur le disque avant : au pire, l'ancien reste.</li>
 * </ul>
 * Fils d'écriture de Minecraft (un seul à la fois par dossier), jamais le fil du serveur.
 */
public final class EcritureTroncons {
   /** Essais avant d'abandonner, l'attente double à chaque fois (0,2 ms puis 0,4 ms… : 25 ms en tout). */
   private static final int ESSAIS = 8;
   /** Tampon gardé d'une écriture à l'autre ; plus gros, il est rendu. */
   private static final int DEPART = 1 << 16, GARDE = 1 << 21;
   /** Compteurs de /diag etat (approximatifs : écrits par plusieurs fils). */
   public static volatile long copies, reprises, abandons;

   private EcritureTroncons() {
   }

   /** Copie d'un tronçon qui attend son écriture ; s'il change sans arrêt, l'objet lui-même (comme Minecraft). */
   public static CompoundTag copier(CompoundTag contenu) {
      for (int essai = 0; essai < ESSAIS; essai++) {
         try {
            CompoundTag c = contenu.copy();
            copies++;
            return c;
         } catch (RuntimeException enCoursDeChangement) {
            if (essai + 1 < ESSAIS) attendre(essai);
         }
      }
      abandons++;
      HeralizNoyau.LOG.warn("[carte] tronçon en attente d'écriture impossible à copier : relu comme Minecraft");
      return contenu;
   }

   /** Écrit le tronçon en entier dans un tampon ({@code ancien} s'il peut resservir), ou lève une erreur sans rien poser ailleurs. */
   public static Tampon preparer(CompoundTag contenu, Tampon ancien) throws IOException {
      Tampon t = ancien == null || ancien.octets.length > GARDE ? new Tampon() : ancien;
      for (int essai = 0; ; essai++) {
         t.taille = 0;
         try {
            NbtIo.write(contenu, (DataOutput) new DataOutputStream(t));
            return t;
         } catch (RuntimeException enCoursDeChangement) {
            if (essai + 1 >= ESSAIS) {
               abandons++;
               throw enCoursDeChangement;
            }
            reprises++;
            attendre(essai);
         }
      }
   }

   private static void attendre(int essai) {
      LockSupport.parkNanos(200_000L << essai);
   }

   /** Suite d'octets en mémoire, sans verrou (un seul fil à la fois). */
   public static final class Tampon extends OutputStream {
      private byte[] octets = new byte[DEPART];
      private int taille;

      private void place(int plus) {
         int faut = taille + plus;
         if (faut < 0) throw new OutOfMemoryError("tronçon de plus de 2 Go");
         if (faut > octets.length) octets = java.util.Arrays.copyOf(octets, Math.max(faut, octets.length > Integer.MAX_VALUE / 2 ? Integer.MAX_VALUE - 8 : octets.length * 2));
      }

      @Override
      public void write(int b) {
         place(1);
         octets[taille++] = (byte) b;
      }

      @Override
      public void write(byte[] b, int debut, int n) {
         place(n);
         System.arraycopy(b, debut, octets, taille, n);
         taille += n;
      }

      /** Recopie tout dans la vraie sortie. */
      public void verser(DataOutput sortie) throws IOException {
         sortie.write(octets, 0, taille);
      }
   }
}
