class_name Player
extends CharacterBody2D
## Gothic action-platformer controller in the style of Dead Cells / Blasphemous:
## Iron Cleaver 3-hit combo with up-slash, down-thrust pogo and air impulse,
## Flintlock shooting with muzzle flash light, flickering Torchlight,
## roll / air dash with i-frames, flask heal, one-way drop-through,
## coyote time, attack / jump buffering, and variable jump height.

signal coin_collected
signal damaged(current_health: int)

const GROUND_ACCEL: float = 2050.0
const GROUND_DECEL: float = 2500.0
const AIR_ACCEL: float = 1500.0
const AIR_DECEL: float = 950.0
const VARIABLE_JUMP_CUT: float = 0.52
const TERMINAL_VELOCITY: float = 840.0

const COYOTE_TIME: float = 0.14
const JUMP_BUFFER_TIME: float = 0.16
const ATTACK_BUFFER_TIME: float = 0.18
const DROP_THROUGH_TIME: float = 0.24
const ROLL_DURATION: float = 0.34
const DASH_DURATION: float = 0.16
const DODGE_COOLDOWN: float = 0.60
const MELEE_COOLDOWN: float = 0.22
const COMBO_FINISH_COOLDOWN: float = 0.36
const COMBO_WINDOW: float = 0.60
const INVINCIBILITY_DURATION: float = 1.25
const KNOCKBACK_SPEED: Vector2 = Vector2(270.0, -370.0)
const HITSTOP_DURATION: float = 0.05
const AIR_IMPULSE_VELOCITY: float = -470.0
const THRUST_BOUNCE_VELOCITY: float = -440.0
const DEFAULT_COLLISION_MASK: int = 24
const PLATFORM_LAYER_BIT: int = 8

const BULLET_SCENE: PackedScene = preload("res://scenes/entities/player_bullet.tscn")
const SLASH_SCENE: PackedScene = preload("res://scenes/entities/slash_effect.tscn")

@export var action_suffix: String = ""
@export var character_override: CharacterData

@onready var visuals := $Visuals as Node2D
@onready var animated_sprite := $Visuals/AnimatedSprite2D as AnimatedSprite2D
@onready var gun_muzzle := $Visuals/GunMuzzle as Marker2D
@onready var torch_light := $TorchLight as PointLight2D
@onready var muzzle_light := $Visuals/GunMuzzle/MuzzleLight as PointLight2D
@onready var platform_detector := $PlatformDetector as RayCast2D
@onready var shoot_cooldown := $ShootCooldown as Timer
@onready var melee_cooldown := $MeleeCooldown as Timer
@onready var camera := $Camera2D as Camera2D
@onready var dust_particles := $DustParticles as CPUParticles2D
@onready var muzzle_particles := $Visuals/GunMuzzle/MuzzleParticles as CPUParticles2D
@onready var dash_particles := $DashParticles as CPUParticles2D
@onready var death_particles := $DeathParticles as CPUParticles2D
@onready var hurt_box := $HurtBox as Area2D

var _walk_speed: float = 285.0
var _jump_velocity: float = -775.0
var _dodge_speed: float = 540.0
var _can_dodge: bool = true

var _coyote_timer: float = 0.0
var _jump_buffer_timer: float = 0.0
var _attack_buffer_timer: float = 0.0
var _drop_through_timer: float = 0.0
var _dodge_timer: float = 0.0
var _dodge_cooldown_timer: float = 0.0
var _invincible_timer: float = 0.0
var _step_timer: float = 0.0
var _walk_cycle: float = 0.0
var _flicker_time: float = 0.0
var _torch_pulse: float = 0.0
var _muzzle_flash_energy: float = 0.0
var _was_on_floor: bool = false
var _last_fall_speed: float = 0.0
var _facing: float = 1.0
var _dodge_dir: float = 1.0
var _shake_strength: float = 0.0
var _shake_decay: float = 26.0
var _is_rolling: bool = false
var _has_air_dashed: bool = false
var _air_impulse_ready: bool = true
var _combo_step: int = 0
var _combo_reset_timer: float = 0.0
var _action_anim_timer: float = 0.0
var _action_anim: StringName = &""
var _spawn_position: Vector2 = Vector2.ZERO
var _is_dead: bool = false
var _sprite_base_pos: Vector2 = Vector2(0.0, -28.0)
var _base_modulate: Color = Color(0.92, 0.85, 0.74, 1.0)


