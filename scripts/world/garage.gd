extends Node3D
## The workshop: a big corrugated-steel garage with the workbench + order terminal, ceiling delivery
## pipe, forge + anvil, wood and metal cutters, BUILD (zero-g) and TEST buttons.

const W := 28.0   # x
const D := 34.0   # z
const H := 9.0
const BUILD_ZONE := Rect2(-6, -8, 12, 12)

var pipe: Node3D
var terminal: Node3D
var env: Environment
var haze_particles: GPUParticles3D
var lamps: Array[OmniLight3D] = []
var beacons: Array[Node3D] = []
var _beacon_t := 0.0
var _haze_loop: AudioStreamPlayer
var _room_loop: AudioStreamPlayer
var red_cap: Node3D
var green_cap: Node3D

func _ready() -> void:
	_build_shell()
	_build_props()
	_build_stations()
	_build_haze()
	Game.build_mode_changed.connect(_on_build_mode)
	if Sfx.has("loop_garage"):
		_room_loop = AudioStreamPlayer.new()
		_room_loop.stream = Sfx.stream("loop_garage")
		_room_loop.volume_db = -18.0
		add_child(_room_loop)
		_room_loop.play()

func make_environment() -> Environment:
	var e := Environment.new()
	e.background_mode = Environment.BG_COLOR
	e.background_color = Color(0.05, 0.06, 0.08)
	e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	e.ambient_light_color = Color(0.62, 0.6, 0.58)
	e.ambient_light_energy = 0.55
	e.tonemap_mode = Environment.TONE_MAPPER_AGX
	e.tonemap_exposure = 1.0
	e.glow_enabled = true
	e.glow_intensity = 0.6
	e.glow_bloom = 0.05
	e.glow_hdr_threshold = 1.1
	e.ssao_enabled = true
	e.ssao_radius = 1.2
	e.ssao_intensity = 1.6
	e.volumetric_fog_enabled = false
	e.volumetric_fog_density = 0.0
	e.volumetric_fog_albedo = Color(0.35, 0.65, 1.0)
	e.volumetric_fog_emission = Color(0.04, 0.12, 0.3)
	e.volumetric_fog_emission_energy = 0.6
	e.volumetric_fog_length = 40.0
	e.volumetric_fog_anisotropy = 0.3
	env = e
	return e

# ------------------------------------------------------------------ architecture

func _box_body(size: Vector3, pos: Vector3) -> void:
	var sb := StaticBody3D.new()
	sb.collision_layer = Game.LAYER_WORLD
	sb.collision_mask = 0
	var cs := CollisionShape3D.new()
	var bs := BoxShape3D.new()
	bs.size = size
	cs.shape = bs
	sb.add_child(cs)
	sb.position = pos
	add_child(sb)

func _mesh(b: Look.Builder, m: Material, shadows := true) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	mi.mesh = b.commit(m)
	if not shadows:
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(mi)
	return mi

