shader_type spatial;
render_mode cull_back, depth_draw_opaque;

uniform vec4 deep_color : source_color = vec4(0.03, 0.08, 0.07, 0.92);
uniform vec4 foam_color : source_color = vec4(0.12, 0.28, 0.22, 0.95);
uniform float speed = 0.6;

void fragment() {
    float w1 = sin(UV.x * 28.0 + TIME * speed) * cos(UV.y * 24.0 - TIME * speed * 0.8);
    float w2 = sin((UV.x + UV.y) * 18.0 - TIME * speed * 1.3);
    ALBEDO = mix(deep_color.rgb, foam_color.rgb, clamp((w1 + w2) * 0.18 + 0.2, 0.0, 1.0));
    ROUGHNESS = 0.14;
    METALLIC = 0.15;
    ALPHA = 0.90;
}
