extends CanvasLayer
## In-game overlay: crosshair + hold-progress ring, target card (part icon, mass, heat), key prompts,
## icon hotbar, keycap tool hints, mode badge, zero-g banner, notifications, vehicle gauges.

const C := UIKit.CYAN

var root: Control
var _cross: Control
var _target_card: PanelContainer
var _target_icon: TextureRect
var _target_name: Label
var _target_info: Label
var _prompt: HBoxContainer
var _prompt_label: Label
var _hotbar: HBoxContainer
var _slot_name: Label
var _hints: VBoxContainer
var _hint_tool := ""
var _notes: VBoxContainer
var _badge: PanelContainer
var _badge_title: Label
var _badge_sub: Label
var _banner: Control
var _gauges: Control
var _drive_hints: Control
var _fps: Label
var _progress := -1.0
var _cross_hot := false
var _last_slots := []
var _last_slot := -1
var _icons := {}

func _ready() -> void:
	Game.hud = self
	layer = 10
	root = Control.new()
	UIKit.fill(root)
	root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	root.theme = UIKit.theme()
	add_child(root)
	# crosshair
	_cross = Control.new()
	UIKit.pin(_cross, Vector2(0.5, 0.5), Vector2.ZERO, Vector2.ZERO)
	_cross.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_cross.draw.connect(_draw_cross)
	root.add_child(_cross)
	# target card under the crosshair
	_target_card = PanelContainer.new()
	_target_card.add_theme_stylebox_override("panel", UIKit.slant(Color(0.02, 0.05, 0.09, 0.72), Color(C, 0.35), 10, 1))
	_target_card.mouse_filter = Control.MOUSE_FILTER_IGNORE
	UIKit.pin(_target_card, Vector2(0.5, 0.5), Vector2(-210, 46), Vector2(420, 0))
	var th := HBoxContainer.new()
	th.add_theme_constant_override("separation", 10)
	_target_card.add_child(th)
	_target_icon = TextureRect.new()
	_target_icon.custom_minimum_size = Vector2(92, 46)
	_target_icon.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_target_icon.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	th.add_child(_target_icon)
	var tv := VBoxContainer.new()
	tv.add_theme_constant_override("separation", 0)
	th.add_child(tv)
	_target_name = UIKit.label("", 19, Color.WHITE, "SemiBold")
	tv.add_child(_target_name)
	_target_info = UIKit.label("", 15, UIKit.DIM)
	tv.add_child(_target_info)
	root.add_child(_target_card)
	_target_card.visible = false
	# use prompt
	_prompt = HBoxContainer.new()
	_prompt.alignment = BoxContainer.ALIGNMENT_CENTER
	_prompt.add_theme_constant_override("separation", 8)
	UIKit.pin(_prompt, Vector2(0.5, 0.5), Vector2(-300, 40), Vector2(600, 34))
	_prompt.add_child(UIKit.keycap("E", 30))
	_prompt_label = UIKit.shadowed(UIKit.label("", 21, UIKit.AMBER, "SemiBold"))
	_prompt.add_child(_prompt_label)
	root.add_child(_prompt)
	_prompt.visible = false
	# hotbar
	_slot_name = UIKit.shadowed(UIKit.label("", 20, Color.WHITE, "SemiBold"))
	_slot_name.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	UIKit.pin(_slot_name, Vector2(0.5, 1.0), Vector2(-300, -132), Vector2(600, 28))
	root.add_child(_slot_name)
	_hotbar = HBoxContainer.new()
	_hotbar.alignment = BoxContainer.ALIGNMENT_CENTER
	_hotbar.add_theme_constant_override("separation", 8)
	_hotbar.mouse_filter = Control.MOUSE_FILTER_IGNORE
	UIKit.pin(_hotbar, Vector2(0.5, 1.0), Vector2(-450, -100), Vector2(900, 84))
	root.add_child(_hotbar)
	# tool hints (bottom left)
	_hints = VBoxContainer.new()
	_hints.add_theme_constant_override("separation", 6)
	_hints.alignment = BoxContainer.ALIGNMENT_END
	UIKit.pin(_hints, Vector2(0, 1), Vector2(26, -260), Vector2(420, 236))
	_hints.mouse_filter = Control.MOUSE_FILTER_IGNORE
	root.add_child(_hints)
	# mode badge (top left)
	_badge = PanelContainer.new()
	_badge.add_theme_stylebox_override("panel", UIKit.slant(Color(0.02, 0.05, 0.09, 0.75), Color(C, 0.5), 12, 2))
	_badge.mouse_filter = Control.MOUSE_FILTER_IGNORE
	UIKit.pin(_badge, Vector2(0, 0), Vector2(22, 20), Vector2(0, 0))
	var bv := VBoxContainer.new()
	bv.add_theme_constant_override("separation", -2)
	_badge.add_child(bv)
	_badge_title = UIKit.label("GARAGE", 22, Color.WHITE, "Bold")
	_badge_sub = UIKit.label("GRAVITY ON", 15, UIKit.DIM, "SemiBold")
	bv.add_child(_badge_title)
	bv.add_child(_badge_sub)
	root.add_child(_badge)
	var keys := UIKit.hint_row([["F1", "controls"], ["ESC", "menu"]], 22, 14)
	keys.modulate = Color(1, 1, 1, 0.6)
	UIKit.pin(keys, Vector2(0, 0), Vector2(26, 92), Vector2(300, 24))
	root.add_child(keys)
	_fps = UIKit.label("", 13, UIKit.DIM)
	UIKit.pin(_fps, Vector2(1, 1), Vector2(-90, -24), Vector2(80, 20))
	_fps.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	root.add_child(_fps)
	# notifications (top right)
	_notes = VBoxContainer.new()
	_notes.add_theme_constant_override("separation", 6)
	UIKit.pin(_notes, Vector2(1, 0), Vector2(-500, 20), Vector2(480, 400))
	_notes.mouse_filter = Control.MOUSE_FILTER_IGNORE
	root.add_child(_notes)
	# zero-g banner
	_banner = Control.new()
	_banner.mouse_filter = Control.MOUSE_FILTER_IGNORE
	UIKit.pin(_banner, Vector2(0.5, 0.0), Vector2(-500, 110), Vector2(1000, 140))
	root.add_child(_banner)
	_banner.visible = false
	# vehicle gauges
	_gauges = Gauges.new()
	UIKit.pin(_gauges, Vector2(1, 1), Vector2(-330, -300), Vector2(300, 270))
	root.add_child(_gauges)
	_drive_hints = VBoxContainer.new()
	_drive_hints.add_theme_constant_override("separation", 6)
	UIKit.pin(_drive_hints, Vector2(0, 1), Vector2(26, -230), Vector2(520, 210))
	root.add_child(_drive_hints)
	_gauges.visible = false
	_drive_hints.visible = false
	# workshop jobs (under the badge)
	_jobs = VBoxContainer.new()
	_jobs.add_theme_constant_override("separation", 3)
	_jobs.mouse_filter = Control.MOUSE_FILTER_IGNORE
	UIKit.pin(_jobs, Vector2(0, 0), Vector2(24, 126), Vector2(420, 300))
	root.add_child(_jobs)
	Game.job_done.connect(_on_job_done)
	refresh_jobs()
	Game.notified.connect(_on_note)
	Game.build_mode_changed.connect(_on_build_mode)
	Game.area_changed.connect(func(_a): _update_badge())
	_update_badge()

