#version 150

// Fumée éclairée de trois côtés par l'image (rouge : du haut, vert : de la gauche, bleu : de la droite), creux qui rougeoient tant qu'elle est
// chaude, bords qui s'effilochent. Couleur déjà multipliée par l'opacité : une lueur s'ajoute (opacité 0), la fumée couvre, en un seul dessin.
// Même calcul que l'aperçu modules/monde/outils/aeronefs/effets_apercu.py.

uniform sampler2D Sampler0;

uniform vec4 ColorModulator;
uniform float FogStart;
uniform float FogEnd;
uniform vec4 FogColor;
uniform vec4 Soleil;
uniform vec4 Foyer;
uniform float Braise;

in vec3 vue;
in vec4 couleur;
in vec2 texCoord0;
in vec3 lumiere;
in vec3 genre;

out vec4 fragColor;

vec3 braise(float t) {
    vec3 a = smoothstep(vec3(0.10, 0.30, 0.68), vec3(0.55, 0.90, 1.18), vec3(t));
    return vec3(0.86, 0.20, 0.03) * a.x + vec3(0.36, 0.50, 0.09) * a.y + vec3(0.0, 0.30, 0.60) * a.z;
}

void main() {
    vec4 t = texture(Sampler0, texCoord0);
    // la distance de vue du serveur est courte : par temps clair, la fumée et le feu se voient encore au-delà
    float brume = smoothstep(FogStart, max(FogEnd, FogStart + 0.01), length(vue)) * (1.0 - 0.42 * smoothstep(40.0, 90.0, FogEnd));
    if (genre.z > 0.5) {
        float e = t.a * couleur.a * (1.0 - brume);
        if (e < 0.003) discard;
        fragColor = vec4(couleur.rgb * e, 0.0);
        return;
    }
    float moy = (t.r + t.g + t.b) / 3.0, a = t.a * couleur.a, us = genre.y;
    if (us > 0.0) a *= clamp((t.a * (0.30 + 1.15 * moy) - us) / 0.34 + 0.5 * (1.0 - us), 0.0, 1.0);
    if (a < 0.004) discard;
    vec3 c;
    if (genre.z < -0.5) {
        c = couleur.rgb * t.r * (0.75 + 0.45 * Soleil.w) * lumiere;
    } else {
        // sens du soleil et du feu dans l'image, même tournée ou retournée
        vec2 gx = dFdx(texCoord0), gy = dFdy(texCoord0);
        gx /= length(gx) + 1e-9;
        gy /= length(gy) + 1e-9;
        vec2 s = gx * Soleil.x + gy * Soleil.y;
        float vif = t.r * max(-s.y, 0.0) + t.g * max(-s.x, 0.0) + t.b * max(s.x, 0.0) + max(Soleil.z, 0.0) * 0.9 * moy;
        c = couleur.rgb * vec3(1.0, 0.99, 0.97) * (0.30 + 0.48 * t.r + 0.95 * Soleil.w * vif + 0.25 * (1.0 - Soleil.w)) * lumiere;
        if (Braise > 0.0) {
            vec3 d = vue - Foyer.xyz;
            float k = Braise / (1.0 + dot(d, d) / (Foyer.w * Foyer.w)) * (1.05 - 0.75 * t.r);
            c += (couleur.rgb + vec3(0.06, 0.05, 0.04)) * vec3(1.75, 0.78, 0.24) * k;
        }
        float ch = genre.x;
        if (ch > 0.02) {
            vec3 e = braise(ch * (0.80 + 0.42 * t.a) - moy * (0.38 + 0.85 * (1.2 - min(ch, 1.2))));
            c = c * (1.0 - 0.85 * min(e.r, 1.0)) + e;
        }
    }
    c = mix(c * ColorModulator.rgb, FogColor.rgb, brume);
    fragColor = vec4(c * a, a);
}
