extends CanvasLayer
## On-screen UI: crosshair + hold-progress ring, target info, prompts, hotbar, tool hints,
## notifications, zero-g banner, vehicle gauges, help, pause menu, test-site picker, fades.

const CYAN := Color(0.4, 0.88, 1.0)

var root: Control
var _cross: Control
var _target: Label
var _prompt: Label
var _hint: Label
var _hotbar: HBoxContainer
var _notes: VBoxContainer
var _banner: Label
var _gauges: Label
var _help: PanelContainer
var _pause: PanelContainer
var _test: PanelContainer
var _fade: ColorRect
var _title: Control
var _progress := -1.0
var _cross_hot := false
var _last_slots := []
var _last_slot := -1

func _ready() -> void:
	Game.hud = self
	layer = 10
	process_mode = Node.PROCESS_MODE_ALWAYS
	root = Control.new()
	root.set_anchors_preset(Control.PRESET_FULL_RECT)
	root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(root)
	var th := Theme.new()
	th.default_font_size = 18
	root.theme = th
	_cross = Control.new()
	_cross.set_anchors_preset(Control.PRESET_CENTER)
	_cross.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_cross.draw.connect(_draw_cross)
	root.add_child(_cross)
	_target = _label(18, Color(1, 1, 1, 0.92))
	_target.set_anchors_preset(Control.PRESET_CENTER)
	_target.position = Vector2(-300, 34)
	_target.size = Vector2(600, 60)
	_target.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_prompt = _label(22, Color(1, 0.9, 0.5))
	_prompt.set_anchors_preset(Control.PRESET_CENTER)
	_prompt.position = Vector2(-300, 80)
	_prompt.size = Vector2(600, 40)
	_prompt.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_hint = _label(16, Color(0.85, 0.92, 1.0, 0.85))
	_hint.set_anchors_preset(Control.PRESET_CENTER_BOTTOM)
	_hint.position = Vector2(-500, -118)
	_hint.size = Vector2(1000, 26)
	_hint.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_hotbar = HBoxContainer.new()
	_hotbar.set_anchors_preset(Control.PRESET_CENTER_BOTTOM)
	_hotbar.position = Vector2(-300, -86)
	_hotbar.size = Vector2(600, 70)
	_hotbar.alignment = BoxContainer.ALIGNMENT_CENTER
	_hotbar.add_theme_constant_override("separation", 6)
	_hotbar.mouse_filter = Control.MOUSE_FILTER_IGNORE
	root.add_child(_hotbar)
	_notes = VBoxContainer.new()
	_notes.set_anchors_preset(Control.PRESET_TOP_RIGHT)
	_notes.position = Vector2(-520, 20)
	_notes.size = Vector2(500, 300)
	_notes.alignment = BoxContainer.ALIGNMENT_BEGIN
	_notes.mouse_filter = Control.MOUSE_FILTER_IGNORE
	root.add_child(_notes)
	_banner = _label(30, CYAN)
	_banner.set_anchors_preset(Control.PRESET_CENTER_TOP)
	_banner.position = Vector2(-300, 18)
	_banner.size = Vector2(600, 50)
	_banner.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_banner.text = "◆ ZERO-G BUILD MODE ◆"
	_banner.visible = false
	_banner.add_theme_constant_override("outline_size", 8)
	_banner.add_theme_color_override("font_outline_color", Color(0.02, 0.1, 0.25))
	_gauges = _label(22, Color(0.9, 1.0, 0.9))
	_gauges.set_anchors_preset(Control.PRESET_BOTTOM_LEFT)
	_gauges.position = Vector2(28, -150)
	_gauges.size = Vector2(420, 130)
	var top_hint := _label(15, Color(1, 1, 1, 0.5))
	top_hint.position = Vector2(20, 16)
	top_hint.text = "F1 controls · Esc menu"
	_build_help()
	_build_pause()
	_build_test()
	_fade = ColorRect.new()
	_fade.color = Color(1, 1, 1, 0)
	_fade.set_anchors_preset(Control.PRESET_FULL_RECT)
	_fade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	root.add_child(_fade)
	_build_title()
	Game.notified.connect(_on_note)
	Game.build_mode_changed.connect(func(on): _banner.visible = on)

func _label(size: int, c: Color) -> Label:
	var l := Label.new()
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", c)
	l.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.7))
	l.add_theme_constant_override("shadow_offset_x", 2)
	l.add_theme_constant_override("shadow_offset_y", 2)
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	root.add_child(l)
	return l

