---
type: paper
key: laretto-2025-doctrinal-directed-fol
title: "Directed First-Order Logic"
authors: [Laretto, Loregian, Veltri]
year: 2025
venue: "arXiv preprint (Apr 2025)"
arxiv: "2504.11225"
url: "https://arxiv.org/abs/2504.11225"
slug: directed-fol
summary: >
  First-order logic with directed (asymmetric) equality — equalities are
  transitions / rewrites, types as preorders. Universal property: directed
  equality contracted only via syntactic polarity restrictions (no
  symmetry). Directed equality = relative left adjoint (generalizes
  Lawvere's equality-as-left-adjoint). Soundness + completeness via
  "directed doctrines".
consult_for: >
  docs/SEMANTICS.md §11 (the CQ ↔ existential-FOL ↔ string-diagram triangle,
  but directed — lifts the white fragment of diagrammatic FOL to one-way
  rewrites) and §6 (the existential fragment is the chase = bottom-up
  proof search, but with polarity).
---

# Directed First-Order Logic

**arXiv:** 2504.11225 · **Authors:** Laretto, Loregian, Veltri · **Source:** see SOURCE.md

## TL;DR

FOL with **directed equality** $a \to b$ replacing $a = b$. Types as
preorders. Soundness + completeness via **directed doctrines**. Polarity
(positive/negative/both) is the syntactic discipline preventing
symmetry. Directed equality $=$ relative left adjoint, generalising
Lawvere.

## When to consult

- **Directed CQ (docs/SEMANTICS.md §11).** The CQ-as-matcher reading is the
  white fragment of diagrammatic FOL `[bonchi-2024-diagrammatic-fol]`.
  This paper makes that fragment **directed**: a directed CQ is the
  query "does my store $G$ entail the pattern $L$" (one-way) rather
  than "does $G$ contain a homomorphism from $L$" (symmetric).
  Join algorithm unchanged; semantics now directed.
- **Chase (docs/SEMANTICS.md §6).** `[lyon-2023-proof-theory-chase]` makes the
  chase = symmetric bottom-up proof search. This paper's directed version is
  the chase for *directed* TGDs/EGDs.
- **Variance.** Polarity discipline = the variance dial, restated for FOL.

## Key contributions

1. **Directed FOL syntax** + polarity-aware quantifiers.
2. **Directed doctrines** — semantics via fibred categories indexed
   by polarity.
3. **Soundness + completeness** for directed FOL.
4. **Relative-adjoint characterisation** of directed equality
   (generalising Lawvere $\Delta \dashv =$ to a polar setting).

## The directed-CQ payoff

| symmetric (CQ)                              | directed                                                |
| ------------------------------------------- | ------------------------------------------------------- |
| atoms over variables                        | atoms with polarity-tagged variables                    |
| join over shared variables                  | join with directionality check                           |
| answer set = homomorphisms $L \to G$        | answer set = directed homomorphisms (sign-preserving)   |
| chase via TGD/EGD                           | chase via directed TGD/EGD                              |
| equality $=$ symmetric                      | $\to$ one-way                                            |

Algorithm payload (design hypothesis): **join unchanged**; matching just
respects the sign coordinate of the enrichment on the UF pointer and on edges.
The directed lift is a one-bit upgrade.

## File map

- `alphaxiv.md`, `paper.html`, `metadata.atom`, `arxiv-id.txt`
