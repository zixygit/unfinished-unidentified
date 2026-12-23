class_name HauntedNPC
extends Area2D
## Haunted Town figure providing environmental storytelling, cryptic warnings,
## and a small Mind/Torchlight comfort ember on first conversation.

@export_range(0, 3) var npc_variant: int = 0
@export var npc_name: String = "HOLLOW BELL-RINGER"
@export_multiline var dialogue_text: String = "The sexton barred the nave before midnight. Only ash remains where the choir stood."
@export var flame_comfort: float = 8.0

var _player_inside: Player
var _spoken_once: bool = false
var _time: float = 0.0
var _base_y: float = -28.0

@onready var animated_sprite := $AnimatedSprite2D as AnimatedSprite2D
@onready var glow_light := $GlowLight as PointLight2D


func _ready() -> void:
	body_entered.connect(_on_body_entered)
	body_exited.connect(_on_body_exited)
	_apply_visual_variant()
	_base_y = animated_sprite.position.y


func _process(delta: float) -> void:
	_time += delta * 2.2
	glow_light.energy = 0.48 + sin(_time * 1.9) * 0.08
	var frames := animated_sprite.sprite_frames
	if frames == null or frames.get_frame_count(animated_sprite.animation) <= 1:
		animated_sprite.position.y = _base_y + sin(_time) * 1.4


func _unhandled_input(event: InputEvent) -> void:
	if _player_inside == null:
		return
	if event.is_action_pressed(&"interact"):
		_speak()
		get_viewport().set_input_as_handled()


func _apply_visual_variant() -> void:
	if AssetBridge.try_apply_npc_sprite(npc_variant, animated_sprite):
		return
	var regions: Array[Rect2] = [
		Rect2(384, 16, 16, 16),
		Rect2(480, 144, 16, 16),
		Rect2(416, 32, 16, 16),
		Rect2(384, 96, 16, 16),
	]
	var chosen: Rect2 = regions[posmod(npc_variant, regions.size())]
	var frames := animated_sprite.sprite_frames
	if frames != null and frames.has_animation(&"idle") and frames.get_frame_count(&"idle") > 0:
		var atlas := frames.get_frame_texture(&"idle", 0) as AtlasTexture
		if atlas != null:
			var unique_atlas := atlas.duplicate() as AtlasTexture
			unique_atlas.region = chosen
			var unique_frames := frames.duplicate(true) as SpriteFrames
			unique_frames.set_frame(&"idle", 0, unique_atlas)
			animated_sprite.sprite_frames = unique_frames
	animated_sprite.play(&"idle")


func _speak() -> void:
	GameManager.show_inscription(npc_name, dialogue_text)
	GameManager.set_interact_prompt("")
	AudioManager.play_sfx("stone_step", 0.72, -6.0)
	if not _spoken_once:
		_spoken_once = true
		if flame_comfort > 0.0:
			GameManager.add_torchlight(flame_comfort)
			GameManager.add_score(50)
			if _player_inside != null:
				_player_inside.pulse_torch_light(0.5)
			GameManager.spawn_floating_text(global_position + Vector2(0.0, -56.0), "+%d%% SOLACE" % int(flame_comfort), Color(0.84, 0.86, 0.72, 1.0))


func _on_body_entered(body: Node2D) -> void:
	if not body.is_in_group(&"player"):
		return
	_player_inside = body as Player
	GameManager.set_interact_prompt("[E] Speak with %s" % npc_name)


func _on_body_exited(body: Node2D) -> void:
	if body == _player_inside:
		_player_inside = null
		GameManager.set_interact_prompt("")
		GameManager.hide_inscription()
