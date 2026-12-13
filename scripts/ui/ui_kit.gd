class_name UIKit
extends RefCounted
## Shared UI look: Chakra Petch fonts, chamfered (cut-corner) panels and buttons that match the
## faceted 3D art, drawn keycaps / mouse glyphs for control hints, and small symbol icons.

const CYAN := Color("58dcff")
const AMBER := Color("ffc94a")
const RED := Color("ff5a4a")
const GREEN := Color("5cf08a")
const INK := Color("060d16")
const PANEL := Color(0.03, 0.07, 0.12, 0.92)
const TEXT := Color("e8f2ff")
const DIM := Color(0.75, 0.84, 0.95, 0.7)

static var _fonts := {}
static var _theme: Theme

static func font(weight := "Medium") -> FontFile:
	if not _fonts.has(weight):
		var f: FontFile = load("res://assets/fonts/ChakraPetch-%s.ttf" % weight)
		_fonts[weight] = f
	return _fonts[weight]

## Chamfered box: corner_detail 1 turns rounded corners into straight 45° cuts.
static func box(bg: Color, border := Color(0, 0, 0, 0), cut := 10, bw := 2, pad := Vector4(14, 8, 14, 8)) -> StyleBoxFlat:
	var s := StyleBoxFlat.new()
	s.bg_color = bg
	s.border_color = border
	s.set_border_width_all(bw if border.a > 0.0 else 0)
	s.set_corner_radius_all(cut)
	s.corner_detail = 1
	s.anti_aliasing = true
	s.content_margin_left = pad.x
	s.content_margin_top = pad.y
	s.content_margin_right = pad.z
	s.content_margin_bottom = pad.w
	return s

## Cut only two opposite corners (top-left + bottom-right): the signature Dream It panel shape.
static func slant(bg: Color, border := Color(0, 0, 0, 0), cut := 14, bw := 2) -> StyleBoxFlat:
	var s := box(bg, border, 0, bw)
	s.corner_radius_top_left = cut
	s.corner_radius_bottom_right = cut
	return s

static func theme() -> Theme:
	if _theme:
		return _theme
	var t := Theme.new()
	t.default_font = font("Medium")
	t.default_font_size = 19
	t.set_color("font_color", "Label", TEXT)
	# buttons
	t.set_stylebox("normal", "Button", slant(Color(CYAN, 0.08), Color(CYAN, 0.45)))
	t.set_stylebox("hover", "Button", slant(Color(CYAN, 0.22), CYAN, 14, 2))
	t.set_stylebox("pressed", "Button", slant(Color(CYAN, 0.4), Color.WHITE, 14, 2))
	t.set_stylebox("disabled", "Button", slant(Color(1, 1, 1, 0.03), Color(1, 1, 1, 0.12)))
	t.set_stylebox("focus", "Button", StyleBoxEmpty.new())
	t.set_font("font", "Button", font("SemiBold"))
	t.set_font_size("font_size", "Button", 22)
	t.set_color("font_color", "Button", TEXT)
	t.set_color("font_hover_color", "Button", Color.WHITE)
	t.set_color("font_pressed_color", "Button", INK)
	t.set_color("font_disabled_color", "Button", Color(1, 1, 1, 0.3))
	t.set_constant("h_separation", "Button", 12)
	# panels
	t.set_stylebox("panel", "PanelContainer", slant(PANEL, Color(CYAN, 0.6), 18, 2))
	t.set_stylebox("panel", "Panel", slant(PANEL, Color(CYAN, 0.6), 18, 2))
	# sliders
	var track := box(Color(1, 1, 1, 0.12), Color(0, 0, 0, 0), 3, 0, Vector4(0, 3, 0, 3))
	var fill := box(CYAN, Color(0, 0, 0, 0), 3, 0, Vector4(0, 3, 0, 3))
	t.set_stylebox("slider", "HSlider", track)
	t.set_stylebox("grabber_area", "HSlider", fill)
	t.set_stylebox("grabber_area_highlight", "HSlider", fill)
	t.set_icon("grabber", "HSlider", _diamond_tex(Color.WHITE))
	t.set_icon("grabber_highlight", "HSlider", _diamond_tex(AMBER))
	# check buttons
	t.set_font("font", "CheckButton", font("Medium"))
	t.set_color("font_color", "CheckButton", TEXT)
	# scrollbars
	t.set_stylebox("scroll", "VScrollBar", box(Color(1, 1, 1, 0.06), Color(0, 0, 0, 0), 3, 0, Vector4(4, 0, 4, 0)))
	t.set_stylebox("grabber", "VScrollBar", box(Color(CYAN, 0.5), Color(0, 0, 0, 0), 3, 0, Vector4(4, 0, 4, 0)))
	t.set_stylebox("grabber_highlight", "VScrollBar", box(CYAN, Color(0, 0, 0, 0), 3, 0, Vector4(4, 0, 4, 0)))
	_theme = t
	return t

