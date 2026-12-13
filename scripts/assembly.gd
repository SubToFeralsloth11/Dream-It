class_name Assembly
extends RigidBody3D
## A rigid group of Parts joined by fasteners (nails, screws, welds). Runs all vehicle physics:
## raycast wheel suspension, thrusters, rotors, wings, buoyancy, balloons, gyros.

const AIR_DENSITY := 1.225 * 1.8   # a bit thicker than real air so homemade planes fly
const WATER_DENSITY := 1000.0

var parts: Array = []
var links: Array = []    # {a: Part, b: Part, kind: String, pos: Vector3 (a-local), dir: Vector3 (a-local), node: Node3D}
var controls := {"throttle": 0.0, "steer": 0.0, "pitch": 0.0, "roll": 0.0, "lift": 0.0, "boost": 0.0, "brake": 0.0}
var driver_seat: Part = null
var lights_on := false
var anchored := false
var _by_fn := {}
var _impact_cd := 0.0
var _bend_cd := 0.0
var _loops := {}
var _bounds_r := 1.0

func _init() -> void:
	collision_layer = Game.LAYER_PARTS
	collision_mask = Game.LAYER_WORLD | Game.LAYER_PARTS | Game.LAYER_PLAYER
	contact_monitor = true
	max_contacts_reported = 6
	center_of_mass_mode = RigidBody3D.CENTER_OF_MASS_MODE_CUSTOM
	continuous_cd = true
	angular_damp = 0.6
	linear_damp = 0.02
	physics_material_override = PhysicsMaterial.new()
	physics_material_override.friction = 0.85

static func create(parent: Node, xf: Transform3D) -> Assembly:
	var a := Assembly.new()
	a.name = "Assembly"
	parent.add_child(a)
	a.global_transform = xf
	return a

## Spawns a single new part as its own assembly.
static func spawn_part(parent: Node, id: String, xf: Transform3D, custom_size = null, mat := "") -> Assembly:
	var a := create(parent, xf)
	var p := Part.new().setup(id, custom_size, mat)
	p.build()
	a.add_part(p, xf)
	a.recompute()
	return a

func add_part(p: Part, global_xf: Transform3D) -> void:
	add_child(p)
	p.global_transform = global_xf
	p.register(self)
	parts.append(p)

func recompute() -> void:
	var m := 0.0
	var com := Vector3.ZERO
	var bounce := 0.0
	_by_fn.clear()
	_bounds_r = 0.5
	for p: Part in parts:
		m += p.mass
		com += p.transform * p.local_aabb.get_center() * p.mass
		bounce = maxf(bounce, float(p.def.get("bounce", 0.0)))
		var f := p.fn()
		if f != "":
			if not _by_fn.has(f):
				_by_fn[f] = []
			_by_fn[f].append(p)
		_bounds_r = maxf(_bounds_r, p.position.length() + p.local_aabb.size.length() * 0.5)
	mass = maxf(m, 0.05)
	center_of_mass = com / maxf(m, 0.0001)
	inertia = Vector3.ZERO
	physics_material_override.bounce = bounce if parts.size() == 1 else bounce * 0.4
	for p in parts:
		p.role = ""
	_assign_flap_roles()
	_update_loops()

func list(f: String) -> Array:
	return _by_fn.get(f, [])

func has_fn(f: String) -> bool:
	return _by_fn.has(f)

func part_from_shape(shape_idx: int) -> Part:
	if shape_idx < 0:
		return null
	var o := shape_find_owner(shape_idx)
	return shape_owner_get_owner(o) as Part

func seats() -> Array:
	return list("seat")

func bounds_radius() -> float:
	return _bounds_r

# ------------------------------------------------------------------ joining / splitting

## Join `other` into this assembly with a fastener link between parts a (ours) and b (theirs).
func merge(other: Assembly) -> void:
	if other == self or other == null:
		return
	var total := mass + other.mass
	var lv: Vector3 = (linear_velocity * mass + other.linear_velocity * other.mass) / maxf(total, 0.001)
	if other.anchored:
		set_anchored(true)
	for p: Part in other.parts.duplicate():
		var gx := p.global_transform
		p.unregister(other)
		other.remove_child(p)
		add_child(p)
		p.global_transform = gx
		p.register(self)
		parts.append(p)
	links.append_array(other.links)
	if other.driver_seat:
		driver_seat = other.driver_seat
		controls = other.controls
	other.parts.clear()
	other.links.clear()
	other.queue_free()
	recompute()
	linear_velocity = lv
	angular_velocity = angular_velocity * 0.5

