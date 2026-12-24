extends Node
## Global survival state: Body (Health), Mind/Torchlight & Dread Affliction,
## Flintlock Ammo, Relics, Floating Text, Inscriptions, Checkpoints, and Boss HUD.

signal health_changed(current: int, max_health: int)
signal torch_changed(current: float, max_torch: float)
signal affliction_changed(afflicted: bool)
signal ammo_changed(current: int, max_ammo: int)
signal flasks_changed(current: int, max_flasks: int)
signal relics_changed(relics: int)
signal score_changed(score: int)
signal level_changed(level_index: int, level_name: String)
signal checkpoint_reached(checkpoint_position: Vector2)
signal weapon_changed(weapon: WeaponData)
signal character_changed(character: CharacterData)
signal inscription_shown(title: String, body_text: String)
signal inscription_hidden
signal interact_prompt_changed(prompt_text: String)
signal boss_started(boss_name: String, current_hp: int, max_hp: int)
signal boss_health_changed(current_hp: int, max_hp: int)
signal boss_defeated
signal darkness_damage_triggered
signal resolve_steadied
signal player_died
signal level_completed(stats: Dictionary)

const DEFAULT_MAX_HEALTH: int = 3
const DEFAULT_MAX_TORCH: float = 100.0
const DEFAULT_MAX_AMMO: int = 8
const STARTING_AMMO: int = 6
const DEFAULT_MAX_FLASKS: int = 2

const SCORE_PER_RELIC: int = 150
const SCORE_PER_ENEMY: int = 250
const SCORE_PER_BOSS: int = 1500
const SCORE_TIME_BONUS_PER_SEC: int = 10

const FLOATING_TEXT_SCENE: PackedScene = preload("res://scenes/ui/floating_text.tscn")

const LEVELS: Array = [
	{
		"index": 1,
		"name": "Ruined Town & Cemetery",
		"subtitle": "Crumbling graves and whispered bells",
		"scene": "res://scenes/levels/level_01.tscn",
		"music": "gothic_ruins",
		"torch_drain": 2.0,
		"par_time": 120.0,
	},
	{
		"index": 2,
		"name": "Sunken Dark Swamp",
		"subtitle": "Black water and older curses",
		"scene": "res://scenes/levels/level_02.tscn",
		"music": "gothic_crypt",
		"torch_drain": 2.7,
		"par_time": 140.0,
	},
	{
		"index": 3,
		"name": "The Abyssal Chapel",
		"subtitle": "No prayer reaches this deep",
		"scene": "res://scenes/levels/level_03.tscn",
		"music": "gothic_chapel",
		"torch_drain": 3.2,
		"par_time": 170.0,
	},
]

const CHARACTER_PATHS: PackedStringArray = [
	"res://resources/characters/penitent_ash.tres",
	"res://resources/characters/plague_scout.tres",
	"res://resources/characters/oathbreaker.tres",
]

const STARTER_WEAPON_PATH: String = "res://resources/weapons/flintlock.tres"

const TITLE_SCENE: String = "res://scenes/ui/title_screen.tscn"
const LEVEL_CLEAR_SCENE: String = "res://scenes/ui/level_clear.tscn"
const GAME_OVER_SCENE: String = "res://scenes/ui/game_over.tscn"
const VICTORY_SCENE: String = "res://scenes/ui/victory_screen.tscn"

var current_level_index: int = 0
var unlocked_level_index: int = 0

var selected_character_index: int = 0
var current_character: CharacterData
var unlocked_weapons: Array[WeaponData] = []
var current_weapon_index: int = 0

var health: int = DEFAULT_MAX_HEALTH
var max_health: int = DEFAULT_MAX_HEALTH
var torchlight: float = DEFAULT_MAX_TORCH
var max_torchlight: float = DEFAULT_MAX_TORCH
var is_afflicted: bool = false
var ammo: int = STARTING_AMMO
var max_ammo: int = DEFAULT_MAX_AMMO
var flasks: int = DEFAULT_MAX_FLASKS
var max_flasks: int = DEFAULT_MAX_FLASKS
var total_relics: int = 0
var level_relics: int = 0
var score: int = 0
var level_time: float = 0.0
var is_in_level: bool = false
var is_player_dying: bool = false

var has_checkpoint: bool = false
var checkpoint_position: Vector2 = Vector2.ZERO
var _last_clear_stats: Dictionary = {}
var _heartbeat_timer: float = 0.0
var _darkness_hurt_timer: float = 0.0
var _resolve_recovery_cooldown: float = 0.0


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	select_character(0)
	_reset_weapons()


