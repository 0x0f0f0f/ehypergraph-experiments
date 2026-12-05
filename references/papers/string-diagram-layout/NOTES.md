---
type: paper
key: tataru-vicary-2024-string-diagram-layout
title: "A layout algorithm for higher-dimensional string diagrams"
authors: [Tataru, Vicary]
year: 2024
venue: "arXiv 2305.06938 (Feb 2024)"
arxiv: "2305.06938"
url: "https://arxiv.org/abs/2305.06938"
slug: string-diagram-layout
summary: >
  LP-based layout algorithm for higher-dim string diagrams (2D, 3D, 4D
  projection schemes). Introduces "injectification" — a categorical
  tool that lifts a functorial factorisation system to diagrams, run
  recursively on finite posets to generate the LP constraints.
  Implemented in homotopy.io.
consult_for: >
  Rendering string diagrams from the same cell structure the engine runs on
  (homoiconic store, `docs/SEMANTICS.md` §14.1); the LP form of the layout
  constraints read off the cell poset.
---

# A layout algorithm for higher-dimensional string diagrams

**arXiv:** 2305.06938 · **Authors:** Tataru, Vicary · **Source:** see SOURCE.md

## TL;DR

Layout = rendering for higher-dim string diagrams. Reduces to a linear
program with weak (soft) + strong (hard) constraints. Uses
**injectification** to lift a factorisation system on a base category
to diagrams over it, generating the LP constraints recursively.

## When to consult

- **Homoiconicity.** "The same store both runs and renders" is a design
  aim of the e-hyp engine (`docs/SEMANTICS.md` §14.1); this paper shows
  that layout constraints can be read off the cell-poset structure, which
  is what such rendering would need. Not implemented in the engine.

## File map

- `alphaxiv.md`, `paper.html`, `metadata.atom`, `arxiv-id.txt`
