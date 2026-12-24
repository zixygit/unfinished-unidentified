class_name BossWarden
extends CharacterBody2D
## Level 3 multi-phase boss encounter: The Undead Executioner.
## Traps the player behind the Abyssal Portcullis until felled; unleashes Execution Leaps,
## Summoned Bound Spirits, Phantom Guillotine Charges, and Phase 2 Reaper Barrages.

signal started
signal defeated

const PROJECTILE_SCENE: PackedScene = preload("res://scenes/entities/enemy_projectile.tscn")
const WISP_SCENE: PackedScene = preload("res://scenes/entities/swamp_ghost.tscn")

enum BossState { DORMANT, IDLE, TELEGRAPH, LEAP, DASH, RECOVER, DEAD }

@export var boss_name: String = "The Iron Executioner"
@export var max_health: int = 28
@export var activation_distance: float = 500.0
@export var arena_left_x: float = 1880.0
@export var arena_right_x: float = 2780.0
@export var sprite_faces_left: bool = false

var _health: int = 28
var _state: BossState = BossState.DORMANT
var _state_timer: float = 0.0
var _attack_cycle: int = 0
var _facing: float = -1.0
var _activated: bool = false
var _enraged_announced: bool = false
var _base_modulate: Color = Color(1.0, 1.0, 1.0, 1.0)
var _base_scale: Vector2 = Vector2.ONE
var _loom_time: float = 0.0
var _summons: Array[Node] = []

@onready var animated_sprite := $AnimatedSprite2D as AnimatedSprite2D
@onready var dread_aura := $DreadAura as PointLight2D
@onready var muzzle := $Muzzle as Marker2D
@onready var death_particles := $DeathParticles as CPUParticles2D


func _ready() -> void:
	_health = max_health
	add_to_group(&"enemies")
	animated_sprite.play(&"idle")
	var using_hires: bool = _is_hires_boss()
	if not using_hires:
		_base_modulate = animated_sprite.modulate
		if AssetBridge.try_apply_executioner_boss(animated_sprite):
			_base_modulate = Color(1.0, 1.0, 1.0, 1.0)
			sprite_faces_left = false
	else:
		_base_modulate = Color.WHITE
	animated_sprite.modulate = _base_modulate
	_base_scale = animated_sprite.scale


func _is_hires_boss() -> bool:
	var frames := animated_sprite.sprite_frames
	if frames == null or not frames.has_animation(&"idle") or frames.get_frame_count(&"idle") <= 0:
		return false
	var tex := frames.get_frame_texture(&"idle", 0)
	return tex != null and tex.get_height() >= 128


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
	_loom_time += delta
	var enraged: bool = _health <= max_health / 2

	match _state:
		BossState.IDLE:
			velocity.x = move_toward(velocity.x, 0.0, 900.0 * delta)
			animated_sprite.scale = _base_scale * Vector2(1.0, 1.0 + sin(_loom_time * (5.2 if enraged else 3.0)) * 0.024)
			if player != null:
				_facing = signf(player.global_position.x - global_position.x)
				if is_zero_approx(_facing):
					_facing = -1.0
				animated_sprite.flip_h = (_facing > 0.0) if sprite_faces_left else (_facing < 0.0)
			if _state_timer <= 0.0:
				_begin_next_attack(enraged)
		BossState.TELEGRAPH:
			velocity.x = move_toward(velocity.x, 0.0, 1200.0 * delta)
		BossState.LEAP:
			if is_on_floor() and _state_timer < 0.7:
				if player != null:
					player.add_camera_shake(8.0)
				AudioManager.play_sfx("land_hard", 0.74)
				_fire_floor_shockwave()
				if enraged:
					_fire_fan(5, 310.0)
				_enter_recover(0.65 if enraged else 0.95)
		BossState.DASH:
			if is_on_wall() or global_position.x <= arena_left_x or global_position.x >= arena_right_x or _state_timer <= 0.0:
				velocity.x = 0.0
				animated_sprite.modulate = _base_modulate
				_enter_recover(0.7 if enraged else 1.0)
		BossState.RECOVER:
			velocity.x = move_toward(velocity.x, 0.0, 900.0 * delta)
			animated_sprite.scale = _base_scale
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
	GameManager.spawn_floating_text(global_position + Vector2(0.0, -108.0), "\"NONE PASS THE CHANCEL... NOT EVEN BROTHER...\"", Color(0.92, 0.34, 0.28, 1.0))


