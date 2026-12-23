class_name PendulumBlade
extends Node2D
## Swinging guillotine pendulum hazard that sweeps rhythmically across crypt corridors.

@export var swing_angle_deg: float = 68.0
@export var swing_speed: float = 2.1
@export var phase_offset: float = 0.0

var _time: float = 0.0

@onready var pivot := $Pivot as Node2D
@onready var blade_area := $Pivot/BladeArea as Area2D


func _ready() -> void:
	_time = phase_offset
	blade_area.add_to_group(&"hazards")


func _physics_process(delta: float) -> void:
	_time += delta * swing_speed
	pivot.rotation = deg_to_rad(sin(_time) * swing_angle_deg)
