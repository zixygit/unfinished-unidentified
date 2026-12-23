class_name WallBrazier
extends Area2D
## Unlit iron wall brazier that ignites permanently when passed or struck, restoring +12% Torchlight.

@export var start_lit: bool = false
@export var torch_bonus: float = 12.0

var _lit: bool = false
var _time: float = 0.0

@onready var sprite_unlit := $SpriteUnlit as Sprite2D
@onready var sprite_lit := $SpriteLit as Sprite2D
@onready var flame_light := $FlameLight as PointLight2D
@onready var embers := $Embers as CPUParticles2D


func _ready() -> void:
	body_entered.connect(_on_body_entered)
	if start_lit:
		_set_lit_visual(true, false)
	else:
		_set_lit_visual(false, false)


func _process(delta: float) -> void:
	if not _lit:
		return
	_time += delta
	flame_light.energy = 1.2 + sin(_time * 11.0) * 0.1 + sin(_time * 23.0) * 0.06


func _on_body_entered(body: Node2D) -> void:
	if not _lit and body.is_in_group(&"player") and GameManager.torchlight > 1.0:
		ignite()


func ignite() -> void:
	if _lit:
		return
	_set_lit_visual(true, true)
	GameManager.add_torchlight(torch_bonus)
	GameManager.add_score(50)
	var player := get_tree().get_first_node_in_group(&"player")
	if player != null and player.has_method(&"pulse_torch_light"):
		player.pulse_torch_light(0.6)
	AudioManager.play_sfx("shrine_light", randf_range(0.95, 1.1))
	GameManager.spawn_floating_text(global_position + Vector2(0.0, -48.0), "+%d%% FLAME" % int(torch_bonus), Color(1.0, 0.78, 0.36, 1.0))


func _set_lit_visual(lit: bool, emit_burst: bool) -> void:
	_lit = lit
	sprite_unlit.visible = not lit
	sprite_lit.visible = lit
	flame_light.enabled = lit
	embers.emitting = lit
	if emit_burst:
		flame_light.energy = 1.8
