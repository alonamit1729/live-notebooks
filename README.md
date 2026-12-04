# Live notebooks

Notebooks from [affinemess.com](https://affinemess.com) that run in the reader's browser:
[JupyterLite](https://jupyterlite.readthedocs.io) with the Pyodide kernel (CPython compiled to
WebAssembly). The site in `docs/` is static and served by GitHub Pages. Nothing is installed and
nothing runs on a server. Pyodide itself, with SymPy and mpmath, is loaded from its CDN.

| link | notebook | source |
|---|---|---|
| `16-7-proof.html` | *Two shapes at the limit*: g(7) = 16, the two sixteen-point and sixteen fifteen-point seven-distance sets. Run All takes about five minutes in Chromium. | `planar-distance-sets/seven-distances` |

## Rebuilding

The notebooks and their support files are copied from a checkout of
`alonamit1729/planar-distance-sets` (before 4 Dec 2026: `affinemess-applets/tools/16-7-proof`); the site is
rebuilt and committed when they change.

    python3 -m venv venv && . venv/bin/activate
    pip install -r requirements-build.txt
    python3 build.py ../planar-distance-sets          # writes docs/

`build.py` explains the three adjustments it makes to plain JupyterLite (a file-type rule,
MIME types for `.jsonl` and `.gz`, trusted cells and a first "how to run" cell in the live copy).
`wheels/` holds `comm`, which the kernel needs and which Pyodide does not ship. Autosave is off
(`overrides.json`), so every visit starts from the published notebook.

Tested: the whole notebook runs in headless Chromium in about 280 seconds, with the same output as
the published notebook (with a local copy of Pyodide 314.0.6, the version the kernel loads from
the CDN).