func _build_shell() -> void:
	# collision: floor, walls, ceiling
	_box_body(Vector3(W + 2, 1, D + 2), Vector3(0, -0.5, 0))
	_box_body(Vector3(W + 2, 1, D + 2), Vector3(0, H + 0.5, 0))
	_box_body(Vector3(1, H, D), Vector3(-W * 0.5 - 0.5, H * 0.5, 0))
	_box_body(Vector3(1, H, D), Vector3(W * 0.5 + 0.5, H * 0.5, 0))
	_box_body(Vector3(W, H, 1), Vector3(0, H * 0.5, -D * 0.5 - 0.5))
	_box_body(Vector3(W, H, 1), Vector3(0, H * 0.5, D * 0.5 + 0.5))
	# floor tiles (2 m concrete slabs with chamfered seams)
	var fb := Look.Builder.new()
	fb.jitter = 0.035
	for ix in int(W / 2.0):
		for iz in int(D / 2.0):
			var c := Vector3(-W * 0.5 + 1.0 + ix * 2.0, -0.05, -D * 0.5 + 1.0 + iz * 2.0)
			var t := 0.97 + 0.06 * float((ix * 7 + iz * 13) % 5) / 4.0
			fb.tint = Color(t, t, t * 0.99)
			Look.chamfer_box(fb, Vector3(1.98, 0.1, 1.98), 0.02, c)
	_mesh(fb, Look.mat(Color("8e8d88"), 0.92), false)
	# painted build zone border (hazard stripes) + drop pad under the pipe
	var lb := Look.Builder.new()
	lb.jitter = 0.0
	var r := BUILD_ZONE
	var stripe_y := 0.005
	var n_x := int(r.size.x / 0.5)
	for i in n_x:
		for zz in [r.position.y, r.end.y]:
			if i % 2 == 0:
				Look.chamfer_box(lb, Vector3(0.5, 0.01, 0.22), 0.0, Vector3(r.position.x + 0.25 + i * 0.5, stripe_y, zz))
	var n_z := int(r.size.y / 0.5)
	for i in n_z:
		for xx in [r.position.x, r.end.x]:
			if i % 2 == 0:
				Look.chamfer_box(lb, Vector3(0.22, 0.01, 0.5), 0.0, Vector3(xx, stripe_y, r.position.y + 0.25 + i * 0.5))
	_mesh(lb, Look.mat(Color("f2c230"), 0.7), false)
	var lb2 := Look.Builder.new()
	lb2.jitter = 0.0
	for i in n_x:
		for zz in [r.position.y, r.end.y]:
			if i % 2 == 1:
				Look.chamfer_box(lb2, Vector3(0.5, 0.01, 0.22), 0.0, Vector3(r.position.x + 0.25 + i * 0.5, stripe_y, zz))
	for i in n_z:
		for xx in [r.position.x, r.end.x]:
			if i % 2 == 1:
				Look.chamfer_box(lb2, Vector3(0.22, 0.01, 0.5), 0.0, Vector3(xx, stripe_y, r.position.y + 0.25 + i * 0.5))
	_mesh(lb2, Look.mat(Color("222222"), 0.7), false)
	var zone_label := Label3D.new()
	zone_label.text = "BUILD ZONE"
	zone_label.font_size = 160
	zone_label.outline_size = 0
	zone_label.modulate = Color(0.95, 0.76, 0.2, 0.85)
	zone_label.rotation_degrees = Vector3(-90, 0, 0)
	zone_label.position = Vector3(0, 0.012, r.end.y - 0.7)
	zone_label.pixel_size = 0.005
	add_child(zone_label)
	# drop pad under the delivery pipe
	var pb := Look.Builder.new()
	pb.jitter = 0.0
	Look.sweep(pb, Look.ngon(1.3, 12), [Transform3D(Basis(Vector3.UP, Vector3.BACK, Vector3.RIGHT), Vector3(0, 0.0, -11.5)), Transform3D(Basis(Vector3.UP, Vector3.BACK, Vector3.RIGHT), Vector3(0, 0.012, -11.5))])
	_mesh(pb, Look.mat(Color("2f8fd8"), 0.6), false)
	# walls: corrugated panels with a kick plate and high windows on the long walls
	var wall := Look.Builder.new()
	wall.jitter = 0.03
	var rib := Look.Builder.new()
	rib.jitter = 0.03
	var trim := Look.Builder.new()
	var glass := Look.Builder.new()
	glass.jitter = 0.0
	var win_lo := 5.6
	var win_hi := 7.6
	for side in [-1.0, 1.0]:
		var x: float = side * W * 0.5
		# lower + upper panels
		Look.chamfer_box(wall, Vector3(0.1, win_lo, D), 0.0, Vector3(x, win_lo * 0.5, 0))
		Look.chamfer_box(wall, Vector3(0.1, H - win_hi, D), 0.0, Vector3(x, (H + win_hi) * 0.5, 0))
		var z := -D * 0.5 + 0.25
		while z < D * 0.5:
			Look.chamfer_box(rib, Vector3(0.08, win_lo - 0.6, 0.12), 0.02, Vector3(x - side * 0.06, 0.6 + (win_lo - 0.6) * 0.5, z))
			Look.chamfer_box(rib, Vector3(0.08, H - win_hi, 0.12), 0.02, Vector3(x - side * 0.06, (H + win_hi) * 0.5, z))
			z += 0.5
		Look.chamfer_box(trim, Vector3(0.16, 0.6, D), 0.03, Vector3(x - side * 0.04, 0.3, 0))
		# window mullions + glass
		var wz := -D * 0.5
		while wz <= D * 0.5 + 0.01:
			Look.chamfer_box(trim, Vector3(0.2, win_hi - win_lo, 0.25), 0.03, Vector3(x, (win_lo + win_hi) * 0.5, wz))
			wz += D / 8.0
		Look.chamfer_box(trim, Vector3(0.25, 0.18, D), 0.04, Vector3(x, win_lo, 0))
		Look.chamfer_box(trim, Vector3(0.25, 0.18, D), 0.04, Vector3(x, win_hi, 0))
		Look.chamfer_box(glass, Vector3(0.02, win_hi - win_lo, D), 0.0, Vector3(x, (win_lo + win_hi) * 0.5, 0))
	# back and front walls
	for side in [-1.0, 1.0]:
		var z: float = side * D * 0.5
		Look.chamfer_box(wall, Vector3(W, H, 0.1), 0.0, Vector3(0, H * 0.5, z))
		var x := -W * 0.5 + 0.25
		while x < W * 0.5:
			if side < 0.0 or absf(x) > 3.3:
				Look.chamfer_box(rib, Vector3(0.12, H - 0.6, 0.08), 0.02, Vector3(x, 0.6 + (H - 0.6) * 0.5, z - side * 0.06))
			x += 0.5
		Look.chamfer_box(trim, Vector3(W, 0.6, 0.16), 0.03, Vector3(0, 0.3, z - side * 0.04))
	_mesh(wall, Look.mat(Color("6f7f86"), 0.6, 0.4))
	_mesh(rib, Look.mat(Color("7f9097"), 0.55, 0.45))
	_mesh(trim, Look.mat(Color("2c4a5e"), 0.6, 0.3))
	var gm := _mesh(glass, Look.mat(Color(0.75, 0.88, 0.95, 0.25), 0.05), false)
	gm.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	# roof: panels + steel trusses
	var roof := Look.Builder.new()
	Look.chamfer_box(roof, Vector3(W, 0.12, D), 0.0, Vector3(0, H + 0.06, 0))
	_mesh(roof, Look.mat(Color("4f5a60"), 0.7, 0.3))
	var truss := Look.Builder.new()
	truss.jitter = 0.04
	var tz := -D * 0.5 + 2.0
	while tz < D * 0.5:
		Look.chamfer_box(truss, Vector3(W, 0.3, 0.2), 0.03, Vector3(0, H - 0.15, tz))
		Look.chamfer_box(truss, Vector3(W, 0.16, 0.16), 0.03, Vector3(0, H - 1.4, tz))
		var tx := -W * 0.5 + 1.0
		while tx < W * 0.5 - 0.5:
			Look.chamfer_box(truss, Vector3(0.12, 1.3, 0.12), 0.02, Vector3(tx, H - 0.78, tz))
			tx += 1.4
		tz += 4.0
	for x in [-9.0, -3.0, 3.0, 9.0]:
		Look.chamfer_box(truss, Vector3(0.18, 0.24, D), 0.03, Vector3(x, H - 0.3, 0))
	_mesh(truss, Look.mat(Color("c8462e"), 0.55, 0.5))
	# big 3D logo on the back wall
	var logo := Look.model("logo")
	logo.scale = Vector3.ONE * 1.9
	logo.position = Vector3(-0.6, 6.5, -D * 0.5 + 0.35)
	add_child(logo)
	_logo = logo
	var sub := Label3D.new()
	sub.text = "BUILD ANYTHING  ·  TEST EVERYTHING"
	sub.font_size = 96
	sub.pixel_size = 0.007
	sub.modulate = Color(1, 0.8, 0.35)
	sub.outline_size = 0
	sub.shaded = false
	sub.position = Vector3(0, 5.0, -D * 0.5 + 0.12)
	add_child(sub)
	var neon := OmniLight3D.new()
	neon.light_color = Color(0.4, 0.85, 1.0)
	neon.light_energy = 1.2
	neon.omni_range = 7.0
	neon.position = Vector3(0, 6.4, -D * 0.5 + 1.0)
	add_child(neon)
	_neon = neon
	# hanging lamps
	for p in [Vector3(-7, 0, -10), Vector3(0, 0, -10), Vector3(7, 0, -10), Vector3(-7, 0, 0), Vector3(0, 0, 0), Vector3(7, 0, 0), Vector3(-7, 0, 10), Vector3(7, 0, 10)]:
		var lamp := place("hanging_lamp", Vector3(p.x, H - 1.25, p.z), 0.0, false)
		var l := OmniLight3D.new()
		l.light_color = Color(1.0, 0.86, 0.66)
		l.light_energy = 1.5
		l.omni_range = 13.0
		l.omni_attenuation = 1.2
		l.position = Vector3(p.x, H - 1.6, p.z)
		l.shadow_enabled = p.x == 0.0
		add_child(l)
		lamps.append(l)
	# warning beacons (spin during gravity switch)
	for p in [Vector3(-W * 0.5 + 0.3, 4.6, -6), Vector3(W * 0.5 - 0.3, 4.6, -6), Vector3(-W * 0.5 + 0.3, 4.6, 8), Vector3(W * 0.5 - 0.3, 4.6, 8)]:
		beacons.append(_make_beacon(p))

