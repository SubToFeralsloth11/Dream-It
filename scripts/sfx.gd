extends Node
## Sound effects: one-shots (2D/3D, random take + pitch jitter) and attached loops.
## Files live in res://assets/sfx/<name>.wav, extra takes as <name>_2.wav, <name>_3.wav ...

const DIR := "res://assets/sfx/"
var _takes := {} # name -> Array[AudioStream]
var _last := {}
var _pool3d: Array[AudioStreamPlayer3D] = []
var _pool2d: Array[AudioStreamPlayer] = []
var master_volume := 1.0

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	var files := {}
	for f in ResourceLoader.list_directory(DIR):
		if f.ends_with(".wav") or f.ends_with(".ogg"):
			files[f] = true
	for f in files:
		var base: String = f.get_basename()
		var re := RegEx.create_from_string("^(.*)_(\\d+)$")
		var m := re.search(base)
		var key := base
		if m and _has_base(files, m.get_string(1)):
			key = m.get_string(1)
		var s = load(DIR + f)
		if s:
			if not _takes.has(key):
				_takes[key] = []
			_takes[key].append(s)
	for i in 24:
		var p := AudioStreamPlayer3D.new()
		p.unit_size = 6.0
		p.max_distance = 120.0
		p.attenuation_filter_cutoff_hz = 12000.0
		add_child(p)
		_pool3d.append(p)
	for i in 8:
		var p := AudioStreamPlayer.new()
		add_child(p)
		_pool2d.append(p)

func _has_base(files: Dictionary, base: String) -> bool:
	return files.has(base + ".wav") or files.has(base + ".ogg") or files.has(base + "_1.wav")

func has(name: String) -> bool:
	return _takes.has(name)

func stream(name: String) -> AudioStream:
	var arr: Array = _takes.get(name, [])
	if arr.is_empty():
		return null
	var i := randi() % arr.size()
	if arr.size() > 1 and i == _last.get(name, -1):
		i = (i + 1) % arr.size()
	_last[name] = i
	return arr[i]

func play(name: String, pos = null, volume_db := 0.0, pitch := 1.0, jitter := 0.06) -> void:
	var s := stream(name)
	if s == null:
		return
	var pitch_final := pitch * randf_range(1.0 - jitter, 1.0 + jitter)
	if pos == null:
		for p in _pool2d:
			if not p.playing:
				p.stream = s
				p.volume_db = volume_db + linear_to_db(master_volume)
				p.pitch_scale = pitch_final
				p.play()
				return
		return
	var best: AudioStreamPlayer3D = null
	for p in _pool3d:
		if not p.playing:
			best = p
			break
	if best == null:
		best = _pool3d[randi() % _pool3d.size()]
	best.stream = s
	best.global_position = pos
	best.volume_db = volume_db + linear_to_db(master_volume)
	best.pitch_scale = pitch_final
	best.play()

## A looping sound attached to `parent`. Caller controls playing/volume/pitch.
func loop(name: String, parent: Node3D, volume_db := 0.0) -> AudioStreamPlayer3D:
	var p := AudioStreamPlayer3D.new()
	var s := stream(name)
	if s is AudioStreamWAV:
		s = s.duplicate()
		if s.loop_mode == AudioStreamWAV.LOOP_DISABLED:
			s.loop_mode = AudioStreamWAV.LOOP_FORWARD
			s.loop_begin = 0
			s.loop_end = int(s.get_length() * s.mix_rate)
	p.stream = s
	p.volume_db = volume_db
	p.unit_size = 8.0
	p.max_distance = 150.0
	parent.add_child(p)
	return p
