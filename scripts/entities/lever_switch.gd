class_name LeverSwitch
extends Area2D
## Rusty iron lever that raises a linked IronGate when pulled ([E]) or struck.

signal activated

@export var target_gate: NodePath

var _pulled: bool = false
var _player_inside: bool = false

@onready var sprite_off := $SpriteOff as Sprite2D
@onready var sprite_on := $SpriteOn as Sprite2D
@onready var indicator_light := $IndicatorLight as PointLight2D


func _ready() -> void:
	body_entered.connect(_on_body_entered)
	body_exited.connect(_on_body_exited)
	sprite_off.visible = true
	sprite_on.visible = false


func _unhandled_input(event: InputEvent) -> void:
	if not _pulled and _player_inside and event.is_action_pressed(&"interact"):
		activate_lever()
		get_viewport().set_input_as_handled()


func activate_lever() -> void:
	if _pulled:
		return
	_pulled = true
	GameManager.set_interact_prompt("")
	sprite_off.visible = false
	sprite_on.visible = true
	indicator_light.color = Color(0.95, 0.75, 0.32, 1.0)
	AudioManager.play_sfx("shrine_light", 0.8)
	GameManager.spawn_floating_text(global_position + Vector2(0.0, -48.0), "GATE UNSEALED", Color(0.96, 0.8, 0.42, 1.0))
	if not target_gate.is_empty():
		var gate := get_node_or_null(target_gate) as IronGate
		if gate != null:
			gate.open_gate()
	activated.emit()


func _on_body_entered(body: Node2D) -> void:
	if not _pulled and body.is_in_group(&"player"):
		_player_inside = true
		GameManager.set_interact_prompt("[E] Pull Iron Lever")


func _on_body_exited(body: Node2D) -> void:
	if body.is_in_group(&"player"):
		_player_inside = false
		GameManager.set_interact_prompt("")
