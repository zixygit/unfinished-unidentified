extends Control
## Game Over screen: rise at last lit Lantern Shrine or restart the descent.

@onready var info_label := $CenterContainer/PanelContainer/MarginContainer/VBoxContainer/InfoLabel as Label
@onready var checkpoint_button := $CenterContainer/PanelContainer/MarginContainer/VBoxContainer/Buttons/CheckpointButton as Button
@onready var restart_button := $CenterContainer/PanelContainer/MarginContainer/VBoxContainer/Buttons/RestartButton as Button


func _ready() -> void:
	var info: Dictionary = GameManager.get_current_level_info()
	info_label.text = "The Mire-Whisper takes another hollow into %s.\nResolve Score: %d" % [info["name"], GameManager.score]
	checkpoint_button.visible = GameManager.has_checkpoint
	if checkpoint_button.visible:
		checkpoint_button.grab_focus()
	else:
		restart_button.grab_focus()


func _on_checkpoint_button_pressed() -> void:
	AudioManager.play_sfx("ui_confirm")
	GameManager.restart_current_level(true)


func _on_restart_button_pressed() -> void:
	AudioManager.play_sfx("ui_confirm")
	GameManager.restart_current_level(false)


func _on_title_button_pressed() -> void:
	AudioManager.play_sfx("ui_back")
	GameManager.go_to_title()
