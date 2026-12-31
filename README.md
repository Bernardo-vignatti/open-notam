<div align="center">

<img src="resources/icon.png" width="88" alt="Open-NOTAM">

# Open-NOTAM

**Real NOTAMs, out on the runway, in Microsoft Flight Simulator 2020.**<br>
A closed runway is no longer just a line in the briefing. Free and open source.

[![Tests](https://github.com/Bernardo-vignatti/open-notam/actions/workflows/tests.yml/badge.svg)](https://github.com/Bernardo-vignatti/open-notam/actions/workflows/tests.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-F5B81F)](LICENSE)
![Windows](https://img.shields.io/badge/PC-Windows%2010%2F11-24272C)
![MSFS](https://img.shields.io/badge/sim-MSFS%202020-24272C)
![Electron](https://img.shields.io/badge/Electron-45-47848f?logo=electron&logoColor=white)

[Leia em português](README.pt-BR.md) · [Plan (pt-BR)](docs/PLANO.md)

<p align="center">
  <img src="docs/airport.png" width="760" alt="App window with a closed runway at an example airport: an X at each end, barriers on the taxiways, and the notice next to it">
</p>

</div>

> [!IMPORTANT]
> **Early development.** There is nothing to download yet. It will be an add-on: one folder in Community and a panel in the simulator's toolbar, with no program to run. Today a development app reads NOTAMs and places closed runways and taxiways in a fake simulator. The 3D models are made but not in the game. It has not been tried in MSFS yet.

## Why it exists

The briefing says 10R/28L is closed for works. In the simulator, the runway is empty and looks open. Open-NOTAM will read the real NOTAMs of the airport and put what they say in front of you: the lighted X, the barriers, the machines at work.

## Inspired by NOTAMO

The idea comes from **[NOTAMO](https://notamo.flyingart.dev), by Flying Art**, who showed real NOTAMs as 3D objects in the simulator before this project did. All the credit for the idea is theirs.

Open-NOTAM is **not a copy, a fork or a replacement** of it. It is an independent project with a much smaller scope, free and open source, for MSFS 2020. The code, the models and the textures here were made from scratch. Nothing was taken from NOTAMO, and nobody opened its files to see how it works. If you want the full product, go to theirs.

## Status

| | |
|---|---|
| ✅ **Simulator link** | Finds MSFS, reads runways and taxiways, places and removes objects. Tested against a fake simulator, not yet in MSFS. |
| ✅ **Model pipeline** | From source text to glTF for MSFS 2020, with Asobo's exporter. |
| ✅ **Closed runways and taxiways** | From the text of the notice, in English or Portuguese, during its hours. Whole, or only a stretch. |
| ✅ **Closures without works** | Cones, drums or barriers, depending on how long it lasts, at closed taxiways, stands and aprons. Cones and the operations car around something in the way, such as a hole or a broken-down aircraft, when the notice says where. |
| ✅ **Works and cranes** | Machines, cones and workers on the stretch closed for works, away from what is in use. A crane stands at the position in the notice. |
| ✅ **3D models** | Lighted X, barrier, cone, fence, excavator, roller, dump truck, crane, light tower, pickup and workers. There is a traffic drum and a pothole too, and a van, a wheel loader, nine site items and five kinds of pavement damage that are not placed yet. Not seen in MSFS yet. |
| ✅ **Pasted NOTAMs** | From any country, in the ICAO format. |
| 🧪 **Your SimBrief plan** | Type your username, no key and no password. The NOTAMs of your origin, destination and alternates come from your latest plan. Not tried with a real plan yet. |
| 🔜 **Any airport, by itself** | Worldwide NOTAMs without a key for you, once the project has access to a source. |
| 🔜 **Add-on inside the simulator** | A toolbar panel and a module, in place of the Windows app used for development. Whether a module can place objects is still to be tried in MSFS. |
| 🔜 **Easy to use** | Switches for each type of object, density, English and Portuguese. |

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
