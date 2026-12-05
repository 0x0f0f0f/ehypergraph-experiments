---
type: paper
key: delmas-2026-semi-persistent-egraph
title: "A Semi-Persistent E-Graph with Native AC Canonization and Leapfrog AC Matching"
authors: [Delmas]
year: 2026
venue: "EGRAPHS 2026"
url: "https://github.com/yaspar-org/semi-persistent"
slug: semi-persistent-egraph
summary: >
  A Rust equality-saturation engine built for embedding inside backtracking search: every data
  structure (union-find, node stores, hash-cons, registries) is derived from one semi-persistent
  vector primitive with a diff-log, giving cheap mark/restore (sparse diff, O(k) restore). AC/ACI/A
  operators are handled structurally via canonical reps (sorted multiset / sorted set / sequence) with
  a leapfrog-triejoin matcher using "maximum partition" semantics (branch over distinct elements, not
  multiplicities). Proof logging uses a dual-parent-pointer union-find with copy-on-first-recanonization
  and Euler-tour LCA; both semi-persistence (`const TRACK`) and proofs (`const PROOFS`) are compile-time
  opt-out with zero residual overhead.
consult_for: >
  Native AC/ACI canonicalization by sorted-multiset reps (cf. REBUILD's leg-symmetry signature), a
  proof-producing union-find that preserves original node structure via dual parent pointers (relevant
  because the e-hyp engine's proof edges currently carry only identity labels), leapfrog AC matching, and
  mark/restore semi-persistence for backtracking-embedded eqsat.
---

# A Semi-Persistent E-Graph with Native AC Canonization and Leapfrog AC Matching

**Cite as:** Delmas (2026), *A Semi-Persistent E-Graph…* · **EGRAPHS 2026** · **Repo:** [yaspar-org/semi-persistent](https://github.com/yaspar-org/semi-persistent) · **Source:** see `SOURCE.md`

> **Provenance caveat.** This entry is written from the **upstream repository README**
> (`README-upstream.md`) plus the EGRAPHS 2026 program abstract — the workshop paper PDF is not
> separately published. Treat design specifics as README-level, not paper-verified.

## TL;DR

A Rust eqsat engine whose entire state is built from a single **semi-persistent vector** primitive, so
`mark`/`restore` (cheap snapshot = sparse diff, not a copy; O(k) restore) composes automatically across
the union-find, node stores, hash-cons caches, and registries. This makes equality saturation embeddable
inside **backtracking search** (SAT/SMT/constraint propagation). AC-family operators are canonicalized
**structurally** (not by rewrite rules), and proofs are produced by a dual-parent union-find that
survives re-canonization.

## When to consult this paper (for e-hyp engine)

- **AC canonization.** The e-hyp engine's REBUILD canonicalizes a cell's signature up to the operator's
  leg symmetry (`WireSymmetry`: `Symmetric`, `Free`, `Cyclic`; `ehyp/core/_rebuild.py`,
  `docs/SEMANTICS.md` §10.1). Delmas does this for A/AC/ACI with
  three canonical shapes — **sequence (A)**, **sorted multiset (AC)**, **sorted set (ACI)** — and matches
  against them with leapfrog triejoin. A concrete reference for AC-style operators and for further
  leg-symmetry kinds.
- **Proof-producing union-find.** Every shipped proof-recording site in the e-hyp engine stores the
  identity label `(0, 0)`, so the label fold in `verify_proof` is currently vacuous (`ARCHITECTURE.md`
  §4.1). Delmas's **dual-parent-pointer UF with copy-on-first-re-canonization** is a worked design that
  preserves the original node structure for proof reconstruction.
- **Leapfrog AC matching with "maximum partition" semantics** — branching over distinct elements rather
  than multiplicities to avoid exponential blowup — relevant to the interpreted matcher (`_ematch.py`)
  on shards of symmetric operators.
- **Compile-time opt-out** (`const PROOFS: bool`, `const TRACK: bool`) — the "zero residual overhead when
  disabled" pattern mirrors the "trivial enrichment ⇒ plain union-find" invariant.

## Key contributions (from README)

1. **Pervasive semi-persistence** — one semi-persistent vector + diff-log protocol; mark/restore composes
   across all core structures; enables eqsat inside backtracking search.
2. **Native A/AC/ACI theories with leapfrog matching** — canonical reps (sorted multisets for AC, sorted
   sets for ACI, sequences for A), matched by leapfrog triejoin extended with maximum-partition semantics.
3. **Proof logging with compile-time opt-out** — dual-parent-pointer union-find + copy-on-first-
   re-canonization preserves original structure; Euler-tour LCA gives O(n) preprocessing, O(1)-per-query
   batch extraction; `const PROOFS: bool` removes all proof machinery when off.

## Workspace (crates)

- `containers/` — semi-persistent core structures (`Vec`, `Map`, `BPlusTreeSet`, `SparseSet`,
  `ListArena`, bitsets); snapshots cost only changed cells, O(k) restore.
- `egraph/` — the eqsat engine: e-graphs, e-matching, rewrite scheduling, extraction, proofs.
- `traversals/` — arena-based recursion schemes (stack-safe folds/unfolds/zippers).
- `abstract-domains/` — verified bitvector abstract domains (754 Verus proofs).

## Assumptions & limitations

README-sourced; no peer-reviewed paper text to verify complexity claims (O(k) restore, O(1)-per-query
LCA extraction) or the leapfrog max-partition matcher's worst case. Verify against the crate design docs
(`containers/doc/design/`, `egraph/doc/design/`) before relying on specifics.

## Open questions / things to verify

- How the maximum-partition leapfrog branch interacts with σ-enriched shards (does the AC canonical
  rep commute with a non-trivial sign group?).
- Whether the dual-parent UF's proof reconstruction is compatible with enriched `(σ,v)` labels.

## References to follow up

- Zucker (2025), *Omelets Need Onions* [zucker-2025-omelets-onions] — the EMT/semantic-e-id
  companion.
- Rosin, Ullrich & Hack (2026), *Associativity and Commutativity in Equality Saturation*
  [rosin-2026-ac-equality-saturation] — the other EGRAPHS 2026 native-AC paper (multiset storage).

## File map

- `README-upstream.md` — the upstream repository README (the source for this entry)
- `source-url.txt` — the repo URL
- `SOURCE.md` — provenance
