extends Node
## Everything the player's tools do: beam grabber, hammer + nails, drill + screws, welding torch,
## hand saw, crowbar, paint gun, wrench. Owned by the player; driven from player._physics_process.

const TOOL_INFO := {
	"grabber": {"name": "Beam Grabber", "hint": "Hold LMB grab · Wheel distance · R+mouse rotate · T straighten · RMB fling · F anchor",
		"keys": [["LMB", "hold to grab"], ["WHEEL", "distance"], [["R", "MOUSE"], "rotate"], ["Q", "hold: grid snap + ghost"], ["T", "straighten"], ["RMB", "fling"], ["F", "anchor"]]},
	"hammer": {"name": "Hammer & Nails", "hint": "Hold LMB to hold a nail · RMB to hammer (3 hits) · RMB on hot metal bends it",
		"keys": [["LMB", "hold a nail"], ["RMB", "hammer it ×3"], ["RMB", "on hot metal: bend"]]},
	"drill": {"name": "Drill & Screws", "hint": "Hold LMB on a part to drive a screw into whatever is behind it",
		"keys": [["LMB", "hold: drive a screw through"]]},
	"torch": {"name": "Welding Torch", "hint": "Hold LMB on touching metal parts to weld · also heats metal",
		"keys": [["LMB", "hold: weld metal seams / heat metal"]]},
	"saw": {"name": "Hand Saw", "hint": "Hold LMB on wood/plastic/foam to cut it where you aim",
		"keys": [["LMB", "hold: cut where you aim"]]},
	"crowbar": {"name": "Crowbar", "hint": "Hold LMB on a part to pry it loose (removes its nails/screws/welds)",
		"keys": [["LMB", "hold: pry a part loose"]]},
	"paint_gun": {"name": "Paint Gun", "hint": "LMB paint a part · Ctrl+LMB paint the whole build · RMB next color",
		"keys": [["LMB", "paint part"], [["CTRL", "LMB"], "paint build"], ["RMB", "next colour"]]},
	"wrench": {"name": "Wrench", "hint": "LMB engine/wheel power 100→25% · RMB reverse direction",
		"keys": [["LMB", "power 100→25%"], ["RMB", "reverse"]]},
}
const REACH := 3.6

var player: Node
# grabber
var grab: Assembly = null
var grab_local := Vector3.ZERO
var grab_dist := 3.0
var grab_rot := Basis.IDENTITY
var rotating := false
var _was_anchored := false
var _beam: MeshInstance3D
var _beam_mesh: ImmediateMesh
var _beam_light: OmniLight3D
var _beam_loop: AudioStreamPlayer
# held actions
var action := ""
var act_part: Part = null
var act_pos := Vector3.ZERO      # part-local
var act_dir := Vector3.ZERO      # part-local, into the surface
var act_progress := 0.0
var preview: Node3D = null
var hits := 0
var _swing_cd := 0.0
var _hit_at := -1.0
var _fx_t := 0.0
var paint_idx := 0
var _loop: AudioStreamPlayer3D
var _loop_name := ""

func _ready() -> void:
	_beam_mesh = ImmediateMesh.new()
	_beam = MeshInstance3D.new()
	_beam.mesh = _beam_mesh
	_beam.material_override = Look.glow(Color(0.35, 0.85, 1.0, 0.55), 3.5)
	_beam.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_beam.top_level = true
	add_child(_beam)
	_beam_light = OmniLight3D.new()
	_beam_light.light_color = Color(0.4, 0.85, 1.0)
	_beam_light.omni_range = 3.0
	_beam_light.light_energy = 2.0
	_beam_light.top_level = true
	_beam_light.visible = false
	add_child(_beam_light)

func tool() -> String:
	return player.current_tool()

func info(id: String) -> Dictionary:
	return TOOL_INFO.get(id, {"name": id, "hint": ""})

func consumes_mouse() -> bool:
	return grab != null and rotating

func mouse_motion(rel: Vector2) -> void:
	var cam_b: Basis = player.cam.global_transform.basis
	var r := Basis(Vector3.UP, rel.x * 0.008) * Basis(Vector3.RIGHT, rel.y * 0.008)
	grab_rot = r * grab_rot

