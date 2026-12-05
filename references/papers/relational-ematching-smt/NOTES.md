---
type: paper
key: shah-2026-relational-ematching-smt
title: "Relational E-matching in an SMT solver"
authors: [Shah, Heule, Parno, Willsey]
year: 2026
venue: "EGRAPHS 2026"
url: "https://pldi26.sigplan.org/details/egraphs-2026-papers/10/Relational-E-matching-in-an-SMT-solver"
slug: relational-ematching-smt
summary: >
  First implementation of relational e-matching (patterns as conjunctive queries / joins) inside an SMT
  solver (Sundance). The core difficulty is backtracking — undoing prior matching decisions — solved with
  backtrackable indices and a left-deep binary-join e-matching algorithm. Median 25× speedup over
  top-down e-matching on synthetic benchmarks, but a 1.77× median slowdown on Verus program-verification
  benchmarks; ends with future work to close that gap.
consult_for: >
  Relational e-matching with backtracking (backtrackable indices, left-deep binary join) — a
  reference for making a relational matcher incremental/undoable, and a cautionary data point on where
  relational e-matching underperforms top-down (real-workload index maintenance cost).
---

# Relational E-matching in an SMT solver

**Cite as:** Shah, Heule, Parno & Willsey (2026), *Relational E-matching in an SMT solver* · **EGRAPHS 2026** · **Source:** see `SOURCE.md`

> **Provenance caveat.** Entry from the EGRAPHS 2026 program abstract only — no attachment on the
> conference site and no arXiv preprint at the time of writing. Everything below the abstract summary is inference.

## Abstract (paraphrased from the program page)

Relational e-matching has succeeded in equality saturation engines such as egglog but had not been
implemented in an SMT solver, where the key difficulty is *backtracking* (undoing earlier matching
decisions). The authors implement backtrackable indices and a left-deep binary-join e-matcher in the
Sundance SMT solver; on synthetic benchmarks the median speedup over top-down e-matching is 25.0×, but
on Verus program-verification benchmarks there is a median slowdown of 1.77×.

## When to consult this paper (for e-hyp engine)

- **Backtrackable relational e-matching.** The e-hyp engine's matcher is relational (an interpreted
  conjunctive-query join over SoA shards, `_ematch.py`; cf. `[zhang-2022-relational-e-matching]`). If we ever need to undo matches
  (embedding in search, speculative rewriting, or the semi-persistent mark/restore of
  [delmas-2026-semi-persistent-egraph]), this is the reference for backtrackable indices + left-deep
  binary join.
- **A cautionary benchmark.** The 25× synthetic speedup but 1.77× real-workload (Verus) slowdown is a
  concrete warning that relational e-matching's index-maintenance cost can dominate on real inputs —
  relevant to how any matcher benchmark should be designed.

## Open questions / things to verify (once the full text is available)

- The exact backtrackable-index data structure and its cost model (vs. Delmas's semi-persistent vector).
- Why Verus regresses — index rebuild churn, join order, or pattern shape?

## References to follow up

- Zhang et al. (2022), *Relational E-Matching* [zhang-2022-relational-e-matching].
- Delmas (2026), semi-persistent e-graph [delmas-2026-semi-persistent-egraph] (mark/restore for search).

## File map

- `source-url.txt` — the EGRAPHS 2026 details page (abstract source)
- `SOURCE.md` — provenance (abstract-only)