var _logo: Node3D
var _neon: OmniLight3D

## Makes the wall logo come alive: "flare" = bright amber pulse (a build came alive),
## "flicker" = power stutter (gravity switch).
func logo_fx(kind: String) -> void:
	if _logo == null:
		return
	var steps: Array = [[Color(1.0, 0.75, 0.3), 6.0, 0.12], [Color(1.0, 0.85, 0.5), 9.0, 0.2], [Color(1.0, 0.7, 0.25), 4.0, 0.35]] if kind == "flare" \
		else [[Color(0.1, 0.2, 0.3), 0.2, 0.08], [Color(0.4, 0.9, 1.0), 4.0, 0.06], [Color(0.05, 0.1, 0.2), 0.1, 0.12], [Color(0.4, 0.9, 1.0), 5.0, 0.1], [Color(0.1, 0.2, 0.3), 0.3, 0.07]]
	for s in steps:
		Look.set_emission(_logo, s[0], s[1])
		_neon.light_color = s[0]
		_neon.light_energy = s[1] * 0.4
		await get_tree().create_timer(s[2]).timeout
	for mi in _logo.find_children("*", "MeshInstance3D", true, false):
		for i in mi.get_surface_override_material_count():
			mi.set_surface_override_material(i, null)
	_neon.light_color = Color(0.4, 0.85, 1.0)
	_neon.light_energy = 1.2

