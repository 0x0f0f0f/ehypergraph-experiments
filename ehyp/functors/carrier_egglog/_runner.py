"""Runner for emitted egglog source: subprocess to the installed `egglog` CLI.

# === EGGLOG RUNNER — subprocess only, no PyO3 ===
# Per ARCHITECTURE.md §9: external engines reached via generated source only.
"""
from __future__ import annotations

import shutil
import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class EgglogResult:
    """Result of running an egglog program."""
    exit_code: int
    stdout: str
    stderr: str
    verdict: bool   # True iff exit_code == 0 AND no "check fail" in stderr


def check_egglog_available() -> bool:
    """Return True iff the `egglog` CLI is on PATH."""
    return shutil.which("egglog") is not None


def run_egglog(source: str, *, timeout: float = 30.0) -> EgglogResult:
    """Run an egglog source string via the CLI subprocess.

    Returns an :class:`EgglogResult` with the verdict (True iff `check`
    statements all pass). Raises ``RuntimeError`` if egglog is unavailable.
    """
    if not check_egglog_available():
        raise RuntimeError(
            "egglog CLI not found on PATH — install via `cargo install egglog`"
        )

    with tempfile.NamedTemporaryFile(
        mode="w", suffix=".egg", delete=False,
    ) as f:
        f.write(source)
        src_path = Path(f.name)

    try:
        proc = subprocess.run(
            ["egglog", str(src_path)],
            capture_output=True, text=True, timeout=timeout,
        )
    finally:
        src_path.unlink(missing_ok=True)

    # egglog exits 0 if all checks pass; non-zero on check failure.
    verdict = (proc.returncode == 0)
    # Also scan for "check fail" markers to be defensive.
    combined = (proc.stdout + proc.stderr).lower()
    if "check fail" in combined or "failed" in combined:
        verdict = False

    return EgglogResult(
        exit_code=proc.returncode,
        stdout=proc.stdout,
        stderr=proc.stderr,
        verdict=verdict,
    )


__all__ = ["EgglogResult", "check_egglog_available", "run_egglog"]
