class_name Interactable
extends StaticBody3D
## Something the player can aim at and press E (or click) on: buttons, bench tools, screens, seats.
## `screen` is set for in-world touch screens; the player then forwards pointer input to it.

signal used(player: Node)

var prompt := "Use"
var screen: Node = null

func _init() -> void:
	collision_layer = Game.LAYER_INTERACT
	collision_mask = 0

static func make(parent: Node3D, size: Vector3, pos: Vector3, text: String, cb: Callable) -> Interactable:
	var it := Interactable.new()
	it.prompt = text
	var cs := CollisionShape3D.new()
	var bs := BoxShape3D.new()
	bs.size = size
	cs.shape = bs
	it.add_child(cs)
	parent.add_child(it)
	it.position = pos
	if cb.is_valid():
		it.used.connect(cb)
	return it

func use(player: Node) -> void:
	used.emit(player)
