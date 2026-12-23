class_name SpringPad
extends Area2D
## Bounce pad that launches the player high and recharges air mobility.

@export var launch_velocity: float = -1020.0

@onready var sprite_idle := $SpriteIdle as Sprite2D
@onready var sprite_sprung := $SpriteSprung as Sprite2D

var _cooldown: float = 0.0


func _ready() -> void:
	body_entered.connect(_on_body_entered)
	sprite_idle.visible = true
	sprite_sprung.visible = false


func _process(delta: float) -> void:
	if _cooldown > 0.0:
		_cooldown = maxf(0.0, _cooldown - delta)


func _on_body_entered(body: Node2D) -> void:
	if _cooldown > 0.0 or not body.is_in_group(&"player"):
		return
	if body.has_method(&"bounce"):
		_cooldown = 0.18
		body.bounce(launch_velocity)
		AudioManager.play_sfx("double_jump", 1.45)
		sprite_idle.visible = false
		sprite_sprung.visible = true
		var tween := create_tween()
		tween.tween_interval(0.22)
		tween.tween_callback(func() -> void:
			sprite_idle.visible = true
			sprite_sprung.visible = false
		)
