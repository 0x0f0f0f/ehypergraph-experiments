---
type: paper
key: zhang-2023-egglog
title: "Better Together: Unifying Datalog and Equality Saturation"
authors: [Zhang, Wang, Flatt, Cao, Zucker, Rosenthal, Tatlock, Willsey]
year: 2023
venue: "PLDI 2023 / arXiv 2304.04332"
arxiv: "2304.04332"
url: "https://arxiv.org/abs/2304.04332"
slug: egglog-better-together
summary: >
  egglog: unifies Datalog and equality saturation (EqSat). Datalog gives
  incremental execution, cooperating analyses, lattice-based reasoning.
  EqSat gives term rewriting, congruence closure, optimal extraction.
  Same fixpoint engine; faster, simpler, fewer bugs than separate
  implementations.
consult_for: >
  docs/SEMANTICS.md §10 (dynamics: the egglog loop is one immediate-consequence
  fixpoint over a Datalog plan), §11 (matching as a relational join).
---

# Better Together: Unifying Datalog and Equality Saturation

**arXiv:** 2304.04332 · **Authors:** Zhang, Wang, Flatt, Cao, Zucker, Rosenthal, Tatlock, Willsey · **Source:** see SOURCE.md

## TL;DR

**egglog**: one fixpoint engine. Same loop, Datalog rules + e-rewrites
share execution. Two case studies (pointer analysis + FP rewriting)
showed each platform missed features the other had; egglog has both,
faster, simpler.

## When to consult

- **Dynamics (`docs/SEMANTICS.md` §10).** $\mathrm{ICO}_R$ of
  `[suciu-2025-semantic-foundations-eqsat]` is the egglog fixpoint engine.
  egglog's relational backend ↔ our SoA shards; its semi-naive evaluation
  ↔ an incremental REBUILD (analogy, not an implemented equivalence).
- **Matching (`docs/SEMANTICS.md` §11).** egglog uses **relational
  e-matching** `[zhang-2022-relational-e-matching]` as its primitive; the
  e-hyp engine's interpreted conjunctive-query matcher (`_ematch.py`) is
  in the same family but is a different implementation.
- **References (`docs/SEMANTICS.md` §16).** egglog is the closest
  production relative of our carrier (in spirit; different storage).

## Key contributions

1. **Unified semantics**: a query is both a Datalog rule and an
   e-rewrite pattern; same execution.
2. **Lattice-valued analyses**: e-class facts decorated with lattice
   elements — the same idea as our value $v \in Q$ on the UF.
3. **Functions vs constants**: distinguishes datalog "function symbols
   with extensionality" from EqSat e-nodes — relevant for our `op`
   column.
4. **Cooperation**: analyses inform rewrites and vice-versa, in one
   round.

## Connection to the e-hyp engine calculus

| egglog                       | our calculus                           |
| ---------------------------- | -------------------------------------- |
| function (interpreted)       | semantic e-id / theory canonizer        |
| rule (conditional rewrite)   | $L \leadsto R$ at grade $\ell + 1$     |
| lattice value on e-class     | $v \in Q$ on the UF                     |
| union (e-class merge)        | $\mathrm{assert\_eq}$                  |
| semi-naive evaluation        | incremental REBUILD                    |
| relational backend           | SoA shards $+$ join                    |

## File map

- `alphaxiv.md`, `paper.html`, `metadata.atom`, `arxiv-id.txt`