func wheel(d: int) -> bool:
	if grab:
		grab_dist = clampf(grab_dist - d * 0.35, 1.2, 14.0)
		return true
	return false

func progress() -> float:
	return act_progress if action in ["nail", "screw", "weld", "saw", "pry"] else -1.0

func cancel() -> void:
	if grab:
		_release()
	_end_action()

# ------------------------------------------------------------------ main tick

func tick(delta: float) -> void:
	_swing_cd = maxf(0.0, _swing_cd - delta)
	_fx_t -= delta
	var t: Dictionary = player.target
	var on_screen: bool = player._on_screen()
	var lmb := Input.is_action_pressed("primary") and not on_screen
	var lmb_p := Input.is_action_just_pressed("primary") and not on_screen
	var rmb_p := Input.is_action_just_pressed("secondary") and not on_screen
	var part: Part = t.get("part") if t.get("dist", 99.0) < REACH else null
	match tool():
		"grabber": _grabber(delta, t, lmb, lmb_p, rmb_p)
		"hammer": _hammer(delta, t, part, lmb, rmb_p)
		"drill": _drill(delta, t, part, lmb)
		"torch": _torch(delta, t, part, lmb)
		"saw": _saw(delta, t, part, lmb)
		"crowbar": _crowbar(delta, t, part, lmb)
		"paint_gun": _paint(t, part, lmb, rmb_p)
		"wrench": _wrench(part, lmb_p, rmb_p)
	if grab == null:
		_beam.visible = false
		_beam_light.visible = false

# ------------------------------------------------------------------ grabber

func _grabber(delta: float, t: Dictionary, lmb: bool, lmb_p: bool, rmb_p: bool) -> void:
	if grab and not is_instance_valid(grab):
		grab = null
	if grab == null:
		player.vm.hold = ""
		if lmb_p and t.get("asm") and t.dist < 12.0:
			_start_grab(t)
		elif lmb_p:
			player.vm.play("recoil", 0.2)
			Sfx.play("beam_miss", null, -10.0)
		if Input.is_action_just_pressed("anchor") and t.get("asm") and t.dist < 12.0:
			var a: Assembly = t.asm
			a.set_anchored(not a.anchored)
			Game.notify("Anchored in place" if a.anchored else "Released anchor", Color(0.6, 0.9, 1.0))
			Sfx.play("anchor_on" if a.anchored else "anchor_off", t.pos)
		return
	player.vm.hold = "beam"
	rotating = Input.is_action_pressed("rotate_obj")
	if Input.is_action_just_pressed("align_obj"):
		var world: Basis = (player.cam.global_transform.basis * grab_rot).orthonormalized()
		var e := world.get_euler()
		var step := deg_to_rad(45.0)
		e = Vector3(round(e.x / step) * step, round(e.y / step) * step, round(e.z / step) * step)
		grab_rot = player.cam.global_transform.basis.inverse() * Basis.from_euler(e)
		Sfx.play("click", null, -6.0)
	if Input.is_action_just_pressed("anchor"):
		_was_anchored = true
		_release()
		Game.notify("Anchored in place", Color(0.6, 0.9, 1.0))
		return
	if not lmb:
		_release()
		return
	if rmb_p:
		var a := grab
		_release()
		a.linear_velocity = -player.cam.global_transform.basis.z * 14.0
		Sfx.play("fling", null, -2.0)
		player.vm.play("recoil", 0.25)
		return
	var cam: Transform3D = player.cam.global_transform
	var tp := cam.origin - cam.basis.z * grab_dist
	var cur := grab.global_transform * grab_local
	var com := grab.global_transform * grab.center_of_mass
	var want_b := (cam.basis * grab_rot).orthonormalized()
	if Input.is_action_pressed("snap"):
		# precision placement: 15° rotation steps and a 5 cm grid, previewed by an amber ghost
		var e := want_b.get_euler()
		var st := deg_to_rad(15.0)
		want_b = Basis.from_euler(Vector3(roundf(e.x / st) * st, roundf(e.y / st) * st, roundf(e.z / st) * st))
		var origin := (tp - want_b * grab_local).snapped(Vector3.ONE * 0.05)
		if origin != _ghost_origin:
			_ghost_origin = origin
			Sfx.play("click", null, -20.0, 1.8)
		tp = origin + want_b * grab_local
		_show_ghost(Transform3D(want_b, origin))
	else:
		_hide_ghost()
	var cur_b := grab.global_transform.basis.orthonormalized()
	var q := (want_b * cur_b.inverse()).get_rotation_quaternion()
	if q.w < 0.0:
		q = -q
	var ang := 2.0 * acos(clampf(q.w, -1.0, 1.0))
	var axis := Vector3(q.x, q.y, q.z)
	var av := Vector3.ZERO
	if axis.length() > 0.0001:
		av = axis.normalized() * ang * 9.0
	grab.angular_velocity = grab.angular_velocity.lerp(av.limit_length(12.0), 0.5)
	var want_v := ((tp - cur) * 11.0).limit_length(30.0)
	var lv := want_v - grab.angular_velocity.cross(cur - com)
	grab.linear_velocity = grab.linear_velocity.lerp(lv, 0.6)
	grab.sleeping = false
	_draw_beam(player.vm.tip_global(), cur, -cam.basis.z)

