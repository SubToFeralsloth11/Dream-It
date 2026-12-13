extends Node3D
## The order terminal on the workbench: a real in-world touch screen (SubViewport UI on the monitor).
## Aim at it and click; parts are free and get shot out of the ceiling delivery pipe.

const VP := Vector2i(1280, 788)
const CYAN := Color(0.35, 0.85, 1.0)

var pipe: Node3D
var vp: SubViewport
var inter: Interactable
var screen_w := 0.78
var screen_h := 0.48
var _pressed := false
var _last := Vector2(-1, -1)
var _cursor: Control
var _cat := "Wood"
var _grid: GridContainer
var _scroll: ScrollContainer
var _status: Label
var _detail: Label
var _cat_buttons := {}
var _hover_id := ""

func _ready() -> void:
	var m := Look.model("terminal_monitor")
	add_child(m)
	Look.add_static_collision(m, Game.LAYER_WORLD, true)
	var g: Node3D = m.find_child("screen", true, false)
	var center := Vector3(0, 0.45, 0.1)
	var front := 0.1
	if g:
		var box := Look.aabb_of(m, g)
		center = box.get_center()
		screen_w = box.size.x
		screen_h = box.size.y
		front = box.end.z
	vp = SubViewport.new()
	vp.size = VP
	vp.disable_3d = true
	vp.transparent_bg = false
	vp.gui_embed_subwindows = true
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(vp)
	_build_ui()
	var quad := MeshInstance3D.new()
	var qm := QuadMesh.new()
	qm.size = Vector2(screen_w, screen_h)
	quad.mesh = qm
	var mat := StandardMaterial3D.new()
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.albedo_texture = vp.get_texture()
	mat.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	quad.material_override = mat
	quad.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	quad.position = Vector3(center.x, center.y, front + 0.003)
	add_child(quad)
	var glow := OmniLight3D.new()
	glow.light_color = CYAN
	glow.light_energy = 0.6
	glow.omni_range = 2.2
	glow.position = Vector3(center.x, center.y, front + 0.4)
	add_child(glow)
	inter = Interactable.make(self, Vector3(screen_w, screen_h, 0.02), Vector3(center.x, center.y, front + 0.01), "Order parts", Callable())
	inter.screen = self
	add_to_group("screens")

# ------------------------------------------------------------------ UI

func _style(bg: Color, border := Color(0, 0, 0, 0), radius := 8, bw := 2) -> StyleBoxFlat:
	var s := StyleBoxFlat.new()
	s.bg_color = bg
	s.border_color = border
	s.set_border_width_all(bw if border.a > 0.0 else 0)
	s.set_corner_radius_all(radius)
	s.corner_detail = 1
	s.content_margin_left = 10
	s.content_margin_right = 10
	s.content_margin_top = 6
	s.content_margin_bottom = 6
	return s

