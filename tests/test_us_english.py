"""Prose and code use US spelling (owner rule). History in the changelogs is not checked."""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
_BANNED = re.compile(
    r"colour|behaviour|neighbour|centre|favour|honour|licence|labelled|artefact|judgement"
    r"|cancelled|modelling|greyscale"
    r"|\b(?:normal|initial|serial|recogn|organ|optim|minim|maxim|summar|custom|final|util|standard)"
    r"is(?:e|es|ed|ing|ation)\b",
    re.IGNORECASE,
)


def _files() -> list[Path]:
    found = [ROOT / "README.md", ROOT / "pyproject.toml"]
    for folder, pattern in [
        ("src", "*.py"),
        ("tests", "*.py"),
        ("tools", "*.py"),
        ("docs", "*.md"),
    ]:
        found += sorted((ROOT / folder).rglob(pattern))
    return [
        p for p in found if p.name not in {"changelog.md", "test_us_english.py"} and p.is_file()
    ]


def test_no_british_spellings() -> None:
    hits = [
        f"{path.relative_to(ROOT)}:{n}: {match.group()}"
        for path in _files()
        for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1)
        for match in _BANNED.finditer(line)
    ]
    assert not hits, "use US spelling:\n" + "\n".join(hits)
