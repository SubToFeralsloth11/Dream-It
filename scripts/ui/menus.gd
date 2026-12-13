extends CanvasLayer
## Full-screen UI: loading screen, title menu over a slow cinematic garage fly-by, pause menu,
## settings, controls reference, test-site picker with preview cards, teleport transition cards.

signal title_choice(choice: String)

const TIPS := [
	"Heat metal in the forge until it glows, then smack it on the anvil to bend it.",
	"Hold LMB with the hammer to line up a nail, then tap RMB three times to drive it through.",
	"In zero-g, anything you let go of stays exactly where you left it.",
	"The Wood Cutter keeps the wood type: feed it oak and you get oak planks.",
	"Press T while holding something with the beam to snap it straight.",
	"Control flaps figure out their own job: tail = elevator, wing tip = aileron, upright = rudder.",
	"Foam blocks and pontoons float almost anything. Steel sinks like a brick.",
	"Hover fans hold their altitude on their own. Space climbs, Shift sinks.",
	"Use the wrench to turn an engine down or reverse a wheel.",
	"F anchors a build in place so it can't drift or fall over while you work.",
	"Paint whole builds at once: hold Ctrl while you spray.",
	"Rockets fire with F. Strap one to anything.",
]
const DESTS := [
	{"id": "track", "name": "RACE TRACK", "best": "cars · karts · monster trucks", "desc": "A stadium circuit with curbs, tire walls, grandstands and two jump ramps on the back straight.", "col": Color("ff6a4d")},
	{"id": "runway", "name": "RUNWAY", "best": "planes · helicopters · rockets", "desc": "500 m of lit runway with a hangar, control tower and a windsock. Plenty of sky.", "col": Color("58b8ff")},
	{"id": "beach", "name": "BEACH", "best": "boats · rafts · seaplanes", "desc": "A launch ramp into open sea, a dock, palms and gentle waves. Wood floats, steel sinks.", "col": Color("4ff0c8")},
	{"id": "desert", "name": "OPEN DESERT", "best": "anything goes", "desc": "Rolling faceted dunes ringed by mesas. Drive anywhere, jump anything.", "col": Color("ffc94a")},
]

var root: Control
var _loading: Control
var _load_bar: Control
var _load_status: Label
var _load_tip: Label
var _load_title: Label
var _tip_t := 0.0
var _title: Control
var _pause: Control
var _settings: Control
var _controls: Control
var _test: Control
var _transition: Control
var _trans_title: Label
var _trans_sub: Label
var _trans_img: TextureRect
var _trans_bar: Control
var _back_to: Control
var settings := {"sensitivity": 0.0022, "fov": 78.0, "volume": 0.85, "fullscreen": false, "shadows": true, "fps": false}

func _ready() -> void:
	Game.menus = self
	layer = 20
	process_mode = Node.PROCESS_MODE_ALWAYS
	root = Control.new()
	UIKit.fill(root)
	root.theme = UIKit.theme()
	root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(root)
	_load_settings()
	_build_loading()
	_build_title()
	_build_pause()
	_build_settings()
	_build_controls()
	_build_test()
	_build_transition()

# ------------------------------------------------------------------ helpers

func _logo(width: float) -> Control:
	var path := "res://assets/ui/logo.png"
	if ResourceLoader.exists(path):
		var tr := TextureRect.new()
		tr.texture = load(path)
		tr.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		tr.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT
		tr.custom_minimum_size = Vector2(width, width * tr.texture.get_height() / tr.texture.get_width())
		tr.mouse_filter = Control.MOUSE_FILTER_IGNORE
		return tr
	return UIKit.label("DREAM IT", int(width / 5.0), UIKit.CYAN, "Bold")

func _screen(dark := 0.0) -> Control:
	var c := Control.new()
	UIKit.fill(c)
	c.visible = false
	root.add_child(c)
	if dark > 0.0:
		var bg := ColorRect.new()
		bg.color = Color(0.01, 0.03, 0.06, dark)
		UIKit.fill(bg)
		c.add_child(bg)
	return c

func _side_shade(parent: Control) -> void:
	var cr := ColorRect.new()
	var sh := Shader.new()
	sh.code = "shader_type canvas_item;\nvoid fragment() { float a = 1.0 - smoothstep(0.25, 1.0, UV.x); COLOR = vec4(0.01, 0.03, 0.07, a * 0.93); }"
	var m := ShaderMaterial.new()
	m.shader = sh
	cr.material = m
	cr.anchor_bottom = 1.0
	cr.offset_right = 1100
	cr.mouse_filter = Control.MOUSE_FILTER_IGNORE
	parent.add_child(cr)

