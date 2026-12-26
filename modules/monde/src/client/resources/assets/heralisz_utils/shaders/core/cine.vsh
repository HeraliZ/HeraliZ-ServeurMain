#version 150

// Décor et train de la cinématique : Place met le modèle à sa place comptée depuis la caméra (axes du monde), ModelViewMat tourne le regard.
// Lampes, ambiance et brume sont calculées ici, une fois par sommet (26/12 : par point, elles faisaient les trois quarts de l'image).

#moj_import <heralisz_utils:cine.glsl>

in vec3 Position;
in vec2 UV0;
in vec4 Color;
in vec3 Normal;

uniform mat4 ModelViewMat;
uniform mat4 ProjMat;
uniform mat4 Place;
uniform vec4 Eclat;                      // part de la lumière cuite, part de l'ambiance, part des lampes, lumière propre (ampoules, ciel)
uniform vec4 EclatDedans;                // la même chose pour l'intérieur du train,
uniform vec4 EclatPleine;                // et pour ce qui brille seul
uniform vec4 Regle;                      // lampes à compter, part de la brume, orange adouci (intérieur du train), 1 : l'opacité du sommet dit ce qu'il est (RameMaille)

out vec4 lumiere;                        // couleur et lumière du sommet, brume
out vec2 reste;                          // opacité, orange adouci
out vec2 image;

void main() {
    vec4 p = Place * vec4(Position, 1.0);
    bool dit = Regle.w > 0.5, dedans = dit && Color.a > 0.25 && Color.a < 0.75;
    vec4 e = dedans ? EclatDedans : dit && Color.a <= 0.25 ? EclatPleine : Eclat;
    vec3 v = -normalize(p.xyz), n = normalize(mat3(Place) * Normal);
    n = dot(n, v) < 0.0 ? -n : n;
    vec3 l = cine_lampes(p.xyz, n, Regle.x) * e.z + cine_ambiance(n, v) * e.y;
    lumiere = vec4(cine_lineaire(Color.rgb) * (vec3(e.x + e.w) + l), cine_brume(p.xyz, Regle.y));
    reste = vec2(dit ? 1.0 : Color.a, dedans ? Regle.z : 0.0);
    image = UV0;
    gl_Position = ProjMat * ModelViewMat * p;
}