func add_link(a: Part, b: Part, kind: String, world_pos: Vector3, world_dir: Vector3) -> Dictionary:
	var pos := a.global_transform.affine_inverse() * world_pos
	var dir := (a.global_transform.basis.inverse() * world_dir).normalized()
	var l := {"a": a, "b": b, "kind": kind, "pos": pos, "dir": dir, "node": make_fastener(kind, pos, dir)}
	a.add_child(l.node)
	links.append(l)
	return l

static func make_fastener(kind: String, pos: Vector3, dir: Vector3) -> Node3D:
	var n: Node3D
	match kind:
		"nail":
			n = Look.model("nail")
			n.position = pos + dir * 0.046
		"screw":
			n = Look.model("screw")
			n.position = pos + dir * 0.027
		_:
			n = Node3D.new()
			var b := Look.Builder.new()
			for i in 5:
				var o := Vector3(randf_range(-0.035, 0.035), randf_range(-0.035, 0.035), 0)
				Look.chamfer_box(b, Vector3(0.028, 0.028, 0.02) * randf_range(0.7, 1.2), 0.006, o)
			var mi := MeshInstance3D.new()
			mi.mesh = b.commit(Look.mat(Color("4a4d52"), 0.5, 0.8))
			n.add_child(mi)
			n.position = pos
	n.name = kind
	if absf(dir.dot(Vector3.UP)) > 0.99:
		n.basis = Basis.looking_at(dir, Vector3.RIGHT)
	else:
		n.basis = Basis.looking_at(dir, Vector3.UP)
	return n

## Remove every fastener touching `p` and split off whatever is no longer connected.
## Returns the number of fasteners removed.
func unfasten(p: Part) -> int:
	var removed := 0
	for l in links.duplicate():
		if l.a == p or l.b == p:
			if is_instance_valid(l.node):
				l.node.queue_free()
			links.erase(l)
			removed += 1
	if removed > 0:
		split_components()
	return removed

func split_components() -> Array:
	var adj := {}
	for p in parts:
		adj[p] = []
	for l in links:
		if adj.has(l.a) and adj.has(l.b):
			adj[l.a].append(l.b)
			adj[l.b].append(l.a)
	var seen := {}
	var comps := []
	for p in parts:
		if seen.has(p):
			continue
		var comp := []
		var stack := [p]
		seen[p] = true
		while not stack.is_empty():
			var c = stack.pop_back()
			comp.append(c)
			for nb in adj[c]:
				if not seen.has(nb):
					seen[nb] = true
					stack.append(nb)
		comps.append(comp)
	if comps.size() <= 1:
		return [self]
	# keep the component holding the driver seat (or the biggest) in this body
	var keep := 0
	for i in comps.size():
		if driver_seat and comps[i].has(driver_seat):
			keep = i
			break
		if comps[i].size() > comps[keep].size():
			keep = i
	var out := [self]
	for i in comps.size():
		if i == keep:
			continue
		var na := Assembly.create(get_parent(), global_transform)
		na.anchored = false
		for p: Part in comps[i]:
			var gx := p.global_transform
			p.unregister(self)
			remove_child(p)
			parts.erase(p)
			na.add_child(p)
			p.global_transform = gx
			p.register(na)
			na.parts.append(p)
		for l in links.duplicate():
			if comps[i].has(l.a):
				links.erase(l)
				na.links.append(l)
		na.recompute()
		na.linear_velocity = linear_velocity
		na.angular_velocity = angular_velocity
		out.append(na)
	recompute()
	return out

## Remove a part entirely (used by saws and cutters). Splits what is left if needed.
func remove_part(p: Part) -> void:
	for l in links.duplicate():
		if l.a == p or l.b == p:
			if is_instance_valid(l.node) and l.a != p:
				l.node.queue_free()
			links.erase(l)
	p.unregister(self)
	parts.erase(p)
	remove_child(p)
	if driver_seat == p:
		driver_seat = null
	if parts.is_empty():
		queue_free()
	else:
		recompute()
		split_components()

