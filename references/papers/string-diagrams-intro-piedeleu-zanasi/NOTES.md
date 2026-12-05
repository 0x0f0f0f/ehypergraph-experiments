---
type: paper
key: piedeleu-zanasi-2023-string-diagrams-intro
title: "An Introduction to String Diagrams for Computer Scientists"
authors: [Piedeleu, Zanasi]
year: 2023
venue: "arXiv 2305.08768 (book / lecture-notes-grade)"
arxiv: "2305.08768"
url: "https://arxiv.org/abs/2305.08768"
slug: string-diagrams-intro-piedeleu-zanasi
summary: >
  Long-form textbook-style introduction to string diagrams for computer
  scientists. Built from formal-language intuitions (syntax + semantics)
  rather than category theory first. Covers diagrams as syntax, as graphs,
  as morphisms in SMC variants (monoidal, braided, traced, hypergraph,
  Frobenius), with extensive equational theories and applications.
consult_for: >
  A pedagogical bridge for readers arriving from the eqsat side without
  categorical background (CS-first, unlike the mathematician-first
  [selinger-2011-string-diagrams-survey]); equational theories of common
  doctrines presented diagrammatically.
---

# An Introduction to String Diagrams for Computer Scientists

**arXiv:** 2305.08768 · **Authors:** Piedeleu, Zanasi · **Source:** see SOURCE.md

## TL;DR

A book-length intro to string diagrams aimed at CS folk who don't have
category-theory background. Approach: **diagrams as syntax-with-semantics**
(formal-language first, categories later). Covers monoidal / braided /
traced / hypergraph / Frobenius categories with concrete equational
theories and applications.

## When to consult

- **Pedagogical bridge.** Readers may arrive from the eqsat side without
  categorical background. This paper supplies a cleaner intro than
  `[selinger-2011-string-diagrams-survey]` (Selinger's survey is
  mathematician-first; Piedeleu–Zanasi is CS-first).
- **Doctrines.** Each common doctrine (monoidal, braided, cartesian,
  Frobenius) has a clean diagrammatic equational theory in this paper —
  useful alongside the doctrine ladder (`docs/SEMANTICS.md` §4) and the
  presentations in `ehyp/theories/`.

Not a duplicate of `[selinger-2011-string-diagrams-survey]`: the
formal-language framing (syntax / semantics / equational theory) is
closer to how the e-hyp engine presents doctrines.

## File map

- `alphaxiv.md`, `paper.html`, `metadata.atom`, `arxiv-id.txt`
