---
type: paper
key: zucker-2025-omelets-onions
title: "Omelets Need Onions: E-graphs Modulo Theories via Bottom-up E-matching"
authors: [Zucker]
year: 2025
venue: "EGRAPHS 2025"
arxiv: "2504.14340"
url: "https://arxiv.org/abs/2504.14340"
slug: omelets-onions
summary: >
  Combines generic e-graph rewriting with bespoke theory solvers (sets, linear
  algebra, AC) via bottom-up e-matching over a term bank and semantic e-ids
  (structured values plus theory canonizers instead of integer union-find).
  Bottom-up is a query plan that grounds variables early and shares indexing with
  e-graph growth.
consult_for: >
  Roadmap for e-graphs modulo theories (EMT) beyond syntactic rules (semantic e-ids =
  theory-parametric canonizers in the equality authority), and choosing bottom-up vs
  relational join order in the matcher (`ehyp/functors/carrier_matcher/_ematch.py`).
---

# Omelets Need Onions: E-graphs Modulo Theories via Bottom-up E-matching

**Cite as:** Zucker (2025), *Omelets Need Onions* · **arXiv:** [2504.14340](https://arxiv.org/abs/2504.14340) · **Source:** see `SOURCE.md`

## TL;DR

Combining generic e-graph rewriting with **bespoke theory solvers** (sets, linear algebra, AC, etc.) works best via two ideas: **bottom-up e-matching** over a term bank `(E,T)` (equations + enumerated terms), and **semantic e-ids** (structured values + theory-specific canonizers instead of integer union-find). Bottom-up is a query plan for relational e-matching that grounds variables early and shares indexing with e-graph growth; top-down struggles when theories make “expanding e-class → e-nodes” expensive or ill-defined.

## When to consult this paper

- Roadmap for EMT (e-graphs modulo theories) beyond syntactic rules
- Choosing bottom-up vs relational join order in the matcher (`ehyp/functors/carrier_matcher/_ematch.py`)
- Designing semantic canonizers for AC, sets, linear systems (cf. `ehyp/core/_canonizer.py`)
- Explaining why relational joins and nested loops (bottom-up idiom) both matter
- Performance intuition when `N/E ≫ 1` (many e-nodes per e-class — theory-heavy graphs)

## Key contributions

- Problem taxonomy: e-matching as equation solving `p =^? t` with varying solution cardinalities
- Bottom-up e-matching: scan term bank / e-classes to fill pattern variables — `O(E^V · …)` vs top-down `O(E · (N/E)^depth)`
- Bottom-up ⊂ relational e-matching (specific query plan); top-down also expressible
- **Semantic e-ids:** replace UF with theory canonizers (Gaussian elimination, Gröbner, multisets, …)
- Pragmatic EMT architecture: same direction as term insertion, “ground is good”

## Method

### Two e-matching problems

1. **Top-down (egg-style):** pattern `p` vs one e-class — expand e-class to e-nodes, recurse to children.
2. **Bottom-up:** pattern `p`, term bank `T` — assign each pattern variable `v ∈ V` some `t ∈ T` (often e-class representatives), check `p[σ]` against `T` / e-graph.

E-graph really stores **(E, T)**: equivalence `E` plus term bank `T` of known representatives.

**e-hyp engine:** the interpreted matcher (`ehyp/functors/carrier_matcher/_ematch.py`) follows this paper: it scans the SoA shards (the term bank) to ground pattern variables and joins on the enriched union-find canonical root — bottom-up over e-node rows, not top-down e-class expansion.

### Solution cardinality spectrum (Section 1.2)

| Type                   | Example                        | Bottom-up                          |
| ---------------------- | ------------------------------ | ---------------------------------- |
| 0 or 1                 | `cons(X,Y) =^? cons(zero,nil)` | single substitution                |
| Finite many            | `{X,Y} =^? {1,2}` (AC/set)     | enumerate bank                     |
| Infinite               | `X+Y =^? 42`                   | need theory solver, not naive scan |
| No finite complete set | `X+Y =^? π`                    | theory-specific                    |

**Implication:** semantic e-ids + canonizers handle infinite/semantic theories; pure bank scan only for finite structural cases.

### Bottom-up idiom (shallow embedding)

```python
for ec_x in eclasses:
  for ec_y in eclasses:
    if rule_applies(ec_x, ec_y):
      merge(lhs, rhs)
```

Pattern appears once; loops bind variables. Top-down specialized code duplicates pattern structure across expansion branches.

### Complexity (verbatim flavor from paper)

E-graph: `E` e-classes, `N` e-nodes, average `N/E` nodes per class, `V` pattern variables.

**Top-down:** pays `E` at root, factor `(N/E)` per expansion → roughly `O(E · (N/E)^{depth})`.

**Bottom-up:** scan `E` per variable, lookup/instantiate ≈ `O(ln N)`:

```
O(E^V · d · ln N)   (paper’s rough form)
```

When `N/E = 1` (syntactic ground terms), top-down looks fine — explains egg defaults.

**Bad bottom-up pattern:** shallow, many variables — e.g. `foo(X0,…,X6)` with 7 independent loops over `E`.

**Good bottom-up pattern:** deep, shared variables — relational / nested structure with few free vars.

### Bottom-up vs relational e-matching (Zhang et al. 2022)

> Bottom-up e-matching can be seen as a particular query plan for relational e-matching using a generic join.

Relational view: freedom to mix top-down, bottom-up, sideways joins. Zucker’s “negative” take: full optimizer is another subsystem; **bottom-up + theories** only needs existing lookups/canonizers.

### Why bottom-up fits EMT

1. Same direction as adding terms to e-graph (intern, canonize, hashcons).
2. Grounds variables immediately — e-graphs store ground e-nodes.
3. Top-down needs **expand e-class → children** — breaks or is expensive under theories (no canonical child enumeration).
4. Can emulate top-down by filling term bank with all subterms (when enumerable).

Improvements: filter tables by variable occurrence; push constructions up loop nest; **multi-sorted** union-finds (scan only e-classes of sort).

### Semantic e-ids (Section 3)

Replace integer e-class id + UF with:

- **Structured value** (semantic e-id): e.g. row-echelon matrix, multiset `ℕ^{{e_i}}`, Gröbner basis pointer, etc.
- **Canonizer:** `assert_eq(v1, v2)`, `canonicalize(v)`, `compare` — theory-specific complete or partial completion.

**Model view:** ordinary e-graph = minimal partial model of ground equations `t_1 = t_2` and existence `↓t`; tables are partial functions `⟦f⟧`. Semantic e-id is value in model, not only UF representative.

**Minimal interface (conceptual):**

```
canonicalize : Value → Value
assert_eq    : Value × Value → Value   // may merge/collapse dimensions
```

**Examples in paper:**

| Theory                 | Semantic domain     | Canonizer                        |
| ---------------------- | ------------------- | -------------------------------- |
| Linear                 | `span{e_i} / V_E`   | Gaussian elimination on `Ax=0`   |
| Affine                 | same + offset       | augmented elimination            |
| Polynomials            | quotient ring       | Gröbner basis                    |
| Multisets              | `ℕ^{fin}` supports  | AC-specialized completion        |
| Groups on edges        | UF + group elements | compose on parent pointers       |
| Ground terms as values | nested e-graph      | meta-layers                      |
| Strings / monoids      | finitely presented  | Knuth-Bendix (may not terminate) |

**e-hyp engine:** a canonizer ladder (`ehyp/core/_canonizer.py`) absorbs some structural axioms into canonical form before congruence (AC via leg symmetry, spider fusion, snake); linear-algebra and polynomial canonizers are not implemented.

### Alternative EMT approaches (Section 4, summary)

- Merge containers into e-nodes (set/multiset children)
- Relational AC matching (Zucker 2023) — DB encoding of AC
- Off-by-one: container-as-enode vs semantic-id

## Results

- Position paper + design patterns; not a single benchmark suite
- Claims bottom-up + semantic e-ids are the pragmatic EMT stack
- Cites relational e-matching and egg; argues implementation economy for theories

## Assumptions & limitations

- Term bank must be constructible / bounded for bottom-up scan
- Semantic canonizers may not terminate (early cutoff → incomplete but “self-healing” e-graph)
- Does not replace relational WCO join theory for hard **syntactic** patterns
- Shallow patterns with many variables remain bad for bottom-up

## Open questions / things to verify

- Hybrid plan choice: relational join vs bottom-up loops for `V ≤ 2`
- Semantic e-id prototype for AC (multiset) vs the cost of saturating AC rules generically
- Sorted tables per type — maps to the store's sharding by `(grade, n, m, op)`
- Can `ProofForest` (`ehyp/core/proof.py`) record merges made inside a canonizer (theory-level) with the same `explain()` story?

## References to follow up

- **Relational E-Matching** — 2108.02290 (general join)
- **Semantic foundations EqSat** — 2501.02413 (fixpoint / chase semantics)
- **egg** — Willsey et al. 2021
- **Relational AC matching** — Zucker 2023
- **egglog** — fixpoint + relations

## Second reading: EMT and the equality authority

(Merged from a second, independently written note on the same paper.)

### When to consult this paper
- **Theory-parametric equality authority.** Zucker's abstract canonizer interface
  `(create, eq, fresh, canon, assert_eq)`, parameterized by theory, is the shape of the e-hyp engine's
  enriched union-find operations (`fresh`/`canon`/`assert_eq`/`eq`; `docs/SEMANTICS.md` §3). His
  "semantic e-id lives in `V_theory`" is the reading to use when asking what a theory adds at REBUILD.
- **Generalizing the union-find.** This paper is the menu of what a *structured* union-find could be:
  linear (row-echelon), polynomial (Gröbner), multiset/AC, monoid/string, group-labeled,
  constructor/primitive, nested-e-graph. Directly informs any "bake AC/linear into the engine" move.
- **Bottom-up vs relational/top-down matching.** Bears on unifying the term and diagram matchers:
  bottom-up is "a particular query plan for relational e-matching."
- **Group-labeled union-find ↔ the enriched UF.** The enriched union-find (σ∈G on the pointer,
  `docs/SEMANTICS.md` §3) is an instance of a union-find carrying group elements on its edges.

### Key contributions
1. **Bottom-up e-matching as the theory-friendly e-matcher** — grounds variables from a term bank, then
   looks up the instantiated pattern; reuses existing insert-direction machinery, so adding theories
   becomes cheap.
2. **Semantic e-ids / generalized union-find** — the e-id becomes a value in a theory-specific canonizer;
   `EMT = SMT − SAT`; a catalogue of completable ground theories.
3. The **e-graph-as-minimal-model** lens: e-ids = the model's values `V`, e-node tables = the partial
   functions `⟦f⟧`; a plain e-graph has `V` uninterpreted (equality only), EMT interprets `V` onto a
   structured domain.

### Method

#### Bottom-up e-matching
Given a pattern with variables `V` and a **term bank** `T`, the substitutions are bounded by
`{ {v ↦ t | v ∈ V} | t ∈ T }`: scan `T` (one loop per variable), then **construct** the instantiated
LHS by a hashcons lookup; if it exists, `union(lhs, rhs)`. The paper's shallow Python idiom for the
rule `foo(bar(X), Y) -> biz(X)` is two nested loops over e-classes with a possibly-failing hashcons
lookup of `foo[bar[X], Y]`, followed by `union` with `biz(X)` (`src/toy.tex`).
Pruned form intersects only the tables where each variable occurs and hoists intermediate lookups;
multi-sorted logic (a **union-find per sort**) lets you scan only e-ids of the variable's sort.

**Complexity** (e-graph with `E` e-classes, `N` e-nodes, average `N/E` e-nodes per class, pattern depth
`d`, variable count `V`), exact from `src/toy.tex`:
- top-down: `$O(E(\frac{N}{E})^d)$` — **exponential in pattern depth `d`** (pays `N/E` per e-class
  expansion).
- bottom-up: `$O(E^V d \ln(N))$` — **exponential in variable count `V`**, only `O(ln N)` per
  instantiation lookup.
So: bottom-up wins on **deep, few-variable** patterns (`foo(foo(foo(...X)))`); top-down wins on
**shallow, many-variable** patterns (`foo(bar X, bar Y, bar Z, ...)`). For ground syntactic terms with
no theory `N/E = 1`, so top-down's exponential vanishes and it dominates — "people use simple syntactic
terms not because they don't want theories, but because baking them in is complex; bottom-up
ameliorates this." Both are **query plans for relational e-matching** (Zhang et al. 2022 / generic join).
Main advantage: bottom-up *proceeds in the same direction as adding terms*, reusing existing indices +
canonizers. "Ground is good. Unground is bad." Bottom-up can emulate top-down (fill the bank with the
target's subterms) and is *strictly more powerful* (works when subterm enumeration is impossible).

#### Semantic e-ids / generalized union-find
Generalize the e-id and union-find to a **theory-specific canonizer** with the abstract interface
(verbatim, `src/toy.tex:412`):
```ocaml
val create    : unit -> t
val eq        : t -> eid -> eid -> bool
val fresh     : t -> eid               (* makeset *)
val canon     : t -> eid -> eid        (* find    *)
val assert_eq : t -> eid -> eid -> unit (* union   *)
```
> "This API is largely the same as that required by the theory of an SMT solver minus the support for
> backtracking. This complies with the schematic equation **`EMT = SMT − SAT`**. It is particularly
> close to the interface of Shostak style theory combination."

**E-graph as minimal model.** A simple e-graph is an uninterpreted partial-function model `M` of the
ground equations + existence assertions that built it: e-ids = the values `V`, e-node tables = the data
of the partial functions `⟦f⟧`. EMT interprets `V` onto a **structured domain**. Each theory is a kind
of theory-specific *ground Knuth–Bendix completion* (the plain union-find is itself the ground-atomic
case: KB-completing `e2=e1, e3=e1, e5=e4` gives rewrite rules `e2→e1, e3→e1, e5→e4` = parent pointers).
Catalogue of completable ground theories (semantic domains exact from `src/toy.tex`):
- **Linear** — Gaussian elimination / row echelon form; `$\mathcal{V} = \mathrm{span}_\mathbb{Q}\{e_1,e_2,...\} / V_E$` (vector space modulo the asserted-equation subspace). Canonizes `Σ aᵢeᵢ`.
- **Polynomial** — Gröbner bases; `$\mathcal{V} = \mathbb{Q}[e_1,e_2,..] / I_E$` (quotient ring mod the
  ideal). Bakes in e.g. `sin²+cos²=1`.
- **Multiset / AC** — finitely-supported multisets `$\mathbb{N}^{\{e_1,e_2,...\}}$`;
  `$\mathcal{V} = \mathrm{span}_\mathbb{N}\{e_1,e_2,...\} / V_E$` (a special case of Gröbner; one AC op
  per sort).
- **Group-labeled union-find** — carry group elements on the union-find edges (compose while chasing
  parents, invert to flip leaf↔root); stores "equivalence modulo a group action" (e.g. `x+6 = y−3`).
  Permutation groups → nominal rewriting / **slotted e-graphs** (binders).
- **Constructors + primitives** — `$\mathcal{V} = \{e_i\} ⊎ P / E$`; primitive always wins the union
  root; unioning compatible constructors = unification, incompatible = error (injectivity).
- **Strings / monoids** — string KB completion; `⟨e₁,e₂,...|R_E⟩` finitely-presented monoid (may not
  terminate — Turing-complete). Compelling for stateful computation; cf. groups, non-commutative rings.
- **Nested e-graph / SMT terms / lambda closures (NbE)** — "in an amusing self-reflection, the semantic
  e-id could itself be a ground term; the theory solver could be an e-graph." Closures-as-e-ids connect
  to Normalization-by-Evaluation.

Theory solvers whose completion may not terminate can be run with hope or early-terminated; "the e-graph
typically has a self-healing character in the face of incomplete canonization."

#### Alternative EMT approaches (§4)
- **Extraction-based substitution** (Koehler et al.): extract a term, simplify with bespoke routines,
  reinsert — for any theory where you want to avoid intermediate junk (e.g. binders).
- **Side-car SMT** (mirror unions into Z3): enables SMT-guarded rules (linear inequalities).
- **Generalized e-nodes** ("off by one" from semantic e-ids): e-nodes with set/multiset/poly *children*;
  `fn children(self) -> Vec<Vec<Id>>`.

### Results
Conceptual/pragmatic paper (a recipe + a catalogue), no benchmark table. The asymptotic top-down vs
bottom-up comparison above is the main quantitative content.

### Assumptions & limitations
- Bottom-up is exponential in **variable count** — bad for shallow many-variable patterns; the right
  choice is pattern-dependent (relational e-matching picks the plan).
- Several theory canonizers (strings, general polynomial) need **non-terminating** completion; you accept
  incomplete canonization (sound, not complete).
- The whole framing is **term/ground** e-graphs + **algebraic** theories (AC, linear, polynomial, group,
  monoid). No string-diagram / monoidal-doctrine story (that is *our* orthogonal axis).

### Open questions / things to verify
- Which semantic-e-id theory (if any) is worth adding to the union-find for our workloads (AC for
  commutative ops; group-labeled for the σ enrichment)?
- Is bottom-up the better matcher for our diagram/hub patterns (shallow, many wires) — or exactly the
  worst case?
- Does `EMT = SMT − SAT` (Shostak combination) compose with the doctrine axis — i.e.
  is "doctrine" + "semantic-e-id theory" a *two-axis* parameter space?

### References to follow up
- Zhang, Wang, Willsey, Tatlock (2022), *Relational E-Matching* — arXiv:2108.02290 (already a project
  reference; the umbrella both matchers are query plans of).
- Willsey et al. (2021), *egg* — `[willsey-2021-egg]`.
- Wang, Willsey, Suciu (2023), *Free Join* — arXiv:2301.10841 (WCOJ + traditional joins; the query-plan
  freedom Zucker invokes).
- Lemerre & Lesbre (2024), *Labeled Union-Find for Constraint Factorization* — the group-labeled UF.
- Schneider, Rossel et al. (PLDI 2025), *Slotted E-Graphs* — permutation-group e-ids for binders.
- Singher & Itzhaky (2023), *Colored E-Graph* — context-tagged e-ids (arXiv:2305.19203).
- Marché (1996), *Normalized Rewriting* — the closest classical ancestor.
- Wang (2025), *Completeness of Equational Proofs with Equality Saturation* (Birkhoff) — termbank
  completeness, cited on why naive saturation's termbank expansion is incomplete.

## File map

- `paper.html` — Sections 1–4 (intro, bottom-up, semantic e-ids, alternatives)
- `SOURCE.md`, `arxiv-id.txt`
- **Code:** `ehyp/functors/carrier_matcher/_ematch.py`, `ehyp/core/_canonizer.py`, `ehyp/theories/`

## Predecessor alignment cheat sheet (historical)

Written against the predecessor prototype (not published); the identifiers on the right are historical (only the `proof.py` name survives, as `ehyp/core/proof.py`).

```
Zucker (EMT)                 predecessor prototype
─────────────────────────────────────────────────────
Bottom-up bank scan          run_query on to_jax_tables()
Relational plan freedom      elim_order + _join_mask
Seminaive / incremental      run_query_seminaive
Semantic e-id                int eclass + UnionFind
Theory canonizer             (future) per-theory module
Top-down expand              not primary path
Proof / explain              proof.py (syntactic merges)
```

**Takeaway:** treat bottom-up plans and semantic e-ids as the path to cheap AC/sets/linear theories without exploding `N/E`. The paper argues against implementing full generic join + full top-down + full theory solvers — pick bottom-up-shaped plans and plug canonizers.
