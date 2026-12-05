---
type: paper
key: baez-2009-rosetta-stone
title: "Physics, Topology, Logic and Computation: A Rosetta Stone"
authors: [Baez, Stay]
year: 2009
venue: "New Structures for Physics, Springer LNP 813"
arxiv: "0903.0340"
doi: "10.1007/978-3-642-12821-9_2"
url: "https://arxiv.org/abs/0903.0340"
slug: rosetta-stone
summary: >
  The canonical exposition of the analogy across physics (cobordisms), topology (tangles),
  logic (proofs) and computation (programs), all unified as morphisms in closed symmetric
  monoidal categories; a TQFT is a monoidal functor and 'computation as cobordism' is
  functorial evaluation.
consult_for: >
  The denotational ideal 'computation as cobordism / functorial semantics'. Consult for: the
  closed-symmetric-monoidal / cartesian-closed shared home of proof=program=cobordism,
  TQFT-as-monoidal-functor, and the Curry-Howard-Lambek correspondence framing.
---

# Physics, Topology, Logic and Computation: A Rosetta Stone

*Baez, Stay (2009)* — New Structures for Physics, Springer LNP 813.

## What it is
The "Rosetta Stone": a single analogy table where **physics** (cobordisms `Cob`), **topology** (tangles),
**logic** (proofs), and **computation** (programs / λ-terms) are all **morphisms in closed symmetric
monoidal (resp. cartesian closed) categories**. A TQFT is a monoidal functor `Cob → Vect`; "computation as
cobordism" = functorial evaluation. Curry-Howard-Lambek as the logic↔computation↔category bridge.

## Relevance to e-hyp engine
A denotational ideal ("computation as cobordism" — functorial span semantics) that the e-hyp engine
design points towards but does not implement. It optimizes *compositional meaning* and says nothing
about cost. Text extraction is lossy for the many diagrams; consult arXiv for figures.
