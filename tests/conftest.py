"""
``tests/conftest.py`` — pytest config + xfail-reason aggregator + Lean banner.

Adds a ``pytest_report_header`` that aggregates xfail reasons by structured
category (``carrier-unwired``, ``matcher-unwired``, ``lean-skipped``, …) and a
banner when the live Lean gate is off.
"""
from __future__ import annotations

import os
import warnings
from collections import Counter


# Files under tests/ that LOOK like notebooks but should NOT be collected as
# tests (helpers + the unfilled template).
collect_ignore = [
    "_harness.py",
    "_lean.py",
    "_notebook.py",
    "_theorem.py",
    "theories/_catalog",
    "theories/_xfail.py",
    "_templates/integration_notebook.py",
]


_XFAIL_COUNTS: Counter[str] = Counter()


def _live_lean_on() -> bool:
    return os.environ.get("EHYP_LEAN_LIVE", "").strip().lower() in {"1", "true", "yes"}


def pytest_report_header(config) -> list[str]:
    """Loud-banner header printed once at session start."""
    state = (
        "ON (kernel will run)"
        if _live_lean_on()
        else "OFF (kernel SKIPPED — set EHYP_LEAN_LIVE=1)"
    )
    return [
        f"live-lean-gate: {state}",
        "xfail-reasons: structured (carrier-unwired / matcher-unwired / "
        "egg-emitter-unwired / egglog-emitter-unwired / foresight-emitter-unwired "
        "/ lean-skipped) — summary printed at session end",
    ]


def pytest_configure(config) -> None:
    """Loud warning when the live Lean gate is off — the offline golden gate
    cannot kernel-check a 'kernel-checkable' claim."""
    if _live_lean_on():
        return
    warnings.warn(
        "LIVE LEAN GATE NOT RUN: EHYP_LEAN_LIVE is unset, so the "
        "kernel-checking display cells in Lean-touching notebooks only render the "
        "EMITTED source — the Lean kernel never runs in this pytest run. Enable with:\n"
        "    EHYP_LEAN_LIVE=1 .venv/bin/python -m pytest tests/ -q\n"
        "(needs the Lean toolchain + mathlib oleans — run scripts/setup_lean.sh "
        "first; see scripts/check_lean.py for the dev short-circuit check).",
        stacklevel=0,
    )


def pytest_runtest_logreport(report) -> None:
    """Tally xfail reasons by structured category for the summary header."""
    if report.when != "call":
        return
    if getattr(report, "wasxfail", None):
        raw = report.wasxfail or ""
        # Try to extract the structured prefix (e.g. "reason: carrier-unwired: …").
        category = _extract_category(raw)
        _XFAIL_COUNTS[category] += 1


def pytest_terminal_summary(terminalreporter, exitstatus, config) -> None:
    """End-of-session summary: count xfails by structured category."""
    if not _XFAIL_COUNTS:
        return
    line = "xfailed: " + ", ".join(
        f"{cat}={n}" for cat, n in sorted(_XFAIL_COUNTS.items())
    )
    terminalreporter.write_sep("=", "xfail-reason summary")
    terminalreporter.write_line(line)


# Ordered longest-first so substring matching picks the most-specific category.
_KNOWN_CATEGORIES = (
    "foresight-emitter-unwired",
    "carrier-diagram-unwired",
    "diagram-carrier-unwired",
    "egglog-emitter-unwired",
    "lean-emitter-unwired",
    "egg-emitter-unwired",
    "matcher-unwired",
    "carrier-unwired",
    "lean-skipped",
)


def _extract_category(raw: str) -> str:
    """Pluck a structured xfail category from the xfail reason string."""
    for cat in _KNOWN_CATEGORIES:
        if cat in raw:
            return cat
    return "other"