func _menu_button(text: String, cb: Callable, accent := UIKit.CYAN) -> Button:
	var b := Button.new()
	b.text = text
	b.alignment = HORIZONTAL_ALIGNMENT_LEFT
	b.custom_minimum_size = Vector2(430, 62)
	b.add_theme_font_size_override("font_size", 27)
	b.add_theme_stylebox_override("normal", UIKit.slant(Color(accent, 0.06), Color(accent, 0.35), 14, 2))
	b.add_theme_stylebox_override("hover", UIKit.slant(Color(accent, 0.25), accent, 14, 3))
	b.add_theme_stylebox_override("pressed", UIKit.slant(accent, Color.WHITE, 14, 3))
	b.mouse_entered.connect(func():
		Sfx.play("click", null, -14.0, 1.4)
		var tw := b.create_tween()
		tw.tween_property(b, "position:x", 14.0, 0.08))
	b.mouse_exited.connect(func():
		var tw := b.create_tween()
		tw.tween_property(b, "position:x", 0.0, 0.1))
	b.pressed.connect(func():
		Sfx.play("terminal_beep", null, -6.0)
		cb.call())
	return b

func _menu_column(parent: Control, title: String) -> VBoxContainer:
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 12)
	UIKit.pin(v, Vector2(0, 0.5), Vector2(90, -360), Vector2(640, 740))
	parent.add_child(v)
	v.add_child(_logo(600))
	if title != "":
		var t := UIKit.label(title, 22, UIKit.AMBER, "Bold")
		v.add_child(t)
	var sp := Control.new()
	sp.custom_minimum_size = Vector2(0, 14)
	v.add_child(sp)
	return v

func _panel(parent: Control, size: Vector2, title: String, col := UIKit.CYAN) -> VBoxContainer:
	var p := PanelContainer.new()
	p.add_theme_stylebox_override("panel", UIKit.slant(Color(0.02, 0.05, 0.1, 0.96), col, 22, 2))
	UIKit.pin(p, Vector2(0.5, 0.5), -size * 0.5, size)
	parent.add_child(p)
	var m := MarginContainer.new()
	for side in ["left", "right", "top", "bottom"]:
		m.add_theme_constant_override("margin_" + side, 22)
	p.add_child(m)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 12)
	m.add_child(v)
	var h := HBoxContainer.new()
	var e := UIKit.Emblem.new()
	e.custom_minimum_size = Vector2(40, 40)
	e.speed = 0.4
	h.add_child(e)
	h.add_child(UIKit.label(title, 34, col, "Bold"))
	v.add_child(h)
	var line := ColorRect.new()
	line.color = Color(col, 0.4)
	line.custom_minimum_size = Vector2(0, 2)
	v.add_child(line)
	return v

func _set_input(menu_open: bool) -> void:
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE if menu_open else Input.MOUSE_MODE_CAPTURED
	if Game.player:
		Game.player.input_locked = menu_open
		if menu_open:
			Game.player.tools.cancel()

func any_open() -> bool:
	return _pause.visible or _settings.visible or _controls.visible or _test.visible or _title.visible or _loading.visible or _transition.visible

# ------------------------------------------------------------------ loading

func _build_loading() -> void:
	_loading = _screen()
	var bd := UIKit.PolyBackdrop.new()
	UIKit.fill(bd)
	_loading.add_child(bd)
	var v := VBoxContainer.new()
	v.alignment = BoxContainer.ALIGNMENT_CENTER
	v.add_theme_constant_override("separation", 18)
	UIKit.pin(v, Vector2(0.5, 0.5), Vector2(-420, -260), Vector2(840, 520))
	_loading.add_child(v)
	var logo := _logo(760)
	logo.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	v.add_child(logo)
	var h := HBoxContainer.new()
	h.alignment = BoxContainer.ALIGNMENT_CENTER
	h.add_theme_constant_override("separation", 14)
	v.add_child(h)
	var em := UIKit.Emblem.new()
	em.custom_minimum_size = Vector2(46, 46)
	h.add_child(em)
	_load_title = UIKit.label("LOADING", 28, Color.WHITE, "Bold")
	h.add_child(_load_title)
	_load_bar = Bar.new()
	_load_bar.custom_minimum_size = Vector2(760, 18)
	_load_bar.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	v.add_child(_load_bar)
	_load_status = UIKit.label("", 17, UIKit.DIM)
	_load_status.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	v.add_child(_load_status)
	_load_tip = UIKit.label("", 19, UIKit.AMBER)
	_load_tip.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_load_tip.autowrap_mode = TextServer.AUTOWRAP_WORD
	_load_tip.custom_minimum_size = Vector2(760, 50)
	v.add_child(_load_tip)