var _jobs: VBoxContainer
var _jobs_all := false

## Compact list: header with progress, then the next three open jobs (J shows them all).
func refresh_jobs() -> void:
	if _jobs == null:
		return
	for c in _jobs.get_children():
		c.queue_free()
	var done := Game.jobs_done.size()
	var total := Game.JOBS.size()
	var head := HBoxContainer.new()
	head.add_theme_constant_override("separation", 8)
	head.add_child(UIKit.shadowed(UIKit.label("WORKSHOP JOBS", 16, UIKit.AMBER, "Bold"), 4))
	head.add_child(UIKit.shadowed(UIKit.label("%d / %d" % [done, total], 16, Color.WHITE, "Bold"), 4))
	head.add_child(UIKit.keycap("J", 20))
	_jobs.add_child(head)
	var shown := 0
	for j in Game.JOBS:
		var is_done: bool = Game.jobs_done.has(j[0])
		if not _jobs_all and (is_done or shown >= 3):
			continue
		shown += 1
		var row := HBoxContainer.new()
		row.add_theme_constant_override("separation", 8)
		var ic := NoteIcon.new()
		ic.sev = "ok" if is_done else "info"
		ic.col = UIKit.GREEN if is_done else Color(1, 1, 1, 0.35)
		ic.custom_minimum_size = Vector2(16, 16)
		ic.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		row.add_child(ic)
		row.add_child(UIKit.shadowed(UIKit.label(j[1], 16, UIKit.DIM if is_done else UIKit.TEXT), 4))
		_jobs.add_child(row)
	if done == total:
		_jobs.add_child(UIKit.shadowed(UIKit.label("All jobs done: Master Builder!", 16, UIKit.GREEN, "Bold"), 4))

