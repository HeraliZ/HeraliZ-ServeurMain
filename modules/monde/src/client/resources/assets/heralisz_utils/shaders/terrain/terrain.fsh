#version 330 core
// Terrain HeraliZ, par point de l'écran : l'image du bloc, sa lumière, des couleurs plus franches, la brume. Voir terrain.vsh.

in vec4 v_Lumiere;
in vec2 v_TexCoord;
#ifdef USE_FRAGMENT_DISCARD
in vec2 v_Matiere;
#endif
#ifdef PASSE_TRANSPARENTE
in vec2 v_Opacite;
in vec4 v_Ajout;
#endif

uniform sampler2D u_BlockTex;
uniform vec4 u_FogColor;
// couleurs franches : 0, l'image d'avant (Rendu.SATURATION)
uniform float u_Couleur;

out vec4 fragColor;

void main() {
#ifdef USE_FRAGMENT_DISCARD
    vec4 c = texture(u_BlockTex, v_TexCoord, v_Matiere.x);
    if (c.a < v_Matiere.y) {
        discard;
    }
#else
    vec4 c = texture(u_BlockTex, v_TexCoord);
#endif
#ifdef PASSE_TRANSPARENTE
    // vitre : rien ne s'ajoute ; dessus de l'eau : reflets, puis une frange d'écume irrégulière contre la berge
    float ecume = clamp(v_Ajout.a + c.g * 5.0 - 8.1, 0.0, 1.0);
    c = vec4(mix(c.rgb * v_Lumiere.rgb + v_Ajout.rgb, vec3(0.86, 0.91, 0.93) * v_Opacite.y, ecume * 0.55), mix(c.a * v_Opacite.x, 0.92, ecume * 0.6));
#else
    c.rgb *= v_Lumiere.rgb;
#endif
    c.rgb += (c.rgb - dot(c.rgb, vec3(0.2126, 0.7152, 0.0722))) * u_Couleur;           // couleurs plus franches, à clarté égale
    fragColor = vec4(mix(c.rgb, u_FogColor.rgb, v_Lumiere.a), c.a);
}