func show_loading(title: String) -> void:
	_load_title.text = title
	_load_bar.value = 0.0
	_load_tip.text = "TIP  ·  " + TIPS[randi() % TIPS.size()]
	_loading.visible = true
	_loading.modulate.a = 1.0

func set_progress(p: float, status: String) -> void:
	_load_bar.value = p
	_load_status.text = status
	_load_bar.queue_redraw()

func hide_loading() -> void:
	var tw := create_tween()
	tw.tween_property(_loading, "modulate:a", 0.0, 0.5)
	tw.tween_callback(func(): _loading.visible = false)

func _process(delta: float) -> void:
	if _loading.visible or _transition.visible:
		_tip_t += delta
		if _tip_t > 4.5:
			_tip_t = 0.0
			var tip: String = "TIP  ·  " + TIPS[randi() % TIPS.size()]
			_load_tip.text = tip

# ------------------------------------------------------------------ title

func _build_title() -> void:
	_title = _screen()
	_side_shade(_title)
	var v := _menu_column(_title, "")
	v.add_child(_menu_button("▶  CONTINUE", func(): _title_pick("continue")))
	v.add_child(_menu_button("✚  NEW GARAGE", func(): _title_pick("new")))
	v.add_child(_menu_button("⌨  CONTROLS", func(): _open_sub(_controls, _title)))
	v.add_child(_menu_button("⚙  SETTINGS", func(): _open_sub(_settings, _title)))
	v.add_child(_menu_button("✕  QUIT", func(): get_tree().quit(), UIKit.RED))
	var tag := UIKit.shadowed(UIKit.label("BUILD ANYTHING  ·  TEST EVERYTHING", 20, UIKit.AMBER, "SemiBold"))
	UIKit.pin(tag, Vector2(1, 1), Vector2(-520, -64), Vector2(490, 30))
	tag.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	_title.add_child(tag)
	_save_card = UIKit.label("", 17, UIKit.DIM)
	_save_card.autowrap_mode = TextServer.AUTOWRAP_WORD
	UIKit.pin(_save_card, Vector2(0, 1), Vector2(96, -110), Vector2(560, 80))
	_title.add_child(_save_card)
	var ver := UIKit.label("v0.2  ·  made in Godot", 14, UIKit.DIM)
	UIKit.pin(ver, Vector2(1, 1), Vector2(-520, -34), Vector2(490, 20))
	ver.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	_title.add_child(ver)

var _save_card: Label

func show_title(has_save: bool) -> void:
	_save_card.text = ""
	if has_save:
		var data = JSON.parse_string(FileAccess.get_file_as_string("user://garage.json"))
		if data is Dictionary:
			var builds := 0
			var biggest := 0
			var loose := 0
			for a in data.get("assemblies", []):
				var n: int = a.get("parts", []).size()
				if n >= 2:
					builds += 1
					biggest = maxi(biggest, n)
				else:
					loose += 1
			_save_card.text = "YOUR GARAGE  ·  %d build%s (biggest %d parts)  ·  %d loose parts  ·  %d tools" % [builds, "" if builds == 1 else "s", biggest, loose, data.get("tools", []).size()]
	_title.visible = true
	_title.modulate.a = 0.0
	create_tween().tween_property(_title, "modulate:a", 1.0, 0.6)
	var col: VBoxContainer = _title.get_child(1)
	col.get_child(2).visible = has_save
	_set_input(true)

func hide_title() -> void:
	if not _title.visible:
		return
	var tw := create_tween()
	tw.tween_property(_title, "modulate:a", 0.0, 0.35)
	tw.tween_callback(func(): _title.visible = false)

