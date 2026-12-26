#version 150

// Repose la petite image sur l'écran. Là où tout est à la même distance, simple lissage. Au bord d'un joueur, d'un mur, d'un grillage : chaque point ne
// prend que ses voisins de la petite image qui sont à sa distance, sinon la fumée de derrière bave sur lui (halo) ou s'arrête en escalier.

uniform sampler2D Fumee;
uniform sampler2D Loin;
uniform sampler2D Profondeur;
uniform vec2 Taille;
uniform vec2 Petite;
uniform vec2 Vue;        // distances du plan proche et du plan lointain

out vec4 fragColor;

void main() {
    vec2 uv = gl_FragCoord.xy / Taille;
    vec4 c = texture(Fumee, uv);
    if (c.a + c.r + c.g + c.b < 0.004) discard;
    // moyenne et carré moyen des quatre voisins : s'ils sont tous à la même distance (à 5 % près), rien d'autre à lire
    vec2 v = texture(Loin, uv).rg;
    if (v.g - v.r * v.r > 0.0004) {
        vec2 q = uv * Petite - 0.5;
        ivec2 b = ivec2(floor(q)), m = ivec2(Petite) - 1;
        vec2 f = q - vec2(b);
        ivec2 p00 = clamp(b, ivec2(0), m), p11 = clamp(b + 1, ivec2(0), m), p10 = ivec2(p11.x, p00.y), p01 = ivec2(p00.x, p11.y);
        vec4 c00 = texelFetch(Fumee, p00, 0), c10 = texelFetch(Fumee, p10, 0), c01 = texelFetch(Fumee, p01, 0), c11 = texelFetch(Fumee, p11, 0);
        // fumée déjà opaque devant tout le monde : le lissage simple, sinon le contour d'un joueur caché se devinerait
        if (min(min(c00.a, c10.a), min(c01.a, c11.a)) < 0.975) {
            float d = texelFetch(Profondeur, ivec2(gl_FragCoord.xy), 0).r, ici = log2(2.0 * Vue.x * Vue.y / (Vue.x + Vue.y - (2.0 * d - 1.0) * (Vue.y - Vue.x)));
            vec4 e = vec4(texelFetch(Loin, p00, 0).r, texelFetch(Loin, p10, 0).r, texelFetch(Loin, p01, 0).r, texelFetch(Loin, p11, 0).r) - ici;
            vec4 w = (vec4((1.0 - f.x) * (1.0 - f.y), f.x * (1.0 - f.y), (1.0 - f.x) * f.y, f.x * f.y) + 0.02) / (e * e + 0.0008);
            c = (c00 * w.x + c10 * w.y + c01 * w.z + c11 * w.w) / (w.x + w.y + w.z + w.w);
            if (c.a + c.r + c.g + c.b < 0.004) discard;
        }
    }
    fragColor = c;
}
