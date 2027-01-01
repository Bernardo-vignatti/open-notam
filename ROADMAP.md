# Roadmap

[Leia em português](ROADMAP.pt-BR.md) · [Back to the README](README.md)

Where Open-NOTAM is and what comes next. This page changes together with the code.

**Now: more vehicles, phase 2c.** Four of nine phases are done. There is nothing to download yet, and nothing has been seen inside MSFS: every picture here was rendered on a computer.

| | Phase | Status |
|---|---|---|
| 0 | [Foundation](#0-foundation-) | ✅ Done |
| 1 | [Real NOTAMs](#1-real-notams-) | ✅ Done |
| 2 | [First 3D models](#2-first-3d-models-) | ✅ Done, 30 models |
| 2b | [Scenes](#2b-scenes-) | ✅ Done |
| 2c | [More vehicles and mechanics](#2c-more-vehicles-and-mechanics-) | 🔨 Two of nine made, being reviewed |
| 3 | [Panel in the simulator](#3-panel-in-the-simulator-) | ⏳ |
| 4 | [Proof in MSFS](#4-proof-in-msfs-) | ⏳ Needs a PC with the simulator |
| 5 | [Beta](#5-beta-) | ⏳ First public download |
| 6 | [v1.0](#6-v10-) | ⏳ |

There are no dates. It is a spare-time project, and each phase ends when it is good enough.

## 0. Foundation ✅

- [x] Connection to the simulator, tested against a fake one
- [x] From source text to glTF for MSFS 2020
- [x] Tests on every change

## 1. Real NOTAMs ✅

- [x] Closed runways and taxiways, whole or only a stretch
- [x] Hours of each notice, in English and Portuguese
- [x] Where each object stands, on the layout of the loaded scenery
- [x] Pasted notices, and the NOTAMs of a SimBrief plan (not tried with a real plan yet)

## 2. First 3D models ✅

- [x] Lighted X, barriers, cone, drum, fence, light tower and arrow board
- [x] Excavator, wheel loader, roller, dump truck, crane, van and operations pickup
- [x] Workers and site items: container, toilet, pipes, pallets, cable drum, soil and gravel
- [x] Damage to the pavement: cracks, pothole, patch, milled strip, new asphalt, trench and cable cut

![Six kinds of damage to the pavement: cracks, a pothole, a patch, milled strips, a trench and a cable cut](docs/pavement.jpg)

## 2b. Scenes ✅

- [x] Closures without works: taxiways, stands, aprons, and something in the way
- [x] Models of the damage to the pavement
- [x] Work sites in three sizes, along the pavement: lorries on one side, machines in the middle, earth and gravel on the other
- [x] A scene for each kind of work: resurfacing, repairs, trenches, lights and a generic one
- [x] Stages: the site changes as the dates of the notice go by

![Drainage works on a closed taxiway: an open trench, pipes, an excavator, a lorry and workers behind barriers](docs/works.jpg)

![A taxiway closed because of a hole: cones around it and the operations car beside them](docs/scene.jpg)

## 2c. More vehicles and mechanics 🔨

A lot is still missing, and this goes on through the beta. Next ones:

- [ ] Paver and milling machine (made, being reviewed)
- [ ] Backhoe loader, concrete mixer and lorry with a crane
- [ ] Tower crane
- [ ] Trailer generator and striped barricade with a light
- [ ] Workers in other poses

![Resurfacing a closed runway: a roller, the paver fed by a lorry, the milled surface, and the milling machine loading another lorry](docs/resurfacing.jpg)

After those the list is open: these are ideas, not promises. [Suggest one](https://github.com/Bernardo-vignatti/open-notam/issues/new/choose).

- **Vehicles:** water truck, sweeper, line-marking truck, fire engine, tow tractor, mower
- **Mechanics:** machines that move, night works with their own lights, objects that follow the airport you are at, more kinds of notice

## 3. Panel in the simulator ⏳

- [ ] Toolbar panel with the list of notices and what each one placed
- [ ] Switches for each type of object, and density
- [ ] English and Portuguese
- [ ] "About" screen, with the credit to NOTAMO

## 4. Proof in MSFS ⏳

- [ ] A module that places a cone from inside the simulator. If it cannot, a small helper does it
- [ ] Models packed for the Community folder
- [ ] Lights and beacons that flash, and floodlights at night
- [ ] Position, height, heading and memory checked in the real thing

## 5. Beta ⏳

- [ ] First public download, marked as a pre-release
- [ ] A page to report what looks wrong, by airport and notice
- [ ] Fixes from what people find in their own sceneries

## 6. v1.0 ⏳

- [ ] Notice of a new version
- [ ] Project page
- [ ] Release

## Depends on others

- [ ] Worldwide NOTAMs without a key for you: the project has to get access to a source
- [ ] A real SimBrief plan with NOTAMs, to check the reader

**After v1.0:** MSFS 2024, drones, balloons and fires.

## Follow along

- **Watch → Custom → Releases**, at the top of the repository, tells you when the beta is out.
- The [commits](https://github.com/Bernardo-vignatti/open-notam/commits/main) show each step, in Portuguese.
- The detailed plan is in [docs/PLANO.md](docs/PLANO.md), and the score of each model in [docs/MODELOS.md](docs/MODELOS.md), both in Portuguese.
