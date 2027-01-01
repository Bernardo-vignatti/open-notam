# Contributing

Thank you for helping. You can write in English or Portuguese. *Pode escrever em português.*

## Without writing code

- **A notice it should understand:** paste its text in a [new issue](https://github.com/Bernardo-vignatti/open-notam/issues/new/choose), and say what you expected to see. This is the most useful thing right now.
- **A vehicle, an object or an idea:** same place. The [roadmap](ROADMAP.md) shows what is already planned.

## With code

1. Open an issue first for anything bigger than a fix, so that nobody does the same work twice.
2. [How to run it](#running-it) is below. You do not need the simulator.
3. Before the pull request, `npm run typecheck` and `npm test` have to pass. A new kind of notice comes with a test, with the text of a real one when possible.

When a notice is not clear, Open-NOTAM places nothing and says why. Nothing ever goes on a runway in use. Please keep both.

## With 3D models

[models/README.md](models/README.md) explains how they are made. Three rules have no exceptions:

- **Everything is original.** Nothing extracted from the simulator, from NOTAMO or from any other add-on, not even as a reference for measuring.
- **No brands.** Real machines are a reference for shape and proportion. No logos, names, or a design that belongs to one maker.
- Models are shared under [CC BY 4.0](models/LICENSE.md), and code under [MIT](LICENSE).

## Running it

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