func _process(delta: float) -> void:
	if not is_in_level or get_tree().paused:
		return
	if _resolve_recovery_cooldown > 0.0:
		_resolve_recovery_cooldown = maxf(0.0, _resolve_recovery_cooldown - delta)
	level_time += delta
	_update_torch_decay(delta)


func _update_torch_decay(delta: float) -> void:
	var info: Dictionary = get_current_level_info()
	var drain_rate: float = info.get("torch_drain", 2.3)
	if torchlight > 0.0:
		torchlight = maxf(0.0, torchlight - drain_rate * delta)
		torch_changed.emit(torchlight, max_torchlight)
		_darkness_hurt_timer = 0.0
	else:
		_darkness_hurt_timer += delta
		if _darkness_hurt_timer >= 3.5:
			_darkness_hurt_timer = 0.0
			darkness_damage_triggered.emit()

	var now_afflicted: bool = torchlight <= 26.0
	if now_afflicted != is_afflicted:
		is_afflicted = now_afflicted
		affliction_changed.emit(is_afflicted)

	if is_afflicted:
		_heartbeat_timer -= delta
		if _heartbeat_timer <= 0.0:
			_heartbeat_timer = 0.72 if torchlight <= 10.0 else 1.1
			AudioManager.play_sfx("heartbeat", 0.92, -4.0)
	else:
		_heartbeat_timer = 0.0


func spawn_floating_text(world_pos: Vector2, text_value: String, color: Color = Color(0.95, 0.85, 0.65, 1.0)) -> void:
	var scene := get_tree().current_scene
	if scene == null:
		return
	var popup := FLOATING_TEXT_SCENE.instantiate() as FloatingText
	popup.global_position = world_pos
	scene.add_child(popup)
	popup.setup(text_value, color)


func select_character(index: int) -> void:
	if CHARACTER_PATHS.is_empty():
		return
	selected_character_index = posmod(index, CHARACTER_PATHS.size())
	var path: String = CHARACTER_PATHS[selected_character_index]
	if ResourceLoader.exists(path):
		var loaded := load(path) as CharacterData
		if loaded != null:
			current_character = loaded
			max_health = loaded.max_health
			health = max_health
			character_changed.emit(current_character)


func _reset_weapons() -> void:
	unlocked_weapons.clear()
	if ResourceLoader.exists(STARTER_WEAPON_PATH):
		var starter := load(STARTER_WEAPON_PATH) as WeaponData
		if starter != null:
			unlocked_weapons.append(starter)
	current_weapon_index = 0


func get_current_weapon() -> WeaponData:
	if unlocked_weapons.is_empty():
		_reset_weapons()
	if unlocked_weapons.is_empty():
		return null
	return unlocked_weapons[clampi(current_weapon_index, 0, unlocked_weapons.size() - 1)]


func unlock_weapon(weapon: WeaponData, auto_equip: bool = true) -> void:
	if weapon == null:
		return
	for i: int in range(unlocked_weapons.size()):
		if unlocked_weapons[i].weapon_id == weapon.weapon_id:
			if auto_equip:
				current_weapon_index = i
				weapon_changed.emit(weapon)
			return
	unlocked_weapons.append(weapon)
	if auto_equip:
		current_weapon_index = unlocked_weapons.size() - 1
		weapon_changed.emit(weapon)


func cycle_weapon(step: int = 1) -> WeaponData:
	if unlocked_weapons.size() <= 1:
		return get_current_weapon()
	current_weapon_index = posmod(current_weapon_index + step, unlocked_weapons.size())
	var w: WeaponData = get_current_weapon()
	weapon_changed.emit(w)
	return w


func start_new_game(start_level: int = 0) -> void:
	total_relics = 0
	score = 0
	max_health = current_character.max_health if current_character != null else DEFAULT_MAX_HEALTH
	health = max_health
	torchlight = max_torchlight
	is_afflicted = false
	ammo = STARTING_AMMO
	flasks = max_flasks
	has_checkpoint = false
	checkpoint_position = Vector2.ZERO
	_reset_weapons()
	load_level(start_level, false)