func _start_grab(t: Dictionary) -> void:
	grab = t.asm
	if grab.is_driven():
		grab = null
		return
	_was_anchored = grab.anchored
	if grab.anchored:
		grab.set_anchored(false)
	grab_local = grab.global_transform.affine_inverse() * t.pos
	grab_dist = t.dist
	grab_rot = player.cam.global_transform.basis.inverse() * grab.global_transform.basis.orthonormalized()
	grab.sleeping = false
	Sfx.play("beam_on", null, -3.0)
	Game.event("grab")
	if _beam_loop == null and Sfx.has("loop_beam"):
		_beam_loop = AudioStreamPlayer.new()
		_beam_loop.stream = Sfx.stream("loop_beam")
		_beam_loop.volume_db = -10.0
		add_child(_beam_loop)
	if _beam_loop:
		_beam_loop.play()

var _ghost: Node3D
var _ghost_origin := Vector3.INF

func _show_ghost(xf: Transform3D) -> void:
	if _ghost == null:
		_ghost = Node3D.new()
		_ghost.top_level = true
		add_child(_ghost)
		var m := StandardMaterial3D.new()
		m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		m.albedo_color = Color(1.0, 0.78, 0.25, 0.3)
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		m.cull_mode = BaseMaterial3D.CULL_DISABLED
		var inv := grab.global_transform.affine_inverse()
		for p: Part in grab.parts:
			for mi in p.visual.find_children("*", "MeshInstance3D", true, false):
				var g := MeshInstance3D.new()
				g.mesh = mi.mesh
				g.material_override = m
				g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				g.transform = inv * mi.global_transform
				_ghost.add_child(g)
	_ghost.global_transform = xf

func _hide_ghost() -> void:
	if _ghost:
		_ghost.queue_free()
		_ghost = null
	_ghost_origin = Vector3.INF

func _release() -> void:
	if _ghost and grab and is_instance_valid(grab):
		grab.global_transform = _ghost.global_transform
	_hide_ghost()
	if grab and is_instance_valid(grab):
		if Game.gravity_at(grab.global_position) == 0.0:
			grab.linear_velocity = Vector3.ZERO
			grab.angular_velocity = Vector3.ZERO
		if _was_anchored:
			grab.linear_velocity = Vector3.ZERO
			grab.angular_velocity = Vector3.ZERO
			grab.set_anchored(true)
		Sfx.play("beam_off", null, -6.0)
	grab = null
	rotating = false
	_was_anchored = false
	if _beam_loop:
		_beam_loop.stop()

