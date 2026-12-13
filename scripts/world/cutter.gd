extends Node3D
## Wood Cutter / Metal Cutter: drop stock into the hopper, pick a shape and length on the front
## panel, press CUT. The blade (or laser head) runs and the new piece slides out onto the tray.
## Material carries over (oak in -> oak out). Metal comes out hot from the laser.

const WOOD_SHAPES := [["Plank", "plank", "plank"], ["Wide Board", "plank", "board"], ["Batten", "batten", "batten"],
	["Beam", "oak_beam", "beam"], ["Dowel", "dowel", "dowel"], ["Sheet", "plywood", "sheet"], ["Block", "wood_block", "block"],
	["Disc", "wood_disc", "disc"], ["Wedge", "wood_wedge", "wedge"]]
const METAL_SHAPES := [["Flat Bar", "steel_bar", "flat"], ["Rod", "steel_rod", "rod"], ["Square Tube", "square_tube", "tube"],
	["Angle", "angle_iron", "angle"], ["Sheet", "steel_sheet", "msheet"], ["Strip", "steel_sheet", "strip"],
	["Plate", "steel_plate", "plate"], ["Disc", "wood_disc", "mdisc"], ["Bracket", "l_bracket", "bracket"]]

var kind := "wood"
var _model: Node3D
var _shape := 0
var _len := 1.0
var _stock := 0.0
var _stock_mat := ""
var _stock_name := ""
var _busy := false
var _blade: Node3D
var _head: Node3D
var _intake_c := Vector3.ZERO
var _out_c := Vector3.ZERO
var _out_top := 1.0
var _blade_speed := 0.0
var _shape_label: Label3D
var _len_label: Label3D
var _status: Label3D
var _head_home := Vector3.ZERO
var _laser: MeshInstance3D

func shapes() -> Array:
	return WOOD_SHAPES if kind == "wood" else METAL_SHAPES

func _ready() -> void:
	_model = Look.model("wood_cutter" if kind == "wood" else "metal_cutter")
	add_child(_model)
	Look.add_static_collision(_model, Game.LAYER_WORLD)
	var box := Look.aabb(_model)
	var ig: Node3D = _model.find_child("intake", true, false)
	var ib := Look.aabb_of(_model, ig) if ig else AABB(Vector3(-0.8, box.end.y - 0.3, -0.3), Vector3(0.6, 0.3, 0.6))
	_intake_c = Vector3(ib.get_center().x, ib.end.y, ib.get_center().z)
	var og: Node3D = _model.find_child("output", true, false)
	var ob := Look.aabb_of(_model, og) if og else AABB(Vector3(0.4, 0.8, 0.4), Vector3(0.6, 0.1, 0.4))
	_out_c = ob.get_center()
	_out_top = ob.end.y
	if kind == "wood":
		var bg: Node3D = _model.find_child("blade", true, false)
		if bg:
			_blade = Look.pivotize(_model, "blade")
	else:
		var hg: Node3D = _model.find_child("head", true, false)
		if hg:
			_head = Look.pivotize(_model, "head")
			_head_home = _head.position
			_laser = MeshInstance3D.new()
			var lb := Look.Builder.new()
			Look.sweep(lb, Look.ngon(0.008, 6), [Transform3D(Basis(Vector3.DOWN, Vector3.BACK, Vector3.LEFT), Vector3.ZERO), Transform3D(Basis(Vector3.DOWN, Vector3.BACK, Vector3.LEFT), Vector3(0, -0.5, 0))])
			_laser.mesh = lb.commit(Look.glow(Color(1.0, 0.25, 0.15, 0.9), 6.0))
			_laser.visible = false
			_head.add_child(_laser)
	# intake trigger
	var area := Area3D.new()
	area.collision_layer = 0
	area.collision_mask = Game.LAYER_PARTS
	var cs := CollisionShape3D.new()
	var bs := BoxShape3D.new()
	bs.size = Vector3(maxf(ib.size.x, 0.6) + 0.2, 0.7, maxf(ib.size.z, 0.6) + 0.2)
	cs.shape = bs
	area.add_child(cs)
	area.position = _intake_c + Vector3(0, 0.2, 0)
	add_child(area)
	area.body_entered.connect(_on_intake)
	_build_panel(box)