func _title_pick(choice: String) -> void:
	var tw := create_tween()
	tw.tween_property(_title, "modulate:a", 0.0, 0.35)
	tw.tween_callback(func(): _title.visible = false)
	title_choice.emit(choice)

# ------------------------------------------------------------------ pause

func _build_pause() -> void:
	_pause = _screen(0.35)
	_side_shade(_pause)
	var v := _menu_column(_pause, "PAUSED")
	v.add_child(_menu_button("▶  RESUME", close_all))
	v.add_child(_menu_button("⌨  CONTROLS", func(): _open_sub(_controls, _pause)))
	v.add_child(_menu_button("⚙  SETTINGS", func(): _open_sub(_settings, _pause)))
	v.add_child(_menu_button("💾  SAVE GARAGE", func(): Game.main.save_garage()))
	v.add_child(_menu_button("⟲  LOAD GARAGE", func():
		close_all()
		Game.main.load_garage()))
	var back := _menu_button("⌂  BACK TO GARAGE", func():
		close_all()
		Game.main.return_to_garage(), UIKit.AMBER)
	back.name = "back"
	v.add_child(back)
	v.add_child(_menu_button("✕  SAVE & QUIT", func():
		Game.main.save_garage(true)
		get_tree().quit(), UIKit.RED))

func open_pause() -> void:
	(_pause.find_child("back", true, false) as Control).visible = Game.area == "desert"
	_pause.visible = true
	get_tree().paused = true
	_set_input(true)

func close_all() -> void:
	for s in [_pause, _settings, _controls, _test]:
		s.visible = false
	get_tree().paused = false
	if not _title.visible:
		_set_input(false)

func _open_sub(panel: Control, from: Control) -> void:
	from.visible = false
	panel.visible = true
	_back_to = from

func _close_sub(panel: Control) -> void:
	panel.visible = false
	if _back_to:
		_back_to.visible = true
	else:
		close_all()

func _unhandled_input(event: InputEvent) -> void:
	if _loading.visible or _transition.visible:
		return
	if event.is_action_pressed("pause"):
		if _settings.visible:
			_close_sub(_settings)
		elif _controls.visible:
			_close_sub(_controls)
		elif _test.visible or _pause.visible:
			close_all()
		elif not _title.visible:
			open_pause()
		get_viewport().set_input_as_handled()
	elif event.is_action_pressed("help") and not _title.visible:
		if _controls.visible:
			close_all()
		else:
			_back_to = null
			_controls.visible = true
			_set_input(true)
		get_viewport().set_input_as_handled()
	elif event.is_action_pressed("save_build") and not any_open():
		Game.main.save_garage()
	elif event.is_action_pressed("load_build") and not any_open():
		Game.main.load_garage()
	elif event is InputEventMouseButton and event.pressed and not any_open() and Input.mouse_mode != Input.MOUSE_MODE_CAPTURED:
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED

# ------------------------------------------------------------------ settings

func _build_settings() -> void:
	_settings = _screen(0.55)
	var v := _panel(_settings, Vector2(720, 600), "SETTINGS")
	_slider_row(v, "Mouse sensitivity", 0.0006, 0.006, 0.0001, "sensitivity")
	_slider_row(v, "Field of view", 60.0, 110.0, 1.0, "fov")
	_slider_row(v, "Master volume", 0.0, 1.0, 0.05, "volume")
	_toggle_row(v, "Fullscreen", "fullscreen")
	_toggle_row(v, "Sun shadows", "shadows")
	_toggle_row(v, "Show FPS", "fps")
	var sp := Control.new()
	sp.size_flags_vertical = Control.SIZE_EXPAND_FILL
	v.add_child(sp)
	var b := _menu_button("◀  BACK", func():
		_save_settings()
		_close_sub(_settings))
	v.add_child(b)

func _slider_row(v: VBoxContainer, text: String, lo: float, hi: float, step: float, key: String) -> void:
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 16)
	var l := UIKit.label(text, 20)
	l.custom_minimum_size = Vector2(230, 0)
	h.add_child(l)
	var s := HSlider.new()
	s.min_value = lo
	s.max_value = hi
	s.step = step
	s.value = settings[key]
	s.custom_minimum_size = Vector2(300, 30)
	s.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	h.add_child(s)
	var val := UIKit.label("", 18, UIKit.AMBER, "SemiBold")
	val.custom_minimum_size = Vector2(70, 0)
	h.add_child(val)
	var fmt := func(x: float) -> String:
		if key == "fov":
			return "%d°" % int(x)
		if key == "volume":
			return "%d%%" % int(x * 100)
		return "%.1f" % (x * 1000.0)
	val.text = fmt.call(s.value)
	s.value_changed.connect(func(x):
		settings[key] = x
		val.text = fmt.call(x)
		apply_settings())
	v.add_child(h)

