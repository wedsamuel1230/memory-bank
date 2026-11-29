#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
TMP="$(mktemp -d "${TMPDIR:-/tmp}/memory-bank-test.XXXXXX")"
trap 'rm -rf "$TMP"' EXIT

mkdir -p "$TMP/memory-bank/logs"
{
  echo '# Session Log'
  echo
  for i in $(seq 1 20); do
    printf '## 2026-11-%02d — entry %d\n**Objective:** t%d\n\n' "$i" "$i" "$i"
  done
  echo '## 2026-11-29 — unversioned entry'
  echo '**Objective:** no version'
  echo
  echo '## 2026-13-45 — broken date'
  echo '**Objective:** invalid'
  echo
} > "$TMP/memory-bank/SESSION.md"

printf '%s\n' \
  '# 2026-11-29' \
  '- [LESSON] bare lesson' \
  '- [P1][LESSON][expires:2026-12-31] ranked lesson' \
  '- [P0][LESSON] permanent lesson' \
  > "$TMP/memory-bank/logs/2026-11-29.md"

printf '# Project Brief\n\n---\n## Lessons Learned\n' > "$TMP/memory-bank/projectbrief.md"

cd "$ROOT"

archive_out="$(uv run scripts/archive_sessions.py "$TMP" --threshold 20 --keep 10 2>&1)"
grep -q 'skipped 1 dated heading(s) with invalid dates' <<<"$archive_out"
grep -q 'Archived 11 entries' <<<"$archive_out"

kept="$(grep -c '^## 2026-11-' "$TMP/memory-bank/SESSION.md")"
[ "$kept" -eq 10 ] || { echo "FAIL: kept $kept entries, expected 10"; exit 1; }
bodies="$(grep -c '^**Objective:**' "$TMP/memory-bank/SESSION.md")"
[ "$bodies" -ge 10 ] || { echo "FAIL: kept bodies missing ($bodies)"; exit 1; }

archived="$(grep -c '^## 2026-11-' "$TMP/memory-bank/archive/sessions-2026.md")"
[ "$archived" -eq 11 ] || { echo "FAIL: archived $archived entries, expected 11"; exit 1; }

rerun_out="$(uv run scripts/archive_sessions.py "$TMP" --threshold 20 --keep 10 2>&1)"
grep -q 'No archiving needed: 10 entries' <<<"$rerun_out"

distill_out="$(uv run scripts/distill_lessons.py "$TMP" --output projectbrief.md 2>&1)"
grep -q 'bare \[LESSON\] entries defaulted to P2' <<<"$distill_out"
grep -q 'Appended 3 lessons' <<<"$distill_out"

echo 'ok: fixture passed'
