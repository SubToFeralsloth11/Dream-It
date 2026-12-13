extends CharacterBody3D
## First-person player: walking, zero-g "swimming" (fly where you look, Space up, Shift down),
## aiming/interaction, hotbar of tools, sitting in seats to drive builds.

const WALK := 4.6
const SPRINT := 7.5
const SWIM := 4.2
const SWIM_FAST := 7.0
const JUMP := 4.8
const EYE := 1.62

var head: Node3D
var cam: Camera3D
var vm: Node3D
var tools: Node
var slots: Array[String] = ["grabber"]
var slot := 0
var target := {}
var seated: Part = null
var _yaw := 0.0
var _pitch := 0.0
var _step_t := 0.0
var _screen_pos := Vector2(-1, -1)
var input_locked := false
var _shake := 0.0
var spawn_point := Vector3(0, 0.1, 9)

func _ready() -> void:
	Game.player = self
	collision_layer = Game.LAYER_PLAYER
	collision_mask = Game.LAYER_WORLD | Game.LAYER_PARTS
	floor_max_angle = deg_to_rad(50.0)
	var cs := CollisionShape3D.new()
	var cap := CapsuleShape3D.new()
	cap.radius = 0.34
	cap.height = 1.8
	cs.shape = cap
	cs.position.y = 0.9
	add_child(cs)
	head = Node3D.new()
	head.position.y = EYE
	add_child(head)
	cam = Camera3D.new()
	cam.fov = 78.0
	cam.near = 0.02
	cam.far = 3000.0
	cam.current = true
	head.add_child(cam)
	vm = preload("res://scripts/viewmodel.gd").new()
	cam.add_child(vm)
	tools = preload("res://scripts/tools.gd").new()
	tools.player = self
	add_child(tools)
	vm.set_tool("grabber")
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED

func add_shake(amount: float) -> void:
	_shake = minf(_shake + amount, 1.0)

func _process(delta: float) -> void:
	if _shake > 0.001:
		var s := _shake * _shake
		cam.h_offset = randf_range(-1, 1) * 0.06 * s
		cam.v_offset = randf_range(-1, 1) * 0.06 * s
		cam.rotation.z = randf_range(-1, 1) * 0.025 * s
		_shake = maxf(0.0, _shake - delta * 2.2)
	elif cam.h_offset != 0.0:
		cam.h_offset = 0.0
		cam.v_offset = 0.0
		cam.rotation.z = 0.0

func current_tool() -> String:
	return slots[slot]

func give_tool(id: String) -> void:
	if not slots.has(id):
		slots.append(id)
	select_slot(slots.find(id))
	vm.play("pickup", 0.35)
	Sfx.play("pickup", null, -4.0)

func select_slot(i: int) -> void:
	if i < 0 or i >= slots.size() or (i == slot and vm.tool_id == slots[i]):
		return
	tools.cancel()
	slot = i
	vm.set_tool(slots[i])

func look_basis() -> Basis:
	return cam.global_transform.basis

# ------------------------------------------------------------------ input

func _unhandled_input(event: InputEvent) -> void:
	if input_locked:
		return
	if event is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		if tools.consumes_mouse():
			tools.mouse_motion(event.relative)
			return
		_yaw -= event.relative.x * Game.mouse_sensitivity
		_pitch = clampf(_pitch - event.relative.y * Game.mouse_sensitivity, -1.5, 1.5)
		vm.add_look_sway(event.relative)
		return
	if event is InputEventMouseButton and event.pressed and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		var is_wheel: bool = event.button_index == MOUSE_BUTTON_WHEEL_UP or event.button_index == MOUSE_BUTTON_WHEEL_DOWN
		if _on_screen():
			if is_wheel:
				target.inter.screen.wheel(-1 if event.button_index == MOUSE_BUTTON_WHEEL_UP else 1)
			return
		if is_wheel:
			var d := -1 if event.button_index == MOUSE_BUTTON_WHEEL_UP else 1
			if tools.wheel(d):
				return
			if seated == null:
				select_slot(wrapi(slot + d, 0, slots.size()))
			return
	for i in 9:
		if event.is_action_pressed("slot_%d" % (i + 1)):
			select_slot(i)
			return
	if event.is_action_pressed("interact"):
		_interact()
	elif event.is_action_pressed("horn") and seated:
		seated.get_parent().honk()
	elif event.is_action_pressed("lights") and seated:
		var a: Assembly = seated.get_parent()
		a.lights_on = not a.lights_on
		Sfx.play("click", null, -6.0)
	elif event.is_action_pressed("return_garage") and Game.area == "desert":
		Game.main.return_to_garage()