func _panel(w: float, h: float) -> PanelContainer:
	var p := PanelContainer.new()
	var s := StyleBoxFlat.new()
	s.bg_color = Color(0.03, 0.07, 0.12, 0.94)
	s.border_color = CYAN
	s.set_border_width_all(2)
	s.set_corner_radius_all(10)
	s.content_margin_left = 28
	s.content_margin_right = 28
	s.content_margin_top = 22
	s.content_margin_bottom = 22
	p.add_theme_stylebox_override("panel", s)
	p.set_anchors_preset(Control.PRESET_CENTER)
	p.position = Vector2(-w * 0.5, -h * 0.5)
	p.custom_minimum_size = Vector2(w, h)
	p.visible = false
	root.add_child(p)
	return p

func _button(text: String, cb: Callable, c := CYAN) -> Button:
	var b := Button.new()
	b.text = text
	b.custom_minimum_size = Vector2(0, 48)
	b.add_theme_font_size_override("font_size", 22)
	var n := StyleBoxFlat.new()
	n.bg_color = Color(c, 0.14)
	n.border_color = Color(c, 0.6)
	n.set_border_width_all(2)
	n.set_corner_radius_all(8)
	var h := n.duplicate()
	h.bg_color = Color(c, 0.35)
	b.add_theme_stylebox_override("normal", n)
	b.add_theme_stylebox_override("hover", h)
	b.add_theme_stylebox_override("pressed", h)
	b.add_theme_stylebox_override("focus", StyleBoxEmpty.new())
	b.pressed.connect(func():
		Sfx.play("click", null, -4.0)
		cb.call())
	return b

func _build_help() -> void:
	_help = _panel(820, 600)
	var l := Label.new()
	l.add_theme_font_size_override("font_size", 19)
	l.text = """DREAM IT · CONTROLS

MOVE  WASD · Space jump · Ctrl sprint · E use / sit / get out
ZERO-G  press the red BUILD button: W flies where you look, Space up, Shift down
TOOLS  1-9 or mouse wheel to switch · take more tools from the workbench

BEAM GRABBER  hold LMB to grab · wheel = distance · hold R + mouse = rotate
              T = straighten to 45° · RMB = fling · F = anchor in place
HAMMER        hold LMB to hold a nail on a part, tap RMB 3× to drive it through
DRILL         hold LMB to sink a screw through into the part behind
TORCH         hold LMB where two metal parts touch to weld (also heats metal)
SAW           hold LMB on wood/plastic/foam stock to cut it where you aim
CROWBAR       hold LMB to pry a part off (removes its fasteners)
PAINT GUN     LMB paint · Ctrl+LMB paint the whole build · RMB next color
WRENCH        LMB power 100→25% · RMB reverse direction

ORDER PARTS at the terminal on the workbench (aim + click). They drop from the pipe.
CUTTERS: drop stock in the hopper, choose shape + length, CUT.
FORGE: hold metal in the fire till it glows, then smack it on the anvil to bend it.
TEST: green TEST button. In a seat: W/S throttle, A/D steer, Space brake/climb,
      Shift descend, arrows pitch/roll, F rockets, H horn, L lights, G back to garage.
F5 save garage · F9 load garage"""
	_help.add_child(l)

func _build_pause() -> void:
	_pause = _panel(480, 520)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 10)
	_pause.add_child(v)
	var t := Label.new()
	t.text = "DREAM IT"
	t.add_theme_font_size_override("font_size", 44)
	t.add_theme_color_override("font_color", CYAN)
	t.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	v.add_child(t)
	v.add_child(_button("Resume", close_menus))
	v.add_child(_button("Controls", func():
		_pause.visible = false
		_help.visible = true))
	v.add_child(_button("Save garage (F5)", func(): Game.main.save_garage()))
	v.add_child(_button("Load garage (F9)", func(): Game.main.load_garage()))
	v.add_child(_button("Back to garage", func():
		close_menus()
		Game.main.return_to_garage()))
	var sl := Label.new()
	sl.text = "Mouse sensitivity"
	v.add_child(sl)
	var s := HSlider.new()
	s.min_value = 0.0006
	s.max_value = 0.006
	s.step = 0.0001
	s.value = Game.mouse_sensitivity
	s.value_changed.connect(func(x): Game.mouse_sensitivity = x)
	v.add_child(s)
	var vl := Label.new()
	vl.text = "Volume"
	v.add_child(vl)
	var vs := HSlider.new()
	vs.min_value = 0.0
	vs.max_value = 1.0
	vs.step = 0.05
	vs.value = 1.0
	vs.value_changed.connect(func(x): AudioServer.set_bus_volume_db(0, linear_to_db(maxf(x, 0.001))))
	v.add_child(vs)
	v.add_child(_button("Quit", func():
		Game.main.save_garage()
		get_tree().quit(), Color(1, 0.5, 0.4)))

