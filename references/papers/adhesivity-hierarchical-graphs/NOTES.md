# A New Criterion for M,N-Adhesivity, with an Application to Hierarchical Graphs

**arXiv:** 2201.00233 · **Authors:** Castelnovo, Gadducci & Miculan (2022) · **Source:** see SOURCE.md

## TL;DR

Proves a new sufficient criterion for M,N-adhesivity based on families of functors jointly creating (co)limits, then applies it uniformly to prove adhesivity for products, comma categories, directed graphs, term graphs, and — for the first time — hierarchical graphs (HGraph, HIGraph, HHGraph). This underpins the formal correctness of DPO rewriting on hierarchical hypernets/hypergraphs.

## When to consult this paper

- When verifying that the category of hierarchical hypergraphs admits DPO rewriting formally
- When extending DPO rewriting to hierarchical open hypergraphs / hypernets (requires adhesivity of the ambient category)
- When studying the categorical foundation of `[biondo-2025-eggs-adhesive]` — that paper uses a similar approach for EGGs
- For the general comma-category adhesivity corollary (Cor 2.13), which applies to HIGraph directly

## Key contributions

- **Criterion 2.10 (main result):** If a family of functors `{Fⱼ : A → Bⱼ}` where each `Bⱼ` is `Mⱼ,Nⱼ`-adhesive jointly creates M-pullbacks, N-pullbacks, and M,N-pushouts, then `A` is `M,N`-adhesive.
- **Comma category corollary:** If `L : A → C` preserves M,N-pushouts and `R : B → C` preserves pullbacks, and A/B are adhesive, then the comma category `L ↓ R` is adhesive (with explicit M,N classes).
- **HGraph is adhesive** (Thm after Def HGraph): `HGraph = abs(-) ↓ (-)×(-)`, a comma category of Trees and Sets.
- **HIGraph is adhesive** (Thm): `HIGraph = Δ ↓ id_{HGraph}`, another comma construction.
- **HHGraph, HHIGraph are adhesive** (analogous constructions for hypergraphs).
- **First proof** that any of these hierarchical graph categories is M,N-adhesive.

## Method

### M,N-adhesive categories

A category `A` with `M ⊆ Mono(A)`, `N ⊆ Mor(A)` (both closed under composition and decomposition, stable under pullbacks/pushouts) is **M,N-adhesive** if:
- (a) Every cospan `C →g D ←m B` with `m ∈ M` has an M-pullback
- (b) Every span `C ←m A →n B` with `m ∈ M`, `n ∈ N` has an M,N-pushout
- (c) M,N-pushouts are Van Kampen squares

Van Kampen squares: a pushout square is VK if, in every compatible cube with pullback back-faces, the top is a pushout iff the front faces are pullbacks.

### Criterion 2.10 (exact statement from src)

```
Let F = {Fⱼ : A → Bⱼ}ⱼ∈J with each Bⱼ being Mⱼ,Nⱼ-adhesive.
If F:
  (i)  jointly creates M-pullbacks  (where M = ∩ Fⱼ⁻¹(Mⱼ))
  (ii) jointly creates N-pullbacks  (where N = ∩ Fⱼ⁻¹(Nⱼ))
  (iii) jointly creates M,N-pushouts
then A is M,N-adhesive.
```

The proof reduces VK-ness of a pushout in A to VK-ness of its images in the Bⱼ (which hold by assumption), using the joint creation hypothesis to lift the cube back.

### HGraph definition

A **hierarchical graph** `G` is a 4-tuple `((E_G, ≤), V_G, s_G, t_G)` where:
- `(E_G, ≤)` is a **tree order** (partial order whose downward closures are chains = linearly ordered sets)
- `V_G` is a set of vertices
- `s_G, t_G : E_G → V_G` are source/target maps

Morphisms `(f, g) : G → H` where `f : (E_G, ≤) → (E_H, ≤)` in Tree and `g : V_G → V_H` in Set, commuting with s/t.

`HGraph` is the comma category `abs(-) ↓ (-)×(-)` where `abs(-) : Tree → Set` is the forgetful functor (underlying set of the tree order).

### HIGraph definition

Objects of `HIGraph` are triples `(G, X, f)` with `G ∈ HGraph`, `X` a set (interface), `f : X → E_G`. This is the comma category `Δ ↓ id_{HGraph}` where `Δ` is the left adjoint to the forgetful `HGraph → Set`.

HIGraph is adhesive by the comma-category corollary.

### Hierarchical hypergraphs (HHGraph)

`G = ((E_G, ≤), V_G, e_G)` with `e_G : E_G → V_G*` (edges have arity). This is `abs(-) ↓ (-)* ` which is again a comma category and hence adhesive.

## Results

- `HGraph`, `HIGraph`, `HHGraph`, `HHIGraph` are all adhesive (with explicit M,N classes)
- Also `SHGraph` (directed hypergraphs with hierarchy), `DAGHGraph` (acyclic variant) — each M,N-adhesive
- `DGraph` (directed graphs) is `Reg(DGraph), Mono(DGraph)`-adhesive (not quasiadhesive)
- Milner's bigraphs and bigraphs-with-sharing are also proved adhesive as further applications

## Assumptions & limitations

- Criterion requires *joint creation* of limits/colimits — stronger than just preservation/reflection
- The theory gives adhesivity of `HGraph` but not of the full `HGraph/Interface` category required for DPO rewriting with open hypernets (HIGraph is the correct category there)
- The comma-category construction requires one functor to preserve pushouts, limiting which hierarchical categories are covered

## Open questions / things to verify

- Does the adhesivity of HHIGraph directly cover the open hierarchical hypergraphs used in `[ghica-2023-string-diagrams-lambda-calculi]` (hypernets)?
- What are the explicit M,N classes for hypernets — does M = regular monos, N = all morphisms?

## References to follow up

- Lack & Sobociński (2005), *Adhesive categories* — the original adhesive category paper
- Habel & Plump (2012), *M,N-adhesive transformation systems* — defines M,N-adhesivity
- `[biondo-2025-eggs-adhesive]` — proves EGGs are adhesive using similar comma-category machinery
- `[ghica-2023-string-diagrams-lambda-calculi]` — hierarchical hypernets as the application target
- `[baldan-2024-left-linear-rewriting-adhesive]` — uses M-adhesivity for left-linear DPO

## File map

- `alphaxiv.md` — readable full text
- `src/main.tex` — LaTeX source, math authority (ar5iv failed), entry point
- `SOURCE.md` — provenance
- `arxiv-id.txt` — for re-fetching
