extends Node3D
## Test site far from the garage: faceted desert dunes walled by mesas, a race track, an airfield
## runway with hangar + tower, and a beach with a dock and launch ramp into the sea.

const SIZE := 1600.0
const CELL := 10.0
const BASE := 2.0
const TRACK_C := Vector2(0, -370)
const TRACK_HALF := 130.0
const TRACK_R := 95.0
const ROAD_W := 16.0
const RUNWAY := Rect2(120, 132, 500, 36)

var spawns := {}   # name -> Transform3D (local), build drops here
var env: Environment
var noise := FastNoiseLite.new()
var _water: MeshInstance3D
var _wind: AudioStreamPlayer
var _ocean: AudioStreamPlayer3D

func _ready() -> void:
	noise.seed = 7
	noise.frequency = 0.004
	noise.fractal_octaves = 3
	_build_terrain()
	_build_water()
	_build_track()
	_build_runway()
	_build_beach()
	_build_hub()
	_scatter()

func make_environment() -> Environment:
	var e := Environment.new()
	var sky := Sky.new()
	var sm := ProceduralSkyMaterial.new()
	sm.sky_top_color = Color(0.22, 0.48, 0.82)
	sm.sky_horizon_color = Color(0.78, 0.74, 0.68)
	sm.ground_horizon_color = Color(0.86, 0.78, 0.66)
	sm.ground_bottom_color = Color(0.6, 0.5, 0.4)
	sm.sun_angle_max = 20.0
	sky.sky_material = sm
	e.background_mode = Environment.BG_SKY
	e.sky = sky
	e.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	e.ambient_light_energy = 0.55
	e.tonemap_exposure = 0.9
	e.tonemap_mode = Environment.TONE_MAPPER_AGX
	e.glow_enabled = true
	e.glow_intensity = 0.4
	e.fog_enabled = true
	e.fog_light_color = Color(0.86, 0.78, 0.66)
	e.fog_density = 0.0005
	e.fog_aerial_perspective = 0.4
	e.ssao_enabled = false
	env = e
	return e

# ------------------------------------------------------------------ terrain

func _smooth_mask(d: float, inner: float, outer: float) -> float:
	return clampf((d - inner) / (outer - inner), 0.0, 1.0)

func _rect_dist(x: float, z: float, r: Rect2) -> float:
	var dx: float = maxf(maxf(r.position.x - x, x - r.end.x), 0.0)
	var dz: float = maxf(maxf(r.position.y - z, z - r.end.y), 0.0)
	return sqrt(dx * dx + dz * dz)

## Terrain height (local coords). Flat pads at the hub, track and airfield; dunes elsewhere;
## sloping beach into the sea in the south; mesa walls around the edge.
func height(x: float, z: float) -> float:
	var flat := 1.0
	flat = minf(flat, _smooth_mask(Vector2(x, z).length(), 70.0, 130.0))
	flat = minf(flat, _smooth_mask(_rect_dist(x, z, Rect2(TRACK_C.x - TRACK_HALF - TRACK_R - 30, TRACK_C.y - TRACK_R - 30, (TRACK_HALF + TRACK_R + 30) * 2, (TRACK_R + 30) * 2)), 0.0, 60.0))
	flat = minf(flat, _smooth_mask(_rect_dist(x, z, Rect2(RUNWAY.position.x - 40, RUNWAY.position.y - 40, RUNWAY.size.x + 80, 160)), 0.0, 60.0))
	flat = minf(flat, _smooth_mask(_rect_dist(x, z, Rect2(-260, 230, 360, 160)), 0.0, 50.0))
	var dunes := (noise.get_noise_2d(x, z) * 0.5 + 0.5) * 9.0 + noise.get_noise_2d(x * 3.1, z * 3.1) * 1.5
	var h := BASE + dunes * flat
	# beach: slope into the sea past z = 380
	if z > 360.0:
		var t: float = clampf((z - 360.0) / 140.0, 0.0, 1.0)
		h = lerp(h, -9.0, t)
	# mesa walls
	var wall := _smooth_mask(maxf(absf(x), -z), 600.0, 700.0)
	if z < 380.0 or absf(x) > 600.0:
		h += wall * (45.0 + noise.get_noise_2d(x * 2.0, z * 2.0) * 18.0)
	return h

