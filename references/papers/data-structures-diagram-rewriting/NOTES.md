---
type: paper
key: hadzihasanovic-2022-data-structures-diagram-rewriting
title: "Data Structures for Topologically Sound Higher-Dimensional Diagram Rewriting"
authors: [Hadzihasanovic, Kessler]
year: 2023
venue: "ACT 2022; EPTCS 380:111-127"
arxiv: "2209.09509"
doi: "10.4204/EPTCS.380.7"
url: "https://arxiv.org/abs/2209.09509"
slug: data-structures-diagram-rewriting
summary: >
  Computational implementation of diagrammatic sets: oriented graded posets encode pasting-diagram
  shapes (face poset + {+,-} orientation), regular molecules are the well-formed inductive subclass,
  isomorphism / canonical form is solved in O(n^3 log n) by a deterministic traversal, and a dependent
  type theory DiagSet sits on top whose syntactic category is dual to finite diagrammatic complexes.
  Implemented in the Python library rewalt.
consult_for: >
  The oriented-graded-poset data structure (Poincaré-dual to a wire-based cell encoding such as the
  e-hyp engine carrier); the exact face_data/coface_data layout, boundaries, roundness, regular
  molecules (Point/Atom/Paste), the O(n^3 log n) canonical form, and the DiagSet type theory — the
  polygraph-vs-diagrammatic-set contrast.
---

# Data Structures for Topologically Sound Higher-Dimensional Diagram Rewriting

