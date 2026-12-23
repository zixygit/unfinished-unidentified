class_name CrumblingLedge
extends StaticBody2D
## Weathered stone bridge that trembles when stepped on, collapses briefly, and reforms.

@export var collapse_delay: float = 0.65
@export var respawn_delay: float = 3.0

var _triggered: bool = false
var _base_sprite_pos: Vector2 = Vector2.ZERO
var _shake_time: float = 0.0

@onready var sprite := $Sprite2D as Sprite2D
@onready var collision := $CollisionShape2D as CollisionShape2D
@onready var sensor := $TopSensor as Area2D
@onready var dust := $DustParticles as CPUParticles2D


func _ready() -> void:
	_base_sprite_pos = sprite.position
	sensor.body_entered.connect(_on_top_entered)


func _process(delta: float) -> void:
	if _triggered and not collision.disabled:
		_shake_time += delta * 48.0
		sprite.position = _base_sprite_pos + Vector2(sin(_shake_time) * 3.0, cos(_shake_time * 1.3) * 1.5)


func _on_top_entered(body: Node2D) -> void:
	if _triggered or not body.is_in_group(&"player"):
		return
	_triggered = true
	dust.emitting = true
	AudioManager.play_sfx("stone_step", 0.72, -3.0)
	var tween := create_tween()
	tween.tween_interval(collapse_delay)
	tween.tween_callback(_collapse)


func _collapse() -> void:
	AudioManager.play_sfx("enemy_destroy", 0.85, -3.0)
	collision.set_deferred(&"disabled", true)
	sprite.position = _base_sprite_pos
	dust.emitting = false
	var tween := create_tween()
	tween.tween_property(sprite, ^"modulate:a", 0.0, 0.22)
	tween.tween_interval(respawn_delay)
	tween.tween_callback(_respawn)


func _respawn() -> void:
	_triggered = false
	collision.set_deferred(&"disabled", false)
	var tween := create_tween()
	tween.tween_property(sprite, ^"modulate:a", 1.0, 0.35)