func _build_terrain() -> void:
	var n := int(SIZE / CELL)
	var half := SIZE * 0.5
	var hs := PackedFloat32Array()
	hs.resize((n + 1) * (n + 1))
	for iz in n + 1:
		for ix in n + 1:
			hs[iz * (n + 1) + ix] = height(-half + ix * CELL, -half + iz * CELL)
	var b := Look.Builder.new()
	b.jitter = 0.05
	var sand := Color("cfa66a")
	var sand_dark := Color("b98850")
	var rock := Color("b0704a")
	var wet := Color("9c8562")
	for iz in n:
		for ix in n:
			var x0 := -half + ix * CELL
			var z0 := -half + iz * CELL
			var p00 := Vector3(x0, hs[iz * (n + 1) + ix], z0)
			var p10 := Vector3(x0 + CELL, hs[iz * (n + 1) + ix + 1], z0)
			var p01 := Vector3(x0, hs[(iz + 1) * (n + 1) + ix], z0 + CELL)
			var p11 := Vector3(x0 + CELL, hs[(iz + 1) * (n + 1) + ix + 1], z0 + CELL)
			for tri in [[p00, p10, p11], [p00, p11, p01]]:
				var c: Vector3 = (tri[0] + tri[1] + tri[2]) / 3.0
				var nrm: Vector3 = (tri[2] - tri[0]).cross(tri[1] - tri[0]).normalized()
				var col := sand.lerp(sand_dark, clampf(noise.get_noise_2d(c.x * 4.0, c.z * 4.0) + 0.3, 0.0, 1.0) * 0.6)
				if absf(nrm.y) < 0.8 or c.y > 18.0:
					col = rock.lerp(Color("8e553a"), clampf((c.y - 18.0) / 40.0, 0.0, 1.0))
				if c.y < 0.8:
					col = wet
				b.tint = col
				b.tri(tri[0], tri[1], tri[2], Vector3.UP)
	var mi := MeshInstance3D.new()
	var m := Look.mat(Color.WHITE, 0.95)
	mi.mesh = b.commit(m)
	add_child(mi)
	var sb := StaticBody3D.new()
	sb.collision_layer = Game.LAYER_WORLD
	sb.collision_mask = 0
	var cs := CollisionShape3D.new()
	var shape := ConcavePolygonShape3D.new()
	shape.set_faces(b.verts)
	shape.backface_collision = true
	cs.shape = shape
	sb.add_child(cs)
	add_child(sb)

func _build_water() -> void:
	var sh := Shader.new()
	sh.code = """
shader_type spatial;
render_mode blend_mix, cull_disabled, depth_draw_opaque;
uniform vec4 deep : source_color = vec4(0.04, 0.33, 0.52, 0.92);
uniform vec4 foam : source_color = vec4(0.75, 0.92, 0.95, 1.0);
void vertex() {
	vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	VERTEX.y += sin(w.x * 0.13 + TIME * 1.1) * 0.22 + cos(w.z * 0.19 + TIME * 0.8) * 0.18 + sin((w.x + w.z) * 0.07 + TIME * 0.6) * 0.15;
}
void fragment() {
	vec3 n = normalize(cross(dFdx(VERTEX), dFdy(VERTEX)));
	if (n.z < 0.0) { n = -n; }
	NORMAL = n;
	float crest = smoothstep(0.85, 1.0, dot(n, (VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz));
	ALBEDO = mix(deep.rgb * 0.9, deep.rgb * 1.25, crest);
	ROUGHNESS = 0.28;
	SPECULAR = 0.2;
	ALPHA = deep.a;
}
"""
	var mat := ShaderMaterial.new()
	mat.shader = sh
	var pm := PlaneMesh.new()
	pm.size = Vector2(SIZE, 520)
	pm.subdivide_width = 120
	pm.subdivide_depth = 40
	_water = MeshInstance3D.new()
	_water.mesh = pm
	_water.material_override = mat
	_water.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_water.position = Vector3(0, 0, 540)
	add_child(_water)

