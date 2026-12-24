class_name SwampThing
extends CharacterBody2D
## Towering Swamp Shambler: sluggish mire brute with heavy armor that hurls dual ground-skimming sludge bolts.

const PROJECTILE_SCENE: PackedScene = preload("res://scenes/entities/enemy_projectile.tscn")

@export var patrol_speed: float = 48.0
@export var aggro_range: float = 310.0
@export var max_health: int = 6
@export var sprite_faces_left: bool = false

var _health: int = 6
var _direction: float = -1.0
var _dead: bool = false
var _telegraphing: bool = false
var _slam_timer: float = 1.6
var _walk_time: float = 0.0
var _sprite_base_y: float = -34.0
var _base_modulate: Color = Color(0.56, 0.82, 0.48, 1.0)

@onready var animated_sprite := $AnimatedSprite2D as AnimatedSprite2D
@onready var mire_glow := $MireGlow as PointLight2D
@onready var floor_left := $FloorDetectorLeft as RayCast2D
@onready var floor_right := $FloorDetectorRight as RayCast2D
@onready var muzzle := $Muzzle as Marker2D
@onready var death_particles := $DeathParticles as CPUParticles2D


func _ready() -> void:
	_health = max_health
	add_to_group(&"enemies")
	animated_sprite.play(&"walk")
	if _is_hires_sprite():
		_base_modulate = Color.WHITE
		animated_sprite.modulate = _base_modulate
		animated_sprite.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
		sprite_faces_left = true
	else:
		_base_modulate = animated_sprite.modulate
		AssetBridge.try_apply_enemy_sprite("swamp", ["swamp", "thing"], animated_sprite, 64.0, &"walk")
	_sprite_base_y = animated_sprite.position.y


func _is_hires_sprite() -> bool:
	var frames := animated_sprite.sprite_frames
	if frames == null or not frames.has_animation(&"walk") or frames.get_frame_count(&"walk") <= 0:
		return false
	var tex := frames.get_frame_texture(&"walk", 0)
	return tex != null and tex.get_height() >= 128


func _physics_process(delta: float) -> void:
	if _dead:
		return

	velocity.y += get_gravity().y * delta

	if _telegraphing:
		velocity.x = move_toward(velocity.x, 0.0, 800.0 * delta)
		move_and_slide()
		return

	var target: Player = _find_player()
	if target != null and global_position.distance_to(target.global_position) <= aggro_range:
		var dx: float = target.global_position.x - global_position.x
		if absf(dx) > 16.0:
			_direction = signf(dx)
		_slam_timer -= delta
		if _slam_timer <= 0.0 and is_on_floor():
			_slam_timer = 2.6
			_telegraph_mire_slam()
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

	_walk_time += delta * 5.0
	var frames := animated_sprite.sprite_frames
	if frames == null or frames.get_frame_count(animated_sprite.animation) <= 1:
		var bob_amp: float = 1.5 if _is_hires_sprite() else 2.5
		var rot_amp: float = 0.02 if _is_hires_sprite() else 0.04
		animated_sprite.position.y = _sprite_base_y - absf(sin(_walk_time)) * bob_amp
		animated_sprite.rotation = sin(_walk_time) * rot_amp
	animated_sprite.flip_h = _direction > 0.0 if sprite_faces_left else _direction < 0.0


func _telegraph_mire_slam() -> void:
	_telegraphing = true
	mire_glow.energy = 2.0
	animated_sprite.modulate = Color(1.45, 1.5, 0.72, 1.0) if _is_hires_sprite() else Color(1.1, 1.85, 0.55, 1.0)
	var tween := create_tween()
	tween.tween_interval(0.42)
	tween.tween_callback(func() -> void:
		if _dead or not is_inside_tree():
			return
		mire_glow.energy = 0.75
		animated_sprite.modulate = _base_modulate
		AudioManager.play_sfx("land_hard", 0.75, -2.0)
		for dir: float in [-1.0, 1.0]:
			var proj := PROJECTILE_SCENE.instantiate() as EnemyProjectile
			proj.global_position = muzzle.global_position
			proj.launch(Vector2(dir * 235.0, -14.0))
			get_tree().current_scene.add_child(proj)
		_telegraphing = false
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
	AudioManager.play_sfx("enemy_hit", 0.76)
	animated_sprite.modulate = Color(2.2, 0.45, 0.4, 1.0)
	var tween := create_tween()
	tween.tween_property(animated_sprite, ^"modulate", _base_modulate, 0.16)
	if not is_zero_approx(knockback_dir):
		velocity.x = knockback_dir * 70.0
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
	mire_glow.enabled = false
	GameManager.add_score(GameManager.SCORE_PER_ENEMY + 150)
	AudioManager.play_sfx("enemy_destroy", 0.74)
	death_particles.restart()
	death_particles.emitting = true
	var tween := create_tween()
	tween.tween_property(animated_sprite, ^"modulate:a", 0.0, 0.45)
	tween.tween_callback(queue_free)


func is_dead() -> bool:
	return _dead
