class_name SwampSpider
extends CharacterBody2D
## Sunken Swamp spider: scuttles briskly across ledges and pounces when prey enters range.

@export var patrol_speed: float = 115.0
@export var aggro_range: float = 250.0
@export var max_health: int = 2

var _health: int = 2
var _direction: float = -1.0
var _dead: bool = false
var _pouncing: bool = false
var _pounce_cooldown: float = 0.8
var _walk_time: float = 0.0
var _sprite_base_y: float = -22.0

@onready var animated_sprite := $AnimatedSprite2D as AnimatedSprite2D
@onready var eye_glow := $EyeGlow as PointLight2D
@onready var floor_left := $FloorDetectorLeft as RayCast2D
@onready var floor_right := $FloorDetectorRight as RayCast2D
@onready var death_particles := $DeathParticles as CPUParticles2D


func _ready() -> void:
	_health = max_health
	add_to_group(&"enemies")
	animated_sprite.play(&"walk")
	AssetBridge.try_apply_enemy_sprite("swamp", ["spider"], animated_sprite, 46.0, &"walk")
	_sprite_base_y = animated_sprite.position.y


func _physics_process(delta: float) -> void:
	if _dead:
		return

	velocity.y += get_gravity().y * delta
	if _pounce_cooldown > 0.0:
		_pounce_cooldown = maxf(0.0, _pounce_cooldown - delta)

	if _pouncing:
		move_and_slide()
		if is_on_floor() and velocity.y >= 0.0:
			_pouncing = false
			_pounce_cooldown = 1.65
		return

	var players: Array[Node] = get_tree().get_nodes_in_group(&"player")
	if not players.is_empty():
		var player := players[0] as Player
		if player != null and is_on_floor() and _pounce_cooldown <= 0.0:
			var dist: float = global_position.distance_to(player.global_position)
			if dist <= aggro_range and absf(player.global_position.y - global_position.y) <= 95.0:
				_trigger_pounce(player)
				return

	if is_on_wall():
		_direction *= -1.0
	elif is_on_floor():
		if _direction < 0.0 and not floor_left.is_colliding():
			_direction = 1.0
		elif _direction > 0.0 and not floor_right.is_colliding():
			_direction = -1.0

	velocity.x = _direction * patrol_speed
	move_and_slide()

	_walk_time += delta * 14.0
	var frames := animated_sprite.sprite_frames
	if frames == null or frames.get_frame_count(animated_sprite.animation) <= 1:
		animated_sprite.position.y = _sprite_base_y - absf(sin(_walk_time)) * 2.5
	animated_sprite.flip_h = _direction < 0.0


func _trigger_pounce(target: Player) -> void:
	_pouncing = true
	var dx: float = target.global_position.x - global_position.x
	if not is_zero_approx(dx):
		_direction = signf(dx)
	animated_sprite.flip_h = _direction < 0.0
	velocity = Vector2(_direction * 280.0, -475.0)
	AudioManager.play_sfx("jump", 1.35, -5.0)


func take_damage(amount: int = 1, knockback_dir: float = 0.0, _is_melee: bool = false) -> void:
	if _dead:
		return
	_health -= amount
	AudioManager.play_sfx("enemy_hit", 1.18)
	animated_sprite.modulate = Color(2.2, 0.45, 0.4, 1.0)
	var tween := create_tween()
	tween.tween_property(animated_sprite, ^"modulate", Color(1.0, 1.0, 1.0, 1.0), 0.16)
	if not is_zero_approx(knockback_dir):
		velocity.x = knockback_dir * 185.0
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
	AudioManager.play_sfx("enemy_destroy", 1.1)
	death_particles.restart()
	death_particles.emitting = true
	var tween := create_tween()
	tween.tween_property(animated_sprite, ^"modulate:a", 0.0, 0.36)
	tween.tween_callback(queue_free)


func is_dead() -> bool:
	return _dead
