class_name MovingPlatform
extends AnimatableBody2D
## Smooth ping-pong moving platform using AnimatableBody2D (sync_to_physics = true).

@export var move_offset: Vector2 = Vector2(192.0, 0.0)
@export var travel_time: float = 2.4
@export var pause_duration: float = 0.35

var _origin: Vector2 = Vector2.ZERO


func _ready() -> void:
	_origin = global_position
	var tween := create_tween()
	tween.set_loops()
	tween.set_process_mode(Tween.TWEEN_PROCESS_PHYSICS)
	tween.tween_interval(pause_duration)
	tween.tween_property(self, ^"global_position", _origin + move_offset, travel_time).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	tween.tween_interval(pause_duration)
	tween.tween_property(self, ^"global_position", _origin, travel_time).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
