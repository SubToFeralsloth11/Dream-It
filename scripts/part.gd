class_name Part
extends Node3D
## One physical piece inside an Assembly. Owns its visual and registers its collision shapes on the
## parent Assembly (RigidBody3D) through the shape-owner API, so many parts form one rigid body.

var id := ""
var def := {}
var size := Vector3.ONE        # stock pieces: x = length axis
var bend := 0.0                # degrees, bendable stock only
var paint = null               # Color or null
var heat := 0.0                # 0..1, metal glows and becomes bendable above 0.45
var power := 1.0               # wrench tuning: 0.25 .. 1.0
var reversed := false          # wrench: flip direction of thrusters / wheels
var visual: Node3D
var local_aabb := AABB()
var shapes := []               # [[Shape3D, Transform3D], ...] in part space
var mass := 1.0
var volume := 0.01
var _owners := []
var spin: Node3D               # rotating sub-node (wheels, props, rotors)
var steer_node: Node3D         # wheel steering pivot / motor steering
var fx: Node3D                 # flame / light effects
var light: Light3D
# runtime (driven by Assembly)
var wheel_comp := 0.0
var wheel_contact := false
var spin_speed := 0.0
var role := ""                 # flap role: elevator / aileron / rudder
var role_sign := 1.0
var _heat_q := -1

func setup(part_id: String, custom_size = null, mat := "") -> Part:
	id = part_id
	def = Catalog.get_def(id).duplicate()
	if mat != "" and mat != def.get("mat", ""):
		def.mat = mat
		var m_name: String = {"oak": "Oak", "pine": "Pine", "plywood": "Ply", "balsa": "Balsa", "steel": "Steel", "aluminium": "Aluminium", "copper": "Copper", "iron": "Iron", "lead": "Lead"}.get(mat, mat.capitalize())
		def.name = "%s %s" % [m_name, def.name.get_slice(" ", def.name.get_slice_count(" ") - 1)]
	name = id
	if custom_size != null:
		size = custom_size
	else:
		size = def.get("size", Vector3.ONE)
	return self

func fn() -> String:
	return def.get("fn", "")

func cls() -> String:
	return Catalog.mat_class(def)

func is_stock() -> bool:
	return def.get("shape", "model") != "model"

func display_name() -> String:
	var n: String = def.get("name", id)
	if is_stock() and size != def.get("size", size):
		n += " (%.2fm)" % size.x
	if absf(bend) > 1.0:
		n += " bent %d°" % int(round(bend))
	return n

func build() -> void:
	if visual:
		visual.queue_free()
		visual = null
	spin = null
	steer_node = null
	shapes.clear()
	if is_stock():
		_build_stock()
	else:
		_build_model()
	add_child(visual)
	_apply_look()

# ------------------------------------------------------------------ stock geometry