func set_anchored(on: bool) -> void:
	anchored = on
	freeze_mode = RigidBody3D.FREEZE_MODE_STATIC
	freeze = on

# ------------------------------------------------------------------ vehicle physics

func _driver_frame() -> Basis:
	if driver_seat and is_instance_valid(driver_seat):
		return driver_seat.global_transform.basis.orthonormalized()
	var s := seats()
	if not s.is_empty():
		return s[0].global_transform.basis.orthonormalized()
	return global_transform.basis.orthonormalized()

func _assign_flap_roles() -> void:
	var s := seats()
	var fb: Basis = s[0].transform.basis if not s.is_empty() else Basis.IDENTITY
	var com := center_of_mass
	for p: Part in list("flap"):
		var n_local: Vector3 = p.transform.basis * _thin_axis(p)
		var up: Vector3 = fb.y
		var rel: Vector3 = fb.inverse() * (p.transform * p.local_aabb.get_center() - com)
		if absf(n_local.normalized().dot(up)) > 0.6:
			if absf(rel.x) > 0.45:
				p.role = "aileron"
				p.role_sign = signf(rel.x)
			else:
				p.role = "elevator"
				p.role_sign = 1.0 if rel.z > 0.0 else -1.0
		else:
			p.role = "rudder"
			p.role_sign = 1.0 if rel.z > 0.0 else -1.0

static func _thin_axis(p: Part) -> Vector3:
	var s := p.local_aabb.size
	if s.y <= s.x and s.y <= s.z:
		return Vector3.UP
	if s.x <= s.z:
		return Vector3.RIGHT
	return Vector3.BACK

func _point_vel(world_pos: Vector3) -> Vector3:
	return linear_velocity + angular_velocity.cross(world_pos - (global_transform * center_of_mass))

func _force_at(f: Vector3, world_pos: Vector3) -> void:
	apply_force(f, world_pos - global_position)

func is_driven() -> bool:
	return driver_seat != null and is_instance_valid(driver_seat) and driver_seat.get_parent() == self

func _physics_process(delta: float) -> void:
	_impact_cd = maxf(0.0, _impact_cd - delta)
	_bend_cd = maxf(0.0, _bend_cd - delta)
	if freeze:
		return
	var g := Game.gravity_at(global_position)
	gravity_scale = g / 9.8
	linear_damp = 0.35 if g == 0.0 else 0.02
	var water := Game.water_level(global_position)
	for p: Part in parts:
		if p.heat > 0.0:
			var wet := water > -1e8 and p.world_center().y < water
			p.set_heat(p.heat - delta * (0.6 if wet else 0.025))
			if wet and p.heat > 0.2 and randf() < 0.1:
				Sfx.play("sizzle", p.world_center(), -4.0)
				Fx.burst("steam", p.world_center(), Vector3.UP, 0.5)
	var driven := is_driven()
	var c := controls if driven else {"throttle": 0.0, "steer": 0.0, "pitch": 0.0, "roll": 0.0, "lift": 0.0, "boost": 0.0, "brake": 0.0}
	var frame := _driver_frame()
	var com_w := global_transform * center_of_mass
	var v := linear_velocity
	var speed := v.length()
	var active := sleeping == false
	if not active:
		return
	# air drag (whole body)
	if speed > 0.5 and g > 0.0:
		var area: float = clampf(0.25 * sqrt(mass), 0.3, 6.0)
		apply_central_force(-v * speed * 0.5 * 1.225 * 0.6 * area)
	# per-part effects
	if water > -1e8:
		_buoyancy(water, g)
	if g > 0.0:
		for p: Part in list("balloon"):
			_force_at(Vector3.UP * float(p.def.power) * p.power * (g / 9.8), p.world_center())
	for p: Part in list("wing") + list("flap"):
		_aero(p, c)
	_wheels(delta, c, frame, g)
	_thrust(delta, c, frame, g, water)
	for p: Part in list("gyro"):
		var up := global_transform.basis.y
		var tilt := up.cross(Vector3.UP)
		apply_torque(tilt * mass * 30.0 * p.power - angular_velocity * mass * 4.0 * p.power)
		if p.spin:
			p.spin.rotate_y(delta * 30.0)
	for p: Part in list("steering"):
		if p.spin:
			p.spin.rotation.z = lerp(p.spin.rotation.z, -c.steer * 1.6, delta * 8.0)
	for p: Part in list("spinner"):
		if p.spin:
			p.spin.rotate_z(delta * 8.0 * c.throttle)

