#version 150

#moj_import <fog.glsl>

uniform sampler2D Sampler0;
uniform sampler2D Sampler2;
uniform vec4 ColorModulator;
uniform float FogStart;
uniform float FogEnd;
uniform vec4 FogColor;
uniform vec3 Matiere;

in float vertexDistance;
in vec4 vertexColor;
in vec2 texCoord0;
in vec3 vue;
in vec3 normale;
in vec3 place;

out vec4 fragColor;

// suie en nappes : deux ondes croisées, sans image de plus
float nappe(vec3 p) {
    return 0.5 + 0.25 * sin(p.x * 3.1 + sin(p.y * 4.3) * 1.7) + 0.25 * sin(p.z * 5.3 + p.x * 1.9 + sin(p.y * 7.1));
}

void main() {
    vec4 c = texture(Sampler0, texCoord0);
    if (Matiere.x > 2.5) {
        // vitre vue de loin : pleine et sombre, avec un peu de ciel
        float f = pow(1.0 - abs(dot(normalize(vue), normalize(normale))), 3.0);
        c = vec4(mix(vec3(0.085, 0.110, 0.115), vec3(0.62, 0.70, 0.78), 0.10 + f * 0.45), 1.0);
    } else if (Matiere.x > 1.5) {
        // ombre au sol : l'image telle quelle
        fragColor = linear_fog(c * ColorModulator, vertexDistance, FogStart, FogEnd, FogColor);
        return;
    } else if (Matiere.x > 0.5) {
        // vitre : le ciel s'y reflète quand on la regarde de biais
        float f = pow(1.0 - abs(dot(normalize(vue), normalize(normale))), 4.0);
        c.rgb = mix(c.rgb, vec3(0.80, 0.88, 0.95), f * 0.55);
        c.a = clamp(c.a + f * 0.45, 0.0, 0.95);
        if (Matiere.y > 0.5) discard;
    } else if (c.a < 0.5) {
        discard;
    }
    if (Matiere.y > 0.0) {
        float g = dot(c.rgb, vec3(0.30, 0.59, 0.11)), n = nappe(place);
        vec3 brule = mix(vec3(0.050, 0.044, 0.040), vec3(0.30, 0.17, 0.10), smoothstep(0.55, 0.95, n) * 0.8) * (0.55 + g * 1.3);
        c.rgb = mix(c.rgb, brule, Matiere.y * (0.88 + 0.12 * n));
    }
    c *= vertexColor * ColorModulator;
    c.rgb = mix(c.rgb, vec3(0.75, 0.05, 0.03) * vertexColor.rgb, Matiere.z * 0.45);
    fragColor = linear_fog(c, vertexDistance, FogStart, FogEnd, FogColor);
}
