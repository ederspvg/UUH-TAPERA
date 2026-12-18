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

uniform float hatch_strength : hint_range(0.0, 1.0) = 0.50;
uniform float hatch_scale : hint_range(0.5, 4.0) = 1.2;
uniform float hatch_width : hint_range(0.05, 0.4) = 0.26;

varying vec2 hatch_fc;

void vertex() {
    vec4 clip_pos = PROJECTION_MATRIX * MODELVIEW_MATRIX * vec4(VERTEX, 1.0);
    hatch_fc = (clip_pos.xy / clip_pos.w * 0.5 + 0.5) * VIEWPORT_SIZE;
}

void fragment() {
    vec4 tex_color = texture(albedo_texture, UV) * albedo_tint;
    ALBEDO = tex_color.rgb;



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

    float diag_a = abs(fract((hatch_fc.x + hatch_fc.y) * 0.095 * hatch_scale) - 0.5);
    float diag_b = abs(fract((hatch_fc.x - hatch_fc.y) * 0.095 * hatch_scale) - 0.5);
    float hatch_primary = 1.0 - smoothstep(hatch_width * 0.35, hatch_width, diag_a);
    float hatch_cross = 1.0 - smoothstep(hatch_width * 0.35, hatch_width, diag_b);
    float shadow_zone = 1.0 - light_ramp;
    float deep_zone = 1.0 - smoothstep(shadow_threshold, shadow_threshold + shadow_smoothness * 2.0, NdotL * ATTENUATION);
    float ink_hatch = clamp(hatch_primary * shadow_zone + hatch_cross * deep_zone * 0.75, 0.0, 1.0);

    vec3 shaded_base = shadow_color.rgb * ALBEDO * (1.0 - ink_hatch * hatch_strength);
    vec3 diffuse = mix(shaded_base, ALBEDO * LIGHT_COLOR, light_ramp);
    diffuse *= (1.0 - ink_hatch * hatch_strength);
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
    DIFFUSE_LIGHT += rim_factor * rim_color.rgb * rim_intensity * ATTENUATION;
}
