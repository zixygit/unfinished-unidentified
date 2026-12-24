class_name FlyerEnemy
extends CharacterBody2D
## Crypt Bat / Wraith: lurks outside torchlight with faint glowing eyes and swoops when approached.

@export var patrol_width: float = 120.0
@export var hover_speed: float = 2.1
@export var chase_speed: float = 158.0
@export var aggro_range: float = 340.0
@export var max_health: int = 2

var _health: int = 2
var _origin: Vector2 = Vector2.ZERO
var _time: float = 0.0
var _dead: bool = false
var _base_scale_y: float = 0.32

@onready var animated_sprite := $AnimatedSprite2D as AnimatedSprite2D
@onready var eye_glow := $EyeGlow as PointLight2D
@onready var death_particles := $DeathParticles as CPUParticles2D


func _ready() -> void:
	_origin = global_position
	_health = max_health
	_base_scale_y = animated_sprite.scale.y
	add_to_group(&"enemies")
	animated_sprite.play(&"fly")


func _physics_process(delta: float) -> void:
	if _dead:
		return
	_time += delta
	var dread_mult: float = 1.2 if GameManager.is_afflicted else 1.0
	var target: Player = _find_player()
	if target != null and global_position.distance_to(target.global_position + Vector2(0.0, -24.0)) <= aggro_range:
		var dir: Vector2 = (target.global_position + Vector2(0.0, -24.0) - global_position).normalized()
		velocity = velocity.move_toward(dir * chase_speed * dread_mult, 460.0 * delta)
	else:
		var desired := _origin + Vector2(sin(_time * hover_speed) * patrol_width, cos(_time * hover_speed * 2.0) * 24.0)
		velocity = (desired - global_position) * 4.0

	move_and_slide()
	animated_sprite.scale.y = _base_scale_y + sin(_time * 16.0) * (_base_scale_y * 0.075)
	if not is_zero_approx(velocity.x):
		animated_sprite.flip_h = velocity.x < 0.0


func _find_player() -> Player:
	var players: Array[Node] = get_tree().get_nodes_in_group(&"player")
	if players.is_empty():
		return null
	return players[0] as Player


func take_damage(amount: int = 1, knockback_dir: float = 0.0, _is_melee: bool = false) -> void:
	if _dead:
		return
	_health -= amount
	AudioManager.play_sfx("enemy_hit", randf_range(0.95, 1.08))
	velocity.x = knockback_dir * 180.0
	animated_sprite.modulate = Color(2.2, 0.45, 0.4, 1.0)
	var tween := create_tween()
	tween.tween_property(animated_sprite, ^"modulate", Color(1.0, 1.0, 1.0, 1.0), 0.16)
	if _health <= 0:
		destroy()


func stomp() -> void:
	take_damage(max_health, 0.0, false)


func destroy() -> void:
	if _dead:
		return
	_dead = true
	collision_layer = 0
	collision_mask = 0
	velocity = Vector2.ZERO
	eye_glow.enabled = false
	GameManager.add_score(GameManager.SCORE_PER_ENEMY)
	AudioManager.play_sfx("enemy_destroy")
	death_particles.restart()
	death_particles.emitting = true
	var tween := create_tween()
	tween.tween_property(animated_sprite, ^"modulate:a", 0.0, 0.38)
	tween.tween_callback(queue_free)


func is_dead() -> bool:
	return _dead
