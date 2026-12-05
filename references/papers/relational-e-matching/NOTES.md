---
type: paper
key: zhang-2022-relational-e-matching
title: "Relational E-Matching"
authors: [Zhang, Wang, Willsey, Tatlock]
year: 2022
venue: "POPL 2022"
arxiv: "2108.02290"
url: "https://arxiv.org/abs/2108.02290"
slug: relational-e-matching
summary: >
  Reframes e-matching as conjunctive-query answering: each e-node is a relational
  tuple, each pattern is a CQ, and joins enforce structure and variable equality
  at once. Generic join yields the first worst-case-optimal e-matching bound in
  output size (data complexity), and the egg prototype was simpler and orders of
  magnitude faster than backtracking on hard patterns.
consult_for: >
  Implementing or optimizing the relational matcher (`_ematch.py` TheoryMatcher): CQ
  compilation, atom elimination order, seminaive delta, and multi-pattern rules.
---
# Relational E-Matching

**Cite as:** Zhang et al. (2022), *Relational E-Matching* · **arXiv:** [2108.02290](https://arxiv.org/abs/2108.02290) · **Source:** see `SOURCE.md`

## TL;DR

E-matching on e-graphs is conjunctive-query answering: each e-node becomes a relational tuple, each pattern becomes a CQ, and joins enforce both structure and variable equality at once. Generic join gives the first worst-case-optimal e-matching bound in output size (data complexity), not pattern size. The egg prototype was simpler and orders of magnitude faster than backtracking on hard patterns.

## When to consult this paper

- Implementing or optimizing the e-hyp engine's interpreted conjunctive-query matcher (`ehyp/functors/carrier_matcher/_ematch.py`)
- Choosing atom elimination order or explaining why seminaive delta masks help
- Arguing correctness/complexity of per-arity relation tables vs egg-style backtracking
- Designing multi-pattern rules (free in relational model — one bigger CQ)
- Benchmarking cyclic / nonlinear patterns where backtracking blows up

## Key contributions

- Formal reduction: e-graph → relational DB; pattern → CQ (with auxiliary variables)
- Worst-case optimal e-matching via generic join (Ngo et al. 2018)
- First **data complexity** bound: runtime as function of e-graph size + output size
- Multi-patterns need no special algorithm
- egg evaluation: ~500-line modular GJ vs intertwined backtracking

## Method

### E-graph as database

Domain = e-class ids. For each function symbol `f` of arity `k`, relation `R_f` has arity `k+1`:

- Column 1: **eclass id** of the node (root of that application)
- Columns 2…k+1: **canonical** child e-class ids

Each e-node `f(c_1,…,c_k) → c` is one tuple `(c, c_1, …, c_k)`.

**Predecessor-prototype mapping (historical; the predecessor prototype is not published):** its `EGraph.to_jax_tables()` exported exactly this, keyed by arity:

```
arity k → int32[N_k, k+2]
row = [op_id, eclass_id, arg0, …, arg_{k-1}]
```

`op_id` is an extra column vs the paper (symbol table interning); join still filters `table[:,0] == op_id` first.

### Pattern → conjunctive query

Pattern `f(α, g(α))` compiles to:

```
Q(root, α) ← R_f(root, α, x), R_g(x, α).
```

Auxiliary variable `x` links parent and child structurally; repeated `α` is ordinary join equality (not a posteriori filter).

**Compile sketch (Figure 8):** `Aux(p)` returns fresh vars + atom list; `Compile(p)` sets CQ head to root + pattern variables.

### Algorithm 3 — Relational E-Matching

```
Input:  e-graph E, patterns ps
Output: all substitutions per pattern

1. I ← EGraphToDatabase(E)
2. qs ← { PatternToCQ(p) | p ∈ ps }
3. return { EvalCQ(q, I) | q ∈ qs }
```

`EvalCQ` uses generic join (or fast path: single-relation scan for linear patterns).

### Generic join (Algorithm 1, background)

Recursive on variable ordering `π`:

1. Pick variable `x`; intersect active relations' `x`-columns: `⋂_j R_j.x` in `O(min_j |R_j.x|)`
2. For each value `v_x`, build residual query with `x ↦ v_x`; recurse

Triangle query example (Algorithm 2) illustrates trie-shaped intersections.

**Predecessor prototype (historical):** `_execute_atom` + `_join_mask` implemented **one join step** (filter op, broadcast compatibility). Full generic join / trie indices were never ported — an elimination-order heuristic approximated the GJ variable order. The current `_ematch.py` is an interpreted backtracking join over the store's shards; worst-case optimality is not claimed.

### Complexity (from the paper)

**Theorem (worst-case optimal):** Fix pattern `p`, `M(p,E)` = substitutions on e-graph `E` with `N` e-nodes. Relational e-matching runs in

```
O(max_E |M(p,E)|)
```

(one-to-one CQ ↔ e-match outputs; generic join is output-linear).

**Theorem 2 (data complexity, output-tightened):** Pattern `p` → CQ `Q( X̄ ) ← R_1(X̄_1), …, R_m(X̄_m)`. On compiled DB `I` with `N` nodes:

```
O( √( |Q(I)| · Π_i |R_i| ) ) ≤ O( √( |Q(I)| · N^m )
```

Example: `f(g(α))` → `Q(r,α) ← R_f(r,x), R_g(x,α)` gives bound `N√|Q|` via covering query `C(r,α)`.

**Contrast:** Backtracking on `f(α,g(α))` is `O(N²)`; hash join on compiled CQ is `O(N)`.

E-matching is NP-hard in **pattern size** (Kozen 1977); relational view separates query vs data complexity.

### Optimizations (Section 4)

| Idea | Paper | Predecessor prototype (historical) |
|------|-------|------------|
| Fast path: no join (linear pattern) | scan one `R_f` | single-atom plans |
| Variable ordering heuristics | high fan-in vars first | `compile_pattern` `elim_order` |
| Functional dependencies | e-node sig → unique eclass | hashcons invariant |
| Batching same-atom vars | trie batching | partial: pow2-pad bindings |
| Pushdown filters | any order vs backtracking | relational plan freedom |
| Incremental / seminaive | IVM perspective | `run_query_seminaive` + `_node_round` |

### Seminaive (discussion §6.3)

Paper: incremental e-matching = maintaining matches under small e-graph deltas (IVM). **Predecessor prototype (historical):** `run_query_seminaive` restricted one atom per trigger to rows in `delta_mask` (nodes interned since last round) — standard Datalog seminaive.

## Results

- egg benchmarks: GJ up to **>10⁶×** vs backtracking on complex patterns; wins largest when output small and pattern large/nonlinear
- Index build (hash tries) can dominate first run; second run amortizes
- Implementation: ~80 lines egg glue + <500 lines GJ library vs ~500 lines monolithic backtracking

## Assumptions & limitations

- Compiled relations use **canonical** e-class ids (post-union-find); rebuild must maintain this
- Generic join needs trie indices + constant-time residual projection; the predecessor prototype used simpler GPU join masks, and the current `_ematch.py` uses a backtracking join
- Cyclic patterns → cyclic CQs; binary join plans can be suboptimal; GJ needed for guarantee
- HTML rendering is authoritative; some algorithm pseudocode uses unparsed math in source HTML
- Multi-patterns: one CQ, but cross-pattern variable sharing must match egg semantics

## Open questions / things to verify

- Implement true generic join (or a worst-case-optimal join library) vs the current backtracking join in `_ematch.py` — measure on triangle / BV-like patterns
- Cardinality-based variable ordering (paper uses simple heuristics; egglog may do better)
- Functional-dependency-aware planning (each e-node row FD: args → eclass)
- Proof edges: relational matching does not address congruence witness gaps (see Flatt / host `rebuild()`)

## References to follow up

- **egg** — Willsey et al. 2021 (baseline system)
- **Generic join** — Ngo et al. 2014; survey Ngo et al. 2018
- **AGM bound** — Atserias, Grohe, Marx 2013
- **egglog** — relational / fixpoint view (Zhang et al. 2024)
- **Omelets Need Onions** — bottom-up as another query plan (Zucker 2504.14340)

## File map

- `paper.html` — full POPL paper with Algorithms 1–3, Figures 6–8
- `SOURCE.md` — provenance
- `arxiv-id.txt` — `2108.02290`

## Predecessor-prototype alignment cheat sheet

Mapping notes written against the predecessor prototype; names below are historical.

```
Paper                    predecessor prototype
────────────────────────────────────────────
R_f(eclass, args…)       to_jax_tables()[arity]
CQ atom                  match.Atom
Variable binding         int32[B, n_vars], -1 unbound
Join step                _join_mask + host reconstruct
Pattern compile          compile_pattern → QueryPlan
Seminaive delta          to_jax_seminaive_delta_masks
EvalCQ / GJ              run_query / run_query_seminaive (partial)
```

**Proof forest:** saturation stores `{var: eclass_id}` at match time (`theory.saturate`); `explain()` materializes terms later — consistent with “bindings first, extract lazy” from egg small-proofs line of work, not this paper’s focus.
