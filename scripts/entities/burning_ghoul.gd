class_name BurningGhoul
extends CharacterBody2D
## Abyssal Chapel Burning Ghoul: stalks until spotting prey, sprints ablaze, and detonates briefly after fatal damage.

@export var patrol_speed: float = 64.0
@export var rush_speed: float = 195.0
@export var aggro_range: float = 340.0
@export var max_health: int = 3

var _health: int = 3
var _direction: float = -1.0
var _dead: bool = false
var _detonating: bool = false
var _enraged_chase: bool = false
var _walk_time: float = 0.0
var _sprite_base_y: float = -28.0

@onready var animated_sprite := $AnimatedSprite2D as AnimatedSprite2D
@onready var flame_glow := $FlameGlow as PointLight2D
@onready var floor_left := $FloorDetectorLeft as RayCast2D
@onready var floor_right := $FloorDetectorRight as RayCast2D
@onready var death_particles := $DeathParticles as CPUParticles2D


func _ready() -> void:
	_health = max_health
	add_to_group(&"enemies")
	animated_sprite.play(&"walk")
	AssetBridge.try_apply_enemy_sprite("church", ["ghoul", "burning"], animated_sprite, 54.0, &"walk")
	_sprite_base_y = animated_sprite.position.y


func _physics_process(delta: float) -> void:
	if _dead or _detonating:
		return

	velocity.y += get_gravity().y * delta

	_enraged_chase = false
	var player: Player = _find_player()
	if player != null and absf(player.global_position.x - global_position.x) <= aggro_range and absf(player.global_position.y - global_position.y) <= 72.0:
		_enraged_chase = true
		var dx: float = player.global_position.x - global_position.x
		if absf(dx) > 12.0:
			_direction = signf(dx)

	if is_on_wall():
		_direction *= -1.0
	elif is_on_floor():
		if _direction < 0.0 and not floor_left.is_colliding():
			_direction = 1.0
		elif _direction > 0.0 and not floor_right.is_colliding():
			_direction = -1.0

	var speed: float = rush_speed if _enraged_chase else patrol_speed
	flame_glow.energy = 1.45 if _enraged_chase else 0.9
	velocity.x = _direction * speed
	move_and_slide()

	_walk_time += delta * (14.0 if _enraged_chase else 7.0)
	var frames := animated_sprite.sprite_frames
	if frames == null or frames.get_frame_count(animated_sprite.animation) <= 1:
		animated_sprite.position.y = _sprite_base_y - absf(sin(_walk_time)) * 3.5
		animated_sprite.rotation = sin(_walk_time) * 0.09
	animated_sprite.flip_h = _direction < 0.0


func _find_player() -> Player:
	var players: Array[Node] = get_tree().get_nodes_in_group(&"player")
	if players.is_empty():
		return null
	return players[0] as Player


func take_damage(amount: int = 1, knockback_dir: float = 0.0, _is_melee: bool = false) -> void:
	if _dead or _detonating:
		return
	_health -= amount
	AudioManager.play_sfx("enemy_hit", 1.05)
	animated_sprite.modulate = Color(2.4, 0.55, 0.3, 1.0)
	var tween := create_tween()
	tween.tween_property(animated_sprite, ^"modulate", Color(1.0, 1.0, 1.0, 1.0), 0.16)
	if not is_zero_approx(knockback_dir):
		velocity.x = knockback_dir * 160.0
	if _health <= 0:
		destroy()


func stomp() -> void:
	take_damage(1, 0.0, false)


func destroy() -> void:
	if _dead or _detonating:
		return
	_detonating = true
	collision_layer = 0
	collision_mask = 0
	velocity = Vector2.ZERO
	flame_glow.energy = 2.2
	GameManager.add_score(GameManager.SCORE_PER_ENEMY + 75)
	GameManager.spawn_floating_text(global_position + Vector2(0.0, -52.0), "CINDER BURST!", Color(1.0, 0.52, 0.24, 1.0))

	var fuse := create_tween()
	fuse.set_loops(4)
	fuse.tween_property(animated_sprite, ^"modulate", Color(2.6, 0.85, 0.35, 1.0), 0.05)
	fuse.tween_property(animated_sprite, ^"modulate", Color(0.95, 0.3, 0.18, 1.0), 0.05)
	await fuse.finished
	if not is_inside_tree():
		return
	_explode()


func _explode() -> void:
	_dead = true
	flame_glow.enabled = false
	AudioManager.play_sfx("land_hard", 1.15)
	death_particles.restart()
	death_particles.emitting = true

	var player: Player = _find_player()
	if player != null and not player.is_queued_for_deletion():
		player.add_camera_shake(6.0)
		if global_position.distance_to(player.global_position + Vector2(0.0, -24.0)) <= 92.0:
			player.take_damage(1, global_position)

	var tween := create_tween()
	tween.tween_property(animated_sprite, ^"modulate:a", 0.0, 0.28)
	tween.tween_callback(queue_free)


func is_dead() -> bool:
	return _dead or _detonating
