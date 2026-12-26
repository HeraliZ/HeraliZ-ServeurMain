package fr.heraliz.evenements.cargo;

import fr.heraliz.evenements.soldats.Engagement;
import fr.heraliz.evenements.soldats.Escouade;
import fr.heraliz.evenements.soldats.Escouades;
import fr.heraliz.evenements.soldats.Ordres;
import fr.heraliz.evenements.soldats.Poste;
import fr.heraliz.evenements.soldats.Role;
import fr.heraliz.evenements.soldats.Suivi;
import fr.heraliz.evenements.soldats.SupportsMobiles;
import fr.heraliz.evenements.soldats.Zone;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.phys.Vec3;

import javax.annotation.Nullable;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.UUID;

/**
 * Les gardes du cargo : un groupe de soldats par partie du navire (pont, château, machines, cales ; {@code cargo.json}), chacun sa zone et son alerte. Ils tirent à vue sur qui monte à bord,
 * ne quittent jamais leur zone, et suivent les escaliers et les coursives ({@link CheminsCargo}).
 */
final class GardesCargo {
    private final String id;
    private final SupportCargo support;
    private final List<Escouade> groupes = new ArrayList<>();
    /** Gardes tués par joueur (points de saison). */
    final Map<UUID, Integer> tues = new HashMap<>();

    GardesCargo(ServerLevel l, String id, CargoAncre a, Coque c, ReglagesCargo r) {
        this.id = id;
        support = new SupportCargo(a, c);
        SupportsMobiles.inscrire(false, support);
        Suivi suivi = new Suivi() {
            @Override
            public void mort(Escouade e, Role role, Vec3 ou, @Nullable ServerPlayer par) {
                if (par != null) tues.merge(par.getUUID(), 1, Integer::sum);
            }
        };
        for (ReglagesCargo.Groupe g : r.groupes) {
            List<Poste> postes = new ArrayList<>();
            for (ReglagesCargo.Garde p : g.gardes()) {
                Role role = role(p.role());
                postes.add(p.points().size() > 1 ? Poste.ronde(p.points(), role) : Poste.garde(p.points().get(0), p.cap(), role));
            }
            if (postes.isEmpty()) continue;
            Ordres o = Ordres.de(r.niveauGardes).engagement(Engagement.A_VUE).zone(Zone.boite(g.zone())).support(support);
            if (!r.butinGardes.isEmpty()) o = o.butin(r.butinGardes);
            if (r.porteeGardes > 0) o = o.portee(r.porteeGardes);
            CheminsCargo chemins = CheminsCargo.get();
            if (chemins != null) o = o.chemins(chemins);
            groupes.add(Escouades.creer(l, id + "/" + g.nom(), o, postes, suivi));
        }
    }

    private static Role role(String nom) {
        try {
            return Role.valueOf(nom.toUpperCase(Locale.ROOT));
        } catch (IllegalArgumentException e) {
            return Role.FUSILIER;
        }
    }

    int vivants() {
        int n = 0;
        for (Escouade e : groupes) n += e.vivants();
        return n;
    }

    int total() {
        int n = 0;
        for (Escouade e : groupes) n += e.total();
        return n;
    }

    /** Quelqu'un touche à une caisse : le groupe dont c'est la zone le prend pour cible. */
    void alerter(ServerPlayer p, CargoAncre a, ReglagesCargo r) {
        Vec3 q = a.versNavire(p.getX(), p.getY() + .5, p.getZ());
        for (int i = 0; i < groupes.size() && i < r.groupes.size(); i++) {
            if (r.groupes.get(i).zone().contains(q)) groupes.get(i).alerter(p);
        }
    }

    void retirer() {
        Escouades.retirer(id);
        SupportsMobiles.retirer(false, SupportCargo.ID);
        groupes.clear();
    }
}
