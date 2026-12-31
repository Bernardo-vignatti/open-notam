# Contributing

Thank you for helping. You can write in English or Portuguese. *Pode escrever em português.*

## Without writing code

- **A notice it should understand:** paste its text in a [new issue](https://github.com/Bernardo-vignatti/open-notam/issues/new/choose), and say what you expected to see. This is the most useful thing right now.
- **A vehicle, an object or an idea:** same place. The [roadmap](ROADMAP.md) shows what is already planned.

## With code

1. Open an issue first for anything bigger than a fix, so that nobody does the same work twice.
2. The README explains [how to run it](README.md#development). You do not need the simulator.
3. Before the pull request, `npm run typecheck` and `npm test` have to pass. A new kind of notice comes with a test, with the text of a real one when possible.

When a notice is not clear, Open-NOTAM places nothing and says why. Nothing ever goes on a runway in use. Please keep both.

## With 3D models

[models/README.md](models/README.md) explains how they are made. Three rules have no exceptions:

- **Everything is original.** Nothing extracted from the simulator, from NOTAMO or from any other add-on, not even as a reference for measuring.
- **No brands.** Real machines are a reference for shape and proportion. No logos, names, or a design that belongs to one maker.
- Models are shared under [CC BY 4.0](models/LICENSE.md), and code under [MIT](LICENSE).
