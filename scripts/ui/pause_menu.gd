extends Control
## Pause menu overlay with Resume, Restart, Music/SFX volume sliders & toggles, Main Menu, and Quit.

@onready var resume_button := $CenterContainer/PanelContainer/MarginContainer/VBoxContainer/ResumeButton as Button
@onready var music_button := $CenterContainer/PanelContainer/MarginContainer/VBoxContainer/AudioGrid/MusicButton as Button
@onready var music_slider := $CenterContainer/PanelContainer/MarginContainer/VBoxContainer/AudioGrid/MusicSlider as HSlider
@onready var sfx_button := $CenterContainer/PanelContainer/MarginContainer/VBoxContainer/AudioGrid/SfxButton as Button
@onready var sfx_slider := $CenterContainer/PanelContainer/MarginContainer/VBoxContainer/AudioGrid/SfxSlider as HSlider


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	hide()


func open() -> void:
	show()
	_refresh_audio_controls()
	AudioManager.play_sfx("ui_pause")
	resume_button.grab_focus()
	modulate.a = 0.0
	var tween := create_tween()
	tween.set_pause_mode(Tween.TWEEN_PAUSE_PROCESS)
	tween.tween_property(self, ^"modulate:a", 1.0, 0.16)


func close() -> void:
	AudioManager.play_sfx("ui_click")
	get_tree().paused = false
	var tween := create_tween()
	tween.set_pause_mode(Tween.TWEEN_PAUSE_PROCESS)
	tween.tween_property(self, ^"modulate:a", 0.0, 0.12)
	tween.tween_callback(hide)


func _on_resume_button_pressed() -> void:
	close()


func _on_restart_button_pressed() -> void:
	AudioManager.play_sfx("ui_confirm")
	GameManager.restart_current_level(false)


func _on_music_button_pressed() -> void:
	AudioManager.toggle_music()
	AudioManager.play_sfx("ui_click")
	_refresh_audio_controls()


func _on_sfx_button_pressed() -> void:
	AudioManager.toggle_sfx()
	AudioManager.play_sfx("ui_click")
	_refresh_audio_controls()


func _on_music_slider_value_changed(val: float) -> void:
	AudioManager.set_music_volume(val)
	_refresh_audio_labels_only()


func _on_sfx_slider_value_changed(val: float) -> void:
	AudioManager.set_sfx_volume(val)
	_refresh_audio_labels_only()


func _on_title_button_pressed() -> void:
	AudioManager.play_sfx("ui_back")
	GameManager.go_to_title()


func _on_quit_button_pressed() -> void:
	get_tree().quit()


func _refresh_audio_controls() -> void:
	music_slider.set_value_no_signal(AudioManager.music_volume)
	sfx_slider.set_value_no_signal(AudioManager.sfx_volume)
	_refresh_audio_labels_only()


func _refresh_audio_labels_only() -> void:
	music_button.text = "Music: ON" if AudioManager.music_enabled else "Music: MUTED"
	sfx_button.text = "SFX: ON" if AudioManager.sfx_enabled else "SFX: MUTED"