# ------------------------------------------------------------------ helpers

func place(id: String, pos: Vector3, rot_y := 0.0, collide := true, convex := false, s := 1.0) -> Node3D:
	var m := Look.model(id)
	add_child(m)
	m.position = pos
	m.rotation_degrees.y = rot_y
	m.scale = Vector3.ONE * s
	if collide:
		Look.add_static_collision(m, Game.LAYER_WORLD, convex)
	return m

func _ribbon(b: Look.Builder, pts: Array, width: float, y_off: float, closed: bool) -> void:
	var n := pts.size()
	var segs := n if closed else n - 1
	for i in segs:
		var a: Vector3 = pts[i]
		var c: Vector3 = pts[(i + 1) % n]
		var prev: Vector3 = pts[(i - 1 + n) % n] if (closed or i > 0) else a
		var nxt: Vector3 = pts[(i + 2) % n] if (closed or i + 2 < n) else c
		var d0 := (c - prev).normalized()
		var d1 := (nxt - a).normalized()
		var s0 := d0.cross(Vector3.UP).normalized() * width * 0.5
		var s1 := d1.cross(Vector3.UP).normalized() * width * 0.5
		var up := Vector3(0, y_off, 0)
		b.quad(a - s0 + up, a + s0 + up, c + s1 + up, c - s1 + up, Vector3.UP)

func _track_points(r_off := 0.0, seg := 64) -> Array:
	var pts := []
	var r := TRACK_R + r_off
	var cx := TRACK_C.x
	var cz := TRACK_C.y
	# south straight (x -> +), east turn, north straight (x -> -), west turn
	for i in 12:
		pts.append(Vector3(cx - TRACK_HALF + TRACK_HALF * 2.0 * i / 12.0, 0, cz + r))
	for i in seg / 2:
		var a := PI * 0.5 - PI * i / (seg / 2)
		pts.append(Vector3(cx + TRACK_HALF + cos(a) * r, 0, cz + sin(a) * r))
	for i in 12:
		pts.append(Vector3(cx + TRACK_HALF - TRACK_HALF * 2.0 * i / 12.0, 0, cz - r))
	for i in seg / 2:
		var a := -PI * 0.5 - PI * i / (seg / 2)
		pts.append(Vector3(cx - TRACK_HALF + cos(a) * r, 0, cz + sin(a) * r))
	for i in pts.size():
		pts[i].y = BASE
	return pts

# ------------------------------------------------------------------ race track

