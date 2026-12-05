# Aircrafts

A skeet-shooting example: an aircraft at the bottom, enemies that fly down, and
circles that shoot them. `main.py` is the program, `images/` holds the sprites,
and `index.html` runs it in the browser with Pyodide.

## Running it locally

```sh
python serve.py
```

`serve.py` rebuilds `files.json` from the files in this folder, serves the
directory on <http://localhost:8000> with CORS enabled, and the page then copies
every listed file into the Pyodide file system and runs `main.py`.

## Why the wheel is committed

`miniworlds-3.0.2.11-py3-none-any.whl` is vendored on purpose. It is not the
wheel that PyPI serves under the same version: this one is built for the
browser. Compared with the PyPI wheel it

- guards the "is `run()` present" check with `sys.platform != 'emscripten'`,
- awaits `start_mainloop()` instead of calling `asyncio.run()` inside a running
  event loop, which is what Pyodide requires,
- awaits `worlds_manager.reload_all_worlds()` and drops the debug prints.

Installing the PyPI wheel of that version instead would stop at
`asyncio.run() cannot be called from a running event loop`. Later miniworlds
versions ship the browser support in the released wheel, so a port of this
example to miniworlds 4.x can install from PyPI and delete the file.
