class_name LevelGoal
extends Area2D
## End-of-level portal/door that completes the current level when the player enters.
## Optionally locked until a boss or switch calls unlock().

@export var start_locked: bool = false

var _triggered: bool = false
var _locked: bool = false

@onready var door_sprite := $DoorSprite as Sprite2D
@onready var door_open_sprite := $DoorOpenSprite as Sprite2D


func _ready() -> void:
	body_entered.connect(_on_body_entered)
	door_sprite.visible = true
	door_open_sprite.visible = false
	_locked = start_locked
	if _locked:
		modulate = Color(0.45, 0.45, 0.55, 0.75)


func unlock() -> void:
	_locked = false
	modulate = Color.WHITE


func _on_body_entered(body: Node2D) -> void:
	if _locked or _triggered or not body.is_in_group(&"player"):
		return
	_triggered = true
	door_sprite.visible = false
	door_open_sprite.visible = true
	set_deferred(&"monitoring", false)
	AudioManager.play_sfx("iron_gate", 0.95)
	var tween := create_tween()
	tween.tween_interval(0.25)
	tween.tween_callback(GameManager.complete_level)
