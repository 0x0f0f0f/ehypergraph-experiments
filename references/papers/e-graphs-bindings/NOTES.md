---
type: paper
key: tiurin-2025-e-graphs-bindings
title: "E-Graphs With Bindings"
authors: [Tiurin, Ghica, Hu]
year: 2025
venue: "arXiv preprint"
arxiv: "2505.00807"
url: "https://arxiv.org/abs/2505.00807"
slug: e-graphs-bindings
summary: >
  Extends the categorical e-graph story from semilattice-enriched SMC
  (2406.15882) to closed symmetric monoidal categories (CCC) so that lambda-calculus
  binders, alpha-equivalence, and sharing work natively in string diagrams. The
  concrete representation is hierarchical hypergraphs with functorial boxes, and
  DPO rewriting on them is sound and complete for enriched equality.
consult_for: >
  Future e-graphs/e-hypergraphs with lambda, HOAS, or CCC structure — the primary
  reference after e-hypergraphs/NOTES.md for binding-aware diagram IR and tests.
---

# E-Graphs With Bindings

**Cite as:** Tiurin et al. (2025), *E-Graphs With Bindings* · **arXiv:** [2505.00807](https://arxiv.org/abs/2505.00807) · **Source:** see `SOURCE.md`

## TL;DR

Extends the **categorical e-graph** story from semilattice-enriched SMC (`2406.15882` / `e-hypergraphs/`) to **closed symmetric monoidal categories (CCC)** so λ-calculus binders, α-equivalence, and sharing work natively in **string diagrams**. Concrete representation: **hierarchical hypergraphs** with **functorial boxes** (Melliès); **DPO rewriting** on this combinatorics is **sound and complete** for enriched equality, absorbing SMC equations into graph isomorphism.

## When to consult this paper

- **Future work:** e-graphs / e-hypergraphs with **λ, HOAS, or CCC** structure — the primary reference after `e-hypergraphs/NOTES.md`
- Designing **tests** for binding-aware diagram IR: shared bound variables (Fig. 1: `λf.f((λx.fx)2)`), contraction nodes, application nodes
- Explaining why **de Bruijn e-graphs fail** on sharing (same `f` at `%0` vs `%1`) and why **string diagrams + hierarchical hypergraphs** fix it
- Connecting DPO e-hypergraphs (the additive ⊥ e-box, a design target that is not shipped) to **functional-programming equality saturation**
- **Not** for the current carrier — `ehyp/` has no binding support; the matcher is the interpreted `_ematch.py` (`docs/SEMANTICS.md` §11)

## Key contributions

1. **CCC lift:** e-graph semantics from semilattice-enriched SMC → **closed** SMC (internal hom, curry/apply for binders)
2. **Hierarchical hypergraphs:** extend Bonchi hypergraphs with **layering** for functorial boxes (binders + e-classes)
3. **DPO mechanism** adapted to hierarchical setting; equivalence of **term rewriting** and **DPO rewriting**
4. **Absorption property:** combinatorial representation quotients SMC equations — same design goal as monoidal e-hypergraphs
5. **String-diagram examples:** e-graph rewrites ↔ diagram rewrites (Fig. 2); λ-term diagram with **shared** occurrences (Fig. 1)

## Method

### Problem: bindings break vanilla e-graphs

**Phase-ordering** is solved by e-graphs (non-destructive union of RHS). **Bindings** are not:

| Issue | Textual / de Bruijn e-graph | String-diagram approach |
|-------|----------------------------|-------------------------|
| α-equivalence | distinct terms, bad sharing | topology identifies bound names |
| Same binder, different indices | `%0` vs `%1` for `f` in nested λ | single wire / contraction node |
| β-reduction | ad-hoc explicit substitution | curry/apply + diagram equations |
| Substitution commutation | needs rules like `[x↦1][y↦2]f = [y↦2][x↦1]f` | absorbed by graph equivalence |

### Categorical stack (extends `e-hypergraphs/`)

**Prior (2406.15882):** e-classes = formal join `f + g` in hom-sets; semilattice enrichment distributive over `;` and `⊗`.

**This paper:** add **closed structure** for λ:

- Objects = types; `A ⊸ B` internal hom
- Currying: `Λ(-)` : `C(A⊗B, C) ≅ C(A, B⊸C)`
- Binders = **functorial boxes** (Melliès): rounded box, dangling wire for bound variable on frame

**E-graphs with bindings:** enriched morphisms in **closed** SMC + same semilattice join for e-classes.

### Hierarchical hypergraphs

Plain hypergraphs (Bonchi et al.) give **full completeness** for SMC terms ↔ isomorphism classes.

**Hierarchy** adds:
- **Layers** for nested functorial boxes (scope / binding depth)
- **E-class structure** compatible with hierarchy (equivalence inside boxes — cf. e-boxes `⊥` in `e-hypergraphs/`)

Intuition: outer graph = term structure; inner layers = binder scopes; e-equivalence = partitions inside boxes.

### DPO rewriting

Same paradigm as Bonchi DPOI + `e-hypergraphs/` EDPOI:

```
Rule:  L ← interface → R
Host:  match L in G; pushout complement C; pushout with R → H
```

**Claim (abstract):** syntactic rewrite on closed enriched terms ↔ DPO step on hierarchical hypergraph, **sound and complete** modulo theory + structural equations.

**Key property:** SMC equations (symmetry, interchange, curry/apply laws) need not be searched — they are **built into** the hypergraph representation (isomorphism).

### Worked examples (from surviving HTML)

**Fig. 1 — λ-term with sharing:**

```
λf. f ((λx. f x) 2)
```

String diagram: λ-abstraction = rounded box; application = half-circle; **contraction** shares `f` across scopes (both occurrences unified — unlike de Bruijn `%0` / `%1`).

**Fig. 2 — e-graph rewrite chain:**

Rules like `(a*2)/2`, `x*2 → x<<1`, `(x*y)/z → x*(y/z)`, `x/x → 1` applied **non-destructively**; bottom row = equivalent string diagram with e-class sharing (from Ghica et al. monoidal e-graph paper).

## Results

- Conceptual resolution of binding + capture-avoidance for **equality saturation on λ-calculus**
- Formal bridge: **CCC enriched terms ↔ hierarchical hypergraphs ↔ DPO**
- Builds on and subsumes (with overlap) monoidal e-hypergraph framework

## Assumptions & limitations

- **Local `paper.html` is truncated** at §I-C — soundness/completeness proofs, full hierarchical hypergraph definition, and e-matching algorithm **not verified** from local files
- arXiv note: **substantial overlap with 2406.15882** — read `e-hypergraphs/NOTES.md` first for EDPOI, e-boxes, consistency `☺`
- **No implementation** in e-hyp engine; DPO e-hypergraphs are not shipped
- Cyclic / trace structure for recursion may need **`rewriting-traced-comonoid/`** in addition (e-hypergraphs paper cites trace for cycles)
- β-reduction details (explicit substitution calculus) flagged in intro as under-specified in prior egg-style work

## Open questions / things to verify

- Full LaTeX reading: hierarchical hypergraph **definition**, EDPOI with functorial boxes, critical-pair / confluence story
- **E-matching** on hierarchical host graphs — paper likely extends convex matching; not covered by a flat relational join matcher
- Minimal **test theory** for e-hyp engine: η, β, assoc on λ + arithmetic — saturation should merge α-equivalent diagrams
- Relationship to **egg** / **egglog** binders (if any) vs categorical route

## References to follow up

- **Monoidal e-graphs / e-hypergraphs (Cartesian bridge)** — arXiv 2406.15882 `[tiurin-2024-e-hypergraphs]` (`e-hypergraphs/`)
- **String diagrams for λ** — Ghica & Zanasi 2023, arXiv 2305.18945 `[ghica-2023-string-diagrams-lambda-calculi]`
- **Hypergraph rewriting** — Bonchi et al. 2012.01847, 2104.14686 (`bonchi-string-diagrams-i/ii/`)
- **Traced comonoid rewriting** — `rewriting-traced-comonoid/` (feedback / cycles)
- **Relational e-matching** — Zhang et al. (`relational-e-matching/`) — orthogonal algorithmic layer

## File map

- `paper.html` — abstract + §I only (**truncated**)
- `metadata.atom`, `arxiv-id.txt`
- `SOURCE.md` — provenance + re-fetch instructions
- **Companion:** `../e-hypergraphs/NOTES.md` — monoidal case without binders

## e-hyp engine alignment cheat sheet

```
Paper concept                 e-hyp engine
──────────────────────────────────────────────────
E-graph + binders             not implemented
Semilattice enrichment        implicit e-classes (enriched union-find)
Closed SMC / λ                ehyp/theories/closed.py (partial; no binders)
Hierarchical hypergraph       not shipped (additive ⊥ e-box is a design target)
DPO rewrite step              not implemented; not Carrier.saturate()
String diagram λ              DisCoPy bridge functors (no binders)
Relational e-matching         interpreted _ematch.py (binder-free)
Proof forest                  ProofForest / verify_proof() (no λ yet)
```

**Suggested test direction:** port Fig. 1 λ-term + small β/η theory; assert shared `f` e-class and α-equivalent rewrites merge — even as **spec-only** before hypergraph backend exists.
