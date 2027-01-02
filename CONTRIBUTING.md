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

Needs Node.js 22.12 or newer. You do not need the simulator.

```powershell
npm install
npm run module     # the module that runs inside MSFS, in .module\; needs a compiler, see below
npm run panel      # the panel, in .package\; .package\demo.html opens in any browser, with a make-believe simulator
npm test           # notices, hours, placement, panel, SimConnect protocol and translations
npm run test:module # builds the module and runs it next to a make-believe MSFS
npm run test:panel # uses the panel as the game would (needs Playwright)
npm run models     # 3D models, see models/README.md
npm run objects    # puts the finished models in the package in .package\, after npm run panel
npm run weigh      # what each scene costs the simulator, by the rules in its documentation, after npm run objects
```

There is also a Windows window with the same panel, to talk to a simulator from outside it. It is only for development and will not be released.

```powershell
npm run sim        # fake MSFS on port 5010
npm run dev        # opens the window; set OPEN_NOTAM_SIM=5010 to use the fake MSFS
npm run test:e2e   # drives the window next to the fake MSFS (needs Playwright)
```

The panel is in `src/panel/`. The browser inside MSFS 2020 is from 2016, so `npm run typecheck` and `npm run panel` refuse anything newer than it knows, and CSS has no grid and no gap. `package/` is the project for the package tool of the MSFS SDK, see below.

The module is in `src/module/`, in C++. It reads the airport from the scenery and where the aircraft is, creates the objects and removes them, and the panel decides everything else. How they talk is at the top of `src/panel/module.ts`. It builds without the MSFS SDK, as `msfs.h` has the little it uses, written from the public documentation. Never copy files from the SDK into this repository. On Ubuntu 24.04 it needs:

```bash
sudo apt install clang lld wasi-libc libc++-dev-wasm32 libclang-rt-dev-wasm32
```

On Windows, `npm run tools -- module` gets a compiler. Or take `module` from the files of the latest [test run](https://github.com/Bernardo-vignatti/open-notam/actions/workflows/tests.yml) and put it in `.module\`. Without it the panel still builds, with a stand-in for the module.

### Building the add-on for the simulator

This part needs Windows, MSFS 2020 and its SDK. To get the SDK, turn on Developer Mode in the options of the simulator, and in the menu that appears choose Help, SDK Installer. Visual Studio is not needed.

**To try it as it is:** take `package` from the files of the latest [test run](https://github.com/Bernardo-vignatti/open-notam/actions/workflows/tests.yml) and unzip it. It has the panel, the module and all the models. Close the simulator and double-click `build.cmd`. It runs the package tool of the SDK, checks that nothing is missing and puts `open-notam` in your Community folder.

**To change it:** close the simulator and double-click `play.cmd`, or run `npm run play`. It makes again only what changed since the last time, runs the tests, and then does the same as `build.cmd`. Once, before the first time:

```powershell
winget install OpenJS.NodeJS.LTS Git.Git GitHub.cli Python.Python.3.11
gh auth login      # so that it takes the finished models and the module from GitHub, instead of making all of them
npm install
npm run tools      # Python with Blender inside, in .tools\. Only for changing models
npm run tools -- module   # also the compiler of the module. Only for changing its C++, as it is a large download
```

The models are painted on the graphics card when Blender can use it (NVIDIA, AMD or Intel), and on the processor when it cannot. `$env:GPU=0` always uses the processor, and `$env:JOBS=3` makes three models at once.

If it does not find something, tell it where that is: `build.cmd -Sdk "D:\MSFS SDK" -Community "D:\Packages\Community"`. `play.cmd` takes the same.

**To make a version:** write its number in `package.json` (`npm version 0.2.0 --no-git-tag-version`) and its text in `docs/releases/`, and run `build.cmd -Zip`, which also makes the file that people download. A tag with the same number, as `v0.2.0`, makes the page of the version on GitHub as a draft, and the file is added there by hand.

`scripts/build-objects.mjs` gives each object its folder. MSFS hides a model with too many vertices for its size on the screen, so each one gets up to seven versions, and the script keeps the ones that look most like the original. It also puts in the lights, makes them flash, has the machines move, and makes one more model for each thing that a vehicle does ([how](models/README.md)). `src/sim/tool.mjs` is a make-believe package tool, which is strict about what the documentation says. The tests use it, as the real one needs the simulator.

The link from outside the simulator lives in `src/main/msfs/`, the fake simulator in `src/sim/` and what both sides share in `src/shared/`. What a notice means and where objects go is in `src/shared/notam/`, tested with official notices from DECEA. Texts are written in English in the code and translated in `src/shared/pt.ts`.
