class_name CharacterData
extends Resource
## Data-driven playable character definition. Drop custom SpriteFrames and tuning values in .tres files.

@export var character_id: String = "spark"
@export var display_name: String = "Spark (Balanced)"
@export var description: String = "Balanced runner with crisp double jump and air dash."
@export var max_health: int = 3
@export var walk_speed: float = 310.0
@export var jump_velocity: float = -730.0
@export var double_jump_velocity: float = -670.0
@export var dash_speed: float = 640.0
@export var can_double_jump: bool = true
@export var can_dash: bool = true
@export var accent_color: Color = Color(0.45, 0.95, 0.55, 1.0)
@export var sprite_frames: SpriteFrames
@export var portrait_texture: Texture2D
@export var portrait_wounded_texture: Texture2D
@export var portrait_low_mind_texture: Texture2D
