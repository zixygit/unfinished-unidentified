class_name CrawlerEnemy
extends CharacterBody2D
## Ash Ghoul: relentless skeleton stalker that speeds up when the player's flame gutters into Dread.

@export var walk_speed: float = 82.0
@export var max_health: int = 3
@export var biome_folder: String = "cemetery"
@export var lunge_range: float = 210.0
@export var sprite_faces_left: bool = false

var _health: int = 3
var _direction: float = 1.0
var _dead: bool = false
var _walk_time: float = 0.0
var _sprite_base_y: float = -28.0
var _chasing: bool = false
var _base_modulate: Color = Color(0.86, 0.78, 0.68, 1.0)

@onready var animated_sprite := $AnimatedSprite2D as AnimatedSprite2D
@onready var eye_glow := $EyeGlow as PointLight2D
@onready var floor_left := $FloorDetectorLeft as RayCast2D
@onready var floor_right := $FloorDetectorRight as RayCast2D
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
		AssetBridge.try_apply_enemy_sprite(biome_folder, ["skeleton", "ghoul"], animated_sprite, 54.0, &"walk")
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

	_chasing = false
	var players: Array[Node] = get_tree().get_nodes_in_group(&"player")
	if not players.is_empty():
		var player := players[0] as Player
		if player != null and absf(player.global_position.x - global_position.x) <= lunge_range and absf(player.global_position.y - global_position.y) <= 56.0:
			_chasing = true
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

	var dread_mult: float = 1.25 if GameManager.is_afflicted else 1.0
	var lunge_mult: float = 1.35 if _chasing else 1.0
	eye_glow.energy = 1.15 if _chasing else 0.6
	velocity.x = _direction * walk_speed * dread_mult * lunge_mult
	move_and_slide()

	_walk_time += delta * 9.0 * dread_mult * lunge_mult
	var frames := animated_sprite.sprite_frames
	if frames == null or frames.get_frame_count(animated_sprite.animation) <= 1:
		var bob_amp: float = 1.8 if _is_hires_sprite() else 3.0
		var rot_amp: float = 0.025 if _is_hires_sprite() else 0.06
		animated_sprite.position.y = _sprite_base_y - absf(sin(_walk_time)) * bob_amp
		animated_sprite.rotation = sin(_walk_time) * rot_amp
	animated_sprite.flip_h = _direction > 0.0 if sprite_faces_left else _direction < 0.0


func take_damage(amount: int = 1, knockback_dir: float = 0.0, _is_melee: bool = false) -> void:
	if _dead:
		return
	_health -= amount
	AudioManager.play_sfx("enemy_hit", randf_range(0.9, 1.08))
	animated_sprite.modulate = Color(2.2, 0.45, 0.4, 1.0)
	var tween := create_tween()
	tween.tween_property(animated_sprite, ^"modulate", _base_modulate, 0.16)
	if not is_zero_approx(knockback_dir):
		velocity.x = knockback_dir * 160.0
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
	GameManager.add_score(GameManager.SCORE_PER_ENEMY)
	AudioManager.play_sfx("enemy_destroy", randf_range(0.92, 1.06))
	death_particles.restart()
	death_particles.emitting = true
	var tween := create_tween()
	tween.tween_property(animated_sprite, ^"modulate:a", 0.0, 0.42)
	tween.tween_callback(queue_free)


func is_dead() -> bool:
	return _dead