func load_level(level_idx: int, keep_checkpoint: bool = false) -> void:
	if level_idx < 0 or level_idx >= LEVELS.size():
		level_idx = clampi(level_idx, 0, LEVELS.size() - 1)

	var target_scene: String = LEVELS[level_idx]["scene"]
	if not ResourceLoader.exists(target_scene):
		level_idx = 0
		target_scene = LEVELS[0]["scene"]

	current_level_index = level_idx
	if current_level_index > unlocked_level_index:
		unlocked_level_index = current_level_index

	level_relics = 0
	level_time = 0.0
	if not keep_checkpoint:
		has_checkpoint = false
		checkpoint_position = Vector2.ZERO
		ammo = maxi(ammo, STARTING_AMMO)
	else:
		ammo = maxi(ammo, 3)

	health = max_health
	torchlight = max_torchlight
	is_afflicted = false
	flasks = max_flasks
	_darkness_hurt_timer = 0.0
	_heartbeat_timer = 0.0
	is_player_dying = false

	Engine.time_scale = 1.0
	get_tree().paused = false
	is_in_level = true
	get_tree().change_scene_to_file(target_scene)

	var info: Dictionary = get_current_level_info()
	AudioManager.play_music(info["music"])
	level_changed.emit(info["index"], info["name"])
	health_changed.emit(health, max_health)
	torch_changed.emit(torchlight, max_torchlight)
	affliction_changed.emit(false)
	ammo_changed.emit(ammo, max_ammo)
	flasks_changed.emit(flasks, max_flasks)
	relics_changed.emit(total_relics)
	score_changed.emit(score)
	weapon_changed.emit(get_current_weapon())


func restart_current_level(from_checkpoint: bool = false) -> void:
	load_level(current_level_index, from_checkpoint and has_checkpoint)


func get_current_level_info() -> Dictionary:
	return LEVELS[clampi(current_level_index, 0, LEVELS.size() - 1)]


func has_next_level() -> bool:
	return current_level_index + 1 < LEVELS.size() and ResourceLoader.exists(LEVELS[current_level_index + 1]["scene"])


func next_level() -> void:
	if has_next_level():
		load_level(current_level_index + 1, false)
	else:
		go_to_victory()


func add_torchlight(amount: float) -> void:
	var was_afflicted: bool = is_afflicted
	torchlight = clampf(torchlight + amount, 0.0, max_torchlight)
	torch_changed.emit(torchlight, max_torchlight)
	var now_afflicted: bool = torchlight <= 26.0
	if now_afflicted != is_afflicted:
		is_afflicted = now_afflicted
		affliction_changed.emit(is_afflicted)
	if was_afflicted and not is_afflicted and _resolve_recovery_cooldown <= 0.0:
		_resolve_recovery_cooldown = 4.0
		resolve_steadied.emit()


func consume_ammo(amount: int = 1) -> bool:
	if ammo < amount:
		return false
	ammo -= amount
	ammo_changed.emit(ammo, max_ammo)
	return true


func add_ammo(amount: int) -> void:
	ammo = clampi(ammo + amount, 0, max_ammo)
	ammo_changed.emit(ammo, max_ammo)


func add_relic(amount: int = 1) -> void:
	level_relics += amount
	total_relics += amount
	add_torchlight(18.0)
	add_score(SCORE_PER_RELIC * amount)
	relics_changed.emit(total_relics)


func spend_relics(amount: int) -> bool:
	if amount <= 0 or total_relics < amount:
		return false
	total_relics -= amount
	relics_changed.emit(total_relics)
	return true


func add_coin(amount: int = 1) -> void:
	add_relic(amount)


func add_score(points: int) -> void:
	score = maxi(0, score + points)
	score_changed.emit(score)


func heal_player(amount: int = 1) -> void:
	health = clampi(health + amount, 0, max_health)
	health_changed.emit(health, max_health)


func use_flask() -> bool:
	if flasks <= 0 or health <= 0 or health >= max_health:
		return false
	flasks -= 1
	flasks_changed.emit(flasks, max_flasks)
	heal_player(1)
	return true


func damage_player(amount: int = 1) -> bool:
	if health <= 0 or is_player_dying:
		return false
	health = maxi(0, health - amount)
	health_changed.emit(health, max_health)
	if health <= 0:
		begin_player_death()
		return true
	return false


func set_checkpoint(world_pos: Vector2) -> void:
	has_checkpoint = true
	checkpoint_position = world_pos
	add_torchlight(40.0)
	if ammo < 4:
		add_ammo(4 - ammo)
	if flasks < max_flasks:
		flasks = max_flasks
		flasks_changed.emit(flasks, max_flasks)
	checkpoint_reached.emit(world_pos)


