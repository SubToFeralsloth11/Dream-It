extends Node
## Scripted screenshot tour (needs a window). Saves PNGs to the folder given as --shots=<dir>
## (default user://shots). Run: ~/.agents/bin/heavy 300 godot --path . res://tools/capture.tscn -- --shots=/abs/dir

var main: Node
var out_dir := "user://shots"
var cine: Camera3D
var only := []

func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--shots="):
			out_dir = a.substr(8)
		if a.begins_with("--only="):
			only = a.substr(7).split(",")
	DirAccess.make_dir_recursive_absolute(out_dir if not out_dir.begins_with("user://") else ProjectSettings.globalize_path(out_dir))
	get_window().size = Vector2i(1600, 900)
	main = load("res://scenes/main.tscn").instantiate()
	add_child(main)
	cine = Camera3D.new()
	cine.fov = 62.0
	cine.far = 3000.0
	add_child(cine)
	_run.call_deferred()

func frames(n: int) -> void:
	for i in n:
		await get_tree().process_frame

func wait(t: float) -> void:
	await get_tree().create_timer(t).timeout

func want(name: String) -> bool:
	return only.is_empty() or only.has(name)

func snap(name: String) -> void:
	await RenderingServer.frame_post_draw
	var img := get_viewport().get_texture().get_image()
	var path := out_dir.path_join(name + ".png")
	if out_dir.begins_with("user://"):
		path = ProjectSettings.globalize_path(path)
	img.save_png(path)
	print("SHOT ", path)

func use_cine(from: Vector3, at: Vector3, fov := 62.0) -> void:
	cine.fov = fov
	cine.look_at_from_position(from, at, Vector3.UP)
	cine.current = true
	Game.hud.visible = false

func use_player(eye: Vector3, at: Vector3, hud := true) -> void:
	var pl = Game.player
	pl.global_position = eye - Vector3(0, pl.EYE, 0)
	var d := at - eye
	pl._yaw = atan2(-d.x, -d.z)
	pl._pitch = atan2(d.y, Vector2(d.x, d.z).length())
	pl.velocity = Vector3.ZERO
	pl.cam.current = true
	Game.hud.visible = hud

func spawn(id: String, pos: Vector3, rot := Basis.IDENTITY, size = null, mat := "") -> Assembly:
	return Assembly.spawn_part(Game.assemblies_root, id, Transform3D(rot, pos), size, mat)

func join_all(list: Array) -> Assembly:
	var host: Assembly = list[0]
	for i in range(1, list.size()):
		var b: Assembly = list[i]
		var pa: Part = host.parts[0]
		var pb: Part = b.parts[0]
		host.merge(b)
		host.add_link(pa, pb, "screw", pb.global_position, Vector3.DOWN)
	return host

func clear_builds() -> void:
	for x in Game.assemblies_root.get_children():
		x.queue_free()

func make_car(at: Vector3) -> Assembly:
	var chassis := spawn("plywood", at + Vector3(0, 0.55, 0), Basis.IDENTITY, Vector3(2.4, 0.04, 1.3))
	var parts := [chassis, spawn("driver_seat", at + Vector3(0.1, 1.05, 0), Basis(Vector3.UP, PI / 2.0))]
	for wp in [Vector3(-0.95, 0.38, -0.75), Vector3(0.95, 0.38, -0.75), Vector3(-0.95, 0.38, 0.75), Vector3(0.95, 0.38, 0.75)]:
		parts.append(spawn("wheel_car", at + wp, Basis(Vector3.UP, PI / 2.0)))
	parts.append(spawn("steering_wheel", at + Vector3(-0.45, 1.0, 0), Basis(Vector3.UP, PI / 2.0)))
	parts.append(spawn("headlight", at + Vector3(-1.15, 0.68, -0.45), Basis(Vector3.UP, PI / 2.0)))
	parts.append(spawn("headlight", at + Vector3(-1.15, 0.68, 0.45), Basis(Vector3.UP, PI / 2.0)))
	parts.append(spawn("thruster", at + Vector3(1.05, 0.8, 0), Basis(Vector3.UP, PI / 2.0)))
	parts.append(spawn("oak_beam", at + Vector3(0, 0.62, -0.6), Basis(Vector3.UP, 0), Vector3(2.4, 0.1, 0.1)))
	parts.append(spawn("oak_beam", at + Vector3(0, 0.62, 0.6), Basis(Vector3.UP, 0), Vector3(2.4, 0.1, 0.1)))
	var car := join_all(parts)
	for p in car.parts:
		if p.id == "plywood":
			p.set_paint(Game.paint_colors[0])
	return car

