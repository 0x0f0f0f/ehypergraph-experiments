"""Detect a usable Lean 4 + mathlib4 install on the current machine.

Standalone diagnostic: mirrors the short-circuit at the top of `scripts/setup_lean.sh`
from Python. Nothing in `ehyp/` or `tests/` calls it; `tests/conftest.py` only points
to it in its warning when the live gate is skipped.

Returns a dataclass; CLI mode prints a one-line summary + exit code 0/1.

Checks (all must hold):
  1. `lean` is on PATH and reports the pin version (from the repository-root
     `lean-toolchain`, defaulting to v4.30.0).
  2. The locally built REPL binary exists at `$EHYP_LEAN_REPL` (default
     `~/.cache/ehyp/lean-repl`). The live check in `functors/carrier_as_proof_lean/`
     does not use this REPL; it runs lean-interact with its defaults.

A mathlib olean cache hint is also reported (informational, not required): any
non-empty `*/build/lib/Mathlib` under `~/.cache/lean_interact`, `~/.cache/mathlib`
or `~/.lake`.

Not a kernel check — only "the chain is materialised". The kernel runs in tests.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_PIN = "leanprover/lean4:v4.30.0"
DEFAULT_REPL_DIR = Path(
    os.environ.get("EHYP_LEAN_REPL", str(Path.home() / ".cache" / "ehyp" / "lean-repl"))
)


@dataclass(frozen=True)
class LeanCheck:
    ok: bool
    pin: str
    lean_path: str | None
    lean_version: str | None
    repl_built: bool
    mathlib_cache_hint: Path | None
    reason: str

    def summary(self) -> str:
        if self.ok:
            return f"lean ok: {self.lean_version} @ {self.lean_path}; repl: {DEFAULT_REPL_DIR}"
        return f"lean not ready: {self.reason}"


def _read_pin() -> str:
    pin_file = REPO_ROOT / "lean-toolchain"
    if pin_file.is_file():
        return pin_file.read_text().strip() or DEFAULT_PIN
    return DEFAULT_PIN


def _lean_version(lean_path: str) -> str | None:
    try:
        out = subprocess.run(
            [lean_path, "--version"], capture_output=True, text=True, timeout=10
        )
    except (OSError, subprocess.TimeoutExpired):
        return None
    return out.stdout.strip() or None


def _find_mathlib_cache_hint() -> Path | None:
    # lean-interact's TempRequireProject builds mathlib oleans under its package cache.
    # We only need a "yes, there's something here" hint — the test path verifies
    # the actual kernel works. Common locations:
    candidates = [
        Path.home() / ".cache" / "lean_interact",
        Path.home() / ".cache" / "mathlib",
        Path.home() / ".lake",
    ]
    for root in candidates:
        if not root.is_dir():
            continue
        for hit in root.rglob("build/lib/Mathlib"):
            if hit.is_dir() and any(hit.iterdir()):
                return hit
    return None


def check() -> LeanCheck:
    pin = _read_pin()
    ver = pin.split(":", 1)[1].lstrip("v") if ":" in pin else pin.lstrip("v")

    lean_path = shutil.which("lean")
    if not lean_path:
        return LeanCheck(False, pin, None, None, False, None, "lean not on PATH")

    lean_version = _lean_version(lean_path)
    if not lean_version or ver not in lean_version:
        return LeanCheck(
            False, pin, lean_path, lean_version, False, None,
            f"lean version mismatch (need {ver}, got {lean_version!r})",
        )

    repl_bin = DEFAULT_REPL_DIR / ".lake" / "build" / "bin" / "repl"
    repl_built = repl_bin.is_file() and os.access(repl_bin, os.X_OK)
    if not repl_built:
        return LeanCheck(
            False, pin, lean_path, lean_version, False, None,
            f"local REPL not built at {DEFAULT_REPL_DIR} — run scripts/setup_lean.sh",
        )

    mathlib_hint = _find_mathlib_cache_hint()
    # mathlib hint is informational — first kernel call will populate it via
    # `lake exe cache get` if missing. Don't fail on it.

    return LeanCheck(True, pin, lean_path, lean_version, True, mathlib_hint, "ok")


def main() -> int:
    result = check()
    print(result.summary())
    return 0 if result.ok else 1


if __name__ == "__main__":
    sys.exit(main())
