extends Control
## Victory screen shown after defeating The Penitent Warden in the Abyssal Chapel.

@onready var summary_label := $CenterContainer/PanelContainer/MarginContainer/VBoxContainer/SummaryLabel as Label
@onready var play_again_button := $CenterContainer/PanelContainer/MarginContainer/VBoxContainer/Buttons/PlayAgainButton as Button


func _ready() -> void:
	summary_label.text = "The Abyssal Chapel falls silent.\nYour lone flame endured the dark.\n\nRelics Claimed: %d\nFinal Resolve: %d" % [
		GameManager.total_relics,
		GameManager.score,
	]
	play_again_button.grab_focus()


func _on_play_again_button_pressed() -> void:
	AudioManager.play_sfx("ui_confirm")
	GameManager.start_new_game(0)


func _on_title_button_pressed() -> void:
	AudioManager.play_sfx("ui_back")
	GameManager.go_to_title()