## Buoyancy sampled at the 8 octants of each part's box, so a tilted hull pushes harder on its low
## side and rights itself (a single centre point would let boats capsize).
func _buoyancy(water: float, g: float) -> void:
	var gg: float = maxf(g, 9.8)
	for p: Part in parts:
		var cw := p.world_center()
		var h: float = maxf(p.world_height(), 0.04)
		if cw.y - h * 0.5 > water:
			continue
		var hs := p.local_aabb.size * 0.25
		var c := p.local_aabb.get_center()
		var xf := p.global_transform
		var hh := h * 0.5
		var vol := p.volume / 8.0
		for sx in [-1.0, 1.0]:
			for sy in [-1.0, 1.0]:
				for sz in [-1.0, 1.0]:
					var wp: Vector3 = xf * (c + Vector3(hs.x * sx, hs.y * sy, hs.z * sz))
					var sub: float = clampf((water - (wp.y - hh * 0.5)) / hh, 0.0, 1.0)
					if sub <= 0.0:
						continue
					var pv := _point_vel(wp)
					_force_at(Vector3.UP * vol * sub * WATER_DENSITY * gg, wp)
					var k := sub * (4.0 + vol * 900.0)
					_force_at(-pv * k - Vector3(0, pv.y, 0) * k * 1.5, wp)

func _aero(p: Part, c: Dictionary) -> void:
	var n: Vector3 = (p.global_transform.basis * _thin_axis(p)).normalized()
	var chord := -p.global_transform.basis.z.normalized()
	var span := n.cross(chord).normalized()
	var pos := p.world_center()
	var v := _point_vel(pos)
	v -= span * v.dot(span)
	var sp := v.length()
	if sp < 1.0:
		return
	var s := p.local_aabb.size
	var area: float = (s.x * s.y * s.z) / maxf(_thin_axis(p).dot(s), 0.001)
	var q := 0.5 * AIR_DENSITY * sp * sp
	var vn := v.dot(n)
	# flat-plate normal force (lift + induced drag) plus camber lift when flying forward
	var f := -n * (vn * sp) * 0.5 * AIR_DENSITY * area * 4.5
	var fwd := v.dot(chord)
	if p.fn() == "wing" and absf(_thin_axis(p).y) > 0.5 and fwd > 0.0:
		f += n * q * area * 0.35 * clampf(fwd / sp, 0.0, 1.0)
	if p.fn() == "flap" and p.role != "":
		var inp := 0.0
		match p.role:
			"elevator": inp = -c.pitch * p.role_sign
			"aileron": inp = -c.roll * p.role_sign
			"rudder": inp = -c.steer * p.role_sign
		f += n * q * area * 0.9 * inp * clampf(fwd / sp, 0.0, 1.0)
		if p.visual:
			p.visual.rotation.x = lerp(p.visual.rotation.x, -inp * 0.45, 0.15)
	f -= v.normalized() * q * area * 0.03
	var cap := mass * 60.0
	if f.length() > cap:
		f = f.normalized() * cap
	_force_at(f, pos)

