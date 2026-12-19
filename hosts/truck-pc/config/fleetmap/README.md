# Fleetmap desktop

On December 18, 2026 the owner requested Fleetmap for use on demand. Launch
**Fleetmap** from the desktop or Start menu as `halbritt`. The per-user Windows
installation lives at `%LOCALAPPDATA%\Fleetmap`. It uses the installed WebView2
runtime. No developer tools, login task or always-on server are needed.

## Installation and verification

Used the December 10 x64 NSIS build from Peecee at
`C:\fleetmap\desktop-build\cargo\release\bundle\nsis\Fleetmap_0.1.0_x64-setup.exe`.
The four changed workbench source files on that builder matched
[Fleetmap main at 6aae145](https://github.com/halbritt/fleetmap/tree/6aae14557f3afd364e250e52d2fbb8bf9590bf93).
The build has no embedded source revision attestation. Check the installer
hash before running it with `/S` as the intended user. Both installed executables
matched Peecee's installed copies.

| File | SHA-256 |
|---|---|
| NSIS installer | `37fe15986cc2ed05b507a5bc7ff10c9714ffbd4957aace4d457acc96340eff6f` |
| fleetmap-desktop.exe | `272b2143f61600e081b267e3f0af10a6292d5cb93f1d0c88d93a6624d3a80c0b` |
| backend/fleetmap-backend.exe | `dc03fc2a3a4a99428820f693ec20814d7189f85cb6a7b42281b9f6b3cd0d6174` |

The interactive, non-elevated check found a responding Fleetmap window and a
backend listening on loopback. GET /api/v1/health returned `ok` and GET /
returned HTTP 200. Closing the main window ended both processes. No radio
was read or programmed. To remove the app use Apps & features under the same
account and retain any operator workspaces.
