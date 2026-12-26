#version 150

#moj_import <fog.glsl>

uniform sampler2D Sampler0;

uniform vec4 ColorModulator;
uniform float FogStart;
uniform float FogEnd;
uniform vec4 FogColor;
uniform vec4 Feu0;                       // place (repère du regard), force
uniform vec4 Feu1;
uniform vec4 Feu2;

in float vertexDistance;
in vec4 vertexColor;
in vec2 texCoord0;
in vec3 place;
in vec4 cuite;

out vec4 fragColor;

vec3 feu(vec4 l, vec3 n) {
    vec3 d = l.xyz - place;
    float r2 = dot(d, d);
    return vec3(1.0, 0.44, 0.13) * (l.w * clamp(dot(n, d) * inversesqrt(r2 + 0.01) * 0.78 + 0.22, 0.0, 1.0) / (1.0 + r2 * 0.075));
}

void main() {
    vec4 t = texture(Sampler0, texCoord0) * ColorModulator;
    vec4 color = t * vertexColor;
    if (color.a < 0.05) {
        discard;
    }
    vec3 n = normalize(cross(dFdx(place), dFdy(place)));
    if (dot(n, place) > 0.0) {
        n = -n;
    }
    color.rgb += t.rgb * cuite.rgb * (feu(Feu0, n) + feu(Feu1, n) + feu(Feu2, n));
    fragColor = linear_fog(color, vertexDistance, FogStart, FogEnd, FogColor);
}
