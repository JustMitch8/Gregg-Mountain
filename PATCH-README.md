# Patch 4: Grascii standardisation (step 1 + 2)

New
- scripts/_miniparquet.py        pure-python parquet reader (no pyarrow needed)
- scripts/import_grascii.py      parquet -> data/grascii/anniversary.jsonl  (python scripts/import_grascii.py <parquet> [--images <dir>])
- scripts/grascii_compare.py     compares Grascii with our unit sequences -> data/reports/grascii-vs-ours.md|json, data/grascii/proposed-units.jsonl
- data/grascii/unit-map.json     Grascii token <-> our unit id; units we still lack (ted-ded, men-mem, ld, ss, x, xs, A&E, A&')
- data/grascii/anniversary.jsonl 17,766 forms: word, grascii, tokens, units, disjoined, above_line
- data/grascii/proposed-units.jsonl  suggested replacement unit sequences (NOT applied)
- data/reports/grascii-vs-ours.md|json

Nothing existing is changed.