func _build_track() -> void:
	var road := Look.Builder.new()
	road.jitter = 0.04
	var pts := _track_points()
	_ribbon(road, pts, ROAD_W, 0.04, true)
	var mi := MeshInstance3D.new()
	mi.mesh = road.commit(Look.mat(Color("3a3b3f"), 0.9))
	add_child(mi)
	# curbs: alternating red/white blocks on both edges around the turns
	var red := Look.Builder.new()
	var white := Look.Builder.new()
	for side in [-1.0, 1.0]:
		var cp := _track_points(side * (ROAD_W * 0.5 + 0.6), 96)
		for i in cp.size():
			var a: Vector3 = cp[i]
			var c: Vector3 = cp[(i + 1) % cp.size()]
			var mid := (a + c) * 0.5
			var dir := (c - a)
			if dir.length() < 0.1:
				continue
			var bb := red if i % 2 == 0 else white
			var basis := Basis.looking_at(dir.normalized(), Vector3.UP)
			var len := dir.length()
			var b2 := Look.Builder.new()
			Look.chamfer_box(b2, Vector3(1.2, 0.12, len), 0.04)
			for k in range(0, b2.verts.size(), 3):
				bb.tint = Color(1, 1, 1)
				bb.tri(basis * b2.verts[k] + mid + Vector3(0, 0.06, 0), basis * b2.verts[k + 1] + mid + Vector3(0, 0.06, 0), basis * b2.verts[k + 2] + mid + Vector3(0, 0.06, 0), basis * b2.norms[k])
	var rm := MeshInstance3D.new()
	rm.mesh = red.commit(Look.mat(Color("d83a2e"), 0.7))
	add_child(rm)
	var wm := MeshInstance3D.new()
	wm.mesh = white.commit(Look.mat(Color("f1efe8"), 0.7))
	add_child(wm)
	# start/finish line (checkered) + arch, grandstand, tire walls on the turns
	var chk := Look.Builder.new()
	for i in 8:
		for j in 2:
			if (i + j) % 2 == 0:
				Look.chamfer_box(chk, Vector3(1.0, 0.02, ROAD_W / 8.0), 0.0, Vector3(-0.5 + j * 1.0, BASE + 0.05, TRACK_C.y + TRACK_R - ROAD_W * 0.5 + ROAD_W / 16.0 + i * ROAD_W / 8.0))
	var cm := MeshInstance3D.new()
	cm.mesh = chk.commit(Look.mat(Color("f4f4f4"), 0.6))
	add_child(cm)
	place("finish_arch", Vector3(0, BASE, TRACK_C.y + TRACK_R), 90.0, true)
	place("grandstand", Vector3(0, BASE, TRACK_C.y + TRACK_R + ROAD_W * 0.5 + 12.0), 180.0, true)
	place("grandstand", Vector3(-60, BASE, TRACK_C.y + TRACK_R + ROAD_W * 0.5 + 12.0), 180.0, true)
	for side in [-1.0, 1.0]:
		var cxx: float = TRACK_C.x + side * TRACK_HALF
		for i in 13:
			var a: float = -PI * 0.5 + PI * i / 12.0
			var r := TRACK_R + ROAD_W * 0.5 + 4.0
			var pos := Vector3(cxx + side * cos(a) * r, BASE, TRACK_C.y + sin(a) * r)
			place("tire_barrier", pos, rad_to_deg(-a) * side + (0.0 if side > 0 else 180.0) + 90.0, true, true)
	# jump ramps on the back straight
	for x in [-50.0, 40.0]:
		_ramp(x, BASE + 0.04, TRACK_C.y - TRACK_R, 1.6, 5.0, 12.0)
	spawns["track"] = Transform3D(Basis(Vector3.UP, deg_to_rad(-90.0)), Vector3(-70, BASE + 0.1, TRACK_C.y + TRACK_R))
	place("spawn_pad", Vector3(-70, BASE - 0.2, TRACK_C.y + TRACK_R + ROAD_W * 0.5 + 6.0), 0.0, false)
	_kiosk(Vector3(-82, BASE, TRACK_C.y + TRACK_R + ROAD_W * 0.5 + 3.0), 180.0)
	_signpost("RACE TRACK", Vector3(-70, BASE + 7.0, TRACK_C.y + TRACK_R + ROAD_W * 0.5 + 6.0), Color(1, 0.4, 0.3))

