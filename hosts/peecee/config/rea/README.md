# REA on peecee

Run `install.ps1` as `halbr` in native Windows PowerShell. It installs the
upstream `rea-agents@7.0.0` CLI with a private Node.js 24.23.0 runtime under
`%LOCALAPPDATA%\Programs\REA`. The launcher is `%USERPROFILE%\.local\bin\rea.cmd`.
The installer checks the Node archive against its published SHA-256 and
installs the npm package with lifecycle scripts disabled. Agent profiles are
configured separately.

From a fresh login, run `rea.cmd --version`. The existing
[PyGhidra MCP installation](../pyghidra-mcp/README.md) supplies Ghidra 12.2
and JDK 25. Use `rea.cmd doctor --provider ghidra --json` for the scoped
readiness result. The skillpack skill `rea` covers local archive and
JavaScript application inspection. [Upstream REA](https://github.com/morluto/rea)
