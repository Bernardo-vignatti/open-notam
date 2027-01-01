<div align="center">

<img src="resources/icon.png" width="88" alt="Open-NOTAM">

# Open-NOTAM

**Real NOTAMs, out on the runway, in Microsoft Flight Simulator 2020.**<br>
A closed runway is no longer just a line in the briefing. Free and open source.

[![Tests](https://github.com/Bernardo-vignatti/open-notam/actions/workflows/tests.yml/badge.svg)](https://github.com/Bernardo-vignatti/open-notam/actions/workflows/tests.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-F5B81F)](LICENSE)
![Windows](https://img.shields.io/badge/PC-Windows%2010%2F11-24272C)
![MSFS](https://img.shields.io/badge/sim-MSFS%202020-24272C)
[![Beta](https://img.shields.io/badge/beta-January%202027-F5B81F)](ROADMAP.md)

[Leia em português](README.pt-BR.md) · **[Roadmap: follow the progress](ROADMAP.md)** · [Contribute](CONTRIBUTING.md)

<p align="center">
  <img src="docs/machines.jpg" width="860" alt="Models on an apron: pickup, van, crane, dump truck, roller, lighted X, wheel loader, excavator, light tower and people at work">
</p>

</div>

> [!NOTE]
> **Beta expected in the second half of January 2027.** There is nothing to download yet. It will be one folder in Community and a panel in the simulator's toolbar, with no program to run. The tests in MSFS come before it, and the pictures here were rendered on a computer.

## Why it exists

The briefing says 10R/28L is closed for works. In the simulator, the runway is empty and looks open. Open-NOTAM will read the real NOTAMs of the airport and put what they say in front of you: the lighted X, the barriers, the machines at work.

## Inspired by NOTAMO

The idea comes from **[NOTAMO](https://notamo.flyingart.dev), by Flying Art**, who showed real NOTAMs as 3D objects in the simulator before this project did. All the credit for the idea is theirs.

Open-NOTAM is **not a copy, a fork or a replacement** of it. It is an independent project with a much smaller scope, free and open source, for MSFS 2020. The code, the models and the textures were made here, and the people start from a [free human body](https://github.com/makehumancommunity/makehuman) in the public domain. Nothing was taken from NOTAMO, and nobody opened its files to see how it works. If you want the full product, go to theirs.

## Progress

<p align="center">
  <a href="ROADMAP.md"><img src="docs/progress.png" width="860" alt="Beta in January 2027, expected in the second half of the month. Done: NOTAMs, scenes, models and panel. In progress: testing. Then: beta."></a>
</p>

More on the **[roadmap](ROADMAP.md)**. To know when the beta is out, use **Watch → Custom → Releases** at the top of this page.

## What it shows

- **Closed runways and taxiways**, whole or only a stretch, during the hours of the notice. A taxiway in use that crosses a closed runway stays open.
- **Closures without works:** cones, striped barricades, barriers or drums at closed taxiways, stands and aprons, depending on how long it lasts.
- **Something in the way**, such as a hole or a broken-down aircraft: cones and the operations car around it.
- **Works:** machines, material and workers on the closed pavement, away from what is in use. They follow what the notice says (resurfacing, repairs, concrete slabs, drainage, lights) and how far along its dates are. No two sites are laid out alike, and nothing is parked with a ruler.
- **Cranes** at the position in the notice: a tower crane when it says so, when it is very tall or when it stays for months, and a mobile one otherwise.
- **A site at work:** excavators dig and load the lorry, rollers go back and forth, tippers feed the paver and the milling machine fills the next lorry. People dig, rake, measure, talk, guide with light sticks and walk from one end to the other.
- **Lights:** the X, the beacons and the lamps on cones and barricades flash at the pace of the real ones, and headlights and light towers come on at night.

The notices come from your SimBrief plan, with only your username, or from text you paste, in English or Portuguese. **You will never need an API key.**

<p align="center">
  <img src="docs/moving.gif" width="760" alt="An excavator digs the pavement of a closed taxiway and fills the lorry beside it, over and over, while a roller goes back and forth">
</p>

<p align="center">
  <img src="docs/night.gif" width="760" alt="A closed runway at night: the lamps of the X, of the barricades, of the cones and of the vehicles flash, each at its own pace">
</p>

<p align="center">
  <img src="docs/scene.jpg" width="760" alt="A taxiway closed because of a hole: cones around it and the operations car beside them">
</p>

<p align="center">
  <img src="docs/works.jpg" width="760" alt="Drainage works on a closed taxiway: an open trench, pipes, an excavator, a lorry and workers behind barriers">
</p>

## The panel

It opens from the toolbar of the simulator. Each notice becomes the sign of what it closes, lit while it is active, with how long it lasts and what it placed at the airport. Opening one takes the map there. You can turn off one notice or a whole kind, or choose fewer objects.

<p align="center">
  <img src="docs/panel.jpg" width="860" alt="The panel in three screens: the airport map with the closed runway and the list of notices as airport signs; one notice open, with the map closer to its works; and the settings, with what to show and how much of it">
</p>

## How it works

```
NOTAMs ──> reader ──> planner ──> module ──> objects in MSFS
                         ▲
          airport layout, read from the simulator
```

The reader and the planner run in the panel. The module, also inside the simulator, reads the scenery, creates the objects and removes them. The layout is the one of the scenery you have loaded, so objects follow the runways you see.

## Known limitations

- A closed runway will be closed to your eyes only. The simulator's ATC and traffic will keep using it.
- When a notice closes only a part and Open-NOTAM cannot tell which, or its hours are not clear, it says so and places nothing.
- The simulator does not name its aprons. When an airport has more than one, a closed apron is listed, not shown.
- Stands are matched by number, and a scenery may number them differently from the real airport.
- MSFS 2020 on Windows only.

## Credits

- [NOTAMO](https://notamo.flyingart.dev), by Flying Art, for the idea.
- [node-simconnect](https://github.com/EvenAR/node-simconnect) (LGPL-3.0).
- [Sculta](https://github.com/wrong-nebula/sculta) (MIT), [Blender](https://www.blender.org) and [Asobo's exporter](https://github.com/AsoboStudio/glTF-Blender-IO-MSFS) (Apache-2.0) for the 3D models.
- [MakeHuman](https://github.com/makehumancommunity/makehuman) for the body the people start from (CC0, public domain).
- [OurAirports](https://ourairports.com/data/) for the test runways (public domain), and [DECEA's AISWEB](https://aisweb.decea.mil.br/) for the notices in the tests.
- [B612](https://b612-font.com/) typeface, designed by Airbus for cockpit displays (OFL).
- Full list in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

## Disclaimer

For simulation only. Never use it for real flying. Open-NOTAM is an independent project, not affiliated with or endorsed by Flying Art, Microsoft, Asobo Studio, DECEA or the FAA.

## License

Code under [MIT](LICENSE), 3D models under [CC BY 4.0](models/LICENSE.md). © 2026 Bernardo Vignatti
