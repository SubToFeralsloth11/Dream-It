extends Node3D
## First-person blocky arms (Minecraft-like, faceted) holding the current tool, with procedural
## animations: walk bob, zero-g swim strokes, hammer swings, drilling, sawing, prying, beam recoil.

const SKIN := Color("e0a57b")
const SLEEVE := Color("2f5e8c")
const CUFF := Color("22476b")

var r_arm: Node3D
var l_arm: Node3D
var r_hand: Node3D
var l_hand: Node3D
var tool_node: Node3D
var tool_id := ""
var tool_aabb := AABB()
var l_item: Node3D
var hold := ""            # continuous action: nail, screw, drill, saw, torch, beam, pry, paint
var swimming := false
var swim_amount := 0.0
var move_speed := 0.0
var on_floor := true
var _t := 0.0
var _bob := 0.0
var _swim_phase := 0.0
var _anim := ""
var _anim_t := 1.0
var _anim_len := 0.3
var _switch := 0.0
var _pending_tool := ""
var _torch_flame: Node3D
var _chuck: Node3D
var _cup: Node3D
var _look_sway := Vector2.ZERO
var paint_color := Color.RED

func _ready() -> void:
	r_arm = _make_arm(false)
	l_arm = _make_arm(true)
	r_hand = r_arm.get_node("hand")
	l_hand = l_arm.get_node("hand")
	add_child(r_arm)
	add_child(l_arm)
	l_arm.visible = false
	_set_layers(self)

func _make_arm(left: bool) -> Node3D:
	var arm := Node3D.new()
	arm.name = "l_arm" if left else "r_arm"
	var b := Look.Builder.new()
	b.jitter = 0.05
	Look.chamfer_box(b, Vector3(0.13, 0.13, 0.42), 0.012, Vector3(0, 0, -0.21))
	var sleeve := b.commit(Look.mat(SLEEVE, 0.9))
	var b2 := Look.Builder.new()
	b2.jitter = 0.05
	Look.chamfer_box(b2, Vector3(0.145, 0.145, 0.05), 0.012, Vector3(0, 0, -0.42))
	b2.commit(Look.mat(CUFF, 0.9), sleeve)
	var b3 := Look.Builder.new()
	b3.jitter = 0.05
	Look.chamfer_box(b3, Vector3(0.12, 0.12, 0.16), 0.014, Vector3(0, 0, -0.52))
	var thumb_x := 0.07 if left else -0.07
	Look.chamfer_box(b3, Vector3(0.04, 0.045, 0.07), 0.008, Vector3(thumb_x, 0.02, -0.55))
	b3.commit(Look.mat(SKIN, 0.75), sleeve)
	var mi := MeshInstance3D.new()
	mi.mesh = sleeve
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	arm.add_child(mi)
	var hand := Node3D.new()
	hand.name = "hand"
	hand.position = Vector3(0, 0.0, -0.53)
	arm.add_child(hand)
	return arm

func _set_layers(n: Node) -> void:
	if n is GeometryInstance3D:
		n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	for c in n.get_children():
		_set_layers(c)

## Swap the held tool with a lower/raise animation.
func set_tool(id: String) -> void:
	if id == tool_id and _pending_tool == "":
		return
	_pending_tool = id
	_switch = 1.0
	Sfx.play("tool_switch", null, -8.0)

func _apply_tool(id: String) -> void:
	tool_id = id
	if tool_node:
		tool_node.queue_free()
		tool_node = null
	_torch_flame = null
	_chuck = null
	_cup = null
	if id == "" or id == "hand":
		return
	tool_node = Look.model(id)
	r_hand.add_child(tool_node)
	tool_aabb = Look.aabb(tool_node)
	match id:
		"hammer":
			tool_node.rotation_degrees = Vector3(-72, -8, 12)
			tool_node.position = Vector3(0, 0.0, 0.0)
		"drill", "paint_gun", "grabber":
			tool_node.rotation_degrees = Vector3(8, 0, 0)
			tool_node.position = Vector3(0, -0.02, 0.02)
		"saw":
			tool_node.rotation_degrees = Vector3(4, 0, 0)
		"torch", "crowbar", "wrench":
			tool_node.rotation_degrees = Vector3(6, 0, 0)
	if id == "drill":
		_chuck = Look.pivotize(tool_node, "chuck")
	if id == "paint_gun":
		var cup := tool_node.find_child("cup", true, false)
		if cup:
			_cup = cup
			_tint_cup()
	if id == "torch":
		_torch_flame = _make_torch_flame()
	_set_layers(tool_node)

