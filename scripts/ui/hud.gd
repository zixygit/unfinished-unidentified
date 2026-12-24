class_name GameHUD
extends CanvasLayer
## Minimal gothic HUD tracking Body, Mind/Torchlight, Dread Affliction, Flintlock Ammo,
## Relics, active Weapon, Chapter Title Banner, Interact Prompts, Stone Inscriptions, and Boss Health.

@onready var portrait_frame := $MarginContainer/TopBar/PortraitFrame as PanelContainer
@onready var portrait_rect := $MarginContainer/TopBar/PortraitFrame/PortraitRect as TextureRect
@onready var hearts_container := $MarginContainer/TopBar/LeftColumn/TopStats/HeartsBox as HBoxContainer
@onready var ammo_label := $MarginContainer/TopBar/LeftColumn/TopStats/AmmoLabel as Label
@onready var flask_label := $MarginContainer/TopBar/RightBox/FlaskLabel as Label
@onready var weapon_label := $MarginContainer/TopBar/LeftColumn/TopStats/WeaponLabel as Label
@onready var torch_bar := $MarginContainer/TopBar/LeftColumn/TorchRow/TorchBar as ProgressBar
@onready var torch_value_label := $MarginContainer/TopBar/LeftColumn/TorchRow/TorchValueLabel as Label
@onready var dread_label := $MarginContainer/TopBar/LeftColumn/TorchRow/DreadLabel as Label

@onready var level_label := $MarginContainer/TopBar/CenterBox/LevelLabel as Label
@onready var timer_label := $MarginContainer/TopBar/CenterBox/TimerLabel as Label
@onready var relics_label := $MarginContainer/TopBar/RightBox/RelicsLabel as Label
@onready var checkpoint_toast := $CheckpointToast as Label
@onready var interact_prompt := $InteractPrompt as Label
@onready var chapter_banner := $ChapterBanner as CenterContainer
@onready var chapter_title := $ChapterBanner/VBoxContainer/ChapterTitle as Label
@onready var chapter_subtitle := $ChapterBanner/VBoxContainer/ChapterSubtitle as Label

@onready var inscription_panel := $InscriptionContainer as CenterContainer
@onready var inscription_title := $InscriptionContainer/PanelContainer/VBoxContainer/InscriptionTitle as Label
@onready var inscription_body := $InscriptionContainer/PanelContainer/VBoxContainer/InscriptionBody as Label

@onready var boss_bar_container := $BossBarContainer as CenterContainer
@onready var boss_name_label := $BossBarContainer/VBoxContainer/BossNameLabel as Label
@onready var boss_health_bar := $BossBarContainer/VBoxContainer/BossHealthBar as ProgressBar
@onready var pause_menu := $PauseMenu as Control

var _dread_pulse_time: float = 0.0
var _dread_states: Array[String] = ["DREAD", "PARANOID", "FRACTURED"]


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	checkpoint_toast.modulate.a = 0.0
	interact_prompt.hide()
	dread_label.hide()
	inscription_panel.hide()
	boss_bar_container.hide()

	GameManager.health_changed.connect(_on_health_changed)
	GameManager.torch_changed.connect(_on_torch_changed)
	GameManager.affliction_changed.connect(_on_affliction_changed)
	GameManager.ammo_changed.connect(_on_ammo_changed)
	GameManager.flasks_changed.connect(_on_flasks_changed)
	GameManager.relics_changed.connect(_on_relics_changed)
	GameManager.level_changed.connect(_on_level_changed)
	GameManager.character_changed.connect(_on_character_changed)
	GameManager.checkpoint_reached.connect(_on_checkpoint_reached)
	GameManager.weapon_changed.connect(_on_weapon_changed)
	GameManager.inscription_shown.connect(_on_inscription_shown)
	GameManager.inscription_hidden.connect(_on_inscription_hidden)
	GameManager.interact_prompt_changed.connect(_on_interact_prompt_changed)
	GameManager.boss_started.connect(_on_boss_started)
	GameManager.boss_health_changed.connect(_on_boss_health_changed)
	GameManager.boss_defeated.connect(_on_boss_defeated)

	var info: Dictionary = GameManager.get_current_level_info()
	_on_level_changed(info["index"], info["name"])
	_on_health_changed(GameManager.health, GameManager.max_health)
	_on_torch_changed(GameManager.torchlight, GameManager.max_torchlight)
	_on_affliction_changed(GameManager.is_afflicted)
	_on_ammo_changed(GameManager.ammo, GameManager.max_ammo)
	_on_flasks_changed(GameManager.flasks, GameManager.max_flasks)
	_on_relics_changed(GameManager.total_relics)
	_on_weapon_changed(GameManager.get_current_weapon())
	_update_portrait()
	_show_chapter_banner(info["index"], info["name"], info.get("subtitle", ""))


