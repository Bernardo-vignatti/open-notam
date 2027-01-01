<div align="center">

<img src="resources/icon.png" width="88" alt="Open-NOTAM">

# Open-NOTAM

**Real NOTAMs, out on the runway, in Microsoft Flight Simulator 2020.**<br>
A closed runway is no longer just a line in the briefing. Free and open source.

[![Tests](https://github.com/Bernardo-vignatti/open-notam/actions/workflows/tests.yml/badge.svg)](https://github.com/Bernardo-vignatti/open-notam/actions/workflows/tests.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-F5B81F)](LICENSE)
![Windows](https://img.shields.io/badge/PC-Windows%2010%2F11-24272C)
![MSFS](https://img.shields.io/badge/sim-MSFS%202020-24272C)
[![Progress](https://img.shields.io/badge/phases-3%20of%209%20done-F5B81F)](ROADMAP.md)

[Leia em português](README.pt-BR.md) · **[Roadmap: follow the progress](ROADMAP.md)** · [Contribute](CONTRIBUTING.md)

<p align="center">
  <img src="docs/machines.jpg" width="860" alt="Models on an apron: pickup, van, crane, dump truck, roller, lighted X, wheel loader, excavator, light tower and two workers">
</p>

</div>

> [!IMPORTANT]
> **Early development.** There is nothing to download yet. It will come out as a beta first: one folder in Community and a panel in the simulator's toolbar, with no program to run. Today a development app reads NOTAMs and places the objects in a fake simulator. It has not been tried in MSFS yet, and the pictures here were rendered on a computer. Many vehicles and features are still to come.

## Why it exists

The briefing says 10R/28L is closed for works. In the simulator, the runway is empty and looks open. Open-NOTAM will read the real NOTAMs of the airport and put what they say in front of you: the lighted X, the barriers, the machines at work.

## Inspired by NOTAMO

The idea comes from **[NOTAMO](https://notamo.flyingart.dev), by Flying Art**, who showed real NOTAMs as 3D objects in the simulator before this project did. All the credit for the idea is theirs.

Open-NOTAM is **not a copy, a fork or a replacement** of it. It is an independent project with a much smaller scope, free and open source, for MSFS 2020. The code, the models and the textures here were made from scratch. Nothing was taken from NOTAMO, and nobody opened its files to see how it works. If you want the full product, go to theirs.

## Progress

| Phase | |
|---|---|
| 0. Foundation | ✅ Done |
| 1. Real NOTAMs | ✅ Done |
| 2. First 3D models | ✅ Done, 30 models |
| 2b. Scenes | 🔨 All five made, three being reviewed |
| 2c. More vehicles and mechanics | ⏳ Next: nine new models |
| 3. Panel in the simulator | ⏳ |
| 4. Proof in MSFS | ⏳ Needs a PC with the simulator |
| 5. Beta | ⏳ First public download |
| 6. v1.0 | ⏳ |

What each one has, and what is missing: **[ROADMAP.md](ROADMAP.md)**. To know when the beta is out, use **Watch → Custom → Releases** at the top of this page.

## What it already does

In the development app, with a fake simulator:

- **Closed runways and taxiways**, whole or only a stretch, during the hours of the notice. In English and Portuguese. A taxiway in use that crosses a closed runway stays open.
- **Closures without works:** cones, drums or barriers at closed taxiways, stands and aprons, depending on how long it lasts. Cones and the operations car around something in the way, such as a hole or a broken-down aircraft, when the notice says where.
- **Works:** a site with machines, material and workers on the closed runway, taxiway or stand, away from what is in use. It follows what the notice says (resurfacing, repairs, drainage, lights), how long it lasts, and how far along its dates are.
- **Cranes** at the position in the notice.
- **Where the notices come from:** pasted text from any country, in the ICAO format, or your latest SimBrief plan with only your username. The plan has not been tried with a real one yet.

<p align="center">
  <img src="docs/scene.jpg" width="760" alt="A taxiway closed because of a hole: cones around it and the operations car beside them">
</p>

<p align="center">
  <img src="docs/works.jpg" width="760" alt="Drainage works on a closed taxiway: an open trench, pipes, an excavator, a lorry and workers behind barriers">
</p>

## How it works

```
NOTAMs ──> reader ──> planner ──> SimConnect ──> objects in MSFS
                         ▲
          airport layout, read from the simulator
```

The layout comes from the scenery you have loaded, so objects follow the runways you see.

## Development

Needs Node.js 22.12 or newer. You do not need the simulator. The Windows app is only for development and will not be released.

```powershell
npm install
npm run sim        # fake MSFS on port 5010
npm run dev        # opens the app; set OPEN_NOTAM_SIM=5010 to use the fake MSFS
npm test           # notices, hours, placement, SimConnect protocol and translations
npm run test:e2e   # drives the whole app (needs Playwright)
npm run dist       # installer in dist\
npm run models     # 3D models, see models/README.md
```

<details><summary>The development app</summary>
<img src="docs/airport.png" width="760" alt="App window with a closed runway at an example airport: an X at each end, barriers on the taxiways, and the notice next to it">
</details>

The simulator link lives in `src/main/msfs/`, the fake simulator in `src/sim/`, what both sides share in `src/shared/` and the React interface in `src/renderer/`. What a notice means and where objects go is in `src/shared/notam/`, tested with official notices from DECEA. Texts are written in English in the code and translated in `src/shared/pt.ts`.

## Known limitations

- A closed runway will be closed to your eyes only. The simulator's ATC and traffic will keep using it.
- When a notice closes only a part and Open-NOTAM cannot tell which, or its hours are not clear, it says so and places nothing.
- The simulator does not name its aprons. When an airport has more than one, a closed apron is listed, not shown.
- Stands are matched by number, and a scenery may number them differently from the real airport.
- You type the airport. It does not follow the aircraft yet.
- MSFS 2020 on Windows only.

## Credits

- [NOTAMO](https://notamo.flyingart.dev), by Flying Art, for the idea.
- [node-simconnect](https://github.com/EvenAR/node-simconnect) (LGPL-3.0).
- [Sculta](https://github.com/wrong-nebula/sculta) (MIT), [Blender](https://www.blender.org) and [Asobo's exporter](https://github.com/AsoboStudio/glTF-Blender-IO-MSFS) (Apache-2.0) for the 3D models.
- [OurAirports](https://ourairports.com/data/) for the test runways (public domain), and [DECEA's AISWEB](https://aisweb.decea.mil.br/) for the notices in the tests.
- [B612](https://b612-font.com/) typeface, designed by Airbus for cockpit displays (OFL).
- Full list in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

## Disclaimer

For simulation only. Never use it for real flying. Open-NOTAM is an independent project, not affiliated with or endorsed by Flying Art, Microsoft, Asobo Studio, DECEA or the FAA.

## License

Code under [MIT](LICENSE), 3D models under [CC BY 4.0](models/LICENSE.md). © 2026 Bernardo Vignatti