## Static jump ramp on the north straight, rising toward -x (the driving direction there).
func _ramp(x: float, y: float, z: float, h: float, width: float, length: float) -> void:
	var b := Look.Builder.new()
	var hw := width * 0.5
	# rises toward -x so cars driving -x along the north straight launch off it
	var p := [Vector3(length * 0.5, 0, -hw), Vector3(length * 0.5, 0, hw), Vector3(-length * 0.5, 0, hw), Vector3(-length * 0.5, 0, -hw),
		Vector3(-length * 0.5, h, -hw), Vector3(-length * 0.5, h, hw)]
	for i in p.size():
		p[i] += Vector3(x, y, z)
	b.poly([p[0], p[1], p[2], p[3]], Vector3.DOWN)
	b.poly([p[3], p[2], p[5], p[4]], Vector3.LEFT)
	b.poly([p[0], p[1], p[5], p[4]], Vector3(h, length, 0))
	b.poly([p[0], p[3], p[4]], Vector3.FORWARD)
	b.poly([p[1], p[2], p[5]], Vector3.BACK)
	var mi := MeshInstance3D.new()
	mi.mesh = b.commit(Look.mat(Color("c9a36a"), 0.8))
	add_child(mi)
	var sb := StaticBody3D.new()
	sb.collision_layer = Game.LAYER_WORLD
	sb.collision_mask = 0
	var cs := CollisionShape3D.new()
	var cv := ConvexPolygonShape3D.new()
	cv.points = PackedVector3Array(p)
	cs.shape = cv
	sb.add_child(cs)
	add_child(sb)

# ------------------------------------------------------------------ airfield

func _build_runway() -> void:
	var r := RUNWAY
	var b := Look.Builder.new()
	b.jitter = 0.03
	Look.chamfer_box(b, Vector3(r.size.x, 0.1, r.size.y), 0.03, Vector3(r.get_center().x, BASE + 0.02, r.get_center().y))
	var mi := MeshInstance3D.new()
	mi.mesh = b.commit(Look.mat(Color("34363a"), 0.9))
	add_child(mi)
	var lines := Look.Builder.new()
	lines.jitter = 0.0
	var x := r.position.x + 40.0
	while x < r.end.x - 40.0:
		Look.chamfer_box(lines, Vector3(14, 0.02, 0.8), 0.0, Vector3(x, BASE + 0.08, r.get_center().y))
		x += 26.0
	for end in [r.position.x + 10.0, r.end.x - 10.0]:
		for i in 8:
			Look.chamfer_box(lines, Vector3(16, 0.02, 1.6), 0.0, Vector3(end, BASE + 0.08, r.position.y + 3.0 + i * 4.3))
	Look.chamfer_box(lines, Vector3(r.size.x, 0.02, 0.5), 0.0, Vector3(r.get_center().x, BASE + 0.08, r.position.y + 1.0))
	Look.chamfer_box(lines, Vector3(r.size.x, 0.02, 0.5), 0.0, Vector3(r.get_center().x, BASE + 0.08, r.end.y - 1.0))
	var lm := MeshInstance3D.new()
	lm.mesh = lines.commit(Look.mat(Color("f2f0ea"), 0.6))
	add_child(lm)
	var lights := Look.Builder.new()
	x = r.position.x
	while x <= r.end.x:
		for z in [r.position.y - 1.5, r.end.y + 1.5]:
			Look.chamfer_box(lights, Vector3(0.3, 0.35, 0.3), 0.06, Vector3(x, BASE + 0.18, z))
		x += 20.0
	var lim := MeshInstance3D.new()
	lim.mesh = lights.commit(Look.mat(Color("ffe08a"), 0.3, 0.0, Color(1.0, 0.8, 0.3), 2.5))
	add_child(lim)
	for e in [[r.position.x + 30.0, "09"], [r.end.x - 30.0, "27"]]:
		var l := Label3D.new()
		l.text = e[1]
		l.font_size = 256
		l.pixel_size = 0.05
		l.modulate = Color(0.95, 0.95, 0.92)
		l.basis = Basis(Vector3.BACK, Vector3.RIGHT, Vector3.UP) if e[1] == "09" else Basis(Vector3.FORWARD, Vector3.LEFT, Vector3.UP)
		l.position = Vector3(e[0], BASE + 0.09, r.get_center().y)
		add_child(l)
	place("hangar", Vector3(260, BASE, 240), 180.0, true)
	place("control_tower", Vector3(410, BASE, 230), 180.0, true)
	place("windsock", Vector3(170, BASE, 112), 0.0, true, true)
	spawns["runway"] = Transform3D(Basis(Vector3.UP, deg_to_rad(-90.0)), Vector3(r.position.x + 25.0, BASE + 0.15, r.get_center().y))
	place("spawn_pad", Vector3(r.position.x + 25.0, BASE - 0.2, r.end.y + 14.0), 0.0, false)
	_kiosk(Vector3(r.position.x + 14.0, BASE, r.end.y + 10.0), 180.0)
	_signpost("RUNWAY", Vector3(r.position.x + 25.0, BASE + 7.0, r.end.y + 14.0), Color(0.4, 0.8, 1.0))
	place("fuel_pump", Vector3(r.position.x + 40.0, BASE, r.end.y + 9.0), 180.0, true, true)

