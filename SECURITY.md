# Security

## Model

Open-NOTAM opens no network port. It has no accounts and no analytics.

- It connects to MSFS on this PC through SimConnect. It reads airports, and creates and removes its own objects.
- This version does not use the internet.
- The interface runs in a sandbox and can only ask the app for the state and for an airport by its code.
- The installer is not code-signed.

## Reporting a problem

Open an issue without exploitable details asking for a private contact, or use GitHub's [private vulnerability reporting](https://github.com/Bernardo-vignatti/open-notam/security/advisories/new).
