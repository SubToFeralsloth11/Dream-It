extends Node3D
## Boots the game: loading screen while the garage and far-away desert test site are built, title menu
## over a slow cinematic fly-by, then play. Runs test trips (builds teleport to the desert and back)
## and saves/loads the garage.

const SAVE_PATH := "user://garage.json"
const GARAGE_SPAWN := Vector3(0, 0.1, 9.5)
const DEST_NAMES := {"track": "RACE TRACK", "runway": "RUNWAY", "beach": "BEACH", "desert": "OPEN DESERT"}

var world_env: WorldEnvironment
var sun: DirectionalLight3D
var garage: Node3D
var desert: Node3D
var player: CharacterBody3D
var hud: CanvasLayer
var menus: CanvasLayer
var cine: Camera3D
var loaded := false
var playing := false
var dest := "desert"
var _trip := {}          # Assembly -> Transform3D in the garage before the trip
var _autosave_t := 0.0
var _busy := false
var _orbit := 0.0

func _ready() -> void:
	Game.main = self
	menus = preload("res://scripts/ui/menus.gd").new()
	add_child(menus)
	menus.show_loading("BUILDING YOUR WORKSHOP")
	menus.title_choice.connect(_on_title_choice)
	await get_tree().process_frame
	Game.assemblies_root = Node3D.new()
	Game.assemblies_root.name = "Builds"
	add_child(Game.assemblies_root)
	sun = DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-38, -55, 0)
	sun.light_color = Color(1.0, 0.93, 0.82)
	sun.light_energy = 1.4
	sun.shadow_enabled = true
	sun.directional_shadow_max_distance = 70.0
	sun.light_energy = 1.4
	add_child(sun)
	menus.set_progress(0.1, "Pouring the concrete floor...")
	await get_tree().process_frame
	garage = preload("res://scripts/world/garage.gd").new()
	garage.name = "Garage"
	add_child(garage)
	menus.set_progress(0.4, "Raising the desert test site...")
	await get_tree().process_frame
	desert = preload("res://scripts/world/desert.gd").new()
	desert.name = "Desert"
	desert.position = Game.DESERT_ORIGIN
	add_child(desert)
	desert.set_active(false)
	world_env = WorldEnvironment.new()
	world_env.environment = garage.make_environment()
	desert.make_environment()
	add_child(world_env)
	hud = preload("res://scripts/ui/hud.gd").new()
	add_child(hud)
	hud.visible = false
	player = preload("res://scripts/player.gd").new()
	player.name = "Player"
	add_child(player)
	player.global_position = GARAGE_SPAWN
	player.spawn_point = GARAGE_SPAWN
	player.input_locked = true
	cine = Camera3D.new()
	cine.fov = 60.0
	cine.far = 3000.0
	add_child(cine)
	# warm every part model so the first order never hitches
	var ids := Catalog.ITEMS.keys()
	for i in ids.size():
		var d: Dictionary = Catalog.ITEMS[ids[i]]
		if d.has("model"):
			Look.model(d.model).free()
		if i % 8 == 0:
			menus.set_progress(0.6 + 0.35 * i / ids.size(), "Stocking the parts dispenser: %s" % d.name)
			await get_tree().process_frame
	menus.set_progress(1.0, "Ready.")
	menus.apply_settings()
	await get_tree().create_timer(0.3).timeout
	loaded = true
	_start_title()

# ------------------------------------------------------------------ title + play

func _start_title() -> void:
	cine.current = true
	menus.hide_loading()
	menus.show_title(FileAccess.file_exists(SAVE_PATH))

func _on_title_choice(choice: String) -> void:
	play(choice == "continue")

## Leaves the title screen. Loads the saved garage when `continue_save`, else a fresh starter garage.
func play(continue_save: bool) -> void:
	if playing:
		return
	menus.hide_title()
	if continue_save and FileAccess.file_exists(SAVE_PATH):
		load_garage(true)
	else:
		for a in Game.assemblies_root.get_children():
			a.queue_free()
		if Game.build_mode:
			Game.set_build_mode(false)
		Game.jobs_done.clear()
		hud.refresh_jobs()
		_starter_parts()
	playing = true
	# glide the cinematic camera into the player's eyes
	var to: Transform3D = player.cam.global_transform
	var tw := create_tween().set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN_OUT)
	tw.tween_property(cine, "global_transform", to, 1.1)
	tw.parallel().tween_property(cine, "fov", player.cam.fov, 1.1)
	await tw.finished
	player.cam.current = true
	hud.visible = true
	player.input_locked = false
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	Game.notify("Welcome to your workshop! Order parts at the terminal on the bench, then hit the red BUILD button.", UIKit.CYAN)

