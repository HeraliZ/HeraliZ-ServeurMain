"""Clairval : petite ville du centre, au carrefour des routes. Place de la mairie au croisement, Grand-Rue en S, lotissements en boucles, source et lavoir au sud."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _urbain as U  # noqa: E402

ID = "clairval"


def dessiner():
    v = U.Ville(ID, marge=60, graine=11)
    (n2, d2), (n1, d1), (n6, d6), (d14, d3) = v.porte("N2"), v.porte("N1"), v.porte("N6"), v.porte("D14")
    # Grand-Rue : de la route de Valmont (ouest) à celle de Vertigny (est), en S autour de la place
    v.rue("grand_rue", "avenue", [n2, (-10, 534), (26, 520), (62, 497), (92, 478), (120, 462), (148, 452), (178, 434), (206, 414), (236, 404), (268, 403), (304, 392)])
    v.rue("route_lac", "rue", [n1, (18, 598), (32, 580), (42, 556), (50, 530), ("grand_rue", 58, 500)])
    v.rue("route_sud", "avenue", [n6, (211, 636), (206, 606), (193, 576), (176, 548), (160, 522), (143, 494), ("grand_rue", 132, 458)])
    v.rue("route_nord", "avenue", [d14, (62, 312), (82, 336), (97, 362), (106, 392), (116, 422), ("grand_rue", 126, 460)])
    v.tracer()
    return v


if __name__ == "__main__":
    import time
    t = time.time()
    v = dessiner()
    print("%.1f s" % (time.time() - t), [(r.nom, round(r.L), "droit", r.droit()) for r in v.rues.values()], v.avis)
    print(v.image(str(U.ILE / "planches/villes/clairval_plan.jpg"), 2))
