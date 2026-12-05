---
type: paper
key: flatt-2022-small-proofs-congruence
title: "Small Proofs from Congruence Closure"
authors: [Flatt, Coward, Willsey, Tatlock, Panchekha]
year: 2022
venue: "FMCAD 2022"
arxiv: "2209.03398"
url: "https://arxiv.org/abs/2209.03398"
slug: small-proofs-congruence-closure
summary: >
  Introduces proof minimization for e-graph-based congruence closure. Defines DAG size
  and tree size metrics, proves minimum DAG size is NP-complete, gives an O(n^5) optimal
  algorithm for minimum tree size (TreeOpt), and a practical O(n log n) greedy algorithm.
  Implemented in egg, yielding the first certifying equality saturation engine — proofs
  72.8% the size of Z3's; RTL verification time halved (4.7h → 2.3h).
consult_for: >
  When working on `ehyp/core/proof.py` / `ProofForest` — especially `explain()` and the
  spanning-tree LCA algorithm. This paper is the foundational reference for egg's proof
  production (spanning-tree representation, c-graph, LCA-based proof size estimation).
  Consult when considering proof minimization, proof tree vs DAG metrics, or certifying
  output.
---
# Small Proofs from Congruence Closure

**arXiv:** 2209.03398 · **Authors:** Flatt, Coward, Willsey, Tatlock, Panchekha (FMCAD 2022) · **Source:** see `SOURCE.md`

## TL;DR

Proof minimization for e-graph congruence closure. The paper shows minimum-size proof generation is NP-complete (DAG size metric), gives a polynomial O(n^5) tree-size-optimal algorithm (TreeOpt), and a practical O(n log n) greedy algorithm that achieves ~106% of optimal tree size on benchmarks. Implemented in egg — first certifying equality saturation engine. Cuts Z3's proof size by 27% on average; reduces industrial RTL verification replay from 4.7h to 2.3h.

## When to consult this paper

- Understanding how `ehyp/core/proof.py`'s `explain()` works: the spanning-tree traversal and LCA structure come from §II of this paper (citing Nieuwenhuis & Oliveras 2005).
- When considering proof minimization in the e-hyp engine — the c-graph structure and greedy algorithm are the reference designs.
- When the proof system needs to certify output for external checkers (Lean/Coq export, translation validation).
- Understanding the trade-off between DAG size (reuse-aware, NP-hard to minimize) and tree size (no reuse, polynomial-optimal).

## Key contributions

1. **C-graph** — stores all equality edges discovered during congruence closure (not just the spanning forest). Replaces the standard spanning-tree representation without changing asymptotic complexity of congruence closure.
2. **DAG size metric** — counts unique non-congruence edges in the proof; NP-complete to minimize (ILP formulation given).
3. **Tree size metric** — counts non-congruence edges without sharing; polynomial to minimize.
4. **TreeOpt algorithm** — O(n^5) (O(n^3) when |C| = O(n)): multi-pass shortest-path that iterates over congruence edge costs until fixed point.
5. **Greedy algorithm** — O(n log n): BFS with estimated congruence edge costs (from the spanning-tree reduced c-graph), limited fuel T=10. Achieves 105.9% of TreeOpt on average.
6. **First certifying equality saturation engine** (egg): implemented both algorithms.

## Method

### C-graph

A **c-graph** $(G, j)$ is an undirected graph where:
- **Non-congruence edges** $E \setminus C$: each edge $e$ between $v_1, v_2$ directly witnesses $v_1 = v_2$ from an input equality.
- **Congruence edges** $C$: each edge $e$ with $j(e) = (c_1 = c_2)$ witnesses $f(c_1) = f(c_2)$ via congruence over children $c_1, c_2$.

An edge is **valid** if its congruence children are e-connected in the reduced graph (removing the edge). Two vertices are **e-connected** if there is a path of valid edges.

**DAG size** = $|E \setminus C|$ (number of unique input equalities used).

**Tree size** of a path $P$ from $v_s$ to $v_t$:
```
tree_size(P) = (# non-congruence edges in P)
             + sum over congruence edge (v_l=v_r): tree_size(path from v_l to v_r)
```

### TreeOpt (O(n^5))

