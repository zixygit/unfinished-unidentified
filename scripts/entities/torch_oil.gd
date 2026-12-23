class_name TorchOilPickup
extends Area2D
## Restores Torchlight / Mind meter and wards off the encroaching dark.

@export var oil_amount: float = 45.0

var _collected: bool = false
var _base_y: float = 0.0
var _time: float = 0.0

@onready var sprite := $Sprite2D as Sprite2D
@onready var glow_light := $GlowLight as PointLight2D
@onready var particles := $PickupParticles as CPUParticles2D


func _ready() -> void:
	_base_y = sprite.position.y
	_time = randf() * TAU
	body_entered.connect(_on_body_entered)


func _process(delta: float) -> void:
	if _collected:
		return
	_time += delta * 3.0
	sprite.position.y = _base_y + sin(_time) * 3.5
	glow_light.energy = 0.75 + sin(_time * 2.3) * 0.15


func _on_body_entered(body: Node2D) -> void:
	if _collected or not body.is_in_group(&"player"):
		return
	_collected = true
	set_deferred(&"monitoring", false)
	glow_light.enabled = false
	GameManager.add_torchlight(oil_amount)
	GameManager.add_score(75)
	if body.has_method(&"pulse_torch_light"):
		body.pulse_torch_light(0.95)
	AudioManager.play_sfx("oil_refill", randf_range(0.96, 1.06))
	GameManager.spawn_floating_text(global_position + Vector2(0.0, -32.0), "+%d%% TORCH OIL" % int(oil_amount), Color(1.0, 0.78, 0.34, 1.0))
	particles.restart()
	particles.emitting = true
	var tween := create_tween()
	tween.tween_property(sprite, ^"position:y", _base_y - 26.0, 0.28)
	tween.parallel().tween_property(sprite, ^"modulate:a", 0.0, 0.28)
	tween.tween_interval(0.2)
	tween.tween_callback(queue_free)
