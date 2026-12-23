class_name WeaponData
extends Resource
## Data-driven weapon definition. Create or duplicate .tres resources to add custom weapons and projectiles.

@export var weapon_id: String = "blaster"
@export var display_name: String = "Pulse Blaster"
@export var damage: int = 1
@export var fire_cooldown: float = 0.25
@export var bullet_speed: float = 860.0
@export var gravity_scale: float = 160.0
@export var pellet_count: int = 1
@export var spread_degrees: float = 0.0
@export var bullet_scale: float = 0.45
@export var projectile_tint: Color = Color(1.0, 0.95, 0.55, 1.0)
@export var sfx_id: String = "shoot"
@export var projectile_texture: Texture2D
@export var icon_texture: Texture2D