**Cite as:** Hadzihasanovic & Kessler (2023), *Data Structures for Topologically Sound Higher-Dimensional
Diagram Rewriting* · **arXiv:** [2209.09509](https://arxiv.org/abs/2209.09509) · ACT 2022, EPTCS 380 ·
**Source:** see `SOURCE.md` (LaTeX e-print — exact math + TikZ).

## TL;DR
The computational backbone of Hadzihasanovic's **diagrammatic sets** — a *topologically sound* model of
higher-dimensional diagram rewriting (diagrams admit a functorial interpretation as homotopies in cell
complexes), proposed as a **combinatorial alternative to polygraphs**. Shapes of pasting diagrams are
**oriented graded posets** (a face poset + an orientation splitting each cell's boundary into input/output
halves); the well-formed shapes are the inductively-generated **regular molecules**; their isomorphism
problem (GI-complete for *general* oriented graded posets) is solved for regular molecules in **O(n³ log n)**
by a representation-independent traversal, yielding a **unique canonical form**. A dependent type theory
`DiagSet` is layered on top. Everything is implemented in **`rewalt`**.

## When to consult this (for the e-hyp engine)
- The **direct comparison** for the carrier's diagram layer (`docs/SEMANTICS.md` §3). The carrier's cells
  store `src`/`tgt` pointing to *wires* (a bipartite hypergraph / string diagram); HK store a cell's faces as
  *codim-1 cells* (a deep face poset). The two are **Poincaré-dual** encodings (HK draw the same 2-cell both
  ways, Example below).
- When considering a **principled well-formedness grammar** above coarity-1: regular molecules
  (Point/Atom/Paste + roundness) are correct-by-construction and uniform in dimension, vs a bag of doctrine
  invariants.
- When considering a **whole-shape canonical form** (vs the per-node hashcons in `core/_hashcons.py`): the
  O(n³ log n) traversal canonical form is the ready-made target.

## Key definitions (after the LaTeX `src/shapes.tex`)

**Graded poset.** `P` a finite poset; `P⊥` adds a least element `⊥`. `P` is *graded* if all directed paths
from `x` to `⊥` in the Hasse diagram `H P⊥` (edges covering→covered) have the same length; if that length is
`n+1`, `dim(x) := n`.

**Oriented graded poset.** An *orientation* on `P` is an **edge-labelling of its Hasse diagram with values in
`{+,-}`**. An *oriented graded poset* is a finite graded poset with an orientation. ("essentially Steiner's
*directed precomplex* and Forest's *ω-hypergraph*.")

**Data structure `OgPoset`.** Linearly order elements per dimension; element `x ≅ (n,k)` (dimension, position).
Represent as a pair `(face_data, coface_data)` of *arrays of arrays of pairs of sets of integers*:

```
j ∈ face_data[n][k][i]   iff (n-1, j) is covered by (n, k)
j ∈ coface_data[n][k][i] iff (n+1, j) covers   (n, k)
        with orientation  −  (i = 0)   or   +  (i = 1)
```

"an adjacency-list representation of the Hasse diagram, vertices separated by dimension, incoming/outgoing
edges separated by their label." Space `O(|P| + |E_P|)`. Both directions stored (redundant) for O(1) face
*and* coface access. A set of elements is a `GrSet` (array of sets of positions indexed by dimension); a map
is an `OgMap`.

**Input/output boundaries.** For a closed `U ⊆ P`, `α ∈ {+,-}`:
- `Δα_n U` = elements `x` with `dim(x)=n` such that every `y∈U` covering `x` does so with orientation `α`;
- `Mn U` = `n`-dimensional elements maximal in `U`.

$$ \partial^\alpha_n U \;:=\; \mathrm{cl}\Big( \Delta^\alpha_n U \,\cup\, \bigcup_{k<n} M_k U \Big). $$

`∂_n U := ∂⁺_n U ∪ ∂⁻_n U`; drop `n` when `n = dim(U)−1`. A **map of oriented graded posets** is a function
preserving boundaries: `∂α_n f(x) = f(∂α_n x)` for all `x,n,α` (so maps form the category `ogPos`).

**The Poincaré duality, made explicit (Example, `src/img/whiskerhasse.tex`).** A 2-cell with two input
1-cells, one output 1-cell, whiskered right by a 1-cell is given as **both** an oriented face poset (Hasse
diagram, input faces magenta/up, output faces blue/down) **and** a string diagram, plus the literal arrays:

```
face_data:    coface_data:
([],[])  ([],[])  ([],[])  ([],[])        ([0,3],[])  ([1],[0])  ([2],[1,3])  ([],[2])
([0],[1])([1],[2])([2],[3])([0],[2])      ([0],[])    ([0],[])   ([],[])      ([],[0])
([0,1],[3])                               ([],[])
```

## Regular molecules (the well-formed shapes) — `src/shapes.tex §2`

**Round.** Closed `U`, `n := dim(U)` is *round* if for all `k<n`: `∂⁺_k U ∩ ∂⁻_k U = ∂_{k-1} U`
("spherical boundary"). For 2-diagrams: round ⟺ the string diagram is connected and every node has ≥1 input
and ≥1 output wire.

**Regular molecules** (inductive):
- **(Point)** the terminal oriented graded poset `•`.
- **(Atom)** if `U,V` are *round* regular molecules with `dim U = dim V` and `∂α U ≅ ∂α V` for `α∈{+,-}`,
  then `U ⇒ V` (the essentially-unique oriented graded poset with a **greatest element** and
  `∂⁻(U⇒V) ≅ U`, `∂⁺(U⇒V) ≅ V`).
- **(Paste)** if `U,V` regular molecules, `k < min(dim U, dim V)`, `∂⁺_k U ≅ ∂⁻_k V`, then the pushout
  `U #_k V` of `∂⁺_k U ↪ U`, `∂⁺_k U ≅ ∂⁻_k V ↪ V`.

An **atom** = a molecule with a greatest element. The **submolecule** preorder `U ⊑ V` is generated by
`U,V ⊑ U⇒V` and `U,V ⊑ U #_k V`. Pasting satisfies strict ω-category composition laws *up to unique
isomorphism* (so the "same" molecule has many constructions; e.g. interchange).

## Main result — unique representation (`src/shapes.tex`)
- **Prop (GI-completeness):** isomorphism of *general* oriented graded posets is **GI-complete** (= edge-`{+,-}`
  -labelled graph iso; 1-dim oriented graded posets already encode directed-graph iso).
- **For regular molecules:** a deterministic **traversal algorithm** (Fig. 1) orders elements by *intrinsic*
  structure (not representation); reorder both `U,V` ⇒ `U ≅ V` iff the reordered `OgPoset`s are *equal*.
  This solves regular-molecule isomorphism in **O(n³ log n)** and gives a **canonical form** (`Shape`
  constructors always emit traversal order ⇒ `U ≅ V` iff `U ≡ V`). Correctness leans on globularity
  `∂α(∂⁺V)=∂α(∂⁻V)⊆∂⁻V` and roundness ⇒ purity.

## The type theory `DiagSet` (`src/ddiagrams.tex`)
A **diagrammatic set** is a *presheaf on the category of atoms* `⊙` (a skeleton of the atoms in `ogPos`);
diagrams of shape `U` are maps `x: U → X` (cells when `U` is an atom). `DiagSet` is a **dependent type
theory**: terms = regular molecules `U` with a labelling `t: U → 𝕍`; **types** are `∅` or `t ⤳ s` (the
input⤳output cell type); judgments `Γ ⊢`, `Γ ⊢ t`, `Δ ⊢ σ : Γ`; inference rules `init/pt/gen` (contexts),
`cell/paste_k` (terms), `id/ext` (substitutions). **Theorem 3.10:** the opposite of the syntactic category
`Syn^op` is equivalent to `DiagCpx` (finite support-based diagrammatic complexes). Notably DiagSet terms are
*"noncomputational"* — all computation is shape-matching done before a term exists; DiagSet is a
**substrate for computational (rewriting) theories**, a term `t : r⁻ ⤳ r⁺` being a rewrite of `r⁻` to `r⁺`.

## Why "topologically sound" rather than polygraphs (Intro / Related work)
Polygraph/associative-n-category rewriting is only *conjecturally* topologically sound; diagrammatic sets
are sound, satisfy a homotopy hypothesis, and model weak higher categories with functorial ties to known
models. Practical edge claimed: the **face-poset representation keeps local rewrites local** (good for
parallelism), unlike cubical-tiling/associative-n-cat representations that duplicate globally — the *same*
locality goal as a columnar batch engine.

## Relevance to e-hyp engine (summary)
The e-hyp engine is on the **polygraph side** HK aim to replace (`docs/SEMANTICS.md` §2 reads a theory as a
polygraph presentation). Its grade + `src`/`tgt` + sign columns are a graded+oriented cell structure, but
**shallow/bipartite** (faces = wires) rather than HK's **deep face poset** (faces = codim-1 cells). What it
lacks: topological soundness; the deep face poset; the regular-molecule grammar; the O(n³ log n) canonical
form. Shared idea: "computation is data one dimension up" (their DiagSet substrate ≈ the engine's
homoiconic grade tower, where theories and proofs are cells one grade up).

## References to follow up
- Hadzihasanovic (2020), *Diagrammatic sets and rewriting in weak higher categories* — arXiv:2007.14505
  (the foundations; in this library at `papers/diagrammatic-sets-rewriting/`).
- Hadzihasanovic & Kessler (2023), *Higher-Dimensional Subdiagram Matching* — arXiv:2304.09216
  (`papers/higher-dimensional-subdiagram-matching/`).
- Steiner (1993), *The algebra of directed complexes*; Forest (2019), *Unifying notions of pasting diagrams*.

## File map
- `alphaxiv.md` — readable full text
- `src/shapes.tex` — oriented graded posets, boundaries, regular molecules, traversal/canonical form (exact)
- `src/ddiagrams.tex` — the DiagSet type theory + syntactic-category equivalence (exact)
- `src/img/*.tex` — TikZ for the Hasse/string diagrams (e.g. `whiskerhasse.tex`, `frobhasse.tex`)
- `paper.pdf` — original PDF · `SOURCE.md` — provenance · `arxiv-id.txt` — for re-fetching