func _on_job_done(id: String) -> void:
	refresh_jobs()
	if _banner.visible:
		await get_tree().create_timer(2.6).timeout
	var all_done: bool = Game.jobs_done.size() == Game.JOBS.size()
	banner("MASTER BUILDER!" if all_done else "JOB DONE", Game.job_text(id) + ("  ·  every workshop job complete" if all_done else ""), UIKit.GREEN if all_done else UIKit.AMBER)
	Sfx.play("machine_done", null, -4.0)
	if Game.area == "garage" and Game.main and Game.main.garage:
		Game.main.garage.logo_fx("flare")

func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("jobs") and visible:
		_jobs_all = not _jobs_all
		refresh_jobs()

func _icon(path: String) -> Texture2D:
	if not _icons.has(path):
		_icons[path] = load(path) if ResourceLoader.exists(path) else null
	return _icons[path]

# ------------------------------------------------------------------ badge + banner

func _update_badge() -> void:
	if Game.area == "desert":
		_badge_title.text = "TEST SITE"
		_badge_sub.text = (Game.main.test_dest_name() if Game.main else "DESERT") + "  ·  G returns"
		_badge.add_theme_stylebox_override("panel", UIKit.slant(Color(0.08, 0.05, 0.02, 0.75), Color(UIKit.AMBER, 0.6), 12, 2))
	elif Game.build_mode:
		_badge_title.text = "ZERO-G BUILD"
		_badge_sub.text = "W fly · SPACE up · SHIFT down"
		_badge.add_theme_stylebox_override("panel", UIKit.slant(Color(0.02, 0.08, 0.16, 0.8), C, 12, 2))
	else:
		_badge_title.text = "GARAGE"
		_badge_sub.text = "GRAVITY ON"
		_badge.add_theme_stylebox_override("panel", UIKit.slant(Color(0.02, 0.05, 0.09, 0.75), Color(C, 0.4), 12, 2))

func _on_build_mode(on: bool) -> void:
	_update_badge()
	if on:
		banner("◆  ZERO-G ENGAGED  ◆", "Everything in the garage floats. Swim where you look.", C)
	else:
		banner("◆  GRAVITY RESTORED  ◆", "Heads up: everything is falling.", UIKit.AMBER)

## Big centre-top announcement that pops in, holds, and fades.
func banner(title: String, sub: String, col: Color) -> void:
	for c in _banner.get_children():
		c.queue_free()
	var p := PanelContainer.new()
	p.add_theme_stylebox_override("panel", UIKit.slant(Color(0.01, 0.04, 0.1, 0.82), col, 22, 3))
	UIKit.fill(p)
	_banner.add_child(p)
	var v := VBoxContainer.new()
	v.alignment = BoxContainer.ALIGNMENT_CENTER
	p.add_child(v)
	var t := UIKit.shadowed(UIKit.label(title, 52, col, "Bold"), 10)
	t.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	v.add_child(t)
	var s := UIKit.label(sub, 20, Color.WHITE)
	s.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	v.add_child(s)
	_banner.visible = true
	_banner.modulate = Color(1, 1, 1, 0)
	_banner.scale = Vector2(1.15, 1.15)
	_banner.pivot_offset = Vector2(500, 70)
	var tw := create_tween().set_parallel(true).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tw.tween_property(_banner, "modulate:a", 1.0, 0.25)
	tw.tween_property(_banner, "scale", Vector2.ONE, 0.4)
	tw.chain().tween_interval(1.8)
	tw.chain().tween_property(_banner, "modulate:a", 0.0, 0.6)
	tw.chain().tween_callback(func(): _banner.visible = false)

# ------------------------------------------------------------------ notifications

## Severity from colour: red = error (edge flash + shake), amber/orange = warning, green = success.
static func _severity(c: Color) -> String:
	if c.r > 0.85 and c.g < 0.62:
		return "error"
	if c.r > 0.85 and c.b < 0.6:
		return "warn"
	if c.g > 0.85 and c.r < 0.75:
		return "ok"
	return "info"