The paper gives TreeOpt as short pseudocode (see `alphaxiv.md` / arXiv §III). In outline:
initialize every vertex's self-distance to 0, non-congruence edge distances to 1 and congruence
distances to ∞; then, for up to |C| passes, recompute each congruence edge's distance as the
shortest path between its children under the current distances; finally return the shortest path
from start to end under those weights. It terminates at a fixed point after ≤|C| passes.

### Greedy (O(n log n))

Also given as pseudocode in the paper. A work queue starts with `(start, end)` and a fuel budget
`T` (T=10 in practice). For each popped pair it takes the shortest path under the estimated
congruence costs; non-congruence edges go straight into the proof, while each congruence edge
either pushes its children onto the queue (spending one unit of fuel) or, once fuel is exhausted,
contributes its unoptimized sub-proof.

**Estimating congruence costs:** reduce the c-graph to a spanning forest (the standard congruence closure proof tree). For any two nodes $a, b$ in the same tree:
```
tree_size_estimate(a, b) = size[a] + size[b] - 2 * size[lca(a, b)]
```
where `size[v]` = tree-size of the path from `v` to its tree root, computed in O(n log n) via union-find + Tarjan's offline LCA.

### Relationship to egg's `explain()`

Egg's standard proof production uses a **spanning tree** per e-class (the standard approach from Nieuwenhuis & Oliveras 2005 [their ref 16]). This paper extends it by:
1. Storing *all* equality edges (not just tree edges) in the c-graph.
2. Using the spanning-tree distances as greedy estimates.
3. Running the greedy BFS with limited fuel to extract a short proof.

The `explain(a, b)` function in egg (and the e-hyp engine's `Carrier.explain()` over its `ProofForest`) uses the spanning-tree LCA approach: find root of $a$'s tree, find root of $b$'s tree, if same root walk toward LCA combining paths. This is the baseline (unoptimized) version; the greedy algorithm is a post-processing step on top.

## Results (from evaluation)

On 3,571 Herbie benchmarks (where Z3 doesn't time out):
- Greedy: 72.8% the DAG size of Z3 on average; 51% the size at median for long proofs.
- Greedy is 105.9% of TreeOpt (very close to optimal tree size).
- RTL design case study: proof size down ~29% avg; verification replay 4.7h → 2.3h.

Summary table (% of TreeOpt):
| Algorithm | % of TreeOpt | Avg Time (ms) | Complexity |
|-----------|-------------|---------------|------------|
| TreeOpt   | 100%        | 1008.60       | O(n^3)     |
| Greedy    | 105.9%      | 39.33         | O(n log n) |
| Egg Reduc.| 138.7%      | 23.01         | O(n log n + k^2 log k) |
| Z3        | 147.3%      | 130.69        | O(n log n + k^2 log k) |
| Egg (none)| 185.9%      | 22.15         | O(n log n) |

## Assumptions & limitations

- Optimal DAG size is NP-complete — the ILP is intractable beyond toy instances.
- Greedy is not optimal for DAG size (only for tree size ≈); in 81.1% of benchmarks it finds the tree-optimal proof.
- The spanning-tree cost estimates for congruence edges are based on the first spanning tree found — if the initial spanning tree is poor, estimates may be off.
- The paper assumes a finite, fixed set of input equalities (quantifier-free); generalization to universally quantified rules (as in equality saturation) is left open.

## Open questions / things to verify

- Whether the e-hyp engine's `explain()` spanning-tree traversal exactly matches Nieuwenhuis & Oliveras 2005 or has a different variant.
- Whether a c-graph can be maintained lazily in the e-hyp engine (the `ProofForest` records one edge per merge — a spanning forest; the c-graph is not kept).
- Proof minimization is not implemented in the e-hyp engine — `explain()` produces the first spanning-tree proof found, not a minimized one.

## References to follow up

- Nieuwenhuis & Oliveras (2005), "Proof-producing congruence closure" (RTA'05) — the baseline spanning-tree algorithm egg builds on.
- Willsey et al. (2021), *egg* `[willsey-2021-egg]` — the equality saturation toolkit extended here.
- `[zhang-2022-relational-e-matching]` — cited as ref [13] in this paper.

## File map

- `alphaxiv.md` — readable full text (complete paper including all pseudocode)
- `paper.html` — ar5iv HTML (179 math tags, exact equations via MathML)
- `src/main.tex` — entry point
- `src/00-abstract.tex` .. `src/07-conclusion.tex` — sectioned source
- `SOURCE.md` — provenance
- `arxiv-id.txt` — for re-fetching
