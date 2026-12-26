// Lumière de la cinématique d'arrivée, commune au décor et aux personnages : ambiance (ciel, sol), huit lampes, contre-jour, brume qui
// s'épaissit vers le bas, courbe de film. Places en blocs, axes du monde, comptées depuis la caméra. Mêmes formules que
// modules/monde/outils/train/differe.py, qui sert à régler les plans hors du jeu.

uniform vec4 Lampes[16];                 // par lampe : place et portée, puis couleur et adoucissement
uniform vec4 Ambiance[7];                // ciel, sol, contre-jour (sens, force), sa couleur, brume (couleur, densité), brume basse (hauteur, épaisseur, force, début), réglages (exposition, nombre de lampes, saturation, 0)

// nb : lampes à compter (les premières éclairent tout, les suivantes sont déjà cuites dans le décor et ne servent qu'aux acteurs et au train).
vec3 cine_lampes(vec3 p, vec3 n, float combien) {
    vec3 l = vec3(0.0);
    int nb = int(min(Ambiance[6].y, combien) + 0.5);
    for (int i = 0; i < 8; i++) {
        if (i >= nb) break;
        vec4 a = Lampes[i * 2], b = Lampes[i * 2 + 1];
        vec3 d = a.xyz - p;
        float r2 = dot(d, d);
        float k = max(0.0, 1.0 - r2 / (a.w * a.w));
        if (k <= 0.0) continue;
        l += b.rgb * (k * k / (b.w + r2) * clamp(dot(n, d) * inversesqrt(r2 + 1e-6) * 0.80 + 0.20, 0.0, 1.0));
    }
    return l;
}

vec3 cine_ambiance(vec3 n, vec3 v) {
    float h = n.y * 0.5 + 0.5;
    vec3 l = mix(Ambiance[1].rgb, Ambiance[0].rgb, h);
    float f = 1.0 - clamp(dot(n, v), 0.0, 1.0);
    f *= f;
    return l + Ambiance[3].rgb * Ambiance[2].w * f * clamp(dot(n, Ambiance[2].xyz) + 0.35, 0.0, 1.0);
}

// Racine et puissance 2,2 de l'écran, en quelques multiplications (écart : moins de 1 sur 255).
vec3 cine_lineaire(vec3 c) {
    return c * c * (0.73 + 0.27 * c);
}

// Part de brume à cet endroit ; loin : le ciel, peint sur une voûte proche, en garde peu.
float cine_brume(vec3 p, float loin) {
    float d = length(p) * loin;
    float bas = Ambiance[5].z * exp(-max(0.0, p.y - Ambiance[5].x) / max(0.05, Ambiance[5].y));
    return 1.0 - exp(-max(0.0, d - Ambiance[5].w) * Ambiance[4].w - d * bas);
}

// Brume, exposition, courbe de film, couleurs.
vec3 cine_film(vec3 c, float brume) {
    c = mix(c, Ambiance[4].rgb, brume) * Ambiance[6].x;
    c = clamp((c * (2.51 * c + 0.03)) / (c * (2.43 * c + 0.59) + 0.14), 0.0, 1.0);
    c = sqrt(c);
    c *= 1.0 + 0.25 * (1.0 - c) * (1.0 - c);
    return mix(vec3(dot(c, vec3(0.299, 0.587, 0.114))), c, Ambiance[6].z);
}

vec3 cine_fin(vec3 c, vec3 p, float loin) {
    return cine_film(c, cine_brume(p, loin));
}
