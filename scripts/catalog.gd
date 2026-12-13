class_name Catalog
extends RefCounted
## Every orderable part. Stock pieces are generated meshes (length along local X so saws and
## benders work on them); everything else is a modelz glb in assets/models/<model>.glb.

const CATS := ["Wood", "Metal", "Materials", "Propulsion", "Wheels", "Aero & Water", "Controls", "Decor"]
const CAT_COLORS := {
	"Wood": Color("d8a25a"), "Metal": Color("9fb2c4"), "Materials": Color("8fd1c0"), "Propulsion": Color("ff7a45"),
	"Wheels": Color("c9c9c9"), "Aero & Water": Color("63b4ff"), "Controls": Color("ffd24a"), "Decor": Color("e486c4"),
}

const ITEMS := {
	# ------------------------------------------------------------------ WOOD
	"plank": {"name": "Pine Plank", "cat": "Wood", "shape": "box", "size": Vector3(1.2, 0.04, 0.2), "mat": "pine", "cut": true, "desc": "The bread and butter of building. Nail it, screw it, saw it."},
	"plank_long": {"name": "Long Plank", "cat": "Wood", "shape": "box", "size": Vector3(2.4, 0.04, 0.2), "mat": "pine", "cut": true, "desc": "Twice the plank. Great for decks, hulls and floors."},
	"oak_beam": {"name": "Oak Beam", "cat": "Wood", "shape": "box", "size": Vector3(1.6, 0.1, 0.1), "mat": "oak", "cut": true, "desc": "Strong square beam for frames and chassis rails."},
	"batten": {"name": "Batten", "cat": "Wood", "shape": "box", "size": Vector3(1.2, 0.04, 0.04), "mat": "pine", "cut": true, "desc": "Thin square stick for light frames and wing ribs."},
	"plywood": {"name": "Plywood Sheet", "cat": "Wood", "shape": "box", "size": Vector3(1.2, 0.02, 1.2), "mat": "plywood", "cut": true, "desc": "Big flat sheet. Floors, walls, roofs, car bodies."},
	"balsa": {"name": "Balsa Sheet", "cat": "Wood", "shape": "box", "size": Vector3(1.0, 0.015, 0.6), "mat": "balsa", "cut": true, "desc": "Feather-light wood for aircraft skins."},
	"dowel": {"name": "Dowel Rod", "cat": "Wood", "shape": "cyl", "size": Vector3(1.0, 0.05, 0.05), "mat": "oak", "cut": true, "desc": "Round wooden rod. Axles, railings, masts."},
	"log": {"name": "Log", "cat": "Wood", "shape": "cyl", "size": Vector3(1.6, 0.32, 0.32), "mat": "bark", "cut": true, "sides": 9, "desc": "A whole log. Rafts, cabins, rolling fun."},
	"wood_block": {"name": "Wood Block", "cat": "Wood", "shape": "box", "size": Vector3(0.3, 0.3, 0.3), "mat": "oak", "cut": true, "desc": "Chunky cube for blocks, weights and supports."},
	"wood_wedge": {"name": "Wood Wedge", "cat": "Wood", "shape": "wedge", "size": Vector3(0.3, 0.3, 0.4), "mat": "pine", "desc": "Ramps, chocks and angled joints."},
	"wood_disc": {"name": "Wood Disc", "cat": "Wood", "shape": "disc", "size": Vector3(0.6, 0.04, 0.6), "mat": "plywood", "desc": "Round plywood disc. Tabletops, portholes, cogs."},
	"stunt_ramp": {"name": "Stunt Ramp", "cat": "Wood", "shape": "wedge", "size": Vector3(1.6, 0.6, 2.4), "mat": "plywood", "desc": "Big plywood kicker ramp. Send it."},
	"crate": {"name": "Wooden Crate", "cat": "Wood", "shape": "model", "model": "crate", "mat": "pine", "mass": 12.0, "desc": "Sturdy slatted crate. Storage or cargo."},
	# ------------------------------------------------------------------ METAL
	"steel_sheet": {"name": "Steel Sheet", "cat": "Metal", "shape": "box", "size": Vector3(1.0, 0.006, 1.0), "mat": "steel", "bend": true, "desc": "Heavy, tough plate. Weld it, bend it hot."},
	"alu_sheet": {"name": "Aluminium Sheet", "cat": "Metal", "shape": "box", "size": Vector3(1.2, 0.006, 0.8), "mat": "aluminium", "bend": true, "desc": "Light metal skin for planes and boats."},
	"steel_bar": {"name": "Flat Bar", "cat": "Metal", "shape": "box", "size": Vector3(1.0, 0.012, 0.06), "mat": "steel", "bend": true, "desc": "Flat steel strip. Heat it and bend brackets and hoops."},
	"steel_rod": {"name": "Steel Rod", "cat": "Metal", "shape": "cyl", "size": Vector3(1.2, 0.028, 0.028), "mat": "steel", "bend": true, "sides": 8, "desc": "Round bar. Axles, roll cages, hooks."},
	"square_tube": {"name": "Square Tube", "cat": "Metal", "shape": "tube", "size": Vector3(1.5, 0.06, 0.06), "mat": "steel", "bend": true, "desc": "Hollow box section. The go-to chassis rail."},
	"i_beam": {"name": "I-Beam", "cat": "Metal", "shape": "ibeam", "size": Vector3(2.0, 0.16, 0.1), "mat": "iron", "desc": "Structural girder for serious frames."},
	"steel_plate": {"name": "Armor Plate", "cat": "Metal", "shape": "box", "size": Vector3(0.5, 0.03, 0.5), "mat": "steel", "desc": "Thick plate. Ballast, armor, bases."},
	"copper_pipe": {"name": "Copper Pipe", "cat": "Metal", "shape": "cyl", "size": Vector3(1.0, 0.04, 0.04), "mat": "copper", "bend": true, "sides": 8, "desc": "Shiny pipe. Bend it into rails and exhausts."},
	"corrugated": {"name": "Corrugated Sheet", "cat": "Metal", "shape": "corrugated", "size": Vector3(1.2, 0.04, 0.8), "mat": "aluminium", "desc": "Wavy roofing. Sheds, hangars, armor."},
	"angle_iron": {"name": "Angle Iron", "cat": "Metal", "shape": "angle", "size": Vector3(1.2, 0.05, 0.05), "mat": "steel", "bend": true, "desc": "L-section. Corners, brackets, frames."},
	"l_bracket": {"name": "L Bracket", "cat": "Metal", "shape": "model", "model": "l_bracket", "mat": "steel", "mass": 0.4, "desc": "Bolt-on corner bracket."},
	"gear": {"name": "Big Gear", "cat": "Metal", "shape": "model", "model": "gear", "mat": "steel", "mass": 9.0, "fn": "spinner", "desc": "Spins when you drive. Pure machinery vibes."},
	"barrel": {"name": "Oil Drum", "cat": "Metal", "shape": "model", "model": "barrel", "mat": "steel", "mass": 18.0, "fill": 0.9, "desc": "Empty steel drum. It floats!"},
	# ------------------------------------------------------------------ MATERIALS
	"glass_pane": {"name": "Glass Pane", "cat": "Materials", "shape": "box", "size": Vector3(1.0, 0.012, 1.0), "mat": "glass", "desc": "Windows, windshields, canopies."},
	"rubber_mat": {"name": "Rubber Mat", "cat": "Materials", "shape": "box", "size": Vector3(1.0, 0.02, 0.6), "mat": "rubber", "cut": true, "bounce": 0.6, "desc": "Grippy, bouncy mat. Bumpers and treads."},
	"plastic_panel": {"name": "Plastic Panel", "cat": "Materials", "shape": "box", "size": Vector3(1.0, 0.01, 1.0), "mat": "plastic", "cut": true, "desc": "Light panel that takes paint beautifully."},
	"foam_block": {"name": "Foam Block", "cat": "Materials", "shape": "box", "size": Vector3(0.5, 0.5, 0.5), "mat": "foam", "cut": true, "desc": "Almost weightless. Insane flotation."},
	"concrete_block": {"name": "Concrete Block", "cat": "Materials", "shape": "box", "size": Vector3(0.4, 0.2, 0.2), "mat": "concrete", "desc": "Heavy ballast. Lower that center of mass."},
	"lead_weight": {"name": "Lead Weight", "cat": "Materials", "shape": "box", "size": Vector3(0.2, 0.08, 0.1), "mat": "lead", "desc": "Tiny but very heavy. Balance your build."},
	"canvas": {"name": "Canvas Sheet", "cat": "Materials", "shape": "box", "size": Vector3(1.5, 0.01, 1.5), "mat": "canvas", "cut": true, "desc": "Tough cloth. Sails, roofs, tents."},
	# ------------------------------------------------------------------ PROPULSION
	"thruster": {"name": "Ion Thruster", "cat": "Propulsion", "shape": "model", "model": "thruster_small", "mat": "steel", "mass": 14.0, "fn": "thruster", "power": 1600.0, "desc": "Pushes forward when you hold W. Points where the nose points."},
	"jet_engine": {"name": "Jet Engine", "cat": "Propulsion", "shape": "model", "model": "jet_engine", "mat": "aluminium", "mass": 60.0, "fn": "jet", "power": 7000.0, "desc": "Turbofan. Huge thrust on W. Needs wings to be useful!"},
	"rocket": {"name": "Rocket Booster", "cat": "Propulsion", "shape": "model", "model": "rocket_booster", "mat": "steel", "mass": 30.0, "fn": "rocket", "power": 16000.0, "desc": "Hold F for a massive burn. Please wear a helmet."},
	"propeller": {"name": "Propeller", "cat": "Propulsion", "shape": "model", "model": "propeller", "mat": "aluminium", "mass": 18.0, "fn": "propeller", "power": 3000.0, "desc": "Prop with motor. Pulls forward on W. Planes and fan-boats."},
	"heli_rotor": {"name": "Heli Rotor", "cat": "Propulsion", "shape": "model", "model": "heli_rotor", "mat": "steel", "mass": 45.0, "fn": "rotor", "power": 9000.0, "desc": "Lift. Space climbs, Shift sinks, A/D yaws. It holds hover."},
	"hover_fan": {"name": "Hover Fan", "cat": "Propulsion", "shape": "model", "model": "hover_fan", "mat": "plastic", "mass": 9.0, "fn": "hover", "power": 2200.0, "desc": "Ducted lift fan. Space up, Shift down, auto-hover."},
	"boat_motor": {"name": "Outboard Motor", "cat": "Propulsion", "shape": "model", "model": "boat_motor", "mat": "plastic", "mass": 25.0, "fn": "boat_motor", "power": 2600.0, "desc": "Only works with its prop in water. W go, A/D steer."},
	# ------------------------------------------------------------------ WHEELS
	"wheel_small": {"name": "Cart Wheel", "cat": "Wheels", "shape": "model", "model": "wheel_small", "mat": "rubber", "mass": 5.0, "fn": "wheel", "power": 500.0, "desc": "Small powered wheel. Carts and robots."},
	"wheel_kart": {"name": "Kart Slick", "cat": "Wheels", "shape": "model", "model": "wheel_kart", "mat": "rubber", "mass": 6.0, "fn": "wheel", "power": 800.0, "grip": 1.4, "desc": "Low, wide and grippy. Go-karts!"},
	"wheel_car": {"name": "Car Wheel", "cat": "Wheels", "shape": "model", "model": "wheel_car", "mat": "rubber", "mass": 16.0, "fn": "wheel", "power": 1500.0, "desc": "Road wheel with a hub motor. Front wheels steer."},
	"wheel_monster": {"name": "Monster Wheel", "cat": "Wheels", "shape": "model", "model": "wheel_monster", "mat": "rubber", "mass": 45.0, "fn": "wheel", "power": 3600.0, "desc": "Massive lugged tire. Crush everything."},
	# ------------------------------------------------------------------ AERO & WATER
	"wing_small": {"name": "Wing", "cat": "Aero & Water", "shape": "model", "model": "wing_small", "mat": "aluminium", "mass": 10.0, "fn": "wing", "desc": "Makes lift when moving forward. Two of these and a prop = plane."},
	"wing_large": {"name": "Big Wing", "cat": "Aero & Water", "shape": "model", "model": "wing_large", "mat": "aluminium", "mass": 22.0, "fn": "wing", "desc": "Long wing for heavy lifters."},
	"flap": {"name": "Control Flap", "cat": "Aero & Water", "shape": "model", "model": "flap", "mat": "aluminium", "mass": 3.0, "fn": "flap", "desc": "Auto-detects its job: tail = elevator (arrows), wing tip = aileron, vertical = rudder."},
	"tail_fin": {"name": "Tail Fin", "cat": "Aero & Water", "shape": "model", "model": "tail_fin", "mat": "aluminium", "mass": 4.0, "fn": "wing", "desc": "Vertical stabilizer. Keeps your plane pointing straight."},
	"pontoon": {"name": "Pontoon", "cat": "Aero & Water", "shape": "model", "model": "pontoon", "mat": "aluminium", "mass": 14.0, "fill": 0.75, "desc": "Sealed float. Seaplanes and catamarans."},
	"boat_hull": {"name": "Rowboat Hull", "cat": "Aero & Water", "shape": "model", "model": "boat_hull", "mat": "oak", "mass": 55.0, "fill": 0.55, "desc": "Ready-made hull. Bolt on a motor and go."},
	"balloon": {"name": "Balloon", "cat": "Aero & Water", "shape": "model", "model": "balloon", "mat": "plastic", "mass": 0.3, "fn": "balloon", "power": 120.0, "desc": "Pulls up with ~12 kg of lift. Stack them!"},
	# ------------------------------------------------------------------ CONTROLS
	"driver_seat": {"name": "Driver Seat", "cat": "Controls", "shape": "model", "model": "driver_seat", "mat": "rubber", "mass": 14.0, "fn": "seat", "desc": "Sit (E) to drive everything it's attached to."},
	"bench_seat": {"name": "Bench Seat", "cat": "Controls", "shape": "model", "model": "bench_seat", "mat": "rubber", "mass": 16.0, "fn": "seat", "desc": "Two-seater bench. Also a fine driver seat."},
	"steering_wheel": {"name": "Steering Wheel", "cat": "Controls", "shape": "model", "model": "steering_wheel", "mat": "rubber", "mass": 3.0, "fn": "steering", "desc": "Turns when you steer. Pure style."},
	"gyro": {"name": "Gyro Stabilizer", "cat": "Controls", "shape": "model", "model": "gyro", "mat": "steel", "mass": 12.0, "fn": "gyro", "power": 1.0, "desc": "Keeps your build upright and calm."},
	"headlight": {"name": "Headlight", "cat": "Controls", "shape": "model", "model": "headlight", "mat": "steel", "mass": 1.5, "fn": "headlight", "desc": "Toggle with L while driving."},
	"lamp": {"name": "Work Lamp", "cat": "Controls", "shape": "model", "model": "lamp", "mat": "steel", "mass": 1.0, "fn": "lamp", "desc": "Always-on caged lamp."},
	"horn": {"name": "Air Horn", "cat": "Controls", "shape": "model", "model": "horn", "mat": "steel", "mass": 2.0, "fn": "horn", "desc": "H to honk. Loud."},
	"battery": {"name": "Battery", "cat": "Controls", "shape": "model", "model": "battery", "mat": "plastic", "mass": 14.0, "desc": "Heavy box of volts. Good ballast."},
	"fuel_tank": {"name": "Jerry Can", "cat": "Controls", "shape": "model", "model": "fuel_tank", "mat": "steel", "mass": 4.0, "desc": "Fuel for the vibes."},
	# ------------------------------------------------------------------ DECOR / BUILDING
	"window_frame": {"name": "Window", "cat": "Decor", "shape": "model", "model": "window_frame", "mat": "pine", "mass": 9.0, "desc": "Framed window for houses and cabins."},
	"door": {"name": "Door", "cat": "Decor", "shape": "model", "model": "door", "mat": "pine", "mass": 18.0, "desc": "Panel door. Every house needs one."},
	"table": {"name": "Table", "cat": "Decor", "shape": "model", "model": "table", "mat": "oak", "mass": 14.0, "desc": "Furniture for your build."},
	"chair": {"name": "Chair", "cat": "Decor", "shape": "model", "model": "chair", "mat": "oak", "mass": 5.0, "desc": "Somewhere to sit and admire your work."},
	"traffic_cone": {"name": "Traffic Cone", "cat": "Decor", "shape": "model", "model": "traffic_cone", "mat": "rubber", "mass": 1.5, "desc": "Mark courses. Knock them over."},
	"flag": {"name": "Flag", "cat": "Decor", "shape": "model", "model": "flag", "mat": "steel", "mass": 2.0, "desc": "Claim your creation."},
	"bumper": {"name": "Rubber Bumper", "cat": "Decor", "shape": "model", "model": "bumper", "mat": "rubber", "mass": 6.0, "bounce": 0.7, "desc": "Bouncy bumper bar."},
	"spring": {"name": "Coil Spring", "cat": "Decor", "shape": "model", "model": "spring", "mat": "steel", "mass": 2.0, "bounce": 0.95, "desc": "Super bouncy. Boing."},
	"solar_panel": {"name": "Solar Panel", "cat": "Decor", "shape": "model", "model": "solar_panel", "mat": "aluminium", "mass": 8.0, "desc": "Roofs, satellites, eco-cars."},
	"tire": {"name": "Old Tire", "cat": "Decor", "shape": "model", "model": "tire", "mat": "rubber", "mass": 8.0, "bounce": 0.7, "desc": "Bouncy rubber ring. Fenders, swings, barriers."},
}

static func get_def(id: String) -> Dictionary:
	return ITEMS.get(id, {})

static func ids_in(cat: String) -> Array:
	var out := []
	for id in ITEMS:
		if ITEMS[id].cat == cat:
			out.append(id)
	return out

static func mat_class(def: Dictionary) -> String:
	return Look.MATS.get(def.get("mat", "plastic"), Look.MATS["plastic"]).cls
