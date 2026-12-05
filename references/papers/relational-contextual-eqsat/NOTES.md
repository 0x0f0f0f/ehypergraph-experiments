---
type: paper
key: hou-laddad-hellerstein-2025-relational-contextual-eqsat
title: "Towards Relational Contextual Equality Saturation"
authors: [Hou, Laddad, Hellerstein]
year: 2025
venue: "arXiv 2507.11897"
arxiv: "2507.11897"
url: "https://arxiv.org/abs/2507.11897"
slug: relational-contextual-eqsat
summary: >
  Extends contextual equality saturation (colored e-graphs) to the
  relational setting (egglog). Contextual rewrites are valid in a
  subgraph (under conditions / scopes), not globally. Identifies
  challenges in unifying contextual reasoning w/ relational models.
consult_for: >
  Contextual / scoped rewriting and extraction; the open problem of a
  unified contextual + relational matcher.
---

# Towards Relational Contextual Equality Saturation

**arXiv:** 2507.11897 · **Authors:** Hou, Laddad, Hellerstein · **Source:** see SOURCE.md

## TL;DR

Contextual equality saturation (originally for egg) extended to egglog
(relational). A contextual equality is valid under a specific
*subgraph* / *scope* — e.g. $x \cdot y = y \gg 1$ valid when $x = 2$ in
a ternary's then-branch. Identifies challenges of combining contextual
reasoning w/ a relational backend.

## When to consult

- **Contextual scoping.** A contextual e-graph's "color" is a scope
  attached to equalities. The e-hyp engine carrier has no context column
  today (`ARCHITECTURE.md` §4.1); a per-cell context/scope column playing
  the role of the color is a design hypothesis.
- **Open problem.** Unifying contextual reasoning with a relational
  matcher is open in this paper too, and equally open for the e-hyp
  engine's conjunctive-query matcher (`docs/SEMANTICS.md` §11).

## File map

- `alphaxiv.md`, `paper.html`, `metadata.atom`, `arxiv-id.txt`
