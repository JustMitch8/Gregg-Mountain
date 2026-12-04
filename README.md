# Gregg Mountain

A Gregg shorthand learning app, plus the dictionary that feeds it.

```
index.html            the core app (GitHub Pages serves this)
review.html           annotation applet for the dictionary, linked from the app footer
data/                 ALL data: dictionary files, rules, source images, schemas, exports
  units.jsonl words.jsonl rules.jsonl     compiled, read by the apps (generated, do not edit)
  events.jsonl                            append-only annotation log: the source of truth for human work
  units.meta.jsonl words.meta.jsonl       authored metadata
  inbox/                                  drop annotation exports here (one file per session)
  export/app-shapes.json                  shapes in the core app's frame (generated)
  sources/ schema/ README.md CHANGELOG.md
scripts/              build and seeding scripts (Python)
.github/workflows/    automatic build when the inbox changes
```

## Annotating
1. Open `review.html` on your Pages address, review shapes, press Export, copy.
2. On GitHub: Add file, Create new file, `data/inbox/<date>-<you>.jsonl`, paste, commit.
3. The Action merges the inbox into `events.jsonl`, rebuilds, validates, exports and commits. If validation fails nothing is committed.

## Local use
`python3 -m http.server` in this folder, then open http://localhost:8000. Build by hand: `python3 scripts/ingest_inbox.py && python3 scripts/build.py && python3 scripts/validate.py && python3 scripts/export_app.py`.

## Before making the repo public
The word crops and book pages come from a 1931 publication (US public domain from 1 January 2027, as understood; check). Keep the repo private until then, or ignore `data/sources/book5000/` and `data/sources/words/` (see `.gitignore`).

See `data/README.md` for the dictionary design and `data/CHANGELOG.md` for schema changes.
