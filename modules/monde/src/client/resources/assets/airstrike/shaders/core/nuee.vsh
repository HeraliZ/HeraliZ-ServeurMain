#version 150

// Particules des frappes et de l'hélicoptère (fr.heraliz.airstrike.client.fx.Nuee) : quatre sommets par particule. La « normale » porte la
// chaleur (1,27 au plus), l'usure et la façon de peindre (0 fumée, 1 lueur ajoutée, -1 matière simple).

in vec3 Position;
in vec4 Color;
in vec2 UV0;
in ivec2 UV2;
in vec3 Normal;

uniform sampler2D Sampler2;

uniform mat4 ModelViewMat;
uniform mat4 ProjMat;

out vec3 vue;
out vec4 couleur;
out vec2 texCoord0;
out vec3 lumiere;
out vec3 genre;

void main() {
    vec4 p = ModelViewMat * vec4(Position, 1.0);
    gl_Position = ProjMat * p;
    vue = p.xyz;
    couleur = Color;
    texCoord0 = UV0;
    lumiere = texture(Sampler2, clamp(vec2(UV2) / 256.0, vec2(0.5 / 16.0), vec2(15.5 / 16.0))).rgb;
    genre = vec3(Normal.x * 1.27, Normal.yz);
}
