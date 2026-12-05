"""Regression: no ``ehyp/`` source cites the superseded SEMANTICS_V2.

Fail if any ``ehyp/`` source file still cites SEMANTICS_V2 in a way
that should cite docs/SEMANTICS.md instead.
"""
from __future__ import annotations

from pathlib import Path

import pytest

V2_PATTERNS = ("SEMANTICS_V2 §", "SEMANTICS V2 §", "v2 §")
# Allowlist: files that legitimately need to compare V2 vs V3. Empty by default.
ALLOWLIST: set[str] = set()

_ROOT = Path(__file__).resolve().parents[2]
_FILES = sorted(p for p in (_ROOT / "ehyp").rglob("*.py"))


@pytest.mark.parametrize("path", _FILES, ids=lambda p: str(p.relative_to(_ROOT)))
def test_no_v2_section_refs(path: Path) -> None:
    text = path.read_text()
    for pat in V2_PATTERNS:
        if str(path.relative_to(_ROOT)) in ALLOWLIST:
            continue
        assert pat not in text, (
            f"{path.relative_to(_ROOT)} still cites V2 ({pat!r}); "
            f"cite docs/SEMANTICS.md"
        )
