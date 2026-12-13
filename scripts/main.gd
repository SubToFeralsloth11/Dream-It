extends Node3D
## Boots the world (garage + far-away desert test site), the player and HUD, runs test trips
## (teleporting builds to the desert and back) and saves/loads the garage.

const SAVE_PATH := "user://garage.json"
const GARAGE_SPAWN := Vector3(0, 0.1, 9.5)

var world_env: WorldEnvironment
var sun: DirectionalLight3D
var garage: Node3D
var desert: Node3D
var player: CharacterBody3D
var hud: CanvasLayer
var _trip := {}          # Assembly -> Transform3D in the garage before the trip
var _autosave_t := 0.0
var _busy := false

func _ready() -> void:
	Game.main = self
	Game.assemblies_root = Node3D.new()
	Game.assemblies_root.name = "Builds"
	add_child(Game.assemblies_root)
	sun = DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-38, -55, 0)
	sun.light_color = Color(1.0, 0.93, 0.82)
	sun.light_energy = 1.4
	sun.shadow_enabled = true
	sun.directional_shadow_max_distance = 70.0
	add_child(sun)
	garage = preload("res://scripts/world/garage.gd").new()
	garage.name = "Garage"
	add_child(garage)
	desert = preload("res://scripts/world/desert.gd").new()
	desert.name = "Desert"
	add_child(desert)
	desert.position = Game.DESERT_ORIGIN
	desert.set_active(false)
	world_env = WorldEnvironment.new()
	world_env.environment = garage.make_environment()
	desert.make_environment()
	add_child(world_env)
	hud = preload("res://scripts/ui/hud.gd").new()
	add_child(hud)
	player = preload("res://scripts/player.gd").new()
	player.name = "Player"
	add_child(player)
	player.global_position = GARAGE_SPAWN
	player.spawn_point = GARAGE_SPAWN
	if FileAccess.file_exists(SAVE_PATH):
		load_garage(true)
	else:
		_starter_parts()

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
	if _autosave_t > 120.0 and Game.area == "garage":
		_autosave_t = 0.0
		save_garage(true)

func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_CLOSE_REQUEST and Game.area == "garage":
		save_garage(true)

# ------------------------------------------------------------------ test trips

func _garage_builds() -> Array:
	var out := []
	for a in Game.assemblies_root.get_children():
		if a is Assembly and not a.is_queued_for_deletion() and a.global_position.x < 2000.0:
			if a.parts.size() >= 2 or a.has_fn("seat"):
				out.append(a)
	return out

func test_trip(dest: String) -> void:
	if _busy or Game.area != "garage":
		return
	var builds := _garage_builds()
	if builds.is_empty():
		Game.notify("Nothing to test yet: join at least two parts together first (nails, screws or welds).", Color(1, 0.6, 0.4))
		Sfx.play("error", null, 0.0)
		return
	_busy = true
	player.tools.cancel()
	if player.seated:
		player.stand_up()
	Sfx.play("teleport", null, 0.0)
	await hud.fade(1.0, 0.45)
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
	var spawn: Transform3D = desert.global_transform * desert.spawns.get(dest, desert.spawns["desert"])
	var rot := Basis(Vector3.UP, -yaw)
	var lowest := INF
	var placed := []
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
		placed.append(a)
	# lift so the lowest part clears the ground
	for a: Assembly in placed:
		for p: Part in a.parts:
			lowest = minf(lowest, p.world_center().y - p.world_height() * 0.5)
	var lift: float = spawn.origin.y + 0.35 - lowest
	for a: Assembly in placed:
		a.global_position += Vector3(0, lift, 0)
		a.sleeping = false
	Game.set_area("desert")
	desert.set_active(true)
	garage.visible = false
	world_env.environment = desert.env
	sun.directional_shadow_max_distance = 220.0
	var side := spawn.basis.x.normalized()
	var back := spawn.basis.z.normalized()
	player.global_position = spawn.origin + side * 5.0 + back * 7.0 + Vector3(0, 0.5, 0)
	player.velocity = Vector3.ZERO
	player._yaw = atan2(-(spawn.origin - player.global_position).x, -(spawn.origin - player.global_position).z)
	player._pitch = -0.1
	player.spawn_point = player.global_position
	await get_tree().create_timer(0.15).timeout
	await hud.fade(0.0, 0.6)
	Game.notify("Welcome to the test site! Walk up to your build and press E on a seat to drive. G = back to garage.", Color(0.6, 1.0, 0.6))
	_busy = false

func return_to_garage() -> void:
	if _busy or Game.area != "desert":
		return
	_busy = true
	player.tools.cancel()
	if player.seated:
		player.stand_up()
	Sfx.play("teleport", null, 0.0)
	await hud.fade(1.0, 0.45)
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
	player.global_position = GARAGE_SPAWN
	player.velocity = Vector3.ZERO
	player._yaw = 0.0
	player.spawn_point = GARAGE_SPAWN
	await get_tree().create_timer(0.15).timeout
	await hud.fade(0.0, 0.6)
	Game.notify("Back in the garage. Your builds were returned where they stood.", Color(0.6, 0.9, 1.0))
	_busy = false

# ------------------------------------------------------------------ save / load

func save_garage(quiet := false) -> void:
	if Game.area != "garage":
		if not quiet:
			Game.notify("Save from the garage.", Color(1, 0.7, 0.4))
		return
	var data := {"version": 1, "build_mode": Game.build_mode, "tools": player.slots, "assemblies": []}
	for a in Game.assemblies_root.get_children():
		if a is Assembly and not a.is_queued_for_deletion() and not a.parts.is_empty():
			data.assemblies.append(a.to_dict())
	var f := FileAccess.open(SAVE_PATH, FileAccess.WRITE)
	if f == null:
		Game.notify("Could not save: " + error_string(FileAccess.get_open_error()), Color(1, 0.4, 0.4))
		return
	f.store_string(JSON.stringify(data))
	if not quiet:
		Game.notify("Garage saved (%d builds/parts)." % data.assemblies.size(), Color(0.6, 1.0, 0.6))

func load_garage(on_start := false) -> void:
	if Game.area != "garage":
		Game.notify("Load from the garage.", Color(1, 0.7, 0.4))
		return
	if not FileAccess.file_exists(SAVE_PATH):
		Game.notify("No saved garage yet (F5 saves).", Color(1, 0.7, 0.4))
		return
	var data = JSON.parse_string(FileAccess.get_file_as_string(SAVE_PATH))
	if not (data is Dictionary) or not data.has("assemblies"):
		Game.notify("Save file is unreadable; starting fresh.", Color(1, 0.5, 0.4))
		if on_start:
			_starter_parts()
		return
	player.tools.cancel()
	for a in Game.assemblies_root.get_children():
		a.queue_free()
	for d in data.assemblies:
		Assembly.from_dict(Game.assemblies_root, d)
	for t in data.get("tools", []):
		if not player.slots.has(t):
			player.slots.append(t)
	if data.get("build_mode", false) != Game.build_mode:
		Game.set_build_mode(data.get("build_mode", false))
	if not on_start:
		Game.notify("Garage loaded.", Color(0.6, 1.0, 0.6))
