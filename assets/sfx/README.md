# Sound effects

Built in SoundCraft by `tools/sfx/soundcraft_sfx.py` (one SoundCraft session per sound: numpy-modelled layers with SoundCraft inserts and a reverb bus for where the sound plays — garage, zero-g haze, desert or close to the player; `--offline` renders the same recipes without SoundCraft). 48 kHz 16-bit PCM, peaks at -1 dBFS, takes of a sound loudness-matched. `<name>_2.wav`, `<name>_3.wav`, … are extra takes of `<name>`; pick one at random. `loop_*` files loop seamlessly over the whole file and carry a `smpl` loop chunk.

Rebuild (SoundCraft running headless with its control server):

```sh
/Applications/SoundCraft.app/Contents/MacOS/SoundCraft --no-audio --control 47123 &
python3 tools/sfx/soundcraft_sfx.py            # or --only name ...; --report DIR for spectrograms
```

| Sound | Takes | Length (s) | Channels | Loop | What it is |
|---|---|---|---|---|---|
| `tool_switch` | 2 | 0.5 | mono |  | Swapping tools: a cloth/glove rustle and a small metal clink as the new tool comes up. |
| `pickup` | 2 | 0.45 | mono |  | Lifting a tool off the workbench: a glove grip, the tool knocking the bench top, a small rattle. |
| `jump` | 2 | 0.45 | mono |  | Pushing off: a boot scuff, a soft body knock through the legs and a quick cloth whoosh. |
| `step_concrete` | 4 | 0.3 | mono |  | Work boot on the garage slab: heel strike, toe roll, a little grit. |
| `step_sand` | 4 | 0.27–0.32 | mono |  | Boot sinking into dry desert sand: a soft crunch of grains, a muffled weight, a short slide. |
| `click` | 1 | 0.12 | mono |  | UI tick. |
| `seat` | 1 | 0.48 | mono |  | Dropping into a bucket seat: a padded thump, the shell flexing and a short strap jingle. |
| `beam_on` | 1 | 1.0 | mono |  | Tractor beam engaging: a rising zap that settles into an electric hum. |
| `beam_off` | 1 | 0.9 | mono |  | Beam released: the hum winds down and the zap falls away. |
| `beam_miss` | 1 | 0.34 | mono |  | Nothing to grab: a dry trigger click and a short electrical fizz. |
| `anchor_on` | 1 | 0.72 | mono |  | Magnetic clamp locking on: a heavy thunk, a short metal clank and the coil buzzing up. |
| `anchor_off` | 1 | 0.7 | mono |  | Clamp letting go: a latch click, the coil dropping out and an air-release hiss. |
| `fling` | 1 | 0.7 | mono |  | Throwing a part with the beam: a fast whoosh with a falling zap tail. |
| `nail_place` | 3 | 0.25 | mono |  | Setting a nail's tip against wood: a tiny metal tick and a light tap. |
| `swing` | 3 | 0.4 | mono |  | A hammer swinging through the air: a short, low whoosh. |
| `hammer_nail` | 4 | 0.5–0.54 | mono |  | Steel hammer driving a nail into wood: a bright strike, the nail ringing, the plank knocking. |
| `join_nail` | 1 | 0.6 | mono |  | The last blow: the nail is home, a solid deep thunk with almost no ring. |
| `join_screw` | 1 | 0.9 | mono |  | Drill finishing a screw: the motor bogs as the head seats, the clutch clicks, a final tick. |
| `join_weld` | 1 | 1.24 | mono |  | Weld bead finishing: the arc cuts out into a fading crackle and a hiss of cooling metal. |
| `glass_tink` | 2 | 0.49–0.51 | mono |  | A light tap on a glass panel. |
| `impact_metal` | 4 | 0.61–0.68 | mono |  | A metal part landing or knocking: a bright clank that rings briefly. |
| `impact_wood` | 4 | 0.53–0.56 | mono |  | A wooden part landing or knocking: a hollow, dry knock. |
| `impact_glass` | 2 | 0.61–0.62 | mono |  | A glass panel bumping something: a thick thud and a clear ring. |
| `impact_soft` | 3 | 0.4 | mono |  | Something padded or rubbery landing: a muffled thump. |
| `impact_plastic` | 3 | 0.45 | mono |  | A plastic part landing: a hollow, boxy clack. |
| `anvil_clang` | 3 | 1.7–1.72 | mono |  | Hammer on the anvil: a hard strike and a long, bright ring. |
| `saw_finish` | 1 | 1.1 | mono |  | The last stroke of the hand saw, the fibres giving way, and the offcut dropping onto the bench. |
| `pry_creak` | 1 | 1.0 | mono |  | A nail being levered out of wood: a slow, rising creak with a faint metal squeal. |
| `pry_pop` | 1 | 0.84 | mono |  | The nail lets go: a sharp pop of wood and the nail clattering across the floor. |
| `spray` | 2 | 0.78–0.79 | mono |  | Spray paint: a nozzle click and a short "psst". |
| `ratchet` | 2 | 0.43–0.45 | mono |  | A ratchet wrench being cranked: a quick run of pawl clicks. |
| `horn` | 1 | 1.1 | mono |  | Delivery truck air horn: a brassy three-note chord, ~0.8 s. |
| `build_mode_on` | 1 | 2.6 | stereo |  | Entering build mode: a quick charge, a heavy whoomp with a sub drop as the power kicks in, then a rising shimmer and an airy, weightless swell as gravity switches off. |
| `build_mode_off` | 1 | 2.1 | stereo |  | Leaving build mode: the field powers down, gravity returns with a soft whump and loose parts settle around you. |
| `button_press` | 1 | 0.5 | mono |  | A big chunky mushroom button: a deep plastic clack, the spring and the switch latching. |
| `hatch_open` | 1 | 2.1 | mono |  | Heavy iris hatch opening: hydraulic pressure release, the unlatch clunk, the iris grinding open and stopping against its end stop. |
| `hatch_close` | 1 | 1.8 | mono |  | Iris hatch closing: the motor grinding shut, a hydraulic sigh and a heavy sealing slam. |
| `delivery_alarm` | 1 | 0.9 | mono |  | Industrial two-tone alert: hi-lo-hi-lo beeps through a small horn speaker. |
| `delivery_whoosh` | 1 | 1.39 | mono |  | Pneumatic delivery tube: the pressure kick, the capsule rushing up the pipe, a thump into the receiver and the air bleeding off. |
| `terminal_beep` | 1 | 0.35 | mono |  | Soft sci-fi confirm: two gentle rising tones. |
| `terminal_order` | 1 | 1.2 | mono |  | Order confirmed: a bright three-note chime. |
| `machine_start` | 1 | 1.8 | mono |  | A workshop machine starting: a relay clack, then the motor spinning up to speed. |
| `machine_suck` | 1 | 0.8 | mono |  | A machine's intake swallowing a part: a rising vacuum rush and a gulp. |
| `machine_cut_wood` | 1 | 1.6 | mono |  | Table saw ripping through a board: the blade whine dips under load while the wood tears. |
| `machine_cut_metal` | 1 | 1.6 | mono |  | Plasma cutter through steel plate: a hissing roar, an electric buzz, a spray of sparks. |
| `machine_done` | 1 | 0.93 | mono |  | Job finished: a clear ding and the part clunking into the output tray. |
| `forge_whoosh` | 1 | 1.75 | mono |  | Bellows pumping the forge: a rush of air, the flame roaring up and settling. |
| `sizzle` | 2 | 1.3–1.33 | mono |  | Hot metal into the quench: a contact hiss that bubbles and fades. |
| `teleport` | 1 | 1.7 | stereo |  | Teleporting to the test site: a rising rush and shimmer sweeping across, a whoomp, then air. |
| `notify` | 1 | 0.5 | mono |  | Soft notification blip. |
| `error` | 1 | 0.5 | mono |  | Soft negative blip: two falling, slightly hollow tones. |
| `loop_beam` | 1 | 3.0 | mono | loop | Tractor beam hum: a pulsing, detuned electric drone with a glassy shimmer and stray sparks. |
| `loop_drill` | 1 | 2.0 | mono | loop | Drill under load: the motor dragged down, chattering, the bit grinding. |
| `loop_drill_free` | 1 | 2.0 | mono | loop | Drill spinning free: a higher, steady motor whine. |
| `loop_torch` | 1 | 2.0 | mono | loop | Welding torch: a turbulent gas roar, a fizzing arc crackle and a faint mains buzz. |
| `loop_saw` | 1 | 2.0 | mono | loop | Hand saw: four strokes per loop, the push biting harder than the pull. |
| `loop_engine` | 1 | 2.0 | mono | loop | Electric car hub motor: a smooth rising-whine tone, an inverter whine and tyre roar. |
| `loop_thruster` | 1 | 3.0 | mono | loop | Sci-fi ion thruster: a deep exhaust roar, a beating electric drone and a fizzing pulse. |
| `loop_rocket` | 1 | 3.0 | mono | loop | Rocket motor: a huge low roar, ragged turbulence and the crackle of the exhaust. |
| `loop_propeller` | 1 | 2.0 | mono | loop | Prop plane: a six-cylinder engine (three firings per rev) and a two-blade prop (two passes per rev), so the drone beats between the blade buzz and the exhaust. |
| `loop_rotor` | 1 | 2.0 | mono | loop | Helicopter: the blade chop ("whop") at 11 per second over a turbine whine and engine roar. |
| `loop_boat` | 1 | 2.0 | mono | loop | Outboard motor: a raspy two-stroke buzz, exhaust burbling through water and hull slaps. |
| `loop_haze` | 1 | 4.0 | stereo | loop | Zero-g blue haze: an airy, softly shifting drone with twinkling shimmer, wide in stereo. |
| `loop_forge` | 1 | 3.0 | mono | loop | Forge fire: a low breathy roar, flickering flame, crackles and coals ticking. |
| `loop_garage` | 1 | 4.0 | stereo | loop | Quiet garage room tone: soft air, a distant wall fan and a faint fluorescent hum. |
| `loop_wind` | 1 | 4.0 | stereo | loop | Desert wind: gusting, breathy noise with a faint whistle and blowing sand, each side its own. |
| `loop_ocean` | 1 | 4.0 | stereo | loop | Gentle waves on a beach: one small wave per loop on each side (offset), breaking, washing up and fizzing back, over a constant distant surf. |
