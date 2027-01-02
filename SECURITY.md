# Security

## Model

Open-NOTAM is a folder in Community: pages for the panel, a module in WebAssembly, and 3D models. Nothing runs outside the simulator, and nothing is installed on Windows. It opens no network port and has no accounts and no analytics.

- **The module** runs in the sandbox that the simulator has for WebAssembly. It reads airports and where your aircraft is, and creates and removes its own objects. It does not touch the aircraft, files or the network.
- **The panel** runs in the browser inside the simulator. It reads the notices and decides what goes where. What it gets from outside is only text: it is never run, and it is never put on the page as HTML.
- **On the internet** it only reads your latest flight plan from SimBrief, and only if you type a username. It asks for no password and no key. The username is saved on your PC and sent only to SimBrief. Pasted NOTAMs stay on your PC.
- The window in `src/main/` is for development and is not released.

## Reporting a problem

Open an issue without exploitable details asking for a private contact, or use GitHub's [private vulnerability reporting](https://github.com/Bernardo-vignatti/open-notam/security/advisories/new).
