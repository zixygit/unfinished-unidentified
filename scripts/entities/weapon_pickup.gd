class_name WeaponPickup
extends Area2D
## Collectible weapon upgrade that unlocks and equips a WeaponData resource.

@export var weapon: WeaponData

var _collected: bool = false
var _base_y: float = 0.0
var _time: float = 0.0

@onready var sprite := $Sprite2D as Sprite2D
@onready var label := $Label as Label
@onready var particles := $PickupParticles as CPUParticles2D


func _ready() -> void:
	_base_y = sprite.position.y
	body_entered.connect(_on_body_entered)
	if weapon != null:
		if weapon.icon_texture != null:
			sprite.texture = weapon.icon_texture
		label.text = weapon.display_name


func _process(delta: float) -> void:
	if _collected:
		return
	_time += delta * 3.5
	sprite.position.y = _base_y + sin(_time) * 5.0


func _on_body_entered(body: Node2D) -> void:
	if _collected or not body.is_in_group(&"player"):
		return
	_collected = true
	set_deferred(&"monitoring", false)
	if weapon != null:
		GameManager.unlock_weapon(weapon, true)
	GameManager.add_score(200)
	AudioManager.play_sfx("powerup")
	particles.restart()
	particles.emitting = true
	var tween := create_tween()
	tween.tween_property(sprite, ^"position:y", _base_y - 30.0, 0.3)
	tween.parallel().tween_property(sprite, ^"modulate:a", 0.0, 0.3)
	tween.parallel().tween_property(label, ^"modulate:a", 0.0, 0.3)
	tween.tween_interval(0.2)
	tween.tween_callback(queue_free)
