extends Node
## Runtime drop-in bridge for Phase 2 gothic packs under assets/.
## Uses directory scanning (never hardcoding unverified paths) so placeholders run
## cleanly now and dropped packs wire in automatically without breaking collisions.

const THEME_PATH: String = "res://assets/art/ui/game_theme.tres"

var _audio_index: Dictionary = {}
var _hero_frames: SpriteFrames


func _ready() -> void:
	_apply_custom_font()
	_apply_dark_dwellers_ui()
	_index_audio_packs()


func _apply_dark_dwellers_ui() -> void:
	var pngs: Array[String] = _list_files_with_ext("res://assets/ui/dark_dwellers", [".png"])
	if pngs.is_empty() or not ResourceLoader.exists(THEME_PATH):
		return
	var theme := load(THEME_PATH) as Theme
	if theme == null:
		return
	var panel_path: String = _find_png_keyword(pngs, ["panel", "frame", "window", "box"])
	if not panel_path.is_empty():
		var tex := load(panel_path) as Texture2D
		if tex != null:
			var sb := StyleBoxTexture.new()
			sb.texture = tex
			sb.texture_margin_left = 8.0
			sb.texture_margin_top = 8.0
			sb.texture_margin_right = 8.0
			sb.texture_margin_bottom = 8.0
			sb.content_margin_left = 14.0
			sb.content_margin_top = 12.0
			sb.content_margin_right = 14.0
			sb.content_margin_bottom = 12.0
			theme.set_stylebox(&"panel", &"PanelContainer", sb)


func get_audio_override(sfx_id: String) -> String:
	return _audio_index.get(sfx_id, "")


func _apply_custom_font() -> void:
	var font_path: String = _find_first_file_matching("res://assets/fonts/gotfridus", [".ttf", ".otf"])
	if font_path.is_empty():
		font_path = _find_first_file_matching("res://assets/fonts/font_kit_3", [".ttf", ".otf"])
	if font_path.is_empty():
		return
	if not ResourceLoader.exists(font_path):
		return
	var font := load(font_path) as Font
	if font == null or not ResourceLoader.exists(THEME_PATH):
		return
	var theme := load(THEME_PATH) as Theme
	if theme != null:
		theme.default_font = font


func _index_audio_packs() -> void:
	_audio_index.clear()
	var pool: Array[String] = []
	pool.append_array(_list_files_with_ext("res://assets/audio/halloween_ui", [".ogg", ".wav", ".mp3"]))
	pool.append_array(_list_files_with_ext("res://assets/audio/church_sfx", [".ogg", ".wav", ".mp3"]))
	if pool.is_empty():
		return

	var rules: Dictionary = {
		"checkpoint": ["bell", "chime", "tolling"],
		"iron_gate": ["creak", "door", "gate"],
		"ui_pause": ["coffin", "knock"],
		"ui_confirm": ["organ", "bell"],
		"level_clear": ["organ", "bell"],
		"hurt": ["scream", "groan", "hurt"],
		"enemy_hit": ["slash", "hit", "impact"],
		"dodge": ["whoosh", "swoosh", "wind"],
	}

	for sfx_id: String in rules.keys():
		var keywords: Array = rules[sfx_id]
		var matched: String = _match_audio_pool(pool, keywords)
		if not matched.is_empty():
			_audio_index[sfx_id] = matched


func _match_audio_pool(pool: Array[String], keywords: Array) -> String:
	for kw_variant: Variant in keywords:
		var kw: String = str(kw_variant).to_lower()
		for path: String in pool:
			if path.get_file().to_lower().contains(kw) and ResourceLoader.exists(path):
				return path
	return ""


func try_apply_fantasy_knight(animated_sprite: AnimatedSprite2D) -> bool:
	if animated_sprite == null:
		return false
	if _hero_frames == null:
		_hero_frames = _build_fantasy_knight_frames()
	if _hero_frames == null:
		return false

	animated_sprite.sprite_frames = _hero_frames
	animated_sprite.scale = Vector2(1.45, 1.45)
	animated_sprite.position = Vector2(0.0, -58.0)
	if _hero_frames.has_animation(&"idle"):
		animated_sprite.play(&"idle")
	return true


