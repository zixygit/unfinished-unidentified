class_name BloodAltar
extends Area2D
## Sacrificial altar: trade 1 Body HP for +100% Torchlight and +4 Shot (one use per altar).

var _used: bool = false
var _player_inside: Player

@onready var altar_light := $AltarLight as PointLight2D
@onready var sprite := $Sprite2D as Sprite2D
@onready var burst := $BurstParticles as CPUParticles2D


func _ready() -> void:
	body_entered.connect(_on_body_entered)
	body_exited.connect(_on_body_exited)


func _unhandled_input(event: InputEvent) -> void:
	if _used or _player_inside == null:
		return
	if event.is_action_pressed(&"interact"):
		_offer_blood()
		get_viewport().set_input_as_handled()


func _offer_blood() -> void:
	if GameManager.health <= 1:
		AudioManager.play_sfx("flintlock_dry", 0.8)
		GameManager.spawn_floating_text(global_position + Vector2(0.0, -54.0), "NOT ENOUGH BLOOD", Color(0.92, 0.3, 0.3, 1.0))
		return

	_used = true
	GameManager.set_interact_prompt("")
	_player_inside.take_damage(1, global_position)
	GameManager.add_torchlight(GameManager.max_torchlight)
	GameManager.add_ammo(4)
	GameManager.add_score(200)
	AudioManager.play_sfx("checkpoint", 0.78)
	burst.restart()
	burst.emitting = true
	altar_light.color = Color(1.0, 0.72, 0.3, 1.0)
	altar_light.energy = 1.8
	sprite.modulate = Color(0.55, 0.45, 0.4, 1.0)
	GameManager.spawn_floating_text(global_position + Vector2(0.0, -58.0), "FLAME RESTORED +4 SHOT", Color(1.0, 0.82, 0.38, 1.0))


func _on_body_entered(body: Node2D) -> void:
	if _used or not body.is_in_group(&"player"):
		return
	_player_inside = body as Player
	GameManager.set_interact_prompt("[E] Bleed for the Flame (-1 Body -> Full Torch & +4 Shot)")


func _on_body_exited(body: Node2D) -> void:
	if body == _player_inside:
		_player_inside = null
		GameManager.set_interact_prompt("")