func _build_panel(box: AABB) -> void:
	var pg: Node3D = _model.find_child("panel", true, false)
	var pb := Look.aabb_of(_model, pg) if pg else AABB(Vector3(-0.35, 0.85, box.end.z - 0.05), Vector3(0.7, 0.3, 0.05))
	var front := pb.end.z + 0.02
	var cx := pb.get_center().x
	var cy := pb.get_center().y
	var col := Color(1.0, 0.8, 0.2) if kind == "wood" else Color(1.0, 0.55, 0.2)
	_button("◀", Vector3(cx - 0.27, cy + 0.075, front), Vector2(0.09, 0.09), col, func(): _cycle(-1))
	_button("▶", Vector3(cx + 0.27, cy + 0.075, front), Vector2(0.09, 0.09), col, func(): _cycle(1))
	_button("−", Vector3(cx - 0.27, cy - 0.075, front), Vector2(0.09, 0.09), col, func(): _adjust(-0.1))
	_button("+", Vector3(cx + 0.05, cy - 0.075, front), Vector2(0.09, 0.09), col, func(): _adjust(0.1))
	_button("CUT", Vector3(cx + 0.24, cy - 0.075, front), Vector2(0.15, 0.09), Color(0.3, 1.0, 0.4), func(): _cut())
	_shape_label = _label("", Vector3(cx, cy + 0.075, front + 0.01), 42, Color(0.7, 0.95, 1.0))
	_len_label = _label("", Vector3(cx - 0.11, cy - 0.075, front + 0.01), 38, Color(0.7, 0.95, 1.0))
	var board := Look.sign_board("WOOD CUTTER" if kind == "wood" else "METAL CUTTER", "", col, 2.0, 0.7)
	board.position = Vector3(0, box.end.y + 0.7, box.position.z + 0.1)
	add_child(board)
	_status = board.get_meta("sub")
	board.get_meta("title").position.y = 0.09
	_refresh()

func _label(text: String, pos: Vector3, size: int, c: Color) -> Label3D:
	var l := Label3D.new()
	l.text = text
	l.font_size = size
	l.pixel_size = 0.0018
	l.modulate = c
	l.outline_size = 6
	l.shaded = false
	l.position = pos
	add_child(l)
	return l

func _button(text: String, pos: Vector3, size: Vector2, c: Color, cb: Callable) -> void:
	var b := Look.Builder.new()
	Look.chamfer_box(b, Vector3(size.x, size.y, 0.03), 0.008)
	var mi := MeshInstance3D.new()
	mi.mesh = b.commit(Look.mat(c.darkened(0.35), 0.5, 0.1, c, 0.25))
	mi.position = pos
	add_child(mi)
	_label(text, pos + Vector3(0, 0, 0.018), 44, Color.WHITE)
	var it := Interactable.make(self, Vector3(size.x, size.y, 0.06), pos, text, Callable())
	it.used.connect(func(_p):
		var tw := create_tween()
		tw.tween_property(mi, "position:z", pos.z - 0.012, 0.05)
		tw.tween_property(mi, "position:z", pos.z, 0.12)
		Sfx.play("click", global_position, -4.0)
		cb.call())

func _cycle(d: int) -> void:
	_shape = wrapi(_shape + d, 0, shapes().size())
	_refresh()

func _adjust(d: float) -> void:
	_len = clampf(snappedf(_len + d, 0.1), 0.2, 2.4)
	_refresh()

func _refresh() -> void:
	var s: Array = shapes()[_shape]
	_shape_label.text = s[0].to_upper()
	_len_label.text = "%.1f m" % _len if s[2] != "bracket" else "—"
	if _stock > 0.0:
		_status.text = "LOADED: %s  ·  stock %d%%" % [_stock_name, int(clampf(_stock / maxf(_stock_full, 0.0001), 0.0, 1.0) * 100.0)]
		_status.modulate = Color(0.6, 1.0, 0.7)
	else:
		_status.text = "Drop %s stock into the hopper on top" % ("wood" if kind == "wood" else "metal")
		_status.modulate = Color(0.85, 0.9, 1.0)

var _stock_full := 0.0

func _size_for(mode: String, L: float) -> Vector3:
	match mode:
		"plank": return Vector3(L, 0.04, 0.2)
		"board": return Vector3(L, 0.03, 0.4)
		"batten": return Vector3(L, 0.04, 0.04)
		"beam": return Vector3(L, 0.1, 0.1)
		"dowel": return Vector3(L, 0.05, 0.05)
		"sheet": return Vector3(L, 0.02, clampf(L, 0.2, 1.2))
		"block": return Vector3.ONE * minf(L, 0.6)
		"disc": return Vector3(minf(L, 1.2), 0.04, minf(L, 1.2))
		"wedge": return Vector3(0.3, clampf(L * 0.5, 0.1, 0.6), L)
		"flat": return Vector3(L, 0.012, 0.06)
		"rod": return Vector3(L, 0.028, 0.028)
		"tube": return Vector3(L, 0.06, 0.06)
		"angle": return Vector3(L, 0.05, 0.05)
		"msheet": return Vector3(L, 0.006, clampf(L, 0.2, 1.2))
		"strip": return Vector3(L, 0.006, 0.2)
		"plate": return Vector3(minf(L, 0.8), 0.03, minf(L, 0.8))
		"mdisc": return Vector3(minf(L, 1.0), 0.01, minf(L, 1.0))
	return Vector3.ONE