func _build_fantasy_knight_frames() -> SpriteFrames:
	var dir_path: String = "res://assets/characters/fantasy_knight"
	var pngs: Array[String] = _list_files_with_ext(dir_path, [".png"])
	if pngs.is_empty():
		return null

	var idle_path: String = _find_png_keyword(pngs, ["_idle", "idle"])
	if idle_path.is_empty():
		return null

	var clip_map: Dictionary = {
		&"idle": ["_idle", "idle"],
		&"run": ["_run", "run"],
		&"jump": ["_jump", "jump"],
		&"fall": ["_fall", "fall"],
		&"dash": ["_dash", "dash"],
		&"roll": ["_roll", "roll"],
		&"attack_1": ["_attackno", "_attack.", "attack1", "attack"],
		&"attack_2": ["_attack2", "attack2", "_attackcombo"],
		&"attack_3": ["_attackcombo", "_attack2", "_attack"],
		&"shoot": ["_attackno", "_attack"],
		&"hurt": ["_hit", "hurt", "hit"],
		&"death": ["_death", "death"],
	}

	var frames := SpriteFrames.new()
	if frames.has_animation(&"default"):
		frames.remove_animation(&"default")

	for anim_name: StringName in clip_map.keys():
		var kws: Array = clip_map[anim_name]
		var strip_path: String = _find_png_keyword(pngs, kws)
		if strip_path.is_empty():
			strip_path = idle_path
		var tex := load(strip_path) as Texture2D
		if tex == null:
			continue

		var looping: bool = anim_name in [&"idle", &"run", &"fall"]
		var fps: float = 12.0 if anim_name in [&"run", &"dash", &"roll", &"attack_1", &"attack_2", &"attack_3"] else 8.0
		frames.add_animation(anim_name)
		frames.set_animation_loop(anim_name, looping)
		frames.set_animation_speed(anim_name, fps)

		var tex_w: int = tex.get_width()
		var tex_h: int = tex.get_height()
		var frame_w: int = 120 if (tex_w >= 120 and tex_w % 120 == 0) else tex_h
		frame_w = maxi(1, frame_w)
		var frame_count: int = maxi(1, tex_w / frame_w)
		for i: int in range(frame_count):
			var atlas := AtlasTexture.new()
			atlas.atlas = tex
			atlas.region = Rect2(i * frame_w, 0, frame_w, tex_h)
			frames.add_frame(anim_name, atlas)

	return frames


func try_apply_biome_background(level_index: int, parallax: ParallaxBackground) -> void:
	if parallax == null:
		return
	var folders: Array[String] = ["cemetery", "swamp", "church"]
	var folder: String = folders[clampi(level_index, 0, folders.size() - 1)]
	var dir_path: String = "res://assets/backgrounds/" + folder
	var pngs: Array[String] = _list_files_with_ext(dir_path, [".png"])
	if pngs.is_empty() and level_index == 0:
		pngs = _list_files_with_ext("res://assets/backgrounds/town", [".png"])
	if pngs.is_empty():
		return

	var bg_path: String = _find_png_keyword(pngs, ["back", "bg", "sky", "layer1"])
	if bg_path.is_empty():
		bg_path = pngs[0]
	var tex := load(bg_path) as Texture2D
	if tex == null:
		return

	var sprite_a := parallax.get_node_or_null(^"SkyLayer/SpriteA") as Sprite2D
	var sprite_b := parallax.get_node_or_null(^"SkyLayer/SpriteB") as Sprite2D
	if sprite_a != null:
		sprite_a.texture = tex
	if sprite_b != null:
		sprite_b.texture = tex