func _exit_tree() -> void:
	Engine.time_scale = 1.0


func _ready() -> void:
	_spawn_position = global_position
	if GameManager.has_checkpoint:
		global_position = GameManager.checkpoint_position
	_apply_character_data(character_override if character_override != null else GameManager.current_character)
	_sprite_base_pos = animated_sprite.position
	hurt_box.area_entered.connect(_on_hurt_box_area_entered)
	hurt_box.body_entered.connect(_on_hurt_box_body_entered)
	GameManager.darkness_damage_triggered.connect(_on_darkness_damage)
	GameManager.resolve_steadied.connect(_on_resolve_steadied)
	muzzle_light.energy = 0.0


func _act(action: StringName) -> StringName:
	if action_suffix.is_empty():
		return action
	var suffixed := StringName(str(action) + action_suffix)
	return suffixed if InputMap.has_action(suffixed) else action


func _apply_character_data(data: CharacterData) -> void:
	if data != null:
		_walk_speed = data.walk_speed
		_jump_velocity = data.jump_velocity
		_dodge_speed = data.dash_speed
		_can_dodge = data.can_dash
		_base_modulate = data.accent_color
		if data.sprite_frames != null:
			animated_sprite.sprite_frames = data.sprite_frames
			_play_anim_safe(&"idle")
	var using_hires: bool = _is_hires_sprite_frames()
	if using_hires:
		animated_sprite.scale = Vector2(0.42, 0.42)
		animated_sprite.position = Vector2(0.0, -51.2)
		animated_sprite.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
		gun_muzzle.position = Vector2(38.0, -45.0)
		_base_modulate = Color.WHITE
	elif AssetBridge.try_apply_fantasy_knight(animated_sprite):
		animated_sprite.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		_base_modulate = Color(0.96, 0.92, 0.86, 1.0)
	animated_sprite.modulate = _base_modulate


func _is_hires_sprite_frames() -> bool:
	var frames := animated_sprite.sprite_frames
	if frames == null or not frames.has_animation(&"idle") or frames.get_frame_count(&"idle") <= 0:
		return false
	var tex := frames.get_frame_texture(&"idle", 0)
	return tex != null and tex.get_height() >= 128


func _physics_process(delta: float) -> void:
	if _is_dead:
		velocity.x = move_toward(velocity.x, 0.0, GROUND_DECEL * delta)
		velocity.y = minf(TERMINAL_VELOCITY, velocity.y + get_gravity().y * delta)
		move_and_slide()
		_update_camera_shake(delta)
		torch_light.energy = move_toward(torch_light.energy, 0.0, 0.8 * delta)
		return

	_update_timers(delta)
	_update_torch_lighting(delta)
	_update_camera_shake(delta)

	var on_floor: bool = is_on_floor()
	if on_floor:
		if not _was_on_floor and _last_fall_speed > 200.0:
			_on_landed(_last_fall_speed)
		_coyote_timer = COYOTE_TIME
		_has_air_dashed = false
		_air_impulse_ready = true
	else:
		_last_fall_speed = maxf(0.0, velocity.y)

	_was_on_floor = on_floor

	if Input.is_action_just_pressed(&"switch_weapon"):
		if GameManager.unlocked_weapons.size() > 1:
			GameManager.cycle_weapon(1)
			AudioManager.play_sfx("ui_click", 0.9)

	if Input.is_action_just_pressed(_act(&"flask")):
		_try_flask()

	var move_input: float = Input.get_axis(_act(&"move_left"), _act(&"move_right"))
	if not is_zero_approx(move_input) and _dodge_timer <= 0.0:
		_facing = signf(move_input)
		visuals.scale.x = _facing

	if _can_dodge and Input.is_action_just_pressed(&"dash") and _dodge_cooldown_timer <= 0.0 and _dodge_timer <= 0.0:
		if on_floor or not _has_air_dashed:
			if not is_zero_approx(move_input):
				_facing = signf(move_input)
				visuals.scale.x = _facing
			_start_dodge(on_floor)

	if _dodge_timer > 0.0:
		var dodge_mult: float = 0.92 if _is_rolling else 1.0
		velocity.x = _dodge_dir * (_dodge_speed * dodge_mult)
		if _is_rolling:
			velocity.y = minf(TERMINAL_VELOCITY, velocity.y + get_gravity().y * delta)
		else:
			velocity.y = minf(velocity.y + get_gravity().y * 0.2 * delta, 120.0)
		floor_stop_on_slope = false
		move_and_slide()
		_update_procedural_anim(delta, is_on_floor())
		return

	if Input.is_action_just_pressed(_act(&"jump")):
		if on_floor and platform_detector.is_colliding() and Input.is_action_pressed(_act(&"move_down")):
			_start_drop_through()
		else:
			_jump_buffer_timer = JUMP_BUFFER_TIME

	if _jump_buffer_timer > 0.0 and _coyote_timer > 0.0:
		_perform_jump()

	if Input.is_action_just_released(_act(&"jump")) and velocity.y < 0.0:
		velocity.y *= VARIABLE_JUMP_CUT

	velocity.y = minf(TERMINAL_VELOCITY, velocity.y + get_gravity().y * delta)

	var target_vx: float = move_input * _walk_speed
	var accel: float
	if on_floor:
		accel = GROUND_ACCEL if not is_zero_approx(move_input) else GROUND_DECEL
	else:
		accel = AIR_ACCEL if not is_zero_approx(move_input) else AIR_DECEL
	velocity.x = move_toward(velocity.x, target_vx, accel * delta)

	floor_stop_on_slope = not platform_detector.is_colliding()
	move_and_slide()

	if on_floor and absf(velocity.x) > 45.0 and _drop_through_timer <= 0.0:
		_step_timer -= delta
		if _step_timer <= 0.0:
			_step_timer = 0.28
			AudioManager.play_sfx("stone_step", randf_range(0.84, 0.98), -8.0)
	else:
		_step_timer = 0.05

	if Input.is_action_just_pressed(_act(&"melee")):
		_attack_buffer_timer = ATTACK_BUFFER_TIME
	if _attack_buffer_timer > 0.0 and melee_cooldown.is_stopped():
		_try_melee(_current_melee_aim())
	if Input.is_action_just_pressed(_act(&"shoot")):
		_try_shoot()

	_update_procedural_anim(delta, on_floor)


