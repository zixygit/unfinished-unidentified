class_name EnemyProjectile
extends Area2D
## Occult bolt fired by Cultist Acolytes or The Penitent Warden.
## Can be deflected back at enemies with the player's melee slash!

var _velocity: Vector2 = Vector2.ZERO
var _destroyed: bool = false
var _deflected: bool = false

@onready var sprite := $Sprite2D as Sprite2D
@onready var lifetime_timer := $LifetimeTimer as Timer


func _ready() -> void:
	add_to_group(&"hazards")
	body_entered.connect(_on_body_entered)
	lifetime_timer.timeout.connect(_destroy)


func launch(vel: Vector2) -> void:
	_velocity = vel


func is_deflected() -> bool:
	return _deflected


func deflect(new_vel: Vector2) -> void:
	_deflected = true
	remove_from_group(&"hazards")
	collision_layer = 0
	collision_mask = 18
	_velocity = new_vel
	sprite.modulate = Color(0.98, 0.86, 0.35, 1.0)
	lifetime_timer.start(2.0)


func _physics_process(delta: float) -> void:
	if _destroyed:
		return
	position += _velocity * delta
	sprite.rotation -= 12.0 * delta


func _on_body_entered(body: Node2D) -> void:
	if _destroyed:
		return
	if _deflected:
		if body.is_in_group(&"enemies") and body.has_method(&"take_damage"):
			body.take_damage(3, signf(_velocity.x), false)
			_destroy()
		elif not body.is_in_group(&"player"):
			_destroy()
	else:
		if body.is_in_group(&"player") and body.has_method(&"take_damage"):
			body.take_damage(1, global_position)
			_destroy()
		elif not body.is_in_group(&"enemies"):
			_destroy()


func _destroy() -> void:
	if _destroyed:
		return
	_destroyed = true
	set_deferred(&"monitoring", false)
	queue_free()