func _build_test() -> void:
	_test = _panel(620, 470)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 12)
	_test.add_child(v)
	var t := Label.new()
	t.text = "TEST YOUR BUILD"
	t.add_theme_font_size_override("font_size", 36)
	t.add_theme_color_override("font_color", Color(0.4, 1.0, 0.5))
	t.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	v.add_child(t)
	var s := Label.new()
	s.text = "Every build of 2+ parts comes with you. Pick a spot:"
	s.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	v.add_child(s)
	v.add_child(_button("🏁  Race Track  (cars, karts, monster trucks)", func(): _go("track"), Color(1, 0.45, 0.35)))
	v.add_child(_button("✈  Runway  (planes, helicopters, rockets)", func(): _go("runway"), Color(0.4, 0.8, 1.0)))
	v.add_child(_button("⚓  Beach  (boats, rafts, seaplanes)", func(): _go("beach"), Color(0.4, 1.0, 0.85)))
	v.add_child(_button("🏜  Open Desert  (anything)", func(): _go("desert"), Color(1, 0.85, 0.4)))
	v.add_child(_button("Cancel", close_menus, Color(0.7, 0.7, 0.7)))

func _go(dest: String) -> void:
	close_menus()
	Game.main.test_trip(dest)

func _build_title() -> void:
	_title = Control.new()
	_title.set_anchors_preset(Control.PRESET_FULL_RECT)
	_title.mouse_filter = Control.MOUSE_FILTER_IGNORE
	root.add_child(_title)
	var bg := ColorRect.new()
	bg.color = Color(0.02, 0.05, 0.1, 0.85)
	bg.set_anchors_preset(Control.PRESET_FULL_RECT)
	bg.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_title.add_child(bg)
	var t := Label.new()
	t.text = "DREAM IT"
	t.add_theme_font_size_override("font_size", 120)
	t.add_theme_color_override("font_color", CYAN)
	t.add_theme_constant_override("outline_size", 16)
	t.add_theme_color_override("font_outline_color", Color(0.02, 0.15, 0.3))
	t.set_anchors_preset(Control.PRESET_CENTER)
	t.position = Vector2(-500, -150)
	t.size = Vector2(1000, 160)
	t.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_title.add_child(t)
	var s := Label.new()
	s.text = "Order parts at the terminal · hit the red BUILD button for zero-g · build anything · TEST it"
	s.add_theme_font_size_override("font_size", 22)
	s.add_theme_color_override("font_color", Color(1, 0.85, 0.45))
	s.set_anchors_preset(Control.PRESET_CENTER)
	s.position = Vector2(-600, 20)
	s.size = Vector2(1200, 40)
	s.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_title.add_child(s)
	var tw := create_tween()
	tw.tween_interval(2.4)
	tw.tween_property(_title, "modulate:a", 0.0, 1.2)
	tw.tween_callback(_title.hide)

# ------------------------------------------------------------------ menus

func menu_open() -> bool:
	return _pause.visible or _help.visible or _test.visible

func _set_menu_mode(on: bool) -> void:
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE if on else Input.MOUSE_MODE_CAPTURED
	if Game.player:
		Game.player.input_locked = on
		if on:
			Game.player.tools.cancel()

func open_test_menu() -> void:
	if Game.area != "garage":
		return
	_test.visible = true
	_set_menu_mode(true)

func close_menus() -> void:
	_pause.visible = false
	_help.visible = false
	_test.visible = false
	_set_menu_mode(false)

func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("pause"):
		if menu_open():
			close_menus()
		else:
			_pause.visible = true
			_set_menu_mode(true)
		get_viewport().set_input_as_handled()
	elif event.is_action_pressed("help"):
		if _help.visible:
			close_menus()
		else:
			_help.visible = true
			_set_menu_mode(true)
		get_viewport().set_input_as_handled()
	elif event.is_action_pressed("save_build"):
		Game.main.save_garage()
	elif event.is_action_pressed("load_build"):
		Game.main.load_garage()
	elif event is InputEventMouseButton and event.pressed and not menu_open() and Input.mouse_mode != Input.MOUSE_MODE_CAPTURED:
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED

func fade(to: float, time: float, color := Color.WHITE) -> void:
	_fade.color = Color(color.r, color.g, color.b, _fade.color.a)
	var tw := create_tween()
	tw.tween_property(_fade, "color:a", to, time)
	await tw.finished

# ------------------------------------------------------------------ notifications