func _make_beacon(p: Vector3) -> Node3D:
	var root := Node3D.new()
	root.position = p
	add_child(root)
	var b := Look.Builder.new()
	Look.chamfer_box(b, Vector3(0.22, 0.12, 0.22), 0.02, Vector3(0, -0.12, 0))
	var mi := MeshInstance3D.new()
	mi.mesh = b.commit(Look.mat(Color("333333"), 0.6, 0.5))
	root.add_child(mi)
	var gb := Look.Builder.new()
	Look.sweep(gb, Look.ngon(0.09, 8), [Transform3D(Basis(Vector3.UP, Vector3.BACK, Vector3.RIGHT), Vector3(0, -0.06, 0)), Transform3D(Basis(Vector3.UP, Vector3.BACK, Vector3.RIGHT), Vector3(0, 0.12, 0))])
	var dome := MeshInstance3D.new()
	dome.mesh = gb.commit(Look.mat(Color(1, 0.2, 0.1, 0.7), 0.2, 0.0, Color(1, 0.15, 0.05), 1.5))
	root.add_child(dome)
	var spin := Node3D.new()
	spin.name = "spin"
	root.add_child(spin)
	var sl := SpotLight3D.new()
	sl.light_color = Color(1, 0.15, 0.05)
	sl.light_energy = 6.0
	sl.spot_range = 16.0
	sl.spot_angle = 22.0
	sl.rotation_degrees = Vector3(-10, 0, 0)
	spin.add_child(sl)
	root.visible = true
	spin.visible = false
	return root

