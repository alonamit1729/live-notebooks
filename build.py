"""Build the live-notebook site: JupyterLite with the Pyodide kernel (Python in the browser).

    python3 build.py ../planar-distance-sets [--pyodide pyodide-314.0.6.tar.bz2]

reads the notebook and its support files from a checkout of alonamit1729/planar-distance-sets
(until 4 Dec 2026 they were in affinemess-applets/tools/16-7-proof) and writes the
static site to docs/ (served by GitHub Pages).  --pyodide bundles a local Pyodide distribution
(only for testing offline; the published site loads Pyodide from its CDN).

Three adjustments to plain JupyterLite 0.8.7, all checked here:
  * JupyterLite reads any file whose extension contains "json" (level5.jsonl,
    level6_sample.jsonl.gz) as one JSON document, which fails, and the kernel then cannot see
    the file.  The rule is narrowed to .json and .ipynb.
  * Files whose type Python's mimetypes does not know get text/plain (.jsonl) or
    application/gzip (.gz) in the contents index, so they reach the kernel byte for byte.
  * The live copy of the notebook marks its code cells as trusted, so the saved figures
    (SVG) show before anything is run, and gets a first cell saying how to run it.
overrides.json: autosave is off (a visitor's runs are not stored, and every visit starts from
the published notebook), and the floating cell toolbar is hidden (it covered the text of the
first cell).
"""
import glob
import json
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "docs")
CONTENTS = os.path.join(HERE, "_contents")

NOTEBOOKS = {
    # folder in the site: (folder in planar-distance-sets, notebook, files and folders to copy)
    "16-7-proof": ("seven-distances", "two-shapes.ipynb", [
        "fewdist.py", "figures.py", "data/L10.json", "data/solutions.json",
        "certificates/check.py", "certificates/generate.py", "certificates/summary.json",
        "certificates/level5.jsonl", "certificates/level6_sample.jsonl.gz",
        "certificates/level7_sample.jsonl.gz"] +
        [f"certificates/L{n}.json" for n in range(5, 11)] +
        ["fifteen/fifteen.py", "fifteen/solutions9.json", "fifteen/result.json"]),
}

BANNER = {
    "16-7-proof": (
        "**This is a live copy that runs in your browser** (Python via Pyodide; nothing is "
        "installed and nothing is sent anywhere). The outputs below are from the last run. "
        "To run it yourself: **Run ▸ Run All Cells**. The whole notebook takes about five "
        "minutes. Changes are not kept unless you save them (File ▸ Save); reloading the page "
        "starts again from the published notebook. The source is "
        "[planar-distance-sets/seven-distances]"
        "(https://github.com/alonamit1729/planar-distance-sets/tree/main/seven-distances)."),
}


def assemble(src_repo):
    shutil.rmtree(CONTENTS, ignore_errors=True)
    for folder, (src, nb, files) in NOTEBOOKS.items():
        base = os.path.join(src_repo, src)
        for f in files:
            dst = os.path.join(CONTENTS, folder, f)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copy2(os.path.join(base, f), dst)
        book = json.load(open(os.path.join(base, nb), encoding="utf-8"))
        for cell in book["cells"]:
            if cell["cell_type"] == "code":
                cell.setdefault("metadata", {})["trusted"] = True
        book["cells"].insert(0, {"cell_type": "markdown", "metadata": {},
                                 "source": BANNER[folder]})
        with open(os.path.join(CONTENTS, folder, nb), "w", encoding="utf-8") as fh:
            json.dump(book, fh, ensure_ascii=False, indent=1)


def build(pyodide):
    for f in glob.glob(os.path.join(HERE, ".jupyterlite.doit.db*")):
        os.remove(f)
    shutil.rmtree(OUT, ignore_errors=True)
    wheels = glob.glob(os.path.join(HERE, "wheels", "*.whl"))
    cmd = ["jupyter", "lite", "build", "--lite-dir", HERE, "--contents", CONTENTS,
           "--output-dir", OUT] + [a for w in wheels for a in ("--piplite-wheels", w)]
    if pyodide:
        cmd.append(f"--PyodideAddon.pyodide_url={pyodide}")
    subprocess.run(cmd, check=True, cwd=HERE)


def patch():
    for f in glob.glob(os.path.join(OUT, "**", "*.map"), recursive=True):
        os.remove(f)
    old, new = r"/\.(ipynb|[^/]*json[^/]*)$/", r"/\.(ipynb|json)$/"
    hits = [f for f in glob.glob(os.path.join(OUT, "build", "*.js"))
            if old in open(f, encoding="utf-8").read()]
    assert len(hits) == 1, hits
    s = open(hits[0], encoding="utf-8").read()
    assert s.count(old) == 1
    open(hits[0], "w", encoding="utf-8").write(s.replace(old, new))
    for f in glob.glob(os.path.join(OUT, "api", "contents", "**", "all.json"), recursive=True):
        d = json.load(open(f))
        changed = False
        for c in d.get("content") or []:
            if c["type"] == "file" and c["mimetype"] is None:
                c["mimetype"] = "application/gzip" if c["name"].endswith(".gz") else "text/plain"
                changed = True
        if changed:
            json.dump(d, open(f, "w"))
    open(os.path.join(OUT, ".nojekyll"), "w").close()
    # short links: <site>/<folder>.html opens that notebook (the site's own index.html must stay:
    # JupyterLite reads its configuration from it)
    for folder, (_, nb, _) in NOTEBOOKS.items():
        target = f"notebooks/index.html?path={folder}/{nb}"
        with open(os.path.join(OUT, f"{folder}.html"), "w") as fh:
            fh.write(f'<!DOCTYPE html><meta charset="utf-8"><title>{folder}</title>'
                     f'<meta http-equiv="refresh" content="0; url={target}">'
                     f'<p><a href="{target}">Open the notebook</a></p>\n')


if __name__ == "__main__":
    args = sys.argv[1:]
    pyodide = args[args.index("--pyodide") + 1] if "--pyodide" in args else None
    assemble(os.path.abspath(args[0]))
    build(pyodide and os.path.abspath(pyodide))
    patch()
    size = sum(os.path.getsize(os.path.join(d, f)) for d, _, fs in os.walk(OUT) for f in fs)
    print(f"docs/: {size / 1e6:.1f} MB")
