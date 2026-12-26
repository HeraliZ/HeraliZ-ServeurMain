#version 150

// Particules des frappes et de l'hélicoptère (fr.heraliz.airstrike.client.fx.Nuee). La « normale » porte la chaleur (1,27 au plus), l'usure et la
// façon de peindre (0 fumée, 0,3 écran de fumée ou gaz, 1 lueur ajoutée, -1 matière simple) ; UV1 le cosinus et le sinus de la rotation de l'image. Tout ce qui est le même sur
// une particule (lumière, soleil tourné dans le repère de l'image, feu voisin) se calcule ici, une fois par sommet : la fumée couvre beaucoup de points.

in vec3 Position;
in vec4 Color;
in vec2 UV0;
in ivec2 UV1;
in ivec2 UV2;
in vec3 Normal;

uniform sampler2D Sampler2;

uniform mat4 ModelViewMat;
uniform mat4 ProjMat;
uniform float FogStart;
uniform float FogEnd;
uniform vec4 Soleil;
uniform vec4 Foyer;
uniform float Braise;

out vec2 texCoord0;
flat out vec3 ton;       // couleur éclairée par le monde
flat out vec4 poids;     // part de chaque face de l'image (haut, gauche, droite), puis part égale partout
flat out vec4 genre;     // chaleur, creux, usure, 1 si la particule couvre (0 : lueur ajoutée)
out vec4 feu;            // lueur du foyer voisin ; w : brume
out float opaque;

void main() {
    vec4 p = ModelViewMat * vec4(Position, 1.0);
    gl_Position = ProjMat * p;
    texCoord0 = UV0;
    // la distance de vue du serveur est courte : par temps clair, la fumée et le feu se voient encore au-delà
    float brume = smoothstep(FogStart, max(FogEnd, FogStart + 0.01), length(p.xyz)) * (1.0 - 0.42 * smoothstep(40.0, 90.0, FogEnd));
    feu = vec4(0.0, 0.0, 0.0, brume);
    opaque = Color.a;
    if (Normal.z > 0.5) {
        ton = Color.rgb;
        poids = vec4(0.0, 0.0, 0.0, 1.0);
        genre = vec4(0.0, 0.0, 10.0, 0.0);
        opaque *= 1.0 - brume;
        feu.w = 0.0;
        return;
    }
    vec3 lumiere = texture(Sampler2, clamp(vec2(UV2) / 256.0, vec2(0.5 / 16.0), vec2(15.5 / 16.0))).rgb;
    float us = Normal.y, ch = Normal.x * 1.27;
    genre = vec4(ch, 0.38 + 0.85 * (1.2 - min(ch, 1.2)), us > 0.004 ? 0.5 * (1.0 - us) - us / 0.34 : 10.0, 1.0);
    if (Normal.z < -0.5) {
        ton = Color.rgb * lumiere;
        poids = vec4(0.75 + 0.45 * Soleil.w, 0.0, 0.0, 0.0);
        genre.x = 0.0;
        return;
    }
    vec2 r = vec2(UV1) / 32767.0, s = vec2(r.x * Soleil.x + r.y * Soleil.y, r.y * Soleil.x - r.x * Soleil.y);
    ton = Color.rgb * vec3(1.0, 0.99, 0.97) * lumiere;
    poids = vec4(vec3(max(-s.y, 0.0), max(-s.x, 0.0), max(s.x, 0.0)) + max(Soleil.z, 0.0) * 0.3, 0.0) * (0.95 * Soleil.w) + vec4(0.48, 0.0, 0.0, 0.30 + 0.25 * (1.0 - Soleil.w));
    // écran de fumée, gaz et fumées blanches : très clairs et vus de tout près, ils sortaient en blanc pur à côté de gris foncés. Lumière étale, creux à peine marqués
    if (Normal.z > 0.15) poids = vec4(poids.xyz * vec3(0.26, 0.34, 0.34), 0.62 + 0.10 * (1.0 - Soleil.w));
    if (Braise > 0.0) {
        vec3 d = p.xyz - Foyer.xyz;
        // la poussière garde la couleur de sa terre : plus elle est claire, moins le feu la teinte (la suie, elle, prend tout)
        float cl = dot(Color.rgb, vec3(0.34, 0.50, 0.16));
        feu.rgb = (Color.rgb + vec3(0.06, 0.05, 0.04) * (1.0 - cl)) * mix(vec3(1.75, 0.78, 0.24), vec3(0.62, 0.43, 0.22), smoothstep(0.12, 0.34, cl)) * (Braise / (1.0 + dot(d, d) / (Foyer.w * Foyer.w)));
    }
}
