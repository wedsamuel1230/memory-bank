---
name: memory-bank-management
description: "Use for persistent cross-session knowledge in memory-bank/. Covers read/write order, lifecycle hooks, fail-closed checkpoint support, dedup/archive rules, and uv-run automation."
---

# Memory Bank Management

Use this skill to keep `memory-bank/` recoverable, concise, and trustworthy across sessions.

## Load when

- touching `projectbrief.md`, `activeContext.md`, `SESSION.md`, `master-plan.md`, or `memory-bank/README.md`
- preparing for compaction or session recovery
- recording phase-ledger proof, blocked states, or lessons
- archiving, deduplicating, or validating memory files

## Canonical read order

1. `memory-bank/projectbrief.md`
2. `memory-bank/activeContext.md`
3. `memory-bank/SESSION.md`
4. `memory-bank/master-plan.md`

`logs/`, `archive/`, and `plans/` are on-demand search scope.

## Fail-closed support

- If proof is missing, record blocked state; do not claim checkpoint success.
- Repair merge markers/duplicate contradictory entries before trusting memory state.
- Keep blockers, proof refs, and next actions explicit for phase-ledger alignment.

## Lifecycle hooks

Canonical file schemas live in `references/file-formats.md`; this section summarises them.

### on-init
1. Read files in canonical order.
2. If `SESSION.md` index has >20 rows, archive old rows and keep latest 10.
3. If >10 rows without distillation, flag need to distill lessons.
4. Resume from `activeContext.md` recovery instructions.

### on-end
1. Flush working state to `activeContext.md`.
2. Append a heading-block entry to `SESSION.md`: `## YYYY-MM-DD — <title>`; version is an optional `**Version:**` field, never part of the heading. Include Objective, Actions, Verified, Status. Two entries may share a date; order is positional. If today's entry already exists, update it instead of appending a second one. `Verified` names the command and its result, or `Manual: <check>`, or `none`; never self-certify without evidence.
3. Write `logs/YYYY-MM-DD.md`.
4. Extract 1-3 lessons for `projectbrief.md` (user confirmation when required).
5. Update `master-plan.md` if milestones changed.

### pre-compact (hard rule)
Before context compaction/reset, immediately write current task, pending items, and recovery instructions to `activeContext.md`.

## Priority tags

| Tag | Meaning | Retention |
|-----|---------|-----------|
| `[P0]` | Permanent core knowledge | Never archive |
| `[P1]` | Important | Archive after ~90 days if unused |
| `[P2]` | Temporary | Archive after ~30 days |

Use type tags such as `[DEC]`, `[FACT]`, `[PREF]`, `[LESSON]`.  
Use `[PRIVATE]` for sensitive entries; do not propagate in shared contexts.

## Dedup and archive policy

- Before appending to `projectbrief.md` or `SESSION.md`, update equivalent existing entries instead of duplicating.
- Archive when `SESSION.md` index exceeds 20 entries: move oldest to `archive/sessions-YYYY.md`, keep latest 10.

## Allowed write paths

- `memory-bank/projectbrief.md`
- `memory-bank/activeContext.md`
- `memory-bank/SESSION.md`
- `memory-bank/master-plan.md`
- `memory-bank/README.md`
- `memory-bank/logs/*.md`
- `memory-bank/archive/*.md`
- `memory-bank/plans/*.md`

## Bundled resources

| Need | Resource |
|------|----------|
| Starter files | `templates/`, `templates.obsidian/` |
| Tag semantics | `references/tag-system.md` |
| Required file formats | `references/file-formats.md` |
| Lifecycle details | `references/lifecycle-hooks.md` |
| Evolution lessons | `references/skill-building-lessons.md` |

## Automation commands (uv)

```bash
uv run scripts/init_memory_bank.py /path/to/project
uv run scripts/validate_memory_bank.py /path/to/project
uv run scripts/validate_memory_bank.py /path/to/project --fix
uv run scripts/archive_sessions.py /path/to/project --threshold 20 --keep 10
uv run scripts/sync_context.py /path/to/project --task "Current task" --pending "Item 1,Item 2"
uv run scripts/distill_lessons.py /path/to/project --output projectbrief.md
uv run scripts/meditate_sessions.py /path/to/project
```

## Practical defaults

- Keep entries concise and evidence-backed.
- Prefer updates over append spam.
- Persist enough state to resume deterministically after interruption.

