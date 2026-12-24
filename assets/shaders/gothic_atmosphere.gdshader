shader_type canvas_item;

uniform sampler2D screen_texture : hint_screen_texture, filter_linear_mipmap;

uniform float despair_amount : hint_range(0.0, 1.0) = 0.0;
uniform float trauma_flash : hint_range(0.0, 1.0) = 0.0;
uniform float grain_strength : hint_range(0.0, 0.15) = 0.032;
uniform float contrast : hint_range(0.8, 1.6) = 1.16;
uniform float sepia_mix : hint_range(0.0, 1.0) = 0.58;
uniform vec4 shadow_tint : source_color = vec4(0.11, 0.09, 0.08, 1.0);
uniform vec4 highlight_tint : source_color = vec4(0.95, 0.84, 0.66, 1.0);

float hash12(vec2 p) {
	vec3 p3 = fract(vec3(p.xyx) * 0.1031);
	p3 += dot(p3, p3.yzx + 33.33);
	return fract((p3.x + p3.y) * p3.z);
}

void fragment() {
	vec4 src = texture(screen_texture, SCREEN_UV);
	vec3 col = src.rgb;

	// Inked contrast curve
	col = clamp((col - 0.5) * contrast + 0.5, 0.0, 1.0);

	// Warm parchment/sepia grading (crushes bright arcade hues while keeping amber/crimson mood)
	float lum = dot(col, vec3(0.299, 0.587, 0.114));
	vec3 graded = mix(shadow_tint.rgb, highlight_tint.rgb, pow(lum, 0.92));
	// Keep slight muted crimson & warm ember hue from source
	vec3 muted_src = vec3(col.r * 0.96, col.g * 0.84, col.b * 0.68);
	col = mix(muted_src, graded, sepia_mix);

	// Vignette that tightens claustrophobically as Torchlight/Mind drops
	vec2 centered = SCREEN_UV - vec2(0.5);
	float dist = length(centered * vec2(1.15, 1.0));
	float pulse = sin(TIME * 3.8) * 0.025 * despair_amount;
	float inner_r = mix(0.46, 0.24, despair_amount) - pulse;
	float outer_r = mix(0.92, 0.62, despair_amount);
	float vig = smoothstep(inner_r, outer_r, dist);
	col *= mix(1.0, 0.14, vig);

	// Subtle crimson edge dread & impact trauma at low Mind/Torchlight or wounds
	col.r += vig * (despair_amount * 0.11 + trauma_flash * 0.28);
	col.gb *= (1.0 - trauma_flash * vig * 0.22);

	// Fine animated film grain
	float grain = (hash12(FRAGCOORD.xy + fract(TIME * 43.0) * 100.0) - 0.5) * grain_strength;
	col = clamp(col + vec3(grain), 0.0, 1.0);

	COLOR = vec4(col, 1.0);
}