func _build_ui() -> void:
	var root := Panel.new()
	root.size = Vector2(VP)
	var bg := StyleBoxFlat.new()
	bg.bg_color = Color(0.03, 0.07, 0.12)
	root.add_theme_stylebox_override("panel", bg)
	vp.add_child(root)
	var th := Theme.new()
	th.default_font_size = 24
	root.theme = th
	# header
	if ResourceLoader.exists("res://assets/ui/logo.png"):
		var logo := TextureRect.new()
		logo.texture = load("res://assets/ui/logo.png")
		logo.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		logo.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT
		logo.position = Vector2(20, 12)
		logo.size = Vector2(300, 79)
		root.add_child(logo)
	var title := Label.new()
	title.text = "PARTS DISPENSER"
	title.add_theme_font_override("font", UIKit.font("Bold"))
	title.add_theme_font_size_override("font_size", 40)
	title.add_theme_color_override("font_color", CYAN)
	title.position = Vector2(340, 12)
	root.add_child(title)
	var free := Label.new()
	free.text = "ALL PARTS FREE  ·  CLICK TO ORDER  ·  DELIVERED BY PIPE"
	free.add_theme_font_size_override("font_size", 20)
	free.add_theme_color_override("font_color", Color(1, 0.8, 0.35))
	free.position = Vector2(342, 60)
	root.add_child(free)
	var line := ColorRect.new()
	line.color = Color(CYAN, 0.5)
	line.position = Vector2(24, 96)
	line.size = Vector2(VP.x - 48, 3)
	root.add_child(line)
	# categories
	var cats := VBoxContainer.new()
	cats.position = Vector2(24, 112)
	cats.size = Vector2(250, 580)
	cats.add_theme_constant_override("separation", 8)
	root.add_child(cats)
	for c in Catalog.CATS:
		var b := Button.new()
		b.text = "  " + c + "  (%d)" % Catalog.ids_in(c).size()
		b.alignment = HORIZONTAL_ALIGNMENT_LEFT
		b.custom_minimum_size = Vector2(250, 62)
		b.add_theme_font_size_override("font_size", 24)
		var col: Color = Catalog.CAT_COLORS[c]
		b.add_theme_stylebox_override("normal", _style(Color(col, 0.12), Color(col, 0.5)))
		b.add_theme_stylebox_override("hover", _style(Color(col, 0.3), col))
		b.add_theme_stylebox_override("pressed", _style(Color(col, 0.45), col))
		b.add_theme_stylebox_override("focus", StyleBoxEmpty.new())
		b.add_theme_color_override("font_color", col.lightened(0.3))
		b.add_theme_color_override("font_hover_color", Color.WHITE)
		b.pressed.connect(_show_cat.bind(c))
		cats.add_child(b)
		_cat_buttons[c] = b
	# item grid
	_scroll = ScrollContainer.new()
	_scroll.position = Vector2(292, 112)
	_scroll.size = Vector2(VP.x - 316, 560)
	_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	root.add_child(_scroll)
	_grid = GridContainer.new()
	_grid.columns = 3
	_grid.add_theme_constant_override("h_separation", 12)
	_grid.add_theme_constant_override("v_separation", 12)
	_scroll.add_child(_grid)
	# footer
	var foot := ColorRect.new()
	foot.color = Color(0.06, 0.12, 0.2)
	foot.position = Vector2(0, VP.y - 104)
	foot.size = Vector2(VP.x, 104)
	root.add_child(foot)
	_detail = Label.new()
	_detail.position = Vector2(292, VP.y - 98)
	_detail.size = Vector2(VP.x - 320, 50)
	_detail.add_theme_font_size_override("font_size", 21)
	_detail.add_theme_color_override("font_color", Color(0.8, 0.9, 1.0))
	_detail.autowrap_mode = TextServer.AUTOWRAP_WORD
	root.add_child(_detail)
	_status = Label.new()
	_status.position = Vector2(28, VP.y - 50)
	_status.add_theme_font_size_override("font_size", 24)
	_status.add_theme_color_override("font_color", Color(0.5, 1.0, 0.6))
	_status.text = "PIPE READY"
	root.add_child(_status)
	# cursor
	_cursor = Control.new()
	_cursor.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var arrow := Polygon2D.new()
	arrow.polygon = PackedVector2Array([Vector2(0, 0), Vector2(0, 30), Vector2(8, 23), Vector2(14, 36), Vector2(19, 34), Vector2(13, 21), Vector2(23, 21)])
	arrow.color = Color.WHITE
	var outline := Line2D.new()
	outline.points = arrow.polygon
	outline.closed = true
	outline.width = 2.0
	outline.default_color = Color.BLACK
	_cursor.add_child(arrow)
	_cursor.add_child(outline)
	_cursor.visible = false
	root.add_child(_cursor)
	_show_cat("Wood")

