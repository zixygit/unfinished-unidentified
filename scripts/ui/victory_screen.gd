extends Control
## Victory screen shown after defeating The Penitent Warden in the Abyssal Chapel.

@onready var summary_label := $CenterContainer/PanelContainer/MarginContainer/VBoxContainer/SummaryLabel as Label
@onready var play_again_button := $CenterContainer/PanelContainer/MarginContainer/VBoxContainer/Buttons/PlayAgainButton as Button


func _ready() -> void:
	summary_label.text = "Halvar's weeping mask shatters onto the flagstones.\nThe Eclipse fractures above Verenhold at cold gray dawn.\n\nNo savior left this chapel — only an Unburnt bearing iron and scars.\n\nRelics Claimed: %d   |   Final Resolve: %d" % [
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
