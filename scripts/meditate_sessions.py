#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# dependencies = ["typer>=0.9.0", "rich>=13.0.0"]
# ///
"""
Perform memory meditation every N sessions (default 5).

Meditation pass:
- merges duplicate lessons,
- flags contradictory lessons,
- marks stale lessons based on expires metadata.
"""

import datetime
import json
import re
from pathlib import Path
from typing import Any

import typer
from rich.console import Console

app = typer.Typer(help="Run periodic memory meditation over projectbrief lessons.")
console = Console()

LESSON_RE = re.compile(
    r"^\s*-\s*\[(P[012])\]\[LESSON\](?:\[expires:(\d{4}-\d{2}-\d{2})\])?\s*(.+?)\s*$",
    re.IGNORECASE,
)
SESSION_RE = re.compile(r"^##\s+\d{4}-\d{2}-\d{2}\s+[—-]\s+v[\d.]+", re.MULTILINE)


def _normalize(text: str) -> str:
    return re.sub(r"\s+", " ", text.strip()).casefold()


def _looks_contradictory(a: str, b: str) -> bool:
    tokens = [
        ("always", "never"),
        ("must", "must not"),
        ("enable", "disable"),
        ("sync", "skip"),
    ]
    ax = a.casefold()
    bx = b.casefold()
    return any((x in ax and y in bx) or (y in ax and x in bx) for x, y in tokens)


def _extract_lessons(content: str) -> list[tuple[str, str | None, str, str]]:
    lessons = []
    for raw_line in content.splitlines():
        match = LESSON_RE.match(raw_line)
        if not match:
            continue
        priority = match.group(1).upper()
        expires = match.group(2)
        text = match.group(3).strip()
        lessons.append((priority, expires, text, raw_line))
    return lessons


def meditate(memory_bank: Path, cadence: int) -> dict[str, Any]:
    session_file = memory_bank / "SESSION.md"
    projectbrief_file = memory_bank / "projectbrief.md"

    if not session_file.exists():
        raise FileNotFoundError(f"Missing SESSION.md: {session_file}")
    if not projectbrief_file.exists():
        raise FileNotFoundError(f"Missing projectbrief.md: {projectbrief_file}")

    session_content = session_file.read_text(encoding="utf-8")
    session_count = len(SESSION_RE.findall(session_content))
    if session_count == 0 or session_count % cadence != 0:
        return {
            "ran": False,
            "session_count": session_count,
            "reason": f"cadence not reached ({session_count} % {cadence} != 0)",
        }

    projectbrief_content = projectbrief_file.read_text(encoding="utf-8")
    lessons = _extract_lessons(projectbrief_content)

    deduped_map: dict[str, tuple[str, str | None, str]] = {}
    duplicates_removed = 0
    for priority, expires, text, _ in lessons:
        key = _normalize(text)
        if key in deduped_map:
            duplicates_removed += 1
            continue
        deduped_map[key] = (priority, expires, text)

    deduped_lessons = list(deduped_map.values())

    contradictions: list[str] = []
    for i in range(len(deduped_lessons)):
        for j in range(i + 1, len(deduped_lessons)):
            left = deduped_lessons[i][2]
            right = deduped_lessons[j][2]
            if _looks_contradictory(left, right):
                contradictions.append(f"{left} <-> {right}")

    today = datetime.date.today()
    outdated: list[str] = []
    for _, expires, text in deduped_lessons:
        if not expires:
            continue
        try:
            expiry = datetime.date.fromisoformat(expires)
        except ValueError:
            continue
        if expiry < today:
            outdated.append(text)

    return {
        "ran": True,
        "session_count": session_count,
        "duplicates_removed": duplicates_removed,
        "contradictions": contradictions,
        "outdated_patterns": outdated,
        "cadence": cadence,
        "summary": (
            f"Meditation completed at {session_count} sessions: "
            f"removed {duplicates_removed} duplicates, "
            f"flagged {len(contradictions)} contradictions, "
            f"found {len(outdated)} outdated lessons."
        ),
    }


@app.command()
def run(
    path: Path = typer.Argument(
        Path("."),
        exists=True,
        file_okay=False,
        dir_okay=True,
        help="Path to project root.",
    ),
    cadence: int = typer.Option(
        5,
        "--cadence",
        min=1,
        help="Run meditation every N sessions (default: 5).",
    ),
    output: Path | None = typer.Option(
        None,
        "--output",
        help="Optional output JSON path for automation handoff.",
    ),
) -> None:
    target = path.resolve()
    memory_bank = target / "memory-bank"
    result = meditate(memory_bank, cadence)

    if output is not None:
        output_path = output if output.is_absolute() else (target / output)
        output_path.write_text(
            json.dumps(result, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )

    if not result["ran"]:
        console.print(f"[yellow]Skip:[/yellow] {result['reason']}")
        raise typer.Exit(0)

    console.print("[green]Meditation complete[/green]")
    console.print(f"  Sessions: {result['session_count']}")
    console.print(f"  Duplicates removed: {result['duplicates_removed']}")
    console.print(f"  Contradictions: {len(result['contradictions'])}")
    console.print(f"  Outdated lessons: {len(result['outdated_patterns'])}")


if __name__ == "__main__":
    app()
