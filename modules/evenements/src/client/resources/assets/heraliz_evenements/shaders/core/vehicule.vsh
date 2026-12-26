#version 150

// Véhicules et soldats des événements (tampons du GPU, une matrice par pièce) : même lumière que les entités, lue une fois par
// objet (uniforme Lumiere : bloc et ciel, 0 à 15). Matiere : vitre (0 ou 1 ; 2 : ombre au sol ; 3 : vitre pleine, de loin, vehicule_opaque seulement), brûlé (0 à 1), rouge du coup reçu (0 à 1).

#moj_import <light.glsl>

in vec3 Position;
in vec2 UV0;
in vec3 Normal;

uniform sampler2D Sampler2;
uniform mat4 ModelViewMat;
uniform mat4 ProjMat;
uniform vec3 Light0_Direction;
uniform vec3 Light1_Direction;
uniform vec2 Lumiere;
// posé par le module monde (ProgrammesEntites) comme pour les joueurs et le train : lumière du terrain selon le côté et l'heure ; 0 : rien ne change
uniform vec3 HzCotes[4];

out float vertexDistance;
out vec4 vertexColor;
out vec2 texCoord0;
out vec3 vue;
out vec3 normale;
out vec3 place;

vec4 cotes(vec4 c, vec3 n) {
    if (HzCotes[0].g <= 0.0) {
        return c;
    }
    vec3 haut = normalize(Light0_Direction + Light1_Direction), k = normalize(Light0_Direction - Light1_Direction);
    float a = dot(n, k), b = dot(n, cross(haut, k)), x = 0.274721 * a - 0.961524 * b, z = -0.961524 * a - 0.274721 * b;
    vec3 f = x * x * (HzCotes[x > 0.0 ? 0 : 1] - 1.0) + z * z * (HzCotes[z > 0.0 ? 2 : 3] - 1.0);
    c.rgb += c.rgb * f * clamp(Lumiere.y * 0.5 - 6.0, 0.0, 1.0);
    return c;
}

void main() {
    vec4 v = ModelViewMat * vec4(Position, 1.0);
    gl_Position = ProjMat * v;
    vertexDistance = length(v.xyz);
    normale = normalize(mat3(ModelViewMat) * Normal);
    vec4 lm = texture(Sampler2, clamp(Lumiere / 16.0, vec2(0.5 / 16.0), vec2(15.5 / 16.0)));
    vertexColor = cotes(minecraft_mix_light(Light0_Direction, Light1_Direction, normale, vec4(1.0)), normale) * lm;
    texCoord0 = UV0;
    vue = v.xyz;
    place = Position;
}