func _draw_beam(from: Vector3, to: Vector3, fwd: Vector3) -> void:
	_beam.visible = true
	_beam_light.visible = true
	_beam_light.global_position = to
	_beam_light.light_energy = 1.6 + sin(Time.get_ticks_msec() * 0.03) * 0.4
	_beam_mesh.clear_surfaces()
	_beam_mesh.surface_begin(Mesh.PRIMITIVE_TRIANGLES)
	var cam_pos: Vector3 = player.cam.global_position
	var d := from.distance_to(to)
	var ctrl := from + fwd * d * 0.55
	var n := 18
	var tm := Time.get_ticks_msec() * 0.001
	for strand in 3:
		var width: float = [0.05, 0.016, 0.012][strand]
		var prev := Vector3.ZERO
		for i in n + 1:
			var s := float(i) / n
			var p := from.lerp(ctrl, s).lerp(ctrl.lerp(to, s), s)
			if strand == 2:
				var side := (to - from).cross(Vector3.UP).normalized()
				var up := side.cross(to - from).normalized()
				p += (side * cos(s * 14.0 - tm * 9.0) + up * sin(s * 14.0 - tm * 9.0)) * 0.05 * sin(s * PI)
			if i > 0:
				var seg := p - prev
				var to_cam := (cam_pos - p).normalized()
				var w := seg.cross(to_cam).normalized() * width * (0.6 + 0.4 * sin(s * PI))
				_beam_mesh.surface_add_vertex(prev - w)
				_beam_mesh.surface_add_vertex(prev + w)
				_beam_mesh.surface_add_vertex(p + w)
				_beam_mesh.surface_add_vertex(prev - w)
				_beam_mesh.surface_add_vertex(p + w)
				_beam_mesh.surface_add_vertex(p - w)
			prev = p
	_beam_mesh.surface_end()

# ------------------------------------------------------------------ shared helpers for held actions

func _begin(kind: String, part: Part, t: Dictionary) -> void:
	_end_action()
	action = kind
	act_part = part
	act_pos = part.global_transform.affine_inverse() * t.pos
	act_dir = (part.global_transform.basis.inverse() * -t.normal).normalized()
	act_progress = 0.0
	hits = 0
	if kind == "nail" or kind == "screw":
		preview = Look.model(kind)
		part.add_child(preview)
		_place_preview(0.0)

func _place_preview(depth: float) -> void:
	if preview == null:
		return
	var length := 0.1 if action == "nail" else 0.06
	preview.position = act_pos - act_dir * (length * 0.5 - 0.008) + act_dir * depth * (length - 0.012)
	var up := Vector3.RIGHT if absf(act_dir.dot(Vector3.UP)) > 0.99 else Vector3.UP
	preview.basis = Basis.looking_at(act_dir, up)
	if action == "screw":
		preview.rotate_object_local(Vector3.FORWARD, depth * 40.0)

func _end_action() -> void:
	if preview and is_instance_valid(preview):
		preview.queue_free()
	preview = null
	action = ""
	act_part = null
	act_progress = 0.0
	hits = 0
	_stop_loop()
	if player and player.vm:
		player.vm.hold = ""

func _same_target(part: Part) -> bool:
	return act_part != null and is_instance_valid(act_part) and part == act_part

func _world_pos() -> Vector3:
	return act_part.global_transform * act_pos

func _world_dir() -> Vector3:
	return (act_part.global_transform.basis * act_dir).normalized()

func _play_loop(name: String, at: Vector3) -> void:
	if _loop_name != name:
		_stop_loop()
		if not Sfx.has(name):
			return
		_loop = Sfx.loop(name, player.vm.r_hand)
		_loop_name = name
	if _loop and not _loop.playing:
		_loop.play()

func _stop_loop() -> void:
	if _loop and is_instance_valid(_loop):
		_loop.queue_free()
	_loop = null
	_loop_name = ""

