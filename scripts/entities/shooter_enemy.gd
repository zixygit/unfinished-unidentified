class_name ShooterEnemy
extends CharacterBody2D
## Blood Acolyte: chants with a crimson glow before firing deflectable occult bolts.

const PROJECTILE_SCENE: PackedScene = preload("res://scenes/entities/enemy_projectile.tscn")

@export var max_health: int = 3
@export var fire_interval: float = 2.2
@export var detection_range: float = 490.0
@export var projectile_speed: float = 340.0
@export var wizard_mode: bool = false
@export var biome_folder: String = "church"
@export var blink_range: float = 125.0
@export var sprite_faces_left: bool = false

var _health: int = 3
var _timer: float = 1.0
var _blink_cooldown: float = 0.0
var _dead: bool = false
var _telegraphing: bool = false
var _base_modulate: Color = Color(0.86, 0.72, 0.65, 1.0)

@onready var animated_sprite := $AnimatedSprite2D as AnimatedSprite2D
@onready var ritual_glow := $RitualGlow as PointLight2D
@onready var muzzle := $Muzzle as Marker2D
@onready var death_particles := $DeathParticles as CPUParticles2D


func _ready() -> void:
	_health = max_health
	add_to_group(&"enemies")
	animated_sprite.play(&"idle")
	if _is_hires_sprite():
		_base_modulate = Color.WHITE
		animated_sprite.modulate = _base_modulate
		animated_sprite.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
		sprite_faces_left = true
	else:
		_base_modulate = animated_sprite.modulate
		var keywords: Array = ["wizard", "mage", "skeleton"] if wizard_mode else ["acolyte", "wizard"]
		AssetBridge.try_apply_enemy_sprite(biome_folder, keywords, animated_sprite, 54.0, &"idle")
	ritual_glow.energy = 0.55


func _is_hires_sprite() -> bool:
	var frames := animated_sprite.sprite_frames
	if frames == null or not frames.has_animation(&"idle") or frames.get_frame_count(&"idle") <= 0:
		return false
	var tex := frames.get_frame_texture(&"idle", 0)
	return tex != null and tex.get_height() >= 128


func _physics_process(delta: float) -> void:
	if _dead:
		return
	if _blink_cooldown > 0.0:
		_blink_cooldown = maxf(0.0, _blink_cooldown - delta)
	if not is_on_floor():
		velocity.y += get_gravity().y * delta
		move_and_slide()

	if _telegraphing:
		return

	var target: Player = _find_player()
	if target == null:
		return
	animated_sprite.flip_h = (target.global_position.x > global_position.x) if sprite_faces_left else (target.global_position.x < global_position.x)
	var dist: float = global_position.distance_to(target.global_position)
	if wizard_mode and dist <= blink_range and _blink_cooldown <= 0.0 and is_on_floor():
		if _try_blink_away(target):
			return
	if dist <= detection_range:
		_timer -= delta
		if _timer <= 0.0:
			_timer = fire_interval
			_telegraph_and_shoot(target)


func _try_blink_away(target: Player) -> bool:
	var away_dir: float = signf(global_position.x - target.global_position.x)
	if is_zero_approx(away_dir):
		away_dir = 1.0
	var space := get_world_2d().direct_space_state
	for d: float in [away_dir, -away_dir]:
		var candidate := global_position + Vector2(d * 170.0, 0.0)
		var query := PhysicsRayQueryParameters2D.create(candidate + Vector2(0.0, -32.0), candidate + Vector2(0.0, 48.0), 24)
		var hit: Dictionary = space.intersect_ray(query)
		if not hit.is_empty():
			_blink_cooldown = 3.6
			global_position = hit["position"]
			ritual_glow.energy = 2.0
			AudioManager.play_sfx("dodge", 1.3, -4.0)
			GameManager.spawn_floating_text(global_position + Vector2(0.0, -52.0), "BLINK", Color(0.86, 0.45, 0.92, 1.0))
			return true
	return false


func _telegraph_and_shoot(target: Player) -> void:
	_telegraphing = true
	ritual_glow.energy = 1.85
	animated_sprite.modulate = Color(1.85, 0.55, 0.48, 1.0)
	var tween := create_tween()
	tween.tween_interval(0.36)
	tween.tween_callback(func() -> void:
		if _dead or not is_inside_tree():
			return
		_fire_bolt_at(target)
		if wizard_mode:
			var second := create_tween()
			second.tween_interval(0.18)
			second.tween_callback(func() -> void:
				if _dead or not is_inside_tree():
					return
				_fire_bolt_at(target)
				_finish_cast()
			)
		else:
			_finish_cast()
	)


func _fire_bolt_at(target: Player) -> void:
	if not is_instance_valid(target):
		return
	var dir: Vector2 = (target.global_position + Vector2(0.0, -24.0) - muzzle.global_position).normalized()
	var proj := PROJECTILE_SCENE.instantiate() as EnemyProjectile
	proj.global_position = muzzle.global_position
	proj.launch(dir * projectile_speed)
	get_tree().current_scene.add_child(proj)
	AudioManager.play_sfx("shoot", 0.68, -4.0)


func _finish_cast() -> void:
	ritual_glow.energy = 0.55
	animated_sprite.modulate = _base_modulate
	_telegraphing = false


func _find_player() -> Player:
	var players: Array[Node] = get_tree().get_nodes_in_group(&"player")
	if players.is_empty():
		return null
	return players[0] as Player


func take_damage(amount: int = 1, _knockback_dir: float = 0.0, _is_melee: bool = false) -> void:
	if _dead:
		return
	_health -= amount
	AudioManager.play_sfx("enemy_hit", 0.9)
	animated_sprite.modulate = Color(2.2, 0.45, 0.4, 1.0)
	var tween := create_tween()
	tween.tween_property(animated_sprite, ^"modulate", _base_modulate, 0.16)
	if _health <= 0:
		destroy()


func stomp() -> void:
	take_damage(1, 0.0, false)


func destroy() -> void:
	if _dead:
		return
	_dead = true
	collision_layer = 0
	collision_mask = 0
	ritual_glow.enabled = false
	GameManager.add_score(GameManager.SCORE_PER_ENEMY + 100)
	AudioManager.play_sfx("enemy_destroy", 0.88)
	death_particles.restart()
	death_particles.emitting = true
	var tween := create_tween()
	tween.tween_property(animated_sprite, ^"modulate:a", 0.0, 0.42)
	tween.tween_callback(queue_free)


func is_dead() -> bool:
	return _dead
