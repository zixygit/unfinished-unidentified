class_name ShieldKnight
extends CharacterBody2D
## Ironclad Templar: elite guardian whose shield blocks frontal melee slashes.
## Break its guard with a Flintlock/Arbalest shot, or dodge behind it to strike its back!

@export var patrol_speed: float = 54.0
@export var chase_speed: float = 95.0
@export var aggro_range: float = 280.0
@export var max_health: int = 5

var _health: int = 5
var _direction: float = -1.0
var _guard_broken_timer: float = 0.0
var _walk_time: float = 0.0
var _sprite_base_y: float = -30.0
var _dead: bool = false

@onready var animated_sprite := $AnimatedSprite2D as AnimatedSprite2D
@onready var shield_indicator := $ShieldIndicator as Sprite2D
@onready var eye_glow := $EyeGlow as PointLight2D
@onready var floor_left := $FloorDetectorLeft as RayCast2D
@onready var floor_right := $FloorDetectorRight as RayCast2D
@onready var death_particles := $DeathParticles as CPUParticles2D


func _ready() -> void:
	_health = max_health
	_sprite_base_y = animated_sprite.position.y
	add_to_group(&"enemies")
	animated_sprite.play(&"walk")


func _physics_process(delta: float) -> void:
	if _dead:
		return

	velocity.y += get_gravity().y * delta

	if _guard_broken_timer > 0.0:
		_guard_broken_timer = maxf(0.0, _guard_broken_timer - delta)
		shield_indicator.visible = false
		velocity.x = move_toward(velocity.x, 0.0, 600.0 * delta)
		move_and_slide()
		return

	shield_indicator.visible = true
	var speed: float = patrol_speed
	var player: Player = _find_player()
	if player != null and global_position.distance_to(player.global_position) <= aggro_range:
		var dx: float = player.global_position.x - global_position.x
		if absf(dx) > 18.0:
			_direction = signf(dx)
		speed = chase_speed

	if is_on_wall():
		_direction *= -1.0
	elif is_on_floor():
		if _direction < 0.0 and not floor_left.is_colliding():
			_direction = 1.0
			speed = patrol_speed
		elif _direction > 0.0 and not floor_right.is_colliding():
			_direction = -1.0
			speed = patrol_speed

	velocity.x = _direction * speed
	move_and_slide()

	_walk_time += delta * 7.0
	animated_sprite.position.y = _sprite_base_y - absf(sin(_walk_time)) * 2.5
	animated_sprite.flip_h = _direction < 0.0
	shield_indicator.position.x = _direction * 18.0


func is_blocking_from(attacker_pos: Vector2) -> bool:
	if _guard_broken_timer > 0.0:
		return false
	var attack_side: float = signf(attacker_pos.x - global_position.x)
	return is_zero_approx(attack_side) or attack_side == _direction


func shatter_guard() -> void:
	if _dead or _guard_broken_timer > 0.0:
		return
	_guard_broken_timer = 3.0
	AudioManager.play_sfx("shrine_light", 0.72)
	GameManager.spawn_floating_text(global_position + Vector2(0.0, -56.0), "GUARD BROKEN!", Color(1.0, 0.84, 0.36, 1.0))


func take_damage(amount: int = 1, knockback_dir: float = 0.0, is_melee: bool = false) -> void:
	if _dead:
		return
	if is_melee and _guard_broken_timer <= 0.0 and signf(knockback_dir) == -_direction:
		if amount >= 3:
			shatter_guard()
		else:
			AudioManager.play_sfx("shrine_light", 1.6)
			velocity.x = knockback_dir * 75.0
			return

	_health -= amount
	AudioManager.play_sfx("enemy_hit", 0.82)
	animated_sprite.modulate = Color(2.2, 0.45, 0.4, 1.0)
	var tween := create_tween()
	tween.tween_property(animated_sprite, ^"modulate", Color(1.0, 1.0, 1.0, 1.0), 0.16)
	if not is_zero_approx(knockback_dir):
		velocity.x = knockback_dir * 130.0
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
	eye_glow.enabled = false
	shield_indicator.visible = false
	GameManager.add_score(GameManager.SCORE_PER_ENEMY + 200)
	AudioManager.play_sfx("enemy_destroy", 0.78)
	death_particles.restart()
	death_particles.emitting = true
	var tween := create_tween()
	tween.tween_property(animated_sprite, ^"modulate:a", 0.0, 0.45)
	tween.tween_callback(queue_free)


func _find_player() -> Player:
	var players: Array[Node] = get_tree().get_nodes_in_group(&"player")
	if players.is_empty():
		return null
	return players[0] as Player


func is_dead() -> bool:
	return _dead
