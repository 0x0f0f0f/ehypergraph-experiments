---
type: web
key: flatt-2022-egraph-intersection
title: "Limitations of E-Graph Intersection"
authors: [Flatt]
year: 2022
url: "https://www.oflatt.com/egraph-union-intersect.html"
fetched: "2026-05-25"
slug: oflatt-egraph-union-intersect
summary: >
  E-graph union is straightforward and O(n log n); intersection of the full congruence
  closure is not finitely representable in general — only approximable (quadratic over a
  chosen important-term set, or a weaker generating-equality-preserving version).
consult_for: >
  Composing/merging e-graphs, e-hypergraph intersection/meet, proof-certificate meets, rebuild().
---

# Limitations of E-Graph Intersection

**Cite as:** Flatt (2022), *Limitations of E-Graph Intersection* `[flatt-2022-egraph-intersection]` · **URL:** https://www.oflatt.com/egraph-union-intersect.html · **Fetched:** 2026-05-25 · **Source:** see `SOURCE.md`

## TL;DR

E-graph union is straightforward (assert all equalities from both into a fresh e-graph, O(n log n)). E-graph intersection of the full congruence closure is **impossible to represent finitely** in general; the best achievable is a quadratic-in-|I| approximation over a chosen set of important terms I, or a weaker approximation that preserves only equalities between the original generating terms.

## When to consult this paper

- Designing any "compose two e-graphs" operation (e.g. for e-hypergraph compositionality).
- Asking whether e-hypergraph intersection / meet is finitely computable.
- Designing a proof system where intersection of proof certificates is needed.
- Thinking about lattice structure over e-graphs (join = union, meet ≈ intersection).
- Whenever `rebuild()` is needed to maintain congruence closure after structural manipulation of an e-graph.

## Key contributions

- Correct algorithm for **e-graph union** (E₁ ∪ E₂): assert all generating equalities of both into a fresh e-graph.
- Proof that **e-graph intersection** (meet of congruence closures) is **not finitely representable** in general — referencing the Springer paper below.
- Concrete counterexample showing why intersection is infinite.
- Two practical approximations for intersection: (a) quadratic pairwise over important terms I; (b) weaker: retain only shared generating equalities, call rebuild().

## Method

### Proof representation

A proof certificate for an e-graph is a set of equalities on specific terms:
$$E = \{ T_1 = T_2, T_3 = T_4, \ldots \}$$

**Thm1 (congruence closure soundness/completeness):** If you insert a set of equalities $E$ into the e-graph, then two terms $T_i$ and $T_j$ are equal in the e-graph iff there is a valid proof between them (potentially using congruence).

You can also *extract* from an e-graph the set of equalities that generated it (the axiom instantiations actually inserted).

### E-graph union

**Definition:** $E_1 \cup E_2 = E_3$ where $T_1 = T_2$ holds in $E_3$ iff there is a valid proof using facts from $E_1$ or $E_2$.

**Algorithm (O(n log n)):**
1. Create a fresh e-graph $E_3$.
2. Assert every equality $T_i = T_j$ from $E_1$ into $E_3$.
3. Assert every equality $T_k = T_m$ from $E_2$ into $E_3$.

By Thm1, $E_3$ correctly computes the union. Rust implementation for egg: https://gist.github.com/oflatt/71c7b50f53de57c58dec092cd2007a22

### E-graph intersection — the negative result

**Goal:** $E_3$ represents all equalities true in *both* $E_1$ and $E_2$.

**Theorem (impossibility):** There is no finite e-graph representing this in general.

**Counterexample:**
$$E_1 = \{ a = b \}$$
$$E_2 = \{ f(a) = a,\ f(b) = b,\ g(a) = g(b) \}$$

The true intersection is:
$$E_3 = \{ g(f^n(a)) = g(f^n(b)) \mid n \geq 1 \}$$

This is *infinite* and not finitely representable, because the cycle $f(a) = a$ is absent from $E_1$: without it, $f(f(a))$, $f(f(f(a)))$, ... are all distinct terms, each yielding a new equality $g(f^n(a)) = g(f^n(b))$ from $E_1$ (via $a = b$). Flatt verified this grows indefinitely in the egglog playground (link in SOURCE.md).

Reference for the impossibility: [TACAS 2004 Springer paper](https://link.springer.com/chapter/10.1007/978-3-540-30538-5_26).

### Approximation (a): quadratic over important terms I

Compute intersection for a chosen finite set of important terms $I$:
- For every pair $(T_i, T_j) \in I \times I$, check if both $E_1$ and $E_2$ say $T_i = T_j$.
- Optimal algorithm is **O(|I|²)** — quadratic, unavoidable.

### Approximation (b): preserve shared generating equalities (weak)

Keep equalities $T_i = T_j$ that appear as generating equalities in *both* $E_1$ and $E_2$.
- Insert these into a fresh $E_3$.
- **Must call `rebuild()`** to maintain congruence closure in $E_3$.
- This is weaker: proofs involving only equalities shared by both e-graphs are preserved, but the full intersection congruence closure is not.
- Rust gist: https://gist.github.com/oflatt/465cb551b036be653dbc4a7ef2df8d28

### Runtime

Both union and approximation (b) run in $O(n \log n)$ (cost of maintaining congruence closure for $n$ equalities, per Nieuwenhuis & Oliveras). Can be sped up by tracking sub-term identities across e-graphs to avoid re-inserting the same sub-terms.

## Assumptions & limitations

- The impossibility applies to *standard* finite e-graphs (congruence-closure-based). It may not apply to infinite or symbolic representations.
- Approximation (b) only preserves proofs that directly reference shared generating equalities — derived equalities (via congruence from shared facts) may be lost.
- Approximation (a) is exact for the terms in I but still misses equalities between terms outside I.

## Relevance to e-hypergraphs

- The same impossibility likely applies to e-hypergraph intersection (meet of semilattice-enriched SMC e-graphs in Tiurin et al. `papers/e-hypergraphs/`): if the congruence of a monoidal structure generates an infinite family, the meet cannot be finitely represented.
- For DPO-style e-hypergraph composition (not implemented in the e-hyp engine), union is straightforward (merge the two e-hypergraphs' equalities). Intersection/meet for compositional correctness proofs would need the approximation strategy.
- The `rebuild()` obligation in approximation (b) corresponds to running the e-hyp engine's REBUILD (`ehyp/core/_rebuild.py`) after any structural manipulation of the carrier.
- The proof-certificate extraction (extract generating equalities from an e-graph) aligns with the `ProofForest` / `Carrier.explain()` workflow (`ehyp/core/proof.py`).

## Open questions / things to verify

- Is there a finitely-representable *weakening* of intersection for e-hypergraphs that respects the monoidal/cospan structure?
- Can the generating-equality representation (approximation b) be made exact when both e-graphs come from the same theory (same rules, different seeds)?
- Does the quadratic lower bound for approximation (a) carry over to a relational (conjunctive-query) matcher setting?

## References to follow up

- E-graph intersection paper (TACAS 2004): https://link.springer.com/chapter/10.1007/978-3-540-30538-5_26
- Nieuwenhuis & Oliveras, congruence closure O(n log n): https://dl.acm.org/doi/10.1016/j.ic.2006.08.009
- egg proof certificates / explain(): `repos/egg/` → `src/explain.rs`
- Tiurin et al. e-hypergraphs: `papers/e-hypergraphs/` (for compositional DPO setting)

## File map

- `page.html` — primary content (full rendered blog post)
- `SOURCE.md` — provenance and related links
