#version 150

// Rame du train HeraliZ (tampons du GPU, une matrice par véhicule). Tout ce qui peut l'être est calculé ici, une fois par sommet, ou d'avance par le jeu
// (RameRendu) : les deux lumières de Minecraft dans le repère du véhicule, la lumière du monde à sa place, la brume.

in vec3 Position;
in vec2 UV0;
in vec4 Color;
in vec3 Normal;

uniform mat4 ModelViewMat;
uniform mat4 ProjMat;
uniform vec3 Jour0;
uniform vec3 Jour1;
uniform vec3 LumDehors;
uniform vec3 LumDedans;
uniform vec3 LumPleine;
uniform vec2 Brume;

out vec4 teinte;
out vec2 uv;

void main() {
    vec4 vue = ModelViewMat * vec4(Position, 1.0);
    gl_Position = ProjMat * vue;
    float jour = min(1.0, (max(0.0, dot(Jour0, Normal)) + max(0.0, dot(Jour1, Normal))) * 0.6 + 0.4);
    vec3 lumiere = Color.a > 0.75 ? LumDehors : Color.a > 0.25 ? LumDedans : LumPleine;     // caisse, intérieur, lampe
    float b = clamp((length(vue.xyz) - Brume.x) * Brume.y, 0.0, 1.0);
    teinte = vec4(Color.rgb * lumiere * jour, b * b * (3.0 - 2.0 * b));
    uv = UV0;
}