func _on_note(text: String, color: Color) -> void:
	var sev := _severity(color)
	var p := PanelContainer.new()
	p.add_theme_stylebox_override("panel", UIKit.slant(Color(0.02, 0.05, 0.09, 0.84), Color(color, 0.7), 10, 1))
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 10)
	p.add_child(h)
	var ic := NoteIcon.new()
	ic.sev = sev
	ic.col = color
	ic.custom_minimum_size = Vector2(26, 26)
	ic.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	h.add_child(ic)
	if sev == "error":
		_flash_edges(UIKit.RED)
		Sfx.play("error", null, -10.0)
		var tw0 := p.create_tween()
		for i in 4:
			tw0.tween_property(p, "position:x", 8.0 if i % 2 == 0 else -8.0, 0.04)
		tw0.tween_property(p, "position:x", 0.0, 0.04)
	var l := UIKit.label(text, 17, color.lerp(Color.WHITE, 0.35))
	l.autowrap_mode = TextServer.AUTOWRAP_WORD
	l.custom_minimum_size = Vector2(430, 0)
	h.add_child(l)
	_notes.add_child(p)
	while _notes.get_child_count() > 5:
		_notes.get_child(0).free()
	p.modulate = Color(1, 1, 1, 0)
	var tw := p.create_tween()
	tw.tween_property(p, "modulate:a", 1.0, 0.15)
	tw.tween_interval(4.8)
	tw.tween_property(p, "modulate:a", 0.0, 0.7)
	tw.tween_callback(p.queue_free)
	if sev != "error":
		Sfx.play("notify", null, -18.0)

var _edge: TextureRect

func _flash_edges(c: Color) -> void:
	if _edge == null:
		var g := Gradient.new()
		g.set_color(0, Color(1, 1, 1, 0))
		g.set_color(1, Color(1, 1, 1, 1))
		g.set_offset(0, 0.55)
		var gt := GradientTexture2D.new()
		gt.gradient = g
		gt.fill = GradientTexture2D.FILL_RADIAL
		gt.fill_from = Vector2(0.5, 0.5)
		gt.fill_to = Vector2(1.05, 1.05)
		gt.width = 256
		gt.height = 256
		_edge = TextureRect.new()
		_edge.texture = gt
		_edge.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		_edge.stretch_mode = TextureRect.STRETCH_SCALE
		_edge.mouse_filter = Control.MOUSE_FILTER_IGNORE
		UIKit.fill(_edge)
		root.add_child(_edge)
		root.move_child(_edge, 0)
	_edge.modulate = Color(c.r, c.g, c.b, 0.55)
	var tw := _edge.create_tween()
	tw.tween_property(_edge, "modulate:a", 0.0, 0.6)

## Little diamond badge with a symbol for each notification severity.
class NoteIcon extends Control:
	var sev := "info"
	var col := Color.WHITE
	func _draw() -> void:
		var c := size * 0.5
		var r := minf(size.x, size.y) * 0.5
		draw_colored_polygon(PackedVector2Array([c + Vector2(0, -r), c + Vector2(r, 0), c + Vector2(0, r), c + Vector2(-r, 0)]), col)
		var ink := UIKit.INK
		match sev:
			"ok":
				draw_polyline(PackedVector2Array([c + Vector2(-r * 0.4, 0), c + Vector2(-r * 0.1, r * 0.3), c + Vector2(r * 0.42, -r * 0.3)]), ink, 2.5)
			"error":
				draw_line(c + Vector2(-r * 0.3, -r * 0.3), c + Vector2(r * 0.3, r * 0.3), ink, 2.5)
				draw_line(c + Vector2(r * 0.3, -r * 0.3), c + Vector2(-r * 0.3, r * 0.3), ink, 2.5)
			"warn":
				draw_line(c + Vector2(0, -r * 0.45), c + Vector2(0, r * 0.12), ink, 2.5)
				draw_circle(c + Vector2(0, r * 0.35), 1.8, ink)
			_:
				draw_circle(c, r * 0.22, ink)

# ------------------------------------------------------------------ per frame