## Finds the part behind/touching `a` at world `pos` along `dir` (into a), within `depth`.
func find_partner(a: Part, pos: Vector3, dir: Vector3, depth: float) -> Part:
	var space: PhysicsDirectSpaceState3D = player.get_world_3d().direct_space_state
	var q := PhysicsRayQueryParameters3D.create(pos + dir * 0.002, pos + dir * depth, Game.LAYER_PARTS, [player.get_rid()])
	q.hit_from_inside = false
	var hit := space.intersect_ray(q)
	if not hit.is_empty() and hit.collider is Assembly:
		var p: Part = hit.collider.part_from_shape(hit.shape)
		if p and p != a:
			return p
	var sq := PhysicsShapeQueryParameters3D.new()
	var sph := SphereShape3D.new()
	sph.radius = 0.06
	sq.shape = sph
	sq.transform = Transform3D(Basis.IDENTITY, pos + dir * 0.03)
	sq.collision_mask = Game.LAYER_PARTS
	for r in space.intersect_shape(sq, 12):
		if r.collider is Assembly:
			var p: Part = r.collider.part_from_shape(r.shape)
			if p and p != a:
				return p
	return null

## Joins a and b with a fastener at the current action point. Returns true if joined.
func join(kind: String, a: Part, b: Part) -> void:
	var pos := _world_pos()
	var dir := _world_dir()
	var aa: Assembly = a.get_parent()
	if b == null:
		aa.add_link(a, a, kind, pos, dir)
		Game.notify("The %s went in, but nothing is behind it. Overlap two parts first!" % kind, Color(1, 0.85, 0.5))
		return
	var ba: Assembly = b.get_parent()
	var host := aa
	if ba != aa:
		host = aa if aa.parts.size() >= ba.parts.size() else ba
		host.merge(ba if host == aa else aa)
	host.add_link(a, b, kind, pos, dir)
	Game.event("join")
	_announce_vehicle(host)
	var words := {"nail": "Nailed", "screw": "Screwed", "weld": "Welded"}
	Game.notify("%s %s to %s" % [words.get(kind, "Joined"), a.def.name, b.def.name], Color(0.6, 1.0, 0.6))
	Game.shake(0.35)
	Sfx.play("join_" + kind, pos, 0.0)

## First time a build gets a seat plus something that moves it: celebrate.
func _announce_vehicle(a: Assembly) -> void:
	if not a.has_fn("seat"):
		return
	var moves := false
	for f in ["wheel", "thruster", "jet", "propeller", "rotor", "hover", "boat_motor", "rocket", "balloon"]:
		moves = moves or a.has_fn(f)
	if not moves:
		return
	var kind: String = Game.main.build_kind(a)
	if a.has_meta("announced_" + kind):
		return
	a.set_meta("announced_" + kind, true)
	Game.event("alive")
	Game.hud.banner("IT'S ALIVE!", "%s ready: %d parts, %d kg. Sit in it, or hit TEST to try it out." % [kind, a.parts.size(), int(a.mass)], UIKit.GREEN)
	Sfx.play("terminal_order", null, 0.0)
	Fx.burst("pop", a.global_transform * a.center_of_mass, Vector3.UP, 2.0)
	if Game.area == "garage":
		Game.main.garage.logo_fx("flare")

# ------------------------------------------------------------------ hammer + nails

func _hammer(delta: float, t: Dictionary, part: Part, lmb: bool, rmb_p: bool) -> void:
	if lmb and part:
		if action != "nail" or not _same_target(part):
			if not (action == "nail" and hits > 0 and is_instance_valid(act_part)):
				_begin("nail", part, t)
				Sfx.play("nail_place", t.pos, -8.0)
		player.vm.hold = "nail"
	elif action == "nail" and not lmb:
		_end_action()
	if rmb_p and _swing_cd <= 0.0:
		_swing_cd = 0.34
		_hit_at = 0.13
		player.vm.play("swing", 0.32)
		Sfx.play("swing", null, -10.0)
	if _hit_at > 0.0:
		_hit_at -= delta
		if _hit_at <= 0.0:
			_hammer_hit(t, part)

