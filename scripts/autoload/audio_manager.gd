extends Node
## Manages atmospheric music, jingles, SFX pool, and separate Music/SFX mute & volume controls.

const MUSIC_TRACKS: Dictionary = {
	"title": "res://assets/audio/music/gothic_title.ogg",
	"gothic_title": "res://assets/audio/music/gothic_title.ogg",
	"gothic_ruins": "res://assets/audio/music/gothic_ruins.ogg",
	"gothic_crypt": "res://assets/audio/music/gothic_crypt.ogg",
	"gothic_chapel": "res://assets/audio/music/gothic_chapel.ogg",
	"boss": "res://assets/audio/music/level_03_boss.ogg",
	"victory": "res://assets/audio/music/victory_theme.ogg",
}

const JINGLES: Dictionary = {
	"level_clear": "res://assets/audio/jingles/level_clear.ogg",
	"game_over": "res://assets/audio/jingles/game_over.ogg",
	"victory": "res://assets/audio/jingles/victory.ogg",
}

const SFX_CLIPS: Dictionary = {
	"jump": "res://assets/audio/sfx/stone_step.ogg",
	"dodge": "res://assets/audio/sfx/oil_refill.ogg",
	"stone_step": "res://assets/audio/sfx/stone_step.ogg",
	"land_soft": "res://assets/audio/sfx/stone_step.ogg",
	"land_hard": "res://assets/audio/sfx/heavy_land.ogg",
	"flintlock": "res://assets/audio/sfx/flintlock.ogg",
	"flintlock_dry": "res://assets/audio/sfx/flintlock_dry.ogg",
	"shoot": "res://assets/audio/sfx/flintlock.ogg",
	"oil_refill": "res://assets/audio/sfx/oil_refill.ogg",
	"coin": "res://assets/audio/sfx/shrine_light.ogg",
	"powerup": "res://assets/audio/sfx/oil_refill.ogg",
	"checkpoint": "res://assets/audio/sfx/shrine_light.ogg",
	"iron_gate": "res://assets/audio/sfx/iron_gate.ogg",
	"hurt": "res://assets/audio/sfx/whisper_hit.ogg",
	"enemy_hit": "res://assets/audio/sfx/whisper_hit.ogg",
	"enemy_destroy": "res://assets/audio/sfx/crate_break.ogg",
	"boss_hit": "res://assets/audio/sfx/boss_hit.ogg",
	"boss_defeat": "res://assets/audio/sfx/boss_defeat.ogg",
	"heartbeat": "res://assets/audio/sfx/heartbeat.ogg",
	"ui_click": "res://assets/audio/sfx/ui_click.ogg",
	"ui_confirm": "res://assets/audio/sfx/shrine_light.ogg",
	"ui_back": "res://assets/audio/sfx/ui_back.ogg",
	"ui_pause": "res://assets/audio/sfx/ui_pause.ogg",
}

@onready var _music_player := $MusicPlayer as AudioStreamPlayer
@onready var _jingle_player := $JinglePlayer as AudioStreamPlayer
@onready var _sfx_container := $SfxPool as Node

var _sfx_pool: Array[AudioStreamPlayer] = []
var _sfx_cache: Dictionary = {}
var _current_music_id: String = ""

var music_enabled: bool = true
var sfx_enabled: bool = true
var music_volume: float = 0.85
var sfx_volume: float = 0.95


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	for child: Node in _sfx_container.get_children():
		if child is AudioStreamPlayer:
			_sfx_pool.append(child as AudioStreamPlayer)
	_music_player.finished.connect(_on_music_finished)
	_apply_bus_states()


func play_music(track_id: String) -> void:
	if track_id == _current_music_id and _music_player.playing:
		return
	var path: String = MUSIC_TRACKS.get(track_id, "")
	if path.is_empty() or not ResourceLoader.exists(path):
		return
	var stream := load(path) as AudioStream
	if stream == null:
		return
	_ensure_stream_loops(stream)
	_current_music_id = track_id
	_music_player.stream = stream
	_music_player.play()


func stop_music() -> void:
	_current_music_id = ""
	_music_player.stop()


func play_jingle(jingle_id: String) -> void:
	var path: String = JINGLES.get(jingle_id, "")
	if path.is_empty() or not ResourceLoader.exists(path):
		return
	var stream := load(path) as AudioStream
	if stream == null:
		return
	_jingle_player.stream = stream
	_jingle_player.play()


func play_sfx(sfx_id: String, pitch_scale: float = 1.0, volume_db: float = 0.0) -> void:
	if not sfx_enabled or _sfx_pool.is_empty():
		return
	var path: String = AssetBridge.get_audio_override(sfx_id)
	if path.is_empty():
		path = SFX_CLIPS.get(sfx_id, "")
	if path.is_empty() or not ResourceLoader.exists(path):
		return
	var stream := _sfx_cache.get(path) as AudioStream
	if stream == null:
		stream = load(path) as AudioStream
		if stream == null:
			return
		_sfx_cache[path] = stream

	var player: AudioStreamPlayer = _get_free_sfx_player()
	player.stream = stream
	player.pitch_scale = pitch_scale
	player.volume_db = volume_db
	player.play()


func set_music_enabled(enabled: bool) -> void:
	music_enabled = enabled
	_apply_bus_states()


func set_sfx_enabled(enabled: bool) -> void:
	sfx_enabled = enabled
	_apply_bus_states()


func set_music_volume(linear: float) -> void:
	music_volume = clampf(linear, 0.0, 1.0)
	music_enabled = music_volume > 0.01
	_apply_bus_states()


func set_sfx_volume(linear: float) -> void:
	sfx_volume = clampf(linear, 0.0, 1.0)
	sfx_enabled = sfx_volume > 0.01
	_apply_bus_states()


func toggle_music() -> bool:
	set_music_enabled(not music_enabled)
	return music_enabled


func toggle_sfx() -> bool:
	set_sfx_enabled(not sfx_enabled)
	return sfx_enabled


func _apply_bus_states() -> void:
	var music_idx: int = AudioServer.get_bus_index(&"Music")
	if music_idx >= 0:
		AudioServer.set_bus_mute(music_idx, not music_enabled)
		AudioServer.set_bus_volume_db(music_idx, linear_to_db(maxf(0.001, music_volume)) - 3.0)
	var sfx_idx: int = AudioServer.get_bus_index(&"SFX")
	if sfx_idx >= 0:
		AudioServer.set_bus_mute(sfx_idx, not sfx_enabled)
		AudioServer.set_bus_volume_db(sfx_idx, linear_to_db(maxf(0.001, sfx_volume)))


func _get_free_sfx_player() -> AudioStreamPlayer:
	for player: AudioStreamPlayer in _sfx_pool:
		if not player.playing:
			return player
	return _sfx_pool[0]


func _ensure_stream_loops(stream: AudioStream) -> void:
	if stream is AudioStreamOggVorbis:
		(stream as AudioStreamOggVorbis).loop = true


func _on_music_finished() -> void:
	if not _current_music_id.is_empty() and _music_player.stream != null:
		_music_player.play()
