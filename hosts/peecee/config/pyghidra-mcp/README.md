# PyGhidra MCP on peecee

The Windows account `halbr` runs PyGhidra MCP on demand. From a fresh
PowerShell session, use `pyghidra-mcp --help`. For a local MCP client, the
executable is `C:\Users\halbr\.local\bin\pyghidra-mcp.exe` and the arguments
are `--transport stdio`. Choose a working directory where the account can
create its Ghidra project.

Run `install.ps1` as the Windows user to reproduce the installation. It
verifies the Ghidra and JDK archive hashes and installs both under
`%LOCALAPPDATA%\Programs\PyGhidra-MCP`. It sets the user variables
`GHIDRA_INSTALL_DIR` and `JAVA_HOME` and installs the Python tool into an
isolated uv environment. Start a new client process to pick up the variables.

The installation uses PyGhidra MCP 0.3.0, Ghidra 12.2, Temurin JDK
25.0.5.1+2 and Python 3.13. JPype 1.8.1 raised Java class initialization
errors at startup on peecee. The installer pins 1.5.2 from the upstream
lockfile. [PyGhidra MCP](https://github.com/clearbluejar/pyghidra-mcp)