func _wheels(delta: float, c: Dictionary, frame: Basis, g: float) -> void:
	var wheels := list("wheel")
	if wheels.is_empty():
		return
	var space := get_world_3d().direct_space_state
	var n_contact := 0
	var share := mass / wheels.size()
	var seat_fwd := -frame.z
	var com_w := global_transform * center_of_mass
	for p: Part in wheels:
		var r := p.radius()
		var axle := p.global_transform.basis.x.normalized()
		var up := global_transform.basis.y
		up = (up - axle * axle.dot(up)).normalized()
		var bump := r * 0.35
		var droop := r * 0.3
		var center := p.global_transform.origin
		var origin := center + up * bump
		var L := bump + r + droop
		var q := PhysicsRayQueryParameters3D.create(origin, origin - up * L, Game.LAYER_WORLD | Game.LAYER_PARTS, [get_rid()])
		var hit := space.intersect_ray(q)
		var steer_a := 0.0
		var rel := frame.inverse() * (center - com_w)
		if rel.z < -0.15:
			steer_a = -c.steer * deg_to_rad(32.0) / (1.0 + linear_velocity.length() * 0.03)
		if p.steer_node:
			p.steer_node.rotation.y = lerp(p.steer_node.rotation.y, steer_a, 0.3)
		var fwd := axle.cross(up).normalized()
		if fwd.dot(seat_fwd) < 0.0:
			fwd = -fwd
		fwd = fwd.rotated(up, steer_a)
		var side := up.cross(fwd).normalized()
		if hit.is_empty():
			p.wheel_contact = false
			p.wheel_comp = lerp(p.wheel_comp, 0.0, 0.2)
			if p.steer_node:
				p.steer_node.position = (p.global_transform.basis.inverse() * up) * (-droop)
			p.spin_speed = lerp(p.spin_speed, c.throttle * 25.0, delta * 2.0)
		else:
			n_contact += 1
			var d: float = origin.distance_to(hit.position)
			var comp := L - d
			var k := share * 9.8 / droop
			var damp := 2.0 * sqrt(k * share) * 0.4
			var comp_vel := (comp - p.wheel_comp) / delta
			p.wheel_comp = comp
			p.wheel_contact = true
			var fs: float = maxf(0.0, k * comp + damp * comp_vel)
			fs = minf(fs, share * 9.8 * 6.0)
			var contact: Vector3 = hit.position
			_force_at(up * fs, contact + up * 0.05)
			var pv := _point_vel(contact)
			var v_long := pv.dot(fwd)
			var v_lat := pv.dot(side)
			var mu := 1.1 * float(p.def.get("grip", 1.0))
			var fmax := mu * fs
			var f_lat: float = clampf(-v_lat * share * 12.0, -fmax, fmax)
			var drive := 0.0
			var dir := -1.0 if p.reversed else 1.0
			if c.brake > 0.0:
				drive = clampf(-v_long * share * 8.0, -fmax, fmax)
			else:
				drive = c.throttle * float(p.def.power) * p.power * dir
				if c.throttle == 0.0:
					drive = -v_long * share * 0.15
				drive = clampf(drive, -fmax, fmax)
			_force_at(side * f_lat + fwd * drive, contact + up * 0.1)
			p.spin_speed = v_long / r
			if p.steer_node:
				p.steer_node.position = (p.global_transform.basis.inverse() * up) * (bump + r - d)
			# hit body gets the reaction (push other parts around)
			if hit.collider is RigidBody3D:
				hit.collider.apply_force(-up * fs * 0.5, contact - hit.collider.global_position)
		if p.spin:
			p.spin.rotate_x(-p.spin_speed * delta)
	_set_loop("engine", has_fn("wheel") and is_driven(), absf(c.throttle), 0.7 + linear_velocity.length() * 0.025)