# ------------------------------------------------------------------ beach

func _build_beach() -> void:
	# concrete launch ramp from the sand into the sea
	var z0 := 330.0
	var z1 := 470.0
	var b := Look.Builder.new()
	b.jitter = 0.04
	var steps := 14
	for i in steps:
		var za := z0 + (z1 - z0) * i / steps
		var zb := z0 + (z1 - z0) * (i + 1) / steps
		var ya := height(-100, za) + 0.08
		var yb := height(-100, zb) + 0.08
		b.quad(Vector3(-106, ya, za), Vector3(-94, ya, za), Vector3(-94, yb, zb), Vector3(-106, yb, zb), Vector3.UP)
	var mi := MeshInstance3D.new()
	mi.mesh = b.commit(Look.mat(Color("a7a39a"), 0.9))
	add_child(mi)
	var shore_z := 360.0 + 140.0 * (BASE / (BASE + 9.0))
	place("dock", Vector3(-160, 0.0, shore_z + 6.0), 0.0, true)
	place("dock", Vector3(-160, 0.0, shore_z + 18.0), 0.0, true)
	place("lifeguard_tower", Vector3(-40, height(-40, 360), 360), 180.0, true)
	for i in 6:
		var x := -240.0 + i * 38.0 + randf_range(-6, 6)
		var z := 345.0 + randf_range(-10, 10)
		place("palm_tree", Vector3(x, height(x, z), z), randf_range(0, 360), true, true)
	for i in 5:
		var x := -220.0 + i * 30.0
		var z := 375.0
		place("beach_umbrella", Vector3(x, height(x, z), z), randf_range(0, 360), false)
	var sp := Vector3(-100, height(-100, 360) + 0.3, 360)
	spawns["beach"] = Transform3D(Basis(Vector3.UP, PI), sp)
	place("spawn_pad", Vector3(-125, height(-125, 350) - 0.2, 350), 0.0, false)
	_kiosk(Vector3(-118, height(-118, 343), 343), 180.0)
	_signpost("BEACH", Vector3(-125, height(-125, 350) + 7.0, 350), Color(0.4, 1.0, 0.85))
	if Sfx.has("loop_ocean"):
		_ocean = Sfx.loop("loop_ocean", self, -2.0)
		_ocean.position = Vector3(-100, 1, 430)
		_ocean.max_distance = 300.0
		_ocean.unit_size = 40.0

# ------------------------------------------------------------------ hub + scatter