func show_inscription(title: String, text: String) -> void:
	inscription_shown.emit(title, text)


func hide_inscription() -> void:
	inscription_hidden.emit()


func set_interact_prompt(prompt_text: String) -> void:
	interact_prompt_changed.emit(prompt_text)


func notify_boss_started(boss_name: String, current_hp: int, max_hp: int) -> void:
	boss_started.emit(boss_name, current_hp, max_hp)


func notify_boss_health(current_hp: int, max_hp: int) -> void:
	boss_health_changed.emit(current_hp, max_hp)


func notify_boss_defeated() -> void:
	add_score(SCORE_PER_BOSS)
	boss_defeated.emit()


func complete_level() -> void:
	if not is_in_level:
		return
	is_in_level = false
	var info: Dictionary = get_current_level_info()
	var par_time: float = info.get("par_time", 120.0)
	var bonus: int = int(maxf(0.0, par_time - level_time)) * SCORE_TIME_BONUS_PER_SEC
	add_score(bonus)

	_last_clear_stats = {
		"level_index": info["index"],
		"level_name": info["name"],
		"relics": level_relics,
		"total_relics": total_relics,
		"time": level_time,
		"time_bonus": bonus,
		"score": score,
		"has_next": has_next_level(),
	}
	if current_level_index + 1 > unlocked_level_index and current_level_index + 1 < LEVELS.size():
		unlocked_level_index = current_level_index + 1

	level_completed.emit(_last_clear_stats)
	Engine.time_scale = 1.0
	get_tree().paused = false
	if has_next_level():
		AudioManager.stop_music()
		AudioManager.play_jingle("level_clear")
		get_tree().change_scene_to_file(LEVEL_CLEAR_SCENE)
	else:
		go_to_victory()


func begin_player_death() -> void:
	if is_player_dying:
		return
	is_player_dying = true
	is_in_level = false
	player_died.emit()


func finalize_game_over() -> void:
	is_in_level = false
	is_player_dying = false
	Engine.time_scale = 1.0
	get_tree().paused = false
	AudioManager.stop_music()
	AudioManager.play_jingle("game_over")
	get_tree().change_scene_to_file(GAME_OVER_SCENE)


func trigger_game_over() -> void:
	if not is_in_level and not is_player_dying:
		return
	begin_player_death()
	finalize_game_over()


func go_to_victory() -> void:
	is_in_level = false
	is_player_dying = false
	Engine.time_scale = 1.0
	get_tree().paused = false
	AudioManager.play_jingle("victory")
	AudioManager.play_music("victory")
	get_tree().change_scene_to_file(VICTORY_SCENE)


func go_to_title() -> void:
	is_in_level = false
	is_player_dying = false
	Engine.time_scale = 1.0
	get_tree().paused = false
	AudioManager.play_music("gothic_title")
	get_tree().change_scene_to_file(TITLE_SCENE)


func get_last_clear_stats() -> Dictionary:
	return _last_clear_stats


func format_time(seconds: float) -> String:
	var mins: int = int(seconds) / 60
	var secs: int = int(seconds) % 60
	return "%02d:%02d" % [mins, secs]


func spawn_hit_splatter(world_pos: Vector2, hit_dir: float, heavy: bool = false) -> void:
	var scene: Node = get_tree().current_scene
	if scene == null:
		return
	var burst := CPUParticles2D.new()
	burst.global_position = world_pos
	burst.z_index = 8
	burst.one_shot = true
	burst.explosiveness = 1.0
	burst.amount = 16 if heavy else 10
	burst.lifetime = 0.34 if heavy else 0.26
	var dir_x: float = 1.0 if is_zero_approx(hit_dir) else signf(hit_dir)
	burst.direction = Vector2(dir_x, -0.35).normalized()
	burst.spread = 48.0 if heavy else 38.0
	burst.gravity = Vector2(0.0, 440.0)
	burst.initial_velocity_min = 75.0
	burst.initial_velocity_max = 195.0 if heavy else 145.0
	burst.scale_amount_min = 3.0 if heavy else 2.0
	burst.scale_amount_max = 6.0 if heavy else 4.0
	var grad := Gradient.new()
	grad.colors = PackedColorArray([Color(0.54, 0.11, 0.14, 0.95), Color(0.06, 0.04, 0.05, 0.0)])
	burst.color_ramp = grad
	burst.finished.connect(burst.queue_free)
	scene.add_child(burst)
	burst.restart()
	burst.emitting = true
