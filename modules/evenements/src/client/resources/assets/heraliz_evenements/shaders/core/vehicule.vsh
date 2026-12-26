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

out float vertexDistance;
out vec4 vertexColor;
out vec2 texCoord0;
out vec3 vue;
out vec3 normale;
out vec3 place;

void main() {
    vec4 v = ModelViewMat * vec4(Position, 1.0);
    gl_Position = ProjMat * v;
    vertexDistance = length(v.xyz);
    normale = normalize(mat3(ModelViewMat) * Normal);
    vec4 lm = texture(Sampler2, clamp(Lumiere / 16.0, vec2(0.5 / 16.0), vec2(15.5 / 16.0)));
    vertexColor = minecraft_mix_light(Light0_Direction, Light1_Direction, normale, vec4(1.0)) * lm;
    texCoord0 = UV0;
    vue = v.xyz;
    place = Position;
}
