class_name GothicAtmosphere
extends CanvasLayer
## Post-processing CanvasLayer applying warm parchment grading, film grain,
## and a claustrophobic vignette driven by the player's Torchlight / Mind level.

@onready var overlay := $ShaderRect as ColorRect

var _material: ShaderMaterial


func _ready() -> void:
	_material = overlay.material as ShaderMaterial
	GameManager.torch_changed.connect(_on_torch_changed)
	_on_torch_changed(GameManager.torchlight, GameManager.max_torchlight)


func _on_torch_changed(current: float, max_val: float) -> void:
	if _material == null or max_val <= 0.0:
		return
	var ratio: float = clampf(current / max_val, 0.0, 1.0)
	var despair: float = 1.0 - ratio
	_material.set_shader_parameter(&"despair_amount", despair)
