class_name IronGate
extends StaticBody2D
## Heavy iron portcullis blocking passage until opened by a LeverSwitch or Boss trigger.

@export var start_open: bool = false

var _is_open: bool = false
var _closed_pos: Vector2 = Vector2.ZERO

@onready var collision := $CollisionShape2D as CollisionShape2D
@onready var occluder := $LightOccluder2D as LightOccluder2D


func _ready() -> void:
	_closed_pos = position
	if start_open:
		_is_open = true
		position = _closed_pos + Vector2(0.0, -120.0)
		collision.set_deferred(&"disabled", true)
		occluder.visible = false


func open_gate() -> void:
	if _is_open:
		return
	_is_open = true
	AudioManager.play_sfx("iron_gate")
	collision.set_deferred(&"disabled", true)
	occluder.visible = false
	var tween := create_tween()
	tween.tween_property(self, ^"position", _closed_pos + Vector2(0.0, -120.0), 0.7).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)


func close_gate() -> void:
	if not _is_open:
		return
	_is_open = false
	AudioManager.play_sfx("iron_gate", 0.85)
	collision.set_deferred(&"disabled", false)
	occluder.visible = true
	var tween := create_tween()
	tween.tween_property(self, ^"position", _closed_pos, 0.35).set_trans(Tween.TRANS_BOUNCE).set_ease(Tween.EASE_OUT)
