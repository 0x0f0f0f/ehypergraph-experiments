---
type: paper
key: coward-2026-rewriting-to-fixpoints
title: "From Rewriting to Fixpoints: Solving Recursive Equations with E-Graphs"
authors: [Coward, Zhang, Zucker, Silva]
year: 2026
venue: "EGRAPHS 2026"
url: "https://pldi26.sigplan.org/details/egraphs-2026-papers/12/From-Rewriting-to-Fixpoints-Solving-Recursive-Equations-with-E-Graphs"
slug: rewriting-to-fixpoints
summary: >
  Extends e-graph semantics to represent recursively defined (fixpoint) variables so equality
  saturation can reason about infinite structures (e.g. streams). The key device is a secondary
  "definitional" edge that links a variable to its definition without merging them, plus an
  e-graph-specific notion of bisimilarity to prove equality of recursively defined variables.
consult_for: >
  Proof/coinduction over infinite structures, "link-but-don't-merge" secondary edges (a design point
  for proof edges), and e-graph bisimilarity — relevant to any coinductive/traced
  doctrine and to proof production for recursive equalities.
---

# From Rewriting to Fixpoints: Solving Recursive Equations with E-Graphs

**Cite as:** Coward, Zhang, Zucker & Silva (2026), *From Rewriting to Fixpoints* · **EGRAPHS 2026** · **Source:** see `SOURCE.md`

> **Provenance caveat.** Entry from the EGRAPHS 2026 program abstract only — the extended-abstract PDF
> is not publicly downloadable from the conference site (no attachment, no arXiv preprint at the time
> of writing). Everything below the abstract summary is inference, flagged as such. Update with the
> full text when it appears.

## Abstract (paraphrased from the program page)

Fixpoint equations introduce variables by recursive definition, which allows reasoning about infinite
structures such as streams. The authors combine e-graph equality reasoning with reasoning about such
structures to prove equalities of recursively defined variables: they extend e-graph semantics to
represent these variables, give an e-graph-specific definition of bisimilarity, and add secondary
definitional edges that link (but do not merge) a variable with its definition. Three main challenges
are identified, each with a sketched solution.

## When to consult this paper (for e-hyp engine)

- **Secondary "link-but-don't-merge" edges** are a design analogue for proof/annotation edges in the
  e-hyp engine: an edge that carries a relationship without collapsing the two classes. If we ever
  represent recursive/traced feedback (the `trace` supply flag in `ehyp/core/enrichment.py`) or
  coinductive equalities, this is the reference pattern.
- **E-graph bisimilarity** — a proof principle for equality of infinite objects; relevant to proof
  production beyond finite congruence, and to any stream/coalgebra doctrine.
- Co-authored by **Philip Zucker** (whose *Omelets Need Onions* [zucker-2025-omelets-onions] and
  *Lifting E-Graphs* [zucker-2026-lifting-egraphs] are used elsewhere in these notes), so expect continuity
  with the semantic-e-id / structured-e-graph line.

## Open questions / things to verify (once the full text is available)

- The three "main challenges" and their sketched solutions (not in the abstract).
- How definitional edges interact with congruence closure and with the enriched `(σ,v)` union-find.
- Whether the bisimilarity check is decidable/complete on the relevant fragment.

## File map

- `source-url.txt` — the EGRAPHS 2026 details page (abstract source)
- `SOURCE.md` — provenance (abstract-only)