func _on_intake(body: Node) -> void:
	if not (body is Assembly) or _busy:
		return
	var a: Assembly = body
	if a.parts.size() != 1 or a.is_queued_for_deletion():
		return
	var p: Part = a.parts[0]
	var want := "wood" if kind == "wood" else "metal"
	if p.cls() != want or not p.is_stock():
		a.apply_central_impulse(Vector3(0, 3, 0) * a.mass)
		Sfx.play("error", global_position, 0.0)
		Game.notify("The %s only takes %s stock." % ["Wood Cutter" if kind == "wood" else "Metal Cutter", want], Color(1, 0.5, 0.4))
		return
	var mat: String = p.def.mat
	if mat == "bark":
		mat = "pine"
	if _stock > 0.0 and mat != _stock_mat:
		a.apply_central_impulse(Vector3(0, 3, 0) * a.mass)
		Sfx.play("error", global_position, 0.0)
		Game.notify("Use up the loaded %s first." % _stock_name, Color(1, 0.5, 0.4))
		return
	if Game.player and Game.player.tools.grab == a:
		Game.player.tools.cancel()
	_stock_mat = mat
	_stock_name = p.def.name
	_stock += p.volume
	_stock_full = maxf(_stock_full, _stock)
	a.freeze = true
	a.collision_layer = 0
	a.collision_mask = 0
	var tw := create_tween().set_parallel(true)
	tw.tween_property(a, "global_position", to_global(_intake_c - Vector3(0, 0.4, 0)), 0.5)
	tw.tween_property(p.visual, "scale", Vector3.ONE * 0.1, 0.5)
	tw.chain().tween_callback(a.queue_free)
	Sfx.play("machine_suck", to_global(_intake_c), 0.0)
	Fx.burst("sawdust" if kind == "wood" else "metal_chips", to_global(_intake_c), Vector3.UP, 0.8)
	Game.notify("Loaded %s into the %s. Pick a shape + length and press CUT." % [p.def.name, "Wood Cutter" if kind == "wood" else "Metal Cutter"], Color(0.9, 0.9, 0.6))
	_refresh()

func _cut() -> void:
	if _busy:
		return
	if _stock <= 0.0:
		Sfx.play("error", global_position, 0.0)
		Game.notify("Nothing loaded. Drop %s stock into the hopper first." % kind, Color(1, 0.6, 0.4))
		return
	var s: Array = shapes()[_shape]
	var p := Part.new().setup(s[1], null if s[2] == "bracket" else _size_for(s[2], _len), _stock_mat)
	p.build()
	var need := p.volume
	if need > _stock * 1.05 + 0.0005:
		Sfx.play("error", global_position, 0.0)
		Game.notify("Not enough %s loaded for that (needs %d%% of a %s). Try shorter." % [_stock_name, int(need / maxf(_stock_full, 0.0001) * 100.0), _stock_name], Color(1, 0.6, 0.4))
		p.free()
		return
	_busy = true
	Sfx.play("machine_start", global_position, 0.0)
	await get_tree().create_timer(0.35).timeout
	Sfx.play("machine_cut_wood" if kind == "wood" else "machine_cut_metal", global_position, 0.0)
	var t := 0.0
	while t < 1.5:
		var dt := get_process_delta_time()
		t += dt
		if _blade:
			_blade.rotate_x(dt * 45.0)
			if randf() < 0.4:
				Fx.burst("sawdust", _blade.global_position + Vector3(0, 0.2, 0), Vector3.UP, 0.4)
		if _head:
			_head.position = _head_home + Vector3(sin(t * 6.0) * 0.35, 0, cos(t * 4.3) * 0.15)
			_laser.visible = true
			if randf() < 0.5:
				Fx.burst("sparks", _head.global_position - Vector3(0, 0.45, 0), Vector3.UP, 0.4)
		await get_tree().process_frame
	if _laser:
		_laser.visible = false
	if _head:
		create_tween().tween_property(_head, "position", _head_home, 0.3)
	_stock -= need
	if _stock < 0.0008:
		_stock = 0.0
		_stock_full = 0.0
	var half := p.local_aabb.size.y * 0.5
	var xf := global_transform * Transform3D(Basis.IDENTITY, Vector3(_out_c.x, _out_top + half + 0.08, _out_c.z))
	var a := Assembly.create(Game.assemblies_root, xf)
	a.add_part(p, xf)
	a.recompute()
	a.linear_velocity = global_transform.basis.z * 0.6
	if kind == "metal":
		p.set_heat(0.5)
	p.def.name = "%s %s" % [_stock_name.get_slice(" ", 0), s[0]] if s[2] != "bracket" else p.def.name
	Sfx.play("machine_done", global_position, 0.0)
	Fx.burst("dust", to_global(Vector3(_out_c.x, _out_top, _out_c.z)), Vector3.UP, 0.8)
	Game.notify("Cut: %s" % p.display_name(), Color(0.6, 1.0, 0.6))
	Game.event("cut")
	_busy = false
	_refresh()
