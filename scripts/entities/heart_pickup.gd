class_name HeartPickup
extends Area2D
## Restores 1 heart to the player (or grants +150 bonus score at full health).

var _collected: bool = false
var _base_y: float = 0.0
var _base_scale: Vector2 = Vector2(0.18, 0.18)
var _time: float = 0.0

@onready var sprite := $Sprite2D as Sprite2D
@onready var pickup_particles := $PickupParticles as CPUParticles2D


func _ready() -> void:
	_base_y = sprite.position.y
	_base_scale = sprite.scale
	body_entered.connect(_on_body_entered)


func _process(delta: float) -> void:
	if _collected:
		return
	_time += delta * 3.0
	sprite.position.y = _base_y + sin(_time) * 4.0
	var pulse: float = 1.0 + sin(_time * 1.5) * 0.08
	sprite.scale = _base_scale * pulse


func _on_body_entered(body: Node2D) -> void:
	if _collected or not body.is_in_group(&"player"):
		return
	_collected = true
	set_deferred(&"monitoring", false)
	if GameManager.health < GameManager.max_health:
		GameManager.heal_player(1)
		GameManager.spawn_floating_text(global_position + Vector2(0.0, -32.0), "+1 BODY", Color(0.95, 0.35, 0.35, 1.0))
	else:
		GameManager.add_score(150)
		GameManager.spawn_floating_text(global_position + Vector2(0.0, -32.0), "+150 RESOLVE", Color(0.95, 0.82, 0.44, 1.0))
	AudioManager.play_sfx("powerup")
	pickup_particles.restart()
	pickup_particles.emitting = true
	var tween := create_tween()
	tween.tween_property(sprite, ^"position:y", _base_y - 28.0, 0.28)
	tween.parallel().tween_property(sprite, ^"modulate:a", 0.0, 0.28)
	tween.tween_interval(0.2)
	tween.tween_callback(queue_free)