## Places a model (bottom on floor) with optional static collision.
func place(id: String, pos: Vector3, rot_y := 0.0, collide := true, convex := false) -> Node3D:
	var m := Look.model(id)
	add_child(m)
	m.position = pos
	m.rotation_degrees.y = rot_y
	if collide:
		Look.add_static_collision(m, Game.LAYER_WORLD, convex)
	return m

# ------------------------------------------------------------------ props

func _build_props() -> void:
	place("workbench", Vector3(0, 0, -D * 0.5 + 0.55), 0.0)
	place("tool_chest", Vector3(-2.6, 0, -D * 0.5 + 0.5), 0.0)
	place("shelf_unit", Vector3(4.4, 0, -D * 0.5 + 0.4), 0.0)
	place("shelf_unit", Vector3(-6.0, 0, -D * 0.5 + 0.4), 0.0)
	place("lumber_rack", Vector3(-W * 0.5 + 0.35, 0, 6.0), 90.0)
	place("tire_stack", Vector3(W * 0.5 - 1.0, 0, 14.5), 0.0)
	place("tire_stack", Vector3(W * 0.5 - 1.8, 0, 15.2), 30.0)
	place("compressor", Vector3(-W * 0.5 + 1.0, 0, 13.5), 90.0)
	place("ladder", Vector3(W * 0.5 - 1.0, 0, 9.0), -90.0)
	place("sawhorse", Vector3(-9.0, 0, 9.5), 20.0)
	place("sawhorse", Vector3(-9.6, 0, 11.4), 10.0)
	place("fire_extinguisher", Vector3(-W * 0.5 + 0.25, 1.0, -1.5), 90.0, false)
	place("fire_extinguisher", Vector3(W * 0.5 - 0.25, 1.0, 4.5), -90.0, false)
	place("garage_door", Vector3(0, 0, D * 0.5 - 0.1), 180.0)
	place("barrel", Vector3(W * 0.5 - 1.2, 0, -14.8), 0.0, true, true)
	place("barrel", Vector3(W * 0.5 - 2.0, 0, -15.4), 40.0, true, true)
	place("crate", Vector3(-W * 0.5 + 1.2, 0, 15.0), 15.0, true, true)
	place("crate", Vector3(-W * 0.5 + 1.2, 0.6, 15.0), 35.0, true, true)

func _build_stations() -> void:
	var bench_z := -D * 0.5 + 0.55
	# tools laid out on the bench top (y = 0.95)
	var tool_spots := [["hammer", -1.0], ["drill", -0.7], ["torch", -0.42], ["saw", -0.12], ["crowbar", 0.12], ["paint_gun", 0.32], ["wrench", 0.48]]
	for ts in tool_spots:
		_bench_tool(ts[0], Vector3(ts[1], 0.97, bench_z + 0.08))
	place("nail_box", Vector3(-0.85, 0.95, bench_z + 0.32), 10.0, false)
	place("screw_box", Vector3(-0.55, 0.95, bench_z + 0.32), -12.0, false)
	terminal = preload("res://scripts/world/terminal.gd").new()
	add_child(terminal)
	terminal.position = Vector3(1.05, 0.95, bench_z - 0.05)
	pipe = preload("res://scripts/world/delivery_pipe.gd").new()
	add_child(pipe)
	pipe.position = Vector3(0, H - 1.9, -11.5)
	terminal.pipe = pipe
	var forge := preload("res://scripts/world/forge.gd").new()
	add_child(forge)
	forge.position = Vector3(-W * 0.5 + 1.2, 0, -7.5)
	forge.rotation_degrees.y = 90.0
	var anvil := place("anvil", Vector3(-W * 0.5 + 3.6, 0, -4.4), 90.0, false)
	var ab := Look.add_static_collision(anvil, Game.LAYER_WORLD, true)
	ab.add_to_group("anvil")
	var wc := preload("res://scripts/world/cutter.gd").new()
	wc.kind = "wood"
	add_child(wc)
	wc.position = Vector3(W * 0.5 - 1.1, 0, -8.5)
	wc.rotation_degrees.y = -90.0
	var mc := preload("res://scripts/world/cutter.gd").new()
	mc.kind = "metal"
	add_child(mc)
	mc.position = Vector3(W * 0.5 - 1.1, 0, -2.0)
	mc.rotation_degrees.y = -90.0
	# BUILD + TEST buttons
	var red := place("button_red", Vector3(-7.6, 0, 5.4), 20.0, true, true)
	red_cap = Look.pivotize(red, "cap")
	Interactable.make(self, Vector3(0.7, 0.4, 0.7), Vector3(-7.6, 1.15, 5.4), "BUILD MODE (zero gravity)", func(_p): _press_build())
	var green := place("button_green", Vector3(7.6, 0, 5.4), -20.0, true, true)
	green_cap = Look.pivotize(green, "cap")
	Interactable.make(self, Vector3(0.7, 0.4, 0.7), Vector3(7.6, 1.15, 5.4), "TEST your build in the desert", func(_p): _press_test())
	_sign("BUILD MODE", "Zero gravity on / off", Vector3(-7.6, 0, 5.4), 20.0, Color(1, 0.32, 0.25))
	_sign("TEST", "Take your builds to the desert", Vector3(7.6, 0, 5.4), -20.0, Color(0.35, 1, 0.5))

