# build123d on proximal

The owner requested a Python environment for parametric mechanical CAD on
2026-11-30. The dedicated environment is `~/.venvs/build123d` under the
`halbritt` account. Run a standalone model with:

```sh
~/.venvs/build123d/bin/python model.py
```

To recreate the environment from this directory:

```sh
uv venv --python /usr/bin/python3.12 ~/.venvs/build123d
uv pip sync --python ~/.venvs/build123d/bin/python requirements.txt
uv pip check --python ~/.venvs/build123d/bin/python
```

The installed versions include build123d 0.13.0 and cadquery-ocp-novtk
8.0.1.1.0. The shared `mechanical-cad` skill in skillpack includes a
plate-with-bore example that exports STEP and STL and checks the reimported
solid against the designed volume and dimensions.
