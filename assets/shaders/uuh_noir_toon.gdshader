shader_type spatial;
render_mode blend_mix, depth_draw_opaque, cull_back, diffuse_toon, specular_toon;

uniform sampler2D albedo_texture : source_color, filter_linear_mipmap;
uniform sampler2D roughness_texture : hint_roughness_r, filter_linear_mipmap;
uniform sampler2D normal_texture : hint_normal, filter_linear_mipmap;

uniform vec4 albedo_tint : source_color = vec4(1.0, 1.0, 1.0, 1.0);
uniform vec4 shadow_color : source_color = vec4(0.30, 0.32, 0.48, 1.0);
uniform float shadow_threshold : hint_range(0.0, 1.0) = 0.45;
uniform float shadow_smoothness : hint_range(0.01, 0.5) = 0.12;

uniform vec4 rim_color : source_color = vec4(0.25, 0.85, 0.95, 1.0);
uniform float rim_intensity : hint_range(0.0, 5.0) = 1.2;
uniform float rim_threshold : hint_range(0.0, 1.0) = 0.65;
uniform float rim_smoothness : hint_range(0.01, 0.5) = 0.15;

uniform float roughness_multiplier : hint_range(0.0, 1.0) = 0.9;
uniform float specular_intensity : hint_range(0.0, 1.0) = 0.15;

uniform float hatch_strength : hint_range(0.0, 1.0) = 0.85;
uniform float hatch_scale : hint_range(0.5, 4.0) = 1.0;
uniform float hatch_width : hint_range(0.05, 0.4) = 0.22;
uniform float eye_readability : hint_range(0.0, 1.0) = 1.0;
// Linha de nanquim estilo graphic novel (WAU): faixa preta grossa no terminador
// luz/sombra + hachura escura; desligavel por malha (olhos/sobrancelhas).
uniform float ink_strength : hint_range(0.0, 1.5) = 0.9;
uniform float ink_band_width : hint_range(0.02, 0.4) = 0.16;
uniform float ink_exempt : hint_range(0.0, 1.0) = 0.0;

varying vec2 hatch_fc;
varying float hatch_depth;
varying float eye_mask_v;

void vertex() {
    vec4 clip_pos = PROJECTION_MATRIX * MODELVIEW_MATRIX * vec4(VERTEX, 1.0);
    hatch_fc = (clip_pos.xy / clip_pos.w * 0.5 + 0.5) * VIEWPORT_SIZE;
    hatch_depth = -(MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).z;
    // Mascara dos olhos calculada no vertex (garante o valor no light()):
    // ilhas dos globos no atlas do corpo (u .008-.153, v Godot .359-.460).
    float eye_u = smoothstep(0.004, 0.010, UV.x) * (1.0 - smoothstep(0.151, 0.157, UV.x));
    float eye_v = smoothstep(0.359, 0.365, UV.y) * (1.0 - smoothstep(0.454, 0.460, UV.y));
    eye_mask_v = eye_u * eye_v * eye_readability;
}

void fragment() {
    vec4 tex_color = texture(albedo_texture, UV) * albedo_tint;
    ALBEDO = tex_color.rgb;

    // Mascara dos olhos vem do vertex (eye_mask_v); aqui so o levantamento do
    // albedo (iris escura x sombra = preto no toon; pow sobe a luminancia da ilha).
    ALBEDO = mix(ALBEDO, ALBEDO * (1.0 + 2.0 * (1.0 - ALBEDO)), eye_mask_v);



    float rough = texture(roughness_texture, UV).r * roughness_multiplier;
    ROUGHNESS = clamp(rough, 0.05, 1.0);

    ivec2 normal_size = textureSize(normal_texture, 0);
    if (normal_size.x > 0) {
        NORMAL_MAP = texture(normal_texture, UV).rgb;
    }
}

void light() {
    float NdotL = dot(NORMAL, LIGHT) * 0.5 + 0.5;
    float light_ramp = smoothstep(
        shadow_threshold - shadow_smoothness,
        shadow_threshold + shadow_smoothness,
        NdotL * ATTENUATION
    );
    float eye_boost = eye_mask_v;
    light_ramp = mix(light_ramp, max(light_ramp, 0.85), eye_boost);

    // Hachura direcional (1 diagonal principal; cruz esparsa so no nucleo da sombra),
    // com AA por fwidth e fade por distancia p/ nao virar grade/moire sobre a pele.
    float coord_a = (hatch_fc.x + hatch_fc.y) * 0.06 * hatch_scale;
    float coord_b = (hatch_fc.x - hatch_fc.y) * 0.03 * hatch_scale + 0.37;
    float diag_a = abs(fract(coord_a) - 0.5);
    float diag_b = abs(fract(coord_b) - 0.5);
    float fw_a = max(fwidth(coord_a), 1e-4);
    float fw_b = max(fwidth(coord_b), 1e-4);
    float hatch_primary = 1.0 - smoothstep(hatch_width, hatch_width + fw_a, diag_a);
    float hatch_cross = 1.0 - smoothstep(hatch_width, hatch_width + fw_b, diag_b);
    float shadow_mask = 1.0 - smoothstep(0.05, 0.40, light_ramp);
    float deep_mask = 1.0 - smoothstep(0.0, 0.18, light_ramp);
    float dist_fade = 1.0 - smoothstep(4.0, 9.0, hatch_depth);
    float ink_exempt_m = clamp(ink_exempt, 0.0, 1.0);
    float ink_hatch = clamp(hatch_primary * shadow_mask + hatch_cross * deep_mask * 0.55, 0.0, 1.0) * dist_fade * (1.0 - eye_boost) * (1.0 - ink_exempt_m);

    vec3 shaded_base = shadow_color.rgb * ALBEDO;
    // Hachura vira risco preto grosso (nao so multiplicador): leitura WAU na sombra.
    shaded_base = mix(shaded_base, vec3(0.015), clamp(ink_hatch * hatch_strength * ink_strength, 0.0, 1.0));
    shaded_base = mix(shaded_base, ALBEDO * 0.9, eye_boost);
    vec3 diffuse = mix(shaded_base, ALBEDO * LIGHT_COLOR, light_ramp);
    // Faixa de tinta no terminador luz/sombra (linha grossa preta do estilo HQ).
    float ink_band = 1.0 - smoothstep(0.0, ink_band_width, abs(light_ramp - 0.5));
    diffuse = mix(diffuse, vec3(0.01), clamp(ink_band * ink_strength, 0.0, 1.0) * (1.0 - eye_boost) * (1.0 - ink_exempt_m));
    // Olho quase chapado como no WAU: sem rampa/hachura sobre a textura do globo.
    diffuse = mix(diffuse, ALBEDO * 1.05, eye_boost * 0.9);
    DIFFUSE_LIGHT += diffuse;

    vec3 H = normalize(VIEW + LIGHT);
    float NdotH = max(dot(NORMAL, H), 0.0);
    float spec_power = mix(64.0, 4.0, ROUGHNESS);
    float spec = pow(NdotH, spec_power) * step(0.5, light_ramp);
    SPECULAR_LIGHT += spec * specular_intensity * LIGHT_COLOR * ATTENUATION;

    float NdotV = 1.0 - max(dot(NORMAL, VIEW), 0.0);
    float rim_factor = smoothstep(
        rim_threshold - rim_smoothness,
        rim_threshold + rim_smoothness,
        NdotV * light_ramp
    );
    DIFFUSE_LIGHT += rim_factor * rim_color.rgb * rim_intensity * ATTENUATION * (1.0 - ink_exempt_m * 0.85);
}