func _hammer_hit(t: Dictionary, part: Part) -> void:
	if action == "nail" and act_part and is_instance_valid(act_part):
		hits += 1
		act_progress = hits / 3.0
		_place_preview(act_progress)
		var pos := _world_pos()
		Sfx.play("hammer_nail", pos, 0.0, 1.0 + hits * 0.05)
		Fx.burst("dust", pos, -_world_dir(), 0.6)
		Game.shake(0.22)
		if hits >= 3:
			var a := act_part
			var cls_a := a.cls()
			var b := find_partner(a, pos, _world_dir(), 0.11)
			var soft := ["wood", "plastic", "foam", "rubber", "fabric"]
			if cls_a == "glass" or (b and b.cls() == "glass"):
				Game.notify("Nails crack glass! Use the drill and screws.", Color(1, 0.5, 0.4))
				Sfx.play("glass_tink", pos)
			elif not soft.has(cls_a) and (b == null or not soft.has(b.cls())):
				Game.notify("Nails won't go into metal. Use screws or the welding torch.", Color(1, 0.5, 0.4))
				Sfx.play("impact_metal", pos)
			else:
				join("nail", a, b)
			_end_action()
		return
	if part == null:
		return
	var a: Assembly = part.get_parent()
	if part.def.get("bend", false) and part.heat > 0.45:
		var up: Vector3 = part.global_transform.basis.inverse() * t.normal
		a.bend_part(part, -15.0 * (1.0 if up.y >= 0.0 else -1.0))
		Sfx.play("anvil_clang", t.pos, 0.0)
		Game.shake(0.3)
		Fx.burst("sparks", t.pos, t.normal, 0.8)
		Game.notify("Bent to %d°" % int(part.bend), Color(1, 0.6, 0.2))
	else:
		a.apply_impulse(-t.normal * 6.0, t.pos - a.global_position)
		Sfx.play("impact_" + Assembly._impact_kind(part.cls()), t.pos, -2.0)
		Fx.burst("dust", t.pos, t.normal, 0.4)

# ------------------------------------------------------------------ drill + screws

func _drill(delta: float, t: Dictionary, part: Part, lmb: bool) -> void:
	if not lmb:
		if action == "screw":
			_end_action()
		player.vm.hold = ""
		return
	player.vm.hold = "drill"
	if part == null:
		_play_loop("loop_drill_free", Vector3.ZERO)
		if action == "screw":
			_end_action()
			player.vm.hold = "drill"
		return
	if action != "screw" or not _same_target(part):
		_begin("screw", part, t)
		player.vm.hold = "drill"
	_play_loop("loop_drill", _world_pos())
	act_progress = minf(1.0, act_progress + delta / 0.9)
	_place_preview(act_progress)
	if _fx_t <= 0.0:
		_fx_t = 0.1
		Fx.burst("sawdust" if act_part.cls() == "wood" else "metal_chips", _world_pos(), -_world_dir(), 0.3)
	if act_progress >= 1.0:
		var a := act_part
		var b := find_partner(a, _world_pos(), _world_dir(), 0.07)
		join("screw", a, b)
		_end_action()
		player.vm.hold = "drill"

# ------------------------------------------------------------------ welding torch

func _torch(delta: float, t: Dictionary, part: Part, lmb: bool) -> void:
	if not lmb:
		if action != "":
			_end_action()
		player.vm.hold = ""
		return
	player.vm.hold = "torch"
	_play_loop("loop_torch", Vector3.ZERO)
	if part == null or t.dist > 2.6:
		if action == "weld":
			_end_action()
			player.vm.hold = "torch"
		return
	if part.cls() == "metal":
		part.set_heat(part.heat + delta * 0.5)
	if _fx_t <= 0.0:
		_fx_t = 0.07
		Fx.burst("sparks", t.pos, t.normal, 0.5)
	if action != "weld" or not _same_target(part):
		_begin("weld", part, t)
		player.vm.hold = "torch"
		_play_loop("loop_torch", Vector3.ZERO)
	if part.cls() != "metal":
		act_progress = 0.0
		return
	var b := find_partner(part, t.pos, -t.normal, 0.08)
	if b == null or b.cls() != "metal":
		act_progress = 0.0
		return
	act_pos = part.global_transform.affine_inverse() * t.pos
	act_progress = minf(1.0, act_progress + delta / 1.4)
	b.set_heat(b.heat + delta * 0.3)
	if act_progress >= 1.0:
		join("weld", part, b)
		_end_action()
		player.vm.hold = "torch"