func _on_screen() -> bool:
	return target.get("inter") != null and target.inter.screen != null

func _interact() -> void:
	if seated:
		stand_up()
		return
	var it = target.get("inter")
	if it:
		vm.play("punch", 0.25)
		it.use(self)
		return
	var p: Part = target.get("part")
	if p and p.fn() == "seat":
		sit(p)

# ------------------------------------------------------------------ seats

func sit(p: Part) -> void:
	tools.cancel()
	seated = p
	var a: Assembly = p.get_parent()
	a.driver_seat = p
	a.recompute()
	collision_layer = 0
	collision_mask = 0
	velocity = Vector3.ZERO
	_yaw = 0.0
	_pitch = -0.08
	vm.visible = false
	Sfx.play("seat", p.global_position, -2.0)
	var hint := "W/S throttle · A/D steer"
	if a.has_fn("rotor") or a.has_fn("hover"):
		hint += " · Space/Shift up/down"
	if a.has_fn("flap"):
		hint += " · Arrows pitch/roll"
	if a.has_fn("rocket"):
		hint += " · F rockets"
	if a.has_fn("wheel"):
		hint += " · Space brake"
	Game.notify("Seated. " + hint + " · E to get out", Color(0.6, 0.9, 1.0))

func stand_up() -> void:
	if seated == null:
		return
	var a = seated.get_parent()
	if a is Assembly:
		a.driver_seat = null
	var out := seated.global_transform.origin + seated.global_transform.basis.x.normalized() * 1.1 + Vector3.UP * 0.6
	var yaw := global_rotation.y
	seated = null
	collision_layer = Game.LAYER_PLAYER
	collision_mask = Game.LAYER_WORLD | Game.LAYER_PARTS
	global_position = out
	rotation = Vector3(0, yaw, 0)
	_yaw = 0.0
	vm.visible = true
	velocity = a.linear_velocity if a is Assembly else Vector3.ZERO

func _seat_eye(p: Part) -> Transform3D:
	var top := p.local_aabb.position.y + p.local_aabb.size.y
	var eye := Vector3(0, minf(top - 0.1, p.local_aabb.position.y + 1.05), p.local_aabb.get_center().z + 0.02)
	return p.global_transform * Transform3D(Basis.IDENTITY, eye)

# ------------------------------------------------------------------ physics

func _physics_process(delta: float) -> void:
	_update_target()
	if seated:
		_drive(delta)
		return
	var g := Game.gravity_at(global_position)
	var swimming := g == 0.0
	var input := Vector2.ZERO
	if not input_locked:
		input = Input.get_vector("move_left", "move_right", "move_forward", "move_back")
	rotation.y = _yaw
	head.rotation.x = _pitch
	if swimming:
		var basis := cam.global_transform.basis
		var wish := basis * Vector3(input.x, 0, input.y)
		if not input_locked:
			if Input.is_action_pressed("jump"):
				wish += Vector3.UP
			if Input.is_action_pressed("down"):
				wish += Vector3.DOWN
		var spd := SWIM_FAST if Input.is_action_pressed("sprint") else SWIM
		var target_v := wish.limit_length(1.0) * spd
		var acc := 3.0 if wish.length() > 0.1 else 1.2
		velocity = velocity.lerp(target_v, minf(1.0, acc * delta))
	else:
		velocity.y -= g * delta
		var basis := Basis(Vector3.UP, _yaw)
		var wish := basis * Vector3(input.x, 0, input.y)
		var spd := SPRINT if Input.is_action_pressed("sprint") else WALK
		var hv := Vector3(velocity.x, 0, velocity.z)
		var accel := 12.0 if is_on_floor() else 3.0
		hv = hv.lerp(wish * spd, minf(1.0, accel * delta))
		velocity.x = hv.x
		velocity.z = hv.z
		if is_on_floor() and Input.is_action_just_pressed("jump") and not input_locked:
			velocity.y = JUMP
			Sfx.play("jump", global_position, -10.0)
	var pre := velocity
	move_and_slide()
	for i in get_slide_collision_count():
		var col := get_slide_collision(i)
		var body := col.get_collider()
		if body is RigidBody3D and not body.freeze:
			var push: Vector3 = -col.get_normal() * maxf(0.0, pre.dot(-col.get_normal()))
			body.apply_impulse(push * minf(70.0, body.mass) * 0.15, col.get_position() - body.global_position)
	var hs := Vector3(velocity.x, 0, velocity.z).length()
	vm.move_speed = velocity.length() if swimming else hs
	vm.on_floor = is_on_floor()
	vm.swimming = swimming
	if is_on_floor() and hs > 1.0 and not swimming:
		_step_t += delta * hs
		if _step_t > 2.1:
			_step_t = 0.0
			Sfx.play("step_sand" if Game.area == "desert" else "step_concrete", global_position, -12.0)
	if global_position.y < -60.0:
		global_position = spawn_point
		velocity = Vector3.ZERO
	if not input_locked:
		tools.tick(delta)

