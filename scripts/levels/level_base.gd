class_name LevelBase
extends Node2D
## Base script for gothic levels: configures camera bounds and initializes survival state if run directly via F6.

@export var level_index: int = 0
@export var camera_limit_left: int = -64
@export var camera_limit_top: int = -220
@export var camera_limit_right: int = 2944
@export var camera_limit_bottom: int = 720


func _ready() -> void:
	if not GameManager.is_in_level:
		GameManager.current_level_index = level_index
		GameManager.is_in_level = true
		GameManager.health = GameManager.max_health
		GameManager.torchlight = GameManager.max_torchlight
		GameManager.ammo = GameManager.STARTING_AMMO
		var info: Dictionary = GameManager.get_current_level_info()
		AudioManager.play_music(info["music"])
		GameManager.level_changed.emit(info["index"], info["name"])
		GameManager.health_changed.emit(GameManager.health, GameManager.max_health)
		GameManager.torch_changed.emit(GameManager.torchlight, GameManager.max_torchlight)
		GameManager.ammo_changed.emit(GameManager.ammo, GameManager.max_ammo)
		GameManager.relics_changed.emit(GameManager.total_relics)
		GameManager.weapon_changed.emit(GameManager.get_current_weapon())

	var player := get_node_or_null(^"Player") as Player
	if player != null:
		player.set_camera_limits(camera_limit_left, camera_limit_top, camera_limit_right, camera_limit_bottom)

	var parallax := get_node_or_null(^"ParallaxBackground") as ParallaxBackground
	if parallax != null:
		AssetBridge.try_apply_biome_background(level_index, parallax)