func _process(delta: float) -> void:
	if not loaded or playing:
		return
	_orbit += delta * 0.07
	var c := Vector3(0, 2.2, -5.0)
	var p := c + Vector3(sin(_orbit) * 11.0, 2.6 + sin(_orbit * 0.7) * 0.8, cos(_orbit) * 11.0)
	cine.look_at_from_position(p, Vector3(0, 1.6, -7.0), Vector3.UP)

func _starter_parts() -> void:
	# a little pile of stock by the bench so there is something to play with right away
	var spots := [["plank", Vector3(-3.2, 0.1, -12.5), 0.0], ["plank", Vector3(-3.2, 0.15, -12.2), 8.0], ["plank", Vector3(-3.1, 0.2, -11.9), -5.0],
		["oak_beam", Vector3(3.0, 0.1, -12.4), 80.0], ["steel_bar", Vector3(-12.0, 1.0, -6.0), 0.0], ["driver_seat", Vector3(2.2, 0.5, -9.0), 180.0],
		["wheel_car", Vector3(4.0, 0.4, -9.5), 0.0], ["wheel_car", Vector3(4.8, 0.4, -9.5), 0.0], ["plywood", Vector3(-1.5, 0.05, -9.0), 15.0]]
	for s in spots:
		var xf := Transform3D(Basis(Vector3.UP, deg_to_rad(s[2])), s[1])
		Assembly.spawn_part(Game.assemblies_root, s[0], xf)

func _physics_process(delta: float) -> void:
	_autosave_t += delta
	if playing and _autosave_t > 120.0 and Game.area == "garage":
		_autosave_t = 0.0
		save_garage(true)

func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_CLOSE_REQUEST and playing and Game.area == "garage":
		save_garage(true)

# ------------------------------------------------------------------ test trips

func _garage_builds() -> Array:
	var out := []
	for a in Game.assemblies_root.get_children():
		if a is Assembly and not a.is_queued_for_deletion() and a.global_position.x < 2000.0:
			if a.parts.size() >= 2 or a.has_fn("seat"):
				out.append(a)
	return out

static func build_kind(a: Assembly) -> String:
	if a.has_fn("rocket") and not a.has_fn("wing"):
		return "Rocket"
	if a.has_fn("wing") and (a.has_fn("propeller") or a.has_fn("jet") or a.has_fn("thruster")):
		return "Plane"
	if a.has_fn("rotor") or a.has_fn("hover"):
		return "Copter"
	if a.has_fn("boat_motor") or a.parts.any(func(p): return p.id == "boat_hull"):
		return "Boat"
	if a.has_fn("wheel"):
		return "Car" if a.list("wheel").size() >= 3 else "Cart"
	if a.has_fn("balloon"):
		return "Airship"
	if a.has_fn("thruster") or a.has_fn("jet"):
		return "Jet sled"
	if a.parts.any(func(p): return p.id in ["door", "window_frame"]):
		return "House"
	return "Build"

func garage_builds_summary() -> Array:
	var out := []
	for a in _garage_builds():
		out.append("%s (%d parts, %d kg)" % [build_kind(a), a.parts.size(), int(a.mass)])
	return out

func test_dest_name() -> String:
	return DEST_NAMES.get(dest, "DESERT")

func test_trip(to: String) -> void:
	if _busy or Game.area != "garage":
		return
	var builds := _garage_builds()
	if builds.is_empty():
		Game.notify("Nothing to test yet: join at least two parts together first (nails, screws or welds).", UIKit.RED)
		Sfx.play("error", null, 0.0)
		return
	_busy = true
	dest = to
	Game.event("test")
	player.tools.cancel()
	if player.seated:
		player.stand_up()
	Sfx.play("teleport", null, 0.0)
	player.input_locked = true
	await menus.show_transition("TRAVELLING TO THE TEST SITE", DEST_NAMES.get(to, "DESERT"), to)
	_trip.clear()
	# group bounds + orientation: line the first seat up with the spawn heading
	var center := Vector3.ZERO
	for a in builds:
		center += a.global_position
		_trip[a] = a.global_transform
	center /= builds.size()
	var yaw := 0.0
	for a in builds:
		var seats: Array = a.seats()
		if not seats.is_empty():
			var f: Vector3 = -seats[0].global_transform.basis.z
			yaw = atan2(-f.x, -f.z)
			break
	var spawn: Transform3D = desert.global_transform * desert.spawns.get(to, desert.spawns["desert"])
	var rot := Basis(Vector3.UP, -yaw)
	var lowest := INF
	for a: Assembly in builds:
		var rel := a.global_transform
		rel.origin -= center
		var xf := Transform3D(spawn.basis * rot, Vector3.ZERO) * rel
		xf.origin += spawn.origin
		a.global_transform = xf
		a.linear_velocity = Vector3.ZERO
		a.angular_velocity = Vector3.ZERO
		if a.anchored:
			a.set_anchored(false)
	for a: Assembly in builds:
		for p: Part in a.parts:
			lowest = minf(lowest, p.world_center().y - p.world_height() * 0.5)
	var lift: float = spawn.origin.y + 0.35 - lowest
	for a: Assembly in builds:
		a.global_position += Vector3(0, lift, 0)
		a.sleeping = false
	Game.set_area("desert")
	desert.set_active(true)
	garage.visible = false
	world_env.environment = desert.env
	sun.directional_shadow_max_distance = 220.0
	sun.light_energy = 1.15
	var side := spawn.basis.x.normalized()
	var back := spawn.basis.z.normalized()
	player.global_position = spawn.origin + side * 5.0 + back * 7.0 + Vector3(0, 0.5, 0)
	player.velocity = Vector3.ZERO
	var look := spawn.origin - player.global_position
	player._yaw = atan2(-look.x, -look.z)
	player._pitch = -0.1
	player.spawn_point = player.global_position
	await get_tree().create_timer(0.25).timeout
	await menus.hide_transition()
	player.input_locked = false
	Game.notify("Welcome to the %s! Walk up to your build and press E on a seat to drive. G = back to the garage." % DEST_NAMES.get(to, "test site").to_lower(), UIKit.GREEN)
	_busy = false

