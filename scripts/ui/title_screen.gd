extends Control
## Gothic title screen: WICK & IRON — character selection, chapter entry, and audio toggles.

@onready var hero_preview := $CenterContainer/PanelContainer/MarginContainer/VBoxContainer/ArtRow/HeroPreview as TextureRect
@onready var char_name_label := $CenterContainer/PanelContainer/MarginContainer/VBoxContainer/CharacterRow/CharInfo/CharNameLabel as Label
@onready var char_desc_label := $CenterContainer/PanelContainer/MarginContainer/VBoxContainer/CharacterRow/CharInfo/CharDescLabel as Label
@onready var play_button := $CenterContainer/PanelContainer/MarginContainer/VBoxContainer/Buttons/PlayButton as Button
@onready var level_select_box := $CenterContainer/PanelContainer/MarginContainer/VBoxContainer/LevelSelectBox as HBoxContainer
@onready var music_button := $CenterContainer/PanelContainer/MarginContainer/VBoxContainer/Buttons/AudioRow/MusicButton as Button
@onready var sfx_button := $CenterContainer/PanelContainer/MarginContainer/VBoxContainer/Buttons/AudioRow/SfxButton as Button
@onready var credits_overlay := $CreditsOverlay as Control
@onready var credits_button := $CenterContainer/PanelContainer/MarginContainer/VBoxContainer/Buttons/FooterRow/CreditsButton as Button
@onready var close_credits_button := $CreditsOverlay/PanelContainer/MarginContainer/VBoxContainer/CloseCreditsButton as Button


func _ready() -> void:
	credits_overlay.hide()
	AudioManager.play_music("gothic_title")
	_refresh_character_ui()
	_refresh_audio_labels()
	_refresh_level_buttons()
	play_button.grab_focus()


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed(&"toggle_fullscreen"):
		_toggle_fullscreen()
		get_viewport().set_input_as_handled()
	elif credits_overlay.visible and (event.is_action_pressed(&"toggle_pause") or event.is_action_pressed(&"ui_cancel")):
		_on_close_credits_button_pressed()
		get_viewport().set_input_as_handled()


func _on_prev_char_pressed() -> void:
	AudioManager.play_sfx("ui_click")
	GameManager.select_character(GameManager.selected_character_index - 1)
	_refresh_character_ui()


func _on_next_char_pressed() -> void:
	AudioManager.play_sfx("ui_click")
	GameManager.select_character(GameManager.selected_character_index + 1)
	_refresh_character_ui()


func _on_play_button_pressed() -> void:
	AudioManager.play_sfx("ui_confirm")
	GameManager.start_new_game(0)


func _on_level_button_pressed(level_idx: int) -> void:
	AudioManager.play_sfx("ui_confirm")
	GameManager.start_new_game(level_idx)


func _on_music_button_pressed() -> void:
	AudioManager.toggle_music()
	AudioManager.play_sfx("ui_click")
	_refresh_audio_labels()


func _on_sfx_button_pressed() -> void:
	AudioManager.toggle_sfx()
	AudioManager.play_sfx("ui_click")
	_refresh_audio_labels()


func _on_quit_button_pressed() -> void:
	AudioManager.play_sfx("ui_back")
	get_tree().quit()


func _on_credits_button_pressed() -> void:
	AudioManager.play_sfx("ui_click")
	credits_overlay.show()
	close_credits_button.grab_focus()


func _on_close_credits_button_pressed() -> void:
	AudioManager.play_sfx("ui_back")
	credits_overlay.hide()
	credits_button.grab_focus()


func _refresh_character_ui() -> void:
	var c: CharacterData = GameManager.current_character
	if c == null:
		return
	char_name_label.text = c.display_name
	char_name_label.modulate = c.accent_color
	char_desc_label.text = c.description
	if c.portrait_texture != null:
		hero_preview.texture = c.portrait_texture


func _refresh_audio_labels() -> void:
	music_button.text = "Music: ON" if AudioManager.music_enabled else "Music: OFF"
	sfx_button.text = "SFX: ON" if AudioManager.sfx_enabled else "SFX: OFF"


func _refresh_level_buttons() -> void:
	var labels: Array[String] = ["I. Cemetery", "II. Swamp", "III. Chapel"]
	for i: int in range(level_select_box.get_child_count()):
		var btn := level_select_box.get_child(i) as Button
		if btn == null:
			continue
		if i < GameManager.LEVELS.size():
			var scene_path: String = GameManager.LEVELS[i]["scene"]
			var exists: bool = ResourceLoader.exists(scene_path)
			btn.disabled = not exists
			btn.text = labels[i] if exists else "Locked"
			if not btn.pressed.is_connected(_on_level_button_pressed.bind(i)):
				btn.pressed.connect(_on_level_button_pressed.bind(i))


func _toggle_fullscreen() -> void:
	var mode := DisplayServer.window_get_mode()
	if mode == DisplayServer.WINDOW_MODE_FULLSCREEN or mode == DisplayServer.WINDOW_MODE_EXCLUSIVE_FULLSCREEN:
		DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_WINDOWED)
	else:
		DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_FULLSCREEN)