func _process(delta: float) -> void:
	timer_label.text = GameManager.format_time(GameManager.level_time)
	if dread_label.visible:
		_dread_pulse_time += delta
		dread_label.modulate.a = 0.68 + sin(_dread_pulse_time * 7.0) * 0.32
		portrait_frame.self_modulate = Color(1.15, 0.72 + sin(_dread_pulse_time * 6.0) * 0.14, 0.72, 1.0)
	else:
		portrait_frame.self_modulate = Color.WHITE


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed(&"toggle_fullscreen"):
		var mode := DisplayServer.window_get_mode()
		if mode == DisplayServer.WINDOW_MODE_FULLSCREEN or mode == DisplayServer.WINDOW_MODE_EXCLUSIVE_FULLSCREEN:
			DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_WINDOWED)
		else:
			DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_FULLSCREEN)
		get_viewport().set_input_as_handled()
	elif event.is_action_pressed(&"toggle_pause"):
		toggle_pause()
		get_viewport().set_input_as_handled()


func toggle_pause() -> void:
	if GameManager.is_player_dying:
		return
	var tree := get_tree()
	if tree.paused:
		pause_menu.close()
	else:
		tree.paused = true
		pause_menu.open()


func _on_pause_button_pressed() -> void:
	toggle_pause()


func _show_chapter_banner(idx: int, lvl_name: String, subtitle: String) -> void:
	var roman: Array[String] = ["I", "II", "III"]
	var numeral: String = roman[clampi(idx - 1, 0, roman.size() - 1)]
	chapter_title.text = "CHAPTER %s  —  %s" % [numeral, lvl_name.to_upper()]
	chapter_subtitle.text = subtitle
	chapter_banner.show()
	chapter_banner.modulate.a = 0.0
	var tween := create_tween()
	tween.tween_property(chapter_banner, ^"modulate:a", 1.0, 0.45)
	tween.tween_interval(1.9)
	tween.tween_property(chapter_banner, ^"modulate:a", 0.0, 0.7)
	tween.tween_callback(chapter_banner.hide)


func _on_health_changed(current: int, max_hp: int) -> void:
	for i: int in range(hearts_container.get_child_count()):
		var heart := hearts_container.get_child(i) as TextureRect
		if heart == null:
			continue
		heart.visible = i < max_hp
		var atlas := heart.texture as AtlasTexture
		if atlas != null:
			atlas.region = Rect2(640, 160, 16, 16) if i < current else Rect2(672, 160, 16, 16)
	_update_portrait()


func _on_torch_changed(current: float, max_val: float) -> void:
	torch_bar.max_value = max_val
	torch_bar.value = current
	var pct: int = int(round((current / maxf(1.0, max_val)) * 100.0))
	torch_value_label.text = "%d%%" % pct
	if pct <= 26:
		torch_value_label.modulate = Color(0.95, 0.32, 0.26, 1.0)
		torch_bar.modulate = Color(0.92, 0.32, 0.28, 1.0)
	elif pct <= 55:
		torch_value_label.modulate = Color(0.96, 0.72, 0.34, 1.0)
		torch_bar.modulate = Color(1.0, 0.84, 0.6, 1.0)
	else:
		torch_value_label.modulate = Color(0.95, 0.78, 0.45, 1.0)
		torch_bar.modulate = Color(1.0, 1.0, 1.0, 1.0)


