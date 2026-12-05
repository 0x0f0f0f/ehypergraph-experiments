---
type: paper
key: hadzihasanovic-2023-subdiagram-matching
title: "Higher-Dimensional Subdiagram Matching"
authors: [Hadzihasanovic, Kessler]
year: 2023
venue: "LICS 2023"
arxiv: "2304.09216"
doi: "10.1109/LICS56636.2023.10175726"
url: "https://arxiv.org/abs/2304.09216"
slug: higher-dimensional-subdiagram-matching
summary: >
  The matching problem for rewritable subdiagrams in diagrammatic sets: a rewrite rule is the two halves
  of an (n+1)-cell boundary, and the basic step matches an input boundary against a rewritable submolecule.
  Via new results on layerings of diagrams, gives an algorithm that is superpolynomial in general but
  polynomial under acyclicity conditions that hold automatically up to dimension 3 (O(|edges_3 U|)); dim 4
  is open.
consult_for: >
  The matching side of the oriented-graded-poset model — comparable to our convex-DPO / relational
  e-matching. Consult for: the rewritable-submolecule criterion, layerings & flow-graph acyclicity, the
  NP-hard / poly-under-acyclicity complexity story (mirrors our convexity post-filter), and the
  'computation is data one dimension up' homoiconicity convergence with meta-saturation.
---

# Higher-Dimensional Subdiagram Matching

**Cite as:** Hadzihasanovic & Kessler (2023), *Higher-Dimensional Subdiagram Matching* · **arXiv:**
[2304.09216](https://arxiv.org/abs/2304.09216) · LICS 2023 · **Source:** see `SOURCE.md` (LaTeX e-print).

## TL;DR
Studies higher-dimensional rewriting **as a mechanism of computation** and asks whether the unit-cost-per-step
model is *reasonable* — i.e. whether **subdiagram matching** is polynomial. A rewrite rule is *"the two halves
of the boundary of an (n+1)-cell"* (`∂⁻r` = LHS, `∂⁺r` = RHS, both `n`-diagrams); the basic step matches an
input boundary against a **rewritable submolecule** of the target and substitutes the output boundary. The
matching problem is cognate to NP-complete subgraph matching, but using new results on **layerings of
diagrams** the authors give an algorithm that is **polynomial under acyclicity conditions which hold
automatically up to dimension 3** (an `O(|edges₃ U|)` algorithm in dim 3); dimension 4 is left open.

## When to consult this (in this project)
- Direct analogue of the **matcher** (conjunctive-query join + a topological/convexity filter,
  `docs/SEMANTICS.md` §11). Their complexity story mirrors it: subgraph matching is NP-hard, tractable under
  acyclicity/convexity (in the e-hyp engine convexity is a post-filter with no proven bound). Their
  acyclic-layering analysis is a candidate technique for **bounding the convex-match cost**.
- Their motivation — *"a computation is a diagram of (n+1)-cells, which is the data of a computation one
  dimension above"* — matches the homoiconic `level` tower (`docs/SEMANTICS.md` §14.1: theory = cells one
  level up, meta-saturation). Two communities reached the same "computation is data one dimension up" design.

## Key constructions (from the LaTeX `src/`)

**Rewritable submolecule problem.** Given regular molecules `V ↪ U` with `dim U = dim V = n` and `V` round,
decide whether the inclusion is a **submolecule inclusion** `V ⊑ U` (the `⊑` preorder of the data-structures
paper). This is what "the LHS matches here, rewritably" means.

**Layerings (`src/rewritable.tex`).** A `k`-layering decomposes a molecule into a sequence of layers along
codimension. **Thm (molecules admit layerings):** every regular molecule `U` admits a `k`-layering for some
`k < dim U`; **Cor:** it admits an `(n−1)`-layering (`n = dim U`); **Cor:** the codimension-1 *flow graph*
`flow_{n-1} U` is **acyclic**. The flow graph `flow_k U / flow_k V` is the reachability structure whose
acyclicity controls tractability.

**Rewritable-submolecule criterion (`src/rewritable.tex`, Thm).** For `V ↪ U` round, `n = dim U = dim V`,
`m = |gradeₙ U|`, `p = |gradeₙ V|`: a list of equivalent conditions characterising `V ⊑ U` via layerings /
flow-graph reachability. A decision algorithm follows; **general complexity** is superpolynomial:

$$ O\!\left(\prod_{k \leq n} |\mathrm{grade}_k U|! \,\cdot\, |\mathrm{grade}_k U| \right) $$

(the cost is the iteration over topological sorts / layerings).

**Molecule matching bound (`src/matching.tex`, Thm).** The molecule matching problem in dimension `n`:

$$ O\!\left(|\mathrm{grade}_n U|\,\cdot\,|\mathrm{grade}_n V|\,\cdot\,|V|\,\cdot\,|\mathrm{edges}_\lor V|\,\log|\mathrm{edges}_\lor V|\right). $$

(at most `|gradeₙ U|` iterations, each solving ≤ `|gradeₙ V|` submolecule-isomorphism problems via the
O(n³ log n) canonical form of the companion paper).

## Low-dimensional collapse — why dim ≤ 3 is tractable (`src/lowdim.tex`)
- **Dim ≤ 2:** for round `V ↪ U` with `dim U = dim V = 2`, the inclusion is *always* a submolecule inclusion
  ⇒ the rewritable-submolecule problem is **constant-time**.
- **Dim 3:** every regular molecule of `dim ≤ 3` is **stably frame-acyclic** (Thm); for round `V ↪ U`,
  `dim = 3`, submolecule-ness ⟺ acyclicity of `flow₂ U / flow₂ V`; hence the **rewritable submolecule problem
  in dim 3 is `O(|edges₃ U|)`** (Thm). This covers most current ACT applications (string-diagram rewriting is
  "3-dimensional").
- **Dim ≥ 4 open:** "not all topological sorts arise from layerings" from dim 4 on; flow graphs provably
  cannot be supplemented to restore the bijection in general. *Polynomial subdiagram matching in dim ≥ 4 is
  left as an open problem.*

## Relevance to e-hyp engine (summary)
The e-hyp engine's convex-DPO match + relational CQ is the *bipartite-dual* of HK's submolecule matching; both
face the subgraph-matching NP wall and both escape it under acyclicity (convexity ↔ their frame-acyclicity /
acyclic flow graph). The dim ≤ 3 tractability is the formal counterpart of why SMC/Frobenius/ZX
(coarity, "3-dimensional") matching can be practical. Their layering machinery is the literature to mine for
a *proven* bound on convex matching rather than a post-filter heuristic.

## References to follow up
- Hadzihasanovic & Kessler (2023), *Data Structures…* — arXiv:2209.09509 (`papers/data-structures-diagram-rewriting/`)
  — the O(n³ log n) submolecule isomorphism this paper calls as a subroutine.
- Bonchi et al., *String Diagram Rewrite Theory II* `[bonchi-2022-string-diagrams-ii]` — convex matches, the
  dual (string-diagram) formulation of the same dim-3 tractability.

## File map
- `alphaxiv.md` — readable full text
- `src/rewritable.tex` — layerings, flow graphs, rewritable-submolecule criterion + general complexity (exact)
- `src/matching.tex` — the molecule matching algorithm + bound (exact)
- `src/lowdim.tex` — dim ≤ 2 / dim 3 tractability, dim 4 open problem (exact)
- `src/structures.tex` — recap of oriented graded posets / molecules
- `paper.pdf` — original PDF · `SOURCE.md` — provenance · `arxiv-id.txt` — for re-fetching
