class_name PlayerBullet
extends Area2D
## High-impact Flintlock / Arbalest projectile: breaks enemy shields and illuminates shadows.

var _velocity: Vector2 = Vector2.ZERO
var _gravity: float = 80.0
var _damage: int = 2
var _destroyed: bool = false

@onready var sprite := $Sprite2D as Sprite2D
@onready var trail := $TrailParticles as CPUParticles2D
@onready var lifetime_timer := $LifetimeTimer as Timer


func _ready() -> void:
	body_entered.connect(_on_body_entered)
	area_entered.connect(_on_area_entered)
	lifetime_timer.timeout.connect(_destroy)


func configure(initial_velocity: Vector2, weapon: WeaponData = null) -> void:
	_velocity = initial_velocity
	if weapon != null:
		_damage = weapon.damage
		_gravity = weapon.gravity_scale
		if is_node_ready():
			_apply_weapon_visuals(weapon)
		else:
			ready.connect(func() -> void: _apply_weapon_visuals(weapon), CONNECT_ONE_SHOT)


func _apply_weapon_visuals(weapon: WeaponData) -> void:
	if weapon.projectile_texture != null:
		sprite.texture = weapon.projectile_texture
	sprite.scale = Vector2(weapon.bullet_scale, weapon.bullet_scale)
	sprite.modulate = weapon.projectile_tint
	trail.color = weapon.projectile_tint
	sprite.rotation = _velocity.angle()


func _physics_process(delta: float) -> void:
	if _destroyed:
		return
	_velocity.y += _gravity * delta
	position += _velocity * delta
	sprite.rotation = _velocity.angle()


func _on_body_entered(body: Node2D) -> void:
	if _destroyed:
		return
	if body.has_method(&"shatter_guard"):
		body.shatter_guard()
	if body.has_method(&"take_damage"):
		body.take_damage(_damage, signf(_velocity.x))
		if body.is_in_group(&"enemies"):
			GameManager.spawn_floating_text(body.global_position + Vector2(0.0, -44.0), "-%d" % _damage, Color(1.0, 0.74, 0.36, 1.0))
			GameManager.spawn_hit_splatter(global_position, signf(_velocity.x), _damage >= 2)
	elif body.has_method(&"destroy"):
		body.destroy()
	_destroy()


func _on_area_entered(area: Area2D) -> void:
	if _destroyed:
		return
	if area.has_method(&"take_damage"):
		area.take_damage(_damage, signf(_velocity.x))
		_destroy()
	elif area.has_method(&"ignite"):
		area.ignite()
		_destroy()
	elif area.has_method(&"activate_lever"):
		area.activate_lever()
		_destroy()


func _destroy() -> void:
	if _destroyed:
		return
	_destroyed = true
	set_deferred(&"monitoring", false)
	sprite.hide()
	trail.emitting = false
	var tween := create_tween()
	tween.tween_interval(0.15)
	tween.tween_callback(queue_free)