func _begin_next_attack(enraged: bool) -> void:
	var pattern_count: int = 4 if enraged else 3
	_attack_cycle = (_attack_cycle + 1) % pattern_count
	match _attack_cycle:
		0:
			_state = BossState.TELEGRAPH
			animated_sprite.modulate = Color(1.9, 0.85, 0.4, 1.0)
			if animated_sprite.sprite_frames != null and animated_sprite.sprite_frames.has_animation(&"attack"):
				animated_sprite.play(&"attack")
			var tween := create_tween()
			tween.tween_interval(0.32 if enraged else 0.46)
			tween.tween_callback(func() -> void:
				if _state == BossState.DEAD:
					return
				animated_sprite.modulate = _base_modulate
				_state = BossState.LEAP
				_state_timer = 0.9
				velocity = Vector2(_facing * (365.0 if enraged else 295.0), -660.0)
				AudioManager.play_sfx("jump", 0.65)
			)
		1:
			_state = BossState.TELEGRAPH
			animated_sprite.modulate = Color(1.65, 0.45, 0.85, 1.0)
			dread_aura.energy = 2.2
			if animated_sprite.sprite_frames != null and animated_sprite.sprite_frames.has_animation(&"summon"):
				animated_sprite.play(&"summon")
			var tween := create_tween()
			tween.tween_interval(0.34 if enraged else 0.46)
			tween.tween_callback(func() -> void:
				if _state == BossState.DEAD:
					return
				animated_sprite.modulate = _base_modulate
				dread_aura.energy = 1.9 if _enraged_announced else 1.25
				_summon_bound_spirits(2 if enraged else 1)
				_fire_fan(5 if enraged else 3, 320.0)
				AudioManager.play_sfx("shoot", 0.62)
				_enter_recover(0.65 if enraged else 0.95)
			)
		2:
			_state = BossState.TELEGRAPH
			animated_sprite.modulate = Color(2.1, 0.4, 0.3, 1.0)
			var tween := create_tween()
			tween.tween_interval(0.36 if enraged else 0.50)
			tween.tween_callback(func() -> void:
				if _state == BossState.DEAD:
					return
				animated_sprite.modulate = Color(_base_modulate.r, _base_modulate.g, _base_modulate.b, 0.28)
				if animated_sprite.sprite_frames != null and animated_sprite.sprite_frames.has_animation(&"attack"):
					animated_sprite.play(&"attack")
				_state = BossState.DASH
				_state_timer = 0.65
				velocity.x = _facing * (510.0 if enraged else 410.0)
				AudioManager.play_sfx("dodge", 0.66)
			)
		3:
			_state = BossState.TELEGRAPH
			animated_sprite.modulate = Color(2.0, 0.3, 0.3, 1.0)
			if animated_sprite.sprite_frames != null and animated_sprite.sprite_frames.has_animation(&"attack"):
				animated_sprite.play(&"attack")
			dread_aura.energy = 2.3
			var tween := create_tween()
			tween.tween_interval(0.3)
			tween.tween_callback(func() -> void:
				if _state == BossState.DEAD:
					return
				_fire_fan(4, 340.0)
				AudioManager.play_sfx("shoot", 0.72)
				var second := create_tween()
				second.tween_interval(0.26)
				second.tween_callback(func() -> void:
					if _state == BossState.DEAD:
						return
					animated_sprite.modulate = _base_modulate
					dread_aura.energy = 1.9 if _enraged_announced else 1.25
					_fire_fan(5, 340.0)
					AudioManager.play_sfx("shoot", 0.58)
					_enter_recover(0.85)
				)
			)


