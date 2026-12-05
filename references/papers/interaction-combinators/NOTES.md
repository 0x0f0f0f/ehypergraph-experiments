---
type: paper
key: lafont-1997-interaction-combinators
title: "Interaction Combinators"
authors: [Lafont]
year: 1997
venue: "Information and Computation 137(1):69-101"
doi: "10.1006/inco.1997.2643"
url: "https://doi.org/10.1006/inco.1997.2643"
slug: interaction-combinators
summary: >
  A system of interaction combinators with only three symbols and six rules is a universal
  model of distributed computation; the symmetric combinators are Turing-complete, with
  atomic, local, deterministic (even on reduction sequences) rewriting that models
  parallel/distributed computation.
consult_for: >
  The canonical substrate of interaction nets / GoI / HVM as models of self-optimizing
  computation. Consult for: universality + Turing-completeness of local atomic
  graph rewriting, the strong determinism (result and reductions determinate) enabling
  parallelism, and the destructive-confluent design point that contrasts with additive
  non-destructive saturation.
---

# Interaction Combinators

*Lafont (1997)* — Information and Computation 137(1):69-101.

## What it is
Lafont's foundational paper: **interaction nets** with a minimal universal basis — *"a very simple system
of interaction combinators, with only three symbols and six rules, is a universal model of distributed
computation"*; the **symmetric combinators are Turing-complete**. Rewriting is **atomic + local**, and
the nets are **deterministic in a strong sense** (not only the result but the reductions are determinate),
which is what licenses parallel/distributed execution. Any interaction system translates into them.

## Relevance to e-hyp engine
The hard substrate of interaction nets / GoI / HVM2. It is the **opposite design point** to equality
saturation: destructive + confluent + committing (optimal parallel *evaluation*), where additive
saturation is non-destructive + phase-order-robust (optimization-as-search). A design hypothesis it
suggests: extract from the e-graph into an interaction-net evaluator. Not on arXiv: the source of record
is the Inf.&Comp. 1997 article (DOI 10.1006/inco.1997.2643).