## A sign board on two steel posts behind a button pedestal.
func _sign(title: String, sub: String, pos: Vector3, rot: float, c: Color) -> void:
	var root := Node3D.new()
	root.position = pos
	root.rotation_degrees.y = rot
	add_child(root)
	var board := Look.sign_board(title, sub, c, 1.9, 0.62)
	board.position = Vector3(0, 2.2, -0.45)
	root.add_child(board)
	var b := Look.Builder.new()
	for x in [-0.8, 0.8]:
		Look.chamfer_box(b, Vector3(0.06, 1.95, 0.06), 0.01, Vector3(x, 0.97, -0.5))
	var posts := MeshInstance3D.new()
	posts.mesh = b.commit(Look.mat(Color("3a4450"), 0.5, 0.7))
	root.add_child(posts)

func _bench_tool(id: String, pos: Vector3) -> void:
	var m := Look.model(id)
	add_child(m)
	var ab := Look.aabb(m)
	m.position = pos - Vector3(0, ab.position.y, 0)
	# lay pistol-style tools on their side, long tools flat
	m.rotation_degrees = Vector3(0, -90 if id in ["saw", "crowbar", "wrench", "torch"] else -60, 90 if id in ["saw", "crowbar", "wrench", "torch"] else 0)
	if id in ["saw", "crowbar", "wrench", "torch"]:
		m.position.y = pos.y + 0.03
	var info: Dictionary = preload("res://scripts/tools.gd").TOOL_INFO[id]
	var it := Interactable.make(self, Vector3(0.22, 0.25, 0.4), pos + Vector3(0, 0.08, 0), "Take the " + info.name, Callable())
	_bench_tools[id] = [m, it]
	it.used.connect(func(p):
		p.give_tool(id)
		hide_bench_tool(id)
		Game.notify("Picked up the %s. %s" % [info.name, info.hint], Color(1, 0.9, 0.6)))

var _bench_tools := {}

func hide_bench_tool(id: String) -> void:
	if not _bench_tools.has(id):
		return
	var e: Array = _bench_tools[id]
	e[0].visible = false
	if is_instance_valid(e[1]):
		e[1].queue_free()
	_bench_tools.erase(id)

func _press_cap(cap: Node3D) -> void:
	Sfx.play("button_press", cap.global_position, 0.0)
	if cap == null:
		return
	var tw := create_tween()
	tw.tween_property(cap, "position:y", cap.position.y - 0.05, 0.08)
	tw.tween_property(cap, "position:y", cap.position.y, 0.25)

func _press_build() -> void:
	_press_cap(red_cap)
	Game.set_build_mode(not Game.build_mode)

func _press_test() -> void:
	_press_cap(green_cap)
	Game.menus.open_test_menu()

# ------------------------------------------------------------------ zero-g haze