static func _diamond_tex(c: Color) -> Texture2D:
	var img := Image.create(22, 22, false, Image.FORMAT_RGBA8)
	for y in 22:
		for x in 22:
			var d := absf(x - 10.5) + absf(y - 10.5)
			if d < 9.5:
				img.set_pixel(x, y, c if d < 7.5 else c.darkened(0.4))
	return ImageTexture.create_from_image(img)

static func label(text: String, size := 19, color := TEXT, weight := "Medium") -> Label:
	var l := Label.new()
	l.text = text
	l.add_theme_font_override("font", font(weight))
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", color)
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return l

static func shadowed(l: Label, outline := 6) -> Label:
	l.add_theme_color_override("font_outline_color", Color(0, 0.03, 0.08, 0.85))
	l.add_theme_constant_override("outline_size", outline)
	return l

## Anchor `c` to a point of its parent (0..1 each axis) and give it an exact rect around it.
static func pin(c: Control, anchor: Vector2, offset: Vector2, size: Vector2) -> Control:
	c.anchor_left = anchor.x
	c.anchor_right = anchor.x
	c.anchor_top = anchor.y
	c.anchor_bottom = anchor.y
	c.offset_left = offset.x
	c.offset_top = offset.y
	c.offset_right = offset.x + size.x
	c.offset_bottom = offset.y + size.y
	return c

static func fill(c: Control) -> Control:
	c.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	return c

# ------------------------------------------------------------------ glyphs

## A drawn keyboard key (or mouse button when text is LMB / RMB / MMB / WHEEL).
static func keycap(text: String, size := 30) -> Control:
	var k := Glyph.new()
	k.kind = text
	k.custom_minimum_size = Vector2(maxf(size, 14 + text.length() * size * 0.36) if not text in ["LMB", "RMB", "WHEEL", "MOUSE"] else size * 0.78, size)
	k.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return k

## Row of [key] label pairs: [["LMB", "grab"], ["R", "rotate"]].
static func hint_row(pairs: Array, size := 26, text_size := 17) -> HBoxContainer:
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 6)
	h.mouse_filter = Control.MOUSE_FILTER_IGNORE
	for i in pairs.size():
		var keys: Array = pairs[i][0] if pairs[i][0] is Array else [pairs[i][0]]
		for k in keys:
			h.add_child(keycap(k, size))
		var l := shadowed(label(pairs[i][1], text_size, TEXT), 4)
		h.add_child(l)
		if i < pairs.size() - 1:
			var sp := Control.new()
			sp.custom_minimum_size = Vector2(10, 0)
			h.add_child(sp)
	return h

