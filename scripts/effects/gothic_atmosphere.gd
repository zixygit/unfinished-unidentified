class_name GothicAtmosphere
extends CanvasLayer
## Post-processing CanvasLayer applying warm parchment grading, film grain,
## and a claustrophobic vignette driven by the player's Torchlight / Mind level.

@onready var overlay := $ShaderRect as ColorRect

var _material: ShaderMaterial
var _trauma: float = 0.0
var _last_health: int = -1


func _ready() -> void:
	_material = overlay.material as ShaderMaterial
	_last_health = GameManager.health
	GameManager.torch_changed.connect(_on_torch_changed)
	GameManager.health_changed.connect(_on_health_changed)
	GameManager.affliction_changed.connect(_on_affliction_changed)
	GameManager.boss_started.connect(_on_boss_started)
	_on_torch_changed(GameManager.torchlight, GameManager.max_torchlight)


func _process(delta: float) -> void:
	if _trauma > 0.001 and _material != null:
		_trauma = maxf(0.0, _trauma - delta * 2.2)
		_material.set_shader_parameter(&"trauma_flash", _trauma)


func pulse_trauma(intensity: float = 0.85) -> void:
	_trauma = maxf(_trauma, clampf(intensity, 0.0, 1.0))
	if _material != null:
		_material.set_shader_parameter(&"trauma_flash", _trauma)


func _on_health_changed(current: int, _max_hp: int) -> void:
	if _last_health >= 0 and current < _last_health:
		pulse_trauma(0.95)
	_last_health = current


func _on_affliction_changed(afflicted: bool) -> void:
	if afflicted:
		pulse_trauma(0.65)


func _on_boss_started(_boss_name: String, _hp: int, _max_hp: int) -> void:
	pulse_trauma(0.6)


func _on_torch_changed(current: float, max_val: float) -> void:
	if _material == null or max_val <= 0.0:
		return
	var ratio: float = clampf(current / max_val, 0.0, 1.0)
	var despair: float = 1.0 - ratio
	_material.set_shader_parameter(&"despair_amount", despair)
