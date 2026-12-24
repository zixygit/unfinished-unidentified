extends Control
## Gothic title screen: WICKED IRON — character selection, chapter entry, and audio toggles.

@onready var hero_preview := $CenterContainer/PanelContainer/MarginContainer/VBoxContainer/ArtRow/HeroPreview as TextureRect
@onready var char_name_label := $CenterContainer/PanelContainer/MarginContainer/VBoxContainer/CharacterRow/CharInfo/CharNameLabel as Label
@onready var char_desc_label := $CenterContainer/PanelContainer/MarginContainer/VBoxContainer/CharacterRow/CharInfo/CharDescLabel as Label
@onready var play_button := $CenterContainer/PanelContainer/MarginContainer/VBoxContainer/Buttons/PlayButton as Button
@onready var level_select_box := $CenterContainer/PanelContainer/MarginContainer/VBoxContainer/LevelSelectBox as HBoxContainer
@onready var music_button := $CenterContainer/PanelContainer/MarginContainer/VBoxContainer/Buttons/AudioRow/MusicButton as Button
@onready var sfx_button := $CenterContainer/PanelContainer/MarginContainer/VBoxContainer/Buttons/AudioRow/SfxButton as Button
@onready var credits_overlay := $CreditsOverlay as Control
@onready var modal_title := $CreditsOverlay/PanelContainer/MarginContainer/VBoxContainer/CreditsTitle as Label
@onready var modal_body := $CreditsOverlay/PanelContainer/MarginContainer/VBoxContainer/CreditsBody as Label
@onready var credits_button := $CenterContainer/PanelContainer/MarginContainer/VBoxContainer/Buttons/FooterRow/CreditsButton as Button
@onready var close_credits_button := $CreditsOverlay/PanelContainer/MarginContainer/VBoxContainer/CloseCreditsButton as Button

const CREDITS_TEXT: String = "Base Engine & Demo Code: Godot Foundation Platformer 2D Demo (MIT License)\nChurch Pack (Target): GothicVania Church Pack by Ansimuz (Luis Zuno) - CC-BY-3.0\nEnvironment Packs: GothicVania Cemetery & Town (CC0), GothicVania Swamp (Free Commercial)\nHero & Boss (Target): Fantasy Knight by aamatniekss (No standalone resale/AI) | Undead Executioner by DarkPixel-Kronovi\nUI, Props & Audio (Target): Dark Dwellers GUI, Font Kit III, Gotfridus, Halloween 119 Props (CC0), Halloween UI Sounds\nActive CC0 Fallbacks: Kenney (Platformer Redux, Medieval, 1-Bit Pack, Audio) & OpenGameArt CC0 Music"
const CONTROLS_TEXT: String = "MOVE  A / D  or  Left / Right  (stick or D-pad)\nJUMP  Space, W or Up  (hold for a higher jump, release early for a short hop)\nDROP THROUGH  Hold Down + Jump while standing on a one-way ledge\nROLL / DODGE  Shift or C  (invulnerable during the roll; press a direction to roll that way)\n  In mid-air the same button is a quick dash; one per jump, refreshed by landing.\nCLEAVE  J, K or Left Click  — 3-hit combo, the 3rd hit is a heavy cleave\n  Hold Up + Cleave to slash upward at flyers.\n  Hold Down + Cleave in mid-air to thrust down and bounce off enemies (pogo).\n  A forward air slash that hits an enemy gives a small air lift.\nFLINTLOCK  U, L or Right Click  (spends Shot; hold Up / Down to aim)\n  Cleave arcs also deflect enemy bolts back at casters.\nFLASK  F or R  (heals 1 Body; 2 charges, refilled at Lantern Shrines)\nINTERACT  E   ·   SWITCH WEAPON  Q   ·   PAUSE  Esc   ·   FULLSCREEN  F11 or Alt+Enter\n\nGAMEPAD  Move: Left Stick / D-pad · Jump: A · Cleave: X · Flintlock: Y · Roll: B\n  Flask: LB · Interact: RB · Switch Weapon: R3 · Pause: Start"
const LORE_TEXT: String = "Seven winters ago, Abbot-Prelate Soren sealed the Ash Covenant beneath the Abyssal Chapel, locking a black eclipse—The Pale Conjunction—above Verenhold so death itself might never claim him.\n\nTo anchor the sky, Soren betrayed his own sworn garrison, the Ashen Cohort, branding them in chapel iron and leaving the outer cottages to starve and rot under endless twilight.\n\nMarshal Halvar marched alone down into the Drowned Ossuary to cut Soren down—and never returned. Now only the Unburnt walk with bone-tallow lanterns: keep the wick lit to hold the Mire-Whisper at bay, descend beneath the church, and end what awaits beside the dead Abbot's throne."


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


func _on_controls_button_pressed() -> void:
	AudioManager.play_sfx("ui_click")
	modal_title.text = "CONTROLS"
	modal_body.text = CONTROLS_TEXT
	credits_overlay.show()
	close_credits_button.grab_focus()


func _on_lore_button_pressed() -> void:
	AudioManager.play_sfx("ui_click")
	modal_title.text = "CHRONICLE OF VERENHOLD"
	modal_body.text = LORE_TEXT
	credits_overlay.show()
	close_credits_button.grab_focus()


func _on_credits_button_pressed() -> void:
	AudioManager.play_sfx("ui_click")
	modal_title.text = "CREDITS & LICENSES"
	modal_body.text = CREDITS_TEXT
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
		hero_preview.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR if c.portrait_texture.get_height() >= 128 else CanvasItem.TEXTURE_FILTER_NEAREST
		hero_preview.modulate = Color.WHITE if c.portrait_texture.get_height() >= 128 else Color(0.92, 0.85, 0.74, 1.0)


func _refresh_audio_labels() -> void:
	music_button.text = "Music: ON" if AudioManager.music_enabled else "Music: OFF"
	sfx_button.text = "SFX: ON" if AudioManager.sfx_enabled else "SFX: OFF"


func _refresh_level_buttons() -> void:
	var labels: Array[String] = ["I. Verenhold", "II. Ossuary", "III. Chapel"]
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
