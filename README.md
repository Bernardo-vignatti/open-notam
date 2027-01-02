<div align="center">

<img src="docs/open-notam.webp" width="100%" alt="An empty taxiway. A notice is typed over it: TWY D BTN TWY G AND TWY H CLSD DUE WIP. The works it means appear: an excavator digs a hole and loads a lorry, another lorry tips on a heap and people work between cones">

# Open-NOTAM

**The notice says it is closed. Now you see it.**<br>
Real NOTAMs as 3D objects in Microsoft Flight Simulator 2020. Free and open source.

[![Beta](https://img.shields.io/badge/beta-January%202027-F5B81F?style=flat-square&labelColor=17191C)](ROADMAP.md)
![MSFS](https://img.shields.io/badge/MSFS-2020-F5B81F?style=flat-square&labelColor=17191C)
[![License: MIT](https://img.shields.io/badge/license-MIT-F5B81F?style=flat-square&labelColor=17191C)](LICENSE)
[![Tests](https://img.shields.io/github/actions/workflow/status/Bernardo-vignatti/open-notam/tests.yml?branch=main&style=flat-square&label=tests&labelColor=17191C)](https://github.com/Bernardo-vignatti/open-notam/actions/workflows/tests.yml)

**[Roadmap](ROADMAP.md)** · **[Português](README.pt-BR.md)** · **[Contribute](CONTRIBUTING.md)**

</div>

> [!NOTE]
> **Beta expected in the second half of January 2027.** There is nothing to download yet. To know when there is: **Watch → Custom → Releases**, at the top of this page.

## What you will see

<table>
<tr>
<td width="50%" valign="top"><img src="docs/see-runway.jpg" alt="A lighted X in front of the threshold of a closed runway, late in the afternoon"><br><b>Closed runways</b><br>The lighted X at each end, as in real life.</td>
<td width="50%" valign="top"><img src="docs/see-works.jpg" alt="A tipper raises its body into the paver that resurfaces a runway, while the next lorry waits for its turn"><br><b>Works, at work</b><br>Lorries are filled, drive off, tip and come back. Machines dig, pave, sweep and paint, with somebody in the cab. The scene follows what the notice says.</td>
</tr>
<tr>
<td valign="top"><img src="docs/see-stand.jpg" alt="A stand under repair beside the terminal: a fence, a backhoe loader, a van, a utility cart, a generator and workers, with an airliner at the next gate"><br><b>Closed stands and taxiways</b><br>Fences, barriers or cones, depending on how long it lasts.</td>
<td valign="top"><img src="docs/see-night.jpg" alt="The same resurfacing at night, under light towers, with the lamps of the drums and of the vehicles lit"><br><b>Nights too</b><br>Light towers, headlights, and warning lamps that work as the real ones do: mirrors that turn, flash tubes, LEDs in turns.</td>
</tr>
</table>

There are also cranes at the position in the notice, as tall as it says, and cones around a hole or a broken-down aircraft, with the tug that takes it away. The fire truck comes when something burnt or leaks. Works beside a runway or a taxiway are on the grass, and a tractor mows it when the notice says so.

With a flight plan, the objects appear as you get near each airport of it. Without one, it starts with the airport you are at. Everything comes at the hours of the notice and goes away when it is over. What is still in use stays clear.

## Simple on purpose

- **Nothing to install.** One folder in Community and a panel in the simulator's toolbar.
- **No API key, ever.** It uses your SimBrief plan, with only your username, or the notices you paste from your briefing, in English, Portuguese or Spanish.
- **Your way.** Turn off one notice or a whole kind, or choose fewer objects. Go by the real time or by that of your flight, and see all of today's works at once if you like.

<p align="center">
  <img src="docs/panel.jpg" width="100%" alt="The panel in three screens: the airport map with the closed runway and the list of notices as airport signs; one notice open, with the map closer to its works; and the settings, with what to show and how much of it">
</p>

## Inspired by NOTAMO

The idea comes from **[NOTAMO](https://notamo.flyingart.dev), by Flying Art**, who showed real NOTAMs as 3D objects in the simulator before this project did. All the credit for the idea is theirs.

Open-NOTAM is **not a copy, a fork or a replacement** of it. It is an independent project with a much smaller scope, free and open source. Nothing was taken from NOTAMO, and nobody opened its files to see how it works. If you want the full product, go to theirs.

## Good to know

<details>
<summary><b>What it cannot do</b></summary>
<br>

- A closed runway is closed to your eyes only. The simulator's ATC and traffic keep using it.
- When a notice closes only a part and Open-NOTAM cannot tell which, or its hours are not clear, it says so and places nothing.
- The simulator does not name its aprons. When an airport has more than one, a closed apron is listed, not shown.
- Stands are matched by number, and a scenery may number them differently from the real airport.
- MSFS 2020 on Windows only.

</details>

<details>
<summary><b>How much it weighs</b></summary>
<br>

An estimate, made from the models and the rules of the simulator. It has not been measured in the simulator yet.

| Scene | Objects | Frames per second | Video memory |
|---|---|---|---|
| A closed runway or taxiway | 25 to 40 | 3 to 5% fewer | up to 20 MB |
| A stand under repair | 25 | 3% fewer | 230 MB |
| Works on a runway or a taxiway | 110 | 13% fewer | up to 335 MB |
| Several of them at once, on "Many" | 230 | 24% fewer | 335 MB |

- What counts is how many objects there are, more than how detailed they are: from far away each one is a simple shape. The loss may be half of this or twice as much. It is felt when the processor is the limit, as at big airports.
- Nothing is placed until you are within 10 km of the airport. Choosing fewer objects in the settings helps too.
- The video memory is with textures on High. On Ultra it is about twice that.
- The download should have 1 to 1.5 GB, and it takes up to 2.5 GB on the disk.

</details>

<details>
<summary><b>How it works</b></summary>
<br>

```
NOTAMs ──> reader ──> planner ──> module ──> objects in MSFS
                         ▲
          airport layout, read from the simulator
```

The reader and the planner run in the panel. The module, also inside the simulator, reads the scenery, creates the objects and removes them. The layout is the one of the scenery you have loaded, so objects follow the runways you see.

The 66 models and their textures were made for this project, with no brands. To build it or change it, see [CONTRIBUTING.md](CONTRIBUTING.md).

</details>

<details>
<summary><b>Credits</b></summary>
<br>

- [NOTAMO](https://notamo.flyingart.dev), by Flying Art, for the idea.
- [MakeHuman](https://github.com/makehumancommunity/makehuman) for the body the people start from (CC0, public domain).
- [Sculta](https://github.com/wrong-nebula/sculta) (MIT), [Blender](https://www.blender.org) and [Asobo's exporter](https://github.com/AsoboStudio/glTF-Blender-IO-MSFS) (Apache-2.0) for the 3D models.
- [B612](https://b612-font.com/) typeface, designed by Airbus for cockpit displays (OFL).
- [node-simconnect](https://github.com/EvenAR/node-simconnect) (LGPL-3.0), [OurAirports](https://ourairports.com/data/) (public domain) and [DECEA's AISWEB](https://aisweb.decea.mil.br/) for development and tests.
- The pictures on this page show Florianópolis (SBFL), drawn from © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) (ODbL), via Overture Maps. Contains modified Copernicus Sentinel data 2026. Terrain: [Terrain Tiles](https://registry.opendata.aws/terrain-tiles/).
- Full list in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

</details>

---

<sub>**For simulation only. Never use it for real flying.** Open-NOTAM is an independent project, not affiliated with or endorsed by Flying Art, Microsoft, Asobo Studio, DECEA or the FAA. The pictures were made on a computer, outside the simulator, and the ones of the panel use sample notices. Code under [MIT](LICENSE), 3D models under [CC BY 4.0](models/LICENSE.md). © 2026 Bernardo Vignatti</sub>
