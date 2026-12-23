class_name BossWarden
extends CharacterBody2D
## Level 3 multi-phase boss encounter: The Penitent Warden.
## Traps the player behind an iron portcullis until defeated; unleashes leaps, crimson volleys, and iron charges.

signal started
signal defeated

const PROJECTILE_SCENE: PackedScene = preload("res://scenes/entities/enemy_projectile.tscn")

enum BossState { DORMANT, IDLE, TELEGRAPH, LEAP, DASH, RECOVER, DEAD }

@export var boss_name: String = "The Penitent Warden"
@export var max_health: int = 24
@export var activation_distance: float = 500.0
@export var arena_left_x: float = 1880.0
@export var arena_right_x: float = 2780.0

var _health: int = 24
var _state: BossState = BossState.DORMANT
var _state_timer: float = 0.0
var _attack_cycle: int = 0
var _facing: float = -1.0
var _activated: bool = false

@onready var animated_sprite := $AnimatedSprite2D as AnimatedSprite2D
@onready var dread_aura := $DreadAura as PointLight2D
@onready var muzzle := $Muzzle as Marker2D
@onready var death_particles := $DeathParticles as CPUParticles2D


func _ready() -> void:
	_health = max_health
	add_to_group(&"enemies")
	animated_sprite.play(&"idle")


func _physics_process(delta: float) -> void:
	if _state == BossState.DEAD:
		return

	var player: Player = _find_player()
	if not _activated:
		if player != null and global_position.distance_to(player.global_position) <= activation_distance:
			_activate()
		return

	if not is_on_floor():
		velocity.y += get_gravity().y * delta

	_state_timer -= delta
	var enraged: bool = _health <= max_health / 2

	match _state:
		BossState.IDLE:
			velocity.x = move_toward(velocity.x, 0.0, 900.0 * delta)
			if player != null:
				_facing = signf(player.global_position.x - global_position.x)
				if is_zero_approx(_facing):
					_facing = -1.0
				animated_sprite.flip_h = _facing < 0.0
			if _state_timer <= 0.0:
				_begin_next_attack(enraged)
		BossState.TELEGRAPH:
			velocity.x = move_toward(velocity.x, 0.0, 1200.0 * delta)
		BossState.LEAP:
			if is_on_floor() and _state_timer < 0.7:
				if player != null:
					player.add_camera_shake(7.0)
				AudioManager.play_sfx("land_hard", 0.78)
				if enraged:
					_fire_fan(5, 300.0)
				_enter_recover(0.65 if enraged else 0.95)
		BossState.DASH:
			if is_on_wall() or global_position.x <= arena_left_x or global_position.x >= arena_right_x or _state_timer <= 0.0:
				velocity.x = 0.0
				_enter_recover(0.7 if enraged else 1.05)
		BossState.RECOVER:
			velocity.x = move_toward(velocity.x, 0.0, 900.0 * delta)
			if _state_timer <= 0.0:
				_state = BossState.IDLE
				_state_timer = 0.35 if enraged else 0.65

	move_and_slide()
	global_position.x = clampf(global_position.x, arena_left_x, arena_right_x)


func _activate() -> void:
	_activated = true
	_state = BossState.IDLE
	_state_timer = 0.9
	AudioManager.play_music("boss")
	started.emit()
	GameManager.notify_boss_started(boss_name, _health, max_health)