func _toggle_row(v: VBoxContainer, text: String, key: String) -> void:
	var c := CheckButton.new()
	c.text = text
	c.button_pressed = settings[key]
	c.add_theme_font_size_override("font_size", 20)
	c.toggled.connect(func(on):
		settings[key] = on
		apply_settings())
	v.add_child(c)

func apply_settings() -> void:
	Game.mouse_sensitivity = settings.sensitivity
	AudioServer.set_bus_volume_db(0, linear_to_db(maxf(settings.volume, 0.001)))
	if Game.player:
		Game.player.cam.fov = settings.fov
	if Game.main and Game.main.sun:
		Game.main.sun.shadow_enabled = settings.shadows
	if Game.hud:
		Game.hud._fps.visible = settings.fps
	var want := DisplayServer.WINDOW_MODE_FULLSCREEN if settings.fullscreen else DisplayServer.WINDOW_MODE_WINDOWED
	if DisplayServer.window_get_mode() != want and DisplayServer.get_name() != "headless":
		DisplayServer.window_set_mode(want)

func _load_settings() -> void:
	var cf := ConfigFile.new()
	if cf.load("user://settings.cfg") == OK:
		for k in settings:
			settings[k] = cf.get_value("settings", k, settings[k])

func _save_settings() -> void:
	var cf := ConfigFile.new()
	for k in settings:
		cf.set_value("settings", k, settings[k])
	cf.save("user://settings.cfg")

# ------------------------------------------------------------------ controls

func _build_controls() -> void:
	_controls = _screen(0.55)
	var v := _panel(_controls, Vector2(1240, 760), "CONTROLS")
	var cols := HBoxContainer.new()
	cols.add_theme_constant_override("separation", 40)
	v.add_child(cols)
	var groups := [
		["MOVING", [[[["W", "A", "S", "D"], "walk / swim"]], [["SPACE", "jump · zero-g up"]], [["SHIFT", "zero-g down"]], [["CTRL", "sprint"]], [["E", "use · sit · get out"]], [[["1", "9"], "pick tool"]], [["WHEEL", "switch tool"]], [["J", "workshop jobs"]]]],
		["BEAM GRABBER", [[["LMB", "hold to grab"]], [["WHEEL", "push / pull"]], [[["R", "MOUSE"], "rotate"]], [["Q", "hold: 5 cm grid + 15° snap"]], [["T", "straighten 45°"]], [["RMB", "fling"]], [["F", "anchor in place"]]]],
		["BUILDING", [[["LMB", "hammer: hold nail · drill · weld · saw · pry"]], [["RMB", "hammer: strike (×3)"]], [["RMB", "paint gun: next colour"]], [["LMB", "wrench: power"]], [["RMB", "wrench: reverse"]]]],
		["DRIVING", [[[["W", "S"], "throttle"]], [[["A", "D"], "steer · yaw"]], [["SPACE", "brake · climb"]], [["SHIFT", "descend"]], [[["↑", "↓"], "pitch"]], [[["←", "→"], "roll"]], [["F", "rockets"]], [["H", "horn"]], [["L", "lights"]], [["G", "back to garage"]]]],
	]
	var col1 := VBoxContainer.new()
	var col2 := VBoxContainer.new()
	for c in [col1, col2]:
		c.add_theme_constant_override("separation", 7)
		c.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		cols.add_child(c)
	for i in groups.size():
		var col: VBoxContainer = col1 if i % 2 == 0 else col2
		col.add_child(UIKit.label(groups[i][0], 22, UIKit.AMBER, "Bold"))
		for row in groups[i][1]:
			col.add_child(UIKit.hint_row(row, 28, 18))
		var sp := Control.new()
		sp.custom_minimum_size = Vector2(0, 10)
		col.add_child(sp)
	var how := UIKit.label("THE LOOP:  order parts at the bench terminal  →  hit BUILD for zero-g  →  grab, nail, screw, weld, cut, bend  →  sit in a seat  →  hit TEST and pick a test site.", 17, UIKit.DIM)
	how.autowrap_mode = TextServer.AUTOWRAP_WORD
	v.add_child(how)
	v.add_child(_menu_button("◀  BACK", func(): _close_sub(_controls)))