func _on_note(text: String, color: Color) -> void:
	var p := PanelContainer.new()
	var s := StyleBoxFlat.new()
	s.bg_color = Color(0.02, 0.05, 0.1, 0.78)
	s.border_color = Color(color, 0.8)
	s.border_width_left = 4
	s.set_corner_radius_all(6)
	s.content_margin_left = 12
	s.content_margin_right = 12
	s.content_margin_top = 6
	s.content_margin_bottom = 6
	p.add_theme_stylebox_override("panel", s)
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var l := Label.new()
	l.text = text
	l.add_theme_font_size_override("font_size", 17)
	l.add_theme_color_override("font_color", color)
	l.autowrap_mode = TextServer.AUTOWRAP_WORD
	l.custom_minimum_size = Vector2(470, 0)
	p.add_child(l)
	_notes.add_child(p)
	while _notes.get_child_count() > 5:
		_notes.get_child(0).free()
	var tw := p.create_tween()
	tw.tween_interval(4.5)
	tw.tween_property(p, "modulate:a", 0.0, 0.8)
	tw.tween_callback(p.queue_free)
	Sfx.play("notify", null, -16.0)

# ------------------------------------------------------------------ per-frame

func _process(_delta: float) -> void:
	var pl = Game.player
	if pl == null:
		return
	var t: Dictionary = pl.target
	_progress = pl.tools.progress()
	_cross_hot = t.get("inter") != null or (t.get("part") != null and t.get("dist", 99.0) < 4.0)
	_cross.queue_redraw()
	# target + prompt
	var tt := ""
	var pr := ""
	if pl.seated == null:
		if t.get("inter"):
			pr = "[E] " + t.inter.prompt if t.inter.screen == null else "Aim + click to use the screen · wheel scrolls"
		elif t.get("part") and t.get("dist", 99.0) < 12.0:
			tt = pl.tools.target_text(t)
	_target.text = tt
	_prompt.text = pr
	# hotbar
	if pl.slots != _last_slots or pl.slot != _last_slot:
		_last_slots = pl.slots.duplicate()
		_last_slot = pl.slot
		_rebuild_hotbar(pl)
	_hint.text = "" if pl.seated else pl.tools.info(pl.current_tool()).hint
	_hotbar.visible = pl.seated == null
	# gauges
	if pl.seated and is_instance_valid(pl.seated):
		var a: Assembly = pl.seated.get_parent()
		var spd := a.linear_velocity.length() * 3.6
		var alt := a.global_position.y - (Game.DESERT_ORIGIN.y if Game.area == "desert" else 0.0)
		_gauges.text = "SPEED  %d km/h\nALT  %.1f m\nTHROTTLE  %s\nE get out · G garage · H horn · L lights" % [spd, alt, _bar(a.controls.throttle)]
	else:
		_gauges.text = ""

func _bar(v: float) -> String:
	var n := int(round(absf(v) * 10.0))
	return ("▮".repeat(n) + "▯".repeat(10 - n)) + (" R" if v < 0.0 else "")

func _rebuild_hotbar(pl) -> void:
	for c in _hotbar.get_children():
		c.queue_free()
	for i in pl.slots.size():
		var id: String = pl.slots[i]
		var p := PanelContainer.new()
		var s := StyleBoxFlat.new()
		var sel: bool = i == pl.slot
		s.bg_color = Color(0.03, 0.08, 0.14, 0.85 if sel else 0.6)
		s.border_color = CYAN if sel else Color(1, 1, 1, 0.25)
		s.set_border_width_all(3 if sel else 1)
		s.set_corner_radius_all(6)
		s.content_margin_left = 10
		s.content_margin_right = 10
		s.content_margin_top = 6
		s.content_margin_bottom = 6
		p.add_theme_stylebox_override("panel", s)
		p.mouse_filter = Control.MOUSE_FILTER_IGNORE
		var l := Label.new()
		l.text = "%d  %s" % [i + 1, pl.tools.info(id).name]
		l.add_theme_font_size_override("font_size", 16)
		l.add_theme_color_override("font_color", Color.WHITE if sel else Color(1, 1, 1, 0.6))
		p.add_child(l)
		_hotbar.add_child(p)

func _draw_cross() -> void:
	var c := Color(1, 1, 1, 0.9)
	if _cross_hot:
		_cross.draw_arc(Vector2.ZERO, 11.0, 0, TAU, 24, Color(CYAN, 0.9), 2.0)
	_cross.draw_circle(Vector2.ZERO, 2.5, c)
	if _progress >= 0.0:
		_cross.draw_arc(Vector2.ZERO, 20.0, 0, TAU, 32, Color(0, 0, 0, 0.5), 5.0)
		_cross.draw_arc(Vector2.ZERO, 20.0, -PI * 0.5, -PI * 0.5 + TAU * _progress, 32, Color(1, 0.8, 0.3), 5.0)