# ------------------------------------------------------------------ hand saw

func _saw(delta: float, t: Dictionary, part: Part, lmb: bool) -> void:
	if not lmb:
		if action == "saw":
			_end_action()
		player.vm.hold = ""
		return
	player.vm.hold = "saw"
	if part == null:
		return
	if not part.def.get("cut", false) or absf(part.bend) > 0.5:
		if action != "saw_no":
			_end_action()
			action = "saw_no"
			player.vm.hold = "saw"
			Game.notify("The hand saw cuts wood, plastic, foam, rubber and canvas stock. Metal goes in the Metal Cutter.", Color(1, 0.8, 0.5))
		return
	if action != "saw" or not _same_target(part):
		_begin("saw", part, t)
		player.vm.hold = "saw"
	_play_loop("loop_saw", _world_pos())
	act_progress = minf(1.0, act_progress + delta / 1.2)
	if _fx_t <= 0.0:
		_fx_t = 0.09
		Fx.burst("sawdust", _world_pos(), Vector3.DOWN, 0.5)
	if act_progress >= 1.0:
		var p := act_part
		var x := act_pos.x
		_end_action()
		player.vm.hold = "saw"
		cut_part(p, x)

## Cuts stock part `p` across its length at local x. Fasteners stay with the side they are on.
static func cut_part(p: Part, x: float) -> Array:
	var a: Assembly = p.get_parent()
	var L := p.size.x
	if L < 0.14:
		Game.notify("Too small to cut.", Color(1, 0.8, 0.5))
		return []
	x = clampf(x, -L * 0.5 + 0.06, L * 0.5 - 0.06)
	var l1 := x + L * 0.5
	var l2 := L * 0.5 - x
	var gx := p.global_transform
	var p1 := Part.new().setup(p.id, Vector3(l1, p.size.y, p.size.z), p.def.mat)
	var p2 := Part.new().setup(p.id, Vector3(l2, p.size.y, p.size.z), p.def.mat)
	for np in [p1, p2]:
		np.paint = p.paint
		np.build()
	a.add_part(p1, gx * Transform3D(Basis.IDENTITY, Vector3(-L * 0.5 + l1 * 0.5, 0, 0)))
	a.add_part(p2, gx * Transform3D(Basis.IDENTITY, Vector3(L * 0.5 - l2 * 0.5, 0, 0)))
	for l in a.links:
		if l.a == p:
			var np: Part = p1 if l.pos.x < x else p2
			var wp: Vector3 = gx * l.pos
			if is_instance_valid(l.node):
				l.node.reparent(np)
			l.pos = np.global_transform.affine_inverse() * wp
			l.a = np
			if l.b == p:
				l.b = np
		elif l.b == p:
			var wp: Vector3 = l.a.global_transform * l.pos
			var px: float = (gx.affine_inverse() * wp).x
			l.b = p1 if px < x else p2
	p.unregister(a)
	a.parts.erase(p)
	p.queue_free()
	a.recompute()
	a.split_components()
	Sfx.play("saw_finish", gx.origin, 0.0)
	Fx.burst("sawdust", gx * Vector3(x, 0, 0), Vector3.UP, 1.2)
	Game.notify("Cut into %.2fm + %.2fm" % [l1, l2], Color(0.9, 0.8, 0.6))
	Game.event("cut")
	return [p1, p2]

# ------------------------------------------------------------------ crowbar

func _crowbar(delta: float, t: Dictionary, part: Part, lmb: bool) -> void:
	if not lmb or part == null:
		if action == "pry":
			_end_action()
		player.vm.hold = ""
		return
	var a: Assembly = part.get_parent()
	var count := 0
	for l in a.links:
		if l.a == part or l.b == part:
			count += 1
	player.vm.hold = "pry"
	if count == 0:
		if action != "pry_none":
			_end_action()
			action = "pry_none"
			player.vm.hold = "pry"
			Game.notify("Nothing is fastened to this part.", Color(1, 0.8, 0.5))
		return
	if action != "pry" or not _same_target(part):
		_begin("pry", part, t)
		player.vm.hold = "pry"
		Sfx.play("pry_creak", t.pos, -4.0)
	act_progress = minf(1.0, act_progress + delta / 0.7)
	if act_progress >= 1.0:
		var pos := _world_pos()
		var n := a.unfasten(part)
		var pa: Assembly = part.get_parent()
		pa.apply_central_impulse(t.normal * pa.mass * 0.8)
		Sfx.play("pry_pop", pos, 0.0)
		Fx.burst("pop", pos, t.normal)
		Game.notify("Pried loose (%d fastener%s)" % [n, "" if n == 1 else "s"], Color(1, 0.75, 0.5))
		_end_action()

