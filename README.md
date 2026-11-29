# memory-bank

A file-based, human-readable memory system for coding agents: a per-repo `memory-bank/`
directory that survives context loss, compaction and handoff.

The bank is plain markdown. A human stays the authority; no service, no embeddings, no
per-write model call. Extracted from `.agents/skills/memory-bank-management` in
`wedsamuel1230/hook` after the R1 schema/parser fixes (2026-11-29).

## Layout

| Path | What it is |
| --- | --- |
| `SKILL.md` | Agent skill: read order, lifecycle hooks, tags, dedup rules |
| `references/` | Canonical formats: `file-formats.md` is the single schema source |
| `templates/` | Starter files for a new bank |
| `scripts/` | `uv run` tools: init, validate, archive, distill, sync |
| `tests/` | Fixture test for archive/distill |
| `examples-sample-bank/` | A filled-in bank to copy from |

## Canonical rules

- Read order: `projectbrief.md → activeContext.md → SESSION.md → master-plan.md`; `glossary.md`
  is read when naming something; `logs/`, `archive/`, `plans/` are on demand.
- SESSION entry: `## YYYY-MM-DD — <title>`, optional `**Version:**` field, `**Verified:**`
  carrying `command → result`, `Manual: <check>`, or `none`.
- Claims are dated; code claims cite a commit; supersede instead of overwriting.
- Bare `[LESSON]` defaults to P2 and the distiller warns.

## Use

```bash
uv run scripts/init_memory_bank.py /path/to/project
uv run scripts/validate_memory_bank.py /path/to/project
uv run scripts/archive_sessions.py /path/to/project --threshold 20 --keep 10
uv run scripts/distill_lessons.py /path/to/project --output projectbrief.md
```

Install as an agent skill by copying this directory to `~/.omp/agent/skills/memory-bank-management`
(or symlinking it).

## Tests

```bash
bash tests/fixture_test.sh
```

Builds a throwaway bank with 21 entries, an invalid date, and mixed lesson tags; asserts archive
keeps 10 entries with bodies, reruns are no-ops, invalid dates warn, and lessons distill.

## Status

Published at https://github.com/wedsamuel1230/memory-bank (public). The `wedsamuel1230/hook` repo
still carries the older copy; upstream sync is pending.
