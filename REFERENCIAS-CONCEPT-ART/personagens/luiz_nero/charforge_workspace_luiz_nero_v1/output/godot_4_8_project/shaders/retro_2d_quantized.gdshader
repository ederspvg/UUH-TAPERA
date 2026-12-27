shader_type spatial;
render_mode blend_mix, depth_draw_opaque, cull_back;

uniform sampler2D albedo_tex : source_color, filter_nearest;
uniform vec4 base_tint : source_color = vec4(1.0);
uniform float quantize_steps : hint_range(3.0, 16.0, 1.0) = 6.0;

void fragment() {
    vec3 col = texture(albedo_tex, UV).rgb * base_tint.rgb;
    ALBEDO = floor(col * quantize_steps + 0.5) / quantize_steps;
    ROUGHNESS = 0.95;
}