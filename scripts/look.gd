class_name Look
extends RefCounted
## Low-poly faceted art helpers: flat-shaded procedural meshes, material presets, glb model loading
## (every imported mesh is re-built with flat face normals and a subtle per-face shade jitter).

const MATS := {
	"pine": {"color": Color("d8ae74"), "rough": 0.85, "metal": 0.0, "density": 500.0, "cls": "wood"},
	"oak": {"color": Color("9c6a3e"), "rough": 0.8, "metal": 0.0, "density": 720.0, "cls": "wood"},
	"plywood": {"color": Color("cfa56c"), "rough": 0.85, "metal": 0.0, "density": 600.0, "cls": "wood"},
	"balsa": {"color": Color("ecdcaa"), "rough": 0.9, "metal": 0.0, "density": 160.0, "cls": "wood"},
	"bark": {"color": Color("6e4a2c"), "rough": 0.95, "metal": 0.0, "density": 650.0, "cls": "wood"},
	"steel": {"color": Color("8d959e"), "rough": 0.42, "metal": 0.85, "density": 7850.0, "cls": "metal"},
	"aluminium": {"color": Color("c9d0d6"), "rough": 0.35, "metal": 0.75, "density": 2700.0, "cls": "metal"},
	"copper": {"color": Color("c47a4c"), "rough": 0.35, "metal": 0.85, "density": 8900.0, "cls": "metal"},
	"iron": {"color": Color("5d6168"), "rough": 0.6, "metal": 0.7, "density": 7400.0, "cls": "metal"},
	"glass": {"color": Color(0.66, 0.85, 0.93, 0.35), "rough": 0.05, "metal": 0.0, "density": 2500.0, "cls": "glass"},
	"rubber": {"color": Color("2b2b2e"), "rough": 0.95, "metal": 0.0, "density": 1100.0, "cls": "rubber"},
	"plastic": {"color": Color("e9e6df"), "rough": 0.5, "metal": 0.0, "density": 950.0, "cls": "plastic"},
	"foam": {"color": Color("f1e3a6"), "rough": 1.0, "metal": 0.0, "density": 40.0, "cls": "foam"},
	"concrete": {"color": Color("9d9b94"), "rough": 0.95, "metal": 0.0, "density": 2300.0, "cls": "stone"},
	"lead": {"color": Color("5b5f69"), "rough": 0.55, "metal": 0.6, "density": 11300.0, "cls": "metal"},
	"canvas": {"color": Color("e8dcc0"), "rough": 0.95, "metal": 0.0, "density": 300.0, "cls": "fabric"},
}

static var _mat_cache := {}
static var _model_cache := {}
static var _conv_cache := {}

# ---------------------------------------------------------------- materials

static func mat(color: Color, rough := 0.8, metal := 0.0, emission := Color(0, 0, 0, 0), energy := 1.0) -> StandardMaterial3D:
	var key := "%s|%.2f|%.2f|%s|%.2f" % [color.to_html(), rough, metal, emission.to_html(), energy]
	if _mat_cache.has(key):
		return _mat_cache[key]
	var m := StandardMaterial3D.new()
	m.albedo_color = color
	m.roughness = rough
	m.metallic = metal
	m.vertex_color_use_as_albedo = true
	if color.a < 0.99:
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		m.cull_mode = BaseMaterial3D.CULL_DISABLED
	if emission.a > 0.0:
		m.emission_enabled = true
		m.emission = Color(emission.r, emission.g, emission.b)
		m.emission_energy_multiplier = energy
	_mat_cache[key] = m
	return m

static func preset(name: String) -> StandardMaterial3D:
	var d: Dictionary = MATS.get(name, MATS["plastic"])
	return mat(d.color, d.rough, d.metal)

static func glow(color: Color, energy := 2.0) -> StandardMaterial3D:
	var key := "glow|%s|%.2f" % [color.to_html(), energy]
	if _mat_cache.has(key):
		return _mat_cache[key]
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.albedo_color = color
	m.emission_enabled = true
	m.emission = Color(color.r, color.g, color.b)
	m.emission_energy_multiplier = energy
	if color.a < 0.99:
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		m.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
		m.cull_mode = BaseMaterial3D.CULL_DISABLED
		m.no_depth_test = false
	_mat_cache[key] = m
	return m

# ---------------------------------------------------------------- flat mesh builder

