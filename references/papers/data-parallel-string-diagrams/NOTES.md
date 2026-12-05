---
type: paper
key: wilson-2023-data-parallel-string-diagrams
title: "Data-Parallel Algorithms for String Diagrams"
authors: [Wilson, Zanasi]
year: 2023
venue: "arXiv preprint"
arxiv: "2305.01041"
url: "https://arxiv.org/abs/2305.01041"
slug: data-parallel-string-diagrams
summary: >
  Represents string diagrams as structured cospans (s, t, G) of bipartite
  multigraphs (ACSets) and gives linear-sequential / logarithmic-parallel
  algorithms for composition, tensor, term construction, and functor application
  using only integer arrays. The same IR supports Special Frobenius structure,
  enabling a functor to optics and reverse derivatives in O(n)/O(log n).
consult_for: >
  Building a GPU-friendly array-based diagram backend instead of nested term
  trees, scaling composition/tensor beyond DisCoPy term unfolding, and
  understanding bipartite hypergraph encodings — pairs with repos/yarrow-diagrams.md.
---

# Data-Parallel Algorithms for String Diagrams

**Cite as:** Wilson & Zanasi (2023), *Data-Parallel Algorithms for String Diagrams* · **arXiv:** [2305.01041](https://arxiv.org/abs/2305.01041) · **Source:** see `SOURCE.md`

## TL;DR

String diagrams are represented as **structured cospans** `(s, t, G)`: finite functions `s: A → G(W)`, `t: B → G(W)` plus a **bipartite multigraph** `G` encoding internal wiring (ACSet schema). **Composition** (pushout via coequalizer on wires) and **tensor** (coproduct of graphs) run in **linear sequential** and **logarithmic parallel** time using only integer arrays, prefix sums, stable sort, and connected components. The same IR supports **Special Frobenius** structure (hypergraph categories), enabling a functor to **optics** and **reverse derivatives** in O(n) / O(log n). Reference code: [yarrow](https://github.com/yarrow-id/diagrams).

## When to consult this paper

- Building a **GPU-friendly diagram backend** instead of nested term trees
- **Composition / tensor at scale** — when DisCoPy term unfolding is too slow
- Understanding **bipartite hypergraph** encodings used in Bonchi line + Yarrow (vs e-hypergraphs Tiurin)
- **Array algorithms** for diagram rewriting: coequalize = connected components on wire nodes
- **Not** for equality saturation — no e-graph; pair with `papers/relational-e-matching/` or egg/egglog for equational search

## Key contributions

1. Diagrams as **L-structured cospans** of bipartite multigraphs (ACSets), bijective with `(s, t, G)` in `FinFun` (Prop 4.3).
2. **Data-parallel algorithms:** composition, tensor, Σ-term construction, functor application — linear / log time.
3. **Frobenius-native** category `Diagram_{Σ+Frob}`; **monogamous acyclic** subcategory `Diagram_Σ` (§6).
4. Functor to **optics** + **reverse derivative** algorithm (§9–10).
5. Reference implementation at yarrow.id (numpy; CuPy for GPU).

## Method

### Signatures and free SMC

**Monoidal signature Σ:** objects `Σ₀`, morphisms `Σ₁`, equations `Σ₂`, typing `τ: Σ₁ → Σ₀* × Σ₀*`.

**Σ-term:** binary tree with leaves `Σ₁ ∪ {id, σ}`, nodes `⊗` or `#` (tensor / composition).

**Free_Σ:** objects = lists in `Σ₀*`; morphisms = Σ-terms modulo SMC laws (Figure 1: ⊗ functoriality, α/λ/ρ, σ naturality).

### Special Frobenius & hypergraph categories

**SCFA theory** `CComon`: commutative comonoid + Frobenius equations → **hypergraph categories** (spiders, copy/discard).

Diagrams over `Σ + Frob` are **well-formed** bipartite multigraphs: half-spiders, port wiring, generator nodes `X`.

### Finite functions as arrays (§2.2)

Maps `f: A → B` stored as **sorted arrays** `(keys, values)`; composition via **stable sort** + merge.

| Operation | Sequential | Parallel (PRAM) |
|-----------|------------|-----------------|
| Composition | O(\|A\| + \|B\|) | O(log n) |
| Coproduct `f + g` | O(\|A\| + \|B\|) | O(1) |
| Tensor of diagrams | O(size of G) | O(1) |
| N-fold generator tensor | O(G) | O(log N) |

Primitives assumed: prefix sum, stable sort, concatenate, connected components.

### Diagram datastructure (Def 4.1, Prop 4.3)

Structured cospan:

```
L(A) --σ--> G <--τ-- L(B)
```

Efficient representation (code):

```python
class Diagram:
    s: FiniteFunction      # A → G(W)
    t: FiniteFunction      # B → G(W)
    G: BipartiteMultigraph
```

**Bipartite multigraph G:** ACSet with sorts `W` (wires), `Ei`/`Eo` (input/output edges), `X` (operations); attributes `wi`, `wo`, `xi`, `xo`, `porti`, `porto`, `wn`, `xn`.

### Tensor (Prop 4.11–4.12)

```
d0 ⊗ d1 = (s0 + s1, t0 + t1, G0 + G1)
```

Coproduct of graphs = concatenate arrays. **PRAM: O(1).**

**N-fold tensor** of generators (Prop 4.13): closed form with segmented maps `ι₀`, `ι₁` — avoids quadratic repeated binary tensor.

### Composition (§4.4, Prop 4.16)

1. Tensor `d0 ⊗ d1`.
2. **Coequalize** shared boundary: merge wire nodes where `t₀` and `s₁` connect (connected components on `G(W)`).
3. Result: `s = s₀ · q`, `t = t₁ · q`, `G = target(α)`.

Sequential: linear in diagram size. Parallel: **O(log n)** via parallel connected components.

### From Σ-terms (§7–8)

- **Wiring maps** (Def 7.2): tree of subdiagrams → single diagram.
- **Ancestor maps** (Def 8.3): parallel construction of wiring from binary Σ-term tree.
- Functor `F: Free_{Σ+Frob} → Diagram_{Σ+Frob}` (Def 7.4) — identity on objects, inductive on terms.

### Monogamous diagrams (§6)

**Monogamous:** each input wire has ≤1 source (Def 6.1). **Acyclic** underlying graph. Subcategory **Diagram_Σ** without requiring Frobenius in apex — SMC only.

### Functors & optics (§9–10)

**Segmented finite functions** (Def 9.2): bundle many maps for batch functor application.

**Optics** `Diagram_Σ → Diagram_Ω`: hypergraph structure simulates bidirectional flow; **reverse derivative** of learners in linear / log time (case study).

## Results

- Theoretical: `Diagram_{Σ+Frob} ≅` free hypergraph category on Σ + SCFA (§5).
- Practical: algorithms suitable for **GPU** (CuPy backend in yarrow); minimal deps (arrays + CC).
- Case study: symbolic reverse derivatives for gradient-based learners.

## Assumptions & limitations

- **PDF text lossy** for figures; use `paper.pdf` for diagram pictures.
- **Frobenius in apex** for full hypergraph ops; plain SMC needs monogamy restriction (§6).
- **No rewriting / EqSat** — static diagram algebra only.
- yarrow is **early development** (README warning); API may change.
- The e-hyp engine stores cells in a columnar e-graph carrier, not cospans — integration would be a new IR layer.

## Open questions / things to verify

- Port Yarrow **composition** to validate against DisCoPy round-trip on small diagrams
- Array (numpy/numba) implementation of **coequalize-on-wires** for batched diagram composition
- When does **relational e-matching** on e-graphs outperform **explicit diagram graphs** for interchange / Frobenius laws?

## References to follow up

- Bonchi et al. hypergraph encoding — arXiv 2012.01847, 2104.14686
- Patterson et al. **ACSets** — schema for bipartite multigraphs
- Heunen & Vicary **Categories for Quantum Theory** — optics
- Cockett et al. **reverse derivatives**
- Tiurin et al. e-hypergraphs — arXiv 2406.15882 (different enrichment: semilattice + DPO)

## File map

- `alphaxiv.md` — readable full text (primary)
- `src/` — LaTeX e-print (`main.tex` + TikZ figures)
- `paper.pdf` / `paper.txt` — original PDF and lossy text extraction (superseded)
- `references/repos/yarrow-diagrams.md` — overlay for the reference implementation
- `SOURCE.md` — provenance

## e-hyp engine alignment cheat sheet

```
Paper / Yarrow              e-hyp engine
────────────────────────────────────────────
Diagram (s,t,G)             cells in the columnar carrier (lowered by functors/diagram_carrier.py)
Tensor @                    Carrier.tensor
Compose #                   Carrier.then
O(log n) compose            not implemented
Frobenius spiders           theories/frobenius.py (+ FROBENIUS enrichment)
Optics / reverse diff       out of scope
Relational matching         functors/carrier_matcher/_ematch.py (e-graph, not diagrams)
```

**Complementary, not competing:** use Yarrow for **large diagram linear algebra**; use the e-hyp engine for **equality saturation** on diagrams lowered into the carrier.