func _build_haze() -> void:
	haze_particles = GPUParticles3D.new()
	haze_particles.amount = 420
	haze_particles.lifetime = 9.0
	haze_particles.preprocess = 9.0
	haze_particles.visibility_aabb = AABB(Vector3(-W * 0.5, 0, -D * 0.5), Vector3(W, H, D))
	var pm := ParticleProcessMaterial.new()
	pm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	pm.emission_box_extents = Vector3(W * 0.5 - 0.5, H * 0.5 - 0.3, D * 0.5 - 0.5)
	pm.gravity = Vector3.ZERO
	pm.direction = Vector3.UP
	pm.spread = 180.0
	pm.initial_velocity_min = 0.03
	pm.initial_velocity_max = 0.18
	pm.angular_velocity_min = -40.0
	pm.angular_velocity_max = 40.0
	pm.scale_min = 0.4
	pm.scale_max = 1.3
	var curve := Curve.new()
	curve.add_point(Vector2(0, 0))
	curve.add_point(Vector2(0.2, 1))
	curve.add_point(Vector2(0.8, 1))
	curve.add_point(Vector2(1, 0))
	var ct := CurveTexture.new()
	ct.curve = curve
	pm.scale_curve = ct
	haze_particles.process_material = pm
	var b := Look.Builder.new()
	Look.chamfer_box(b, Vector3(0.025, 0.025, 0.025), 0.006)
	haze_particles.draw_pass_1 = b.commit(Look.glow(Color(0.45, 0.8, 1.0), 2.5))
	haze_particles.position = Vector3(0, H * 0.5, 0)
	haze_particles.emitting = false
	haze_particles.visible = false
	add_child(haze_particles)

func _on_build_mode(on: bool) -> void:
	Sfx.play("build_mode_on" if on else "build_mode_off", null, 0.0)
	Game.shake(0.75)
	logo_fx("flicker")
	_beacon_t = 2.6
	for b in beacons:
		b.get_node("spin").visible = true
	haze_particles.visible = true
	haze_particles.emitting = on
	var tw := create_tween().set_parallel(true)
	if on:
		env.volumetric_fog_enabled = true
		tw.tween_property(env, "volumetric_fog_density", 0.03, 2.2)
		tw.tween_property(env, "ambient_light_color", Color(0.5, 0.65, 0.85), 2.2)
		for l in lamps:
			tw.tween_property(l, "light_color", Color(0.72, 0.86, 1.0), 2.2)
	else:
		tw.tween_property(env, "volumetric_fog_density", 0.0, 1.6)
		tw.tween_property(env, "ambient_light_color", Color(0.62, 0.6, 0.58), 1.6)
		for l in lamps:
			tw.tween_property(l, "light_color", Color(1.0, 0.86, 0.66), 1.6)
		tw.chain().tween_callback(func():
			if not Game.build_mode:
				env.volumetric_fog_enabled = false
				haze_particles.visible = false)
	# wake everything; in zero-g give it a gentle lift so the switch is felt
	if Game.assemblies_root:
		for a in Game.assemblies_root.get_children():
			if a is Assembly and a.global_position.x < 2000.0 and not a.freeze:
				a.sleeping = false
				if on:
					a.linear_velocity += Vector3(randf_range(-0.1, 0.1), randf_range(0.25, 0.6), randf_range(-0.1, 0.1))
					a.angular_velocity += Vector3(randf_range(-0.3, 0.3), randf_range(-0.3, 0.3), randf_range(-0.3, 0.3))
	if on and Game.player and not Game.player.seated:
		Game.player.velocity += Vector3(0, 0.8, 0)
	if on:
		if _haze_loop == null and Sfx.has("loop_haze"):
			_haze_loop = AudioStreamPlayer.new()
			_haze_loop.stream = Sfx.stream("loop_haze")
			_haze_loop.volume_db = -14.0
			add_child(_haze_loop)
		if _haze_loop:
			_haze_loop.play()
		Game.notify("ZERO-G BUILD MODE: W flies where you look · Space up · Shift down", Color(0.5, 0.85, 1.0))
	else:
		if _haze_loop:
			_haze_loop.stop()
		Game.notify("Gravity restored. Heads up!", Color(1, 0.8, 0.5))

func _process(delta: float) -> void:
	if _beacon_t > 0.0:
		_beacon_t -= delta
		for b in beacons:
			b.get_node("spin").rotate_y(delta * 9.0)
		if _beacon_t <= 0.0:
			for b in beacons:
				b.get_node("spin").visible = false
