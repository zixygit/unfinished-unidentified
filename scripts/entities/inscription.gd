class_name StoneInscription
extends Area2D
## Cryptic stone slab or tattered note that reveals environmental lore on the HUD when approached.

@export var inscription_title: String = "WEATHERED TABLET"
@export_multiline var inscription_text: String = "Those who descended without tallow found only teeth in the dark."


func _ready() -> void:
	body_entered.connect(_on_body_entered)
	body_exited.connect(_on_body_exited)


func _on_body_entered(body: Node2D) -> void:
	if body.is_in_group(&"player"):
		GameManager.show_inscription(inscription_title, inscription_text)


func _on_body_exited(body: Node2D) -> void:
	if body.is_in_group(&"player"):
		GameManager.hide_inscription()