func try_apply_npc_sprite(npc_variant: int, animated_sprite: AnimatedSprite2D) -> bool:
	if animated_sprite == null:
		return false
	var pngs: Array[String] = _list_files_with_ext("res://assets/enemies/town", [".png"])
	if pngs.is_empty():
		pngs = _list_files_with_ext("res://assets/props/town", [".png"])
	var candidates: Array[String] = []
	for path: String in pngs:
		var lower: String = path.get_file().to_lower()
		if lower.contains("npc") or lower.contains("hat") or lower.contains("woman") or lower.contains("bearded") or lower.contains("old"):
			candidates.append(path)
	if candidates.is_empty():
		return false

	var chosen_path: String = candidates[posmod(npc_variant, candidates.size())]
	var tex := load(chosen_path) as Texture2D
	if tex == null:
		return false

	var frames := SpriteFrames.new()
	if frames.has_animation(&"default"):
		frames.remove_animation(&"default")
	frames.add_animation(&"idle")
	frames.set_animation_loop(&"idle", true)
	frames.set_animation_speed(&"idle", 6.0)

	var h: int = tex.get_height()
	var w: int = tex.get_width()
	var fw: int = h if (h > 0 and w >= h and w % h == 0) else mini(w, maxi(16, h))
	var count: int = maxi(1, w / maxi(1, fw))
	for i: int in range(count):
		var atlas := AtlasTexture.new()
		atlas.atlas = tex
		atlas.region = Rect2(i * fw, 0, fw, h)
		frames.add_frame(&"idle", atlas)

	animated_sprite.sprite_frames = frames
	animated_sprite.scale = Vector2(2.4, 2.4)
	animated_sprite.position = Vector2(0.0, -float(h) * 1.2)
	animated_sprite.play(&"idle")
	return true


func try_apply_enemy_sprite(biome_folder: String, keywords: Array, animated_sprite: AnimatedSprite2D, target_height_px: float = 54.0, default_anim: StringName = &"walk") -> bool:
	if animated_sprite == null:
		return false
	var dir_path: String = "res://assets/enemies/" + biome_folder
	var pngs: Array[String] = _list_files_with_ext(dir_path, [".png"])
	if pngs.is_empty():
		return false

	var chosen_path: String = _find_png_keyword(pngs, keywords)
	if chosen_path.is_empty():
		return false
	var tex := load(chosen_path) as Texture2D
	if tex == null:
		return false

	var frames := _slice_horizontal_sheet(tex, default_anim, 8.0, true)
	if frames == null:
		return false
	animated_sprite.sprite_frames = frames
	var h: float = float(maxi(1, tex.get_height()))
	var s: float = target_height_px / h
	animated_sprite.scale = Vector2(s, s)
	animated_sprite.position = Vector2(0.0, -target_height_px * 0.5)
	animated_sprite.play(default_anim)
	return true


func try_apply_executioner_boss(animated_sprite: AnimatedSprite2D) -> bool:
	if animated_sprite == null:
		return false
	var dir_path: String = "res://assets/enemies/executioner"
	var pngs: Array[String] = _list_files_with_ext(dir_path, [".png"])
	if pngs.is_empty():
		return false

	var idle_path: String = _find_png_keyword(pngs, ["idle", "summon", "attack"])
	if idle_path.is_empty():
		idle_path = pngs[0]

	var clip_map: Dictionary = {
		&"idle": ["idle"],
		&"attack": ["attack", "skill"],
		&"summon": ["summon", "idle"],
		&"death": ["death", "idle"],
	}
	var frames := SpriteFrames.new()
	if frames.has_animation(&"default"):
		frames.remove_animation(&"default")

	var first_h: int = 100
	for anim_name: StringName in clip_map.keys():
		var path: String = _find_png_keyword(pngs, clip_map[anim_name])
		if path.is_empty():
			path = idle_path
		var tex := load(path) as Texture2D
		if tex == null:
			continue
		first_h = maxi(16, tex.get_height())
		var looping: bool = (anim_name == &"idle")
		frames.add_animation(anim_name)
		frames.set_animation_loop(anim_name, looping)
		frames.set_animation_speed(anim_name, 9.0)
		var fw: int = 100 if (tex.get_width() >= 100 and tex.get_width() % 100 == 0) else first_h
		fw = maxi(1, fw)
		var count: int = maxi(1, tex.get_width() / fw)
		for i: int in range(count):
			var atlas := AtlasTexture.new()
			atlas.atlas = tex
			atlas.region = Rect2(i * fw, 0, fw, tex.get_height())
			frames.add_frame(anim_name, atlas)

	animated_sprite.sprite_frames = frames
	var s: float = 108.0 / float(first_h)
	animated_sprite.scale = Vector2(s, s)
	animated_sprite.position = Vector2(0.0, -54.0)
	if frames.has_animation(&"idle"):
		animated_sprite.play(&"idle")
	return true


