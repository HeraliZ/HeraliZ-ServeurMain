#version 150

#moj_import <heralisz_utils:cine.glsl>

uniform sampler2D Sampler0;
uniform vec4 ColorModulator;
uniform vec4 Regle;                      // w = 2 : passe opaque, les points vides d'une image trouée (feuillage, lambrequin) sont rejetés

in vec4 lumiere;
in vec2 reste;
in vec2 image;

out vec4 fragColor;

void main() {
    vec4 t = texture(Sampler0, image);
    if (Regle.w > 1.5 && t.a < 0.5) {
        discard;
    }
    vec3 a = cine_lineaire(t.rgb);
    // bois, cuir, laiton : un cran moins vifs dans le train ; le vert et le crème ne bougent pas
    float o = clamp((t.r - t.g) * 2.4 / (t.r + 0.02) - 0.35, 0.0, 1.0) * reste.y;
    a = mix(a, vec3(dot(a, vec3(0.30, 0.55, 0.15))) * vec3(1.10, 1.0, 0.90), o);
    fragColor = vec4(cine_film(a * lumiere.rgb, lumiere.a), t.a * reste.x * ColorModulator.a);
}
