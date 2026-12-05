# Setup — the optional Lean gate

The Python test suite needs no Lean. This page covers only the optional live Lean kernel gate for
`ehyp/functors/carrier_as_proof_lean/` (experimental: the live test checks a placeholder theorem,
see the status block in `docs/SEMANTICS.md`).

```bash
# 1. Python environment, with the optional lean-interact dependency
uv sync --extra test --extra lean

# 2. Lean toolchain (+ a locally built Lean REPL; idempotent, skips work already done)
bash scripts/setup_lean.sh

# 3. run the Lean functor notebook with the live kernel enabled
EHYP_LEAN_LIVE=1 .venv/bin/python -m pytest tests/functors/carrier_as_proof_lean.py -q
```

- **Toolchain pin.** The Lean version is pinned by the root `lean-toolchain` file
  (`leanprover/lean4:v4.30.0`). `scripts/setup_lean.sh` installs elan if missing, installs that
  toolchain (falling back to the GitHub release tarball when `release.lean-lang.org` is unreachable),
  and builds a Lean REPL against it in `~/.cache/ehyp/lean-repl` (override with `EHYP_LEAN_REPL`;
  force a rebuild with `EHYP_FORCE_LEAN_SETUP=1`).
- **What the live check actually uses.** `carrier_as_proof_lean.check` starts lean-interact's
  `AutoLeanServer` on a `TempRequireProject(require="mathlib")` with lean-interact's defaults. It does
  not pass the pinned toolchain or the REPL built by `setup_lean.sh`; that REPL (and `EHYP_LEAN_REPL`)
  is read only by `setup_lean.sh` and `scripts/check_lean.py`. The script builds it because
  lean-interact's REPL fork has no tag for the final `v4.30.0` toolchain (its newest is
  `…-v4.30.0-rc2`).
- **mathlib.** On first use lean-interact creates a temporary project requiring mathlib and runs
  `lake exe cache get`, which downloads several GB of prebuilt oleans; later runs reuse the cache.
- **Checking the install.** `.venv/bin/python scripts/check_lean.py` is a standalone diagnostic: it
  reports whether `lean` (at the pinned version), the locally built REPL and a mathlib cache are
  present, without starting the kernel. Nothing in `ehyp/` or `tests/` calls it.
- **Offline behaviour.** Without `EHYP_LEAN_LIVE=1` (or without `lean-interact` installed),
  `check` returns `None` and the notebook only asserts the emitted Lean source text; `tests/conftest.py`
  prints a warning that the live gate was skipped.