func _build_stock() -> void:
	var b := Look.Builder.new()
	var mdef: Dictionary = Look.MATS.get(def.mat, Look.MATS["plastic"])
	var shape: String = def.shape
	var L := size.x
	var frames := Look.bent_frames(L, bend) if absf(bend) > 0.5 else Look.straight_frames(L)
	var ch: float = clampf(minf(size.y, size.z) * 0.22, 0.0008, 0.014)
	match shape:
		"box":
			if absf(bend) > 0.5:
				Look.sweep(b, Look.chamfer_rect(size.y, size.z, ch), frames)
			else:
				Look.chamfer_box(b, size, ch)
		"cyl":
			Look.sweep(b, Look.ngon(size.y * 0.5, def.get("sides", 8), PI / 8.0), frames)
		"tube":
			var outer := Look.rect(size.y, size.z)
			var inner := Look.rect(size.y * 0.75, size.z * 0.75)
			Look.sweep(b, outer, frames, false)
			Look.sweep(b, inner, frames, false, true)
			Look.ring_caps(b, outer, inner, frames)
		"ibeam":
			var h := size.y * 0.5
			var w := size.z * 0.5
			var t := size.y * 0.09
			var web := size.z * 0.08
			Look.sweep(b, PackedVector2Array([Vector2(-h, -w), Vector2(-h + t, -w), Vector2(-h + t, -web), Vector2(h - t, -web),
				Vector2(h - t, -w), Vector2(h, -w), Vector2(h, w), Vector2(h - t, w), Vector2(h - t, web), Vector2(-h + t, web),
				Vector2(-h + t, w), Vector2(-h, w)]), frames)
		"angle":
			var h := size.y * 0.5
			var w := size.z * 0.5
			var t := size.y * 0.16
			Look.sweep(b, PackedVector2Array([Vector2(-h, -w), Vector2(-h + t, -w), Vector2(-h + t, w - t), Vector2(h, w - t),
				Vector2(h, w), Vector2(-h, w)]), frames)
		"corrugated":
			var pts := PackedVector2Array()
			var w := size.z
			var amp := size.y * 0.4
			var th := 0.004
			var n := 16
			for i in n + 1:
				var v := -w * 0.5 + w * float(i) / n
				pts.append(Vector2(amp * (1.0 if i % 2 == 0 else -1.0) + th * 0.5, v))
			for i in range(n, -1, -1):
				var v := -w * 0.5 + w * float(i) / n
				pts.append(Vector2(amp * (1.0 if i % 2 == 0 else -1.0) - th * 0.5, v))
			Look.sweep(b, pts, frames)
		"wedge":
			var h := size * 0.5
			var p := [Vector3(-h.x, -h.y, -h.z), Vector3(h.x, -h.y, -h.z), Vector3(h.x, -h.y, h.z), Vector3(-h.x, -h.y, h.z),
				Vector3(-h.x, h.y, -h.z), Vector3(h.x, h.y, -h.z)]
			b.poly([p[0], p[1], p[2], p[3]], Vector3.DOWN)
			b.poly([p[0], p[1], p[5], p[4]], Vector3.FORWARD)
			b.poly([p[4], p[5], p[2], p[3]], Vector3(0, h.z, h.y))
			b.poly([p[0], p[4], p[3]], Vector3.LEFT)
			b.poly([p[1], p[5], p[2]], Vector3.RIGHT)
		"disc":
			var fr := [Transform3D(Basis(Vector3.UP, Vector3.BACK, Vector3.RIGHT), Vector3(0, -size.y * 0.5, 0)),
				Transform3D(Basis(Vector3.UP, Vector3.BACK, Vector3.RIGHT), Vector3(0, size.y * 0.5, 0))]
			Look.sweep(b, Look.ngon(size.x * 0.5, 14), fr)
	var mi := MeshInstance3D.new()
	mi.name = "mesh"
	var material: Material = Look.preset(def.mat)
	mi.mesh = b.commit(material)
	if id == "log":
		_add_log_rings(mi.mesh, frames)
	visual = Node3D.new()
	visual.name = "visual"
	visual.add_child(mi)
	local_aabb = mi.mesh.get_aabb()
	# collision
	if absf(bend) > 0.5:
		for i in frames.size() - 1:
			var f: Transform3D = frames[i].interpolate_with(frames[i + 1], 0.5)
			var seg: float = frames[i].origin.distance_to(frames[i + 1].origin) * 1.02
			var bs := BoxShape3D.new()
			bs.size = Vector3(maxf(seg, 0.01), maxf(size.y, 0.01), maxf(size.z, 0.01))
			shapes.append([bs, f])
	else:
		match shape:
			"cyl":
				var cs := CylinderShape3D.new()
				cs.radius = size.y * 0.5
				cs.height = size.x
				shapes.append([cs, Transform3D(Basis(Vector3.BACK, PI / 2.0), Vector3.ZERO)])
			"disc":
				var cs := CylinderShape3D.new()
				cs.radius = size.x * 0.5
				cs.height = size.y
				shapes.append([cs, Transform3D.IDENTITY])
			"wedge":
				var cv := ConvexPolygonShape3D.new()
				cv.points = mi.mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
				shapes.append([cv, Transform3D.IDENTITY])
			_:
				var bs := BoxShape3D.new()
				bs.size = Vector3(maxf(size.x, 0.01), maxf(size.y, 0.01), maxf(size.z, 0.01))
				shapes.append([bs, Transform3D.IDENTITY])
	volume = size.x * size.y * size.z
	match shape:
		"cyl": volume *= PI / 4.0
		"disc": volume *= PI / 4.0
		"wedge": volume *= 0.5
		"tube": volume *= 0.44
		"ibeam": volume *= 0.3
		"angle": volume *= 0.3
		"corrugated": volume = size.x * size.z * 0.004
	mass = maxf(0.05, volume * mdef.density)

func _add_log_rings(mesh: ArrayMesh, frames: Array) -> void:
	# pale end-grain caps so a log reads as cut wood
	var b := Look.Builder.new()
	var prof := Look.ngon(size.y * 0.5 - 0.012, def.get("sides", 8), PI / 8.0)
	var idx := Geometry2D.triangulate_polygon(prof)
	for c in [0, frames.size() - 1]:
		var f: Transform3D = frames[c]
		var out: Vector3 = -f.basis.x if c == 0 else f.basis.x
		var pts := []
		for p in prof:
			pts.append(f.origin + out * 0.002 + f.basis.y * p.x + f.basis.z * p.y)
		for t in range(0, idx.size(), 3):
			b.tri(pts[idx[t]], pts[idx[t + 1]], pts[idx[t + 2]], out)
	b.commit(Look.mat(Color("d9b98a"), 0.9), mesh)

