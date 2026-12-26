#version 150

// Appareils volants, épaves et munitions (tampons de la carte graphique, une matrice par pièce). Lumière du monde à leur place (uniforme Lumiere :
// bloc, ciel de 0 à 15), du ciel et du soleil : calculées au sommet, le maillage est assez fin. Il ne reste au point que l'image et son reflet.
// Même calcul que l'aperçu modules/monde/outils/aeronefs/rendu.py.

in vec3 Position;
in vec2 UV0;
in vec4 Color;
in vec3 Normal;

uniform sampler2D Sampler2;

uniform mat4 ModelViewMat;
uniform mat4 ProjMat;
uniform float FogStart;
uniform float FogEnd;
uniform vec4 FogColor;
uniform vec2 Lumiere;
uniform vec3 Haut;
uniform vec4 Soleil;
uniform vec4 Chaleur;

out vec2 texCoord0;
out vec4 teinte;
out vec4 eclairage;      // lumière, reflet du soleil, bord rasant, brume
out vec3 ciel;           // ce que la tôle reflète à cet endroit
out vec3 lueur;          // feu tout proche, venu d'en bas

void main() {
    vec4 p = ModelViewMat * vec4(Position, 1.0);
    gl_Position = ProjMat * p;
    texCoord0 = UV0;
    float loin = length(p.xyz);
    vec3 n = normalize(mat3(ModelViewMat) * Normal), v = -p.xyz / max(loin, 0.001);
    float haut = dot(n, Haut), d = dot(n, Soleil.xyz), nv = dot(n, v), bord = 1.0 - clamp(nv, 0.0, 1.0);
    bord *= bord;
    eclairage = vec4(0.62 + 0.20 * haut + 0.16 * (1.0 - Soleil.w) + Soleil.w * (0.52 * max(d, 0.0) + 0.07 * max(-d, 0.0)),
            max(dot(n, normalize(v + Soleil.xyz)), 0.0) * Soleil.w * smoothstep(-0.02, 0.06, d), bord * bord, clamp((loin - FogStart) / max(FogEnd - FogStart, 0.001), 0.0, 1.0));
    ciel = mix(vec3(0.34, 0.33, 0.30), FogColor.rgb * 0.9 + 0.06, smoothstep(-0.25, 0.35, 2.0 * nv * haut - dot(v, Haut)));
    lueur = Chaleur.rgb * (Chaleur.w * (0.55 - 0.45 * haut));
    teinte = Color * texture(Sampler2, clamp(Lumiere / 16.0, vec2(0.5 / 16.0), vec2(15.5 / 16.0)));
}
