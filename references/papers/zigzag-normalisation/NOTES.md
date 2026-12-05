---
type: paper
key: heidemann-reutter-vicary-2022-zigzag-normalisation
title: "Zigzag normalisation for associative n-categories"
authors: [Heidemann, Reutter, Vicary]
year: 2022
venue: "LICS 2022 / arXiv 2205.08952"
arxiv: "2205.08952"
url: "https://arxiv.org/abs/2205.08952"
slug: zigzag-normalisation
summary: >
  Recursive normalisation algorithm for associative n-categories,
  based on the categorical zigzag construction. Replaces an implicit /
  non-recursive normalisation in the original ANC theory. Proved correct
  using categorical lifting properties (cartesian / cocartesian maps).
  Core component of homotopy.io.
consult_for: >
  Comparison with REBUILD (zigzag normalisation as the normal-form step for
  semi-strict associative n-categories) and normal-form algorithms for
  doctrines on the doctrine ladder.
---

# Zigzag normalisation for associative n-categories

**arXiv:** 2205.08952 · **Authors:** Heidemann, Reutter, Vicary · **Source:** see SOURCE.md

## TL;DR

ANC (associative $n$-categories) needed an implicit term normalisation
to recognise correct composites — no recursive method was known. This
paper gives one: a **recursive** zigzag-based algorithm, proved correct
via cartesian / cocartesian lifting properties. Used by homotopy.io.

## When to consult

- **REBUILD comparison.** Zigzag normalisation plays, for the semi-strict
  ANC fragment, the role that REBUILD (congruence closure plus canonizers,
  `docs/SEMANTICS.md` §10.1) plays for the carrier: computing a normal
  form of composites. With enrichment (sign $\in G$, val $\in Q$) the
  carrier additionally folds labels on the union-find. An analogy, not a
  proved reduction.
- **Tier ladder.** Polynomial normalisation for ANC is evidence for
  placing the semi-strict associative fragment in a tractable tier of the
  doctrine ladder (`docs/SEMANTICS.md` §4).

## Key contributions

1. **Recursive zigzag normalisation** — fixes a gap in the ANC theory.
2. **Cartesian / cocartesian lifting proofs** — clean categorical
   correctness argument.
3. **Core of homotopy.io** — the algorithm is shipped.

## File map

- `alphaxiv.md`, `paper.html`, `metadata.atom`, `arxiv-id.txt`
