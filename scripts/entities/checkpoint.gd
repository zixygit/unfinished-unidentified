class_name Checkpoint
extends Area2D
## Lantern Shrine checkpoint: ignites with warm amber light, restores Torchlight, and saves respawn.

var _activated: bool = false
var _flicker_time: float = 0.0

@onready var animated_sprite := $AnimatedSprite2D as AnimatedSprite2D
@onready var shrine_light := $ShrineLight as PointLight2D
@onready var burst := $BurstParticles as CPUParticles2D


func _ready() -> void:
	body_entered.connect(_on_body_entered)
	animated_sprite.play(&"idle")
	shrine_light.enabled = false
	shrine_light.energy = 0.0


func _process(delta: float) -> void:
	if not _activated:
		return
	_flicker_time += delta
	shrine_light.energy = 1.45 + sin(_flicker_time * 12.0) * 0.12 + sin(_flicker_time * 27.0) * 0.07


func _on_body_entered(body: Node2D) -> void:
	if _activated or not body.is_in_group(&"player"):
		return
	_activated = true
	animated_sprite.play(&"active")
	shrine_light.enabled = true
	shrine_light.energy = 1.65
	burst.restart()
	burst.emitting = true
	AudioManager.play_sfx("checkpoint")
	if body.has_method(&"pulse_torch_light"):
		body.pulse_torch_light(1.25)
	if GameManager.health <= 1:
		GameManager.heal_player(1)
		GameManager.spawn_floating_text(global_position + Vector2(0.0, -56.0), "MERCY KINDLED (+1 BODY)", Color(1.0, 0.84, 0.44, 1.0))
	else:
		GameManager.spawn_floating_text(global_position + Vector2(0.0, -56.0), "SANCTUARY LIT (+40% MIND)", Color(0.98, 0.78, 0.42, 1.0))
	GameManager.set_checkpoint(global_position + Vector2(0.0, -4.0))