func _drive(delta: float) -> void:
	if not is_instance_valid(seated) or not (seated.get_parent() is Assembly):
		seated = null
		stand_up()
		return
	var a: Assembly = seated.get_parent()
	var xf := _seat_eye(seated)
	var b := xf.basis.orthonormalized() * Basis(Vector3.UP, _yaw)
	global_transform = Transform3D(b, xf.origin - b.y * EYE)
	head.rotation = Vector3(_pitch, 0, 0)
	_track_trip(a, delta)
	var c := a.controls
	var lifters := a.has_fn("rotor") or a.has_fn("hover")
	if input_locked:
		for k in c:
			c[k] = 0.0
		return
	c.throttle = Input.get_axis("move_back", "move_forward")
	c.steer = Input.get_axis("move_left", "move_right")
	c.pitch = Input.get_axis("pitch_down", "pitch_up")
	c.roll = Input.get_axis("roll_left", "roll_right")
	c.boost = 1.0 if Input.is_action_pressed("boost") else 0.0
	if lifters:
		c.lift = (1.0 if Input.is_action_pressed("jump") else 0.0) - (1.0 if Input.is_action_pressed("down") else 0.0)
		c.brake = 0.0
	else:
		c.lift = 0.0
		c.brake = 1.0 if Input.is_action_pressed("jump") else 0.0
	a.sleeping = false

var _drive_dist := 0.0
var _sail_dist := 0.0

## Odometer for the test-site jobs: ground driving, sailing and altitude.
func _track_trip(a: Assembly, delta: float) -> void:
	if Game.area != "desert":
		return
	var step := Vector2(a.linear_velocity.x, a.linear_velocity.z).length() * delta
	var grounded := false
	for w: Part in a.list("wheel"):
		grounded = grounded or w.wheel_contact
	if grounded:
		_drive_dist += step
		if _drive_dist >= 100.0:
			Game.event("drive100")
	var p := a.global_transform * a.center_of_mass
	if absf(p.y) < 2.5 and p.z - Game.DESERT_ORIGIN.z > 400.0:
		_sail_dist += step
		if _sail_dist >= 50.0:
			Game.event("sail50")
	var local := p - Game.DESERT_ORIGIN
	var ground: float = maxf(Game.main.desert.height(local.x, local.z), 0.0)
	if p.y - ground > 20.0:
		Game.event("fly20")

# ------------------------------------------------------------------ aiming

func _update_target() -> void:
	target = {}
	var space := get_world_3d().direct_space_state
	var from := cam.global_position
	var dir := -cam.global_transform.basis.z
	var reach := 12.0
	var q := PhysicsRayQueryParameters3D.create(from, from + dir * reach, Game.LAYER_WORLD | Game.LAYER_PARTS | Game.LAYER_INTERACT, [get_rid()])
	if seated:
		q.exclude = [get_rid(), seated.get_parent().get_rid()]
	var hit := space.intersect_ray(q)
	if hit.is_empty():
		_screen_leave()
		return
	target.pos = hit.position
	target.normal = hit.normal
	target.dist = from.distance_to(hit.position)
	target.collider = hit.collider
	target.part = null
	target.asm = null
	target.inter = null
	if hit.collider is Assembly:
		target.asm = hit.collider
		target.part = hit.collider.part_from_shape(hit.shape)
	elif hit.collider is Interactable and target.dist < 4.0:
		target.inter = hit.collider
	if target.inter and target.inter.screen:
		var local: Vector3 = target.inter.global_transform.affine_inverse() * hit.position
		var sp: Vector2 = target.inter.screen.local_to_pixels(local)
		_screen_pos = sp
		target.inter.screen.pointer(sp, Input.is_action_pressed("primary"))
	else:
		_screen_leave()

func _screen_leave() -> void:
	if _screen_pos.x >= 0.0:
		_screen_pos = Vector2(-1, -1)
		for s in get_tree().get_nodes_in_group("screens"):
			s.pointer_exit()