class Glyph extends Control:
	var kind := ""
	func _draw() -> void:
		var r := Rect2(Vector2.ZERO, size)
		if kind in ["LMB", "RMB", "MMB", "WHEEL", "MOUSE"]:
			_mouse(r)
			return
		var cut := 5.0
		var pts := PackedVector2Array([Vector2(cut, 0), Vector2(r.size.x, 0), Vector2(r.size.x, r.size.y - cut),
			Vector2(r.size.x - cut, r.size.y), Vector2(0, r.size.y), Vector2(0, cut)])
		draw_colored_polygon(pts, Color(0.92, 0.96, 1.0, 0.95))
		var lip := PackedVector2Array([Vector2(0, r.size.y - 4), Vector2(r.size.x, r.size.y - 4), Vector2(r.size.x - cut, r.size.y), Vector2(0, r.size.y)])
		draw_colored_polygon(lip, Color(0.55, 0.66, 0.78))
		var f := UIKit.font("Bold")
		var fs := int(r.size.y * 0.52)
		var tw := f.get_string_size(kind, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x
		draw_string(f, Vector2((r.size.x - tw) * 0.5, r.size.y * 0.68), kind, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, UIKit.INK)
	func _mouse(r: Rect2) -> void:
		var w := r.size.x
		var h := r.size.y
		var body := PackedVector2Array()
		for i in 16:
			var a := PI + PI * i / 15.0
			body.append(Vector2(w * 0.5 + cos(a) * w * 0.5, h * 0.42 + sin(a) * h * 0.42))
		body.append(Vector2(w, h * 0.78))
		body.append(Vector2(w * 0.75, h))
		body.append(Vector2(w * 0.25, h))
		body.append(Vector2(0, h * 0.78))
		draw_colored_polygon(body, Color(0.92, 0.96, 1.0, 0.95))
		var hi := UIKit.AMBER
		if kind == "LMB":
			draw_colored_polygon(PackedVector2Array([Vector2(1, h * 0.42), Vector2(1, h * 0.3), Vector2(w * 0.15, h * 0.1), Vector2(w * 0.47, 1), Vector2(w * 0.47, h * 0.42)]), hi)
		elif kind == "RMB":
			draw_colored_polygon(PackedVector2Array([Vector2(w - 1, h * 0.42), Vector2(w - 1, h * 0.3), Vector2(w * 0.85, h * 0.1), Vector2(w * 0.53, 1), Vector2(w * 0.53, h * 0.42)]), hi)
		draw_line(Vector2(w * 0.5, 2), Vector2(w * 0.5, h * 0.42), UIKit.INK, 1.5)
		draw_line(Vector2(2, h * 0.42), Vector2(w - 2, h * 0.42), UIKit.INK, 1.5)
		if kind == "WHEEL" or kind == "MMB":
			draw_rect(Rect2(w * 0.4, h * 0.12, w * 0.2, h * 0.24), hi)

## Spinning hex-nut + spark emblem (loading screens, title).
class Emblem extends Control:
	var spin := 0.0
	var speed := 1.2
	func _process(delta: float) -> void:
		spin += delta * speed
		queue_redraw()
	func _draw() -> void:
		var c := size * 0.5
		var r: float = minf(size.x, size.y) * 0.46
		var outer := PackedVector2Array()
		var inner := PackedVector2Array()
		for i in 6:
			var a := spin + TAU * i / 6.0
			outer.append(c + Vector2(cos(a), sin(a)) * r)
			inner.append(c + Vector2(cos(a), sin(a)) * r * 0.8)
		draw_colored_polygon(outer, UIKit.CYAN)
		draw_colored_polygon(inner, Color("2b3644"))
		for i in 6:
			var a := spin + TAU * i / 6.0
			var b := spin + TAU * (i + 1) / 6.0
			var shade := 0.7 + 0.3 * sin(a * 2.0 + 1.0)
			draw_colored_polygon(PackedVector2Array([c, c + Vector2(cos(a), sin(a)) * r * 0.8, c + Vector2(cos(b), sin(b)) * r * 0.8]), Color("7d8894").darkened(1.0 - shade))
		var star := PackedVector2Array()
		for i in 8:
			var a := -spin * 1.6 + TAU * i / 8.0
			var rr := r * (0.55 if i % 2 == 0 else 0.14)
			star.append(c + Vector2(cos(a), sin(a)) * rr)
		draw_colored_polygon(star, UIKit.AMBER)

## Low-poly triangle backdrop that slowly shimmers (menus + loading screens).
class PolyBackdrop extends Control:
	var t := 0.0
	var tint := Color("0b1a2c")
	var _pts := []
	func _ready() -> void:
		mouse_filter = Control.MOUSE_FILTER_IGNORE
		var rng := RandomNumberGenerator.new()
		rng.seed = 11
		for y in 9:
			for x in 15:
				_pts.append(Vector2(x / 14.0 + rng.randf_range(-0.025, 0.025) * float(x > 0 and x < 14), y / 8.0 + rng.randf_range(-0.04, 0.04) * float(y > 0 and y < 8)))
	func _process(delta: float) -> void:
		t += delta
		queue_redraw()
	func _draw() -> void:
		var s := size
		for y in 8:
			for x in 14:
				var a: Vector2 = _pts[y * 15 + x] * s
				var b: Vector2 = _pts[y * 15 + x + 1] * s
				var c: Vector2 = _pts[(y + 1) * 15 + x] * s
				var d: Vector2 = _pts[(y + 1) * 15 + x + 1] * s
				var k1 := 0.85 + 0.15 * sin(t * 0.7 + x * 0.9 + y * 1.3)
				var k2 := 0.85 + 0.15 * sin(t * 0.6 + x * 1.1 - y * 0.8 + 2.0)
				var g := 1.0 - float(y) / 10.0
				draw_colored_polygon(PackedVector2Array([a, b, d]), Color(tint.r * k1 * g + 0.01, tint.g * k1 * g + 0.02, tint.b * k1 * g + 0.04))
				draw_colored_polygon(PackedVector2Array([a, d, c]), Color(tint.r * k2 * g, tint.g * k2 * g + 0.01, tint.b * k2 * g + 0.03))