func _tint_cup() -> void:
	if _cup == null:
		return
	for mi in _cup.find_children("*", "MeshInstance3D", true, false):
		for s in mi.mesh.get_surface_count():
			var m := StandardMaterial3D.new()
			m.albedo_color = paint_color
			m.roughness = 0.4
			mi.set_surface_override_material(s, m)

func set_paint_color(c: Color) -> void:
	paint_color = c
	_tint_cup()

func _make_torch_flame() -> Node3D:
	var root := Node3D.new()
	var tip: Node3D = tool_node.find_child("tip", true, false)
	var at := Vector3(0, 0, tool_aabb.position.z)
	if tip:
		var tb := Look.aabb_of(tool_node, tip)
		at = Vector3(tb.get_center().x, tb.get_center().y, tb.position.z)
	root.position = at
	var b := Look.Builder.new()
	b.jitter = 0.0
	var fr := [Transform3D(Basis(Vector3.FORWARD, Vector3.UP, Vector3.RIGHT), Vector3.ZERO),
		Transform3D(Basis(Vector3.FORWARD, Vector3.UP, Vector3.RIGHT), Vector3(0, 0, -0.06))]
	Look.sweep(b, Look.ngon(0.012, 6), fr)
	var mi := MeshInstance3D.new()
	mi.mesh = b.commit(Look.glow(Color(0.45, 0.75, 1.0, 0.85), 5.0))
	root.add_child(mi)
	var l := OmniLight3D.new()
	l.light_color = Color(0.5, 0.75, 1.0)
	l.light_energy = 1.5
	l.omni_range = 2.5
	l.position = Vector3(0, 0, -0.08)
	root.add_child(l)
	root.visible = false
	tool_node.add_child(root)
	return root

## World-space point at the business end of the held tool (beam origin, flame, spray).
func tip_global() -> Vector3:
	if tool_node == null:
		return r_hand.global_position
	return tool_node.global_transform * Vector3(tool_aabb.get_center().x, tool_aabb.get_center().y, tool_aabb.position.z)

## One-shot animations: "swing" (hammer), "punch" (interact), "recoil", "pry", "pickup".
func play(anim: String, length := 0.3) -> void:
	_anim = anim
	_anim_t = 0.0
	_anim_len = length

func is_playing(anim: String) -> bool:
	return _anim == anim and _anim_t < 1.0

func add_look_sway(rel: Vector2) -> void:
	_look_sway += rel * 0.0006
	_look_sway = _look_sway.limit_length(0.06)

