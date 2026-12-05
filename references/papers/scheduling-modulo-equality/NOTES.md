---
type: paper
key: hong-2026-scheduling-modulo-equality
title: "A Joint Approach to Instruction Scheduling and Algebraic Rewriting with E-Graphs"
authors: [Hong, Soi, Aiken]
year: 2026
venue: "EGRAPHS 2026"
url: "https://pldi26.sigplan.org/details/egraphs-2026-papers/15/A-Joint-Approach-to-Instruction-Scheduling-and-Algebraic-Rewriting-with-E-Graphs"
slug: scheduling-modulo-equality
summary: >
  Scheduling Modulo Equality (SME): the first joint approach to instruction scheduling and algebraic
  rewriting via e-graphs. Standard equality saturation does the algebraic rewriting; a novel
  integer-linear-programming (ILP) formulation of instruction scheduling drives e-graph extraction. On
  polynomial evaluation and prefix sum (CPU + GPU) it finds schedules up to 2.15× faster than optimized
  baselines.
consult_for: >
  Extraction-as-scheduling via ILP — a cost model where the extraction objective is a downstream schedule,
  not just node count. Pairs with the ASP-extraction paper [yang-2026-asp-egg-extraction] as the
  constraint-solver view of min-cost extraction (functors/carrier_diagram).
---

# A Joint Approach to Instruction Scheduling and Algebraic Rewriting with E-Graphs

**Cite as:** Hong, Soi & Aiken (2026), *A Joint Approach to Instruction Scheduling and Algebraic Rewriting with E-Graphs* · **EGRAPHS 2026** · **Source:** see `SOURCE.md`

> **Provenance caveat.** Entry from the EGRAPHS 2026 program abstract only — no attachment on the
> conference site and no arXiv preprint at the time of writing (note: the same authors' *Rewrite System
> Showdown* [hong-2026-rewrite-showdown] is on arXiv, but this scheduling paper is not).

## Abstract (from the program page)

> We present Scheduling Modulo Equality (SME), the first joint approach to instruction scheduling and
> algebraic rewriting with e-graphs. SME uses standard equality saturation for algebraic rewriting, but a
> novel integer-linear programming formulation of instruction scheduling for e-graph extraction. We apply
> SME to polynomial evaluation and prefix sum on CPU and GPU and show that it is able to find instruction
> schedules that achieve up to a 2.15× speedup over optimized baselines.

## When to consult this paper (for e-hyp engine)

- **Extraction with a rich objective.** The e-hyp engine's extraction is min-cost over a quantale
  (`ehyp/core/_additive.py`, `functors/carrier_diagram.py`; `docs/SEMANTICS.md` §12). SME shows extraction driven by
  a *downstream* objective (instruction schedule) expressed as ILP — a template if we ever want to extract
  a diagram optimized for a target cost model (e.g. gate count, circuit depth, a functor's emit cost)
  rather than raw node count.
- **Constraint-solver extraction family.** Read together with *Answer Set Programming for Egg Extraction*
  [yang-2026-asp-egg-extraction] (ASP) — SME (ILP) and Yang–Sergey (ASP) are the two EGRAPHS 2026
  declarative-solver takes on optimal extraction.

## Open questions / things to verify (once the full text is available)

- The ILP formulation (variables/constraints coupling scheduling to e-node selection).
- How saturation and extraction are staged (one-shot vs. iterated), and ILP solve-time scaling.

## References to follow up

- Yang & Sergey (2026), *Answer Set Programming for Egg Extraction and More* [yang-2026-asp-egg-extraction].
- Hong et al. (2026), *Rewrite System Showdown* [hong-2026-rewrite-showdown] (same group).

## File map

- `source-url.txt` — the EGRAPHS 2026 details page (abstract source)
- `SOURCE.md` — provenance (abstract-only)
