class_name KillZone
extends Area2D
## Pit fall boundary: hurts player by 1 HP and returns surviving player to last checkpoint.


func _ready() -> void:
	body_entered.connect(_on_body_entered)


func _on_body_entered(body: Node2D) -> void:
	if not body.is_in_group(&"player"):
		return
	if body.has_method(&"take_damage"):
		body.take_damage(1, body.global_position)
	if GameManager.health > 0 and body.has_method(&"respawn_at_checkpoint"):
		body.respawn_at_checkpoint()