# ------------------------------------------------------------------ model parts

func _build_model() -> void:
	visual = Look.model(def.model)
	visual.name = "visual"
	local_aabb = Look.aabb(visual)
	var f := fn()
	if visual.find_child("spin", true, false):
		spin = Look.pivotize(visual, "spin", Vector3.ZERO)
	match f:
		"wheel":
			# steering pivot wraps the whole wheel visual
			var steer := Node3D.new()
			steer.name = "steer"
			var inner := visual
			visual = Node3D.new()
			visual.name = "visual"
			visual.add_child(steer)
			steer.add_child(inner)
			steer_node = steer
			if spin == null:
				spin = inner
			var r := radius()
			var cs := CylinderShape3D.new()
			cs.radius = r * 0.82
			cs.height = local_aabb.size.x * 0.9
			shapes.append([cs, Transform3D(Basis(Vector3.BACK, PI / 2.0), Vector3.ZERO)])
		"boat_motor":
			var steer := Node3D.new()
			steer.name = "steer"
			var inner := visual
			visual = Node3D.new()
			visual.name = "visual"
			visual.add_child(steer)
			steer.add_child(inner)
			steer_node = steer
	if shapes.is_empty():
		var pts := PackedVector3Array()
		for mi in visual.find_children("*", "MeshInstance3D", true, false):
			var xf := Look._rel_xform(visual, mi)
			var arr: PackedVector3Array = mi.mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
			for s in range(1, mi.mesh.get_surface_count()):
				arr.append_array(mi.mesh.surface_get_arrays(s)[Mesh.ARRAY_VERTEX])
			var step := maxi(1, arr.size() / 600)
			for i in range(0, arr.size(), step):
				pts.append(xf * arr[i])
		var cv := ConvexPolygonShape3D.new()
		cv.points = pts
		shapes.append([cv, Transform3D.IDENTITY])
	var s := local_aabb.size
	volume = s.x * s.y * s.z * float(def.get("fill", 0.35))
	mass = float(def.get("mass", 5.0))
	_add_fx()

func radius() -> float:
	return maxf(local_aabb.size.y, local_aabb.size.z) * 0.5

func _add_fx() -> void:
	match fn():
		"thruster", "jet", "rocket":
			fx = _flame(Color(0.35, 0.7, 1.0) if fn() == "thruster" else Color(1.0, 0.55, 0.15), fn() == "rocket")
		"headlight":
			var sl := SpotLight3D.new()
			sl.spot_range = 40.0
			sl.spot_angle = 28.0
			sl.light_energy = 6.0
			sl.light_color = Color(1.0, 0.95, 0.82)
			sl.position = Vector3(0, 0, local_aabb.position.z - 0.02)
			sl.visible = false
			visual.add_child(sl)
			light = sl
		"lamp":
			var ol := OmniLight3D.new()
			ol.omni_range = 7.0
			ol.light_energy = 1.6
			ol.light_color = Color(1.0, 0.85, 0.6)
			visual.add_child(ol)
			light = ol

func _flame(color: Color, big: bool) -> Node3D:
	var root := Node3D.new()
	root.name = "flame"
	var back := local_aabb.end.z
	root.position = Vector3(local_aabb.get_center().x, local_aabb.get_center().y, back)
	var r: float = minf(local_aabb.size.x, local_aabb.size.y) * 0.32
	var b := Look.Builder.new()
	b.jitter = 0.0
	var frames := [Transform3D(Basis(Vector3.BACK, Vector3.UP, Vector3.LEFT), Vector3.ZERO),
		Transform3D(Basis(Vector3.BACK, Vector3.UP, Vector3.LEFT), Vector3(0, 0, r * 1.6)),
		Transform3D(Basis(Vector3.BACK, Vector3.UP, Vector3.LEFT), Vector3(0, 0, r * 4.5))]
	var prof := Look.ngon(r, 7)
	var mi := MeshInstance3D.new()
	# cone-ish: 3 rings shrinking
	var rings := [prof, Look.ngon(r * 0.75, 7), Look.ngon(r * 0.05, 7)]
	for k in 2:
		for i in 7:
			var j := (i + 1) % 7
			var f0: Transform3D = frames[k]
			var f1: Transform3D = frames[k + 1]
			var a: Vector3 = f0.origin + f0.basis.y * rings[k][i].x + f0.basis.z * rings[k][i].y
			var bb: Vector3 = f0.origin + f0.basis.y * rings[k][j].x + f0.basis.z * rings[k][j].y
			var c: Vector3 = f1.origin + f1.basis.y * rings[k + 1][j].x + f1.basis.z * rings[k + 1][j].y
			var d: Vector3 = f1.origin + f1.basis.y * rings[k + 1][i].x + f1.basis.z * rings[k + 1][i].y
			b.quad(a, bb, c, d, (a + bb) * 0.5 - f0.origin)
	mi.mesh = b.commit(Look.glow(Color(color.r, color.g, color.b, 0.7), 4.0))
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	root.add_child(mi)
	var ol := OmniLight3D.new()
	ol.light_color = color
	ol.omni_range = 6.0 if big else 3.5
	ol.light_energy = 2.5
	ol.position = Vector3(0, 0, r * 1.5)
	root.add_child(ol)
	root.visible = false
	visual.add_child(root)
	return root

