extends Node3D

@export_enum("Idle", "Walk", "Attack", "Run", "Hit", "Death") var animation_name: String = "Idle"
@export var rotate_speed: float = 0.4

var _ap: AnimationPlayer = null
var _target: Node3D = null

func _ready() -> void:
    _ap = _find_animation_player(self)
    if _ap and _ap.has_animation(animation_name):
        _ap.play(animation_name)
    for c in get_children():
        if c is Node3D and not (c is Camera3D) and not (c is Light3D) and not (c is WorldEnvironment):
            _target = c as Node3D
            break

func _find_animation_player(n: Node) -> AnimationPlayer:
    if n is AnimationPlayer:
        return n as AnimationPlayer
    for c in n.get_children():
        var r = _find_animation_player(c)
        if r:
            return r
    return null

func play_animation(name: String) -> void:
    if _ap and _ap.has_animation(name):
        _ap.play(name)

func has_animation(name: String) -> bool:
    return _ap != null and _ap.has_animation(name)

func list_animations() -> PackedStringArray:
    if _ap:
        return _ap.get_animation_list()
    return PackedStringArray()

func _process(delta: float) -> void:
    if _target:
        _target.rotation.y += rotate_speed * delta