class Builder:
	var verts := PackedVector3Array()
	var norms := PackedVector3Array()
	var cols := PackedColorArray()
	var uvs := PackedVector2Array()
	var jitter := 0.07
	var tint := Color(1, 1, 1)
	var _n := 0

	## Like tri() but carries texture coordinates (used for imported textured meshes).
	func tri_uv(a: Vector3, b: Vector3, c: Vector3, ua: Vector2, ub: Vector2, uc: Vector2, outward: Vector3) -> void:
		var n := (c - a).cross(b - a)
		if n.length_squared() < 1e-14:
			return
		if outward != Vector3.ZERO and n.dot(outward) < 0.0:
			uvs.append(ua); uvs.append(uc); uvs.append(ub)
			tri(a, c, b)
		else:
			uvs.append(ua); uvs.append(ub); uvs.append(uc)
			tri(a, b, c)

	func tri(a: Vector3, b: Vector3, c: Vector3, outward := Vector3.ZERO) -> void:
		var n := (c - a).cross(b - a)
		if n.length_squared() < 1e-14:
			return
		n = n.normalized()
		if outward != Vector3.ZERO and n.dot(outward) < 0.0:
			var t := b
			b = c
			c = t
			n = -n
		_n += 1
		var h := float((_n * 2654435761) % 1000) / 1000.0
		var k := 1.0 + (h - 0.5) * 2.0 * jitter
		var col := Color(tint.r * k, tint.g * k, tint.b * k, tint.a)
		verts.append(a); verts.append(b); verts.append(c)
		norms.append(n); norms.append(n); norms.append(n)
		cols.append(col); cols.append(col); cols.append(col)

	## Convex planar polygon (ordered loop). Oriented so its normal points along `outward`.
	func poly(pts: Array, outward: Vector3) -> void:
		for i in range(1, pts.size() - 1):
			tri(pts[0], pts[i], pts[i + 1], outward)

	func quad(a: Vector3, b: Vector3, c: Vector3, d: Vector3, outward: Vector3) -> void:
		tri(a, b, c, outward)
		tri(a, c, d, outward)

	func is_empty() -> bool:
		return verts.is_empty()

	func commit(material: Material, into: ArrayMesh = null) -> ArrayMesh:
		var m := into if into else ArrayMesh.new()
		if verts.is_empty():
			return m
		var arr := []
		arr.resize(Mesh.ARRAY_MAX)
		arr[Mesh.ARRAY_VERTEX] = verts
		arr[Mesh.ARRAY_NORMAL] = norms
		arr[Mesh.ARRAY_COLOR] = cols
		if uvs.size() == verts.size():
			arr[Mesh.ARRAY_TEX_UV] = uvs
		m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
		m.surface_set_material(m.get_surface_count() - 1, material)
		return m

# Convex solid helper: every polygon is oriented away from `center`.
static func _convex_poly(b: Builder, pts: Array, center: Vector3) -> void:
	var c := Vector3.ZERO
	for p in pts:
		c += p
	c /= pts.size()
	b.poly(pts, c - center)

## Box with flat chamfered edges and cut corners (the signature faceted look).
static func chamfer_box(b: Builder, size: Vector3, ch: float, offset := Vector3.ZERO) -> void:
	var h := size * 0.5
	ch = minf(ch, minf(h.x, minf(h.y, h.z)) * 0.9)
	var o := offset
	var ax := [Vector3.RIGHT, Vector3.UP, Vector3.BACK]
	var hs := [h.x, h.y, h.z]
	# 6 faces
	for i in 3:
		for s in [-1.0, 1.0]:
			var u: int = (i + 1) % 3
			var v: int = (i + 2) % 3
			var pts := []
			for k in [[-1, -1], [1, -1], [1, 1], [-1, 1]]:
				var p: Vector3 = ax[i] * hs[i] * s + ax[u] * (hs[u] - ch) * k[0] + ax[v] * (hs[v] - ch) * k[1]
				pts.append(p + o)
			_convex_poly(b, pts, o)
	if ch <= 0.0001:
		return
	# 12 edges
	for i in 3:
		var u: int = (i + 1) % 3
		var v: int = (i + 2) % 3
		for su in [-1.0, 1.0]:
			for sv in [-1.0, 1.0]:
				var a1: Vector3 = ax[u] * hs[u] * su + ax[v] * (hs[v] - ch) * sv
				var a2: Vector3 = ax[u] * (hs[u] - ch) * su + ax[v] * hs[v] * sv
				var e: Vector3 = ax[i] * (hs[i] - ch)
				_convex_poly(b, [a1 - e + o, a1 + e + o, a2 + e + o, a2 - e + o], o)
	# 8 corners
	for sx in [-1.0, 1.0]:
		for sy in [-1.0, 1.0]:
			for sz in [-1.0, 1.0]:
				var p1 := Vector3(h.x * sx, (h.y - ch) * sy, (h.z - ch) * sz)
				var p2 := Vector3((h.x - ch) * sx, h.y * sy, (h.z - ch) * sz)
				var p3 := Vector3((h.x - ch) * sx, (h.y - ch) * sy, h.z * sz)
				_convex_poly(b, [p1 + o, p2 + o, p3 + o], o)

