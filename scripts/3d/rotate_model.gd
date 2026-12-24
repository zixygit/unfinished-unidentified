extends Node3D

@export var target_name: String = ""
@export var speed: float = 0.6

var _target: Node3D

func _ready() -> void:
    if target_name != "":
        _target = get_node_or_null(target_name) as Node3D
    else:
        for c in get_children():
            if c is Node3D and not (c is Camera3D) and not (c is Light3D) and not (c is WorldEnvironment):
                _target = c as Node3D
                break

func _process(delta: float) -> void:
    if _target:
        _target.rotation.y += speed * delta