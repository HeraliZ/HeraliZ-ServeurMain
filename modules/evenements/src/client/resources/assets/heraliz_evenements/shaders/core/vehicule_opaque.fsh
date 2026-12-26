#version 150

// Carrosserie, roues et habitacle : jamais de point vide, donc pas de « discard » (la carte graphique écarte alors ce qui est caché
// avant de le peindre). Matiere : 3 = vitre pleine, vue de loin ; brûlé (0 à 1). Le reste est dans vehicule.fsh.

#moj_import <fog.glsl>

uniform sampler2D Sampler0;
uniform vec4 ColorModulator;
uniform float FogStart;
uniform float FogEnd;
uniform vec4 FogColor;
uniform vec3 Matiere;
// couleurs franches du terrain, posées par le module monde (ProgrammesEntites) ; 0 : rien ne change
uniform float HzCouleur;

in float vertexDistance;
in vec4 vertexColor;
in vec2 texCoord0;
in vec3 vue;
in vec3 normale;
in vec3 place;

out vec4 fragColor;

// suie en nappes : la même que vehicule.fsh
float nappe(vec3 p) {
    return 0.5 + 0.25 * sin(p.x * 3.1 + sin(p.y * 4.3) * 1.7) + 0.25 * sin(p.z * 5.3 + p.x * 1.9 + sin(p.y * 7.1));
}

void main() {
    vec4 c;
    if (Matiere.x > 2.5) {
        // vitre vue de loin : pleine et sombre, avec un peu de ciel
        float f = pow(1.0 - abs(dot(normalize(vue), normalize(normale))), 3.0);
        c = vec4(mix(vec3(0.085, 0.110, 0.115), vec3(0.62, 0.70, 0.78), 0.10 + f * 0.45), 1.0);
    } else {
        c = vec4(texture(Sampler0, texCoord0).rgb, 1.0);
    }
    if (Matiere.y > 0.0) {
        float g = dot(c.rgb, vec3(0.30, 0.59, 0.11)), n = nappe(place);
        vec3 brule = mix(vec3(0.050, 0.044, 0.040), vec3(0.30, 0.17, 0.10), smoothstep(0.55, 0.95, n) * 0.8) * (0.55 + g * 1.3);
        c.rgb = mix(c.rgb, brule, Matiere.y * (0.88 + 0.12 * n));
    }
    c *= vertexColor * ColorModulator;
    c.rgb += (c.rgb - dot(c.rgb, vec3(0.2126, 0.7152, 0.0722))) * HzCouleur;
    fragColor = linear_fog(c, vertexDistance, FogStart, FogEnd, FogColor);
}