## Sweep a 2D profile (u -> frame Y, v -> frame Z) through frames whose X axis is the path tangent.
static func sweep(b: Builder, profile: PackedVector2Array, frames: Array, caps := true, flip := false) -> void:
	var area := 0.0
	var n := profile.size()
	for i in n:
		var p := profile[i]
		var q := profile[(i + 1) % n]
		area += p.x * q.y - q.x * p.y
	var ccw := area > 0.0
	var rings := []
	for f: Transform3D in frames:
		var ring := []
		for p in profile:
			ring.append(f.origin + f.basis.y * p.x + f.basis.z * p.y)
		rings.append(ring)
	for r in range(frames.size() - 1):
		var f: Transform3D = frames[r].interpolate_with(frames[r + 1], 0.5)
		for i in n:
			var j := (i + 1) % n
			var e := profile[j] - profile[i]
			var n2 := Vector2(e.y, -e.x) if ccw != flip else Vector2(-e.y, e.x)
			var out := f.basis.y * n2.x + f.basis.z * n2.y
			b.quad(rings[r][i], rings[r][j], rings[r + 1][j], rings[r + 1][i], out)
	if caps:
		var idx := Geometry2D.triangulate_polygon(profile)
		for c in [0, frames.size() - 1]:
			var f: Transform3D = frames[c]
			var out: Vector3 = -f.basis.x if c == 0 else f.basis.x
			for t in range(0, idx.size(), 3):
				b.tri(rings[c][idx[t]], rings[c][idx[t + 1]], rings[c][idx[t + 2]], out)

## Flat ring faces joining an outer and an inner profile at the first and last frame (hollow tube ends).
static func ring_caps(b: Builder, outer: PackedVector2Array, inner: PackedVector2Array, frames: Array) -> void:
	for c in [0, frames.size() - 1]:
		var f: Transform3D = frames[c]
		var out: Vector3 = -f.basis.x if c == 0 else f.basis.x
		var n := outer.size()
		for i in n:
			var j := (i + 1) % n
			var p := func(v: Vector2) -> Vector3: return f.origin + f.basis.y * v.x + f.basis.z * v.y
			b.quad(p.call(outer[i]), p.call(outer[j]), p.call(inner[j]), p.call(inner[i]), out)

static func straight_frames(length: float) -> Array:
	return [Transform3D(Basis.IDENTITY, Vector3(-length * 0.5, 0, 0)), Transform3D(Basis.IDENTITY, Vector3(length * 0.5, 0, 0))]

## Frames along a circular arc of total `length` bent by `deg` degrees about Z (bending toward +Y),
## centered so the arc midpoint sits at the origin.
static func bent_frames(length: float, deg: float, segs := 10) -> Array:
	var out := []
	if absf(deg) < 0.5:
		return straight_frames(length)
	var th := deg_to_rad(deg)
	var r := length / th
	for i in segs + 1:
		var a := -th * 0.5 + th * float(i) / segs
		var pos := Vector3(r * sin(a), r * (1.0 - cos(a)), 0)
		var basis := Basis(Vector3(0, 0, 1), a)
		out.append(Transform3D(basis, pos))
	return out

static func ngon(r: float, sides: int, rot := 0.0) -> PackedVector2Array:
	var p := PackedVector2Array()
	for i in sides:
		var a := rot + TAU * float(i) / sides
		p.append(Vector2(cos(a), sin(a)) * r)
	return p

static func rect(w_u: float, w_v: float) -> PackedVector2Array:
	return PackedVector2Array([Vector2(-w_u, -w_v) * 0.5, Vector2(w_u, -w_v) * 0.5, Vector2(w_u, w_v) * 0.5, Vector2(-w_u, w_v) * 0.5])

static func chamfer_rect(w_u: float, w_v: float, c: float) -> PackedVector2Array:
	var hu := w_u * 0.5
	var hv := w_v * 0.5
	c = minf(c, minf(hu, hv) * 0.8)
	return PackedVector2Array([Vector2(-hu + c, -hv), Vector2(hu - c, -hv), Vector2(hu, -hv + c), Vector2(hu, hv - c),
		Vector2(hu - c, hv), Vector2(-hu + c, hv), Vector2(-hu, hv - c), Vector2(-hu, -hv + c)])

# ---------------------------------------------------------------- imported models

