class_name Fx
extends RefCounted
## One-shot particle bursts (sparks, sawdust, dust, steam, pop) built from tiny faceted chips.

static var _meshes := {}

static func _chip(color: Color, glow := false, s := 0.02) -> Mesh:
	var key := "%s%s%.3f" % [color.to_html(), glow, s]
	if _meshes.has(key):
		return _meshes[key]
	var b := Look.Builder.new()
	Look.chamfer_box(b, Vector3(s, s, s), s * 0.25)
	var m := b.commit(Look.glow(color, 3.0) if glow else Look.mat(color, 0.9))
	_meshes[key] = m
	return m

static func burst(kind: String, pos: Vector3, normal := Vector3.UP, amount := 1.0) -> void:
	var root: Node = Game.main if Game.main else Engine.get_main_loop().root
	var p := CPUParticles3D.new()
	p.one_shot = true
	p.explosiveness = 0.9
	p.emitting = false
	p.local_coords = false
	p.direction = normal
	p.gravity = Vector3(0, -9.8, 0) if Game.gravity_at(pos) > 0.0 else Vector3.ZERO
	match kind:
		"sparks":
			p.mesh = _chip(Color(1.0, 0.7, 0.25), true, 0.012)
			p.amount = int(24 * amount)
			p.lifetime = 0.6
			p.spread = 70.0
			p.initial_velocity_min = 2.0
			p.initial_velocity_max = 6.0
			p.scale_amount_min = 0.5
			p.scale_amount_max = 1.2
		"sawdust":
			p.mesh = _chip(Color("e3c48e"), false, 0.014)
			p.amount = int(18 * amount)
			p.lifetime = 0.9
			p.spread = 50.0
			p.initial_velocity_min = 0.6
			p.initial_velocity_max = 2.2
		"metal_chips":
			p.mesh = _chip(Color("b9c1c9"), false, 0.01)
			p.amount = int(14 * amount)
			p.lifetime = 0.8
			p.spread = 60.0
			p.initial_velocity_min = 1.0
			p.initial_velocity_max = 3.0
		"dust":
			p.mesh = _chip(Color(0.85, 0.82, 0.75), false, 0.03)
			p.amount = int(14 * amount)
			p.lifetime = 0.8
			p.spread = 180.0
			p.initial_velocity_min = 0.3
			p.initial_velocity_max = 1.2
			p.gravity = Vector3(0, 0.3, 0)
			p.scale_amount_min = 0.6
			p.scale_amount_max = 1.6
		"steam":
			p.mesh = _chip(Color(0.9, 0.95, 1.0), false, 0.06)
			p.amount = int(16 * amount)
			p.lifetime = 1.4
			p.spread = 25.0
			p.initial_velocity_min = 0.8
			p.initial_velocity_max = 2.0
			p.gravity = Vector3(0, 0.6, 0)
			p.scale_amount_min = 0.5
			p.scale_amount_max = 1.8
		"pop":
			p.mesh = _chip(Color(0.55, 0.9, 1.0), true, 0.02)
			p.amount = int(20 * amount)
			p.lifetime = 0.5
			p.spread = 180.0
			p.initial_velocity_min = 1.5
			p.initial_velocity_max = 3.5
			p.gravity = Vector3.ZERO
		"splash":
			p.mesh = _chip(Color(0.7, 0.88, 1.0, 1.0), false, 0.05)
			p.amount = int(20 * amount)
			p.lifetime = 1.0
			p.spread = 35.0
			p.initial_velocity_min = 2.0
			p.initial_velocity_max = 5.0
	p.damping_min = 1.0
	p.damping_max = 3.0
	root.add_child(p)
	p.global_position = pos
	p.emitting = true
	p.finished.connect(p.queue_free)
