---
type: paper
key: reutter-vicary-2019-high-level-homotopy-anc
title: "High-level methods for homotopy construction in associative n-categories"
authors: [Reutter, Vicary]
year: 2019
venue: "arXiv 1902.03831"
arxiv: "1902.03831"
url: "https://arxiv.org/abs/1902.03831"
slug: high-level-homotopy-anc
summary: >
  "Contraction" operation in ANC: algorithmically constructs complex
  homotopies that reduce the lengths of composite terms. Repeatedly
  contracting subterms builds nontrivial proofs; contracting those
  proofs yields single-step witnesses for complex homotopies.
  Correctness via lifting connected colimits.
consult_for: >
  Rule = step (contraction/expansion = the rule application; `docs/SEMANTICS.md` §6.3);
  the strict-side normalisation (zigzag normalisation = REBUILD, here +
  contraction = WRITE; `docs/SEMANTICS.md` §10.1).
---

# High-level methods for homotopy construction in associative n-categories

**arXiv:** 1902.03831 · **Authors:** Reutter, Vicary · **Source:** see SOURCE.md

## TL;DR

ANC theory lacks easy proof construction; this paper supplies the
**contraction** operation, an algorithmic way to build complex
homotopies. Iterated contraction = proof scripting; contracting the
proof itself = single-step witnesses. Foundation for homotopy.io's
interaction model.

## When to consult

- **Rule = step (`docs/SEMANTICS.md` §6.3).** The (expansion, contraction) pair is the
  rule application: contraction *consumes* a redex,
  expansion *creates* the witness cell.
- **Strict-side normalisation (`docs/SEMANTICS.md` §10.1).** Zigzag normalisation
  `[heidemann-reutter-vicary-2022-zigzag-normalisation]` $=$ REBUILD;
  contraction $=$ WRITE. Together: the strict-side
  $\mathrm{ICO}_R$ for ANC.

## File map

- `alphaxiv.md`, `paper.html`, `metadata.atom`, `arxiv-id.txt`
