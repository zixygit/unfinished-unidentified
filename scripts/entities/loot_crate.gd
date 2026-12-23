class_name LootCrate
extends StaticBody2D
## Iron-bound reliquary crate that shatters when shot, yielding Torch Oil, Ammo, Relics, or Weapons.

enum DropType { TORCH_OIL, AMMO, RELICS, HEART, WEAPON }

@export var max_health: int = 2
@export var drop_type: DropType = DropType.AMMO
@export var drop_count: int = 2
@export var weapon_drop: WeaponData

const OIL_SCENE: PackedScene = preload("res://scenes/entities/torch_oil.tscn")
const AMMO_SCENE: PackedScene = preload("res://scenes/entities/ammo_pouch.tscn")
const RELIC_SCENE: PackedScene = preload("res://scenes/entities/coin.tscn")
const HEART_SCENE: PackedScene = preload("res://scenes/entities/heart_pickup.tscn")
const WEAPON_PICKUP_SCENE: PackedScene = preload("res://scenes/entities/weapon_pickup.tscn")

var _health: int = 2
var _broken: bool = false

@onready var sprite := $Sprite2D as Sprite2D
@onready var break_particles := $BreakParticles as CPUParticles2D


func _ready() -> void:
	_health = max_health


func take_damage(amount: int = 1, _knockback_dir: float = 0.0) -> void:
	if _broken:
		return
	_health -= amount
	AudioManager.play_sfx("enemy_hit", 1.1)
	sprite.modulate = Color(1.8, 1.3, 0.9, 1.0)
	var tween := create_tween()
	tween.tween_property(sprite, ^"modulate", Color(0.68, 0.58, 0.5, 1.0), 0.12)
	if _health <= 0:
		_break_open()


func _break_open() -> void:
	_broken = true
	collision_layer = 0
	sprite.hide()
	break_particles.restart()
	break_particles.emitting = true
	AudioManager.play_sfx("enemy_destroy", 0.95)
	GameManager.add_score(100)
	_spawn_loot()
	var tween := create_tween()
	tween.tween_interval(0.5)
	tween.tween_callback(queue_free)


func _spawn_loot() -> void:
	var parent_node := get_parent()
	if parent_node == null:
		return
	match drop_type:
		DropType.TORCH_OIL:
			var oil := OIL_SCENE.instantiate() as Node2D
			oil.global_position = global_position + Vector2(0.0, -24.0)
			parent_node.call_deferred(&"add_child", oil)
		DropType.AMMO:
			var ammo := AMMO_SCENE.instantiate() as Node2D
			ammo.global_position = global_position + Vector2(0.0, -24.0)
			parent_node.call_deferred(&"add_child", ammo)
		DropType.RELICS:
			for i: int in range(drop_count):
				var relic := RELIC_SCENE.instantiate() as Node2D
				var offset_x: float = (float(i) - float(drop_count - 1) * 0.5) * 32.0
				relic.global_position = global_position + Vector2(offset_x, -26.0)
				parent_node.call_deferred(&"add_child", relic)
		DropType.HEART:
			var heart := HEART_SCENE.instantiate() as Node2D
			heart.global_position = global_position + Vector2(0.0, -26.0)
			parent_node.call_deferred(&"add_child", heart)
		DropType.WEAPON:
			var wp := WEAPON_PICKUP_SCENE.instantiate() as WeaponPickup
			wp.weapon = weapon_drop
			wp.global_position = global_position + Vector2(0.0, -28.0)
			parent_node.call_deferred(&"add_child", wp)
