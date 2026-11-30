# Mechanical CAD on proximal, talos and archon

Each host has the same three CAD tools under the owner's account. The
`mechanical-cad` skill in `~/git/skillpack` covers their normal entry points.
Install from this directory. The Python locks target CPython 3.12 on Linux x86-64.
The separate environments preserve the native Open CASCADE version required by
each library. On headless Ubuntu, install `libgl1` for the CadQuery wheel.

```sh
uv venv --python 3.12 ~/.venvs/build123d
uv pip sync --python ~/.venvs/build123d/bin/python build123d-requirements.txt
uv pip check --python ~/.venvs/build123d/bin/python

uv venv --python 3.12 ~/.venvs/cadquery
uv pip sync --python ~/.venvs/cadquery/bin/python cadquery-requirements.txt
uv pip check --python ~/.venvs/cadquery/bin/python

./install-solidcraft
~/.local/bin/solidcraft-update --verify
```

Run a Python model with `~/.venvs/build123d/bin/python` or
`~/.venvs/cadquery/bin/python`. SolidCraft provides `~/.local/bin/solidcraft`
for the desktop and `~/.local/bin/solidcraft-cli` for headless jobs.
The installer also creates the desktop menu entry.

The SolidCraft updater reads the latest stable release from the
[tangency-labs repository](https://github.com/tangency-labs/solidcraft/releases/latest),
checks GitHub's SHA-256 for the versioned Linux bundle, runs both executables'
version checks, and reopens a 60 mm³ STEP solid before switching `current`.
Release directories under `~/.local/share/solidcraft-releases/` are immutable.
To return to a retained release, create a temporary symlink to its directory
and rename it over `current`. Coordinate rollback with the updater's
`update.lock`. The next scheduled update can select the latest release again.

Proximal uses its existing daily update bot. On Talos and Archon, install the
user timer and service from this directory:

```sh
install -Dm644 -t ~/.config/systemd/user solidcraft-update.{service,timer}
systemctl --user daemon-reload
systemctl --user enable --now solidcraft-update.timer
systemctl --user start solidcraft-update.service
systemctl --user list-timers solidcraft-update.timer
```

For standalone diagnosis, `solidcraft-update --check` reports the installed and
upstream releases. `--verify` tests the selected release offline. The timers
journal failures under `solidcraft-update.service`.