func make_plane(at: Vector3) -> Assembly:
	var body := spawn("plank_long", at + Vector3(0, 1.0, 0), Basis(Vector3.UP, PI / 2.0), Vector3(3.2, 0.12, 0.5))
	var parts := [body]
	parts.append(spawn("driver_seat", at + Vector3(0, 1.5, 0.2)))
	parts.append(spawn("wing_large", at + Vector3(0, 1.1, -0.3)))
	parts.append(spawn("propeller", at + Vector3(0, 1.0, -1.85)))
	parts.append(spawn("flap", at + Vector3(0, 1.1, 1.45)))
	parts.append(spawn("tail_fin", at + Vector3(0, 1.45, 1.4)))
	for x in [-0.6, 0.6]:
		parts.append(spawn("wheel_small", at + Vector3(x, 0.55, -0.6), Basis.IDENTITY))
	parts.append(spawn("wheel_small", at + Vector3(0, 0.6, 1.4)))
	var pl := join_all(parts)
	for p in pl.parts:
		if p.id == "plank_long":
			p.set_paint(Game.paint_colors[5])
	return pl

func make_boat(at: Vector3) -> Assembly:
	var parts := [spawn("boat_hull", at)]
	parts.append(spawn("bench_seat", at + Vector3(0, 0.05, 0.4)))
	parts.append(spawn("boat_motor", at + Vector3(0, 0.1, 1.45)))
	parts.append(spawn("flag", at + Vector3(0.4, 0.9, -0.9)))
	return join_all(parts)

