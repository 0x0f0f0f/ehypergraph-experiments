---
type: paper
key: soi-2025-incremental-equality-saturation
title: "Incremental Equality Saturation"
authors: [Soi, Driscoll, Wang, Aiken]
year: 2025
venue: "EGRAPHS 2025 @ PLDI 2025"
url: "https://rupanshusoi.github.io/pdfs/egraphs-25.pdf"
slug: incremental-equality-saturation
summary: >
  Incremental EqSat persists a single e-graph across a sequence of terms by tagging
  each e-class with a version number, restricting matching to current-version
  e-classes and pruning old e-nodes via a top-k analysis. On 1000 algebraic terms,
  about 3x faster than standard EqSat at equal or better extraction quality.
consult_for: >
  Designing temporal reuse of e-graph state across successive `saturate()` calls,
  and deciding whether to add a `version` concept so matching focuses on newly
  added e-classes.
---

# Incremental Equality Saturation

**Cite as:** Soi et al. (2025), *Incremental Equality Saturation* · **Source:** <https://rupanshusoi.github.io/pdfs/egraphs-25.pdf> · see `SOURCE.md`

## TL;DR

Standard EqSat discards the e-graph after each term; batched EqSat requires all terms simultaneously. Incremental EqSat persists a single e-graph across a sequence of terms by tagging each e-class with a **version number**, restricting rule matching to e-classes at the current version (the "new" ones), and pruning old e-nodes via a **top-k analysis**. On 1000 algebraic terms, ~3× faster than standard EqSat at equal or better extraction quality.

## When to consult this paper

- Designing **temporal reuse** of e-graph state across successive `saturate()` calls in an interactive or pipeline setting.
- Deciding whether/how to add a `version` concept so `Carrier.saturate()` can focus matching on newly added e-classes without re-exploring the whole graph.
- Implementing an O(touched) rebuild: the paper's "incremental rebuilding" (§5.2.4) tracks touched e-classes and canonicalizes only those (REBUILD, `docs/SEMANTICS.md` §10.1).
- Any setting where the same e-graph is reused across multiple insertions + saturations (interactive, JIT, streaming).

## Key contributions

1. **Versioned e-classes** — each e-class carries a version number; global version V incremented before inserting a new term.
2. **Version-gated rule matching** — the root of a match must map to an e-class at version V; non-root positions can be any version.
3. **Top-k analysis** — each e-class tracks its k cheapest e-nodes (k=2 in practice); old e-nodes used at non-root positions must be top-k. Prevents "runaway" exponential explosion from AC rules filling the budget with useless permutations.
4. **Well-exploredness heuristic** — old singleton e-classes (fewer than m=2 e-nodes) are not considered well-explored and are re-included in matching (they may have been created just before budget exhaustion).
5. **Incremental rebuild** — only canonicalize e-classes touched during rule application, not the whole graph (details omitted in paper; exact implementation in their egg fork).
6. **Version-on-merge rule** — when new e-class merges with old, result gets the lower (older) version; treated as well-explored ("fast-forward"). Prevents a merged e-class from being re-explored unnecessarily.

## Method

### Data structure

Incremental e-graph = standard e-graph + (a) a per-eclass version field + (b) a top-k analysis per e-class.

```
V: int                       # global version, incremented per input term
eclass.version: int          # assigned V when e-class created; kept unless merged with older
eclass.top_k: Set[ENode]     # k cheapest e-nodes by local cost function (k=2)
```

### Insertion of term t_i

1. Increment V.
2. Insert t_i into e-graph; newly created e-classes get version V.
3. Exception: if an e-node being inserted already exists in a singleton e-class, update that e-class's version to V (it's reachable from the current term, so treat it as new).

### Rule matching (incremental)

A match is valid only if:
1. The **root** maps to an e-class with version V (or an e-node in such an e-class).
2. Any **old e-node** (version < V) used at a non-root position must be in the top-k set of its e-class.

Non-root positions can freely reference any version; only the root is gated. This lets incremental EqSat leverage all previously found equalities while focusing saturation on the new term.

### Version on merge

When two e-classes a, b are merged: result.version = min(a.version, b.version). Parent e-classes are *not* updated. A new e-class merged into an old one becomes old, which blocks further exploration (it's now equal to something well-explored).

### Incremental rebuild

Track which e-classes need canonicalization as rules fire; only canonicalize those, not the whole e-graph. This is the O(touched) rebuild: analogous to egg's worklist repair, but version-aware.

## Results

On 1000 algebraic terms of size 11 and 13 (algebraic simplifier, AC + trig + calc rules):

| Setting         | E-node limit | Time (s) | Total cost | Pareto? |
|-----------------|-------------|----------|------------|---------|
| Incremental     | 6400        | 8.3      | 76 600     | Yes     |
| Standard (egg)  | 6400        | 24.8     | 80 118     | —       |
| Incremental     | 6400        | 7.7      | 89 146     | Yes     |
| Standard (egg)  | 6400        | 26.3     | 92 119     | —       |

Incremental is Pareto optimal in both size-11 and size-13 cases. Standard finds better solution in ~4% of terms; incremental finds better in ~5%. Equal on majority.

## Assumptions & limitations

- **Local cost function required** — top-k is only well-defined when e-node cost depends only on its op + child costs. Non-local cost functions (e.g., whole-program analysis) are an open problem.
- **Soundness, not completeness** — incremental matches ⊆ standard matches on same e-graph, so result is always valid. But incremental may miss equalities that standard would find with a fresh graph.
- **Budget adaptation** — "new e-nodes" budget vs standard "total e-nodes" budget; comparison is fair but not identical.
- **Top-k can cause variable quality** — at intermediate budgets, top-k can lead to unexpectedly high cost (observed at e-node limit 1600 for size-13); cause unclear.

## Open questions / things to verify

- How does version-on-merge interact with proof recording? If a new e-class merges with old, the proof edge still needs to record both nodes.
- Can the well-exploredness heuristic (m=2 singleton threshold) be tuned per-round or per-operator?
- What is the exact rebuild implementation in their egg fork? The paper omits details.
- Does version-gated matching compose with a seminaive delta (the set of newly touched cells)? In principle: delta ∩ version-V cells = the actual interesting frontier.

## Relevance to the e-hyp engine

- **Incremental rebuild**: this paper's §5.2.4 is the O(touched) algorithm — track touched e-classes, canonicalize only those.
- **State reuse**: the version mechanism is what is needed to reuse the store across successive `saturate()` calls on related terms (interactive compiler, Herbie-like explorer).
- **Seminaive delta + versions**: a seminaive frontier already restricts matching to new cells; a version filter on top would give an even tighter set for interactive use cases.
- Their e-node budget plays the role of egg's backoff scheduler (rule banning); both gate runaway AC.

## References to follow up

- egg (Willsey et al. 2021) — the foundation they fork
- Herbie (Panchekha et al. 2015) — motivating application for incremental EqSat
- Ægraphs: Acyclic E-graphs (Fallin, EGRAPHS 2023) — related: production compiler e-graph reuse
- Semantic Foundations of EqSat (Suciu, Wang, Zhang 2025) — arXiv:2501.02413 — `[suciu-2025-semantic-foundations-eqsat]`

## File map

- `paper.pdf` — original PDF
- `paper.txt` — plain-text extraction
- `SOURCE.md` — provenance (PDF-only; equations are lossy)
