extends Node3D
## Ceiling delivery tube: warning lamp + beep, hatch halves swing open, the ordered part shoots out
## in a beam of light and steam, hatch closes. Orders queue up.

var _queue: Array[String] = []
var _busy := false
var _current := ""
var _hatch_l: Node3D
var _hatch_r: Node3D
var _lamp: Node3D
var _beam: MeshInstance3D
var _light: SpotLight3D
var _model: Node3D
var _radius := 0.6

func _ready() -> void:
	_model = Look.model("delivery_pipe")
	add_child(_model)
	var box := Look.aabb(_model)
	_radius = minf(box.size.x, box.size.z) * 0.4
	var hl: Node3D = _model.find_child("hatch_l", true, false)
	var hr: Node3D = _model.find_child("hatch_r", true, false)
	if hl:
		var b := Look.aabb_of(_model, hl)
		_hatch_l = Look.pivotize(_model, "hatch_l", Vector3(b.position.x, b.get_center().y, b.get_center().z))
	if hr:
		var b := Look.aabb_of(_model, hr)
		_hatch_r = Look.pivotize(_model, "hatch_r", Vector3(b.end.x, b.get_center().y, b.get_center().z))
	_lamp = _model.find_child("lamp", true, false)
	# light shaft
	var bb := Look.Builder.new()
	bb.jitter = 0.0
	var fr := [Transform3D(Basis(Vector3.DOWN, Vector3.BACK, Vector3.LEFT), Vector3(0, 0, 0)),
		Transform3D(Basis(Vector3.DOWN, Vector3.BACK, Vector3.LEFT), Vector3(0, -7.0, 0))]
	Look.sweep(bb, Look.ngon(_radius * 0.9, 10), fr, false)
	_beam = MeshInstance3D.new()
	_beam.mesh = bb.commit(Look.glow(Color(0.5, 0.85, 1.0, 0.12), 1.5))
	_beam.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_beam.visible = false
	add_child(_beam)
	_light = SpotLight3D.new()
	_light.rotation_degrees = Vector3(-90, 0, 0)
	_light.spot_range = 10.0
	_light.spot_angle = 30.0
	_light.light_energy = 0.0
	_light.light_color = Color(0.6, 0.85, 1.0)
	_light.position = Vector3(0, -0.1, 0)
	add_child(_light)

func order(id: String) -> void:
	_queue.append(id)
	if not _busy:
		_run()

func queue_size() -> int:
	return _queue.size()

func busy() -> bool:
	return _busy

func current_name() -> String:
	return Catalog.ITEMS.get(_current, {}).get("name", "")

func _run() -> void:
	_busy = true
	while not _queue.is_empty():
		_current = _queue.pop_front()
		await _deliver(_current)
	_busy = false
	_current = ""

func _deliver(id: String) -> void:
	# warning: beeps + lamp blink
	for i in 2:
		Sfx.play("delivery_alarm", global_position, 0.0)
		if _lamp:
			Look.set_emission(_lamp, Color(1.0, 0.55, 0.1), 6.0)
		await get_tree().create_timer(0.22).timeout
		if _lamp:
			Look.set_emission(_lamp, Color(0.3, 0.12, 0.02), 0.5)
		await get_tree().create_timer(0.14).timeout
	# open
	Sfx.play("hatch_open", global_position, 0.0)
	var tw := create_tween().set_parallel(true).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	if _hatch_l:
		tw.tween_property(_hatch_l, "rotation:z", deg_to_rad(-100.0), 0.45)
	if _hatch_r:
		tw.tween_property(_hatch_r, "rotation:z", deg_to_rad(100.0), 0.45)
	_beam.visible = true
	create_tween().tween_property(_light, "light_energy", 5.0, 0.3)
	await get_tree().create_timer(0.4).timeout
	# shoot the part out
	Sfx.play("delivery_whoosh", global_position, 0.0)
	Game.shake(0.4, global_position)
	Fx.burst("steam", global_position + Vector3(0, -0.2, 0), Vector3.DOWN, 1.4)
	var p := Part.new().setup(id)
	p.build()
	var half := p.local_aabb.size.y * 0.5
	var xf := Transform3D(Basis(Vector3.UP, randf_range(-0.4, 0.4)), global_position + Vector3(0, -0.35 - half - p.local_aabb.get_center().y, 0))
	var a := Assembly.create(Game.assemblies_root, xf)
	a.add_part(p, xf)
	a.recompute()
	a.linear_velocity = Vector3(0, -3.2, 0)
	a.angular_velocity = Vector3(randf_range(-0.4, 0.4), randf_range(-0.6, 0.6), randf_range(-0.4, 0.4))
	p.visual.scale = Vector3.ONE * 0.05
	create_tween().set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT).tween_property(p.visual, "scale", Vector3.ONE, 0.35)
	Fx.burst("pop", global_position + Vector3(0, -0.6, 0), Vector3.DOWN, 1.0)
	Game.notify("Delivered: " + Catalog.ITEMS[id].name, Color(0.6, 0.9, 1.0))
	await get_tree().create_timer(1.0).timeout
	# close
	Sfx.play("hatch_close", global_position, -2.0)
	var tc := create_tween().set_parallel(true).set_trans(Tween.TRANS_QUAD)
	if _hatch_l:
		tc.tween_property(_hatch_l, "rotation:z", 0.0, 0.35)
	if _hatch_r:
		tc.tween_property(_hatch_r, "rotation:z", 0.0, 0.35)
	tc.tween_property(_light, "light_energy", 0.0, 0.35)
	await get_tree().create_timer(0.4).timeout
	_beam.visible = false