static func has_model(id: String) -> bool:
	return ResourceLoader.exists("res://assets/models/%s.glb" % id)

## Instance of a flat-shaded copy of res://assets/models/<id>.glb (cached template, shared meshes).
static func model(id: String) -> Node3D:
	if not _model_cache.has(id):
		var path := "res://assets/models/%s.glb" % id
		var tmpl: Node3D
		if ResourceLoader.exists(path):
			var ps: PackedScene = load(path)
			tmpl = ps.instantiate()
			_convert(tmpl)
		else:
			push_warning("Missing model " + id)
			tmpl = Node3D.new()
			var mi := MeshInstance3D.new()
			var b := Builder.new()
			chamfer_box(b, Vector3(0.4, 0.4, 0.4), 0.05)
			mi.mesh = b.commit(mat(Color.MAGENTA))
			tmpl.add_child(mi)
		tmpl.name = id
		_model_cache[id] = tmpl
	return _model_cache[id].duplicate()

static func _convert(n: Node) -> void:
	if n is MeshInstance3D and n.mesh:
		var src: Mesh = n.mesh
		if not _conv_cache.has(src):
			_conv_cache[src] = _flatten(src, n)
		n.mesh = _conv_cache[src]
		for i in n.get_surface_override_material_count():
			n.set_surface_override_material(i, null)
	for c in n.get_children():
		_convert(c)

static func _flatten(src: Mesh, mi: MeshInstance3D) -> ArrayMesh:
	var out := ArrayMesh.new()
	for s in src.get_surface_count():
		var arrays := src.surface_get_arrays(s)
		var sv: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
		var sn = arrays[Mesh.ARRAY_NORMAL]
		var idx = arrays[Mesh.ARRAY_INDEX]
		var suv = arrays[Mesh.ARRAY_TEX_UV]
		var has_uv: bool = suv != null and suv.size() == sv.size()
		var b := Builder.new()
		b.jitter = 0.06
		var count: int = idx.size() if idx != null and idx.size() > 0 else sv.size()
		for t in range(0, count, 3):
			var i0: int = idx[t] if idx != null and idx.size() > 0 else t
			var i1: int = idx[t + 1] if idx != null and idx.size() > 0 else t + 1
			var i2: int = idx[t + 2] if idx != null and idx.size() > 0 else t + 2
			var hint := Vector3.ZERO
			if sn != null and sn.size() == sv.size():
				hint = sn[i0] + sn[i1] + sn[i2]
			else:
				hint = (sv[i2] - sv[i0]).cross(sv[i1] - sv[i0])
			if has_uv:
				b.tri_uv(sv[i0], sv[i1], sv[i2], suv[i0], suv[i1], suv[i2], hint)
			else:
				b.tri(sv[i0], sv[i1], sv[i2], hint)
		var m: Material = mi.get_surface_override_material(s)
		if m == null:
			m = src.surface_get_material(s)
		b.commit(_convert_mat(m), out)
		out.surface_set_name(out.get_surface_count() - 1, src.surface_get_name(s))
	return out

static func _convert_mat(m: Material) -> Material:
	if m == null:
		return mat(Color(0.7, 0.7, 0.7))
	if _conv_cache.has(m):
		return _conv_cache[m]
	var out: Material = m
	if m is StandardMaterial3D:
		out = m.duplicate()
		out.vertex_color_use_as_albedo = true
		out.cull_mode = BaseMaterial3D.CULL_BACK
		if out.albedo_color.a < 0.99:
			out.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
			out.cull_mode = BaseMaterial3D.CULL_DISABLED
		if out.emission_enabled:
			out.emission_energy_multiplier = maxf(out.emission_energy_multiplier, 1.6)
	_conv_cache[m] = out
	return out

## Bounding box of all meshes below `root`, in `root`'s local space.
static func aabb(root: Node3D) -> AABB:
	var result := AABB()
	var first := true
	for mi in root.find_children("*", "MeshInstance3D", true, false):
		var xf: Transform3D = root.global_transform.affine_inverse() * mi.global_transform if root.is_inside_tree() else _rel_xform(root, mi)
		var box: AABB = xf * mi.get_aabb()
		if first:
			result = box
			first = false
		else:
			result = result.merge(box)
	if root is MeshInstance3D:
		result = root.get_aabb() if first else result.merge(root.get_aabb())
	return result

static func _rel_xform(root: Node3D, n: Node3D) -> Transform3D:
	var xf := Transform3D.IDENTITY
	var cur: Node = n
	while cur and cur != root:
		if cur is Node3D:
			xf = cur.transform * xf
		cur = cur.get_parent()
	return xf

