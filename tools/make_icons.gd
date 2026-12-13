extends Node
## Renders a thumbnail of every catalog part to res://assets/icons/<id>.png (used by the order
## terminal and the dev site). Needs a real renderer (not --headless). Quits when done.
## Run: ~/.agents/bin/heavy 240 godot --path . res://tools/make_icons.tscn

const SIZE := Vector2i(576, 236)

func _ready() -> void:
	var vp := SubViewport.new()
	vp.size = SIZE
	vp.own_world_3d = true
	vp.transparent_bg = true
	vp.msaa_3d = Viewport.MSAA_4X
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(vp)
	var env := Environment.new()
	env.background_mode = Environment.BG_CLEAR_COLOR
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.75, 0.8, 0.9)
	env.ambient_light_energy = 0.7
	env.tonemap_mode = Environment.TONE_MAPPER_AGX
	var we := WorldEnvironment.new()
	we.environment = env
	vp.add_child(we)
	var key := DirectionalLight3D.new()
	key.rotation_degrees = Vector3(-40, -35, 0)
	key.light_energy = 1.6
	vp.add_child(key)
	var rim := DirectionalLight3D.new()
	rim.rotation_degrees = Vector3(-20, 150, 0)
	rim.light_energy = 0.7
	rim.light_color = Color(0.6, 0.8, 1.0)
	vp.add_child(rim)
	var cam := Camera3D.new()
	cam.fov = 30.0
	vp.add_child(cam)
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://assets/icons"))
	for id in Catalog.ITEMS:
		var p := Part.new().setup(id)
		p.build()
		vp.add_child(p)
		var box := p.local_aabb
		p.rotation_degrees = Vector3(0, -32, 0)
		var r := box.size.length() * 0.5
		var c := p.transform * box.get_center()
		var dir := Vector3(0.0, 0.42, 1.0).normalized()
		var dist := r / tan(deg_to_rad(cam.fov * 0.5)) * 0.95
		cam.look_at_from_position(c + dir * dist, c, Vector3.UP)
		cam.near = dist * 0.05
		cam.far = dist * 4.0
		for i in 3:
			await RenderingServer.frame_post_draw
		var img := vp.get_texture().get_image()
		img.save_png(ProjectSettings.globalize_path("res://assets/icons/%s.png" % id))
		p.queue_free()
		await get_tree().process_frame
	print("ICONS_DONE %d" % Catalog.ITEMS.size())
	get_tree().quit()