func _process(_delta: float) -> void:
	var pl = Game.player
	if pl == null or not visible:
		return
	_fps.text = "%d FPS" % Engine.get_frames_per_second()
	var t: Dictionary = pl.target
	_progress = pl.tools.progress()
	var seated: bool = pl.seated != null
	_cross_hot = t.get("inter") != null or (t.get("part") != null and t.get("dist", 99.0) < 4.0)
	_cross.visible = not seated
	_cross.queue_redraw()
	# prompt / target card
	var inter = t.get("inter")
	if not is_instance_valid(inter):
		inter = null
	_prompt.visible = inter != null and not seated and inter.screen == null
	if inter:
		if inter.screen:
			_prompt.get_child(0).kind = "LMB"
			_prompt_label.text = "Use the screen  ·  wheel scrolls"
		else:
			_prompt.get_child(0).kind = "E"
			_prompt_label.text = inter.prompt
		_prompt.get_child(0).queue_redraw()
	var pv = t.get("part")
	var p: Part = pv if is_instance_valid(pv) else null
	_target_card.visible = p != null and inter == null and not seated and t.get("dist", 99.0) < 12.0
	if _target_card.visible:
		_target_icon.texture = _icon("res://assets/icons/%s.png" % p.id)
		_target_name.text = p.display_name()
		var info: String = pl.tools.target_text(t)
		var parts := info.split("  ·  ", false, 1)
		_target_info.text = parts[1] if parts.size() > 1 else ""
	# hotbar + hints
	if pl.slots != _last_slots or pl.slot != _last_slot:
		_last_slots = pl.slots.duplicate()
		_last_slot = pl.slot
		_rebuild_hotbar(pl)
	_hotbar.visible = not seated
	_slot_name.visible = not seated
	_hints.visible = not seated
	var tool_id: String = pl.current_tool()
	if tool_id != _hint_tool:
		_hint_tool = tool_id
		for c in _hints.get_children():
			c.queue_free()
		for pair in pl.tools.info(tool_id).get("keys", []):
			_hints.add_child(UIKit.hint_row([pair], 26, 17))
	# driving
	_gauges.visible = seated
	_drive_hints.visible = seated
	if seated and is_instance_valid(pl.seated):
		var a: Assembly = pl.seated.get_parent()
		_gauges.speed = a.linear_velocity.length() * 3.6
		_gauges.alt = a.global_position.y - (Game.DESERT_ORIGIN.y if Game.area == "desert" else 0.0)
		_gauges.throttle = a.controls.throttle
		_gauges.boost = a.controls.boost
		_gauges.queue_redraw()
		if _drive_hints.get_child_count() == 0:
			_build_drive_hints(a)
	elif _drive_hints.get_child_count() > 0:
		for c in _drive_hints.get_children():
			c.queue_free()

func _build_drive_hints(a: Assembly) -> void:
	var rows := [[[["W", "S"], "throttle"], [["A", "D"], "steer"]]]
	if a.has_fn("rotor") or a.has_fn("hover"):
		rows.append([["SPACE", "climb"], ["SHIFT", "descend"]])
	elif a.has_fn("wheel"):
		rows.append([["SPACE", "brake"]])
	if a.has_fn("flap") or a.has_fn("wing"):
		rows.append([[["↑", "↓"], "pitch"], [["←", "→"], "roll"]])
	if a.has_fn("rocket"):
		rows.append([["F", "rocket boost"]])
	rows.append([["H", "horn"], ["L", "lights"], ["E", "get out"]])
	for r in rows:
		_drive_hints.add_child(UIKit.hint_row(r, 26, 17))

func _rebuild_hotbar(pl) -> void:
	for c in _hotbar.get_children():
		c.queue_free()
	for i in pl.slots.size():
		var id: String = pl.slots[i]
		var sel: bool = i == pl.slot
		var p := PanelContainer.new()
		p.custom_minimum_size = Vector2(84, 84)
		p.add_theme_stylebox_override("panel", UIKit.slant(Color(0.02, 0.06, 0.12, 0.86 if sel else 0.6), C if sel else Color(1, 1, 1, 0.22), 12, 3 if sel else 1))
		p.mouse_filter = Control.MOUSE_FILTER_IGNORE
		var ic := TextureRect.new()
		ic.texture = _icon("res://assets/icons/tool_%s.png" % id)
		ic.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		ic.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		ic.modulate = Color.WHITE if sel else Color(1, 1, 1, 0.6)
		p.add_child(ic)
		var n := UIKit.shadowed(UIKit.label(str(i + 1), 16, UIKit.AMBER if sel else UIKit.DIM, "Bold"), 4)
		n.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
		n.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
		p.add_child(n)
		_hotbar.add_child(p)
		if sel:
			p.pivot_offset = Vector2(42, 42)
			p.scale = Vector2(1.12, 1.12)
			create_tween().tween_property(p, "scale", Vector2.ONE, 0.18)
	_slot_name.text = pl.tools.info(pl.current_tool()).name.to_upper()