# ------------------------------------------------------------------ test site picker

func _build_test() -> void:
	_test = _screen(0.6)
	var bd := UIKit.PolyBackdrop.new()
	bd.tint = Color("0b1c2a")
	bd.modulate.a = 0.55
	UIKit.fill(bd)
	_test.add_child(bd)
	var title := UIKit.shadowed(UIKit.label("CHOOSE A TEST SITE", 46, Color.WHITE, "Bold"), 8)
	title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	UIKit.pin(title, Vector2(0.5, 0.5), Vector2(-600, -380), Vector2(1200, 60))
	_test.add_child(title)
	var sub := UIKit.label("", 19, UIKit.AMBER, "SemiBold")
	sub.name = "builds"
	sub.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	sub.autowrap_mode = TextServer.AUTOWRAP_WORD
	UIKit.pin(sub, Vector2(0.5, 0.5), Vector2(-650, -318), Vector2(1300, 54))
	_test.add_child(sub)
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 22)
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	UIKit.pin(row, Vector2(0.5, 0.5), Vector2(-760, -240), Vector2(1520, 470))
	_test.add_child(row)
	for d in DESTS:
		row.add_child(_dest_card(d))
	var cancel := _menu_button("✕  CANCEL", close_all, Color(0.7, 0.75, 0.8))
	UIKit.pin(cancel, Vector2(0.5, 0.5), Vector2(-190, 260), Vector2(380, 56))
	_test.add_child(cancel)

func _dest_card(d: Dictionary) -> Control:
	var b := Button.new()
	b.custom_minimum_size = Vector2(360, 460)
	var col: Color = d.col
	b.add_theme_stylebox_override("normal", UIKit.slant(Color(0.02, 0.05, 0.1, 0.92), Color(col, 0.5), 22, 2))
	b.add_theme_stylebox_override("hover", UIKit.slant(Color(col.r * 0.15, col.g * 0.15, col.b * 0.15, 0.95), col, 22, 4))
	b.add_theme_stylebox_override("pressed", UIKit.slant(Color(col, 0.4), Color.WHITE, 22, 4))
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 8)
	UIKit.pin(v, Vector2(0, 0), Vector2(14, 14), Vector2(332, 432))
	v.mouse_filter = Control.MOUSE_FILTER_IGNORE
	b.add_child(v)
	var img := TextureRect.new()
	var path := "res://assets/ui/dest_%s.png" % d.id
	if ResourceLoader.exists(path):
		img.texture = load(path)
	img.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	img.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	img.custom_minimum_size = Vector2(332, 200)
	img.mouse_filter = Control.MOUSE_FILTER_IGNORE
	v.add_child(img)
	var stripe := ColorRect.new()
	stripe.color = col
	stripe.custom_minimum_size = Vector2(0, 4)
	stripe.mouse_filter = Control.MOUSE_FILTER_IGNORE
	v.add_child(stripe)
	v.add_child(UIKit.label(d.name, 32, col, "Bold"))
	v.add_child(UIKit.label("BEST FOR:  " + d.best.to_upper(), 15, UIKit.AMBER, "SemiBold"))
	var desc := UIKit.label(d.desc, 17, UIKit.TEXT)
	desc.autowrap_mode = TextServer.AUTOWRAP_WORD
	desc.custom_minimum_size = Vector2(332, 0)
	v.add_child(desc)
	var go := UIKit.label("▶  LAUNCH", 22, Color.WHITE, "Bold")
	go.size_flags_vertical = Control.SIZE_EXPAND_FILL
	go.vertical_alignment = VERTICAL_ALIGNMENT_BOTTOM
	v.add_child(go)
	b.mouse_entered.connect(func():
		Sfx.play("click", null, -12.0, 1.3)
		b.pivot_offset = b.size * 0.5
		b.create_tween().tween_property(b, "scale", Vector2(1.04, 1.04), 0.12))
	b.mouse_exited.connect(func(): b.create_tween().tween_property(b, "scale", Vector2.ONE, 0.12))
	b.pressed.connect(func():
		Sfx.play("terminal_order", null, -4.0)
		close_all()
		Game.main.test_trip(d.id))
	return b

