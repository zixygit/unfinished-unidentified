class_name FallenAngel
extends CharacterBody2D
## Abyssal Chapel Fallen Angel: hovers over vaulted aisles, firing twin halo bolts or diving in golden fury.

const PROJECTILE_SCENE: PackedScene = preload("res://scenes/entities/enemy_projectile.tscn")

@export var patrol_width: float = 110.0
@export var aggro_range: float = 430.0
@export var max_health: int = 4

var _health: int = 4
var _origin: Vector2 = Vector2.ZERO
var _time: float = 0.0
var _action_timer: float = 1.5
var _cycle: int = 0
var _diving: bool = false
var _dive_timer: float = 0.0
var _dive_vel: Vector2 = Vector2.ZERO
var _telegraphing: bool = false
var _dead: bool = false

@onready var animated_sprite := $AnimatedSprite2D as AnimatedSprite2D
@onready var halo_glow := $HaloGlow as PointLight2D
@onready var death_particles := $DeathParticles as CPUParticles2D


func _ready() -> void:
	_origin = global_position
	_health = max_health
	add_to_group(&"enemies")
	animated_sprite.play(&"fly")
	AssetBridge.try_apply_enemy_sprite("church", ["angel", "seraph"], animated_sprite, 58.0, &"fly")


func _physics_process(delta: float) -> void:
	if _dead:
		return
	_time += delta

	if _telegraphing:
		velocity = velocity.move_toward(Vector2.ZERO, 600.0 * delta)
		move_and_slide()
		return

	if _diving:
		_dive_timer -= delta
		velocity = _dive_vel
		move_and_slide()
		if _dive_timer <= 0.0 or is_on_floor() or is_on_wall():
			_diving = false
			_action_timer = 1.9
		return

	var target: Player = _find_player()
	var desired := _origin + Vector2(sin(_time * 1.9) * patrol_width, cos(_time * 3.8) * 20.0)
	velocity = (desired - global_position) * 3.6
	move_and_slide()

	if target != null:
		animated_sprite.flip_h = target.global_position.x < global_position.x
		if global_position.distance_to(target.global_position) <= aggro_range:
			_action_timer -= delta
			if _action_timer <= 0.0:
				_action_timer = 2.3
				_begin_attack(target)


func _begin_attack(target: Player) -> void:
	_telegraphing = true
	_cycle = (_cycle + 1) % 2
	halo_glow.energy = 2.1
	animated_sprite.modulate = Color(2.0, 1.5, 0.75, 1.0)
	var use_dive: bool = (_cycle == 1)
	var tween := create_tween()
	tween.tween_interval(0.38)
	tween.tween_callback(func() -> void:
		if _dead or not is_inside_tree():
			return
		halo_glow.energy = 0.85
		animated_sprite.modulate = Color(0.96, 0.88, 0.72, 1.0)
		_telegraphing = false
		if not is_instance_valid(target):
			return
		var to_player: Vector2 = (target.global_position + Vector2(0.0, -24.0) - global_position).normalized()
		if use_dive:
			_diving = true
			_dive_timer = 0.65
			_dive_vel = to_player * 320.0
			AudioManager.play_sfx("dodge", 1.15, -2.0)
		else:
			for offset_deg: float in [-14.0, 14.0]:
				var proj := PROJECTILE_SCENE.instantiate() as EnemyProjectile
				proj.global_position = global_position
				proj.launch(to_player.rotated(deg_to_rad(offset_deg)) * 310.0)
				get_tree().current_scene.add_child(proj)
			AudioManager.play_sfx("shoot", 0.92, -4.0)
	)


func _find_player() -> Player:
	var players: Array[Node] = get_tree().get_nodes_in_group(&"player")
	if players.is_empty():
		return null
	return players[0] as Player


func take_damage(amount: int = 1, knockback_dir: float = 0.0, _is_melee: bool = false) -> void:
	if _dead:
		return
	_health -= amount
	AudioManager.play_sfx("enemy_hit", 1.1)
	velocity.x = knockback_dir * 160.0
	animated_sprite.modulate = Color(2.2, 0.45, 0.4, 1.0)
	var tween := create_tween()
	tween.tween_property(animated_sprite, ^"modulate", Color(1.0, 1.0, 1.0, 1.0), 0.16)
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
	velocity = Vector2.ZERO
	halo_glow.enabled = false
	GameManager.add_score(GameManager.SCORE_PER_ENEMY + 125)
	AudioManager.play_sfx("enemy_destroy", 0.95)
	death_particles.restart()
	death_particles.emitting = true
	var tween := create_tween()
	tween.tween_property(animated_sprite, ^"modulate:a", 0.0, 0.42)
	tween.tween_callback(queue_free)


func is_dead() -> bool:
	return _dead