func _current_melee_aim() -> StringName:
	if Input.is_action_pressed(_act(&"move_up")):
		return &"up"
	if Input.is_action_pressed(_act(&"move_down")) and not is_on_floor():
		return &"down"
	return &"forward"


func _start_drop_through() -> void:
	_drop_through_timer = DROP_THROUGH_TIME
	_jump_buffer_timer = 0.0
	_coyote_timer = 0.0
	_walk_cycle = 0.0
	collision_mask = DEFAULT_COLLISION_MASK & ~PLATFORM_LAYER_BIT
	velocity.x *= 0.35
	velocity.y = maxf(velocity.y, 80.0)
	AudioManager.play_sfx("dodge", 0.8, -6.0)


func _update_timers(delta: float) -> void:
	if _coyote_timer > 0.0:
		_coyote_timer = maxf(0.0, _coyote_timer - delta)
	if _jump_buffer_timer > 0.0:
		_jump_buffer_timer = maxf(0.0, _jump_buffer_timer - delta)
	if _attack_buffer_timer > 0.0:
		_attack_buffer_timer = maxf(0.0, _attack_buffer_timer - delta)
	if _drop_through_timer > 0.0:
		_drop_through_timer = maxf(0.0, _drop_through_timer - delta)
		if _drop_through_timer <= 0.0:
			collision_mask = DEFAULT_COLLISION_MASK
	if _dodge_timer > 0.0:
		_dodge_timer = maxf(0.0, _dodge_timer - delta)
		if _dodge_timer <= 0.0:
			_is_rolling = false
			dash_particles.emitting = false
	if _dodge_cooldown_timer > 0.0:
		_dodge_cooldown_timer = maxf(0.0, _dodge_cooldown_timer - delta)
	if _combo_reset_timer > 0.0:
		_combo_reset_timer = maxf(0.0, _combo_reset_timer - delta)
		if _combo_reset_timer <= 0.0:
			_combo_step = 0
	if _action_anim_timer > 0.0:
		_action_anim_timer = maxf(0.0, _action_anim_timer - delta)
		if _action_anim_timer <= 0.0:
			_action_anim = &""
	if _invincible_timer > 0.0:
		_invincible_timer = maxf(0.0, _invincible_timer - delta)
		animated_sprite.visible = fmod(_invincible_timer, 0.14) > 0.05
		if _invincible_timer <= 0.0:
			animated_sprite.visible = true