func _process(delta: float) -> void:
	_t += delta
	_look_sway = _look_sway.lerp(Vector2.ZERO, delta * 8.0)
	if _switch > 0.0:
		_switch -= delta * 5.0
		if _switch < 0.5 and _pending_tool != "" :
			_apply_tool(_pending_tool)
			_pending_tool = ""
	if _anim_t < 1.0:
		_anim_t = minf(1.0, _anim_t + delta / _anim_len)
	var moving: bool = move_speed > 0.5
	if moving and on_floor and not swimming:
		_bob += delta * move_speed * 1.6
	swim_amount = lerp(swim_amount, 1.0 if (swimming and move_speed > 0.4) else 0.0, delta * 4.0)
	if swimming:
		_swim_phase += delta * (2.2 + move_speed * 0.5)
	# ---------------- right arm
	var pos := Vector3(0.34, -0.36, 0.05)
	var rot := Vector3(10, 8, 0)
	pos += Vector3(sin(_bob) * 0.012, absf(cos(_bob)) * 0.016, 0) * minf(move_speed, 6.0) / 4.0
	pos.y += sin(_t * 1.6) * 0.004
	pos.x -= _look_sway.x
	pos.y += _look_sway.y
	if hold == "" or hold == "nail" or hold == "screw":
		pos += Vector3(sin(_swim_phase) * 0.06, cos(_swim_phase) * 0.05, sin(_swim_phase * 2.0) * 0.03) * swim_amount
		rot += Vector3(cos(_swim_phase) * 18.0, -sin(_swim_phase) * 20.0, 0) * swim_amount
	match hold:
		"drill":
			pos += Vector3(randf_range(-1, 1), randf_range(-1, 1), randf_range(-1, 1)) * 0.003
			pos.z -= 0.06
			if _chuck:
				_chuck.rotate_z(delta * 40.0)
		"saw":
			pos.z += sin(_t * 15.0) * 0.07 - 0.03
			pos.y += cos(_t * 15.0) * 0.008
			rot.x += sin(_t * 15.0) * 3.0
		"torch":
			pos += Vector3(randf_range(-1, 1), randf_range(-1, 1), 0) * 0.0015
			pos.z -= 0.05
		"pry":
			rot.x += sin(_t * 9.0) * 10.0 - 12.0
			pos.z -= 0.04
		"paint":
			pos += Vector3(randf_range(-1, 1), randf_range(-1, 1), 0) * 0.002
		"beam":
			pos += Vector3(randf_range(-1, 1), randf_range(-1, 1), 0) * 0.002
			pos.z -= 0.03
		"nail", "screw":
			pos += Vector3(-0.02, 0.06, 0)
			rot += Vector3(28, 0, 0)
	if _torch_flame:
		_torch_flame.visible = hold == "torch"
		_torch_flame.scale = Vector3.ONE * randf_range(0.85, 1.15)
	if _anim_t < 1.0:
		var t := _anim_t
		match _anim:
			"swing":
				var a := 0.0
				if t < 0.4:
					a = ease(t / 0.4, 0.5) * 55.0
				elif t < 0.55:
					a = lerp(55.0, -40.0, (t - 0.4) / 0.15)
				else:
					a = lerp(-40.0, 0.0, ease((t - 0.55) / 0.45, 2.0))
				rot.x += a
				pos.y += a * 0.0012
				pos.z -= maxf(0.0, -a) * 0.002
			"punch":
				var k := sin(t * PI)
				pos.z -= k * 0.16
				pos.x -= k * 0.08
				rot.y += k * 15.0
			"recoil":
				var k := sin(t * PI)
				pos.z += k * 0.05
				rot.x += k * 8.0
			"pry":
				rot.x -= sin(t * PI) * 35.0
			"pickup":
				var k := sin(t * PI)
				pos.y -= k * 0.1
				rot.x -= k * 25.0
	if _switch > 0.0:
		var k: float = 1.0 - absf(_switch - 0.5) * 2.0
		pos.y -= k * 0.45
		rot.x -= k * 40.0
	r_arm.position = r_arm.position.lerp(pos, minf(1.0, delta * 25.0))
	r_arm.rotation_degrees = r_arm.rotation_degrees.lerp(rot, minf(1.0, delta * 25.0))
	# ---------------- left arm: swimming strokes or holding a nail/screw out front
	var show_left := swim_amount > 0.05 or hold == "nail" or hold == "screw"
	l_arm.visible = show_left
	if show_left:
		var lp := Vector3(-0.34, -0.38, 0.05)
		var lr := Vector3(10, -8, 0)
		if hold == "nail" or hold == "screw":
			lp = Vector3(-0.16, -0.26, -0.06)
			lr = Vector3(12, -24, 0)
			_ensure_left_item(hold)
		else:
			_ensure_left_item("")
			lp += Vector3(-sin(_swim_phase) * 0.06, cos(_swim_phase) * 0.05, sin(_swim_phase * 2.0) * 0.03) * swim_amount
			lr += Vector3(cos(_swim_phase) * 18.0, sin(_swim_phase) * 20.0, 0) * swim_amount
			lp.y -= (1.0 - swim_amount) * 0.4
		l_arm.position = l_arm.position.lerp(lp, minf(1.0, delta * 18.0))
		l_arm.rotation_degrees = l_arm.rotation_degrees.lerp(lr, minf(1.0, delta * 18.0))
	else:
		l_arm.position = Vector3(-0.34, -0.8, 0.05)

func _ensure_left_item(kind: String) -> void:
	var want := "" if kind == "" else ("nail" if kind == "nail" else "screw")
	if l_item and l_item.name == want:
		return
	if l_item:
		l_item.queue_free()
		l_item = null
	if want == "":
		return
	l_item = Look.model(want)
	l_item.name = want
	l_item.scale = Vector3.ONE * 1.4
	l_item.position = Vector3(0.03, 0.05, -0.04)
	l_item.rotation_degrees = Vector3(-5, 30, 0)
	l_hand.add_child(l_item)
	_set_layers(l_item)
