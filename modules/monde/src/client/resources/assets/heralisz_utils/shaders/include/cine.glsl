// Lumière de la cinématique d'arrivée, commune au décor et aux personnages : ambiance (ciel, sol), huit lampes, contre-jour, brume qui
// s'épaissit vers le bas, courbe de film. Places en blocs, axes du monde, comptées depuis la caméra. Mêmes formules que
// modules/monde/outils/train/differe.py, qui sert à régler les plans hors du jeu.

uniform vec4 Lampes[16];                 // par lampe : place et portée, puis couleur et adoucissement
uniform vec4 Ambiance[7];                // ciel, sol, contre-jour (sens, force), sa couleur, brume (couleur, densité), brume basse (hauteur, épaisseur, force, début), réglages (exposition, nombre de lampes, saturation, 0)

// nb : lampes à compter (les premières éclairent tout, les suivantes sont déjà cuites dans le décor et ne servent qu'aux acteurs et au train).
vec3 cine_lampes(vec3 p, vec3 n, vec3 v, float brillance, float combien, out vec3 reflet) {
    vec3 l = vec3(0.0);
    reflet = vec3(0.0);
    int nb = int(min(Ambiance[6].y, combien) + 0.5);
    for (int i = 0; i < 8; i++) {
        if (i >= nb) break;
        vec4 a = Lampes[i * 2], b = Lampes[i * 2 + 1];
        vec3 d = a.xyz - p;
        float r2 = dot(d, d);
        float k = max(0.0, 1.0 - r2 / (a.w * a.w));
        if (k <= 0.0) continue;
        float at = k * k / (b.w + r2);
        d *= inversesqrt(r2 + 1e-6);
        float nl = dot(n, d);
        l += b.rgb * at * clamp(nl * 0.80 + 0.20, 0.0, 1.0);
        if (brillance > 0.01) {
            vec3 h = normalize(d + v);
            reflet += b.rgb * at * max(nl, 0.0) * brillance * pow(max(dot(n, h), 0.0), 8.0 + 90.0 * brillance) * (0.4 + 3.0 * brillance);
        }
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

// loin : part de la brume (le ciel, peint sur une voûte proche, en garde peu).
vec3 cine_fin(vec3 c, vec3 p, float loin) {
    float d = length(p) * loin;
    float k = 1.0 - exp(-max(0.0, d - Ambiance[5].w) * Ambiance[4].w);
    float bas = Ambiance[5].z * exp(-max(0.0, p.y - Ambiance[5].x) / max(0.05, Ambiance[5].y));
    k = 1.0 - (1.0 - k) * exp(-d * bas);
    c = mix(c, Ambiance[4].rgb, k) * Ambiance[6].x;
    c = (c * (2.51 * c + 0.03)) / (c * (2.43 * c + 0.59) + 0.14);
    c = pow(clamp(c, 0.0, 1.0), vec3(1.0 / 2.2));
    return mix(vec3(dot(c, vec3(0.299, 0.587, 0.114))), c, Ambiance[6].z);
}