func _update_torch_lighting(delta: float) -> void:
	_flicker_time += delta
	if _torch_pulse > 0.0:
		_torch_pulse = maxf(0.0, _torch_pulse - 1.35 * delta)
	var ratio: float = clampf(GameManager.torchlight / maxf(1.0, GameManager.max_torchlight), 0.0, 1.0)
	var flicker: float = sin(_flicker_time * 13.0) * 0.06 + sin(_flicker_time * 29.0) * 0.04
	var low_sputter: float = 0.0
	if ratio < 0.25:
		low_sputter = sin(_flicker_time * 37.0) * 0.18 * (1.0 - ratio * 4.0)

	torch_light.texture_scale = lerpf(0.95, 2.65, ratio) + flicker * 0.6 + _torch_pulse * 0.45
	torch_light.energy = maxf(0.45, lerpf(0.65, 1.78, ratio) + flicker + low_sputter + _torch_pulse)

	if _muzzle_flash_energy > 0.0:
		_muzzle_flash_energy = move_toward(_muzzle_flash_energy, 0.0, 18.0 * delta)
		muzzle_light.energy = _muzzle_flash_energy
	else:
		muzzle_light.energy = 0.0


func pulse_torch_light(bonus_energy: float = 0.9) -> void:
	_torch_pulse = maxf(_torch_pulse, bonus_energy)


func _on_resolve_steadied() -> void:
	GameManager.spawn_floating_text(global_position + Vector2(0.0, -76.0), "MIND STEADIED", Color(1.0, 0.86, 0.48, 1.0))


func _start_dodge(on_floor: bool) -> void:
	_dodge_dir = _facing
	_is_rolling = on_floor
	if on_floor:
		_dodge_timer = ROLL_DURATION
		_tween_squash(Vector2(1.22, 0.78))
		AudioManager.play_sfx("dodge", 0.95, -2.0)
		dust_particles.restart()
		dust_particles.emitting = true
	else:
		_has_air_dashed = true
		_dodge_timer = DASH_DURATION
		velocity.y = 0.0
		_tween_squash(Vector2(1.2, 0.84))
		AudioManager.play_sfx("dodge", 1.22, -2.0)
		dash_particles.direction = Vector2(-_dodge_dir, 0.0)
		dash_particles.restart()
		dash_particles.emitting = true
	_dodge_cooldown_timer = DODGE_COOLDOWN


func _perform_jump() -> void:
	_jump_buffer_timer = 0.0
	_coyote_timer = 0.0
	velocity.y = _jump_velocity
	dust_particles.restart()
	dust_particles.emitting = true
	AudioManager.play_sfx("jump", randf_range(0.88, 1.0), -3.0)
	_tween_squash(Vector2(0.86, 1.15))


func _on_landed(fall_speed: float) -> void:
	_last_fall_speed = 0.0
	dust_particles.restart()
	dust_particles.emitting = true
	if fall_speed > 560.0:
		AudioManager.play_sfx("land_hard", randf_range(0.86, 0.98))
		add_camera_shake(5.0)
		_tween_squash(Vector2(1.2, 0.82))
	else:
		AudioManager.play_sfx("land_soft", randf_range(0.84, 0.96), -5.0)
		_tween_squash(Vector2(1.1, 0.9))


func _try_flask() -> void:
	if _is_dead:
		return
	if GameManager.use_flask():
		AudioManager.play_sfx("powerup", 0.92, -2.0)
		_flash_heal()
		GameManager.spawn_floating_text(global_position + Vector2(0.0, -62.0), "+1 BODY", Color(0.96, 0.42, 0.4, 1.0))
	elif GameManager.health >= GameManager.max_health:
		AudioManager.play_sfx("flintlock_dry", 0.9, -4.0)
		GameManager.spawn_floating_text(global_position + Vector2(0.0, -62.0), "BODY FULL", Color(0.9, 0.82, 0.66, 1.0))
	else:
		AudioManager.play_sfx("flintlock_dry", 0.8, -4.0)
		GameManager.spawn_floating_text(global_position + Vector2(0.0, -62.0), "NO FLASKS", Color(0.92, 0.35, 0.3, 1.0))


func _flash_heal() -> void:
	animated_sprite.modulate = Color(1.5, 1.25, 0.85, 1.0)
	var tween := create_tween()
	tween.tween_property(animated_sprite, ^"modulate", _base_modulate, 0.3)


