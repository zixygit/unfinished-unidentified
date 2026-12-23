class_name SpikesHazard
extends Area2D
## Static spike hazard that damages the player on contact.


func _ready() -> void:
	add_to_group(&"hazards")