func _thrust(delta: float, c: Dictionary, frame: Basis, g: float, water: float) -> void:
	var t: float = maxf(c.throttle, 0.0)
	for f in ["thruster", "jet", "propeller"]:
		for p: Part in list(f):
			var dir := -p.global_transform.basis.z * (-1.0 if p.reversed else 1.0)
			if t > 0.0:
				_force_at(dir * float(p.def.power) * p.power * t, p.world_center())
			if p.fx:
				p.fx.visible = t > 0.05
				p.fx.scale = Vector3.ONE * (0.6 + 0.5 * t + randf() * 0.15)
			if p.spin:
				p.spin_speed = lerp(p.spin_speed, (6.0 if is_driven() else 0.0) + t * 40.0, delta * 2.0)
				p.spin.rotate_z(p.spin_speed * delta)
	for p: Part in list("rocket"):
		var on: bool = c.boost > 0.0
		if on:
			_force_at(-p.global_transform.basis.z * float(p.def.power) * p.power, p.world_center())
			if is_driven():
				Game.shake(0.03)
		if p.fx:
			p.fx.visible = on
			p.fx.scale = Vector3.ONE * (1.2 + randf() * 0.4)
	_set_loop("thruster", has_fn("thruster") or has_fn("jet"), t, 0.8 + t * 0.5)
	_set_loop("rocket", has_fn("rocket"), c.boost, 1.0)
	_set_loop("propeller", has_fn("propeller"), maxf(t, 0.25) if is_driven() else 0.0, 0.7 + t * 0.6)
	# lift engines: hold altitude, climb / sink on Space / Shift
	var lifters: Array = list("rotor") + list("hover")
	if not lifters.is_empty() and is_driven():
		var vy := linear_velocity.y
		var target: float = c.lift * 6.0
		var need: float = mass * ((target - vy) * 2.5 + g)
		var total_power := 0.0
		for p in lifters:
			total_power += float(p.def.power) * p.power
		for p: Part in lifters:
			var share: float = float(p.def.power) * p.power / maxf(total_power, 1.0)
			var upv := p.global_transform.basis.y
			var amount: float = clampf(need * share / maxf(upv.y, 0.3), 0.0, float(p.def.power) * p.power)
			_force_at(upv * amount, p.world_center())
			if p.spin:
				p.spin_speed = lerp(p.spin_speed, 18.0 + amount / float(p.def.power) * 20.0, delta * 2.0)
				p.spin.rotate_y(p.spin_speed * delta)
		# tilt control + self-leveling so drones are flyable
		var only_lift := not (has_fn("wheel") or has_fn("thruster") or has_fn("jet") or has_fn("propeller"))
		var pitch_in: float = (c.throttle if only_lift else 0.0) + c.pitch
		var tq: Vector3 = frame.x * (-pitch_in * 0.35) + frame.z * (c.roll * 0.35)
		var up := global_transform.basis.y
		var level := up.cross(Vector3.UP)
		apply_torque((tq + level * 0.8) * mass * 8.0 - Vector3(angular_velocity.x, 0, angular_velocity.z) * mass * 2.0)
		apply_torque(Vector3.UP * (-c.steer * mass * 4.0) - Vector3(0, angular_velocity.y, 0) * mass * 1.5)
	elif not lifters.is_empty():
		for p: Part in lifters:
			if p.spin:
				p.spin_speed = lerp(p.spin_speed, 0.0, delta)
				p.spin.rotate_y(p.spin_speed * delta)
	_set_loop("rotor", not lifters.is_empty() and is_driven(), 1.0, 0.9 + c.lift * 0.15)
	# outboard motors only push with the prop underwater
	for p: Part in list("boat_motor"):
		if p.steer_node:
			p.steer_node.rotation.y = lerp(p.steer_node.rotation.y, c.steer * 0.5, 0.2)
		var bottom := p.global_transform * Vector3(0, p.local_aabb.position.y + 0.08, p.local_aabb.end.z - 0.1)
		var wet := bottom.y < water + 0.12
		var dir := -(p.global_transform.basis * Basis(Vector3.UP, p.steer_node.rotation.y if p.steer_node else 0.0)).z
		var thr: float = c.throttle * (1.0 if c.throttle > 0 else 0.5)
		if wet and thr != 0.0:
			_force_at(dir * float(p.def.power) * p.power * thr, bottom)
		if p.spin:
			p.spin_speed = lerp(p.spin_speed, thr * 40.0 if is_driven() else 0.0, delta * 3.0)
			p.spin.rotate_z(p.spin_speed * delta)
	_set_loop("boat", has_fn("boat_motor") and is_driven(), 0.4 + absf(c.throttle), 0.8 + absf(c.throttle) * 0.5)
	for p: Part in list("headlight"):
		if p.light:
			p.light.visible = lights_on