func _summon_bound_spirits(requested: int) -> void:
	_prune_dead_summons()
	var can_spawn: int = maxi(0, 2 - _summons.size())
	var spawn_count: int = mini(requested, can_spawn)
	for i: int in range(spawn_count):
		var wisp := WISP_SCENE.instantiate() as SwampGhost
		var side: float = -1.0 if (i % 2 == 0) else 1.0
		wisp.global_position = Vector2(clampf(global_position.x + side * 120.0, arena_left_x + 40.0, arena_right_x - 40.0), global_position.y - 110.0)
		wisp.max_health = 1
		get_tree().current_scene.add_child(wisp)
		_summons.append(wisp)


func _prune_dead_summons() -> void:
	var alive: Array[Node] = []
	for s: Node in _summons:
		if is_instance_valid(s) and (not s.has_method(&"is_dead") or not s.is_dead()):
			alive.append(s)
	_summons = alive


func _fire_floor_shockwave() -> void:
	for dir: float in [-1.0, 1.0]:
		var proj := PROJECTILE_SCENE.instantiate() as EnemyProjectile
		proj.global_position = Vector2(global_position.x + dir * 24.0, global_position.y - 18.0)
		proj.launch(Vector2(dir * 300.0, 0.0))
		get_tree().current_scene.add_child(proj)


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
	if animated_sprite.sprite_frames != null and animated_sprite.sprite_frames.has_animation(&"idle"):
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
	if not _enraged_announced and _health > 0 and _health <= max_health / 2:
		_enraged_announced = true
		dread_aura.color = Color(0.95, 0.22, 0.18, 1.0)
		dread_aura.energy = 1.9
		AudioManager.play_sfx("checkpoint", 0.56)
		var p: Player = _find_player()
		if p != null:
			p.add_camera_shake(10.0)
			p.trigger_brief_hitstop(0.055)
		GameManager.spawn_floating_text(global_position + Vector2(0.0, -108.0), "\"THE MASK WEEPS... CUT ME FREE!\"", Color(1.0, 0.56, 0.32, 1.0))
	AudioManager.play_sfx("boss_hit", randf_range(0.92, 1.08))
	animated_sprite.modulate = Color(2.4, 0.45, 0.4, 1.0)
	if _health > 0:
		_play_3d_animation("Hit")
	var tween := create_tween()
	tween.tween_property(animated_sprite, ^"modulate", _base_modulate, 0.14)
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
	GameManager.spawn_floating_text(global_position + Vector2(0.0, -108.0), "\"LET THE BLACK SUN... SET...\"", Color(0.96, 0.84, 0.54, 1.0))
	GameManager.notify_boss_defeated()
	defeated.emit()

	for s: Node in _summons:
		if is_instance_valid(s) and s.has_method(&"destroy"):
			s.destroy()
	_summons.clear()

	var player: Player = _find_player()
	if player != null:
		player.add_camera_shake(15.0)
		player.trigger_brief_hitstop(0.08)

	if animated_sprite.sprite_frames != null and animated_sprite.sprite_frames.has_animation(&"death"):
		animated_sprite.play(&"death")
	_play_3d_animation("Death")
	death_particles.restart()
	death_particles.emitting = true
	var tween := create_tween()
	tween.tween_property(animated_sprite, ^"modulate:a", 0.0, 0.9)
	tween.tween_callback(queue_free)


func _play_3d_animation(anim_name: String) -> void:
	var model := _find_animated_3d_model(self)
	if model != null and model.has_method(&"play_animation"):
		model.play_animation(anim_name)

func _find_animated_3d_model(n: Node) -> Node:
	if n != self and n.has_method(&"play_animation"):
		return n
	for c in n.get_children():
		var r := _find_animated_3d_model(c)
		if r != null:
			return r
	return null

func is_dead() -> bool:
	return _state == BossState.DEAD
