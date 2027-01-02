# 3D models

Each folder is one object. The first ones are written in [Sculta](https://github.com/wrong-nebula/sculta), a language for 3D models. The others are in Python with Blender. Units are metres, Z is up and the front faces -Y.

| File | |
|---|---|
| `<object>/lod0.sculta` | Up close, with every detail. The first line may set the texture size. |
| `<object>/lod2.sculta`, `lod3.sculta` | From far away: simple shapes. `lod1` is made from `lod0`. |
| `<object>/model.py` | The newer ones instead: written in Python, with every version in one file. |
| `shape.py` | What those use: outlines, solids, cuts, finishes, and `Bend`, which gives a straight drawing the curves of real bodywork. |
| `kit.py` | Parts that several share: cabs, roofs, hydraulics, tyres, crawler tracks, lamps, heaps, stones. |
| `bar.py` | Light bars for the roofs of cars. |
| `cab.py` | The inside of the cabs: steering wheel, instruments, seats, pedals, levers, radio. |
| `moves.py` | How a machine moves: its joints, what each one does at every moment, hydraulic rams that follow the arm, and earth that fills a bucket and falls out of it. |
| `lorry.py`, `tipper.py` | The lorry under the tippers, the concrete mixer and the one with the crane: cab, chassis, wheels, rear. And the body of the two tippers, the one that is loaded and the one that tips. |
| `hood.py` | The other kind of lorry, with its engine under a hood in front of the cab, common in North America. |
| `figure.py` | Shapes that melt into one another, creases, and small parts of people. |
| `people.py` | People at work: a body with its own face and build, a pose (where the feet are and what each hand holds), clothes that fall over it, and the gear. Each arm takes the most comfortable way to hold the thing, and the build fails when a wrist would have to do what nobody can. `ARMS=1` prints the angles, and `FAST=1` skips the fall of the cloth. |
| `acts.py` | What people do: poses at some moments, how one becomes the next, what the hands hold on the way, breathing, and how somebody walks. |
| `seats.py`, `crew-*/` | The four people who drive, and how each one sits in every seat. They are not placed alone: see [In the cabs](#in-the-cabs). |
| `human/` | The body they all start from, `base.npz`: a selection of [MakeHuman](https://github.com/makehumancommunity/makehuman)'s free human (CC0), packed by `pack.py`. |
| `tower-crane/` | One model for five heights: `scripts/mast.ts` puts in or takes out whole sections of its mast, for it to be as tall as the notice says. |
| `ground.py` | Damage to a pavement, repairs, and lines just painted. Each is carved as a relief, and the relief becomes the picture on a thin sheet over the simulator's ground, with real stones and earth on top. |
| `lib.sculta` | Finishes and parts the Sculta ones share: paints, tyres, bolts, lamps. |
| `check.py`, `pieces.py` | Fails when a piece goes through another, is hidden inside it, or floats without touching anything. What moves is checked at 24 moments of its movement, and people three times a second. |
| `bake.py` | UVs, painted textures (wear, dents, dust, mud, rust, dirty glass) and glTF for MSFS 2020. |
| `preview.py` | Photographs of the final glTF, and sequences of a machine at work. |
| `sitecustomize.py` | Read by Python itself: on Windows it ends each program before Blender can crash while closing. |

Pieces that are meant to go into each other, like a bolt into a plate, are listed in the source: `# joined: bolt plate`. `# texture: 4096` sets the size of the texture.

`npm run models` builds them all into `.models/msfs`, `npm run models -- cone fence` only those, and `npm run models -- --changed` only the ones whose files changed. All 66, and the four people for the cabs, take about an hour on four cores. Run only one build at a time: two would write over each other's textures.

`npm run tools` installs what it needs in `.tools/`, as long as there is a Python 3.11: [Blender as a library](https://pypi.org/project/bpy/) 4.5.18 and [Asobo's exporter](https://github.com/AsoboStudio/glTF-Blender-IO-MSFS) v3.3.2. To use your own, set `PYTHON` and `MSFS_EXPORTER`, which is its `addons` folder. They are painted on the graphics card when Blender can use it. `GPU=0` keeps them on the processor.

To see what the app places for a notice, with the finished models on a small made-up airport:

```
npm run scene -- out.png 51,52,53 "STAND 52 CLSD" hours 151,-24,3.2 161,-41,0.5
```

The second argument is which stands the airport has (51 to 53 along a taxiway, 60 to 62 in an apron of their own, or `-` for none). Then come the notice, how long it lasts (`hours`, `days` or `months`), and where the camera is and looks at. Runway 09/27 is 900 m to the north, and taxiway E crosses it at x = 0. `STAGE=1` to `4` shows how far the works are. Without a camera it only prints the objects.

The panel keeps models apart by the sizes in `src/shared/notam/works.ts`. The build fails when a model is larger than that. People get a little more room, because clothes fall differently on each computer.

`npm run objects` then gives each one the files MSFS expects and puts it in the package (see [CONTRIBUTING.md](../CONTRIBUTING.md#building-the-add-on-for-the-simulator)). The simulator shows a simpler version as an object gets smaller on the screen, and hides one with too many vertices for its size, so it makes the ones in between:

| Height on the screen | Version |
|---|---|
| from about 50% | `lod0`, up to 90,000 vertices |
| from about 35% | `lod1`, half of that |
| 18% and 9% | Fewer triangles, with the same paint at a quarter of the size |
| 4% and 2% | `lod2`, in plain colours as dusty as the real paint |
| less than that | `lod3`, at most 150 vertices |

The simulator hides what takes less than 0.5% of the height of the screen, which for the X is two kilometres away. So it has a speck too small to see on each side of it, for the simulator to take it as five times larger (`AFAR` in `scripts/build-objects.mjs`): whoever comes in to land sees it some five miles out.

There are several ways to take triangles out. `scripts/looks.ts` looks at each result from nine sides and keeps the one most like the original.

Lamps have a clear coloured lens (`glass_amber`, `glass_red`) over what shines. `beacons` in `kit.py` makes those of vehicles, in four kinds, `light_bar` in `bar.py` the long ones on roofs, in three kinds, `flasher` the ones of barriers, and `facing` in `shape.py` says which way a lamp looks. The ribs, the rings and the LEDs are painted from that, as light and as relief, so they cost no triangles. All the glass of a model is one piece with one material.

The lights are put in at the same time. `npm run models` notes where each lamp is (`scripts/lamps.ts`), by the parts with a finish called `lamp_`, and `scripts/lights.ts` says what each one gives:

| Lamp | Light |
|---|---|
| Lorries and the mobile crane | Amber. A mirror turns round the bulb 75 times a minute, and its beam sweeps the ground. |
| Skid steer and mini excavator | Amber. Columns of LEDs light up one after the other, as if they turned. |
| Other machines | Amber, a flash tube: two very fast flashes and a pause, 60 to 75 times a minute |
| Light bars of the pickup, van, airport cart and line-marking truck | Amber LEDs: one half of the bar flashes twice, and then the other |
| Lamps on cones, drums and fences | Amber, one flash 60 to 75 times a minute |
| Barricades | Red, one flash at the same pace. The two lamps take turns. |
| The X of a closed runway | 2.5 s on and 2.5 s off, all lamps at once, as the FAA asks (L-893). They take a quarter of a second to come on and to go off. |
| Arrow board | 30 flashes a minute, half of the time on |
| Headlights, work lights, light tower | White, only at night |
| Top of a crane | Red, only at night, without flashing |
| Tail lamps, indicators, wands | They glow and light nothing |

The simulator makes them flash by itself (`ASOBO_macro_light` in the glTF). What shines in a lamp that flashes is a piece of its own, `flash_0` or `flash_1`, which the `.xml` of the model makes glow at the same moments. What turns has a joint of its own (`spinner` in `moves.py`) that carries its light as well, and is part of the movement of the model. Far away, where no mirror can be seen, those flash like the rest. To see them: `python preview.py <folder> out.png 1600 900 60 0,-17,2 0,6,2 27 night RunwayX`, where the folder has the `model` and `texture` of the packaged objects together.

## Movement

Everything in the works moves. Excavators and loaders dig and fill lorries, the lorries drive away, tip and come back, rollers go back and forth, one tipper feeds the paver while the next one waits, and a pickup or an airport cart goes round. What is not in use is parked with its lamps off. People dig, rake, measure, walk and talk.

A `model.py` gives each part its joint (`part(..., moves="boom")`, or `carried_by("boom")` for all that follow), and `moving(seconds, joints, pose)` says where each joint is at each second. It starts again where it ended. Only turns, slides and changes of size in all directions at once: MSFS gets a stretch in one direction wrong. The result goes to a small `.moves.json` next to the model, with as few moments as it takes to stay within a millimetre.

`npm run objects` puts the joints and one animation, `work`, in every version (`scripts/moves.ts`). What works alone starts it at a moment of its own for each object. Each joint is one more thing to draw, and MSFS allows few of them from afar. There the small parts stand still, and in the end the whole machine does.

What works alone can be at any moment when you look, so the places where they work (`SWEPT` in `src/shared/notam/works.ts`) have to be safe at all of them.

### Driving around, and taking turns

An object that the add-on places does not move in MSFS. So what drives is an animation as well: the whole lorry goes along its way, with its wheels turning and steering, and comes back to where it started. `src/shared/notam/acts.ts` has all of it, and is the only place to change:

| | |
|---|---|
| `ACTS` | What each vehicle can do: haul earth, feed the paver, carry gravel, go back and forth, or `off`, parked with everything switched off |
| `way` | Where it is at each second, in metres from where it works, and which way it faces |
| `work` | Which part of its own movement (the bed going up, the bucket opening) happens at which second |
| `ahead` | How much later the same way is for the second of a pair, so that one lorry tips while the other is loaded |

All of them go by the clock of the simulator instead of a random moment (`playing` in `scripts/build-objects.mjs`), and all ways of a scene take the same time or a whole part of it. So the lorry is there when the excavator turns to it, and has gone when the next one backs in.

Each act is one more model of the same object, in a folder of its own (`model.haul`, `model.off`), with the same textures: it takes room on the disk, but the simulator keeps its pictures only once.

The tests go through every kind of works, size, width and stage, at thirty moments of each. They fail when two things touch, when somebody is where a vehicle will pass, or when earth falls anywhere but in a lorry, on a heap or in a hole.

### The tarp of a lorry

A lorry with asphalt is not filled by magic. Once the paver has emptied it, its tarp rolls out from the front, it is loaded under it, and the tarp rolls back. `scripts/cover.ts` makes that cloth a skin over some rows that turn one after the other.

### People

People bend, so they are not pieces but a skin over 24 bones each. Every point of the body and of the clothes follows up to four bones, and a shovel or a clipboard is a bone of its own, which the hands follow. A `model.py` says what somebody does with `Act(worker, seconds, *keys, tools=..., holds=...)`: a pose at each of some moments, made like the one at rest, and where the tools are then. The build fails when an arm does not reach or a wrist would have to do what nobody can. `Walk` adds the feet: each one stays where it was put down until it is its turn again. `alive(...)` writes it all, for everybody in the model.

MSFS takes the bones of a skin as they are in the model at rest, and ignores any other way they may have been made, so at rest no bone is turned. All the skin and its bones are under one node, or it would vanish at the edge of the screen. From afar the same animation moves a simpler skin.

### In the cabs

Whoever drives or operates a machine is only there while it works or moves. What is parked with its lamps off is empty, and so are the pickup and the airport cart that just stand there.

Four people do it all: `crew-cap`, `crew-bun`, `crew-helmet` and `crew-stand`, who works on their feet at the desk of the milling machine. `SEATS` in `seats.py` says, for each seat, where the cushion, the wheel, the levers and the pedals are. The pose comes from that, and the build fails when an arm does not reach. The one "movement" of these models is to sit in one seat after the other.

`npm run objects` takes the pose of a seat, bends the body to it and puts it in the versions of the machine that are at work (`scripts/crew.ts`). In that way nobody needs bones in the simulator: a driver is one thing more to draw, and a second one up close, the head, which looks ahead, in the mirrors and at the work. From afar they are simpler, and below 5% of the screen they are not there. The glass of the cabs is made clearer at the same time, or nobody would be seen behind the dust.

Their hands work too (`scripts/hands.ts`). On the way of a vehicle the steering wheel turns with the front wheels, and the hands go round with it, let go and take it again. In a machine each lever moves when the arm, the bucket or the cab does, and the hand goes with it. The arms are a small skin of their own for that, and only up close: from afar they rest. `npm run models -- crew-cap` also notes where the wheel and the levers of each seat are, so a new machine gets all this from `SEATS`.

To change who is in a machine, or to give a new one a driver, see `CREW` in `scripts/crew.ts` and `SEATS`.

To see one: `TIMES=0,18,15 python preview.py <folder> out-%04d.png 960 540 12 9,13,6 0,-2.5,1.6 30 day Excavator`, 15 pictures for each of its 18 seconds.

## What each country does

A site is planned with what the Americas have. In the end `src/shared/notam/styles.ts` changes some of it for what the country of the airport uses, one for one and in the same place: in Canada the cones are red, and every row of barriers has red flags, because the rules there ask for one or the other. Australia has wide white cones with a red band (`white-cone`) and Japan cones with a lamp inside (`lit-cone`) and folding barricades (`a-barricade`). Everyone else outside the Americas follows ICAO: red cones (`red-cone`), boards with upright stripes (`marker-board`) and low barriers in red and white (`striped-barrier`). Those take about the same room as what they stand in for, so nothing moves. Lorries and machines are still those of the Americas everywhere. The tests check that nothing touches after that either.

Everything is drawn here, with one exception: the bare body and the bones of the people come from MakeHuman, which gave them to the public domain. Faces, builds, poses, clothes and gear are set here. Never bring in models or textures taken from the simulator or from other add-ons.