# ------------------------------------------------------------------ look: paint + heat

func set_paint(c) -> void:
	paint = c
	_apply_look()

func set_heat(h: float) -> void:
	heat = clampf(h, 0.0, 1.0)
	var q := int(heat * 12.0)
	if q != _heat_q:
		_heat_q = q
		_apply_look()

static func heat_color(h: float) -> Color:
	if h < 0.5:
		return Color(0.6, 0.05, 0.0).lerp(Color(1.0, 0.3, 0.0), h * 2.0)
	return Color(1.0, 0.3, 0.0).lerp(Color(1.0, 0.85, 0.45), (h - 0.5) * 2.0)

func _apply_look() -> void:
	if visual == null:
		return
	var hot := heat > 0.08 and cls() == "metal"
	for mi in visual.find_children("*", "MeshInstance3D", true, false):
		if mi.get_parent() and mi.get_parent().name == "flame":
			continue
		for s in mi.mesh.get_surface_count():
			var base: Material = mi.mesh.surface_get_material(s)
			if not (base is StandardMaterial3D):
				continue
			if paint == null and not hot:
				mi.set_surface_override_material(s, null)
				continue
			var m: StandardMaterial3D = base.duplicate()
			if paint != null and (is_stock() or (base.metallic < 0.6 and base.albedo_color.v > 0.18 and not base.emission_enabled)):
				m.albedo_color = paint
				m.metallic = minf(m.metallic, 0.3)
			if hot:
				m.emission_enabled = true
				m.emission = heat_color(heat)
				m.emission_energy_multiplier = heat * 3.0
			mi.set_surface_override_material(s, m)

# ------------------------------------------------------------------ physics registration

## One shape owner per shape (each needs its own offset). Owners point back at this Part, so a ray
## hit's shape index resolves to the part: body.shape_owner_get_owner(body.shape_find_owner(i)).
func register(body: RigidBody3D) -> void:
	for sh in shapes:
		var oid := body.create_shape_owner(self)
		body.shape_owner_add_shape(oid, sh[0])
		body.shape_owner_set_transform(oid, transform * sh[1])
		_owners.append(oid)

func unregister(body: RigidBody3D) -> void:
	for oid in _owners:
		body.remove_shape_owner(oid)
	_owners.clear()

## World-space vertical extent, used for buoyancy.
func world_height() -> float:
	var b := global_transform.basis
	var h := local_aabb.size * 0.5
	return (absf(b.x.y) * h.x + absf(b.y.y) * h.y + absf(b.z.y) * h.z) * 2.0

func world_center() -> Vector3:
	return global_transform * local_aabb.get_center()

func to_dict() -> Dictionary:
	var d := {"id": id, "xf": var_to_str(transform)}
	if def.get("mat", "") != Catalog.get_def(id).get("mat", ""):
		d.mat = def.mat
	if is_stock():
		d.size = var_to_str(size)
	if absf(bend) > 0.5:
		d.bend = bend
	if paint != null:
		d.paint = paint.to_html()
	if power < 0.99:
		d.power = power
	if reversed:
		d.rev = true
	return d

static func from_dict(d: Dictionary) -> Part:
	var p := Part.new()
	p.setup(d.id, str_to_var(d.size) if d.has("size") else null, d.get("mat", ""))
	p.bend = d.get("bend", 0.0)
	if d.has("paint"):
		p.paint = Color.html(d.paint)
	p.power = d.get("power", 1.0)
	p.reversed = d.get("rev", false)
	p.transform = str_to_var(d.xf)
	p.build()
	return p