func _build_hub() -> void:
	place("spawn_pad", Vector3(0, BASE - 0.2, 0), 0.0, true, true)
	spawns["desert"] = Transform3D(Basis.IDENTITY, Vector3(0, BASE + 0.2, 0))
	_kiosk(Vector3(-7, BASE, 6), 150.0)
	_signpost("TEST SITE", Vector3(0, BASE + 8.0, -6), Color(1, 0.85, 0.4))
	for e in [["RACE TRACK ↑", Vector3(0, BASE + 4.0, -12), Color(1, 0.45, 0.35)], ["RUNWAY →", Vector3(12, BASE + 4.0, 0), Color(0.4, 0.8, 1.0)], ["BEACH ↓", Vector3(0, BASE + 4.0, 14), Color(0.4, 1.0, 0.85)]]:
		var l := Label3D.new()
		l.text = e[0]
		l.font_size = 96
		l.pixel_size = 0.02
		l.modulate = e[2]
		l.outline_size = 14
		l.billboard = BaseMaterial3D.BILLBOARD_FIXED_Y
		l.position = e[1]
		add_child(l)

func _signpost(text: String, pos: Vector3, c: Color) -> void:
	var l := Label3D.new()
	l.text = text
	l.font_size = 128
	l.pixel_size = 0.03
	l.modulate = c
	l.outline_size = 18
	l.billboard = BaseMaterial3D.BILLBOARD_FIXED_Y
	l.shaded = false
	l.position = pos
	add_child(l)

func _kiosk(pos: Vector3, rot: float) -> void:
	var k := place("return_kiosk", pos, rot, true, true)
	var cap := Look.pivotize(k, "cap")
	var box := Look.aabb(k)
	var it := Interactable.make(k, Vector3(box.size.x, 0.6, 0.4), Vector3(0, box.size.y * 0.5, box.end.z), "Back to the GARAGE (or press G)", Callable())
	it.used.connect(func(_p):
		if cap:
			var tw := create_tween()
			tw.tween_property(cap, "position:z", cap.position.z - 0.04, 0.08)
			tw.tween_property(cap, "position:z", cap.position.z, 0.2)
		Sfx.play("button_press", k.global_position, 0.0)
		Game.main.return_to_garage())

func _scatter() -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 42
	var placed := 0
	var tries := 0
	while placed < 140 and tries < 3000:
		tries += 1
		var x := rng.randf_range(-640, 640)
		var z := rng.randf_range(-640, 340)
		var h := height(x, z)
		if h > 14.0 or h < 1.0:
			continue
		if Vector2(x, z).length() < 90.0:
			continue
		if _rect_dist(x, z, Rect2(TRACK_C.x - TRACK_HALF - TRACK_R - 40, TRACK_C.y - TRACK_R - 40, (TRACK_HALF + TRACK_R + 40) * 2, (TRACK_R + 40) * 2)) < 1.0:
			continue
		if _rect_dist(x, z, Rect2(RUNWAY.position.x - 50, RUNWAY.position.y - 50, RUNWAY.size.x + 100, 180)) < 1.0:
			continue
		if _rect_dist(x, z, Rect2(-260, 230, 360, 200)) < 1.0:
			continue
		var r := rng.randf()
		var id := "cactus_tall" if r < 0.35 else ("cactus_small" if r < 0.65 else ("rock_small" if r < 0.9 else "rock_big"))
		var s := rng.randf_range(0.8, 1.4)
		place(id, Vector3(x, h - 0.15, z), rng.randf_range(0, 360), true, true, s)
		placed += 1
	# big mesa boulders along the rim for the skyline
	for i in 40:
		var a := TAU * i / 40.0
		var x := cos(a) * 690.0
		var z := sin(a) * 690.0
		if z > 330.0:
			continue
		place("rock_big", Vector3(x, height(x, z) - 6.0, z), rng.randf_range(0, 360), false, false, rng.randf_range(6.0, 11.0))

func set_active(on: bool) -> void:
	visible = on
	if on and Sfx.has("loop_wind"):
		if _wind == null:
			_wind = AudioStreamPlayer.new()
			_wind.stream = Sfx.stream("loop_wind")
			_wind.volume_db = -14.0
			add_child(_wind)
		_wind.play()
	elif _wind:
		_wind.stop()
	if _ocean:
		if on:
			_ocean.play()
		else:
			_ocean.stop()
