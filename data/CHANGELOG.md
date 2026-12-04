# Schema changelog

Schema 1 changes are additive only: nothing below invalidates earlier annotations.

## 1.1 (after researching the manual's writing and joining rules)
- New file `data/rules.jsonl` + `schema/rule.schema.json`; units and words reference rules by id (`rules`).
- Unit variant: optional `direction {travel, rotation, deep_end, source}` and `planned` flag; variant status gains `planned`.
- Units: `th.1`/`th.2` and `s.left`/`s.right` contexts now name their selection rules; diphthong composition decided (u, ow, oi composed; i is the broken circle); new unit `ing`; planned variants `o.mod`, `oo.under`.
- Circle traces re-oriented to counterclockwise (manual U1 para 3). Seed traces replaced by `auto:seed-v7` (no human traces existed).
- New entity `word`: `data/words.meta.jsonl`, compiled `words.jsonl`, `schema/word.schema.json`. Events carry `entity`.

## 1.0
- Units, events, compiled units, sources registry.