func open_test_menu() -> void:
	if Game.area != "garage":
		return
	var builds: Array = Game.main.garage_builds_summary()
	var lbl: Label = _test.find_child("builds", true, false)
	if builds.is_empty():
		lbl.text = "Nothing to bring yet: join at least two parts (nail, screw or weld) or add a seat first."
		lbl.add_theme_color_override("font_color", UIKit.RED)
	else:
		lbl.text = "COMING WITH YOU:  " + "   ·   ".join(builds)
		lbl.add_theme_color_override("font_color", UIKit.AMBER)
	_test.visible = true
	_set_input(true)

# ------------------------------------------------------------------ teleport transition

func _build_transition() -> void:
	_transition = _screen()
	var bg := ColorRect.new()
	bg.color = UIKit.INK
	UIKit.fill(bg)
	_transition.add_child(bg)
	_trans_img = TextureRect.new()
	_trans_img.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_trans_img.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	_trans_img.modulate = Color(0.55, 0.6, 0.7)
	UIKit.fill(_trans_img)
	_transition.add_child(_trans_img)
	var shade := ColorRect.new()
	shade.color = Color(0.0, 0.02, 0.05, 0.45)
	UIKit.fill(shade)
	_transition.add_child(shade)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 10)
	UIKit.pin(v, Vector2(0, 1), Vector2(90, -300), Vector2(1000, 260))
	_transition.add_child(v)
	_trans_sub = UIKit.shadowed(UIKit.label("", 22, UIKit.AMBER, "Bold"), 6)
	v.add_child(_trans_sub)
	_trans_title = UIKit.shadowed(UIKit.label("", 72, Color.WHITE, "Bold"), 12)
	v.add_child(_trans_title)
	_trans_bar = Bar.new()
	_trans_bar.custom_minimum_size = Vector2(640, 14)
	v.add_child(_trans_bar)
	var tip := UIKit.shadowed(UIKit.label("", 18, UIKit.TEXT), 4)
	tip.name = "tip"
	tip.autowrap_mode = TextServer.AUTOWRAP_WORD
	tip.custom_minimum_size = Vector2(900, 0)
	v.add_child(tip)
	var em := UIKit.Emblem.new()
	UIKit.pin(em, Vector2(1, 1), Vector2(-120, -120), Vector2(72, 72))
	_transition.add_child(em)

## Covers the screen with a destination card. Await this, then swap the world, then hide_transition().
func show_transition(sub: String, title: String, image_id: String) -> void:
	_trans_sub.text = sub
	_trans_title.text = title
	var path := "res://assets/ui/dest_%s.png" % image_id
	_trans_img.texture = load(path) if ResourceLoader.exists(path) else null
	(_transition.find_child("tip", true, false) as Label).text = "TIP  ·  " + TIPS[randi() % TIPS.size()]
	_trans_bar.value = 0.0
	_transition.visible = true
	_transition.modulate.a = 0.0
	var tw := create_tween()
	tw.tween_property(_transition, "modulate:a", 1.0, 0.3)
	tw.parallel().tween_property(_trans_bar, "value", 0.6, 0.3)
	await tw.finished

func hide_transition() -> void:
	var tw := create_tween()
	tw.tween_property(_trans_bar, "value", 1.0, 0.35)
	tw.tween_interval(0.2)
	tw.tween_property(_transition, "modulate:a", 0.0, 0.45)
	tw.tween_callback(func(): _transition.visible = false)
	await tw.finished

## Chamfered progress bar.
class Bar extends Control:
	var value := 0.0:
		set(v):
			value = v
			queue_redraw()
	func _draw() -> void:
		var s := size
		var cut := s.y * 0.6
		var bgp := PackedVector2Array([Vector2(cut, 0), Vector2(s.x, 0), Vector2(s.x - cut, s.y), Vector2(0, s.y)])
		draw_colored_polygon(bgp, Color(1, 1, 1, 0.1))
		var w := clampf(value, 0.0, 1.0) * s.x
		if w > cut:
			draw_colored_polygon(PackedVector2Array([Vector2(cut, 0), Vector2(w, 0), Vector2(maxf(w - cut, 0.0), s.y), Vector2(0, s.y)]), UIKit.CYAN)
			draw_line(Vector2(cut, 1), Vector2(w, 1), Color(1, 1, 1, 0.6), 2.0)
