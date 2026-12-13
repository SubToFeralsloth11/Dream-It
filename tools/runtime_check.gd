extends Node
## Headless gameplay smoke run: boots the main scene and drives the core loop end to end
## (zero-g toggle, ordering, joining, cutting, cutters, forge heat + bending, driving a car at the
## test track, flying a hover drone, floating a boat, save/load). Prints PASS/FAIL lines.
## Run: ~/.agents/bin/gt godot . -- --headless res://tools/runtime_check.tscn

var main: Node
var fails := 0

func _ready() -> void:
	main = load("res://scenes/main.tscn").instantiate()
	add_child(main)
	_run.call_deferred()

func check(ok: bool, what: String) -> void:
	print(("PASS " if ok else "FAIL ") + what)
	if not ok:
		fails += 1

func frames(n: int) -> void:
	for i in n:
		await get_tree().physics_frame

func asm_with(id: String) -> Assembly:
	for a in Game.assemblies_root.get_children():
		if a is Assembly and not a.is_queued_for_deletion():
			for p in a.parts:
				if p.id == id:
					return a
	return null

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

func _run() -> void:
	while not main.loaded:
		await frames(5)
	main.play(false)
	await frames(90)
	var g: Node = main.garage
	var pl = main.player
	check(Game.player != null and Game.hud != null, "boot: player + hud")
	# zero-g
	Game.set_build_mode(true)
	await frames(10)
	check(Game.gravity_at(Vector3.ZERO) == 0.0, "build mode: zero gravity in garage")
	check(Game.gravity_at(Game.DESERT_ORIGIN) > 9.0, "desert keeps gravity in build mode")
	pl.velocity = Vector3.ZERO
	Input.action_press("move_forward")
	await frames(30)
	Input.action_release("move_forward")
	check(pl.velocity.length() > 1.0, "zero-g swim moves the player (%.2f m/s)" % pl.velocity.length())
	# order from the terminal -> pipe delivery
	var before: int = Game.assemblies_root.get_child_count()
	g.terminal._order("thruster")
	g.terminal._order("plank")
	await frames(300)
	check(asm_with("thruster") != null, "pipe delivered a thruster")
	check(Game.assemblies_root.get_child_count() >= before + 2, "pipe delivered queued orders")
	# floating stays put in zero-g after release
	var t: Assembly = asm_with("thruster")
	if t:
		t.linear_velocity = Vector3.ZERO
		var p0 := t.global_position
		await frames(60)
		check(t.global_position.distance_to(p0) < 0.3, "released part hangs in zero-g")
	# join + saw cut
	var a := spawn("plank", Vector3(0, 3, 0))
	var b := spawn("plank", Vector3(0, 3.04, 0), Basis(Vector3.UP, PI / 2.0))
	var pb: Part = b.parts[0]
	var j := join_all([a, b])
	check(j.parts.size() == 2 and not is_instance_valid(b) or b.is_queued_for_deletion(), "screw joins two planks into one body")
	var cut_target := spawn("plank_long", Vector3(3, 3, 0))
	var pieces: Array = preload("res://scripts/tools.gd").cut_part(cut_target.parts[0], 0.4)
	await frames(2)
	check(pieces.size() == 2 and absf(pieces[0].size.x + pieces[1].size.x - 2.4) < 0.01, "saw cuts a long plank into two")
	check(pieces[0].get_parent() != pieces[1].get_parent(), "cut pieces separate into two bodies")
	# crowbar: unfasten splits
	var n: int = j.unfasten(pb)
	await frames(2)
	check(n == 1 and j.parts.size() == 1, "crowbar unfasten splits the build")
	# wood cutter: load an oak beam, cut a plank
	var wc: Node = null
	for c in g.get_children():
		if c.get("kind") == "wood":
			wc = c
	var beam := spawn("oak_beam", Vector3(10, 3, -8))
	wc._on_intake(beam)
	await frames(40)
	check(wc._stock > 0.0, "wood cutter accepts an oak beam")
	wc._shape = 0
	wc._len = 0.8
	wc._cut()
	await frames(140)
	var oak_plank := false
	for x in Game.assemblies_root.get_children():
		if x is Assembly and x.parts.size() == 1 and x.parts[0].id == "plank" and x.parts[0].def.mat == "oak":
			oak_plank = true
	check(oak_plank, "wood cutter outputs an oak plank")
	# forge heat + bend
	var bar := spawn("steel_bar", Vector3(0, 3, 4))
	var bp: Part = bar.parts[0]
	bp.set_heat(0.8)
	bar.bend_part(bp, 30.0)
	await frames(2)
	check(absf(bp.bend - 30.0) < 0.1 and bp.shapes.size() > 1, "hot bar bends (mesh + collision rebuilt)")
	# beam grabber with Q grid snap: released part lands on the 5 cm grid
	pl.global_position = Vector3(0, 2.0, 6.0)
	pl._yaw = 0.0
	pl._pitch = 0.0
	pl.velocity = Vector3.ZERO
	pl.select_slot(0)
	var sp := spawn("plank", Vector3(0.013, 2.0 + pl.EYE, 3.0))
	await frames(20)
	check(pl.target.get("asm") == sp, "aim finds the floating plank")
	Input.action_press("primary")
	Input.action_press("snap")
	await frames(60)
	Input.action_release("primary")
	await frames(2)
	Input.action_release("snap")
	var so: Vector3 = sp.global_position
	var on_grid := so.distance_to(so.snapped(Vector3.ONE * 0.05)) < 0.002
	check(on_grid, "Q grid snap places the part on the 5 cm grid (%s)" % str(so))
	# gravity back on
	Game.set_build_mode(false)
	await frames(10)
	check(Game.gravity_at(Vector3.ZERO) > 9.0, "gravity restored")
	# --- build a car: plywood chassis, seat, 4 wheels
	for x in Game.assemblies_root.get_children():
		x.queue_free()
	await frames(2)
	var chassis := spawn("plywood", Vector3(0, 1.0, 0), Basis.IDENTITY, Vector3(2.2, 0.04, 1.3))
	var seat := spawn("driver_seat", Vector3(0, 1.5, 0.1), Basis(Vector3.UP, PI / 2.0))
	var parts := [chassis, seat]
	for wp in [Vector3(-0.85, 0.8, -0.75), Vector3(0.85, 0.8, -0.75), Vector3(-0.85, 0.8, 0.75), Vector3(0.85, 0.8, 0.75)]:
		parts.append(spawn("wheel_car", wp, Basis(Vector3.UP, PI / 2.0)))
	var car := join_all(parts)
	check(car.parts.size() == 6 and car.list("wheel").size() == 4, "car assembled (6 parts, 4 wheels)")
	await frames(10)
	main.test_trip("track")
	await frames(90)
	check(Game.area == "desert", "test trip moved to the desert")
	check(car.global_position.x > 2000.0, "car came along")
	await frames(90)
	var settle_y := car.global_position.y
	check(settle_y > Game.DESERT_ORIGIN.y + 1.5 and settle_y < 6.0, "car rests on its wheels (y=%.2f)" % settle_y)
	pl.sit(car.list("seat")[0])
	await frames(2)
	var start := car.global_position
	Input.action_press("move_forward")
	await frames(180)
	Input.action_release("move_forward")
	var dist := car.global_position.distance_to(start)
	check(dist > 5.0, "car drives forward (%.1f m in 3 s, %.1f km/h)" % [dist, car.linear_velocity.length() * 3.6])
	check(car.global_transform.basis.y.y > 0.8, "car stays upright")
	pl.stand_up()
	# hover drone
	var frame := spawn("plywood", Game.DESERT_ORIGIN + Vector3(30, 3, 30), Basis.IDENTITY, Vector3(1.2, 0.02, 1.2))
	var dparts := [frame, spawn("driver_seat", Game.DESERT_ORIGIN + Vector3(30, 3.5, 30))]
	for o in [Vector3(-0.8, 3.1, -0.8), Vector3(0.8, 3.1, -0.8), Vector3(-0.8, 3.1, 0.8), Vector3(0.8, 3.1, 0.8)]:
		dparts.append(spawn("hover_fan", Game.DESERT_ORIGIN + Vector3(30, 0, 30) + o))
	var drone := join_all(dparts)
	await frames(60)
	pl.sit(drone.list("seat")[0])
	var y0 := drone.global_position.y
	Input.action_press("jump")
	await frames(120)
	Input.action_release("jump")
	check(drone.global_position.y > y0 + 2.0, "hover drone climbs on Space (+%.1f m)" % (drone.global_position.y - y0))
	await frames(120)
	var y1 := drone.global_position.y
	await frames(60)
	check(absf(drone.global_position.y - y1) < 1.0, "hover drone holds altitude")
	pl.stand_up()
	# boat floats
	var hull := spawn("boat_hull", Game.DESERT_ORIGIN + Vector3(-150, 2.0, 520))
	await frames(240)
	check(hull.global_position.y > -0.6 and hull.global_position.y < 1.5, "boat hull floats (y=%.2f)" % hull.global_position.y)
	var steel := spawn("steel_plate", Game.DESERT_ORIGIN + Vector3(-140, 1.0, 520))
	await frames(180)
	check(steel.global_position.y < -1.0, "steel plate sinks (y=%.2f)" % steel.global_position.y)
	# boat with an outboard motor moves through the water
	var bh := spawn("boat_hull", Game.DESERT_ORIGIN + Vector3(-120, 1.0, 470))
	var mot := spawn("boat_motor", Game.DESERT_ORIGIN + Vector3(-120, 1.1, 471.45))
	mot.global_position.y += 1.35 - (mot.global_position.y + mot.parts[0].local_aabb.end.y)
	var bparts := [bh, spawn("bench_seat", Game.DESERT_ORIGIN + Vector3(-120, 1.05, 470.4)), mot]
	var boat := join_all(bparts)
	await frames(120)
	pl.sit(boat.list("seat")[0])
	var b0 := boat.global_position
	Input.action_press("move_forward")
	await frames(300)
	Input.action_release("move_forward")
	check(boat.global_position.distance_to(b0) > 10.0, "boat motors across the water (%.1f m in 5 s)" % boat.global_position.distance_to(b0))
	check(boat.global_transform.basis.y.y > 0.7, "boat stays upright")
	pl.stand_up()
	# plane takes off from the runway
	var rw: Vector3 = Game.DESERT_ORIGIN + Vector3(150, 2.6, 150)
	var rot := Basis(Vector3.UP, deg_to_rad(-90.0))
	var plp := [spawn("plank_long", rw + rot * Vector3(0, 0.4, 0), rot * Basis(Vector3.UP, PI / 2.0), Vector3(3.2, 0.12, 0.5))]
	plp.append(spawn("driver_seat", rw + rot * Vector3(0, 0.9, 0.2), rot))
	plp.append(spawn("wing_large", rw + rot * Vector3(0, 0.5, -0.3), rot))
	plp.append(spawn("propeller", rw + rot * Vector3(0, 0.4, -1.85), rot))
	plp.append(spawn("flap", rw + rot * Vector3(0, 0.5, 1.45), rot))
	plp.append(spawn("tail_fin", rw + rot * Vector3(0, 0.85, 1.4), rot))
	for wx in [-0.6, 0.6]:
		plp.append(spawn("wheel_small", rw + rot * Vector3(wx, -0.05, -0.6), rot))
	plp.append(spawn("wheel_small", rw + rot * Vector3(0, 0.0, 1.4), rot))
	var plane := join_all(plp)
	await frames(90)
	pl.sit(plane.list("seat")[0])
	var y_start := plane.global_position.y
	Input.action_press("move_forward")
	await frames(360)
	Input.action_press("pitch_up")
	await frames(120)
	Input.action_release("pitch_up")
	await frames(120)
	var climb := plane.global_position.y - y_start
	check(climb > 6.0, "plane takes off (%.1f m up, %.0f km/h)" % [climb, plane.linear_velocity.length() * 3.6])
	Input.action_release("move_forward")
	pl.stand_up()
	var expect_jobs := ["order", "build_mode", "grab", "cut", "bend", "test", "fly20"]
	var missing := expect_jobs.filter(func(j): return not Game.jobs_done.has(j))
	check(missing.is_empty(), "workshop jobs completed by play (missing: %s)" % str(missing))
	# return + save/load
	main.return_to_garage()
	await frames(90)
	check(Game.area == "garage", "returned to garage")
	check(car.global_position.x < 2000.0, "car returned to the garage")
	main.save_garage(true)
	var count_before := 0
	for x in Game.assemblies_root.get_children():
		if x is Assembly and not x.is_queued_for_deletion():
			count_before += 1
	main.load_garage()
	await frames(5)
	var count_after := 0
	for x in Game.assemblies_root.get_children():
		if x is Assembly and not x.is_queued_for_deletion():
			count_after += 1
	check(count_after == count_before, "save/load round trip (%d builds)" % count_after)
	DirAccess.remove_absolute(ProjectSettings.globalize_path("user://garage.json"))
	print("RUNTIME_CHECK_DONE fails=%d" % fails)
	get_tree().quit(1 if fails > 0 else 0)
