---
type: repo
key: pyzx
name: pyzx
title: "PyZX: Python library for the ZX-calculus"
authors: [Kissinger, van de Wetering]
repo_url: "https://github.com/zxcalc/pyzx"
license: Apache-2.0
fetch: "python3 scripts/fetch_references.py --repos --only pyzx"
entry_points: ["pyzx/simplify.py", "pyzx/rewrite_rules/", "pyzx/extract.py"]
summary: >
  Python library for large-scale automated ZX-calculus rewriting of quantum circuits:
  spider fusion, Clifford simplification, circuit extraction, optimisation passes.
consult_for: >
  Reference behaviour for the ZX doctrine (ehyp/theories/zx.py): spider fusion with
  phase addition, Hadamard handling, colour change, and simplification strategies.
---

# PyZX (upstream reference)

**Upstream:** https://github.com/zxcalc/pyzx · **License:** Apache-2.0 ·
**Survey:** `[vandewetering-2020-zx-calculus]`. Fetch a local clone with `python3 scripts/fetch_references.py --repos --only pyzx` (into `references/repos/pyzx/`, gitignored; pinned in `references/repos.toml`).

## When to consult

- **Spider fusion and phases.** The ZX doctrine (`ehyp/theories/zx.py`) and the phase
  value group (`ehyp/core/_valuegroup.py`, `ehyp/functors/_phase.py`) follow the
  standard rules; PyZX's rewrite rules are the executable reference.
- **Simplification strategies.** `pyzx/simplify.py` (`full_reduce`, `clifford_simp`, …) — a
  hand-written schedule over the same rules our saturation explores without a schedule.
- **Tests.** `tests/test_simplify.py`, `tests/test_remove_id_rule.py` are cited by the ZX
  integration notebook (`tests/theories/zx.py`).

## Entry points

| Path | Use |
|------|-----|
| `pyzx/rewrite_rules/` | individual ZX rewrite rules |
| `pyzx/simplify.py` | rule-application strategies |
| `pyzx/graph/` | graph backends for ZX-diagrams |
| `pyzx/extract.py` | circuit extraction from graph-like diagrams |
