extends Node
## Global game state: build (zero-g) mode, test trips, input map, shared references.

signal build_mode_changed(on: bool)
signal notified(text: String, color: Color)
signal area_changed(area: String)
signal job_done(id: String)

## Workshop jobs: a light tutorial / challenge list that teaches the whole loop.
const JOBS := [
	["order", "Order a part at the bench terminal"],
	["build_mode", "Hit the red BUILD button (zero-g)"],
	["grab", "Grab something with the Beam Grabber"],
	["join", "Nail, screw or weld two parts together"],
	["cut", "Cut stock with the saw or a cutter"],
	["bend", "Heat metal in the forge, bend it on the anvil"],
	["alive", "Build something with a seat that moves"],
	["test", "Take a build to a test site"],
	["drive100", "Drive 100 m on the ground"],
	["fly20", "Fly 20 m above the ground"],
	["sail50", "Sail 50 m across the sea"],
]
var jobs_done := {}

## Report that something happened; completes the matching job once.
func event(id: String) -> void:
	if jobs_done.has(id):
		return
	var known := false
	for j in JOBS:
		known = known or j[0] == id
	if not known:
		return
	jobs_done[id] = true
	job_done.emit(id)

func job_text(id: String) -> String:
	for j in JOBS:
		if j[0] == id:
			return j[1]
	return id

const LAYER_WORLD := 1
const LAYER_PARTS := 2
const LAYER_PLAYER := 4
const LAYER_INTERACT := 8

const DESERT_ORIGIN := Vector3(4000, 0, 0)

var build_mode := false
var area := "garage" # "garage" | "desert"
var player: Node = null
var hud: Node = null
var menus: Node = null
var main: Node = null
var assemblies_root: Node3D = null
var mouse_sensitivity := 0.0022
var paint_colors: Array[Color] = [
	Color("e8433a"), Color("f28c28"), Color("f5d33f"), Color("7bc950"), Color("2fa37a"), Color("3fb7e0"),
	Color("3a6be8"), Color("8a4fd8"), Color("e85fb0"), Color("f4f1ea"), Color("6b6f78"), Color("23252b"),
]

func _ready() -> void:
	_setup_input()
	# every Control and Label3D without its own font uses the game font
	ThemeDB.fallback_font = load("res://assets/fonts/ChakraPetch-SemiBold.ttf")
	process_mode = Node.PROCESS_MODE_ALWAYS

func notify(text: String, color := Color(1, 1, 1)) -> void:
	notified.emit(text, color)

## Camera shake felt by the player, fading with distance from `pos` (null = always full strength).
func shake(amount: float, pos = null) -> void:
	if player == null:
		return
	var k := 1.0
	if pos != null:
		k = clampf(1.0 - player.global_position.distance_to(pos) / 14.0, 0.0, 1.0)
	player.add_shake(amount * k)

func set_build_mode(on: bool) -> void:
	if on == build_mode:
		return
	build_mode = on
	build_mode_changed.emit(on)
	if on:
		event("build_mode")

func set_area(a: String) -> void:
	area = a
	area_changed.emit(a)

func gravity_at(pos: Vector3) -> float:
	if build_mode and pos.x < 2000.0:
		return 0.0
	return 9.8

## Sea level in the test area (the whole desert sits at x > 2000); no water in the garage.
func water_level(pos: Vector3) -> float:
	if pos.x > 2000.0:
		return 0.0
	return -1e9

func _add_key(action: String, keys: Array) -> void:
	if not InputMap.has_action(action):
		InputMap.add_action(action)
	for k in keys:
		var ev: InputEvent
		if k is String:
			ev = InputEventMouseButton.new()
			ev.button_index = int(k.substr(2))
		else:
			ev = InputEventKey.new()
			ev.physical_keycode = k
		InputMap.action_add_event(action, ev)

func _setup_input() -> void:
	_add_key("move_forward", [KEY_W])
	_add_key("move_back", [KEY_S])
	_add_key("move_left", [KEY_A])
	_add_key("move_right", [KEY_D])
	_add_key("jump", [KEY_SPACE])
	_add_key("down", [KEY_SHIFT])
	_add_key("sprint", [KEY_CTRL])
	_add_key("interact", [KEY_E])
	_add_key("primary", ["mb1"])
	_add_key("secondary", ["mb2"])
	_add_key("rotate_obj", [KEY_R])
	_add_key("align_obj", [KEY_T])
	_add_key("anchor", [KEY_F])
	_add_key("snap", [KEY_Q])
	_add_key("jobs", [KEY_J])
	_add_key("help", [KEY_F1])
	_add_key("pause", [KEY_ESCAPE])
	_add_key("pitch_up", [KEY_UP])
	_add_key("pitch_down", [KEY_DOWN])
	_add_key("roll_left", [KEY_LEFT])
	_add_key("roll_right", [KEY_RIGHT])
	_add_key("boost", [KEY_F])
	_add_key("horn", [KEY_H])
	_add_key("lights", [KEY_L])
	_add_key("return_garage", [KEY_G])
	_add_key("save_build", [KEY_F5])
	_add_key("load_build", [KEY_F9])
	for i in 9:
		_add_key("slot_%d" % (i + 1), [KEY_1 + i])