func notify_melee_hit(aim: StringName = &"forward") -> void:
	if _is_dead or is_on_floor():
		return
	if aim == &"down":
		velocity.y = THRUST_BOUNCE_VELOCITY
		_has_air_dashed = false
		_air_impulse_ready = true
		dust_particles.restart()
		dust_particles.emitting = true
		_tween_squash(Vector2(0.86, 1.16))
	elif _air_impulse_ready:
		_air_impulse_ready = false
		velocity.y = minf(velocity.y, AIR_IMPULSE_VELOCITY)
		_tween_squash(Vector2(0.9, 1.1))


func _try_melee(aim: StringName = &"forward") -> void:
	if not melee_cooldown.is_stopped():
		return
	_attack_buffer_timer = 0.0

	var is_finisher: bool = false
	if aim == &"forward":
		_combo_step = (_combo_step % 3) + 1 if _combo_reset_timer > 0.0 else 1
		is_finisher = (_combo_step == 3)
	else:
		_combo_step = 0
	var desperation: bool = GameManager.is_afflicted
	var damage: int = (2 if is_finisher else 1) + (1 if desperation else 0)

	melee_cooldown.wait_time = COMBO_FINISH_COOLDOWN if is_finisher else MELEE_COOLDOWN
	melee_cooldown.start()
	_combo_reset_timer = 0.0 if is_finisher else COMBO_WINDOW

	var slash := SLASH_SCENE.instantiate() as SlashEffect
	match aim:
		&"up":
			slash.position = Vector2(8.0, -62.0)
			slash.rotation = -PI * 0.5
		&"down":
			slash.position = Vector2(6.0, 16.0)
			slash.rotation = PI * 0.5
		_:
			slash.position = Vector2(40.0 if is_finisher else 36.0, -24.0)
			if _combo_step == 2:
				slash.scale = Vector2(1.0, -1.0)
			elif is_finisher:
				slash.scale = Vector2(1.3, 1.3)
	slash.configure(_facing, damage, self, desperation, aim)
	visuals.add_child(slash)

	if is_on_floor() and aim == &"forward":
		velocity.x += _facing * (145.0 if is_finisher else 90.0)

	var anim_step: int = _combo_step if _combo_step > 0 else 1
	_action_anim = StringName("attack_%d" % anim_step)
	_action_anim_timer = 0.28 if is_finisher else 0.20
	_play_anim_safe(_action_anim)

	var pitch: float = 0.94 if is_finisher else (1.48 if _combo_step == 2 else 1.32)
	AudioManager.play_sfx("dodge", pitch, -1.0 if is_finisher else -2.5)
	if is_finisher:
		add_camera_shake(3.0)
		_tween_squash(Vector2(1.24, 0.84))
	else:
		_tween_squash(Vector2(1.14, 0.91))


func _try_shoot() -> void:
	if not shoot_cooldown.is_stopped():
		return
	var weapon: WeaponData = GameManager.get_current_weapon()
	if not GameManager.consume_ammo(1):
		shoot_cooldown.wait_time = 0.25
		shoot_cooldown.start()
		AudioManager.play_sfx("flintlock_dry", randf_range(0.95, 1.05))
		GameManager.spawn_floating_text(global_position + Vector2(0.0, -58.0), "EMPTY!", Color(0.92, 0.35, 0.3, 1.0))
		return

	var count: int = weapon.pellet_count if weapon != null else 1
	var spread: float = weapon.spread_degrees if weapon != null else 0.0
	var speed: float = weapon.bullet_speed if weapon != null else 1020.0
	var cooldown: float = weapon.fire_cooldown if weapon != null else 0.42
	var sfx: String = weapon.sfx_id if weapon != null else "flintlock"

	var aim_angle: float = 0.0
	if Input.is_action_pressed(_act(&"move_up")):
		aim_angle = -PI * 0.5
	elif Input.is_action_pressed(_act(&"move_down")) and not is_on_floor():
		aim_angle = PI * 0.5
	var aim_vec: Vector2 = Vector2(_facing, 0.0).rotated(aim_angle)

	for i: int in range(count):
		var bullet := BULLET_SCENE.instantiate() as PlayerBullet
		bullet.global_position = gun_muzzle.global_position
		var angle_offset_deg: float = 0.0
		if count > 1:
			var t: float = float(i) / float(count - 1) - 0.5
			angle_offset_deg = t * spread
		elif spread > 0.0:
			angle_offset_deg = randf_range(-spread * 0.5, spread * 0.5)
		var base_dir := (aim_vec * speed + Vector2(0.0, -4.0) * absf(aim_vec.x)).rotated(deg_to_rad(angle_offset_deg))
		bullet.configure(base_dir, weapon)
		get_tree().current_scene.add_child(bullet)

	velocity.x -= _facing * 105.0
	_muzzle_flash_energy = 2.9
	muzzle_light.energy = _muzzle_flash_energy
	muzzle_particles.direction = aim_vec
	muzzle_particles.restart()
	muzzle_particles.emitting = true
	add_camera_shake(4.5)
	trigger_brief_hitstop(0.025)

	shoot_cooldown.wait_time = cooldown
	shoot_cooldown.start()
	_action_anim = &"shoot"
	_action_anim_timer = 0.22
	_play_anim_safe(&"shoot")
	AudioManager.play_sfx(sfx, randf_range(0.88, 1.02))
	_tween_squash(Vector2(0.88, 1.08))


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