# ------------------------------------------------------------------ paint gun

func _paint(t: Dictionary, part: Part, lmb: bool, rmb_p: bool) -> void:
	if rmb_p:
		paint_idx = (paint_idx + 1) % Game.paint_colors.size()
		player.vm.set_paint_color(Game.paint_colors[paint_idx])
		Sfx.play("click", null, -4.0)
	player.vm.hold = "paint" if lmb else ""
	if lmb and part:
		var c: Color = Game.paint_colors[paint_idx]
		var targets: Array = part.get_parent().parts if Input.is_key_pressed(KEY_CTRL) else [part]
		var changed := false
		for p: Part in targets:
			if p.paint != c:
				p.set_paint(c)
				changed = true
		if _fx_t <= 0.0:
			_fx_t = 0.08
			_spray(t.pos, t.normal, c)
		if changed:
			Sfx.play("spray", t.pos, -6.0)

func _spray(pos: Vector3, normal: Vector3, c: Color) -> void:
	var p := CPUParticles3D.new()
	p.one_shot = true
	p.amount = 10
	p.lifetime = 0.4
	p.explosiveness = 0.8
	p.spread = 30.0
	p.direction = normal
	p.initial_velocity_min = 0.2
	p.initial_velocity_max = 0.8
	p.gravity = Vector3.ZERO
	var b := Look.Builder.new()
	Look.chamfer_box(b, Vector3(0.02, 0.02, 0.02), 0.005)
	p.mesh = b.commit(Look.mat(c, 0.6))
	Game.main.add_child(p)
	p.global_position = pos
	p.emitting = true
	p.finished.connect(p.queue_free)

# ------------------------------------------------------------------ wrench

func _wrench(part: Part, lmb_p: bool, rmb_p: bool) -> void:
	if part == null or not (lmb_p or rmb_p):
		return
	var f := part.fn()
	if not f in ["wheel", "thruster", "jet", "propeller", "rocket", "rotor", "hover", "boat_motor", "balloon", "gyro"]:
		Game.notify("The wrench tunes engines, wheels, props, balloons and gyros.", Color(1, 0.8, 0.5))
		return
	player.vm.play("pry", 0.3)
	Sfx.play("ratchet", part.world_center(), -2.0)
	if lmb_p:
		part.power = 1.0 if part.power <= 0.26 else part.power - 0.25
		Game.notify("%s power: %d%%" % [part.def.name, int(part.power * 100.0)], Color(0.7, 0.9, 1.0))
	else:
		part.reversed = not part.reversed
		Game.notify("%s direction: %s" % [part.def.name, "REVERSED" if part.reversed else "normal"], Color(0.7, 0.9, 1.0))

func target_text(t: Dictionary) -> String:
	var p: Part = t.get("part")
	if p == null:
		return ""
	var s: String = p.display_name()
	var a: Assembly = p.get_parent()
	if a.parts.size() > 1:
		s += "  ·  build of %d parts, %d kg" % [a.parts.size(), int(a.mass)]
	else:
		s += "  ·  %.1f kg" % p.mass
	if p.heat > 0.1:
		s += "  ·  HOT %d°C" % int(20 + p.heat * 1180)
	if p.power < 0.99:
		s += "  ·  power %d%%" % int(p.power * 100)
	if p.reversed:
		s += "  ·  reversed"
	if a.anchored:
		s += "  ·  anchored"
	if p.fn() == "seat":
		s += "\n[E] Sit and drive"
	return s