func _run() -> void:
	await frames(20)
	if want("loading"):
		await snap("loading")
	while not main.loaded:
		await frames(5)
	if want("title"):
		await wait(2.5)
		await snap("title")
	main.play(false)
	await wait(2.0)
	var g: Node = main.garage
	if want("garage_wide"):
		use_cine(Vector3(12.5, 6.8, 15.5), Vector3(-2, 1.0, -9))
		await wait(0.5)
		await snap("garage_wide")
	if want("workbench"):
		use_player(Vector3(0.7, 1.62, -13.4), Vector3(0.6, 1.2, -16.6))
		await wait(0.8)
		await snap("workbench")
	if want("terminal"):
		use_player(Vector3(1.05, 1.45, -15.55), Vector3(1.05, 1.38, -16.44), true)
		await wait(0.6)
		await snap("terminal")
	if want("parts_lineup"):
		clear_builds()
		var ids := ["wheel_monster", "wheel_car", "wheel_kart", "jet_engine", "rocket", "propeller", "thruster", "hover_fan", "boat_motor", "driver_seat", "gyro", "crate", "barrel", "balloon"]
		for i in ids.size():
			spawn(ids[i], Vector3(-6.5 + i * 1.0, 0.8, -4.0 + (i % 2) * 1.2), Basis(Vector3.UP, 0.6))
		spawn("wing_large", Vector3(0, 0.3, -1.0))
		spawn("heli_rotor", Vector3(-4, 0.5, 1.0))
		spawn("boat_hull", Vector3(4, 0.4, 1.0))
		await wait(2.0)
		use_cine(Vector3(0, 3.4, 5.5), Vector3(0, 0.4, -2.5), 58.0)
		await wait(0.3)
		await snap("parts_lineup")
	if want("zero_g"):
		clear_builds()
		Game.set_build_mode(true)
		for i in 14:
			var ids := ["plank", "plank_long", "oak_beam", "plywood", "steel_sheet", "wheel_car", "thruster", "crate", "glass_pane", "steel_rod", "log", "propeller", "barrel", "wing_small"]
			var a := spawn(ids[i], Vector3(randf_range(-5, 5), randf_range(1.2, 5.5), randf_range(-7, 2)), Basis.from_euler(Vector3(randf() * 3, randf() * 3, randf() * 3)))
		await wait(3.0)
		use_player(Vector3(1.5, 3.0, 5.0), Vector3(0, 2.6, -3))
		await wait(0.6)
		await snap("zero_g")
	if want("grab_beam"):
		Game.set_build_mode(true)
		var a := spawn("plank_long", Vector3(0.3, 2.6, 0.5), Basis(Vector3.UP, 0.4))
		await wait(0.3)
		use_player(Vector3(1.8, 2.3, 4.0), Vector3(0.3, 2.6, 0.5), true)
		Game.player.select_slot(0)
		await wait(0.6)
		Input.action_press("primary")
		await frames(2)
		var t: Dictionary = Game.player.target
		if t.get("asm"):
			Game.player.tools._start_grab(t)
		await wait(0.7)
		await snap("grab_beam")
		Input.action_release("primary")
		await frames(3)
	if want("hammer"):
		Game.set_build_mode(false)
		clear_builds()
		await frames(2)
		var p1 := spawn("plank", Vector3(0, 0.05, 1.0))
		var p2 := spawn("plank", Vector3(0, 0.1, 1.0), Basis(Vector3.UP, PI / 2.0))
		await wait(1.0)
		Game.player.give_tool("hammer")
		use_player(Vector3(0.05, 1.05, 1.55), Vector3(0.0, 0.1, 1.0), true)
		await wait(0.8)
		Input.action_press("primary")
		await wait(0.4)
		await snap("hammer")
		Input.action_release("primary")
		await frames(3)
	if want("forge"):
		var bar := spawn("steel_bar", Vector3(-12.6, 1.0, -7.4), Basis(Vector3.UP, PI / 2.0))
		bar.parts[0].set_heat(0.9)
		bar.set_anchored(true)
		var bar2 := spawn("steel_rod", Vector3(-10.6, 0.95, -4.4))
		bar2.parts[0].set_heat(0.6)
		bar2.set_anchored(true)
		Game.player.give_tool("torch")
		use_player(Vector3(-9.0, 1.62, -4.2), Vector3(-12.4, 1.0, -7.0), true)
		await wait(1.0)
		await snap("forge")
	if want("pause"):
		use_player(Vector3(0.7, 1.62, -12.4), Vector3(0.6, 1.2, -16.6), true)
		await wait(0.3)
		Game.menus.open_pause()
		await wait(0.5)
		await snap("pause")
		Game.menus.close_all()
		await wait(0.2)
	if want("cutters"):
		use_cine(Vector3(7.0, 2.6, -5.0), Vector3(13.0, 0.9, -5.2), 60.0)
		await wait(0.4)
		await snap("cutters")
	if want("track"):
		clear_builds()
		Game.set_build_mode(false)
		await frames(2)
		var car := make_car(Vector3(0, 0.2, -2))
		await wait(0.6)
		main.test_trip("track")
		await wait(2.6)
		Game.player.sit(car.list("seat")[0])
		Input.action_press("move_forward")
		await wait(2.5)
		Game.hud.visible = true
		Game.player.cam.current = true
		await wait(0.1)
		await snap("drive_hud")
		Input.action_release("move_forward")
		var c := car.global_transform * car.center_of_mass
		var back := car.linear_velocity.normalized() if car.linear_velocity.length() > 1.0 else Vector3(-1, 0, 0)
		use_cine(c - back * 7.0 + Vector3(2.5, 2.6, 0), c, 60.0)
		await wait(0.1)
		await snap("track")
		Game.player.stand_up()
		use_cine(Game.DESERT_ORIGIN + Vector3(-150, 26, -200), Game.DESERT_ORIGIN + Vector3(0, 2, -350), 70.0)
		await wait(0.3)
		await snap("track_overview")
		use_cine(Game.DESERT_ORIGIN + Vector3(24, 9, 26), Game.DESERT_ORIGIN + Vector3(0, 3, 0), 62.0)
		await wait(0.3)
		await snap("hub")
		main.return_to_garage()
		await wait(2.4)
	if want("test_menu"):
		use_player(Vector3(0.0, 1.62, 9.0), Vector3(0, 1.5, 0), true)
		Game.menus.open_test_menu()
		await wait(0.6)
		await snap("test_menu")
		Game.menus.close_all()
		await wait(0.2)
	if want("runway"):
		clear_builds()
		await frames(2)
		var plane := make_plane(Vector3(0, 0.2, -2))
		await wait(0.6)
		main.test_trip("runway")
		await wait(2.4)
		var c := plane.global_transform * plane.center_of_mass
		use_cine(c + Vector3(-9, 3.2, 8), c + Vector3(6, 2, 0), 62.0)
		await wait(0.3)
		await snap("runway")
		main.return_to_garage()
		await wait(1.6)
	if want("beach"):
		clear_builds()
		await frames(2)
		var boat := make_boat(Vector3(0, 0.6, -2))
		await wait(0.6)
		main.test_trip("beach")
		await wait(1.5)
		boat.global_position = Game.DESERT_ORIGIN + Vector3(-153, 1.0, 412)
		boat.linear_velocity = Vector3.ZERO
		await wait(3.0)
		var c := boat.global_position
		use_cine(c + Vector3(16, 6.0, -22), c + Vector3(-4, 0, 2), 58.0)
		await wait(0.2)
		await snap("beach")
		main.return_to_garage()
		await wait(1.6)
	print("CAPTURE_DONE")
	DirAccess.remove_absolute(ProjectSettings.globalize_path("user://garage.json"))
	get_tree().quit()
