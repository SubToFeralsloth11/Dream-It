extends Node3D
## Brick forge: metal held in the fire heats up and glows (dull red -> orange -> yellow). Pump the
## bellows for a hotter fire. Hot bendable metal bends when struck on the anvil or with the hammer.

var _heat_box := AABB()
var _light: OmniLight3D
var _flames: CPUParticles3D
var _boost := 0.0
var _loop: AudioStreamPlayer3D
var _t := 0.0

func _ready() -> void:
	var m := Look.model("forge")
	add_child(m)
	Look.add_static_collision(m, Game.LAYER_WORLD)
	var coals: Node3D = m.find_child("coals", true, false)
	var cb := Look.aabb_of(m, coals) if coals else AABB(Vector3(-0.4, 0.7, -0.2), Vector3(0.8, 0.15, 0.5))
	_heat_box = AABB(cb.position + Vector3(-0.1, cb.size.y * 0.5, -0.1), Vector3(cb.size.x + 0.2, 0.7, cb.size.z + 0.6))
	_light = OmniLight3D.new()
	_light.light_color = Color(1.0, 0.45, 0.12)
	_light.light_energy = 2.2
	_light.omni_range = 6.0
	_light.shadow_enabled = false
	_light.position = cb.get_center() + Vector3(0, 0.35, 0.4)
	add_child(_light)
	_flames = CPUParticles3D.new()
	_flames.amount = 40
	_flames.lifetime = 0.7
	_flames.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	_flames.emission_box_extents = Vector3(cb.size.x * 0.4, 0.02, cb.size.z * 0.4)
	_flames.direction = Vector3.UP
	_flames.spread = 12.0
	_flames.gravity = Vector3(0, 1.5, 0)
	_flames.initial_velocity_min = 0.3
	_flames.initial_velocity_max = 0.9
	_flames.scale_amount_min = 0.6
	_flames.scale_amount_max = 1.4
	var g := Gradient.new()
	g.set_color(0, Color(1.0, 0.9, 0.4))
	g.set_color(1, Color(0.9, 0.2, 0.05, 0.0))
	_flames.color_ramp = g
	var b := Look.Builder.new()
	b.jitter = 0.0
	Look.chamfer_box(b, Vector3(0.06, 0.06, 0.06), 0.015)
	var fm := StandardMaterial3D.new()
	fm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	fm.vertex_color_use_as_albedo = true
	fm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	fm.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	_flames.mesh = b.commit(fm)
	_flames.position = Vector3(cb.get_center().x, cb.end.y, cb.get_center().z)
	add_child(_flames)
	var it := Interactable.make(self, Vector3(0.5, 0.6, 0.5), Vector3(cb.end.x + 0.55, 0.8, cb.get_center().z + 0.2), "Pump the bellows", Callable())
	it.used.connect(func(_p):
		_boost = 4.0
		Sfx.play("forge_whoosh", global_position + Vector3(0, 1, 0), 0.0)
		Fx.burst("sparks", to_global(_flames.position), Vector3.UP, 1.5))
	var label := Label3D.new()
	label.text = "FORGE\nhold hot metal in the fire"
	label.font_size = 64
	label.pixel_size = 0.005
	label.modulate = Color(1, 0.6, 0.3)
	label.outline_size = 10
	label.billboard = BaseMaterial3D.BILLBOARD_FIXED_Y
	label.position = Vector3(0, 2.4, 0.8)
	add_child(label)
	if Sfx.has("loop_forge"):
		_loop = Sfx.loop("loop_forge", self, -6.0)
		_loop.position = cb.get_center()
		_loop.play()

func _physics_process(delta: float) -> void:
	_t += delta
	_boost = maxf(0.0, _boost - delta)
	var k := 1.0 + (1.0 if _boost > 0.0 else 0.0)
	_light.light_energy = (2.0 + sin(_t * 13.0) * 0.25 + sin(_t * 7.3) * 0.2) * (1.0 + 0.6 * float(_boost > 0.0))
	_flames.speed_scale = 0.8 if _boost <= 0.0 else 1.6
	if Game.assemblies_root == null:
		return
	var inv := global_transform.affine_inverse()
	for a in Game.assemblies_root.get_children():
		if not (a is Assembly) or a.global_position.distance_to(global_position) > 4.0:
			continue
		for p: Part in a.parts:
			if p.cls() != "metal":
				continue
			var lp: Vector3 = inv * p.world_center()
			if _heat_box.has_point(lp) or _heat_box.grow(0.15).intersects(AABB(lp - Vector3.ONE * 0.2, Vector3.ONE * 0.4)):
				var before := p.heat
				p.set_heat(p.heat + delta * 0.33 * k)
				if before < 0.45 and p.heat >= 0.45:
					Game.notify("%s is glowing hot: strike it on the anvil to bend it!" % p.def.name, Color(1, 0.55, 0.2))
					Sfx.play("sizzle", p.world_center(), -6.0)
