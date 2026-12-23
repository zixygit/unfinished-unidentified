class_name CollectibleCoin
extends Area2D
## Ancient tarnished relic: restores a sliver of Mind/Torchlight and grants Resolve Score.

@export var value: int = 1

var _collected: bool = false
var _base_y: float = 0.0
var _time: float = 0.0

@onready var sprite := $Sprite2D as Sprite2D
@onready var pickup_particles := $PickupParticles as CPUParticles2D


func _ready() -> void:
	_base_y = sprite.position.y
	_time = randf() * TAU
	body_entered.connect(_on_body_entered)


func _process(delta: float) -> void:
	if _collected:
		return
	_time += delta * 2.8
	sprite.position.y = _base_y + sin(_time) * 3.5


func _on_body_entered(body: Node2D) -> void:
	if _collected or not body.is_in_group(&"player"):
		return
	_collected = true
	set_deferred(&"monitoring", false)
	if body.has_method(&"notify_coin_collected"):
		body.notify_coin_collected()
	else:
		GameManager.add_relic(value)
	AudioManager.play_sfx("coin", randf_range(0.92, 1.04))
	GameManager.spawn_floating_text(global_position + Vector2(0.0, -32.0), "RELIC +1", Color(0.98, 0.84, 0.44, 1.0))
	pickup_particles.restart()
	pickup_particles.emitting = true
	var tween := create_tween()
	tween.tween_property(sprite, ^"position:y", _base_y - 26.0, 0.25).set_ease(Tween.EASE_OUT)
	tween.parallel().tween_property(sprite, ^"modulate:a", 0.0, 0.25)
	tween.tween_interval(0.2)
	tween.tween_callback(queue_free)
