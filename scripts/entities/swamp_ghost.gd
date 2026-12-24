class_name SwampGhost
extends CharacterBody2D
## Sunken Swamp Ghost: drifts through shadow, phases translucent briefly after hits, and chills Torchlight nearby.

@export var patrol_width: float = 110.0
@export var hover_speed: float = 1.8
@export var chase_speed: float = 142.0
@export var aggro_range: float = 360.0
@export var max_health: int = 3

var _health: int = 3
var _origin: Vector2 = Vector2.ZERO
var _time: float = 0.0
var _dead: bool = false
var _phase_timer: float = 0.0
var _chill_cooldown: float = 0.0

@onready var animated_sprite := $AnimatedSprite2D as AnimatedSprite2D
@onready var eye_glow := $EyeGlow as PointLight2D
@onready var death_particles := $DeathParticles as CPUParticles2D


func _ready() -> void:
	_origin = global_position
	_health = max_health
	add_to_group(&"enemies")
	animated_sprite.play(&"fly")
	AssetBridge.try_apply_enemy_sprite("swamp", ["ghost", "spirit"], animated_sprite, 54.0, &"fly")


func _physics_process(delta: float) -> void:
	if _dead:
		return
	_time += delta
	if _chill_cooldown > 0.0:
		_chill_cooldown = maxf(0.0, _chill_cooldown - delta)

	if _phase_timer > 0.0:
		_phase_timer = maxf(0.0, _phase_timer - delta)
		if _phase_timer <= 0.0:
			collision_layer = 2
			animated_sprite.modulate.a = 0.9

	var dread_mult: float = 1.25 if GameManager.is_afflicted else 1.0
	var target: Player = _find_player()
	if target != null and global_position.distance_to(target.global_position + Vector2(0.0, -24.0)) <= aggro_range:
		var player_center: Vector2 = target.global_position + Vector2(0.0, -24.0)
		var dir: Vector2 = (player_center - global_position).normalized()
		velocity = velocity.move_toward(dir * chase_speed * dread_mult, 380.0 * delta)
		if global_position.distance_to(player_center) <= 44.0 and _chill_cooldown <= 0.0:
			_chill_cooldown = 1.8
			GameManager.add_torchlight(-10.0)
			GameManager.spawn_floating_text(target.global_position + Vector2(0.0, -68.0), "-10% MIND CHILL", Color(0.58, 0.86, 0.92, 1.0))
	else:
		var desired := _origin + Vector2(sin(_time * hover_speed) * patrol_width, cos(_time * hover_speed * 2.0) * 26.0)
		velocity = (desired - global_position) * 3.6

	move_and_slide()
	if not is_zero_approx(velocity.x):
		animated_sprite.flip_h = velocity.x < 0.0


func _find_player() -> Player:
	var players: Array[Node] = get_tree().get_nodes_in_group(&"player")
	if players.is_empty():
		return null
	return players[0] as Player


func take_damage(amount: int = 1, knockback_dir: float = 0.0, _is_melee: bool = false) -> void:
	if _dead or _phase_timer > 0.0:
		return
	_health -= amount
	AudioManager.play_sfx("enemy_hit", 1.32)
	velocity.x = knockback_dir * 165.0
	if _health <= 0:
		destroy()
		return
	_phase_timer = 0.55
	collision_layer = 0
	animated_sprite.modulate = Color(0.7, 0.95, 1.0, 0.3)


func stomp() -> void:
	take_damage(1, 0.0, false)


func destroy() -> void:
	if _dead:
		return
	_dead = true
	collision_layer = 0
	collision_mask = 0
	velocity = Vector2.ZERO
	eye_glow.enabled = false
	GameManager.add_score(GameManager.SCORE_PER_ENEMY + 50)
	AudioManager.play_sfx("enemy_destroy", 1.2)
	death_particles.restart()
	death_particles.emitting = true
	var tween := create_tween()
	tween.tween_property(animated_sprite, ^"modulate:a", 0.0, 0.38)
	tween.tween_callback(queue_free)


func is_dead() -> bool:
	return _dead
