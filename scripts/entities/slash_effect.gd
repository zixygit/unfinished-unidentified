class_name SlashEffect
extends Area2D
## Sweeping iron cleaver arc: damages enemies, siphons torchlight on flesh hits,
## shatters crates/braziers, flips levers, and deflects enemy occult bolts.

var _facing: float = 1.0
var _damage: int = 1
var _hit_ids: Array[int] = []
var _owner_player: Player

@onready var sprite := $AnimatedSprite2D as AnimatedSprite2D


func configure(facing: float, damage: int, owner_player: Player) -> void:
	_facing = facing
	_damage = damage
	_owner_player = owner_player


func _ready() -> void:
	body_entered.connect(_on_body_entered)
	area_entered.connect(_on_area_entered)
	sprite.play(&"slash")
	var tween := create_tween()
	tween.tween_property(sprite, ^"modulate:a", 0.0, 0.18).set_delay(0.06)
	tween.tween_callback(queue_free)


func _on_body_entered(body: Node2D) -> void:
	var id: int = body.get_instance_id()
	if id in _hit_ids:
		return
	_hit_ids.append(id)

	if body.is_in_group(&"enemies") and body.has_method(&"take_damage"):
		var blocked: bool = false
		if body.has_method(&"is_blocking_from") and body.is_blocking_from(global_position):
			blocked = true
		body.take_damage(_damage, _facing, true)
		if blocked:
			GameManager.spawn_floating_text(body.global_position + Vector2(0.0, -48.0), "CLANG!", Color(0.85, 0.8, 0.72, 1.0))
			if _owner_player != null:
				_owner_player.add_camera_shake(3.0)
		else:
			var flame_gain: float = 10.0 if _damage >= 2 else 6.0
			GameManager.add_torchlight(flame_gain)
			var label_text: String = "CLEAVE -%d" % _damage if _damage >= 2 else "+6% FLAME"
			var label_color: Color = Color(1.0, 0.56, 0.28, 1.0) if _damage >= 2 else Color(0.96, 0.74, 0.34, 1.0)
			GameManager.spawn_floating_text(body.global_position + Vector2(0.0, -48.0), label_text, label_color)
			if _owner_player != null:
				_owner_player.add_camera_shake(7.0 if _damage >= 2 else 4.0)
	elif body.has_method(&"take_damage"):
		body.take_damage(_damage, _facing)


func _on_area_entered(area: Area2D) -> void:
	var id: int = area.get_instance_id()
	if id in _hit_ids:
		return
	_hit_ids.append(id)

	if area is EnemyProjectile:
		var proj := area as EnemyProjectile
		if not proj.is_deflected():
			proj.deflect(Vector2(_facing * 560.0, -25.0))
			AudioManager.play_sfx("shrine_light", 1.45)
			GameManager.add_torchlight(8.0)
			GameManager.add_score(100)
			GameManager.spawn_floating_text(proj.global_position + Vector2(0.0, -24.0), "DEFLECT!", Color(0.95, 0.88, 0.45, 1.0))
			if _owner_player != null:
				_owner_player.add_camera_shake(6.0)
				_owner_player.trigger_brief_hitstop(0.045)
	elif area.has_method(&"ignite"):
		area.ignite()
	elif area.has_method(&"activate_lever"):
		area.activate_lever()