func _play_anim_safe(target: StringName) -> void:
	var frames := animated_sprite.sprite_frames
	if frames == null:
		return
	var chosen: StringName = target
	if not frames.has_animation(chosen):
		match chosen:
			&"run", &"dash", &"roll":
				chosen = &"walk" if frames.has_animation(&"walk") else &"idle"
			&"fall":
				chosen = &"jump" if frames.has_animation(&"jump") else &"idle"
			&"hurt", &"death":
				chosen = &"hit" if frames.has_animation(&"hit") else &"idle"
			&"attack_1", &"attack_2", &"attack_3", &"shoot":
				chosen = &"walk" if frames.has_animation(&"walk") else &"idle"
			_:
				chosen = &"idle"
	if not frames.has_animation(chosen):
		return
	if animated_sprite.animation != chosen:
		animated_sprite.play(chosen)


func _update_procedural_anim(delta: float, on_floor: bool) -> void:
	var anim: StringName
	if _is_dead:
		anim = &"death"
	elif _invincible_timer > INVINCIBILITY_DURATION - 0.22:
		anim = &"hurt"
	elif _dodge_timer > 0.0:
		anim = &"roll" if _is_rolling else &"dash"
	elif _action_anim_timer > 0.0 and _action_anim != &"":
		anim = _action_anim
	elif not on_floor:
		anim = &"jump" if velocity.y < 0.0 else &"fall"
	elif absf(velocity.x) > 15.0:
		anim = &"run"
	else:
		anim = &"idle"

	_play_anim_safe(anim)

	var frames := animated_sprite.sprite_frames
	var single_frame: bool = frames == null or frames.get_frame_count(animated_sprite.animation) <= 1
	if single_frame and on_floor and absf(velocity.x) > 25.0 and _dodge_timer <= 0.0 and _action_anim_timer <= 0.0:
		_walk_cycle += delta * 15.0
		animated_sprite.position.y = _sprite_base_pos.y - absf(sin(_walk_cycle)) * 4.5
		animated_sprite.rotation = sin(_walk_cycle) * 0.08
	else:
		animated_sprite.position.y = move_toward(animated_sprite.position.y, _sprite_base_pos.y, 40.0 * delta)
		animated_sprite.rotation = move_toward(animated_sprite.rotation, 0.0, 2.0 * delta)


func take_damage(amount: int = 1, source_position: Vector2 = global_position) -> void:
	if _is_dead or _invincible_timer > 0.0 or _dodge_timer > 0.0:
		return

	_invincible_timer = INVINCIBILITY_DURATION
	var knock_dir: float = signf(global_position.x - source_position.x)
	if is_zero_approx(knock_dir):
		knock_dir = -_facing
	velocity = Vector2(knock_dir * KNOCKBACK_SPEED.x, KNOCKBACK_SPEED.y)

	AudioManager.play_sfx("hurt")
	add_camera_shake(10.0)
	_flash_hit()
	trigger_brief_hitstop(HITSTOP_DURATION)
	_play_3d_animation("Hit")
	GameManager.spawn_floating_text(global_position + Vector2(0.0, -58.0), "-%d BODY" % amount, Color(0.95, 0.28, 0.26, 1.0))

	var died: bool = GameManager.damage_player(amount)
	damaged.emit(GameManager.health)
	if died:
		_start_death_sequence()


