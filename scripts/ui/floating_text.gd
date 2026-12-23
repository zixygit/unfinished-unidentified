class_name FloatingText
extends Node2D
## World-space floating gothic popup text for hits, parries, oil refills, and guard breaks.

@onready var label := $Label as Label


func setup(text_value: String, text_color: Color = Color(0.95, 0.85, 0.65, 1.0)) -> void:
	if is_node_ready():
		_apply(text_value, text_color)
	else:
		ready.connect(func() -> void: _apply(text_value, text_color), CONNECT_ONE_SHOT)


func _apply(text_value: String, text_color: Color) -> void:
	label.text = text_value
	label.modulate = text_color
	var tween := create_tween()
	tween.tween_property(self, ^"position:y", position.y - 34.0, 0.65).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	tween.parallel().tween_property(self, ^"modulate:a", 0.0, 0.65).set_delay(0.18)
	tween.tween_callback(queue_free)