func return_to_garage() -> void:
	if _busy or Game.area != "desert":
		return
	_busy = true
	player.tools.cancel()
	if player.seated:
		player.stand_up()
	Sfx.play("teleport", null, 0.0)
	player.input_locked = true
	await menus.show_transition("HEADING HOME", "THE GARAGE", "garage")
	var k := 0
	for a in Game.assemblies_root.get_children():
		if not (a is Assembly) or a.global_position.x < 2000.0:
			continue
		if _trip.has(a):
			a.global_transform = _trip[a]
		else:
			a.global_transform = Transform3D(Basis.IDENTITY, Vector3(-4.0 + (k % 5) * 2.0, 1.0 + (k / 5) * 0.8, -6.0))
			k += 1
		a.linear_velocity = Vector3.ZERO
		a.angular_velocity = Vector3.ZERO
		a.sleeping = false
		for p: Part in a.parts:
			p.set_heat(0.0)
	_trip.clear()
	Game.set_area("garage")
	desert.set_active(false)
	garage.visible = true
	world_env.environment = garage.env
	sun.directional_shadow_max_distance = 70.0
	sun.light_energy = 1.4
	player.global_position = GARAGE_SPAWN
	player.velocity = Vector3.ZERO
	player._yaw = 0.0
	player.spawn_point = GARAGE_SPAWN
	await get_tree().create_timer(0.25).timeout
	await menus.hide_transition()
	player.input_locked = false
	Game.notify("Back in the garage. Your builds were returned where they stood.", UIKit.CYAN)
	_busy = false

# ------------------------------------------------------------------ save / load

func save_garage(quiet := false) -> void:
	if Game.area != "garage":
		if not quiet:
			Game.notify("Save from the garage.", UIKit.AMBER)
		return
	var data := {"version": 1, "build_mode": Game.build_mode, "tools": player.slots, "jobs": Game.jobs_done.keys(), "assemblies": []}
	for a in Game.assemblies_root.get_children():
		if a is Assembly and not a.is_queued_for_deletion() and not a.parts.is_empty():
			data.assemblies.append(a.to_dict())
	var f := FileAccess.open(SAVE_PATH, FileAccess.WRITE)
	if f == null:
		Game.notify("Could not save: " + error_string(FileAccess.get_open_error()), UIKit.RED)
		return
	f.store_string(JSON.stringify(data))
	if not quiet:
		Game.notify("Garage saved (%d builds and parts)." % data.assemblies.size(), UIKit.GREEN)

func load_garage(quiet := false) -> void:
	if Game.area != "garage":
		Game.notify("Load from the garage.", UIKit.AMBER)
		return
	if not FileAccess.file_exists(SAVE_PATH):
		Game.notify("No saved garage yet (F5 saves).", UIKit.AMBER)
		return
	var data = JSON.parse_string(FileAccess.get_file_as_string(SAVE_PATH))
	if not (data is Dictionary) or not data.has("assemblies"):
		Game.notify("Save file is unreadable; starting fresh.", UIKit.RED)
		_starter_parts()
		return
	player.tools.cancel()
	for a in Game.assemblies_root.get_children():
		a.queue_free()
	for d in data.assemblies:
		Assembly.from_dict(Game.assemblies_root, d)
	Game.jobs_done.clear()
	for j in data.get("jobs", []):
		Game.jobs_done[j] = true
	if Game.hud:
		Game.hud.refresh_jobs()
	for t in data.get("tools", []):
		if not player.slots.has(t):
			player.slots.append(t)
			garage.hide_bench_tool(t)
	if data.get("build_mode", false) != Game.build_mode:
		Game.set_build_mode(data.get("build_mode", false))
	if not quiet:
		Game.notify("Garage loaded.", UIKit.GREEN)
