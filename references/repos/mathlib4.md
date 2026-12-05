---
type: repo
key: mathlib4
name: mathlib4
title: "Mathlib: the Lean 4 mathematical library"
authors: ["The mathlib Community"]
repo_url: "https://github.com/leanprover-community/mathlib4"
license: Apache-2.0
fetch: "python3 scripts/fetch_references.py --repos --only mathlib4"
entry_points: ["Mathlib/CategoryTheory/Monoidal/Basic.lean", "Mathlib/CategoryTheory/Monoidal/Braided/Basic.lean", "Mathlib/CategoryTheory/Closed/Monoidal.lean", "Mathlib/CategoryTheory/Monoidal/Rigid/Basic.lean"]
summary: >
  Lean 4's mathematical library, including formalised monoidal, braided, symmetric,
  closed, rigid and cartesian category theory.
consult_for: >
  How doctrine laws are stated as Lean typeclasses, for the experimental Lean export
  (ehyp/functors/carrier_as_proof_lean/).
---

# Mathlib (upstream reference)

**Upstream:** https://github.com/leanprover-community/mathlib4 · **License:** Apache-2.0 ·
**Docs:** https://leanprover-community.github.io/mathlib4_docs/ · **Pin:** tag `v4.30.0`, matching
the root `lean-toolchain` and the mathlib rev required by `[cslib]`. Fetch a local clone with `python3 scripts/fetch_references.py --repos --only mathlib4` (into `references/repos/mathlib4/`, gitignored; pinned in `references/repos.toml`).
The clone is large; the API docs usually suffice.

## When to consult

- **Lean export.** `ehyp/functors/carrier_as_proof_lean/` maps doctrines to Lean
  statements (`_doctrine_table.py`). The export is experimental: the live gate currently checks
  a placeholder theorem, so mathlib is the reference for what a faithful export must target.
- **Doctrine axioms.** Compare a presentation in `ehyp/theories/` with mathlib's class
  hierarchy: `MonoidalCategory`, `BraidedCategory`, `SymmetricCategory`, `MonoidalClosed`,
  rigid (`HasLeftDual`/`HasRightDual`), `CartesianMonoidalCategory`.

## Entry points

| Path | Use |
|------|-----|
| `Mathlib/CategoryTheory/Monoidal/Basic.lean` | monoidal categories, coherence data |
| `Mathlib/CategoryTheory/Monoidal/Braided/Basic.lean` | braided / symmetric |
| `Mathlib/CategoryTheory/Closed/Monoidal.lean` | monoidal closed |
| `Mathlib/CategoryTheory/Monoidal/Rigid/Basic.lean` | duals, rigid categories |
