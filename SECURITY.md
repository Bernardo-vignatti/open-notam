# Security

## Model

Open-NOTAM opens no network port. It has no accounts and no analytics.

- It connects to MSFS on this PC through SimConnect. It reads airports, and creates and removes its own objects.
- On the internet it only reads your latest flight plan from SimBrief, and only if you type a username. It asks for no password and no key. The username is saved on the PC and sent only to SimBrief. Pasted NOTAMs stay on the PC.
- The interface runs in a sandbox and can only ask the app for the state, read an airport, use pasted NOTAMs and load a plan.
- The installer is not code-signed.

## Reporting a problem

Open an issue without exploitable details asking for a private contact, or use GitHub's [private vulnerability reporting](https://github.com/Bernardo-vignatti/open-notam/security/advisories/new).