func _show_cat(c: String) -> void:
	_cat = c
	for k in _cat_buttons:
		_cat_buttons[k].modulate = Color.WHITE if k == c else Color(0.75, 0.75, 0.75)
	for ch in _grid.get_children():
		ch.queue_free()
	var col: Color = Catalog.CAT_COLORS[c]
	for id in Catalog.ids_in(c):
		var d: Dictionary = Catalog.ITEMS[id]
		var b := Button.new()
		b.custom_minimum_size = Vector2(304, 172)
		b.add_theme_stylebox_override("normal", _style(Color(0.08, 0.14, 0.22), Color(col, 0.35)))
		b.add_theme_stylebox_override("hover", _style(Color(0.12, 0.22, 0.32), col, 8, 3))
		b.add_theme_stylebox_override("pressed", _style(Color(col, 0.4), Color.WHITE, 8, 3))
		b.add_theme_stylebox_override("focus", StyleBoxEmpty.new())
		var icon_path := "res://assets/icons/%s.png" % id
		if ResourceLoader.exists(icon_path):
			var tr := TextureRect.new()
			tr.texture = load(icon_path)
			tr.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
			tr.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
			tr.position = Vector2(8, 8)
			tr.size = Vector2(288, 118)
			tr.mouse_filter = Control.MOUSE_FILTER_IGNORE
			b.add_child(tr)
		else:
			var sw := ColorRect.new()
			sw.color = Color(col, 0.25)
			sw.position = Vector2(8, 8)
			sw.size = Vector2(288, 118)
			sw.mouse_filter = Control.MOUSE_FILTER_IGNORE
			b.add_child(sw)
		var nl := Label.new()
		nl.text = d.name
		nl.position = Vector2(12, 130)
		nl.add_theme_font_size_override("font_size", 23)
		nl.add_theme_color_override("font_color", Color.WHITE)
		nl.mouse_filter = Control.MOUSE_FILTER_IGNORE
		b.add_child(nl)
		var tag := Label.new()
		tag.text = _tag(id)
		tag.position = Vector2(200, 134)
		tag.size = Vector2(92, 30)
		tag.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		tag.add_theme_font_size_override("font_size", 16)
		tag.add_theme_color_override("font_color", col)
		tag.mouse_filter = Control.MOUSE_FILTER_IGNORE
		b.add_child(tag)
		b.pressed.connect(_order.bind(id))
		b.mouse_entered.connect(func(): _detail.text = "%s: %s" % [d.name, d.desc])
		_grid.add_child(b)
	_scroll.scroll_vertical = 0
	_detail.text = "%s · %d parts. Point and click a part to order it." % [c, Catalog.ids_in(c).size()]
	Sfx.play("click", null, -10.0)

func _tag(id: String) -> String:
	var d: Dictionary = Catalog.ITEMS[id]
	if d.has("fn"):
		return d.fn.to_upper().replace("_", " ")
	if d.get("bend", false):
		return "BENDABLE"
	if d.get("cut", false):
		return "CUTTABLE"
	return Catalog.mat_class(d).to_upper()

func _order(id: String) -> void:
	if pipe == null:
		return
	pipe.order(id)
	Game.event("order")
	Sfx.play("terminal_order", global_position, -4.0)
	_status.text = "ORDERED: %s  ·  queue %d" % [Catalog.ITEMS[id].name, pipe.queue_size()]

func _process(_delta: float) -> void:
	if pipe and _status:
		if pipe.queue_size() == 0 and not pipe.busy():
			_status.text = "PIPE READY  ·  look up at the pipe above the blue pad!"
		elif pipe.busy():
			_status.text = "DISPATCHING: %s  ·  %d more in queue" % [pipe.current_name(), pipe.queue_size()]

# ------------------------------------------------------------------ pointer forwarding (player aims at the screen)

func local_to_pixels(local: Vector3) -> Vector2:
	var u := local.x / screen_w + 0.5
	var v := 0.5 - local.y / screen_h
	return Vector2(u * VP.x, v * VP.y)

func pointer(pos: Vector2, pressed: bool) -> void:
	_cursor.visible = true
	_cursor.position = pos
	if pos.distance_to(_last) > 0.5:
		var mm := InputEventMouseMotion.new()
		mm.position = pos
		mm.global_position = pos
		mm.relative = pos - _last if _last.x >= 0.0 else Vector2.ZERO
		mm.button_mask = MOUSE_BUTTON_MASK_LEFT if pressed else 0
		vp.push_input(mm)
		_last = pos
	if pressed != _pressed:
		_pressed = pressed
		var mb := InputEventMouseButton.new()
		mb.button_index = MOUSE_BUTTON_LEFT
		mb.pressed = pressed
		mb.position = pos
		mb.global_position = pos
		vp.push_input(mb)
		if pressed:
			Sfx.play("click", global_position, -6.0)

func wheel(d: int) -> void:
	_scroll.scroll_vertical += d * 120

func pointer_exit() -> void:
	if _pressed:
		pointer(_last, false)
	_cursor.visible = false
	_last = Vector2(-1, -1)