func _on_darkness_damage() -> void:
	if _is_dead or _invincible_timer > 0.0:
		return
	AudioManager.play_sfx("hurt", 0.72)
	add_camera_shake(6.0)
	_flash_hit()
	GameManager.spawn_floating_text(global_position + Vector2(0.0, -58.0), "DREAD -1", Color(0.85, 0.22, 0.28, 1.0))
	var died: bool = GameManager.damage_player(1)
	damaged.emit(GameManager.health)
	if died:
		_start_death_sequence()


func _start_death_sequence() -> void:
	if _is_dead:
		return
	_is_dead = true
	_dodge_timer = 0.0
	_action_anim_timer = 0.0
	_attack_buffer_timer = 0.0
	_drop_through_timer = 0.0
	collision_mask = DEFAULT_COLLISION_MASK
	velocity = Vector2(velocity.x * 0.25, minf(velocity.y, 0.0))
	animated_sprite.visible = true
	_play_anim_safe(&"death")
	_play_3d_animation("Death")
	if death_particles != null:
		death_particles.restart()
		death_particles.emitting = true
	hurt_box.set_deferred(&"monitoring", false)
	var tween := create_tween()
	tween.tween_property(animated_sprite, ^"modulate:a", 0.25, 0.55)
	await get_tree().create_timer(0.65, true, false, false).timeout
	if is_inside_tree():
		GameManager.finalize_game_over()


func bounce(impulse_y: float = -760.0) -> void:
	velocity.y = impulse_y
	_coyote_timer = 0.0
	_air_impulse_ready = true
	_has_air_dashed = false
	_tween_squash(Vector2(0.84, 1.18))


func bounce_from_stomp() -> void:
	bounce(_jump_velocity * 0.72)


func respawn_at_checkpoint() -> void:
	velocity = Vector2.ZERO
	_dodge_timer = 0.0
	_drop_through_timer = 0.0
	_attack_buffer_timer = 0.0
	_invincible_timer = 0.0
	collision_mask = DEFAULT_COLLISION_MASK
	animated_sprite.visible = true
	if GameManager.has_checkpoint:
		global_position = GameManager.checkpoint_position
	else:
		global_position = _spawn_position


func notify_coin_collected() -> void:
	coin_collected.emit()
	GameManager.add_relic(1)


func add_camera_shake(amount: float) -> void:
	_shake_strength = maxf(_shake_strength, amount)


func set_camera_limits(left: int, top: int, right: int, bottom: int) -> void:
	camera.limit_left = left
	camera.limit_top = top
	camera.limit_right = right
	camera.limit_bottom = bottom


func trigger_brief_hitstop(duration: float) -> void:
	Engine.time_scale = 0.08
	await get_tree().create_timer(duration, true, false, true).timeout
	if is_inside_tree():
		Engine.time_scale = 1.0


func _update_camera_shake(delta: float) -> void:
	if _shake_strength > 0.05:
		camera.offset = Vector2(
			randf_range(-_shake_strength, _shake_strength),
			randf_range(-_shake_strength, _shake_strength)
		)
		_shake_strength = move_toward(_shake_strength, 0.0, _shake_decay * delta)
	else:
		_shake_strength = 0.0
		camera.offset = Vector2.ZERO


func _tween_squash(target_scale: Vector2) -> void:
	visuals.scale = Vector2(_facing * target_scale.x, target_scale.y)
	var tween := create_tween()
	tween.tween_property(visuals, ^"scale", Vector2(_facing, 1.0), 0.12).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)


func _flash_hit() -> void:
	animated_sprite.modulate = Color(2.4, 0.35, 0.35, 1.0)
	var tween := create_tween()
	tween.tween_property(animated_sprite, ^"modulate", _base_modulate, 0.24)


func _on_hurt_box_area_entered(area: Area2D) -> void:
	if area.is_in_group(&"hazards"):
		take_damage(1, area.global_position)


func _on_hurt_box_body_entered(body: Node2D) -> void:
	if body.is_in_group(&"enemies"):
		if body.has_method(&"is_dead") and body.is_dead():
			return
		if velocity.y > 40.0 and global_position.y < body.global_position.y - 10.0 and body.has_method(&"stomp"):
			body.stomp()
			bounce_from_stomp()
			add_camera_shake(4.0)
			return
		take_damage(1, body.global_position)
	elif body.is_in_group(&"hazards"):
		take_damage(1, body.global_position)