func _begin_next_attack(enraged: bool) -> void:
	_attack_cycle = (_attack_cycle + 1) % 3
	match _attack_cycle:
		0:
			_state = BossState.TELEGRAPH
			animated_sprite.modulate = Color(1.9, 0.85, 0.4, 1.0)
			var tween := create_tween()
			tween.tween_interval(0.34 if enraged else 0.48)
			tween.tween_callback(func() -> void:
				if _state == BossState.DEAD:
					return
				animated_sprite.modulate = Color(0.92, 0.78, 0.72, 1.0)
				_state = BossState.LEAP
				_state_timer = 0.9
				velocity = Vector2(_facing * (350.0 if enraged else 285.0), -650.0)
				AudioManager.play_sfx("jump", 0.65)
			)
		1:
			_state = BossState.TELEGRAPH
			animated_sprite.modulate = Color(1.8, 0.35, 0.35, 1.0)
			dread_aura.energy = 2.1
			var tween := create_tween()
			tween.tween_interval(0.32 if enraged else 0.45)
			tween.tween_callback(func() -> void:
				if _state == BossState.DEAD:
					return
				animated_sprite.modulate = Color(0.92, 0.78, 0.72, 1.0)
				dread_aura.energy = 1.25
				_fire_fan(5 if enraged else 3, 330.0)
				AudioManager.play_sfx("shoot", 0.62)
				_enter_recover(0.6 if enraged else 0.9)
			)
		2:
			_state = BossState.TELEGRAPH
			animated_sprite.modulate = Color(2.1, 0.4, 0.3, 1.0)
			var tween := create_tween()
			tween.tween_interval(0.38 if enraged else 0.52)
			tween.tween_callback(func() -> void:
				if _state == BossState.DEAD:
					return
				animated_sprite.modulate = Color(0.92, 0.78, 0.72, 1.0)
				_state = BossState.DASH
				_state_timer = 0.65
				velocity.x = _facing * (490.0 if enraged else 390.0)
				AudioManager.play_sfx("dodge", 0.68)
			)


func _fire_fan(count: int, speed: float) -> void:
	for i: int in range(count):
		var t: float = float(i) / float(maxi(1, count - 1)) - 0.5
		var base_angle: float = PI if _facing < 0.0 else 0.0
		var angle: float = base_angle + t * deg_to_rad(68.0) - deg_to_rad(18.0) * _facing
		var proj := PROJECTILE_SCENE.instantiate() as EnemyProjectile
		proj.global_position = muzzle.global_position
		proj.launch(Vector2.RIGHT.rotated(angle) * speed)
		get_tree().current_scene.add_child(proj)


func _enter_recover(duration: float) -> void:
	_state = BossState.RECOVER
	_state_timer = duration
	animated_sprite.play(&"idle")


func _find_player() -> Player:
	var players: Array[Node] = get_tree().get_nodes_in_group(&"player")
	if players.is_empty():
		return null
	return players[0] as Player


func take_damage(amount: int = 1, _knockback_dir: float = 0.0, _is_melee: bool = false) -> void:
	if _state == BossState.DEAD:
		return
	if not _activated:
		_activate()
	_health = maxi(0, _health - amount)
	GameManager.notify_boss_health(_health, max_health)
	AudioManager.play_sfx("boss_hit", randf_range(0.92, 1.08))
	animated_sprite.modulate = Color(2.4, 0.45, 0.4, 1.0)
	var tween := create_tween()
	tween.tween_property(animated_sprite, ^"modulate", Color(0.92, 0.78, 0.72, 1.0), 0.14)
	if _health <= 0:
		destroy()


func stomp() -> void:
	take_damage(1, 0.0, false)


func destroy() -> void:
	if _state == BossState.DEAD:
		return
	_state = BossState.DEAD
	collision_layer = 0
	collision_mask = 0
	velocity = Vector2.ZERO
	dread_aura.enabled = false
	AudioManager.play_sfx("boss_defeat")
	GameManager.notify_boss_defeated()
	defeated.emit()

	var player: Player = _find_player()
	if player != null:
		player.add_camera_shake(15.0)
		player.trigger_brief_hitstop(0.08)

	death_particles.restart()
	death_particles.emitting = true
	var tween := create_tween()
	tween.tween_property(animated_sprite, ^"modulate:a", 0.0, 0.9)
	tween.tween_callback(queue_free)


func is_dead() -> bool:
	return _state == BossState.DEAD
