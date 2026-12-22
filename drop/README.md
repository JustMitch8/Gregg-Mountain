# drop/ — upload here, the repository files it for you

Upload (Add file > Upload files) into this folder, then commit. The "Apply drop" workflow runs, puts each file where it belongs,
commits it with your message, and empties this folder.

**Every upload needs a message file**
- zip named `gregg-patch-4.zip` -> message file `gregg-patch-4.txt` (same name, .txt)
- loose files -> one `MESSAGE.txt`
- first line = the commit message; the rest (optional) = details. A line `ALLOW: data/some/file` lets that drop overwrite a protected file.

**Zips**: paths inside must start at the repository root (`scripts/…`, `data/…`). A single wrapper folder is stripped.
**Loose files** (handy on a phone): name them with `__` for folders, e.g. `scripts__trace_v2.py` -> `scripts/trace_v2.py`; `index.html` -> the root.

Protected: `.github/`, this folder, the two apply files, and add-only files (events.jsonl, generated words/units, sources).
If a drop fails, nothing changes and your files stay here: open the failed run in the Actions tab to see why, fix, upload again.
