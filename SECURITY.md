# Security

## Model

Open-NOTAM opens no network port. It has no accounts and no analytics.

- It connects to MSFS on this PC through SimConnect. It reads airports, and creates and removes its own objects.
- On the internet it only reads NOTAMs from DECEA's AISWEB, and only if you add your own key. Pasted NOTAMs stay on the PC.
- The AISWEB key is encrypted by Windows and never goes back to the interface. If encryption is not available, it is not saved.
- The interface runs in a sandbox and can only ask the app for the state, read an airport, use pasted NOTAMs and set the key.
- The installer is not code-signed.

## Reporting a problem

Open an issue without exploitable details asking for a private contact, or use GitHub's [private vulnerability reporting](https://github.com/Bernardo-vignatti/open-notam/security/advisories/new).