func _set_loop(name: String, on: bool, vol: float, pitch: float) -> void:
	if not on:
		if _loops.has(name):
			_loops[name].stop()
		return
	if not _loops.has(name):
		if not Sfx.has("loop_" + name):
			return
		_loops[name] = Sfx.loop("loop_" + name, self)
	var pl: AudioStreamPlayer3D = _loops[name]
	pl.position = center_of_mass
	if not pl.playing:
		pl.play()
	pl.volume_db = lerp(pl.volume_db, linear_to_db(clampf(vol, 0.05, 1.0)) - 4.0, 0.1)
	pl.pitch_scale = clampf(pitch, 0.4, 2.5)

func _update_loops() -> void:
	for k in _loops.keys():
		_loops[k].stop()

func honk() -> void:
	for p: Part in list("horn"):
		Sfx.play("horn", p.world_center(), 2.0)

# ------------------------------------------------------------------ contacts: impacts + anvil bending

func _integrate_forces(state: PhysicsDirectBodyState3D) -> void:
	for i in state.get_contact_count():
		var imp := state.get_contact_impulse(i).length()
		var other := state.get_contact_collider_object(i)
		var p := part_from_shape(state.get_contact_local_shape(i))
		if p == null:
			continue
		var pos := state.get_contact_collider_position(i)
		if other is Node and other.is_in_group("anvil") and _bend_cd <= 0.0 and p.def.get("bend", false) and p.heat > 0.45 and imp > mass * 1.2:
			_bend_cd = 0.35
			call_deferred("_anvil_bend", p, pos, state.get_contact_local_normal(i))
		elif imp > mass * 1.5 and _impact_cd <= 0.0:
			_impact_cd = 0.12
			var vol: float = clampf(linear_to_db(imp / (mass * 8.0)), -24.0, 3.0)
			Sfx.play("impact_" + _impact_kind(p.cls()), pos, vol)
			if imp > mass * 6.0:
				Game.shake(clampf(imp / (mass * 30.0), 0.05, 0.6), pos)

static func _impact_kind(cls: String) -> String:
	match cls:
		"metal": return "metal"
		"wood": return "wood"
		"glass": return "glass"
		"rubber", "foam", "fabric": return "soft"
	return "plastic"

func _anvil_bend(p: Part, pos: Vector3, normal: Vector3) -> void:
	if not is_instance_valid(p) or p.get_parent() != self:
		return
	var up_local := p.global_transform.basis.inverse() * normal
	bend_part(p, 15.0 * (1.0 if up_local.y >= 0.0 else -1.0))
	Sfx.play("anvil_clang", pos, 2.0)
	Game.notify("Clang! %s bent to %d°" % [p.def.name, int(p.bend)], Color(1, 0.6, 0.2))

## Bends a hot bendable stock part by `deg` (rebuilds mesh + collision in place).
func bend_part(p: Part, deg: float) -> void:
	Game.event("bend")
	p.bend = clampf(p.bend + deg, -180.0, 180.0)
	p.unregister(self)
	p.build()
	p.register(self)
	recompute()

func to_dict() -> Dictionary:
	var pd := []
	for p in parts:
		pd.append(p.to_dict())
	var ld := []
	for l in links:
		ld.append({"a": parts.find(l.a), "b": parts.find(l.b), "kind": l.kind, "pos": var_to_str(l.pos), "dir": var_to_str(l.dir)})
	return {"xf": var_to_str(global_transform), "parts": pd, "links": ld, "anchored": anchored}

static func from_dict(parent: Node, d: Dictionary) -> Assembly:
	var a := create(parent, str_to_var(d.xf))
	for pd in d.parts:
		var p := Part.from_dict(pd)
		var lx := p.transform
		a.add_child(p)
		p.transform = lx
		p.register(a)
		a.parts.append(p)
	for ld in d.links:
		if ld.a < 0 or ld.a >= a.parts.size():
			continue
		var pa: Part = a.parts[ld.a]
		var pb: Part = a.parts[ld.b] if ld.b >= 0 and ld.b < a.parts.size() else null
		var pos: Vector3 = str_to_var(ld.pos)
		var dir: Vector3 = str_to_var(ld.dir)
		var l := {"a": pa, "b": pb, "kind": ld.kind, "pos": pos, "dir": dir, "node": make_fastener(ld.kind, pos, dir)}
		pa.add_child(l.node)
		a.links.append(l)
	a.recompute()
	if d.get("anchored", false):
		a.set_anchored(true)
	return a