func _slice_horizontal_sheet(tex: Texture2D, anim_name: StringName, fps: float, loop: bool) -> SpriteFrames:
	var frames := SpriteFrames.new()
	if frames.has_animation(&"default"):
		frames.remove_animation(&"default")
	frames.add_animation(anim_name)
	frames.set_animation_loop(anim_name, loop)
	frames.set_animation_speed(anim_name, fps)
	var h: int = maxi(1, tex.get_height())
	var w: int = maxi(1, tex.get_width())
	var fw: int = h if (w >= h and w % h == 0) else w
	if w > h and w % 48 == 0:
		fw = 48
	elif w > h and w % 32 == 0 and fw == w:
		fw = 32
	fw = maxi(1, fw)
	var count: int = maxi(1, w / fw)
	for i: int in range(count):
		var atlas := AtlasTexture.new()
		atlas.atlas = tex
		atlas.region = Rect2(i * fw, 0, fw, h)
		frames.add_frame(anim_name, atlas)
	return frames


func get_pack_status() -> Dictionary:
	return {
		"fantasy_knight": not _list_files_with_ext("res://assets/characters/fantasy_knight", [".png"]).is_empty(),
		"cemetery": not _list_files_with_ext("res://assets/backgrounds/cemetery", [".png"]).is_empty() or not _list_files_with_ext("res://assets/tilesets/cemetery_town", [".png"]).is_empty(),
		"town": not _list_files_with_ext("res://assets/backgrounds/town", [".png"]).is_empty(),
		"swamp": not _list_files_with_ext("res://assets/backgrounds/swamp", [".png"]).is_empty() or not _list_files_with_ext("res://assets/tilesets/swamp", [".png"]).is_empty(),
		"church": not _list_files_with_ext("res://assets/backgrounds/church", [".png"]).is_empty() or not _list_files_with_ext("res://assets/tilesets/church", [".png"]).is_empty(),
		"executioner": not _list_files_with_ext("res://assets/enemies/executioner", [".png"]).is_empty(),
		"dark_dwellers": not _list_files_with_ext("res://assets/ui/dark_dwellers", [".png"]).is_empty(),
		"fonts": not _find_first_file_matching("res://assets/fonts/gotfridus", [".ttf", ".otf"]).is_empty() or not _find_first_file_matching("res://assets/fonts/font_kit_3", [".ttf", ".otf"]).is_empty(),
		"halloween_props": not _list_files_with_ext("res://assets/props/halloween_119", [".png"]).is_empty(),
		"halloween_ui": not _audio_index.is_empty(),
	}


func _find_first_file_matching(dir_path: String, extensions: Array[String]) -> String:
	var files: Array[String] = _list_files_with_ext(dir_path, extensions)
	return files[0] if not files.is_empty() else ""


func _find_png_keyword(pngs: Array[String], keywords: Array) -> String:
	for kw_variant: Variant in keywords:
		var kw: String = str(kw_variant).to_lower()
		for path: String in pngs:
			if path.get_file().to_lower().contains(kw) and ResourceLoader.exists(path):
				return path
	return ""


func _list_files_with_ext(dir_path: String, extensions: Array[String]) -> Array[String]:
	var found: Array[String] = []
	var dir := DirAccess.open(dir_path)
	if dir == null:
		return found
	dir.list_dir_begin()
	var fname: String = dir.get_next()
	while not fname.is_empty():
		if not dir.current_is_dir() and not fname.begins_with("."):
			var clean_name: String = fname
			if clean_name.ends_with(".import"):
				clean_name = clean_name.trim_suffix(".import")
			elif clean_name.ends_with(".remap"):
				clean_name = clean_name.trim_suffix(".remap")
			var lower: String = clean_name.to_lower()
			for ext: String in extensions:
				if lower.ends_with(ext):
					var full: String = dir_path.path_join(clean_name)
					if not (full in found) and ResourceLoader.exists(full):
						found.append(full)
					break
		fname = dir.get_next()
	dir.list_dir_end()
	found.sort()
	return found