## Re-parent group node `group` (found by name) under a new pivot Node3D placed at `pivot` (root space;
## defaults to the group's bounding-box center). Returns the pivot, or null if the group is missing.
static func pivotize(root: Node3D, group: String, pivot = null) -> Node3D:
	var g: Node3D = root.find_child(group, true, false)
	if g == null:
		return null
	var at: Vector3 = pivot if pivot != null else aabb_of(root, g).get_center()
	var p := Node3D.new()
	p.name = group + "_pivot"
	var parent := g.get_parent()
	parent.add_child(p)
	p.position = _rel_xform(root, parent).affine_inverse() * at
	var gx := g.transform
	parent.remove_child(g)
	p.add_child(g)
	g.transform = Transform3D(gx.basis, gx.origin - p.position)
	return p

static func aabb_of(root: Node3D, g: Node3D) -> AABB:
	var result := AABB()
	var first := true
	var nodes := g.find_children("*", "MeshInstance3D", true, false)
	if g is MeshInstance3D:
		nodes.append(g)
	for mi in nodes:
		var box: AABB = _rel_xform(root, mi) * mi.get_aabb()
		result = box if first else result.merge(box)
		first = false
	return result

## Static trimesh collision for every mesh under `root` (environment props).
static func add_static_collision(root: Node3D, layer := 1, convex := false) -> StaticBody3D:
	var body := StaticBody3D.new()
	body.collision_layer = layer
	body.collision_mask = 0
	root.add_child(body)
	for mi in root.find_children("*", "MeshInstance3D", true, false):
		var cs := CollisionShape3D.new()
		var key := [mi.mesh, convex]
		if not _shape_cache.has(key):
			_shape_cache[key] = mi.mesh.create_convex_shape(true, false) if convex else mi.mesh.create_trimesh_shape()
		cs.shape = _shape_cache[key]
		cs.transform = _rel_xform(root, mi)
		body.add_child(cs)
	return body

static var _shape_cache := {}

## Workshop sign: dark chamfered board with a glowing colour strip, bold title and optional subtitle.
## The labels are reachable as board.get_meta("title") / board.get_meta("sub").
static func sign_board(title: String, sub: String, color: Color, width := 2.0, height := 0.7) -> Node3D:
	var root := Node3D.new()
	var b := Look.Builder.new()
	b.jitter = 0.03
	chamfer_box(b, Vector3(width, height, 0.06), 0.03)
	var mi := MeshInstance3D.new()
	mi.mesh = b.commit(mat(Color("16202b"), 0.6, 0.3))
	root.add_child(mi)
	var sb := Look.Builder.new()
	sb.jitter = 0.0
	chamfer_box(sb, Vector3(width - 0.08, 0.04, 0.02), 0.008, Vector3(0, -height * 0.5 + 0.06, 0.035))
	chamfer_box(sb, Vector3(0.05, height - 0.14, 0.02), 0.008, Vector3(-width * 0.5 + 0.07, 0, 0.035))
	var strip := MeshInstance3D.new()
	strip.mesh = sb.commit(glow(color, 2.5))
	root.add_child(strip)
	var t := Label3D.new()
	t.text = title
	t.font_size = 96
	t.pixel_size = height * 0.0036 if sub != "" else height * 0.0052
	t.modulate = color.lerp(Color.WHITE, 0.25)
	t.outline_size = 0
	t.shaded = false
	t.position = Vector3(0.04, height * (0.12 if sub != "" else 0.0), 0.036)
	root.add_child(t)
	var s := Label3D.new()
	s.text = sub
	s.font_size = 48
	s.pixel_size = height * 0.0026
	s.modulate = Color(0.85, 0.9, 1.0)
	s.outline_size = 0
	s.shaded = false
	s.autowrap_mode = TextServer.AUTOWRAP_WORD
	s.width = (width - 0.3) / s.pixel_size
	s.position = Vector3(0.04, -height * 0.2, 0.036)
	root.add_child(s)
	root.set_meta("title", t)
	root.set_meta("sub", s)
	return root

## Recolor all surfaces of meshes below `root` whose material has emission (e.g. glowing lamps).
static func set_emission(root: Node, color: Color, energy: float) -> void:
	for mi in root.find_children("*", "MeshInstance3D", true, false):
		for s in mi.mesh.get_surface_count():
			var m: Material = mi.mesh.surface_get_material(s)
			if m is StandardMaterial3D and m.emission_enabled:
				var d: StandardMaterial3D = m.duplicate()
				d.emission = color
				d.emission_energy_multiplier = energy
				mi.set_surface_override_material(s, d)
