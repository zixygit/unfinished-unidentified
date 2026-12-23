class_name AmmoPouchPickup
extends Area2D
## Restores Flintlock / Crossbow black-powder shot.

@export var ammo_amount: int = 4

var _collected: bool = false
var _base_y: float = 0.0
var _time: float = 0.0

@onready var sprite := $Sprite2D as Sprite2D
@onready var particles := $PickupParticles as CPUParticles2D


func _ready() -> void:
	_base_y = sprite.position.y
	_time = randf() * TAU
	body_entered.connect(_on_body_entered)


func _process(delta: float) -> void:
	if _collected:
		return
	_time += delta * 2.6
	sprite.position.y = _base_y + sin(_time) * 3.0


func _on_body_entered(body: Node2D) -> void:
	if _collected or not body.is_in_group(&"player"):
		return
	_collected = true
	set_deferred(&"monitoring", false)
	GameManager.add_ammo(ammo_amount)
	GameManager.add_score(50)
	AudioManager.play_sfx("shrine_light", 1.15)
	GameManager.spawn_floating_text(global_position + Vector2(0.0, -32.0), "+%d SHOT" % ammo_amount, Color(0.9, 0.85, 0.74, 1.0))
	particles.restart()
	particles.emitting = true
	var tween := create_tween()
	tween.tween_property(sprite, ^"position:y", _base_y - 24.0, 0.25)
	tween.parallel().tween_property(sprite, ^"modulate:a", 0.0, 0.25)
	tween.tween_interval(0.2)
	tween.tween_callback(queue_free)
