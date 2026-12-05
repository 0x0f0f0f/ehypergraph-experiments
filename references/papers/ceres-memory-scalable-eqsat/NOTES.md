---
type: paper
key: pardeshi-2026-ceres
title: "CERES: Making Equality Saturation Memory-Scalable"
authors: [Pardeshi, Jain, Lochan, Tandon, Frigo, Sudusinghe, Lenadora, Mendis]
year: 2026
venue: "EGRAPHS 2026"
url: "https://pldi26.sigplan.org/details/egraphs-2026-papers/2/CERES-Making-Equality-Saturation-Memory-Scalable"
slug: ceres-memory-scalable-eqsat
summary: >
  CERES is a rewrite SCHEDULER that improves the memory scalability of equality saturation by
  approximating, each iteration, the subset of "important" rewrites to apply (rather than firing all
  matches). On Herbie's Hamming benchmark it reaches similar expression quality within an 8–12× lower
  memory budget, and at equal memory it cuts expression cost 40–62% versus the default Backoff Scheduler.
consult_for: >
  Rewrite SCHEDULING to bound e-graph memory growth — selecting an important subset of rewrites per
  iteration. Directly relevant to the matcher's `mask` rule-selection argument and scheduling
  strategies (`docs/SEMANTICS.md` §12) and to memory measurements.
---

# CERES: Making Equality Saturation Memory-Scalable

**Cite as:** Pardeshi et al. (2026), *CERES* · **EGRAPHS 2026** · **Source:** see `SOURCE.md`

> **Provenance caveat.** Entry from the EGRAPHS 2026 program abstract only — no attachment on the
> conference site and no arXiv preprint at time of writing. Below the abstract is inference.

## Abstract (paraphrased from the program page)

CERES is a rewrite scheduler aimed at the memory scalability of equality saturation; its core is an
algorithm approximating, per iteration, the subset of important rewrites to apply. Evaluated on
Herbie's Hamming benchmark (floating-point accuracy), it reaches similar expression quality within an
8–12× lower memory budget and, at equal memory, a 40–62% lower expression cost than egg's default
Backoff Scheduler.

## When to consult this paper (for e-hyp engine)

- **Scheduling as memory control.** In the e-hyp engine, rule selection is a runtime `int64` `mask`
  argument to the one `TheoryMatcher` (`functors/carrier_matcher/_driver.py`), and scheduling
  strategies are mask reweighting (`docs/SEMANTICS.md` §12). CERES is a concrete algorithm for
  *which* rewrites to enable each iteration to keep the e-graph small — a candidate policy for that
  mask, and a method for measuring memory.
- The comparison baseline (egg's **Backoff Scheduler**) is the natural baseline for such measurements.

## Open questions / things to verify (once the full text is available)

- The "importance" approximation algorithm (what signal ranks rewrites) and its overhead.
- Whether it generalizes off Herbie/FP to structural (string-diagram) rewriting.

## References to follow up

- Willsey et al. (2021), *egg* [willsey-2021-egg] (Backoff Scheduler baseline).
- Poseidon [qian-2026-poseidon] (also Herbie/FP, same EGRAPHS 2026 session).

## File map

- `source-url.txt` — the EGRAPHS 2026 details page (abstract source)
- `SOURCE.md` — provenance (abstract-only)