func _on_affliction_changed(afflicted: bool) -> void:
	dread_label.visible = afflicted
	if afflicted:
		_dread_pulse_time = 0.0
		dread_label.text = _dread_states[posmod(GameManager.health + GameManager.current_level_index, _dread_states.size())]
	_update_portrait()


func _on_character_changed(_character: CharacterData) -> void:
	_update_portrait()


func _update_portrait() -> void:
	var c: CharacterData = GameManager.current_character
	if c == null or c.portrait_texture == null:
		portrait_frame.hide()
		return
	portrait_frame.show()
	var tex: Texture2D = c.portrait_texture
	if (GameManager.is_afflicted or GameManager.torchlight <= 26.0) and c.portrait_low_mind_texture != null:
		tex = c.portrait_low_mind_texture
	elif (GameManager.health < GameManager.max_health or GameManager.health <= 1) and c.portrait_wounded_texture != null:
		tex = c.portrait_wounded_texture
	portrait_rect.texture = tex
	portrait_rect.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR if tex.get_height() >= 128 else CanvasItem.TEXTURE_FILTER_NEAREST
	portrait_rect.modulate = Color.WHITE if tex.get_height() >= 128 else Color(0.92, 0.85, 0.74, 1.0)


func _on_ammo_changed(current: int, max_val: int) -> void:
	ammo_label.text = "SHOT: %d/%d" % [current, max_val]
	ammo_label.modulate = Color(0.92, 0.32, 0.28, 1.0) if current <= 0 else Color(0.9, 0.84, 0.72, 1.0)


func _on_flasks_changed(current: int, max_val: int) -> void:
	flask_label.text = "FLASK: %d/%d" % [current, max_val]
	flask_label.modulate = Color(0.62, 0.55, 0.5, 1.0) if current <= 0 else Color(1.0, 1.0, 1.0, 1.0)


func _on_weapon_changed(weapon: WeaponData) -> void:
	if weapon == null:
		weapon_label.text = ""
		return
	var hint: String = " [Q]" if GameManager.unlocked_weapons.size() > 1 else ""
	weapon_label.text = weapon.display_name + hint


func _on_relics_changed(relics: int) -> void:
	relics_label.text = "RELICS: %d" % relics


func _on_level_changed(level_idx: int, level_name: String) -> void:
	var roman: Array[String] = ["I", "II", "III"]
	var numeral: String = roman[clampi(level_idx - 1, 0, roman.size() - 1)]
	level_label.text = "%s. %s" % [numeral, level_name.to_upper()]


func _on_checkpoint_reached(_pos: Vector2) -> void:
	checkpoint_toast.modulate.a = 1.0
	var tween := create_tween()
	tween.tween_interval(1.3)
	tween.tween_property(checkpoint_toast, ^"modulate:a", 0.0, 0.6)


func _on_interact_prompt_changed(prompt_text: String) -> void:
	if prompt_text.is_empty():
		interact_prompt.hide()
	else:
		interact_prompt.text = prompt_text
		interact_prompt.show()


func _on_inscription_shown(title_text: String, body_text: String) -> void:
	inscription_title.text = title_text
	inscription_body.text = body_text
	inscription_panel.show()


func _on_inscription_hidden() -> void:
	inscription_panel.hide()


func _on_boss_started(b_name: String, current_hp: int, max_hp: int) -> void:
	boss_name_label.text = b_name.to_upper()
	boss_health_bar.max_value = max_hp
	boss_health_bar.value = current_hp
	boss_bar_container.show()


func _on_boss_health_changed(current_hp: int, max_hp: int) -> void:
	boss_health_bar.max_value = max_hp
	boss_health_bar.value = current_hp


func _on_boss_defeated() -> void:
	boss_bar_container.hide()
