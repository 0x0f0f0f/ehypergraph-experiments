---
type: paper
key: arbore-cheung-willsey-2025-optimism-eqsat
title: "Optimism in Equality Saturation"
authors: [Arbore, Cheung, Willsey]
year: 2025
venue: "arXiv preprint (Nov 2025)"
arxiv: "2511.20782"
url: "https://arxiv.org/abs/2511.20782"
slug: optimism-eqsat
summary: >
  Current e-class analyses are *pessimistic* → imprecise on cyclic
  programs (SSA). Proposes an abstract interpretation algorithm that
  precisely analyzes cycles during equality saturation by being
  optimistic. Unifies optimistic analysis + non-destructive rewriting.
  Prototype on SSA outperforms clang/gcc on simple cyclic programs.
  Naive optimism is unsound (a subtle e-graph representation issue);
  the paper fixes it.
consult_for: >
  The saturation dynamics (REBUILD with optimistic vs pessimistic
  fixpoint; `docs/SEMANTICS.md` §10), precision on cyclic doctrines.
---

# Optimism in Equality Saturation

**arXiv:** 2511.20782 · **Authors:** Arbore, Cheung, Willsey · **Source:** see SOURCE.md

## TL;DR

Standard e-class analyses are pessimistic (start at $\bot$, climb).
This is imprecise on **cyclic** programs (SSA loops). The paper shows
a **naive** optimistic variant (start at $\top$, descend) is
**unsound** for e-graphs — subtle representational issue. Proposes a
correct optimistic algorithm that precisely analyses cycles during
saturation. Prototype beats clang/gcc on simple cyclic cases.

## When to consult

- **Saturation dynamics (`docs/SEMANTICS.md` §10).** Two REBUILD variants:
  - *pessimistic* — the standard one, the Suciu $\mathrm{ICO}_R = \mathrm{CC} \circ T_R$
    (`[suciu-2025-semantic-foundations-eqsat]`).
  - *optimistic* — start every e-class analysis at $\top$, descend with $\sqcap$.
  Both are sound (this paper's fix). The optimistic variant is needed
  when the doctrine has cycles (SSA-like, recursive equations).
- **Related.** Coward, Zhang, Zucker & Silva (EGRAPHS 2026)
  `[coward-2026-rewriting-to-fixpoints]` is the cousin tackling the same
  problem from the lattice-theoretic side.

## Key contributions

1. **Soundness pitfall of naive optimism.** Two e-classes that
   "should" be merged can leak info if the analysis is too optimistic.
2. **Corrected abstract interpretation.** Tracks the analysis fact
   per **e-node** (not per e-class) until merge is committed.
3. **Unification w/ non-destructive rewriting.** Single
   $\mathrm{ICO}$ that does both.
4. **Empirical wins on SSA.**

## Relation to quantale enrichment

Optimism is a property of REBUILD's _value_ accumulator on the UF.
Quantale enrichment $Q$ (`docs/SEMANTICS.md` §12) carries the analysis; the **direction
of lattice approach** (up vs down) is the optimism dial. So:

- $Q = ([0, 1], \times)$ with $\bot = 0$: pessimistic = grow chance.
- Optimistic = start at $1$, multiply by $\le 1$ on each fact.

Both work; soundness depends on which $\sqcap$ vs $\sqcup$ the
REBUILD uses.

## File map

- `alphaxiv.md`, `paper.html`, `metadata.atom`, `arxiv-id.txt`
