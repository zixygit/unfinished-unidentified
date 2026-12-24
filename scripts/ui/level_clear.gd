extends Control
## Sanctuary / Level Clear summary screen.

@onready var title_label := $CenterContainer/PanelContainer/MarginContainer/VBoxContainer/TitleLabel as Label
@onready var stats_label := $CenterContainer/PanelContainer/MarginContainer/VBoxContainer/StatsLabel as Label
@onready var next_button := $CenterContainer/PanelContainer/MarginContainer/VBoxContainer/Buttons/NextButton as Button


func _ready() -> void:
	var stats: Dictionary = GameManager.get_last_clear_stats()
	var lvl_idx: int = stats.get("level_index", 1)
	var lvl_name: String = stats.get("level_name", "")
	var lore_notes: Array[String] = [
		"The iron gate yields. Below the tombstones waits the Drowned Ossuary.",
		"Beyond the bog-water, the Chapel bell hangs motionless above dead pews.",
		"The black sun fractures.",
	]
	var epigraph: String = lore_notes[clampi(lvl_idx - 1, 0, lore_notes.size() - 1)]
	title_label.text = "THRESHOLD CROSSED\n%d. %s" % [lvl_idx, lvl_name.to_upper()]
	stats_label.text = "%s\n\nRelics Salvaged: %d  |  Descent: %s\nTorch Bonus: +%d  |  Resolve: %d" % [
		epigraph,
		stats.get("relics", 0),
		GameManager.format_time(stats.get("time", 0.0)),
		stats.get("time_bonus", 0),
		stats.get("score", GameManager.score),
	]
	next_button.visible = stats.get("has_next", false)
	if next_button.visible:
		next_button.grab_focus()


func _on_next_button_pressed() -> void:
	AudioManager.play_sfx("ui_confirm")
	GameManager.next_level()


func _on_replay_button_pressed() -> void:
	AudioManager.play_sfx("ui_click")
	GameManager.restart_current_level(false)


func _on_title_button_pressed() -> void:
	AudioManager.play_sfx("ui_back")
	GameManager.go_to_title()