func _draw_cross() -> void:
	var col := Color(C, 0.95) if _cross_hot else Color(1, 1, 1, 0.85)
	var gap := 7.0 if _cross_hot else 5.0
	var ln := 7.0
	for d in [Vector2.RIGHT, Vector2.LEFT, Vector2.UP, Vector2.DOWN]:
		_cross.draw_line(d * gap, d * (gap + ln), Color(0, 0, 0, 0.5), 4.0)
		_cross.draw_line(d * gap, d * (gap + ln), col, 2.0)
	_cross.draw_circle(Vector2.ZERO, 2.0, col)
	if _cross_hot:
		var pts := PackedVector2Array()
		for i in 7:
			var a := TAU * i / 6.0 + PI / 6.0
			pts.append(Vector2(cos(a), sin(a)) * 19.0)
		_cross.draw_polyline(pts, Color(C, 0.6), 1.5)
	if _progress >= 0.0:
		_cross.draw_arc(Vector2.ZERO, 26.0, 0, TAU, 40, Color(0, 0, 0, 0.55), 6.0)
		_cross.draw_arc(Vector2.ZERO, 26.0, -PI * 0.5, -PI * 0.5 + TAU * _progress, 40, UIKit.AMBER, 4.0)

## Speedometer dial + altitude + throttle bar.
class Gauges extends Control:
	var speed := 0.0
	var alt := 0.0
	var throttle := 0.0
	var boost := 0.0
	func _draw() -> void:
		var c := Vector2(size.x * 0.5, size.y * 0.52)
		var r := 108.0
		var a0 := deg_to_rad(150.0)
		var a1 := deg_to_rad(390.0)
		var bg := PackedVector2Array()
		for i in 7:
			var a := TAU * i / 6.0
			bg.append(c + Vector2(cos(a), sin(a)) * (r + 22.0))
		draw_colored_polygon(bg, Color(0.02, 0.05, 0.1, 0.78))
		draw_polyline(bg, Color(UIKit.CYAN, 0.5), 2.0)
		draw_arc(c, r, a0, a1, 48, Color(1, 1, 1, 0.12), 10.0)
		var k := clampf(speed / 220.0, 0.0, 1.0)
		draw_arc(c, r, a0, lerpf(a0, a1, k), 48, UIKit.CYAN if k < 0.75 else UIKit.AMBER, 10.0)
		for i in 12:
			var a := lerpf(a0, a1, i / 11.0)
			draw_line(c + Vector2(cos(a), sin(a)) * (r - 16), c + Vector2(cos(a), sin(a)) * (r - 6), Color(1, 1, 1, 0.5), 2.0)
		var na := lerpf(a0, a1, k)
		draw_line(c, c + Vector2(cos(na), sin(na)) * (r - 12), UIKit.RED, 3.0)
		draw_circle(c, 6.0, Color.WHITE)
		var f := UIKit.font("Bold")
		var s := "%d" % int(speed)
		var w := f.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, 44).x
		draw_string(f, c + Vector2(-w * 0.5, 58), s, HORIZONTAL_ALIGNMENT_LEFT, -1, 44, Color.WHITE)
		draw_string(UIKit.font("SemiBold"), c + Vector2(-20, 80), "KM/H", HORIZONTAL_ALIGNMENT_LEFT, -1, 16, UIKit.DIM)
		draw_string(UIKit.font("SemiBold"), c + Vector2(-58, -36), "ALT %.0f m" % alt, HORIZONTAL_ALIGNMENT_LEFT, -1, 18, UIKit.AMBER)
		# throttle bar
		var bx := Rect2(size.x - 22, c.y - 90, 14, 180)
		draw_rect(bx, Color(1, 1, 1, 0.12))
		var tv := clampf(absf(throttle), 0.0, 1.0)
		draw_rect(Rect2(bx.position.x, bx.end.y - bx.size.y * tv, bx.size.x, bx.size.y * tv), UIKit.GREEN if throttle >= 0.0 else UIKit.RED)
		if boost > 0.0:
			draw_string(f, Vector2(c.x - 40, c.y + 108), "BOOST!", HORIZONTAL_ALIGNMENT_LEFT, -1, 24, UIKit.AMBER)
